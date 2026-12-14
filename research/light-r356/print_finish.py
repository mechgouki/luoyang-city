"""Build the seven-page comparison supplement for R35.6.

Usage:
  python print_finish.py --old /path/to/v1/master.jpg --new /path/to/v2/master.jpg \
      --out finish.pdf [--scratch /path/to/temp]

Needs Python 3.11+, ImageMagick 7, WeasyPrint 69+, PyMuPDF 1.26+ and
Noto Serif CJK SC / Noto Sans CJK SC. Run beside the project's plates.json.
All rectangles use upper-left, half-open pixel coordinates of the complete
master. No geometric correction, colour grading or invented detail is applied.
The original tower's count marks are independent PDF vectors.
"""
import argparse
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import fitz
from weasyprint import HTML


HERE = Path(__file__).resolve().parent
SITE = 'https://mechgouki.github.io/luoyang-city/light-r356/'
MASTER = (15360, 8640)
PAPER, GREEN, INK, RED = '#faf7ef', '#123c35', '#173831', '#993f25'
WIDTH, HEIGHT = 1680, 1104
PT = .75
COVER = (56, 116, 1568, 882)
LOCATOR = (1448, 16, 176, 99)
LEFT, RIGHT = (56, 199, 768, 512), (856, 199, 768, 512)
TITLE = '北魏洛阳 · 初秋全景'
MAX_BYTES = 2_700_000


@dataclass(frozen=True)
class Plate:
    slug: str
    tab: str
    title: str
    crop: tuple[int, int, int, int]
    detail: str
    heading: str
    notes: str
    evidence: str
    limits: str
    reference: str


PLATES = (
    Plate('palace', '三殿', '太极殿与东西堂', (7373, 2778, 660, 440),
          '宫城正殿',
          '从正殿看两侧的堂',
          '中央是太极殿，面向南庭。左为西堂，右为东堂。比较三座殿堂的屋脊长度和台基宽度，可以看出正殿与两堂的主次。',
          '西堂位置采用对称方案',
          '三殿的平面关系与地上形制须分开判断。西堂位置由东堂一侧推求，屋顶坡度、檐下构件和木作颜色也有推定成分。',
          'hall'),
    Plate('gate', '宫门', '阊阖门与宫前横街', (7393, 3343, 582, 388),
          '宫城南段',
          '从横街向北入宫',
          '画面下部的横街东西贯通。向北先见分立于两侧的阙台，再到阊阖门。门内还有两重宫门，依次通向太极殿前庭。',
          '殿门间距仍待核对',
          '太极殿与阊阖门的底图参照点相距约 574 米，洛阳市考古研究院的介绍为约 460 米。两者的测量起止点仍待核对，画中沿用底图位置。',
          'ground'),
    Plate('tower', '木塔', '永宁寺九层木塔', (6802, 4018, 720, 480),
          '寺院中轴',
          '沿左图标号，由下向上数檐',
          '从台基上方的第一道瓦檐数到最上层，共九层九檐。塔身逐层向内收，顶上的刹杆和金盘另计。在分层底稿关闭木塔，即可看到塔后的佛殿。',
          '台基与木构的依据不同',
          '塔基边长约 38.2 米，初层五圈共有 124 处柱础或础痕。上层柱网与塔身收分依研究方案推绘。为使九檐可辨，画中加高了塔身，不能按图反算塔高。',
          'hall'),
    Plate('road', '御道', '铜驼街与寺东里坊', (6777, 3830, 1272, 848),
          '内城中轴',
          '沿街辨认寺墙与坊巷',
          '从南向北看，永宁寺在铜驼街西侧。寺院内的开敞地、寺东的宅院和街旁树荫，分别呈现三种疏密。树下车马只作示意。',
          '初秋日照采用情景设定',
          '按当地真太阳时上午九时、太阳赤纬 +12° 推算，阳光从东偏南照来。初秋树色依生境推绘，无法据此确定某一天的天气或某一株树的种类。',
          'leaf'),
    Plate('market', '大市', '西郭的洛阳大市', (3770, 4885, 1128, 752),
          '西阳门外',
          '沿御道南侧看市肆',
          '画面上方的御道横向穿过西郭。向南看，房屋、空地与窄巷相间。铺面临街，货院置后，便于设想交易与储货怎样衔接。',
          '文献只约束大致方位',
          '《洛阳伽蓝记》卷四记大市在西阳门外四里、御道南。这里与洛南的永桥市分属两处。市墙、棚铺和街口都没有可靠的逐处定位。',
          'ground'),
    Plate('bridge', '浮桥', '洛水与永桥', (6944, 6842, 1320, 880),
          '城南渡口',
          '从南岸望向北岸的街道',
          '画面下方是洛水南岸。顺浮桥向北，可见北岸道路向城内延伸。《洛阳伽蓝记》卷三记载，出宣阳门四里至洛水浮桥。',
          '桥头与岸线仍有缺口',
          '过河位置取候选线，底图的桥头与两岸没有完全接合。缺口表示资料未能衔接。河面宽窄、沙洲、船只和树丛均含推绘成分。',
          'ground'),
)


def inspect_source(path):
    output = subprocess.check_output(
        ['magick', 'identify', '-ping', '-format', '%w %h', str(path)], text=True)
    if output.strip() != '%d %d' % MASTER:
        raise ValueError(f'{path} must be {MASTER[0]} × {MASTER[1]} pixels')


def windows(path, temporary, prefix, quality):
    """One decode per master, with matching JPEG windows for the printed sheet."""
    cmd = ['magick', '-limit', 'thread', '2', '-limit', 'memory', '1GiB', str(path)]
    if prefix == 'new':
        cmd += ['(', '+clone', '-resize', '2016x1134', '-strip', '-sampling-factor',
                '4:2:0', '-quality', str(quality-3), '-write', str(temporary/'cover.jpg'),
                '+delete', ')']
    for plate in PLATES:
        x, y, w, h = plate.crop
        if w * 2 != h * 3 or min(x, y) < 0 or x + w > MASTER[0] or y + h > MASTER[1]:
            raise ValueError(f'Invalid window for {plate.slug}')
        dest = temporary / f'{prefix}-{plate.slug}.jpg'
        cmd += ['(', '+clone', '-crop', f'{w}x{h}+{x}+{y}', '+repage',
                '-resize', '1008x672>', '-strip', '-sampling-factor', '4:4:4',
                '-quality', str(quality), '-write', str(dest), '+delete', ')']
    subprocess.run(cmd + ['null:'], check=True, cwd=temporary)


def box(x, y, width, height, content='', style='', cls=''):
    return (f'<div class="box {cls}" style="left:{x}px;top:{y}px;width:{width}px;'
            f'height:{height}px;{style}">{content}</div>')


def rule(y, x=56, width=1568, shade='#adbaaf'):
    return box(x, y, width, 1, style=f'background:{shade}')


def page_rect(position):
    x, y, w, h = position
    return fitz.Rect(x * PT, y * PT, (x+w) * PT, (y+h) * PT)


def color(value):
    return tuple(int(value[k:k+2], 16)/255 for k in (1, 3, 5))


def style():
    return f"""
        @page {{ size: {WIDTH}px {HEIGHT}px; margin: 0; }}
        * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; }}
        html, body {{ margin: 0; font: 22px/1.65 'Noto Sans CJK SC', sans-serif;
                     color: {INK}; background: transparent; }}
        section {{ position: relative; width: {WIDTH}px; height: {HEIGHT}px;
                   break-after: page; }}
        section:last-child {{ break-after: auto; }}
        .box {{position: absolute; }}
        .serif {{ font-family: 'Noto Serif CJK SC', serif; font-weight: 700; }}
        .heading {{ font-size: 45px; line-height: 1.25; letter-spacing: 2px; }}
        .sub {{font-size: 28px; line-height: 1.35; }}
        .tag {{font-size: 18px; font-weight: 500; letter-spacing: 2px; color: {RED}; }}
        .index {{ font-size: 21px; line-height: 32px; }}
        .caption {{font-size: 22px; line-height: 36px; text-align: justify; }}
        .meta {{font-size: 18px; line-height: 32px; color: #4c655b; }}
        .tab {{font-size: 20px; line-height: 32px; }}
        .digit {{ font-family: 'DejaVu Sans', sans-serif; font-variant-numeric: tabular-nums; }}
        .cover {{color: #faf7ef; }}
        .cover .tag, .cover .index {{color: #f5cca0; }}
        .locator {{border: 2px solid #ffea96; outline: 1.5px solid #422017; }}
    """


def heading(plate):
    x, y, w, h = plate.crop
    left, top, mw, mh = LOCATOR
    scale = mw / MASTER[0]
    return ''.join((
        box(56, 20, 745, 35, f'北魏洛阳　 /　 R35.6　 /　 {plate.detail}', cls='tag'),
        box(56, 58, 850, 64, escape(plate.title), cls='serif heading'),
        box(932, 31, 488, 36, f'左上角　X {x}　 Y {y}',
            'text-align:right', 'meta'),
        box(932, 68, 488, 36, f'两图同一范围　{w} × {h} 像素',
            'text-align:right', 'meta'),
        box(left+x*scale, top+y*scale, w*scale, h*scale, cls='locator'),
        rule(134, shade=GREEN),
        box(56, 150, 768, 38, '底稿', 'font-size:24px', 'serif'),
        box(294, 155, 530, 32, '位置参照　 /　 11 层合成', 'text-align:right', 'meta'),
        box(856, 150, 768, 38, '写实精绘', 'font-size:24px', 'serif'),
        box(1094, 155, 530, 32, '生成式图像辅助绘制', 'text-align:right', 'meta'),
    ))


def eave_numbers(eaves):
    """Left image only. Use the existing eaves coordinates in bottom-to-top order."""
    tower = next(plate for plate in PLATES if plate.slug == 'tower')
    xx, yy, ww, _ = tower.crop
    x0, y0, w, h = LEFT
    scale = w / ww
    if len(eaves) != 9 or any(a[1] <= b[1] for a, b in zip(eaves, eaves[1:])):
        raise ValueError('Check eave anchors and order in plates.json')
    tags = []
    for index, (x, y) in enumerate(eaves):
        cx, cy = (x-xx)*scale, (y-yy)*scale
        start = cx+(32-index)*scale
        end = cx+86
        tags.append(f'<path d="M{start} {cy} H{end}" stroke="#6b2d15" stroke-width="3"/>'
                    f'<path d="M{start} {cy} H{end}" stroke="#ffedbe" stroke-width="1.6"/>'
                    f'<circle cx="{end}" cy="{cy}" r="9.5" fill="#873419" stroke="#fff0bc"/>'
                    f'<text x="{end}" y="{cy+5.1}" fill="white" text-anchor="middle" '
                    f'font-size="14" font-weight="bold" font-family="DejaVu Sans">{index+1}</text>')
    return box(x0, y0, w, h,
               f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
               f'style="display:block">{"".join(tags)}</svg>')


def text_and_links(plate, number):
    links, parts = [], []
    def link(x, y, width, label, target, cls='tab', style=''):
        parts.append(box(x, y, width, 37, label, style, cls))
        links.append(((x, y-4, width, 44), target))

    if number == 1:
        parts += [
            box(56, 28, 670, 66, TITLE, cls='serif heading'),
            box(686, 34, 938, 34, 'R35.6　 /　 写实精绘对照图版',
                'text-align:right', 'tag'),
            box(686, 69, 938, 34, '公元 516 年至 528 年河阴之变前　 ·　 自洛南向北望　 ·　 左西右东',
                'text-align:right;font-size:20px'),
            box(56, 1031, 500, 39, '全城　 /　 15,360 × 8,640 像素', cls='index'),
        ]
        for pg, p in enumerate(PLATES, 2):
            link(464+171*(pg-2), 1031, 154,
                 f'<span style="color:#f5cca0">{pg:02d}</span>　{p.tab}', pg-1)
        link(1482, 1031, 142, '在线放大 ↗', SITE+'index.html#all', style='text-align:right')
    else:
        for x, title, para in [(56, plate.heading, plate.notes), (856, plate.evidence, plate.limits)]:
            parts += [box(x, 747, 766, 48, escape(title), cls='serif sub'),
                      box(x, 808, 753, 148, escape(para), cls='caption')]
        parts += [rule(957), rule(1024, shade=GREEN),
                  box(56, 973, 1178, 36,
                      '坐标从母图左上角起，向右为 X，向下为 Y。在线切回 4K 底稿可查 11 个图层。画面不能直接量距。',
                      cls='meta'),
                  box(1538, 1042, 86, 38, f'{number:02d} / 07',
                      'text-align:right', 'digit tab')]
        link(1250, 972, 160, '本处放大 ↗', SITE+'index.html#'+plate.slug,
             style=f'text-align:right;color:{RED}')
        link(1430, 972, 194, '查阅复原依据 ↗', SITE+'study.html#'+plate.reference,
             style=f'text-align:right;color:{RED}')
        link(56, 1042, 243, '01　全城与目录', 0)
        for pg, p in enumerate(PLATES, 2):
            active = pg == number
            x = 321 + 188 * (pg-2)
            if active:
                parts += [box(x, 1042, 159, 37, f'{pg:02d}　{p.tab}',
                              f'color:{RED};font-weight:bold', 'tab'),
                          box(x, 1023, 107, 4, style=f'background:{RED}')]
            else:
                link(x, 1042, 159, f'{pg:02d}　{p.tab}', pg-1)
    return ''.join(parts), links


def compose(eaves):
    pages, destinations = [], []
    for idx, plate in enumerate((None, *PLATES), 1):
        footer, links = text_and_links(plate, idx)
        content = heading(plate) if plate else ''
        if plate and plate.slug == 'tower':
            content += eave_numbers(eaves)
        css_class = 'cover' if not plate else 'comparison'
        pages.append(f'<section class="{css_class}">{content}{footer}</section>')
        destinations.append(links)
    html = (f'<!doctype html><html lang="zh-Hans"><meta charset="UTF-8"><style>{style()}</style>'
            f'<body>{"".join(pages)}</body></html>')
    raw = HTML(string=html, media_type='print').write_pdf()
    return raw, destinations


def impose(raw, destinations, temporary, output):
    doc = fitz.open(stream=raw, filetype='pdf')
    if len(doc) != len(PLATES)+1:
        raise ValueError(f'Unexpected page count: {len(doc)}')
    cover_xref = 0
    for n, page in enumerate(doc):
        if n == 0:
            cover_xref = page.insert_image(page_rect(COVER), filename=str(temporary/'cover.jpg'),
                                           overlay=False)
        else:
            page.insert_image(page_rect(LOCATOR), xref=cover_xref, overlay=False)
            for prefix, pos in [('old', LEFT), ('new', RIGHT)]:
                jpeg = temporary / f'{prefix}-{PLATES[n-1].slug}.jpg'
                page.insert_image(page_rect(pos), filename=str(jpeg), overlay=False)
        page.draw_rect(page.rect, color=None, fill=color(PAPER if n else GREEN), overlay=False)
        for rectangle, target in destinations[n]:
            link = ({'kind':fitz.LINK_URI, 'uri':target} if isinstance(target, str)
                    else {'kind':fitz.LINK_GOTO, 'page':target, 'to':fitz.Point(0, 0)})
            page.insert_link({'from':page_rect(rectangle), **link})
    doc.set_toc([[1, '全城与目录', 1]] +
                [[1, p.title, i] for i, p in enumerate(PLATES, 2)])
    doc.set_metadata({'title':TITLE + ' / R35.6 写实精绘对照图版',
                      'subject':'北魏洛阳全城、宫城、木塔、御道、大市与洛水浮桥',
                      'author':'北魏洛阳复原研究', 'creator':'print_finish.py'})
    doc.save(str(output), deflate=True, garbage=4, use_objstms=1)
    doc.close()
    with fitz.open(output) as check:
        if len(check.get_toc()) != 7:
            raise ValueError('Missing bookmarks')
        for i, page in enumerate(check):
            if (len(page.get_links()) != len(destinations[i])
                    or len(page.get_image_info()) != (3 if i else 1)):
                raise ValueError(f'Image or link count mismatch on page {i+1}')
            for text_box in page.get_text('blocks', flags=0):
                if not page.rect.contains(fitz.Rect(text_box[:4])):
                    raise ValueError(f'Text extends beyond page {i+1}')
            title = PLATES[i-1].title if i else '北魏洛阳'
            if title not in page.get_text().replace(' ', ''):
                raise ValueError(f'Cannot extract title on page {i+1}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old', type=Path, required=True)
    parser.add_argument('--new', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=HERE/'finish.pdf')
    parser.add_argument('--scratch', type=Path)
    parser.add_argument('--draft', action='store_true',
                        help='Allow one master for layout proofing only')
    args = parser.parse_args()
    old, new, out = (p.resolve() for p in (args.old, args.new, args.out))
    if out.suffix.lower() != '.pdf' or out in (old, new):
        parser.error('Choose a separate PDF output file')
    if old.samefile(new) and (not args.draft or out == HERE/'finish.pdf'):
        parser.error('The two master files must be different')
    for source in {old, new}:
        inspect_source(source)
    eaves = json.loads((HERE/'plates.json').read_text(encoding='utf-8'))['eaves']
    if args.scratch:
        args.scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.scratch) as scratch:
        tmp = Path(scratch).resolve()
        raw, links = compose(eaves)
        for quality in (88, 86, 84, 80, 76):
            windows(new, tmp, 'new', quality)
            if old.samefile(new):
                for plate in PLATES:
                    shutil.copyfile(tmp/f'new-{plate.slug}.jpg', tmp/f'old-{plate.slug}.jpg')
            else:
                windows(old, tmp, 'old', quality)
            proof = tmp / f'proof-{quality}.pdf'
            impose(raw, links, tmp, proof)
            if proof.stat().st_size < MAX_BYTES:
                break
        if proof.stat().st_size >= MAX_BYTES:
            raise ValueError('Print file exceeds the 2.7 MB distribution limit')
        out.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(proof, out)
    print(f'{out}: {out.stat().st_size:,} bytes, 7 pages, {sum(map(len,links))} links, Q{quality}')


if __name__ == '__main__':
    main()
