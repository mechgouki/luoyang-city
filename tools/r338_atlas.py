"""Print the online sheets with their evidence, then the independent audit tables."""
from math import dist
from r33_map import text,rect,path,dot,diamond,INK,RED,MUTED,GREEN,ROAD,WATER,DARK,PAPER,PURPLE
from r33_atlas import split,block,units
from r338_maps import VIEWS
from r338_model import STUDY
import io

TOTAL=28

def pages(d,plots):
    result=[]
    def add(title,tag,body):
        i=len(result)+1
        head=rect(0,0,1700,1200,'#f8f7ef')+rect(46,36,9,63,RED)
        head+=text(76,55,'盛 时 洛 阳     /     北 魏    516—528 年',19,RED,bold=True)+text(73,103,title,39,INK,bold=True)
        head+=text(1652,57,'四郊与全城统一校核     /     '+tag,21,MUTED,'end')+text(1652,100,f'{i:02}  /  {TOTAL}',24,INK,'end',True)
        head+=path([(46,124),(1652,124)],INK,2)
        foot=path([(46,1132),(1652,1132)],'#9caea3',1.5)+text(46,1170,'河阴之变以前的合成时层   ·   候选签只示文献方位   ·   图面距离与面积只供比较',18,MUTED)
        foot+=text(1652,1170,'洛阳历史地图    /    R33.4—R33.8',18,MUTED,'end')
        result.append((title,('<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="1200" viewBox="0 0 1700 1200">'+head+body+foot+'</svg>').encode()))
    for idx,(v,plot) in enumerate(zip(VIEWS,plots),1):
        body=plot.svg().replace('<svg ','<svg x="46" y="145" ',1)
        x=1280
        body+=text(x,178,f'图  {idx:02}    /    '+v[2],21,RED,bold=True)+block(x,222,v[8],356,23,35)
        y=222+len(split(v[8],356/23))*35+30
        for title,desc in v[9:12]:
            body+=path([(x,y-27),(1650,y-27)],'#b5c4b7',1.2)
            body+=text(x,y+7,title,22,GREEN,bold=True)+block(x,y+42,desc,355,19,29)
            y+=42+29*len(split(desc,355/19))+43
        assert y<=1095,(v[0],y)
        body+=text(x,1098,'参见   '+v[12].replace(' ','  ·  '),16,MUTED)
        if v[6]:
            for j,(name,col) in enumerate([('墙垣与基址',INK),('道路图笔',ROAD),('水道与岸线',WATER),('待核断口',RED),('文献候选',DARK)]):
                u=48+j*190
                body+=(path([(u,1098),(u+34,1098)],col,4) if j<3 else dot(u+16,1098,col,9,PAPER,1.6,'4 3') if j==3 else diamond(u+16,1098,col,8))
                body+=text(u+46,1105,name,19,col)
            label={'network':'紫圈为同图接触','ritual':'红短线为勘查图读笔','jianchun':'红线为马市纵道'}.get(v[0],'﹡ 年代未定')
            body+=text(1244,1105,label,17,PURPLE,'end')
        else:
            body+=text(48,1105,('现代地表数据版权与原始地址见末页及地形取样表。' if v[0]=='fringe' else '本页单独排图，不将图中读数换算为古代地点坐标。'),18,MUTED)
        add(v[3],'R'+v[1],body)
    def table(title,subtitle,cols,widths,rows,size=18):
        pitch=min(77,866//len(rows));assert pitch>=48
        b=text(48,176,subtitle,21,MUTED)+rect(46,209,1606,50,INK)
        for n,row in enumerate([cols]+rows):
            x=59;y=241 if not n else 259+(n-.5)*pitch+size*.34
            if n%2:b+=rect(46,259+(n-1)*pitch,1606,pitch,'#e9efe6')
            for j,(cell,width) in enumerate(zip(row,widths)):
                fs=min(size,max(15,int((width-26)/max(units(cell),1))))
                lines=split(str(cell),(width-21)/fs)
                assert len(lines)*fs*1.22<=pitch,(title,cell)
                for line,s in enumerate(lines):
                    b+=text(x,y+(line-len(lines)/2+.5)*fs*1.22,s,fs,'white' if not n else RED if j==0 else INK,bold=not n or not j)
                x+=width
        add(title,'R33.8',b)
    for i in range(2):
        rows=[[p['id'],p['label'],p['one'],p['two'],f"{dist(*p['points']):.1f}",p['note']] for p in d['gaps'][i*12:(i+1)*12]]
        table('图上断口与端点   /   '+str(i+1)+' 之 2','间隔取前笔末端与后笔起端的图面距离。D14 是异图比较。D20—D24 为本次新增的五处核对。',['编号','对象','首笔','次笔','图面米','读法与限制'],[90,328,202,202,112,672],rows)
    for i in range(4):
        rows=[]
        for p in d['district_sides'][i*18:(i+1)*18]:
            q=d['catalog'][p['id']]
            rows.append([q['name'],q['region'],p['road'],p['side'],p['prior'],p['now'],p['note']])
        table('四郊路侧对读   /   '+str(i+1)+' 之 4','同坐标处按有限线段插值。无唯一笔表示图上缺笔或有多个值。共签的馆、里逐条列出。',['名称','片区','参照笔','预期','旧签','现签','依据与读法'],[322,144,310,85,125,125,495],rows,17)
    table('十七个闭合图形的图面面积','按图面米计算。尺度参照、门道与主门基、地下基础与地上基座均不相加。',['图形','图元编号','类型','图面平方米','来源文件'],
          [342,397,155,166,546],[[a['name'],a['id'],a['kind'],f"{a['area']:,.2f}",a['frame'].split('/')[-1]] for a in d['areas']],17)
    rows=[[d['features'][a['a']]['label'],a['b'],d['segments'][a['b']]['name'],a['frame'],a['kind']] for a in d['incursions']]
    table('道路与闭合图形的十六处叠压','显示实际入面线笔。通道边线落入门基可能符合构造，异图相交仍须核对年代与套合误差。',['轮廓','道路笔','道路或构件','来源框','图面状态'],[355,233,608,286,124],rows)
    for i in (0,1):
        rows=[[k,v[0]] for k,v in list(d['sources'].items())[i*11:(i+1)*11]]
        if i:rows.append(['地表授权',d['terrain']['notice']])
        table('资料索引与核对路径   /   '+str(i+1)+' 之 2','对照网页资料索引打开原始链接。目录页行、图元出处和校读条件另见随册数据。',['索引','来源与使用范围'],[196,1410],rows,20)
    assert len(result)==TOTAL
    return result

def pdf(sheets,render=None):
    if render is None:
        import cairosvg
        def render(raw):return cairosvg.svg2pdf(bytestring=raw)
    from pypdf import PdfReader,PdfWriter
    writer=PdfWriter()
    for i,(title,source) in enumerate(sheets):
        writer.add_page(PdfReader(io.BytesIO(render(source))).pages[0])
        writer.add_outline_item(f'{i+1:02}  '+title,i)
    writer.add_metadata({'/Title':STUDY+'  /  R33.4—R33.8'})
    buf=io.BytesIO();writer.write(buf)
    return buf.getvalue()

