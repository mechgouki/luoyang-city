"""Original two-dimensional early-autumn foliage symbols for Luoyang R35.6.

The foot (x, y) is a drawing coordinate. Height h denotes an approximate
painted height, including the effects of viewing a crown obliquely. Crown
shapes, seasonal tones and species mixtures are removable D-level choices.
"""
from functools import lru_cache
from math import cos, sin, tau
from random import Random


# Deep shade, lower foliage, half-light, lit clusters, scattered highlights.
# Dry leaf very occasionally interrupts the green of the broad crowns.
_COLORS = {
    'broad': (
        '1e342d 304a32 5b7137 8b9a4b c0bd70',
        '1f3830 374f3d 657943 96a659 d3c875',
        '253b2f 455734 798342 a89e4e d6c271',
        '1d332d 304d3c 4c7146 81934e bbc370',
        '283e37 3b5943 59784e 899f60 c4bc70',
        '222f27 344c30 5f723c 959845 d6be65',
        '313829 605d37 8c803a b49946 e7c568',
    ),
    'pine': (
        '162e2e 213f37 375d45 668358 9ea867',
        '192f2a 213f32 425e38 71864d a6a755',
        '182f30 25413c 456454 718863 aab478',
    ),
    'fruit': (
        '213a2b 3f552f 657538 8f9747 c5b45e',
        '282f23 414d2a 6e753b 9c9d4f d7ba6a',
        '20352c 355237 597540 8b9e53 c8ba65',
        '2c3629 505732 7e802e a29644 d8ba5e',
    ),
    'willow': (
        '273e32 365337 677e44 93a357 d0ca74',
        '1f3c2d 32533f 5f844a 8ea455 c3c976',
        '263e34 42623b 748d4d a6ad5a d6c66f',
        '1e3c31 3a573b 5e7e44 879952 b6b965',
    ),
    'bamboo': (
        '213827 395236 5f793e 8a9b4f bbc468',
        '1e3627 314e34 467441 709452 b5be67',
    ),
    'reed': (
        '3b422b 5f6739 8a8d48 a4a35d d3bf79',
        '34432e 4f6b3a 698449 909956 beae65',
    ),
}

_FORMS = {'broad': 18, 'locust': 11, 'fruit': 9, 'pine': 9, 'cypress': 6,
          'willow': 11, 'bamboo': 5, 'herb': 5, 'reed': 6}
_ZONES = {
    'palace': 'pine broad cypress locust broad fruit fruit broad',
    'temple': 'pine pine pine cypress cypress broad broad locust',
    'villa': 'fruit fruit fruit broad broad cypress locust pine',
    'ward': 'broad locust broad locust broad fruit',
    'bank': 'willow broad reed broad willow locust broad willow',
    'field': 'fruit fruit broad fruit locust broad',
    'forest': 'pine broad broad broad cypress broad locust broad',
}
_ZONES = {k: tuple(v.split()) for k, v in _ZONES.items()}
_FAR = 42


def _palette(kind, n):
    species = {'locust': 'broad', 'cypress': 'pine', 'herb': 'reed'}.get(kind, kind)
    choices = _COLORS[species]
    # Only one out of eighteen street broadleaf profiles strongly ochre.
    if species == 'broad' and not (kind == 'broad' and n == 15):
        choices = choices[:-1]
    return ['#' + value for value in choices[n % len(choices)].split()]


def _mix(i):
    """Permute counters from the placement loop without consuming its RNG."""
    i = (int(i) ^ 0x9e3779b9) & 0xffffffff
    i = ((i ^ (i >> 16)) * 0x7feb352d) & 0xffffffff
    i = ((i ^ (i >> 15)) * 0x846ca68b) & 0xffffffff
    return i ^ (i >> 16)


def _p(x, y):
    return f'{round(x)} {round(y)}'


def _fill(color, path, alpha=''):
    if not path:
        return ''
    op = f' fill-opacity="{alpha}"' if alpha else ''
    return f'<path fill="{color}"{op} d="{path}"/>'


def _gradient(key, pal):
    # East is the right side of this north-facing view. A high diffuse
    # component lights upper branches. The west portions remain in shade.
    shades = ''.join(f'<stop offset="{t}" stop-color="{c}"/>'
                     for t, c in zip(('0', '.30', '.60', '1'), pal[:4]))
    return (f'<linearGradient id="{key}" x1="5%" y1="78%" x2="94%" y2="28%">'
            + shades + '</linearGradient>')


def _tuft(r, x, y, w, h, n=9, rag=.24, shear=0):
    """Irregular little polygon. Positive winding lets us batch the leaves."""
    start = r.random() * tau
    pts = []
    for j in range(n):
        a = start + (j + r.uniform(-.22, .22)) * tau / n
        f = r.uniform(1 - rag, 1 + rag)
        dy = h * sin(a) * f
        pts.append(_p(x + w * cos(a) * f + shear * dy, y + dy))
    return 'M' + ' '.join(pts) + 'Z'


def _shadow(r, w, low=False, narrow=False, tiny=False):
    # A 10 m upright would cast a shadow approximately 14 px to the west
    # and 3.3 px north near the central axis. For a crown, the opaque core
    # represents the mass below the tips. Small detached islands soften it.
    span = (43 if low else 71 if narrow else 63) * r.uniform(.94, 1.05)
    a = w * (.60 if low else .91)
    body = 'M3 1L-4 5 -68 -13 -68 -21Z' if not low else 'M-3 4L-43 -5 -49 -16 3 -3Z'
    body += _tuft(r, -span, -.24 * span, a + 7, a * .55 + 2, 11 if tiny else 20, .21, .36)
    if narrow:
        body += 'M-3 2L-95 -16 -106 -25 -63 -28 -29 -19Z'
    if not tiny:
        for j in range(6):
            phi = (j + r.random()) * tau / 6
            x, y = (a + 6) * cos(phi) - span, .55 * a * sin(phi)
            body += _tuft(r, x, y + x * .24, .23 * a, .17 * a, 6)
        if not low:
            # Two broken branch shadows join the cast leaf-shape to the trunk.
            body += 'M-13 -4L-21 -3 -45 -23 -31 -16ZM-17 -6L-39 4 -47 5 -27 -5Z'
    return _fill('#222d2a', body, '.33' if not low else '.25')


def _wood(r, w, lean):
    x, elbow = lean, r.randint(-5, 3)
    dark = (_tuft(r, -7, 0, 16, 3, 7) + 'M-5 0Q' + _p(elbow - 2, -17) + ' '
            + _p(x - 3, -34) + 'L' + _p(x, -72) + ' ' + _p(x + 3, -32)
            + 'Q' + _p(elbow + 3, -18) + ' 5 0Z')
    for side in (-1, 1):
        y = r.randint(-32, -19)
        dark += ('M' + _p(x - 2, y) + 'L' + _p(x + side * w * .63, -53)
                 + ' ' + _p(x + 3, y - 6) + 'Z')
    warm = f'M3 0Q{elbow} -12 {x + 2} -35L{x + 4} -29Q{elbow + 3} -10 5 0Z'
    return _fill('#413c2d', dark) + _fill('#be9c66', warm)


def _mass(r, p, x, y, w, h, lit, grain=True):
    """One spray with broken edges, batched by tone across the crown."""
    j = 2 if lit > .25 else 1 if lit > -.5 else 0
    p[j] += _tuft(r, x, y, w, h, 9, .26)
    p[j + 1] += _tuft(r, x + .23 * w, y - .27 * h, w * .80, h * .67, 8, .29)
    if grain:
        for _ in range(3):
            xx = x + r.uniform(-.30, .92) * w
            yy = y - r.uniform(-.23, .97) * h
            p[j + 2] += _tuft(r, xx, yy, r.uniform(.16, .32) * w, .20 * h, 4)


def _broadleaf(r, kind, p, lean):
    if kind == 'locust':
        w, h, cy = r.uniform(39, 51), r.uniform(21, 26), r.uniform(-74, -68)
    elif kind == 'fruit':
        w, h, cy = r.uniform(39, 50), r.uniform(32, 38), r.uniform(-60, -56)
    else:
        w, h, cy = r.uniform(30, 44), r.uniform(27, 34), r.uniform(-68, -60)
    ox = lean + r.uniform(-4, 4)
    p[0] += _tuft(r, ox - 1, cy + 4, w * .90, h * .93, 18, .21)
    p[5] += _tuft(r, ox, cy, w * .95, h * .95, 17, .18)
    # Distinct clusters along the silhouette and smaller sunlit sprays inside.
    n = r.randrange(8, 12)
    for i in range(n):
        a = tau * (i + r.uniform(-.24, .24)) / n
        x, y = cos(a), sin(a)
        xx, yy = ox + w * .77 * x, cy + h * .76 * y
        _mass(r, p, xx, yy, w * r.uniform(.24, .38), h * r.uniform(.28, .44),
              .93 * x - .53 * y + r.uniform(-.35, .35))
    for i in range(4):
        x, y = r.uniform(-.55, .49), r.uniform(-.55, .45)
        _mass(r, p, ox + x * w, cy + y * h, w * r.uniform(.27, .46), h * .40, x - y + .20)
    for i in range(14):
        ang = tau * (i + r.random()) / 14
        xx, yy = cos(ang), sin(ang)
        x = ox + xx * w * 1.06
        y = cy + yy * h * 1.06
        p[4 if xx - yy > .5 else 1] += _tuft(r, x, y, 3.1, 2.5, 5)
    return w


def _pine(r, p, lean):
    # Irregular paired sprays and occasional bare gaps on an offset leader.
    w = r.uniform(24, 37)
    bend = r.uniform(-11, 11)
    p[0] += f'M{_p(lean-2,-23)}L{_p(lean+bend,-96)} {_p(lean+3,-26)}Z'
    for i in range(5):
        xx = lean + bend * i / 4 + r.uniform(-2, 2)
        yy = -32 - i * 15.8 + r.uniform(-2, 2)
        ww = w * (1.07 - i * .17)
        p[5] += _tuft(r, xx, yy - 2, ww * .86, 7, 10, .25)
        for j in (-1, 1):
            y = yy + r.uniform(-5, 7)
            dx = ww * j * r.uniform(.36, 1.16)
            x = xx + dx
            p[0] += (f'M{_p(xx, yy+8)}Q{_p(xx+.4*dx, yy+10)} {_p(x, y)}'
                     f'L{_p(x, y-7)} {_p(xx, yy-3)}Z')
            _mass(r, p, x, y - 3, ww * r.uniform(.32, .56), r.uniform(4, 8),
                  -.12 + j * r.uniform(.4, .83), j > 0)
        _mass(r, p, xx, yy - 6, ww * r.uniform(.37, .62), r.uniform(6, 9),
              r.uniform(-.25, .50), True)
    return w


def _cypress(r, p, lean):
    w = r.uniform(14, 22)
    tip = lean + r.uniform(-6, 6)
    p[5] += (f'M{_p(tip, -103)}Q{_p(lean + 1.7*w, -46)} {_p(lean + .85*w, -27)}'
             f'Q{_p(lean, -12)} {_p(lean - .85*w, -29)}Q{_p(lean - 1.4*w, -59)} {_p(tip, -103)}Z')
    for i in range(10):
        x = lean + (tip - lean) * i / 10
        y = -27 - i * 7.3
        ww = w * (1 - (i / 10)**1.9)
        for side in (-1, 1):
            _mass(r, p, x + side * .55 * ww, y + r.uniform(-4, 3), ww * .54,
                  r.uniform(5, 9), -.06 + side * r.uniform(.24, .55), side > 0)
    return w


def _willow(r, p, lean):
    w = r.uniform(34, 46)
    p[0] += _tuft(r, lean, -59, w, 32, 15)
    p[5] += _tuft(r, lean, -64, w, 30, 14)
    for i in range(10):
        f = (i - 4.5) / 4.5
        x = lean + f * w * .85 + r.uniform(-2, 2)
        y = -84 + 21 * abs(f) + r.uniform(-4, 3)
        length = min(-y - 4, r.uniform(17, 49) + 14 * abs(f))
        bend = f * r.uniform(6, 18) + r.uniform(-6, 6)
        j = 0 if f < -.24 else 1 if f < .41 else 2
        p[j] += (f'M{_p(x-8, y)}Q{_p(x-10+bend, y+21)} {_p(x+bend, y+length)}'
                 f'Q{_p(x+6+bend, y+12)} {_p(x+8, y-2)}Z')
        for _ in range(4):
            u = x + r.uniform(-7, 9)
            v = y + length + r.uniform(-13, 9)
            p[j + 1] += (f'M{_p(u, y)}Q{_p(u+bend, y+13)} {_p(u+bend-2, v)}'
                         f'Q{_p(u+bend+3, y+15)} {_p(u+3, y)}Z')
        _mass(r, p, x, y, r.uniform(9, 15), r.uniform(8, 14), f + r.uniform(0, .37))
    return w


def _understory(r, kind, p):
    bamboo = kind == 'bamboo'
    reed = kind == 'reed'
    w = r.uniform(36, 52) if bamboo else r.uniform(58, 82) if reed else r.uniform(83, 124)
    for i in range(16 if bamboo else 24):
        tip = w * r.uniform(-1, 1)
        x = tip * .56 + r.uniform(-6, 6)
        y = -r.uniform(53, 104) + abs(tip / w) * 24
        j = r.choice((1, 2, 3, 3)) if tip > 0 else r.choice((0, 0, 1, 2))
        p[j] += (f'M{_p(x, 1)}Q{_p(x*.36+tip*.64, y*.74)} {_p(tip, y)}'
                 f'Q{_p(x*.35+tip*.65+4, y*.64)} {_p(x+5, 1)}Z')
        if bamboo:
            for t in (.53, .69, .89):
                dx = r.choice((-1, 1)) * r.uniform(10, 21)
                start = _p(x * (1 - t) + tip * t, y * t)
                p[j + 1] += f'M{start}q{_p(dx*.46,-11)} {_p(dx,5)}q{_p(-dx*.63,-7)} {_p(-dx,-5)}Z'
        elif reed and r.random() < .42:
            p[j + 1] += _tuft(r, tip, y, 2.7, 9, 6, .16, r.uniform(-.3, .3))
    return w


def _symbol(kind, n):
    r = Random(35607 + 421 * n + sum((1 + i) * ord(c) for i, c in enumerate(kind)))
    p = [''] * 6
    lean = r.randint(-5, 5)
    low = kind in ('bamboo', 'herb', 'reed')
    if low:
        w = _understory(r, kind, p)
    elif kind in ('pine', 'cypress', 'willow'):
        w = {'pine': _pine, 'cypress': _cypress, 'willow': _willow}[kind](r, p, lean)
    else:
        w = _broadleaf(r, kind, p, lean)
    shade = _shadow(r, w, low=low, narrow=kind == 'cypress')
    stem = '' if low else _wood(r, w, lean)
    pal = _palette(kind, n)
    key = f'lyveg-{kind}-{n}'
    gradient = _gradient(key + 'g', pal) if p[5] else ''
    crown = (_fill(pal[0], p[0]) + _fill(f'url(#{key}g)', p[5])
             + ''.join(_fill(c, path) for c, path in zip(pal[1:], p[1:5])))
    return gradient + f'<g id="{key}">' + shade + stem + crown + '</g>'


@lru_cache(maxsize=1)
def defs():
    """Return detailed symbols, without the wrapping SVG defs element."""
    return ''.join(_symbol(k, n) for k, total in _FORMS.items() for n in range(total))


def tree(x, y, h, zone, seed):
    """Render one form or one regional selection at the given foot."""
    if h <= 0:
        return ''
    i = _mix(seed)
    if zone in _FORMS:
        k = zone
    else:
        choices = _ZONES.get(zone, _ZONES['ward'])
        k = choices[i % len(choices)]
    n = (i >> 9) % _FORMS[k]
    if zone == 'bank' and k == 'reed':
        h *= .34
    return (f'<use xlink:href="#lyveg-{k}-{n}" '
            f'transform="translate({x:.2f} {y:.2f}) scale({h*.01:.5f})"/>')


def _distant(n):
    """Three paint operations per distant tree, including its shadow."""
    r = Random(35149 + n * 907)
    kind = ('broad', 'fruit', 'broad', 'pine', 'broad', 'broad', 'fruit')[n % 7]
    pal = _palette(kind, n)
    key = f'lyfar{n}'
    w = r.uniform(28, 47) if kind != 'pine' else r.uniform(21, 28)
    y = r.uniform(-61, -53)
    h = r.uniform(33, 45)
    silhouette = _tuft(r, 0, y, w, h, 19, .21, r.uniform(-.12, .18))
    silhouette += 'M-3 -1L-5 -38 3 -36 5 0Z'
    light = ''
    for _ in range(4):
        x = w * r.uniform(.04, .79)
        light += _tuft(r, x, y + h * r.uniform(-.69, .30), w * .24, h * .18, 5)
    return (_gradient(key + 'g', pal) + f'<g id="{key}">' + _shadow(r, w, tiny=True)
            + _fill(f'url(#{key}g)', silhouette) + _fill(pal[4], light, '.73') + '</g>')


@lru_cache(maxsize=1)
def small_defs():
    """Defs for distant symbols, distinct from the detailed tree IDs."""
    return ''.join(_distant(n) for n in range(_FAR))


def small(x, y, h, i):
    """Compact distant-tree use. The integer i chooses a deterministic variant."""
    if h <= 0:
        return ''
    return (f'<use xlink:href="#lyfar{_mix(i) % _FAR}" '
            f'transform="translate({x:.1f} {y:.1f}) scale({h*.01:.5f})"/>')
