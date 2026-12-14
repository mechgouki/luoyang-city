"""Create the fixed reading edition with Inkscape, PyMuPDF and Noto CJK SC."""
from pathlib import Path
from xml.sax.saxutils import escape,quoteattr
import fitz,re,base64,json,subprocess,sys,concurrent.futures,hashlib,tempfile
R=Path(__file__).resolve().parent
W=Path(tempfile.gettempdir())/'luoyang-plate35'
W.mkdir(exist_ok=True)
def data(k):return json.loads((R/k).read_text())
C=data('data/frame.json');T=data('data/types.json');S=data('evidence/sources.json')
paper='#f9f6ed';ink='#163f40';dark='#273534';red='#b04428';gray='#66695e';line='#c7c5b2';violet='#76385a'
pages=[];b=[];outline=[];links=[]
def rect(x,y,w,h,c,stroke='none',lw=1): b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{stroke}" stroke-width="{lw}"/>')
def tx(x,y,t,sz=22,c=ink,bold=False,song=False,anchor='start'):
    fam='Noto Serif CJK SC' if song else 'Noto Sans CJK SC'
    b.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-family="DejaVu Sans,{fam}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="{c}">{escape(str(t))}</text>')
def dot(x,y,c,n=7):b.append(f'<circle cx="{x}" cy="{y}" r="{n}" fill="{c}" stroke="#fffdf5" stroke-width="2"/>')
def wrap(v,limit):
    s='';w=0
    for a in v:
        wid=.61 if ord(a)<128 else 1
        if wid+w>limit and a not in '。，“”、（））〕》，）！？：：.':yield s;s='';w=0
        s+=a;w+=wid
    if s:yield s
def para(x,y,t,width,sz=21,c=dark,dy=None):
    for s in wrap(t,width/sz-.4):
        tx(x,y,s,sz,c)
        y+=dy or int(sz*1.65)
    return y
def rule(x,y,w,color=line):rect(x,y,w,1.4,color)
def page(k,name,sub):
    b.clear();links.append([])
    b.append('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="1040" viewBox="0 0 1600 1040">')
    rect(0,0,1600,1040,paper);rect(0,0,1600,9,ink);rect(66,44,39,39,red)
    tx(73,73,'洛',24,paper,True,True);tx(119,72,'北 魏 盛 时 洛 阳　 /　 516 — 528',19,ink,True)
    tx(1534,71,k,19,red,True,anchor='end')
    rule(66,99,1468)
    tx(66,166,name,44,ink,True,True);tx(1534,163,sub,21,gray,anchor='end')
    rule(66,968,1468)
    tx(66,1007,'北魏洛阳文献地图   /   研究图 1.0　 ·　 平面复原与二维图像校核',17,gray)
    tx(1534,1007,'%02d     /     25'%(len(pages)+1),18,ink,True,anchor='end')
    outline.append([1,name,len(pages)+1])
def end():
    pages.append(''.join(b)+'</svg>')
def addlink(x,y,w,h,url):links[-1].append((x,y,w,h,url))
def scaled(x,y,w,h,X,Y,W,H,draw):
    z=min(w/W,h/H);ox=x+(w-W*z)/2-X*z;oy=y+(h-H*z)/2-Y*z
    cid='area'+str(len(b))
    b.append(f'<defs><clipPath id="{cid}" clipPathUnits="userSpaceOnUse"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#{cid})"><g transform="translate({ox} {oy}) scale({z})">')
    draw()
    b.append('</g></g>')
def artwork(k,x,y,w,h):
    fn=R/'draw'/(k+'.svg')
    px=590 if w<600 else 1800
    image=W/(k+'-'+str(px)+'-'+hashlib.sha256(fn.read_bytes()).hexdigest()[:9]+'.jpg')
    if not image.is_file():
        png=subprocess.check_output(['inkscape',str(fn),'--export-background='+paper,'-w',str(px),'--export-type=png','--export-filename=-'],stderr=subprocess.PIPE)
        subprocess.run(['convert','png:-','-strip','-sampling-factor','4:2:0','-quality','86',str(image)],input=png,check=True)
    enc=base64.b64encode(image.read_bytes()).decode()
    b.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/jpeg;base64,{enc}" preserveAspectRatio="xMidYMid meet"/>')
def overlay(x,y,w,h,mode,preset,view=(0,0,1672,941)):
    src=(R/'data/registration.svg').read_text()
    rect(x,y,w,h,'#f4f0e2',line)
    def draw():
        if mode:
            fn=R/'ref'/('view.png'if mode=='view'else'home.webp')
            buf=subprocess.check_output(['convert',str(fn),'-strip','-quality','87','jpeg:-'])
            enc=base64.b64encode(buf).decode()
            b.append(f'<image x="0" y="0" width="1672" height="941" xlink:href="data:image/jpeg;base64,{enc}" opacity=".62"/>')
        if view[1]+view[3]>942:b.append('<rect width="1672" height="941" stroke="#928166" stroke-dasharray="9 9" fill="none" stroke-width="2"/>')
        def toggle(m):
            return m[0].replace(' style="display:none"','').replace('>',('>' if m[1]in preset else ' style="display:none">'))
        s=re.sub(r'<g id="l-([^"]+)"[^>]+>',toggle,src)
        b.append('<g stroke-linecap="round" stroke-linejoin="round" font-family="DejaVu Sans,Noto Sans CJK SC">'+s[s.index('<g id='):s.rindex('</svg>')]+'</g>')
    scaled(x,y,w,h,*view,draw)
globalmap=['walls','roads','water','details']
def label(x,y,name,txt,width=340,sz=20):
    tx(x,y,name,23,red,True,True)
    return para(x,y+40,txt,width,sz)
def legend(y):
    for x,c,t in [(68,'#c1401f','画面读点'),(242,ink,'研究投影'),(407,violet,'候选位置')]:
        dot(x+9,y-7,c,9);tx(x+28,y,t,19,dark)
    tx(588,y,'线段只表示两种位置的差。画幅上方为北，右方为东。',18,gray)
for j,mode in enumerate(['view','home']):
    page('R35.1    /    空 间 校 核　0'+str(j+1),'写实第三稿与全城平面'if not j else'首页原图与全城平面','同一地面投影　·　自南向北　·　原幅 1672 × 941')
    overlay(66,211,1135,639,mode,globalmap+['fit',mode+'-check',mode+'-scenario'])
    legend(899)
    tx(66,937,'白环十字取首页定框点。紫色虚线仅示宣阳门和浮桥候选，南端在当前方案中超出原幅。',17,gray)
    if not j:
        label(1234,245,'最明显的是殿门间距','太极殿与阊阖门在画面上下相隔 193 像素。按同一框架投影，相隔约 77 像素。',300)
        label(1234,470,'寺塔保留在路西','从宫门向西量到塔基，图上是 91 像素，投影约 70 像素。两者的南北距离接近。',300)
        label(1234,690,'先调整宫内进深','对齐阊阖门后，太极殿仍差约 116 像素。可先改殿门间距，再校院落和门阙。',300)
    else:
        label(1234,245,'怎样固定视角','以首页北部两处墙角及横街两端定框。城墙原有转折，不把它拉直迁就画面。',300)
        label(1234,465,'另选四点复核','殿心、宫门、塔基和寺南门不参与定框。它们在首页的均方根差约 85 像素，第三稿约 87 像素。',300)
        label(1234,711,'两图不能相互作证','首页和第三稿有共同的取景与构图。标出的偏差属于画面关系，不能换算成古址移动量。',300)
    end()
page('R35.1    /    空 间 校 核　03','从宫前横街到洛水','局部放大　·　同一坐标系　·　分别检查')
overlay(66,218,710,445,'view',['walls','details','roads','view-check'],(510,207,643,403))
overlay(817,218,717,445,'view',['water','roads','view-scenario'],(380,548,771,479))
label(66,717,'宫城与永宁寺','内城横街在图上近乎水平。地面投影中宫门偏西，塔与门南北相距约 102 像素。第三稿寺门门槛比塔基低 30 像素，投影为 17 像素。若以寺南垣通口代替门槛，读点会变动约 14 像素。',697,21)
label(817,717,'宣阳门与永桥候选','从图中北桥头走向南桥头，向右约 22 像素。岸线在原图轴路两侧分笔保留。紫线连接画面点和候选位置，不表示桥身。灰虚线是原画框下缘，南岸在画外的结论随投影而变。',700,21)
end()
page('R35.1    /    空 间 校 核　04','全城二维透视底稿','含画外范围　·　保留路水断口　·　每格 500 项目米')
overlay(66,201,1468,655,None,globalmap+['pins','grid','trees','houses','gaps'],(-340,-46,2520,1710))
tx(66,897,'灰框为首页原画幅。青黑为墙线，赭为道路，蓝为水线，紫色为候选或断口。绿色及浅褐色小块为 R32 试排。',20,dark)
tx(66,937,'图上 62 段道路、26 笔水线和 24 组断口沿用上版选择。外郭未据假定边界闭合。全量坐标与未定位置目录见工程。',18,gray)
end()
page('R35.1    /    空 间 校 核　05','十一处地面参照','原点在左上　·　向右、向下为正　·　单位为像素')
X=[82,286,418,658,891,1108,1341]
rect(66,206,1468,55,ink)
for x,t in zip(X,['对象','用途','首页读点','第三稿读点','投影坐标','第三稿 Δx / Δy','读点半径']):tx(x,242,t,20,paper,True)
for i,z in enumerate(C['points']):
    y=261+47*i
    if i%2==0:rect(66,y,1468,47,'#eceadc')
    fmt=lambda s:'   /   '.join(str(round(n))for n in s)
    v=[z['name'],dict(fit='定框',check='复核',scenario='候选')[z['role']],fmt(z['home']),fmt(z['observed']),fmt(z['projected']),'   /   '.join('%+.1f'%x for x in z['delta_observed']),'±'+str(z['reader']['uncertainty'])]
    for x,t in zip(X,v):tx(x,y+32,t,20,violet if i>7 else ink if i>=4 else dark,x==82)
rule(66,780,1468)
para(66,823,'差值按未取整坐标计算，等于投影位置减去第三稿读点。第二次独立读点给出的是识别轮廓的主观半径。两处转角与横街两端仅是形态对应，没有共同实测控制点。',1420,21)
tx(66,929,'四个复核点与三个候选点分开统计。坐标、读点依据、重算差值和投影敏感度均保存在 frame.json 和 residuals.csv。',18,gray)
end()
page('R35.1    /    空 间 校 核　06','换一种投影再检查','独立复算　·　候选点不参与定框和误差统计')
rect(66,212,1468,53,ink)
for x,n in zip([87,450,746,1020,1270],['配准方法','四点均方根差','太极殿 Δx / Δy','塔基 Δx / Δy','桥南端纵坐标']):tx(x,247,n,21,paper,True)
for i,v in enumerate([['约束透视 · 主方案','87.10 px','−72 / +100','−58 / −15','969'],['八参数平面单应','75.97 px','−58 / +99','−46 / −9','981'],['六参数仿射','86.54 px','−71 / +102','−52 / −25','889']]):
    for x,n in zip([87,450,746,1020,1270],v):tx(x,309+i*66,n,22,dark)
    rule(66,329+i*66,1468)
label(66,525,'反复出现的差别','三种配准下，殿门纵距都在 74 至 78 像素。若只平移主方案让阊阖门重合，宫殿纵距不变，四个定框点在第三稿上的均方根差却从约 9 像素增至 81 像素。',677,21)
label(820,525,'随取景变化的差别','四个轮廓点各向上下左右移 6 像素，重算 256 组单应变换。桥南端有 228 组落在画外。这里只比较假设，不代表桥位出现的概率。',696,21)
label(66,746,'两套量距口径并存','母框上殿心、门址参照点相距约 574 米。洛阳市考古研究院介绍的两遗址间距约 460 米。尚需核对测距端点和图源比例，不将两数平均或据此移动遗址。',677,21)
addlink(66,741,680,175,'https://lykgyjy.museumcloud.com.cn/xueshu/739.html')
label(820,746,'地势另读','QGIS 保留原 23 张表，另存画幅、读点与试排等图层。网站附三条现代地表剖面，便于比较北部山地与谷地起伏。投影只处理地面，不推算古代地面标高。',697,21)
end()
page('R35.2    /    图 谱 索 引','七类建筑，十三张图','宫殿　城门　佛寺　园宅　民居　市肆　城郊')
for i,t in enumerate(T):
    x=66+(i%4)*367;y=210+(i//4)*186
    artwork(t['id'],x+4,y,340,142)
    tx(x+180,y+166,'%02d　%s'%(i+1,t['title']),18,ink,True,anchor='middle')
    addlink(x,y,350,177,i+7)
tx(487,828,'读图次序',22,red,True)
para(487,866,'先读台基、柱网与交通，再读屋顶轮廓。各图放大倍率不同。A 为遗址或原图约束，B 为文献或研究解释，C 为可调整的方案，D 为不定址的匿名组合。点击图形可跳转。',1000,19)
end()
for i,t in enumerate(T):
    k=t['id'];page('R35.2    /    '+t['group']+'　%02d'% (i+1),t['title'],'构件依据　'+t['level'])
    rule(66,199,1468)
    artwork(k,49,221,1092,640)
    y=268
    for h,t0 in zip(['看图','依据','限度'],t['text']):
        y=label(1150,y,h,t0,380,20)+42
    assert y<1030,(k,y)
    tx(66,867,'图 %02d　 /　 '%(i+1)+{'tower':'正立面与构造分图　·　各分图不共用比例','cloister':'门、房、廊分图　·　相对位置仅为排版'}.get(k,'局部示意　·　各图独立取景　·　无统一比例尺'),18,gray)
    matches=[s for s in S if k in s['types']]
    tx(66,923,'依据',19,red,True)
    for j,s in enumerate(matches):
        x=137+j*74;tx(x,923,s['id'],18,ink,True);addlink(x-3,892,67,43,20+int(s['id'][1:])//5-(int(s['id'][1:])%5==0))
    tx(1534,923,'返回图谱索引    ↗',18,ink,anchor='end');addlink(1300,887,234,55,6)
    end()
for n in range(5):
    page('R35.2    /    参 考 资 料　0'+str(n+1),'文献与考古依据　'+['一','二','三','四','五'][n],'点击题名查看原文或书目　·　引文均作摘要')
    for j,s in enumerate(S[5*n:5*(n+1)]):
        x=66;y=211+j*149;rule(x,y,1468)
        tx(x,y+39,s['id'],21,red,True);tx(x+78,y+39,s['title']+'   ↗',22,ink,True,True)
        tx(1534,y+39,s['locator'][:32],16,gray,anchor='end')
        addlink(x+65,y,1110,54,s['url'])
        end1=para(x+78,y+81,s['supports'],838,18,dark,27)
        end2=para(1025,y+81,s['limit'],503,18,red,27)
        assert max(end1,end2)-y<188,(j,n,end1-y,end2-y)
    end()
def export(j):
    s=pages[j].encode('utf8');f=W/(str(j+1).zfill(2)+'-'+hashlib.sha256(s).hexdigest()[:10])
    f.with_suffix('.svg').write_bytes(s)
    pdf=f.with_suffix('.pdf')
    if not pdf.exists():
        subprocess.run(['inkscape',str(f.with_suffix('.svg')),'-o',str(pdf)],check=True,stderr=subprocess.PIPE)
    return pdf
if __name__=='__main__':
    assert len(pages)==25
    final=fitz.open()
    with concurrent.futures.ThreadPoolExecutor(4)as pool:
        for v in pool.map(export,range(len(pages))):
            with fitz.open(v)as x:final.insert_pdf(x)
    for i,items in enumerate(links):
        for x,y,w,h,v in items:
            rect0=fitz.Rect(x*.75,y*.75,(x+w)*.75,(y+h)*.75)
            final[i].insert_link(dict(kind=fitz.LINK_URI,uri=v,**{'from':rect0}) if isinstance(v,str)else dict(kind=fitz.LINK_GOTO,page=v,to=fitz.Point(0,0),**{'from':rect0}))
    final.set_toc(outline);final.set_metadata({'title':'北魏盛时洛阳 | 全城空间校核与建筑图谱 · R35.1—R35.2','author':'北魏洛阳文献地图','subject':'二维研究图 · 516—528'})
    import unicodedata
    for pg in final:
        for fnt in pg.get_fonts():
            key=final.xref_get_key(fnt[0],'ToUnicode')[1]
            if key=='null':continue
            cid=int(key.split()[0])
            def canon(m):
                a=int(m[2],16)
                s=unicodedata.normalize('NFKC',chr(a)) if 0x2e80<=a<0x3000 else ''
                return m[1]+'<%04x>'%ord(s) if len(s)==1 else m[0]
            final.update_stream(cid,re.sub(r'(<[a-f0-9]{4}> )<([a-f0-9]{4})>',canon,final.xref_stream(cid).decode()).encode())
    final.save(R/'atlas.pdf',garbage=4,deflate=True,clean=False,no_new_id=True,use_objstms=1)
    print('pages',len(final),(R/'atlas.pdf').stat().st_size)
