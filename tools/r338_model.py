"""R33.4–8. Preserve the published R33.3 base, record each typographic edit separately."""
import csv,io,json
from collections import Counter
from math import dist
from r33_model import ROOT,SITE,GROUP
from r338_audit import newer_gaps,terrain,polygons,network,relationships,compare

SRC=ROOT/'research/plan-r338'
VERSION='plan-r33.8'
STUDY='盛时洛阳四郊与全城统一校核 1.0'
CARRIERS={
 'road_ximing':'LR01','road_xiyang':'LR02','road_changhe_west':'LR03','road_jianchun':'LR07a',
 'road_eaststone_north':'TX26-T10-N TX26-T10-B','road_dongyang':'LR08','road_qingyang':'LR09',
 'road_xuanyang':'S26-XUAN-APP','road_siyi':'S26-SIYI-APP','road_daxia':'LR05a','road_guangmo':'LR06a',
 'water_yangqu':'LW09 LW10','bridge_yong':'S26-YONG-CROSS'}
RETRACT={
 'bridge_jianchun':'桥符只在黄图局部对读。门外两组水口不合成一个桥心。',
 'bridge_eaststone':'黄图马市石桥在路口南，另图 61 号题签只是标字参照。',
 'bridge_qili':'七里桥与涧口分读。保留图 3.6 的 62 号题签，不从旧签推算桥台。',
 'gate_sanmen':'七里桥东一里、郭门三道只取先后。旧签不作门址。',
 'gate_xuanyang':'旧签偏离纵道，门洞仍待核。改查 D14 及门内外路段。',
 'w_changfenqiao':'七里为原书记里。图 3.6 的 63 号题签远在旧签以西，未据任一签定位桥台。',
 'w_qianjin':'长分桥以西只定方位，桥位未定，连带撤去堰的独立落点。'}
MOVE={}
def arrange(note,**points):
    MOVE.update({k:(list(xy),note) for k,xy in points.items()})
arrange('宝光在西阳门道北，法云在宝光西。临淮王宅在法云北。只移排字，不画院墙。',
        w_baoguang=(-903,-681),w_fayun=(-1365,-671),w_linhuaizhai=(-1378,-359))
arrange('宜年里在永明寺西。大觉与宜年旧签重叠，分别排字。',w_yinian=(-2280,-493))
arrange('按台东、台西的方位并列，远离洛水岸线，不解释两处宅县的南北顺序。',
        w_heyang=(-2360,-2710),w_hougang=(-1170,-2710),w_huangnv=(-1794,-2700))
arrange('按建春门道北、建阳里属及桥北道西的读法排字。魏昌所述里名取建阳回指，旧市另记。',
        v2_yingluo=(2395,122),v2_weichang=(2560,83),li_jianyang=(2485,345))
arrange('明悬与租场分开。龙华在阳渠南，租场在龙华南、明悬东。两处租场的同一性仍待核。',
        v2_mingxuan=(2438,-363),v2_longhua=(2612,-415),v2_changmancang=(2739,-672))
arrange('两寺及所属里在东阳门道北，避开原签与另一来源道笔的贴压。',
        v2_zhuangyan=(2453,-781),li_dongan=(2670,-774),v2_qintaishangjun=(3472,-664),li_huiwen=(3881,-665))
arrange('正始寺与敬义里取道南校读，范本异读西另存。昭德在敬义南。',li_zhaode=(2683,-1650))
arrange('按孝义里东、小市北的断读拉开文字。只约束东西与南北两个分量。',li_zhihuo=(3864,-1668))
arrange('景明在宣阳门御道东。大统居其西，招福与高显宅同签在大统南。避开开阳、平昌两道。',
        v3_jingming=(990,-3224),v3_datong=(672,-3178),v3_zhaofu=(660,-3500),house_gaoxian=(660,-3500))
arrange('两寺在景明以南，东寺在西寺东。邻洛水不定岸上距离，避开礼制区两道的读笔。',
        v3_qintaigong_w=(722,-3805),v3_qintaigong_e=(1020,-3824))
arrange('四馆道东、四里道西。为对读两种南道，将组签置于两图均可取样处。组内无序。',
        **{k:(1040,-5430) for k in ('guan_jinling','guan_yanran','guan_fusang','guan_yanzi')},
        **{k:(-138,-5430) for k in ('li_guizheng','li_guide','li_muhua','li_muyi')})
arrange('寺在广莫门道东永平里。共签只表达里属，不给坊界。',n_ningxuan=(1980,1620),n_yongping=(1980,1620))
CHECKS=[
 ('北','LR01|TX26-T17','w_chongjue','西明门外道北'),
 ('北','LR02|H94-O02-A','w_baoguang w_fayun','西阳门外，法云沿用隔墙并门的同侧解释'),
 ('南','LR02|H94-O02-A','w_xuanzhong w_wangdianyu w_baima_xiyang w_dashi','王典御沿用旧宅东邻的同侧解释，大市只查西阳门道南'),
 ('南','LR03|H94-O03-A H94-O03-B','w_rongjue w_dajue w_yongming','融觉在道南，另两寺只作邻寺同侧对读'),
 ('北','LR07a|H94-O07-A H94-O07-B','li_jianyang v2_yingluo','建阳里、璎珞在道北'),
 ('南','LW09 LW10','v2_longhua','城东龙华在阳渠南'),
 ('北','LW09 LW10','li_jianyang','阳渠北的建阳里'),
 ('北','LR08|H94-O08-A H94-O08-B','li_dongan v2_zhuangyan li_huiwen v2_qintaishangjun','东阳门外道北'),
 ('南','LR08|H94-O08-A H94-O08-B','v2_zhengshi li_jingyi','按周校南，留范西异读'),
 ('北','LR09|H94-O09-A','li_xiaojing v2_pingdeng li_xiaoyi','青阳门外道北'),
 ('南','LR09|H94-O09-A','li_jingning v2_jingning','青阳门外道南'),
 ('东','S26-XUAN-APP|LR14','v3_jingming','宣阳门外东侧'),
 ('东','S26-SIYI-APP|LR15','guan_jinling guan_yanran guan_fusang guan_yanzi','四馆同签，逐条核目录'),
 ('西','S26-SIYI-APP|LR15','li_guizheng li_guide li_muhua li_muyi','四里同签，逐条核目录'),
 ('西','LR05a|TX26-T20','n_chanxu','大夏门外据校补'),
 ('东','LR06a|TX26-T21','n_ningxuan n_yongping','广莫门外道东')]

def region(q):
    k=q['id'];u=q['source_url'] or ''
    if k.startswith('ic_'):return '内城'
    if k in ('palace_scope','outer_wards_scope'):return '范围总叙'
    if k in ('gate_chengming','a_wangnan','mangshan') or k.startswith(('e_','n_','r_')) or 'juan-05' in u:return '城北与外围'
    if k in ('luoshui','gate_pingchang','market_fish') or 'B0077_003' in u:return '城南与洛南'
    if 'B0077_002' in u:return '东郭'
    if k.startswith(('gate_','road_','w_')) or k=='gushui':return '西郭'
    raise ValueError(k)

def family(q):
    t=q['type']
    if q['temporal_state']=='later_temple' or t.startswith(('宅第','residence')):return '宅第'
    if t in ('寺院','尼寺','temple'):return '寺院'
    if t in ('市场','market','里坊','ward','巷市','馆舍','兽苑／坊','赋税场地','仓储／赋税场地'):return '市里馆舍'
    if t in ('道路','城门','桥','浮桥','郭门','city_gate','road','bridge','pass','enclosure'):return '门桥与道路'
    if t in ('官署','礼制建筑','礼制遗构','祭坛','county_site','宫内堂','训练场','training_ground','临时设施'):return '官署与礼制'
    if t in ('garden','garden_complex','私园人工山'):return '宫苑与园林'
    if t in ('河流','水道','weir','watercourse','pond','river','mountain_region','watercourse_region','regional_landmark'):return '山川与水工'
    return '其他与旧迹'

PHASE={'attested_by_528':'时限内有据','undated':'年代未定','later_temple':'宅在寺先','name_layer':'仅存名号'}
def phase(q):
    k=q['id']
    if q['temporal_state']:return PHASE[q['temporal_state']]
    if k in ('ic_sanji_jinyang','excluded_luozhiyuan_house'):return '异地或志怪'
    if k in ('v2_horsemarket','v2_taikang','v2_taiwei_oldstupa','v3_hanguozixue','garden_zhuolong','w_shitasi_claim','w_xiyangting','ic_jinshi','ic_lvzhu','ic_taicang_jin','ic_buguang'):return '前代追记'
    if k in ('ic_donggong_reserved','v3_muzheng'):return '预留或临时'
    return '未单独断代'

def build_data(read):
    def get(key):return json.loads(read(key+'.json'))
    d=get('plan-r33/study');r=get('roads-water-r26/study');o=get('outer-r31/study')
    assert d['version']=='plan-r33.3' and d['source_commit']==r['source_commit']==o['source_commit']
    plan=json.loads((ROOT/'research/homepage-plan-r18/plan.json').read_bytes())
    d.update(version=VERSION,study=STUDY)
    for q in plan['coverage']:
        k=q['id'];p=d['catalog'][k]
        p.update(region=region(q),phase=phase(q),constraints=q['original_constraints'],source_name=q['source_name'])
        if not k.startswith('ic_'):p['family']=family(q)
        if k in MOVE:p['label_xy'],p['change']=MOVE[k]
        if k in CARRIERS:
            p.update(label_xy=None,carrier=CARRIERS[k],change='查原图有限笔段。原文字签可回看。多段之间保留空白。')
            if k=='bridge_yong':p['change']='仅查图 3.6 候选过河段，不能据此给出桥墩、桥长或桥头。'
        if k in RETRACT:p.update(label_xy=None,change=RETRACT[k])
        p['action']=('改查笔段' if p['carrier'] else '撤回旧签' if k in RETRACT else '调整字位' if p['change'] else
                     '只存关系' if p['placement_group']=='unplaced' else '图源参照' if p['placement_group']=='source' else '沿用候选')
    d['district_sides']=compare(d,CHECKS)
    d['relations']=relationships(d,plan)
    d['gaps']+=newer_gaps(d)
    d['roads']={k:{f:q[f] for f in ('id','name','group','disposition','common_segments','missing','result','period','source_url','locator','limits','junctions')}
                for k,q in r['records'].items() if q['domain']=='road'}
    d['junctions']=r['junctions']
    d['local']={k:o['segments'][k] for k in o['groups']['east']+o['groups']['west']}
    d['fig4']=o['readings']['figure']
    d['terrain']=terrain(get('terrain/v3.0/samples'),get('terrain/v3.0/metadata'))
    d['network']=network(d)
    d['areas'],d['pairs'],d['incursions']=polygons(d)
    for q in d['areas']:
        f=next(f for f in plan['features'] if f['id']==q['id'])
        q['refs']=f['source_refs']
        q['frame']=q['frame'] or q['refs'][0]['path']
    d['sources'].update({('卷'+i):['《洛阳伽蓝记》卷'+i+'，'+name+'。校本页行及异文另见各条目录。','https://zh.wikisource.org/zh-hans/洛陽伽藍記/卷'+i] for i,name in zip('二三四五',['城东','城南','城西','城北及郭外'])})
    d['sources'].update({
        '坊路':['河南考古工作成果交流会（2024），白马寺附近坊内三纵三横。','https://www.sohu.com/a/844439767_121124392'],
        '坊门':['河南省文物考古研究院，2025 年度河南考古工作成果交流会（三），大道交会与北缘缺口。',r['junctions']['J26-BAIMA-SOUTH']['source_url']],
        '黄图':['黄学超《汉魏洛阳城周边的水利建设》图 4，三桥、渠道与马市纵道。',r['junctions']['S26-J-MASHI']['source_url']],
        '南郊':['谢美婧论文附录 5，转印 1973 年初步勘查图，PDF 第 44 页。',r['junctions']['S26-J-NINE']['source_url']],
        '地表':['Copernicus GLO-30，当代区域高程。显示网格取样，不用于古地形定点。',d['terrain']['source']['url']]})
    d['limits']='各图的图面米只供比较。文献候选只定方向，局部图另用原图或关系框。没有新增实测坐标、古城坊界或水系连线。'
    return d

def stats(d):
    cat=list(d['catalog'].values());sides=d['district_sides']
    return dict(catalog=len(cat),districts=dict(Counter(p['region'] for p in cat)),phase=dict(Counter(p['phase'] for p in cat)),
                revised=len(MOVE),referred=len(CARRIERS),withdrawn=len(RETRACT),relations=dict(Counter(p['status'] for p in d['relations'])),
                tests=len(sides),agreed=sum(p['now']==p['side'] for p in sides),old_reverse=sum(p['prior'] not in (p['side'],'无唯一笔') for p in sides),
                no_line=sum(p['now']=='无唯一笔' for p in sides),road_records=len(d['roads']),junctions=len(d['junctions']),
                gaps=len(d['gaps']),road_lines=sum(q['count'] for q in d['network']['components']),components=len(d['network']['components']),
                line_tests=d['network']['tests'],hits=dict(Counter(p['pair'] for p in d['network']['contacts'])),polygons=len(d['areas']),
                pairs=dict(Counter(p['kind'] for p in d['pairs'])),overlays=len(d['incursions']),new_field_points=0,new_water_links=0)


def validate(d):
    cat=d['catalog'];st=stats(d)
    assert st['districts']=={'内城':111,'西郭':49,'东郭':79,'城南与洛南':64,'城北与外围':34,'范围总叙':2}
    assert len(d['relations'])==len(set(q['id'] for q in d['relations']))==302
    assert st['tests']==72 and st['agreed']+st['no_line']==st['tests'] and not st['relations'].get('有分歧')
    assert len(d['segments'])==197 and len(d['water'])==31 and st['junctions']==72 and st['road_records']==84
    assert len(set(MOVE)|set(CARRIERS)|set(RETRACT))==len(MOVE)+len(CARRIERS)+len(RETRACT)
    for k in [*MOVE,*CARRIERS,*RETRACT]:assert cat[k]['placement_group']=='candidate' and cat[k]['original']!=cat[k]['label_xy']
    for p in cat.values():
        if p['placement_group']=='unplaced':assert not p['label_xy'] and not p['carrier']
        if p['carrier']:assert all(k in d['segments'] for k in p['carrier'].split())
    assert len(d['pairs'])==136 and len(d['areas'])==17 and all(i['area']>0 for i in d['areas'])
    assert all(i['note']!='异组相交待复核' for i in d['pairs'])
    assert all(x['domain']!='label' for x in d['incursions'])
    assert all(set(x['common_segments'])<=set(d['segments']) for x in d['roads'].values())
    assert st['gaps']==24 and all(g['points'][0]!=g['points'][1] for g in d['gaps'])
    return st

def tables(d):
    files={}
    def csvout(key,header,rows):
        f=io.StringIO(newline='')
        w=csv.writer(f);w.writerow(header.split())
        for row in rows:
            assert len(row)==len(header.split()),(key,row)
            w.writerow(row)
        files[key+'.csv']=f.getvalue().encode('utf-8-sig')
    def xy(p):return ' / '.join(f'{x:.3f}' for x in p) if p else ''
    def join(v):return ' '.join(v)
    c=d['catalog']
    csvout('places','编号 名称 分区 类别 原定位等级 处置 分期 原签或参照_非实测 现签或参照_非实测 笔段 说明 分期依据 页行 来源',
        ([k,p['name'],p['region'],p['family'],GROUP[p['placement_group']],p['action'],p['phase'],xy(p['original']),xy(p['label_xy']),p['carrier'],p['change'] or p['unplaced_reason'],p['temporal_note'],p['source_ref'],p['source_url']] for k,p in c.items()))
    csvout('relations','编号 自 至 关系 读法 复核 方法 初始状态 来源',
        ([p['id'],join(p['a']),join(p['b']),p['kind'],p['label'],p['status'],p['method'],p['origin'],' | '.join(p['refs'])] for p in d['relations']))
    csvout('side','编号 名称 分区 方位预期 有限路水笔 原签 现签 依据 页行',
        ([p['id'],c[p['id']]['name'],c[p['id']]['region'],p['side'],p['road'],p['prior'],p['now'],p['note'],c[p['id']]['source_ref']] for p in d['sides']+d['district_sides']))
    csvout('gaps','编号 名称 首笔 次笔 前末端 后首端 间隔_图面米 状态 注意',
        ([p['id'],p['label'],p['one'],p['two'],*map(xy,p['points']),round(dist(*p['points']),2),p['status'],p['note']] for p in d['gaps']))
    csvout('roads','编号 名称 形式 共图笔 接口 判断 尚缺 时层 依据 来源',
        ([k,p['name'],p['disposition'],join(p['common_segments']),join(p['junctions']),p['result'],p['missing'],p['period'],p['locator'],p['source_url']] for k,p in d['roads'].items()))
    csvout('junctions','编号 名称 状态 道路与水系 依据 断代 限制 图源 来源',
        ([k,p['name'],p['status'],join(p['record_ids']),p['description'],p['period'],p['limits'],p['locator'],p['source_url']] for k,p in d['junctions'].items()))
    csvout('contacts','编号 来源框 笔一 笔二 类别 图面接触 位置_图面米',
        ([p['id'],p['frame'],p['a'],p['b'],p['pair'],p['kind'],xy(p['point'])] for p in d['network']['contacts']))
    csvout('components','图面连通组 来源框 笔数 所含图笔',([p['id'],p['frame'],p['count'],join(p['lines'])] for p in d['network']['components']))
    csvout('footprints','图元 名称 图组 轮廓类别 图面平方米_禁止叠加 来源文件 原始指针',
        ([p['id'],p['name'],p['site'],p['kind'],p['area'],p['frame'],json.dumps(p['refs'],ensure_ascii=False)] for p in d['areas']))
    csvout('conflicts','图元一 图元二 对读对象 结果 解释',
        ([p['a'],p['b'],p.get('domain','polygon'),p['kind'],p['note']] for p in d['pairs']+d['incursions']))
    csvout('terrain','现代地表列 行 自北起千米 WGS84经度 WGS84纬度 EGM2008高程米',
        ([p['col'],p['row'],p['km'],p['lon'],p['lat'],p['height']] for band in d['terrain']['profiles'] for p in band['points']))
    csvout('local','图元 名称 参照框 原图坐标或关系图数值_不转共图 图源 限制',
        ([k,p['name'],p['frame'],json.dumps(p['raw']),p['locator'],p['limits']] for k,p in d['local'].items()))
    return files
