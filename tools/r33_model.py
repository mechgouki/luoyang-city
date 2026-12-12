"""The R33 drawing is a view of the R18 and R26 ledgers, never an edit to them."""
import csv
import io
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'research/plan-r33'
SITE = ROOT/'_site'
VERSION = 'plan-r33.3'
STUDY = '盛时洛阳全城平面与内城校核 1.0'
YN = 'r11-yongning-YN11-'
GROUP = {'source':'图源参照', 'candidate':'文献候选', 'unplaced':'未定位'}
SOURCES = {
    '序': ['杨衒之《洛阳伽蓝记》序，按四面门名及次序分列。正文的门数与列名有异，平昌、平城另记。','https://ctext.org/wiki.pl?chapter=226868&if=en&remap=gb'],
    '卷一': ['《洛阳伽蓝记》卷一城内，永宁、建中、长秋、瑶光、景乐等条。逐项页行见目录。','https://zh.wikisource.org/zh-hans/洛陽伽藍記/卷一'],
    '校本': ['范祥雍校注本，项目按 B12n0078 页行引证。补字、异说、旧址和后改寺分开处理。','https://tripitaka2.zensoul.org/B/B0078/1'],
    '门殿': ['钱国祥《汉魏洛阳故城居中宫城制度考》，2018。宫门形制、门阙与宫城中轴。','https://www.nopss.gov.cn/n1/2018/0704/c373410-30125781.html'],
    '殿址': ['洛阳市考古研究院《汉魏洛阳城宫城太极殿遗址》，2024。主殿位置与调查沿革。','https://lykgyjy.museumcloud.com.cn/xueshu/739.html'],
    '轴线': ['徐团辉《中国早期都城中轴线的形成与演进》，2024。门序、铜驼街、庙社与洛南。','https://www.nopss.gov.cn/n1/2024/1017/c458483-40341523.html'],
    '06a': ['《汉魏洛阳城遗址保护管理规划》图 06a，申遗材料 PDF 第 3457 页。遗存、路笔与门符。','https://whc.unesco.org/uploads/nominations/1442.pdf#page=3457'],
    '门图': ['申遗附录 37，PDF 第 1962 页。阊阖门基、三门道、阙基与地下基础。','https://whc.unesco.org/uploads/nominations/1442.pdf#page=1962'],
    '图11': ['李诗琪《北魏洛阳城空间研究》，2019，图 11。按原图笔端核对内外道路和城壕。','https://ygx.sxu.edu.cn/db/%E5%AD%A6%E4%BD%8D/D01923213.pdf'],
    '图3.6': ['张炜《略论北魏都城城市规划》，2012，图 3.6，PDF 第 33 页。洛水两岸和南向轴路。','https://ygx.sxu.edu.cn/db/%E5%AD%A6%E4%BD%8D/Y2146295.pdf#page=33'],
    '寺图': ['杭侃《〈洛阳伽蓝记〉慧嶷故事四论》，2025，第 61 页图二右。永宁寺门、塔、殿和沟路。','https://img.dpm.org.cn/Uploads/file/2026/03/03/1772531673ogEopWUYs218985.pdf#page=9'],
    '寺序': ['奈良国立文化财研究所《北魏洛陽城永寧寺址の調査》，1995，第 1 页。寺内南北次序。','https://repository.nabunken.go.jp/dspace/bitstream/11177/5227/1/AN00181387_1995_2_3.pdf#page=1'],
}
# One row per name, ordered clockwise within each face as specified in the table.
# Gate codes index the catalogue. An empty field never creates a point.
GATES = [
 ('北','daxia','大夏门','LR19','LR05a','R26-P73-V4N-1','北道在门北另有一次断笔。门南路到宫城西北一带，不能径接津阳方向。'),
 ('北','guangmo','广莫门','R07-P02','LR06a','R07-P01','门内道路向南折转。门北水笔分列两侧，北外郭处另有一处线尾。'),
 ('东','jianchun','建春门','LR16','LR07a','R04-P02','西对西城阊阖门。东壕北端与门外阳渠分两处核验，石桥不代替北面路口。'),
 ('东','dongyang','东阳门','LR17','LR08','R02-P02','西对西阳门，宫前横街经过宫门以南。东壕在门外道两侧分笔。'),
 ('东','qingyang','青阳门','LR12','LR09','R03-P02','又作清阳门。西对西明门。东壕南部受宅名遮叠，不能由空白推定桥长。'),
 ('南','kaiyang','开阳门','LR18','LR10','R06-P02','内道以景林寺条为方位参照。外道经明堂东，南垣与门洞留白。'),
 ('南','pingchang','平昌门','','LR11','R26-O25-W-1','原图另题平城门。保留异名，明堂西侧的外道不能确定门洞或门内道。'),
 ('南','xuanyang','宣阳门','LR13','LR14','R01-P03','宫门南向通路另见图 3.6。门名有据，旧候选点偏东，南垣与桥头均未闭合。'),
 ('南','jinyang','津阳门','R08-P02','TX26-T16','YN11-ROAD-JINYANG-W-P01','寺西有大道两缘，门外另有局部笔画。两者相隔，未据其延长线立门。'),
 ('西','ximing','西明门','LR12','LR01','R03-P02','向东对青阳门。西壕两段分别止于门道附近，西郭长分沟另查。'),
 ('西','xiyang','西阳门','LR17','LR02','R02-P02','向东对东阳门。西壕隔开内外两路的读图范围，壕口与桥形待核。'),
 ('西','changhe_west','西城阊阖门','LR16','LR03','R04-P02','向东对建春门。与宫城南门同名，所属城墙、朝向、街道各异。'),
 ('西','chengming','承明门','TX26-T23','LR04','R05-P05','金墉城前东西道的门名参照。西出仅见短段，北横道不延伸至东墙。')]
# M-coded points are never used as survey controls. Gate gap references are by road ID.
AXIS = [
 ('太极殿','geo-taiji-hall-reference','r11-taiji-scale','正殿留位置参照和约百米乘六十米的尺度片。东西堂分列两旁，未据景观稿补殿基。','殿址'),
 ('三号宫门','r11-gate3-surviving-scale','PC-Q20-G12 PC-F69-G3','常比定为端门。早期南半残存尺度片与两种门符分别展示，未定完整平面。','门殿'),
 ('二号宫门','r11-gate2-scale','PC-Q20-G03 PC-F69-G2','常比定为止车门。门前横街属于宫内道路，须与宫外横街区分。','门殿'),
 ('宫城阊阖门','r11-changhe-gate-main-base','r11-changhe-gate-passage-central','南面第一门，三门道与双阙分读。门基后坐，地下基础轮廓单列。','门图'),
 ('宫前横街','R02-P02','R01-P01 R01-P02','西阳门至东阳门。报告记丁字交会，纵三在此断笔。红圈表示两个笔端。','06a'),
 ('铜驼街','R01-P02','LR13 R26-P73-V3-1 R26-P73-V3-2','纵三分作三笔。以实际可读笔画复核道东、道西，文献御道不另画一条直线。','卷一'),
 ('永宁寺','geo-yongning-pagoda-reference',YN+'GATE-S '+YN+'BUDDHA-HALL','在御道西。南门、塔与佛殿由南向北，寺院是中轴旁证。','寺图'),
 ('宣阳门内外','R01-P03','S26-XUAN-APP LR13 LR14','南门处不接道。外道由复原图引入，不能从中轴反推南垣。','图11'),
 ('永桥北岸','S26-XUAN-APP','S26-YONG-CROSS','原图有遮挡，北岸两段止于轴路两侧。候选过河路段保留虚线。','图3.6'),
 ('永桥南岸','S26-YONG-CROSS','S26-SIYI-APP','过河段南端至洛南大道间留白。南北岸之间不绘桥墩。','图3.6'),
 ('四馆四里','S26-SIYI-APP','LR15','馆在道东、里在道西。各组内部不排序，不定坊界，南段不外推至伊水。','轴线')]
CROSS = [
 ('南横道','西明门—青阳门','R03-P02','LR12','R26-P73-H1-1'),
 ('宫前横街','西阳门—东阳门','R02-P02','LR17','R26-P73-H2-1 R26-P73-H2-2'),
 ('中横道','西城阊阖门—建春门','R04-P02','LR16','R26-P73-H3-1'),
 ('北横道','承明门—金村南方向','R05-P02 R05-P03 R05-P04 R05-P05','','R26-P73-H4-1')]
WEST='youwei taiwei jiangzuo jiuji taishe lingyin'.split()
EAST='zuowei situ guozixue zongzheng taimiao hujun yiguan'.split()
# Only typographic locations are chosen here. Do not use them to make polygons.
ADJUST = {}
def set_labels(reason, **places):
    for key, xy in places.items():
        ADJUST['ic_'+key] = [list(xy),reason]
set_labels('按卷一道西次序排在铜驼街西侧。太尉府另须在永宁寺东，避开寺墙及寺东沟。',
           **dict(zip(WEST,[(398,-1050),(398,-1350),(394,-1592),(392,-1843),(390,-2085),(388,-2370)])))
set_labels('左卫在道东，向南至衣冠里。避开横街的断口和南横道，不以道西衙署逐一配对。',
           zuowei=(943,-1035),hujun=(940,-2177),yiguan=(945,-2376))
set_labels('西阳门内道北为延年里。旧宅以东依次试排太仆、乘黄、武库，至宫门前收止。',
           yannian=(-205,-745),liuteng_house=(-205,-745),jianzhong=(-205,-745),
           taipu=(42,-743),chenghuang=(151,-741),wuku=(263,-739))
set_labels('长秋寺与旧宅同属延年里，皆在道北。濛汜池只移文献签，季节性池岸仍空缺。',
           changqiu=(-165,-510),mengfan_pool=(-165,-343))
set_labels('寺在西城阊阖门道北，千秋门在其东，保留金墉与承明的北向关系。',yaoguang=(-140,175))
set_labels('按永宁寺四邻次序分列寺北和南。按文献关系选择字位，不表示到寺墙的距离。',
           yushi=(159,-1190),zhaoxuan=(275,-1830))
set_labels('北邻义井里，西为司徒府，东为高肇宅。西望永宁寺只取相向关系，不强求等纬。',
           jingle=(1208,-1450),gaozhao_house=(1504,-1438),yijing=(1195,-1152),yijing_well=(1190,-1011))
set_labels('东阳门内道北两署并列。给道南昭仪寺留出辨识空间，不定两署院界。',
           taicang_wei=(1840,-721),daoguan=(1539,-730))
# R18 road-label proxies deliberately stay out of the new position layer.
CARRIERS = dict(palace_avenue='R01-P02',xiyang_avenue='R02-P02',qianqiu_road='PC-Q20-CH',
                dongyang_avenue='R02-P02',qingyang_avenue='R03-P02',jianchun_avenue='R04-P02')
EXTRA = [
 ('yaoguang','北','R04-P02','瑶光在阊阖城门道北'),
 ('changqiu','北','R02-P02','长秋在西阳门内道北'),
 ('yannian','北','R02-P02','延年里在西阳门内道北'),
 ('yongkang','南','R02-P02','永康里据补南校读'),
 ('goudun','南','R04-P02','勾盾在建春门内道南'),
 ('diannong','南','R04-P02','典农在建春门内道南'),
 ('jitian','南','R04-P02','籍田在建春门内道南'),
 ('donggong_reserved','北','R04-P02','拟建东宫的空地在道北'),
 ('zhaoyi','南','R02-P02','昭仪在东阳门内道南'),
 ('taicang_wei','北','R02-P02','太仓在东阳门内道北'),
 ('daoguan','北','R02-P02','导官在东阳门内道北'),
 ('xiufan','北','R03-P02','修梵在青阳门内道北')]
# Point references to sources are kept distinct from textual positions.
def center(geom):
    def coords(q):
        if isinstance(q[0],(float,int)):
            yield q
        else:
            for sub in q: yield from coords(sub)
    return [(min(a)+max(a))/2 for a in zip(*coords(geom['coordinates']))]

def at(segments, keys, x, axis=0):
    """Sample finite line pieces only. Decline a missing or ambiguous crossing."""
    values=set()
    for key in keys.split():
        line=segments[key]['world']
        for a,b in zip(line,line[1:]):
            if min(a[axis],b[axis])<=x<=max(a[axis],b[axis]) and a[axis]!=b[axis]:
                f=(x-a[axis])/(b[axis]-a[axis])
                j=1-axis
                values.add(round(a[j]+f*(b[j]-a[j]),5))
    return next(iter(values)) if len(values)==1 else None

def family(q):
    k,t=q['id'],q['type']
    if k=='ic_sanji_jinyang':return '异地叙事'
    if k=='ic_jianzhong' or 'residence' in t:return '宅第'
    if t=='temple':return '寺院'
    if t in ('ward','former_ward'):return '里坊'
    if t in ('water','well'):return '池泉井'
    if t in ('road','palace_gate','enclosure','enclosure_gate'):return '城门与道路'
    if t in ('office','ritual_site','school','named_place_unknown_function','former_office','reserved_site'):return '官署与礼制'
    if t in ('former_structure','former_market'):return '旧迹'
    return '宫苑与园林'

def side_checks(catalog, s):
    out=[]
    def check(name,side,road,note):
        k='ic_'+name
        q=catalog[k]
        axis=int(side in '东西')
        def align(xy):
            value=at(s,road,xy[axis],axis)
            if value is None:return '无笔'
            diff=xy[1-axis]-value
            return ('东' if axis else '北') if diff>0 else ('西' if axis else '南') if diff<0 else '线上'
        out.append(dict(id=k,side=side,road=road,note=note,prior=align(q['original']),now=align(q['label_xy'])))
    for chain,side in [(WEST,'西'),(EAST,'东'),(['yongning'],'西'),(['jingle'],'东')]:
        for name in chain:
            for road in ['R01-P01 R01-P02 R01-P03','LR13','R26-P73-V3-1 R26-P73-V3-2']:
                check(name,side,road,'庙社与两侧南序按组检验，详见卷一及轴线研究。' if name not in ('yongning','jingle') else '寺位与御道，景乐取补东读法。')
    for test in EXTRA:check(*test)
    return out

def relations(plan,catalog,feat):
    def pos(obj,ids):
        if obj=='component-yongning-buddha-hall':return center(feat[YN+'BUDDHA-HALL']['geometry'])
        if obj=='component-yongning-tower':return center(feat[YN+'TOWER-PLINTH']['geometry'])
        if ids and ids[0] in catalog:return catalog[ids[0]]['label_xy']
    rows=[]
    for r in plan['constraints']:
        a,b=r['from_entity_ids'],r['to_entity_ids']
        if not any(k.startswith('ic_') for k in a+b):continue
        t=r['type']
        q=pos(r['from_object_id'],a)
        p=pos(r['to_object_id'],b)
        status='关系记录'
        if t in ('north_of','east_of','west_of','south_of'):
            status='留待对读'
            if q and p:
                j=int(t in ('north_of','south_of'))
                status='方向相符' if (q[j]-p[j])*(1 if t in ('east_of','north_of') else -1)>0 else '有分歧'
        rows.append(dict(id=r['id'],a=a,b=b,kind=t,label=r['label'],status=status,
                         origin=r['status'],refs=[x['id'] for x in r['source_refs']]))
    return rows

def crossing(s):
    rows=[]
    for name,label,u,v,w in CROSS:
        for x in range(-300,2200,100):
            y=[at(s,k,x) for k in (u,v,w)]
            vals=[n for n in y if n is not None]
            rows.append(dict(street=name,ends=label,x=x,ys=y,spread=round(max(vals)-min(vals),2) if len(vals)>1 else None))
    return rows

def study(plan,roads,outer):
    s={k:{field:q.get(field) for field in 'name world source domain role stage frame records limits period locator url'.split()}
       for k,q in roads['segments'].items() if q['world']}
    features={f['id']:{name:f.get(name) for name in ['id','label','layer','geometry','limits','period','source_frame_id']}
              for f in plan['features'] if f['layer']=='candidate' or
              (f.get('default_visible') and not f['id'].startswith(('geo-road-','geo-tongtuo-')))}
    catalog={}
    for q in plan['coverage']:
        k=q['id']
        row={field:q.get(field) for field in 'id name type placement_group feature_ids source_ref source_url temporal_note temporal_state unplaced_reason region_ids'.split()}
        ids=row['feature_ids']
        orig=center(features[ids[0]]['geometry']) if ids else None
        xy,reason=ADJUST.get(k,[orig,''])
        carrier=CARRIERS.get(k.removeprefix('ic_')) if k.startswith('ic_') else None
        if carrier:
            xy=None
            reason='改为查阅有来源的路笔。道路名称与路段的对应仍待考。'
        row.update(original=orig,label_xy=xy,change=reason,carrier=carrier,family=family(q) if k.startswith('ic_') else '全城对照')
        catalog[k]=row
    gaps=[]
    for i,r in enumerate(outer['gaps'],1):
        a,b=r['left'],r['right']
        gaps.append(dict(id='D%02d'%i,label=r['label'],road=r['road'],one=a,two=b,status=r['status'],
                         points=[s[a]['world'][-1],s[b]['world'][0]],note='路笔两侧均有水笔，尚缺渡水方式及同层证据。' if i<=10 else '垂足越出可见路段，不能据此延长。'))
    for i,(label,a,b,note) in enumerate([
        ('宫前丁字口','R01-P01','R01-P02','横街穿过纵三断口。不得以延线交点代替路口实测位置。'),
        ('内城纵道至门外','R01-P03','S26-XUAN-APP','异图接续，南门门洞和路面待核。'),
        ('永桥北岸','S26-XUAN-APP','S26-YONG-CROSS','同图线笔有遮挡，桥头未定。'),
        ('永桥南岸','S26-YONG-CROSS','S26-SIYI-APP','同图南端与馆里之间未接续。'),
        ('铜驼街南段','R01-P02','R01-P03','规划图第三笔与中段之间留白。'),
        ('宫前横街西端','R02-P02','R02-P03','西阳门以西，保留图示笔端。'),
        ('宫前横街东端','R02-P01','R02-P02','东阳门以东，保留图示笔端。')],13):
        gaps.append(dict(id='D%02d'%i,label=label,road='',one=a,two=b,status='未接续',note=note,points=[s[a]['world'][-1],s[b]['world'][0]]))
    gates=[]
    for i,(face,name,title,inside,outside,other,note) in enumerate(GATES,1):
        k='gate_'+name
        q=catalog[k]
        balance=[r['id'] for r in gaps[:10] if r['road']==outside]
        # The end of the inner pen closest to the first outer point. No interpolated gate.
        diff=None
        if inside and s[inside]['frame']==s[outside]['frame']:
            line=s[inside]['world']
            diff=round(min(math.dist(s[outside]['world'][0],v) for v in (line[0],line[-1])),2)
        gates.append(dict(id='M%02d'%i,key=k,name=title,face=face,inside=inside,outside=outside,
                          other=other,gaps=balance,note=note,diff=diff,grade=GROUP[q['placement_group']]))
    water=[{field:r.get(field) for field in 'id name group disposition result missing limits period locator source_url common_segments'.split()}
           for r in roads['records'].values() if r['domain']=='water']
    return dict(version=VERSION,study=STUDY,period=[516,528],frame=plan['frame'],segments=s,features=features,
                catalog=catalog,water=water,gates=gates,gaps=gaps,axis=[dict(id='A%02d'%i,name=t,primary=k,others=w.split(),note=n,source=src)
                for i,(t,k,w,n,src) in enumerate(AXIS,1)],cross=crossing(s),sides=side_checks(catalog,s),
                relations=relations(plan,catalog,features),sources=SOURCES,
                limits='仅供图面比较。历史坐标、确认水流和新增实体边界均为零。文献签为排字位置，旧签可对照。')

def validate(d):
    catalog,s=d['catalog'],d['segments']
    assert len(s)==197 and sum(len(r['world'])>1 for r in s.values())==188
    assert len(d['features'])==204 and len(catalog)==339 and len(d['water'])==31
    assert sum(r['domain']=='water' for r in s.values())==41
    assert len(d['gates'])==13 and len(d['gaps'])==19
    assert Counter(g['grade'] for g in d['gates'])=={'图源参照':7,'文献候选':3,'未定位':3}
    assert not any(k.endswith('YN11-GATE-N') for k in d['features'])
    assert all(q['original'] is None and q['label_xy'] is None for q in catalog.values() if q['placement_group']=='unplaced')
    assert all(catalog[k]['placement_group']=='candidate' for k in ADJUST)
    assert len(d['sides'])==57 and all(r['now']==r['side'] for r in d['sides'])
    assert not any(q['status']=='有分歧' for q in d['relations'])
    assert len(d['cross'])==100 and len(d['axis'])==11
    assert all(r['points'][0]!=r['points'][1] for r in d['gaps'])
    for row in d['gates']:
        assert all(not row[k] or row[k] in s for k in ('inside','outside','other'))
    return dict(status='passed',catalog=len(catalog),references=len(d['features']),strokes=len(s),
                gates=len(d['gates']),side_checks=len(d['sides']),inner_links=len(d['relations']),
                moved_text_labels=len(ADJUST),road_proxies_replaced=len(CARRIERS),new_field_points=0,new_water_links=0)

def tables(d):
    def csvfile(columns,rows):
        buf=io.StringIO(newline='')
        writer=csv.writer(buf)
        writer.writerow(columns.split())
        for row in rows:writer.writerow(row)
        return buf.getvalue().encode('utf-8-sig')
    catalog=d['catalog']
    xy=lambda loc:' / '.join(f'{a:.2f}' for a in loc) if loc else ''
    records={}
    records['gates.csv']=csvfile('编号 城垣 门名 目录ID 门位依据 门内笔 门外笔 另图或旁证 同图最近端点间隔_图面米 水口编号 结论 典籍页行',
        ([q['id'],q['face'],q['name'],q['key'],q['grade'],q['inside'],q['outside'],q['other'],q['diff'],' '.join(q['gaps']),q['note'],catalog[q['key']]['source_ref']] for q in d['gates']))
    records['axis.csv']=csvfile('编号 对象 主图参照 对照ID 结论 依据 链接',([r['id'],r['name'],r['primary'],' '.join(r['others']),r['note'],*d['sources'][r['source']]] for r in d['axis']))
    records['sides.csv']=csvfile('对象编号 名称 比较路笔 依据 预期方位 旧签方位 新签方位',([r['id'],catalog[r['id']]['name'],r['road'],r['note'],r['side'],r['prior'],r['now']] for r in d['sides']))
    records['transverse.csv']=csvfile('横道 对读范围 东坐标_图面米 06a北坐标 图11北坐标 实测图重绘北坐标 可比极差_图面米',([r['street'],r['ends'],r['x'],*r['ys'],r['spread']] for r in d['cross']))
    records['gaps.csv']=csvfile('编号 位置 类型 参照路笔 前笔 后笔 前笔末端_东及北 后笔起端_东及北 区间_图面米 说明',
        ([r['id'],r['label'],r['status'],r['road'],r['one'],r['two'],*map(xy,r['points']),round(math.dist(*r['points']),2),r['note']] for r in d['gaps']))
    records['relations.csv']=csvfile('关系编号 起项ID 止项ID 关系 读法 检查结果 来源记录',([r['id'],' '.join(r['a']),' '.join(r['b']),r['kind'],r['label'],r['status'],' | '.join(r['refs'])] for r in d['relations']))
    for name,inner in [('inner',True),('catalog',False)]:
        records[name+'.csv']=csvfile('编号 名称 类别 定位等级 图元ID 原签或参照_非实测 修订签或参照_非实测 道路改查 说明 分期 未落图原因 出处 链接',
            ([k,r['name'],r['family'] if k.startswith('ic_') else r['type'],GROUP[r['placement_group']],' '.join(r['feature_ids']),xy(r['original']),xy(r['label_xy']),r['carrier'],r['change'],r['temporal_note'],r['unplaced_reason'],r['source_ref'],r['source_url']] for k,r in catalog.items() if not inner or k.startswith('ic_')))
    records['lines.csv']=csvfile('编号 名称 类型 来源框 角色 读笔起端_图面米 读笔末端_图面米 分期 说明 出处 总目编号',
        ([k,q['name'],q['domain'],q['frame'],q['role'],xy(q['world'][0]),xy(q['world'][-1]),q['period'],q['limits'],q['source'],' '.join(q['records'])] for k,q in d['segments'].items()))
    records['water.csv']=csvfile('编号 名称 类别 处理 同图编号 已核 尚缺 限制 时期 页码 来源',
        ([q['id'],q['name'],q['group'],q['disposition'],' '.join(q['common_segments']),q['result'],q['missing'],q['limits'],q['period'],q['locator'],q['source_url']] for q in d['water']))
    return records
