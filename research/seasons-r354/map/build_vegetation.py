#!/usr/bin/env python3
"""Generate the R35.4 vegetation index from the R35.1 archive and R35.3 map."""
import argparse, hashlib, json, csv, collections
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
URL = 'https://mechgouki.github.io/luoyang-city/'
LJ = 'https://zh.wikisource.org/wiki/洛陽伽藍記/卷'
CANVAS = (1920,1160)
EXTENT = (42,138,1100,930)
# (page x of X=0, page y of Y=0, pixels per plan unit)
R32_HASH = '264346fd9100190a39ed29d127a16d43ef97dee4cb5e5d6cabe68ac900337b1b'
PLAN = (532,370,.1)
PALACE = (1081,150,.413)
TEMPLE = (1588,-1048,.924)
PANEL = {'city':EXTENT,'palace':(1180,222,329,390),'temple':(1540,222,338,390)}
def uv(pair,transform=PLAN):
    x,y,s=transform
    return (x+pair[0]*s,y-pair[1]*s)
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(obj):return json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
WALL=['geo-inner-wall-aboveground','geo-inner-wall-underground','geo-palace-walls','geo-jinyong-bing-wall','geo-yongning-temple-walls']
TEXT=[
('n_guangfeng','光风园','苜蓿','五','禅虚寺条后，旧宣武场','苜蓿见于园中，保留低草层，未推为全北郊的作物。','herb'),
('ic_baiguo','华林园 · 百果园','分林植果','一','华林园、景阳山南','所举仙人枣与桃均有待霜的描述。早秋不绘成满园熟果，不将园树移入前朝。','fruit'),
('ic_yijing_well','义井里北门','桑荫与甘井','一','义井里北门外','桑荫下设井供歇脚饮水。不能据此给铜驼街的宅院定名。','broad'),
('v2_zhengshi','正始寺','松、柽与枳','二','正始寺','僧房对林，树木古称依文献保留，不把枳解作成片食用果树。','pine'),
('v3_jingming','景明寺','池中萑蒲、菱藕','三','景明寺三池','池水植物限制在静水环境，主河不沿用这套组合。寺池不定边线。','reeds'),
('v3_qintaigong_w','秦太上公西寺','临水林木','三','秦太上公二寺','两寺同述临水树荫，借西寺的候选图签读方位，不按岸线连画。','broad'),
('li_guide','洛南四夷里','巷槐与庭树','三','永桥南四馆四里','四里同用一个候选签，所述槐荫为该段里巷景象。不将四里拆成有边界的宅区。','broad'),
('w_shouqiu','寿丘里园宅','桃李与竹柏','四','寿丘里','园宅用落叶乔木和常绿竹柏做层次。桃李夏绿不表示早秋仍开花。','pine')]
SCENES=[
('太极殿','前庭开敞，树在侧院','D','宫城东西侧林地复用 R32 P-GROVE 试排，不引入华林园的果林。',None),
('阊阖门','留出门道和横街','D','宫门两翼参照 G-YARD 试排，阙前水线待核。',None),
('永宁寺','门外槐，阶前竹草','B','卷一永宁寺记栝、柏、椿、松及丛竹香草，另记门外青槐。R32 仅给院内高低层示例，未补门外株位。','一'),
('铜驼街','院落疏密相间','D','街两侧宅院只表现匿名园宅和普通院落差别，不沿路连续植树。',None),
('洛阳大市','铺前留出通路','D','卷四给出大市与西北土山鱼池关系，不能据此定位池岸或推定市内成排行道树。','四'),
('永桥与洛水','滩地开敞，林木有断续','D','桥南里巷和北岸寺林分读。过河方案不用于补齐古岸。','三')]
HAB=[
('北邙远山','疏林 · 草坡','仅示远山层次。光风园苜蓿、北郊寺林均不外推为全山植被。'),
('郊外田畴','青黄相间','以不同熟度示例早秋旱作田，不定作物种类、播期或田界。'),
('河岸高处','断续树荫','树下可见低草，保留通行空隙。寺林不能外推成整条岸林。'),
('低滩与水面','裸滩 · 浅草','留出裸滩、舟行与主水面。静水菱藕不沿洛水铺开。')]
def collect(project,index):
    with ZipFile(project) as z:
        part={k:z.read('rebuild/inputs/'+k+'.json') for k in ['land','anchors','plan','paint']}
        p,a,paint,land=[json.loads(part[k]) for k in ('plan','anchors','paint','land')]
    r=json.loads(index.read_text())
    assert r['version']=='R35.3' and r['sources']['project_sha256']==sha(project.read_bytes())
    assert r['ground']==p['frame'] and p['frame']['new_field_coordinates']==0
    assert sha(part['land'])==paint['source_hashes']['landscape-r32/study.json']
    for k,v in r['anchors'].items():
        assert v['world']==(p['segments']['R01-P02']['world'][2] if k=='R01-P02/2' else a[k]['world'])
    assert len(r['anchors'])==17 and len(p['gaps'])==24
    assert [z['id'] for z in r['zones']]==['01','02','03','04','05','06']
    places=[]
    for k,title,plants,word,item,meaning,glyph in TEXT:
        obj=p['catalog'][k]
        assert obj['placement_group']=='candidate' and obj['label_xy'] is not None
        aliases=['li_guizheng','li_guide','li_muhua','li_muyi'] if k=='li_guide' else [k]
        assert all(p['catalog'][j]['label_xy']==obj['label_xy'] for j in aliases)
        places.append(dict(id=k,label=title,vegetation=plants,location_grade='C',text_grade='B',glyph=glyph,
                           world=obj['label_xy'],source='《洛阳伽蓝记》卷'+word+'，'+item,text_url=LJ+word,
                           source_ref=obj['source_ref'],catalog_ids=aliases,limit=meaning))
    scenes=[]
    for z,(label,action,grade,why,chapter) in zip(r['zones'],SCENES):
        k=z['focus'];v=r['anchors'][k]
        scenes.append(dict(id=z['id'],label=label,design=action,explanation=why,vegetation_grade=grade,focus=k,
                           world=v['world'],location_grade=v['grade'],gaps=z['gaps'],text_url=LJ+chapter if chapter else None,
                           link='../index.html#'+z['id']))
    P=land['placements']
    counts=collections.Counter(x['kind'] for x in P)
    assert counts==dict(broad=271,pine=89,bamboo=25,herb=34,roof=55)
    assert len({x['id'] for x in P})==474
    for row in P:
        assert row['grade']==('B' if row['layer']=='mass' else 'D')
        key='temple' if row['group'].startswith('T-') else 'palace'
        x,y,w,h=PANEL[key]
        for v in row['footprint']:
            u,t=uv(v,TEMPLE if key=='temple' else PALACE)
            assert x<=u<=x+w and y<=t<=y+h,(row['id'],u,t)
    lines=dict(roads=paint['roads'],water=[n for n in paint['water'] if n['kind']!='luo_fill'],
               walls=WALL,cross='S26-YONG-CROSS')
    meta=dict(version='R35.4',season='初秋合成情景',period=[516,528],source_frame=p['frame'],
        source=dict(qgis=URL+'study-r35/data/QGIS.zip',qgis_sha256=sha(project.read_bytes()),
                    index=URL+'quarters-r353/map/index353.json',index_sha256=sha(index.read_bytes()),
                    source_files={'rebuild/inputs/'+k+'.json':sha(raw) for k,raw in part.items()}),
        canvas=CANVAS,panels=PANEL,projection=dict(rule='u = x0 + X × s；v = y0 − Y × s。X、Y 为图面米，u、v 为 SVG 用户坐标。',city=PLAN,palace=PALACE,temple=TEMPLE),
        grades=dict(A='既有来源图点或道路原笔',B='文献关系或相对尺度',C='项目方位候选',D='可关的试排或景观假设'),
        scenes=scenes,text_locations=places,unlocated_habitats=[dict(name=n,caption=c,reason=t,grade='D',world=None) for n,c,t in HAB],
        background=lines,all_gaps=p['gaps'],r32=dict(source=URL+'landscape-r32/placements.csv',placements_sha256=R32_HASH,original_season=land['season'],
            count=len(P),kinds=dict(counts),groups=dict(collections.Counter(v['group'] for v in P)),
            reuse='沿用原稿平面位置，不沿用初夏色调。图元不作历史计数。',id_lookup='SVG data-r32 与 R32 的 id 同名，完整数据见 QGIS.zip 中 rebuild/inputs/land.json 的 placements。'),
        changes=dict(new_plant_coordinates=0,new_field_points=0,new_water_links=0,additional_territorial_boundaries=0))
    return meta,p,P

INK='#173d3b';GREEN='#335f50';MUTED='#4c645f';RUST='#a04327';WATER='#31788a';SAGE='#638057'
PAPER='#fcfaf2';MAP='#f6f4e9';GOLD='#ae773e';FINE='#c1ccbc';LEAF='#809652';PINE='#26594e';HERB='#c5ad56'
def pts(p):return ' '.join(f'{x:.3f},{y:.3f}' for x,y in p)
def path(p,color,w=1,dash='',attrs=''):
    style=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{pts(p)}" stroke="{color}" stroke-width="{w}" fill="none"{style} {attrs}/>'
def box(x,y,w,h,c,s='none',more=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{s}" {more}/>'
def text(x,y,s,size=20,c=INK,cls='',align='start'):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{c}" class="{cls}">{escape(s)}</text>'
def circle(x,y,r,c,stroke='none',w=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{w}"/>'
def poly(p,color,stroke='none',w=1):
    return f'<polygon points="{pts(p)}" stroke="{stroke}" stroke-width="{w}" fill="{color}"/>'
def group(id_,label,seq,attrs=''):
    return f'<g id="{id_}" inkscape:groupmode="layer" inkscape:label="{label}" {attrs}>\n'+'\n'.join(seq)+'\n</g>'
def scene_link(z,body):
    return f'<a tabindex="0" href="{z["link"]}" aria-label="{z["id"]} {z["label"]}"><title>查看{z["label"]}鸟瞰</title>{body}</a>'
def marker(q,grade):
    x,y=q
    if grade=='C':
        return poly([(x-7,y),(x,y-7),(x+7,y),(x,y+7)],PAPER,RUST,2.5)
    return circle(x,y,6.6,INK,'white',2.5)
def snippet(x,y,key,s=1):
    return f'<use xlink:href="#{key}" transform="translate({x} {y}) scale({s})"/>'
def icons():
    v=[]
    v.append('<g id="broad">'+circle(-10,-18,11,'#839d65')+circle(11,-19,10,'#486656')+circle(-1,-27,14,'#6b8e5d')+path([(0,0),(0,-18),(-8,-24)],'#62573f',2.4)+path([(0,-9),(10,-21)],'#62573f',2.1)+'</g>')
    v.append('<g id="pine">'+path([(0,0),(0,-18)],'#554f39',2.2)+poly([(-14,-8),(-6,-18),(-12,-17),(-4,-28),(-9,-26),(0,-46),(10,-24),(5,-26),(13,-16),(7,-17),(15,-7)],PINE)+poly([(0,-46),(-9,-26),(-5,-28),(-12,-17),(-6,-18),(-14,-8),(0,-8)],'#4b7c64')+'</g>')
    v.append('<g id="fruit">'+snippet(0,0,'broad')+''.join(circle(a,b,2.6,'#ceb461') for a,b in [(-14,-16),(-6,-30),(2,-21),(10,-12),(6,-33)])+'</g>')
    v.append('<g id="herb">'+''.join(path([(0,0),(.25*a,b*.75),(a,b)],SAGE if n%2 else LEAF,3) for n,(a,b) in enumerate([(-15,-14),(-10,-23),(-2,-29),(9,-22),(16,-15)]))+'</g>')
    v.append('<g id="reeds">'+snippet(-3,-1,'herb')+path([(-8,-2),(-9,-32)],SAGE,2)+path([(-9,-25),(-9,-35)],GOLD,4)+path([(3,-4),(4,-39)],SAGE,2)+path([(4,-28),(4,-38)],GOLD,4)+path([(-20,-2),(18,-2)],WATER,2)+'</g>')
    v.append('<g id="grain">'+path([(0,0),(1,-33),(8,-37)],GOLD,1.8)+poly([(1,-34),(7,-42),(16,-40),(16,-36),(7,-36)],'#c5a44e')+poly([(0,-12),(-8,-26),(-1,-21)],LEAF)+poly([(0,-6),(10,-24),(2,-16)],SAGE)+'</g>')
    v.append(v[-1].replace('id="grain"', 'id="green"').replace('#c5a44e', LEAF).replace(GOLD,SAGE))
    return '\n'.join(v)


def map_body(meta,p):
    out=[]
    def seg(k):return [uv(a) for a in p['segments'][k]['world']]
    def named(k,body):return f'<g data-line="{k}"><title>{escape(p["segments"][k]["name"])}</title>{body}</g>'
    # Light wash terminates at each pair of drawn strokes; it cannot bridge the gap over the ferry.
    out.append(group('wash','D · 洛水两组岸笔间的浅色示意',[
        poly(seg('S26-LUO-N'+x)+seg('S26-LUO-S'+x)[::-1],'#d4e5e0') for x in ['W','E']]))
    grid=[path([uv((x,-8000)),uv((x,3000))],'#dbdfcf',.85) for x in range(-4000,6400,1000)]
    grid.extend(path([uv((-5000,y)),uv((6500,y))],'#dbdfcf',.85) for y in range(-6000,3000,1000))
    out.append(group('matrix','母框网格 · 每格 1000 图面米',grid))
    roads=[];axis=[];walls=[];water=[];south=[]
    for k in meta['background']['roads']:
        if k.startswith('S26-'):south.append(named(k,path(seg(k),GOLD,2.4,'6 5')))
        elif k.startswith(('R01','R02')):axis.append(named(k,path(seg(k),'#ae643c',3)))
        else:roads.append(named(k,path(seg(k),'#b59a70',1.9,'' if k.startswith('R0') else '8 4')))
    south.append(named('S26-YONG-CROSS',path(seg('S26-YONG-CROSS'),RUST,3.5,'6 4')))
    for d in meta['background']['water']:
        k=d['key']
        water.append(named(k,path(seg(k),WATER,2.25 if 'bank' in d['kind'] else 1.9,'8 4' if d['grade']=='C' else '')))
    for k in WALL:
        for i,z in enumerate(p['features'][k]['geometry']['coordinates']):
            walls.append(path([uv(q) for q in z],'#456665',3.8 if 'inner' in k else 2.3,'6 4' if 'underground' in k else '',f'data-base="{k}/{i}"'))
    for k,title,seq in [('roads','旧道路笔段',roads),('axis','横纵街道',axis),('water','水系与候选岸线',water),('walls','城墙、宫墙与寺墙',walls),('travel','C · 过河与接线方案',south)]:
        out.append(group(k,title,seq))
    return out

def orient():
    return [
        text(81,182,'北 邙 方 向',21,MUTED,'serif halo'),
        text(81,212,'远山林草见右下示意',17,MUTED,'halo'),
        text(1085,181,'北',20,INK,'serif halo','middle'),
        poly([(1085,194),(1070,235),(1085,224)],INK),
        poly([(1085,194),(1100,235),(1085,224)],'#84968a'),
        text(130,321,'西 郭',24,'#878564','serif halo'),
        text(1038,342,'东 郭',24,'#878564','serif halo'),
        text(292,728,'洛　水',24,WATER,'serif halo','middle'),
        text(922,938,'洛　水',24,WATER,'serif halo','middle'),
        text(85,986,'图面米',17,MUTED,'halo'),
        text(558,648,'宣阳门方向',17,RUST,'halo','end'),
        text(558,676,'位置待核',16,MUTED,'halo','end'),
        text(85,1019,'0',16,MUTED,'halo','middle'),
        text(185,1019,'1000',16,MUTED,'halo','middle'),
        text(285,1019,'2000',16,MUTED,'halo','middle'),
        box(85,1028,100,9,INK),box(185,1028,100,9,PAPER,INK),
        text(1104,1021,'一格千图面米',18,MUTED,'halo','end'),
        text(1104,1049,'候选线端保持断开',18,MUTED,'halo','end')
    ]
def leaders(points,col):
    return path(points,MAP,5.4)+path(points,col,1.45)
def labels(d):
    out=[]
    # Page offsets for labels only. All targets come from the inherited ground records.
    places=[
        (329,207,[(467,216),(545,216)]),
        (819,297,[(807,305),(769,305)]),
        (853,427,[(842,430),(798,430),(704,471)]),
        (884,516,[(865,522),(822,522)]),
        (853,699,[(843,709),(772,709)]),
        (853,783,[(839,793),(747,793)]),
        (283,962,[(444,971),(474,971)]),
        (85,405,[(226,414),(236,414)])
    ]
    for z,(x,y,points) in zip(d['text_locations'],places):
        q=uv(z['world'])
        link=f'<g data-catalog="{z["id"]}"><title>{escape(z["source"]+"　"+z["limit"])}</title>'
        body=leaders(points+[q],GREEN)
        body+=snippet(x+17,y+26,z['glyph'],.84)
        body+=text(x+45,y,z['label'],21,INK,'serif halo')
        body+=text(x+45,y+28,z['vegetation'],18,GREEN,'halo')
        out.append(link+body+marker(q,'C')+'</g>')
    prefix=group('plant-reading','B · 文献所记植被，C · 位置用已有图签',out)
    out=[]
    pos=[
        (255,343,[(449,343),(487,343)]),
        (307,415,[(481,415),(519,415)]),
        (285,543,[(456,543),(508,543)]),
        (789,626,[(758,626),(689,626)]),
        (106,634,[(289,634),(315,634)]),
        (258,881,[(492,881),(538,881)])]
    for z,(x,y,points) in zip(d['scenes'],pos):
        q=uv(z['world'])
        out.append(leaders(points+[q],RUST))
        body=box(x-22,y-31,206 if z['id']!='06' else 237,64,MAP,'none','fill-opacity="0" pointer-events="all"')
        body+=circle(x,y,21,RUST if z['id']>'04' else INK,PAPER,2)
        body+=text(x,y+7,z['id'],19,'white','num','middle')
        body+=text(x+34,y-1,z['label'],24,INK,'serif halo hover')
        body+=text(x+34,y+25,z['design'],17.5,MUTED,'halo')
        out.append(marker(q,z['location_grade']))
        out.append(scene_link(z,body))
    return [prefix,group('studies','六幅画意图索引 · 连线仅为引线',out)]
def detail(key,p,P):
    is_t=key=='temple';tr=TEMPLE if is_t else PALACE
    u=lambda z:uv(z,tr)
    def points(k):return p['features'][k]['geometry']['coordinates']
    src=[];plans=[];annex=[];trees=[];ground=[]
    if is_t:
        for k,v in p['features'].items():
            if not k.startswith('r11-yongning-YN11-'):continue
            ps=v['geometry']['coordinates']
            if v['geometry']['type']=='Polygon':
                pts_=[u(a) for a in ps[0]]
                if 'FOUNDATION' in k:src.append(path(pts_,'#968367',1.4,'4 4'))
                else:src.append(poly(pts_,'#a56549' if 'GATE' not in k else '#c4865a',PAPER,.6))
            if v['geometry']['type']=='LineString':
                pts_=[u(a) for a in ps]
                src.append(path(pts_,WATER if 'DITCH' in k else INK if 'WALL' in k or 'CORNER' in k else '#a68860',2.6 if 'WALL' in k else 1.4))
    else:
        for k in ['r11-taiji-scale','r11-gate3-surviving-scale','r11-gate2-scale','r11-changhe-gate-main-base']:
            src.append(poly([u(v) for v in points(k)[0]],'#a56549',PAPER,.3))
        for side in ['west','east']:
            src.append(path([u(v) for v in points('r11-changhe-gate-'+side+'-que')],RUST,1.9))
        for pts_ in points('geo-palace-walls'):src.append(path([u(z) for z in pts_],INK,2.1))
        for k,v in p['segments'].items():
            if k.startswith(('R01-P','R02-P')):src.append(path([u(z) for z in v['world']],'#b18b56',1.75))
    typ={'roof':'屋址试样','pine':'常绿针叶类','broad':'阔叶类','herb':'低草','bamboo':'丛竹'}
    for item in P:
        if item['group'].startswith('T-')!=is_t:continue
        x,y=u((item['x'],item['y']))
        r=tr[2]*item['w']/2; k=item['kind']
        if k=='roof':
            body=poly([u(v) for v in item['footprint']],'#a36447' if item['layer']=='mass' else '#b4b4a4')
            seq=plans if item['layer']=='mass' else annex
        else:
            col={'broad':LEAF,'pine':PINE,'herb':HERB,'bamboo':'#499885'}[k]
            if k=='bamboo':body=poly([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],col)
            else:body=circle(x,y,r,col)
            seq=trees if item['layer']=='tree' else ground
        seq.append(f'<g data-r32="{item["id"]}"><title>{item["id"]}　{typ[k]} · {item["grade"]}</title>{body}</g>')
    out=[group(key+'-source','图源边线与基址尺度片',src)]
    for kind,title,items in [('plan','B · 两堂尺度片',plans),('annex','D · 匿名附屋',annex),('tree','D · 树冠',trees),('low','D · 竹草图元',ground)]:
        if items:out.append(group(key+'-'+kind,title,items))
    # Compact local scale, with all widths given in project plan units.
    x0,y0,w,h=PANEL[key]
    val=50 if is_t else 100
    left=x0+17;right=left+val*tr[2];y=y0+23
    out += [path([(left,y-6),(left,y),(right,y),(right,y-6)],INK,1.6),
        text(right+8,y+3,str(val)+' 图面米',15,MUTED,'halo')]
    if is_t:
        out += [text(1716,431,'塔',16,PAPER,'serif','middle')]
    else:
        out += [text(1292,290,'太极殿',14.5,INK,'halo','middle'),text(1290,573,'阊阖门',16,INK,'halo','middle')]
    return [f'<g clip-path="url(#{key}-extent)">',*out,'</g>']

def strip():
    # Diagram only. None of these glyphs has a location in the map frame.
    seq=[path([(1182,844),(1877,844)],FINE,1.4)]
    s=[(1182,939),(1228,919),(1273,931),(1301,925),(1350,955),(1617,955),(1735,977),(1876,977)]
    seq+=[poly(s+[(1876,989),(1182,989)],'#e8dfc9'),
          path(s,'#9a9871',1.6),box(1765,973,111,16,'#acd1cf'),
          path([(1765,973),(1876,973)],WATER,1.8)]
    for x,y,k,r in [(1199,932,'broad',.75),(1217,925,'pine',.82),(1231,922,'pine',1),(1245,927,'broad',.91),(1284,928,'herb',.61),(1300,927,'pine',.8),(1315,936,'broad',.8),(1336,949,'herb',.62)]:
        seq.append(snippet(x,y,k,r))
    for i in range(13):
        seq.append(snippet(1368+i*11,955,'grain' if i%6<4 else 'green',.61+.1*(i%3)))
    for x,y,k,r in [(1530,955,'herb',.72),(1558,955,'broad',1.2),(1596,955,'broad',1.62),(1634,957,'broad',1.13),(1650,961,'herb',.7),(1674,966,'herb',.57),(1691,970,'herb',.38),(1719,974,'herb',.32)]:
        seq.append(snippet(x,y,k,r))
    for x,y,w in [(1777,980,33),(1826,982,22),(1852,979,15)]:
        seq.append(path([(x,y),(x+w,y)],PAPER,1.6))
    for (n,c,_),x in zip(HAB,[1265,1434,1597,1787]):
        seq+=[text(x,1022,n,20,INK,'serif','middle'),text(x,1053,c,17,MUTED,'','middle')]
    return group('habitats','D · 生态类型示意，不落坐标',seq)


def render(d,p,P):
    out=[f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1920" height="1160" viewBox="0 0 1920 1160" role="group" aria-labelledby="title354 desc354" stroke-linejoin="round">
<title id="title354">北魏洛阳初秋植被分区索引</title>
<desc id="desc354">左图北向，六个编号可打开鸟瞰图，八处古籍记录借候选图签说明植被。右侧放大宫城和永宁寺的匿名建筑、乔木与竹草，底部山野至河滩示意不设坐标。</desc>
<style>
@media screen{{svg:root{{width:100%;height:auto}}}}
text{{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif}}
.serif{{font-family:"Noto Serif CJK SC",SimSun,serif;font-weight:700}}
.halo{{paint-order:stroke;stroke:{MAP};stroke-width:7;stroke-linejoin:round}}
.num{{font-family:Georgia,"DejaVu Serif",serif;font-weight:700}}
a{{text-decoration:none;cursor:pointer}} a:hover .hover,a:focus .hover{{fill:{RUST}}}
</style><defs>""",icons()]
    for name,rect in PANEL.items():
        out.append(f'<clipPath id="{name}-extent">'+box(*rect,'white')+'</clipPath>')
    out += ['</defs>',box(0,0,*CANVAS,PAPER),
        box(42,34,6,73,RUST),
        text(67,51,'北 魏 盛 时 洛 阳   /   R35.4',18,RUST),
        text(64,105,'初秋植被分区索引',42,INK,'serif'),
        text(1139,58,'516 至 528 年　·　合成景象',20,MUTED,'','end'),
        text(1139,103,'选取图中编号，查看对应鸟瞰图',20,GREEN,'','end'),
        text(1180,58,'宫门与寺院的疏密',27,INK,'serif'),
        text(1180,103,'R32 树冠与附屋保留原位，植被按图元分类着色。',20,MUTED),
        path([(42,122),(1878,122)],INK,1.7),
        box(*EXTENT,MAP,FINE),
        '<g clip-path="url(#city-extent)">',*map_body(d,p),group('orientation','方向与比例',orient()),*labels(d),'</g>']
    for name,x,title,caption in [('palace',1180,'01 / 02　宫城与门前','175 处宫侧树冠　·　109 处门区树冠'),('temple',1540,'03　永宁寺院','76 处树冠　·　25 处竹丛　·　34 处草本')]:
        out += [text(x,171,title,24,INK,'serif'),text(x,205,caption,17,MUTED),box(*PANEL[name],MAP,FINE),*detail(name,p,P)]
    out.append(group('local-keys','局部试排图例',[
        circle(1191,648,8,LEAF),text(1209,655,'阔叶',18),
        circle(1283,648,8,PINE),text(1301,655,'针叶',18),
        poly([(1376,639),(1385,648),(1376,657),(1367,648)],'#499885'),text(1394,655,'竹丛',18),
        circle(1467,648,8,HERB),text(1485,655,'低草',18),
        box(1554,640,21,15,'#b4b4a4'),text(1583,655,'匿名附屋',18),
        box(1693,640,21,15,'#a56549'),text(1722,655,'基址与尺度片',18),
        text(1181,696,'474 个图元含 53 个匿名附屋、东西堂示意和 419 个植被图元。',19,INK),
        text(1181,731,'树冠、竹草及附屋位置均为试排，图元数量不表示历史株数。',19,INK),
        text(1181,766,'《洛阳伽蓝记》卷一记寺门外有槐，底稿未增补具体株位。',19,INK)]))
    out+= [text(1180,827,'从山坡到河滩',26,INK,'serif'),
           text(1878,827,'D　类型示意，未定位置与高程',18,MUTED,'','end'),strip(),
           path([(42,1088),(1878,1088)],INK,1.6)]
    out.append(group('legend','全城图例与证据等级',[
        marker((53,1125),'A'),text(71,1132,'A　图源参照',18),
        marker((219,1125),'C'),text(238,1132,'C　候选方位',18),
        snippet(413,1136,'broad',.66),text(437,1132,'B　文献植被',18),
        path([(605,1125),(642,1125)],'#456665',4),text(656,1132,'墙段',18),
        path([(738,1125),(775,1125)],'#b59a70',3),text(789,1132,'道路',18),
        path([(867,1125),(907,1125)],WATER,2.7,'7 4'),text(921,1132,'水系与候选岸线',18),
        text(1181,1132,'菱形只标方位，植物图符随文字摆放。全城保留 24 处断口。',18,MUTED)]))
    out.append('</svg>')
    result='\n'.join(out)+'\n'
    root=ET.fromstring(result)
    assert len({x.get('data-r32') for x in root.findall('.//*[@data-r32]')})==474
    assert len(root.findall('.//{*}a'))==6 and len(root.findall('.//*[@data-catalog]'))==8
    return result

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--project',type=Path,default=HERE.parents[1]/'study-r35/data/QGIS.zip')
    arg.add_argument('--index',type=Path,default=HERE.parents[1]/'quarters-r353/map/index353.json')
    arg.add_argument('--placements',type=Path,help='Optional R32 CSV, verified against the 474 records in the project')
    arg.add_argument('--check',action='store_true')
    opt=arg.parse_args()
    d,p,P=collect(opt.project,opt.index)
    if opt.placements:
        assert sha(opt.placements.read_bytes())==R32_HASH
        with opt.placements.open(encoding='utf-8-sig',newline='') as source:
            rows=csv.reader(source)
            next(rows)
            for a,b in zip(rows,P,strict=True):
                assert a[:5]==[b[k] for k in ('id','group','kind','layer','grade')]
                assert list(map(float,a[5:11]))==[b[k] for k in ('x','y','w','h','z','angle')]
                assert json.loads(a[11])==b['footprint']
    for ext,content in [('json',dump(d)),('svg',render(d,p,P))]:
        target=HERE/('vegetation.'+ext)
        raw=content.encode()
        if opt.check:assert raw==target.read_bytes(),target
        else:target.write_bytes(raw)
    print('R35.4 · 6 幅画、8 处文献图签、474 个既有试排图元、24 处断口。')
if __name__=='__main__':main()
