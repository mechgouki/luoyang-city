"""Vector atlas made from the same maps and text as the interactive edition."""
import io
from math import ceil
from r33_map import VIEWS, W,H,text,rect,path,dot,diamond,INK,MUTED,RED,PAPER,ROAD,WATER,DARK,PURPLE,GREEN
from r33_model import GROUP

def units(t):return sum(1 if ord(c)>255 else .61 for c in str(t))
def split(t,maxwidth):
    lines=[]
    for c in str(t):
        if not lines or (units(lines[-1]+c)>maxwidth and c not in '，。；、）：》'):lines.append('')
        lines[-1]+=c
    return lines
def block(x,y,s,width,fs=20,dy=32,col=INK):
    return ''.join(text(x,y+i*dy,t,fs,col) for i,t in enumerate(split(s,width/fs)))

def pages(d,charts):
    out=[]
    def page(title,tag,body):
        seq=len(out)+1
        hdr=rect(0,0,1700,1200,'#f8f7ef')+rect(46,36,9,63,RED)
        hdr+=text(76,55,'盛 时 洛 阳     /     北 魏    516—528 年',19,RED,bold=True)+text(73,103,title,39,INK,bold=True)
        hdr+=text(1652,57,'全城平面与内城校核     /     '+tag,21,MUTED,'end')+text(1652,100,f'{seq:02}  /  25',24,INK,'end',True)
        hdr+=path([(46,124),(1652,124)],INK,2)
        foot=path([(46,1132),(1652,1132)],'#9caea3',1.5)+text(46,1170,'北向上   ·   坐标与距离只用于图面比较   ·   516—528 年河阴之变前的文献合成时层',18,MUTED)
        foot+=text(1652,1170,'洛阳历史地图    /    R33.0—R33.3',18,MUTED,'end')
        out.append(('<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="1200" viewBox="0 0 1700 1200">'+hdr+body+foot+'</svg>').encode())
    for idx,chart in enumerate(charts):
        v=VIEWS[idx]
        body=chart.svg().replace('<svg ','<svg x="46" y="145" ',1)
        x=1280
        body+=text(x,178,'图  '+str(idx+1).zfill(2)+'    /    '+v[2],21,RED,bold=True)
        body+=block(x,222,v[8],356,23,35)
        y=222+len(split(v[8],356/23))*35+30
        for title,desc in v[9:12]:
            body+=path([(x,y-27),(1650,y-27)],'#b5c4b7',1.2)
            body+=text(x,y+7,title,22,GREEN,bold=True)+block(x,y+42,desc,355,19,29)
            y+=42+29*len(split(desc,355/19))+43
        assert y<=1080,(v[0],y)
        body+=text(x,1098,'参见   '+v[12].replace(' ','  ·  '),17,MUTED)
        legend=[('墙垣与基址',INK),('道路笔画',ROAD),('水道与岸线',WATER),('待核断口',RED),('文献候选',DARK)]
        for j,(t,col) in enumerate(legend):
            u=48+j*190
            body+=(path([(u,1098),(u+34,1098)],col,4) if j<3 else dot(u+16,1098,col,9,PAPER,1.6,'4 3') if j==3 else diamond(u+16,1098,col,8))
            body+=text(u+46,1105,t,19,col)
        body+=text(1244,1105,'﹡ 年代未定' if v[0]!='streets' else '紫虚线 图11  /  朱点线 重绘图',17,MUTED,'end')
        page(v[3],'R'+v[1],body)
    def table(title,subtitle,tag,cols,widths,rows,pitch=55,fs=18):
        assert len(rows)*pitch<=865
        body=text(48,177,subtitle,22,MUTED)+rect(46,209,1606,54,INK)
        for i,row in enumerate([cols]+rows):
            x=60
            y=244 if not i else 263+(i-1)*pitch+pitch/2+fs*.32
            if i and i%2:body+=rect(46,263+(i-1)*pitch,1606,pitch,'#e9eee6')
            for j,(cell,width) in enumerate(zip(row,widths)):
                size=fs
                if units(cell)*size>width-21:size=max(15,int((width-21)/units(cell)))
                lines=split(cell,(width-16)/size)
                if len(lines)>1 and (len(lines)*size*1.2>pitch):raise ValueError((cell,width))
                for n,t in enumerate(lines):
                    body+=text(x,y+(n-(len(lines)-1)*.5)*(size*1.2),t,size,'white' if not i else RED if j==0 else INK,bold=i==0 or j==0)
                x+=width
        page(title,tag,body)
    table('城门如何衔接内外道路','同图间隔取门外路起笔与门内路两端的较小距离，单位为图面米。异图或缺笔列为横杠。','R33.1',
          ['门名','门位依据','内侧路笔','外侧路笔','同图间隔','断口','需要区分的关系'],[157,125,155,155,115,125,774],
          [[q['name'],q['grade'],q['inside'] or '—',q['outside'],q['diff'] if q['diff'] is not None else '—',' / '.join(q['gaps']) or '—',q['note']] for q in d['gates']],64)
    table('沿中轴辨读十一处参照','永宁寺在御道西侧，单列为旁证。桥与洛南只采用可辨的路段和组别。','R33.2',
          ['编号','位置','主图图元','参见','本版读法'],[92,181,390,110,833],
          [[r['id'],r['name'],r['primary'],r['source'],r['note']] for r in d['axis']],76,20)
    labels=['右卫府','太尉府','将作曹','九级府','太社','凌阴里','左卫府','司徒府','国子学','宗正寺','太庙','护军府','衣冠里','永宁寺','景乐寺']
    tests=d['sides']
    rows=[]
    for i,t in enumerate(labels):
        triple=tests[i*3:i*3+3]
        rows.append([t,triple[0]['side']]+[x['prior']+'  →  '+x['now'] for x in triple]+[triple[0]['note']])
    table('铜驼街两侧的方位复核','按同一图面北坐标读可见路笔。每格为旧签 → 修订签。无笔表示遇到断口或超出有限线段。','R33.3',
          ['地点','预期','图 06a','图 11','实测图重绘','关系性质'],[190,112,190,190,203,721],rows,55,19)
    # A place with a later conversion remains a single, independently indexed record.
    inside=[r for k,r in d['catalog'].items() if k.startswith('ic_')]
    for i in range(0,len(inside),16):
        rows=[]
        for j,q in enumerate(inside[i:i+16]):
            state=GROUP[q['placement_group']]
            action='据原图核对' if state=='图源参照' else '只存关系' if state=='未定位' else '沿用候选'
            if q['change']:action='改查路笔' if q['carrier'] else '调整字位'
            if q['id']=='ic_sanji_jinyang':action='排除在城外'
            refs=[r['label'] for r in d['relations'] if q['id'] in r['a']+r['b']]
            meaning=q['change'] or (refs[0] if refs else '原目录留存，未增设独立址点。')
            if q['id']=='ic_sanji_jinyang':meaning='晋阳叙事，排除在洛阳图外。'
            rows.append([f'{i+j+1:03}',q['name'],q['family'],state,action,meaning,q['source_ref'].replace('B12n0078_','')])
        table('内城相关目录   /   '+str(i//16+1)+' 之 7','同签可对应多条目录。页行默认据 B12n0078，其他文献另注明。按图索引可查完整出处和未定位原因。','R33.3',
              ['序','名称','类别','依据','操作','方位或处置','页行'],[67,307,150,120,120,554,288],rows,53,17)
    for i in (0,16):
        rows=[]
        for r in d['water'][i:i+16]:
            state='全城有段' if r['common_segments'] else '局部有段' if r['disposition']=='map' else '点符' if r['disposition']=='point' else '文字'
            if r['id']=='W07':state='堨符另有渠'
            rows.append([r['id'],r['name'],state,'、'.join(r['common_segments'][:2])+(' 等' if len(r['common_segments'])>2 else '') or '—',r['missing']])
        table('水系沿用清单   /   '+str(i//16+1)+' 之 2','水系本轮冻结。14 项可读局部线形，9 项只见图符，8 项仅存文字。表中路水编号举前两笔，详见水系表。','R33.0',
              ['编号','对象','程度','相关图元','未定之处'],[100,355,148,333,670],rows,53,18)
    table('图源与读法','原图、古籍与研究性复原分别标注。电子版可从同名条目进入原出处，图面坐标不用于现场定位。','资料索引',
          ['索引','底本及采用范围'],[230,1376],[[k,r[0]] for k,r in d['sources'].items()],68,21)
    assert len(out)==25
    return out

def pdf(sheets):
    import cairosvg
    from pypdf import PdfReader,PdfWriter
    target=io.BytesIO()
    writer=PdfWriter()
    for sheet in sheets:
        writer.add_page(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=sheet))).pages[0])
    writer.add_metadata({'/Title':'盛时洛阳 · 全城平面与内城校核 R33.0—R33.3'})
    writer.write(target)
    return target.getvalue()
