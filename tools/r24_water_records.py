"""Generate the R24 object-to-evidence concordance and the independent published-map readings."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'research/prosperity-v4'
OUT = ROOT / 'research/roads-water-r24/water.json'
FIGURE_DOI = 'https://doi.org/10.1371/journal.pone.0320159.g00'
PAPER_URL = 'https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0320159&type=printable'
PAPER_HASH = '41aa16b198f2883fd048b5d2e5cbce6fbf587e5e1bb1bff6ae736d9385557ae6'
FIGURE_HASH = {2: '72fb5008c635baed09f49d612624c20d80521f5731c9b6cae9f56469d7896344',
               4: '0572533da43fcf78ec441850802374e92a282122b87e8d5adc318047e325be1b'}

# Independent readings of fig. 4, in original raster pixels (2627 x 1658).
# Sample the center of the colored band. Where the density overlay masks the color,
# the underlying band remains distinguishable in the published image.
LUO = [[0,1182],[125,1173],[288,1151],[438,1146],[826,1141],[1016,1135],[1148,1132],
       [1221,1117],[1258,1095],[1286,1071],[1314,1053],[1376,1052],[1416,1077],
       [1441,1092],[1461,1118],[1501,1175],[1546,1207],[1624,1234],[1731,1254],
       [1866,1270],[1939,1280],[2104,1280],[2314,1283],[2626,1282]]
YI = [[0,1649],[240,1621],[473,1601],[668,1574],[883,1544],[1093,1515],[1286,1504],
      [1476,1495],[1601,1474],[1651,1460],[1721,1421],[1799,1373],[1869,1326],[1939,1280]]

# Locator windows include a pictograph and its written identification. Symbols do
# not provide a lake perimeter or a geographic centroid.
FIG2_WINDOWS = {'W15': [1450,520,1624,702], 'W20': [638,799,803,907]}
KINDS = {'flow':'流向', 'connection':'相接（方向未定）', 'adjacency':'相对位置',
         'containment':'范围归属', 'stratigraphy':'地层先后', 'proposal':'拟议工程', 'hypothesis':'学者解释'}
PHASES = {'text_context':'原典叙事', 'older_event':'旧事／早期', 'broad_survey':'宽时段调查',
          'interpretation':'后出解释', 'proposal':'拟议，竣工待证'}

# P4.6.8 used some contextual edges without indexing the W catalogue. Index
# only the physically relevant items. Place references on the plates keep
# their original subject and object (a node may not itself be a conduit).
EXTRA_468 = {'M01':['W07'],'M02':['W07'],'M03':['W10'],'M04':['W01','W04'],
             'M05':['W07'],'M06':['W10'],'M07':['W10'],'M08':['W10'],
             'M09':['W11'],'M10':['W12'],'F01':['W04'],'F02':['W04'],
             'F03':['W04','W29'],'F04':['W04','W30'],'F05':['W04','W16'],
             'F06':['W16'],'F07':['W16']}
PHRASES = {
 'W01':('北魏城南浮桥见《伽蓝记》。李善另引前代材料，分别记浮桥与河水。','永桥两岸桥头与南墙缺同期联测，古槽曲折及岸宽待证。'),
 'W03':('郦道元描述北魏祭天圜丘一带的伊水行程。','圜丘东、东北入洛可确定文献次序；汇点坐标和古岸待证。'),
 'W04':('郦注记北魏时所见并穿插魏晋旧事。太和重修千金堨见卷十六。','北绕、南绕、入城诸支可分别循文；图文次序不足以定位分水口或证明各支同时常流。'),
 'W05':('郦注分别叙及瀍水汇谷及排湖旧事。','梓泽—瀍—谷的流向有文；汇口位置、与湖沟同时通水的时期未定。'),
 'W06':('郦注、北魏都城追记、后世校读与跨期调查分别列段。','乐里道—马市桥可依次阅读；东阳渠接鸿池、七里涧的接口及东屯以外走向待证。'),
 'W07':('西晋堰事与北魏太和中重修分列；太和中不等于特指496年。','堰西、桥东仅为方位；堰体和千金渠分工、方位或名称关系不能代替实测堰口。'),
 'W08':('郦注回叙太和年间暴水、开沟排瀍；年次有异文。','早期决湖排水存在叙事，不足以证516—528年湖沟仍承担该功能。'),
 'W09':('郦注称枝渎久废；《魏书》另记太和二十年拟通洛入谷。','旧渎与496年工程同一性、实际竣工及盛时蓄泄未证。'),
 'W10':('《伽蓝记》记寿丘方位；中朝涨水与现代学者比定桥闸另列。','寿丘在沟东；张方沟入洛属解释，古沟两端、西郭墙外壕的同一性未核。'),
 'W11':('申遗附录将西壕钻探列入东汉至北魏。','钻孔坐标、516—528分期、两端出入水口与壕底高程不详。'),
 'W12':('申遗附录将东壕钻探列入东汉至北魏。','报告概述内城壕的宽度与淤泥埋深，分段归属未明，不能据此闭合全城壕沟。'),
 'W15':('杨衒之记北魏名苍龙海；郦注以洛阳县南池比作故翟泉。','文献比定有不同表述。石窦关系只落实到池群，周回三里不能定池岸。'),
 'W16':('郦注记园内行水并追述曹魏九华殿；建筑所处年代与水道叙事分别记录。','水由园中东注天渊池；堂上方湖、园内瀑布不能各自指定唯一出水口。'),
 'W17':('杨衒之卷一追记华林园。','山北有池；园池群调水记述不能逐池落实到玄武池水口。'),
 'W18':('杨衒之卷一记都堂、流觞池、扶桑海的排列。','“有流觞池”仅指都堂地段，池在堂内或堂南及与扶桑海互通均未证。'),
 'W19':('杨衒之卷一记华林园都堂东扶桑海。','都堂东可定方向，谁流入扶桑海及石窦是否直达该池未定。'),
 'W20':('杨衒之卷一长秋寺段记夏有水、冬则竭。','长秋寺北的季节性水体；不能用华林园诸海的旱涝调节语推定供水。'),
 'W21':('杨衒之卷一记西游园凌云台下曲池。','台下位置可查；所属西游园、未见接入华林园水工的证据。'),
 'W22':('杨衒之记昭仪寺池，赵逸叙石崇家池则为晋事。','寺池、杜元凯所谓翟泉干坎、太仓南翟泉分立。昭仪寺池的池界、水源未定。'),
 'W23':('文本追称董卓所造，杨衒之叙事时说冬夏不竭。','只可定永和里北侧有池；池数、与南侧水面接续及补给水源均未记。'),
 'W24':('文本追称董卓所造，杨衒之叙事时说冬夏不竭。','只可定永和里南侧有池；岸线、水口及南北两侧是否相通未定。'),
 'W25':('杨衒之卷四追记宝光寺园；普泰末寺事不给出池的开凿年代。','池在宝光寺园内；园在西阳门外御道北。岸边植物未提供岸界或水系接口。'),
 'W26':('《伽蓝记》追叙旧土山、鱼池；郦注另描述谷水经过土山东。','大市西北的复合旧迹不代表一个实测池心；没有从土山东谷水注入鱼池的记载。'),
 'W27':('杨衒之卷三叙景明寺三池及水功。','寺址、池数与机械设施在文可查；池位、三池之间及驱动水路未定。'),
 'W28':('郦道元记千秋门水路，引曹魏九龙殿掌故。','可证支流由石逗伏流注池；水入口和暗段具体线路、池名拆合均待核。'),
 'W29':('郦注卷十六记故水衡署所在的城外方湖；园内都亭堂上方湖另列。','城外方湖受谷水右出；古步数不提供岸线转折，亦不能从方湖直连鸿池。'),
 'W30':('郦注与《魏书》的引洛提议分开；1990年代勘察所涉遗迹尚需细分使用期。','可证阮曲之后主流注鸿池，七里涧接口有异说；陂东出口与同期完整岸线未定。'),
 'W31':('《晋书》记274年；郦注转引记282年开工与后来修补。','石梁跨涧可据文本。两纪年是否同一工程、七里涧受水干道及盛时桥址仍未定。'),
 'W32':('郦注写城东南角一路北流而东入洛阳沟。','从青阳门东、东阳门东、太仓西至洛阳沟的文献次序可循，下游出口未记。'),
 'W33':('郦注行水叙事夹有石崇旧居沿革。','金墉城以前金谷水东南入谷有记；古源头、合流点与两岸未测。'),
 'W34':('杨衒之记华林园诸海，另有遭旱、逢涝时的调水条件。','仅记群体西通谷水、东连阳渠、亦连翟泉。石窦逐口位置、海拔、逐池流向未定。'),
}


HUANG = {
    1:([971,360], 'https://q9.itc.cn/q_70/images03/20260929/b74e7818e9794e798be73a42d1091d93.png',
       '212cb3ec6d0cc01127a5d8ebfddbca8a91888fd70db2dde6a8439613f63c2b7f','《水经注》所见洛阳城周边水道示意图'),
    2:([844,595], 'https://q4.itc.cn/q_70/images03/20260929/9a6e1a48aa6c43908da3fc27fca7cca3.png',
       '8d52c11f71851b043e221fff5069bd32dc8ba0391428861a541023b36f6fc5fb','东汉到北魏洛阳城西水利示意图'),
    4:([957,404], 'https://q8.itc.cn/q_70/images03/20260929/c557a8c2930c43f1ba434159a5b6a5c9.png',
       '724c347c9c42bb467c2ae7344341ef23b20c5538aa570784224ff02819e11556','北魏洛阳城东水道及相关地物示意图'),
}
# Manual readings at direction changes in each native raster. Do not splice separate
# figure frames, plot symbols as survey footprints, or connect strokes through gaps.
H1_LUO=[[94,353],[106,336],[119,320],[143,304],[164,292],[186,275],[198,269],[225,265],
        [253,261],[274,253],[290,241],[309,224],[321,222],[341,229],[353,230],[362,223],
        [375,208],[390,198],[408,189],[426,184],[438,183],[451,188],[465,199],[477,206],
        [486,206],[498,199],[503,199],[516,209],[526,216],[545,225],[557,229],[567,229],
        [589,226],[635,221],[674,218],[696,214],[716,206],[736,199],[754,195],[767,194],
        [778,196],[789,204],[802,219],[810,230],[822,237],[833,240],[844,240],
        [853,234],[870,218],[889,203],[906,195],[923,188],[940,179],[951,172],[961,168]]
H1_YI=[[374,353],[388,343],[401,330],[413,313],[422,302],[432,298],[446,297],[465,295],
       [481,289],[500,279],[513,268],[528,252],[537,246],[554,240],[567,233],[577,228]]
H4_MAIN=[[115,198],[195,199],[241,200],[400,203],[562,205],[745,209],[885,212],[945,213]]
# key: (source figure, cartographic meaning, native paths, labels for those paths, reading).
H_TRACES={
 'W01':(1,'scholarly_reconstruction_line',[H1_LUO],['蓝色洛水；红色洛河另记今名今线'],
        '本文录蓝线，红线仅供辨认今古分歧。图示伊洛合流处与Sun、Liu的图4不能互作精确坐标。'),
 'W03':(1,'scholarly_reconstruction_line',[H1_YI],['伊水古线，由图幅南端读至入洛处'],
        '优先依古水蓝线；折点反映作者的相对格局，不以今伊河红线替代。'),
 'W04':(1,'scholarly_reconstruction_line',[
        [[245,211],[253,208],[298,170],[340,140],[376,113],[405,91],[414,89],[476,89]],
        [[477,89],[479,77],[481,72],[486,70],[491,71],[493,77],[514,77],[532,79],
         [537,82],[539,87],[540,112],[544,114]],
        [[479,89],[478,122],[478,163],[479,174],[484,180],[499,181],[523,180],[540,179]]],
        ['堨东经皋门桥至西梁、城西北','沿城北绕至城东','沿城西绕至城南'],
        '按蓝线在西北角分开绕城；水道、城墙在原图上贴邻，未将沿城边缘图示转换为城壕实测位置。'),
 'W05':(2,'scholarly_reconstruction_line',[
        [[407,11],[414,24],[409,35],[411,47],[412,64],[415,75],[420,105],[425,115],
         [433,114],[444,118],[460,127],[475,136],[471,141],[474,145],[484,146],[482,151],
         [486,159],[492,169],[499,184],[501,194],[501,198]]],
        ['瀍水：图幅北边—千金堨'], '图2把瀍水接至堨体北侧；其时相须对读正文，不能从蓝色一线认定汉魏各期同线。'),
 'W06':(4,'scholarly_reconstruction_line',[
        [[76,14],[75,63],[75,103],[75,144],[76,153],[82,156],[114,157]],
        [[114,157],[114,171],[112,197]],H4_MAIN],
        ['西北来渠至建春门石桥','桥以下短段南折','马市石桥以东主渠'],
        '图4把御道北侧的大弯道标为东汉故道；本组取西晋、北魏解释中的实线，建春门外石桥南北段另编号。'),
 'W07':(2,'scholarly_structure_symbol',[
        [[487,204],[493,199],[498,194],[501,195],[505,201],[512,204],[511,210],
         [507,214],[499,215],[491,213],[487,209],[487,204]]],
        ['千金堨图符'], '图2在瀍水及湖沟所会处画浅蓝色堰图符。此轮廓是图例符号；没有据此确定实际堰体外形。'),
 'W08':(2,'scholarly_reconstruction_line',[
        [[359,253],[364,248],[372,234],[377,227],[392,220],[411,212],[432,206],
         [452,203],[471,203],[485,205],[489,204]]],
        ['石碛至千金堨的湖沟'], '图2画为实线的湖沟与其南侧蓝虚线“汉晋谷水故道”不同；图2综合多时期设施。'),
 'W09':(2,'scholarly_reconstruction_line',[
        [[17,563],[38,547],[49,531],[57,518],[65,510],[84,499],[109,484],[139,469],
         [175,449],[203,433],[222,421],[245,406],[267,393],[290,382],[309,371],
         [318,364],[322,351],[325,334],[327,308],[330,290],[335,276],[344,263],[359,253]]],
        ['图2洛水枝渠至石碛'], '图2综合东汉至北魏；图1另以干涸线表现洛水枝渠。两幅并读，不判为516—528年全程常流。'),
 'W10':(2,'scholarly_reconstruction_line',[
        [[666,95],[669,103],[671,124],[671,129],[676,132],[677,146],[677,155],
         [680,164],[685,176],[690,183]]],
        ['图2张方沟：长分桥一带至洛水'], '作者将这条线置于西郭墙西，图上城墙、沟线局部紧邻；两线关系仍属黄氏复原，非沟底测线。'),
 'W30':(1,'scholarly_pond_outline',[
        [[784,154],[785,146],[788,138],[795,133],[804,131],[812,133],[818,137],[822,142],
         [825,150],[824,158],[820,165],[813,170],[803,174],[797,175],[789,170],[783,165],[784,154]]],
        ['图1鸿池陂水面符号外围'], '浅蓝面只表达黄文所示陂的位置与形状；不作2011年勘察残岸、南岸界或遗址实测范围。'),
 'W31':(4,'scholarly_reconstruction_line',[
        [[830,13],[827,25],[818,48],[809,70],[799,92],[794,108],[792,119],[785,135],
         [776,150],[767,166],[760,177],[754,189],[747,207]]],
        ['七里涧：图幅北边—旅人桥—阳渠'], '这条线落实黄文的校读。作者把桥画在御道，把汇口画在御道南；熊会贞对受水支另有解释。'),
 'W32':(4,'scholarly_reconstruction_line',[H4_MAIN],['图4括注“洛阳沟”的阳渠段'],
        '同一笔图线在W06出现；本条登记作者的题名对应。郦注文句中的“入洛阳沟”与图上整段同名不能直接等同。'),
 'W33':(1,'scholarly_reconstruction_line',[
        [[238,19],[263,27],[274,33],[283,42],[296,52],[313,62],[331,76],[345,85],
         [356,89],[367,88],[381,83],[391,82],[399,83],[409,89]]],
        ['金谷水：西北图示上端—谷水'], '蓝色金谷水在西梁处加入绕城水路；图上上端未标作古源头。'),
}


QIAN = 'https://iwate-u.repo.nii.ac.jp/record/14433/files/arhs-v5p1-22.pdf#page=22'
QIAN_WINDOWS = {'W15':[485,455,540,506], 'W16':[375,446,424,489], 'W28':[341,571,405,618]}


def qian_geometry(rid):
    return dict(frame='QIAN-2017-FIG9',frame_size_px=[733,1036],kind='historical_map_symbol',paths=[],
                label_window_xyxy_px=QIAN_WINDOWS[rid],label={'W15':'狄泉','W16':'天渊池','W28':'灵芝九龙池'}[rid],
                source='钱国祥《汉魏洛阳城宫城的考察新发现与布局研究》，中文印页22图九，附日文印页11图9。',
                source_url=QIAN,source_pdf_sha256='0ee85517f6cc4563855e6637bfdfdedd623e11ad2d8af7df6dcbb4578956add6',
                coordinate_system='原PDF第22页，图九在页中部。全页图框按1.23像素/pt渲染为733×1036，左上原点。',
                method='标出题名与所属复原符号的阅读窗。图区另标有曲池，不能只凭“曲池”二字指作西游园碧海曲池。',
                interpretation='钱图将天渊池与狄泉分画。图下文字又以苍龙海解为天渊池，与《伽蓝记》记苍龙海为翟泉的读法有异。灵芝九龙池在图中另标于西游园地段。',
                limits='上述为钱国祥复原图。所示池岸、园内接口和池名比定未取得同期测绘验证。',
                registered_to_city=False,target_period_demonstrated=False)


def huang_geometry(rid):
    no, kind, paths, labels, reading=H_TRACES[rid]
    size, image_url, checksum, title=HUANG[no]
    limits='独立学术复原图框；仅能回查作者画法。原尺寸像素不与项目全城母框绑定。'
    if kind=='scholarly_pond_outline':
        limits+='面符外缘不可当成分期实测岸线。'
    elif kind=='scholarly_structure_symbol':
        limits+='图例符号不可量读真实堰体大小。'
    else:
        limits+='折点不具备测绘控制或精确河槽意义。'
    return dict(frame=f'HUANG-2026-FIG{no}',frame_size_px=size,kind=kind,paths=paths,path_labels=labels,
                coordinate_system='网页原图像素，左上原点，x向右、y向下。',
                source=f'黄学超《汉魏洛阳城周边的水利建设》，《中国历史地理论丛》2026年第3辑，第28—42、52页，图{no}《{title}》。',
                source_url=image_url,article_url='https://www.sohu.com/a/1082362449_121124389',
                publisher_url='https://zgld.cbpt.cnki.net/portal/journal/portal/client/paper/54295f2f542f9053ceb1930fc8765eea',
                source_png_sha256=checksum,method='核图例及标名后，按原图线或符号在可辨转折处人工取样；相交未自动设为古代节点。',
                interpretation=reading,endpoints='各笔段首末为出处图框读点；图幅裁切处不解释为古水道源头、终点。',
                limits=limits,registered_to_city=False,target_period_demonstrated=False)


def figure_geometry(rid):
    if rid not in {'W01','W03',*FIG2_WINDOWS}:
        return None
    is_course = rid in {'W01','W03'}
    fig, page = (4,8) if is_course else (2,5)
    result = {
        'frame':f'SUN-LIU-2025-FIG{fig}', 'frame_size_px':[2627,1658] if is_course else [2261,1805],
        'coordinate_system':'PDF内嵌原图像素，左上原点，x向右、y向下。独立出处图框。',
        'source_url':FIGURE_DOI+str(fig), 'pdf_url':PAPER_URL+'#page='+str(page),
        'source':'Sun & Liu, PLOS ONE 20 (2025), e0320159, PDF 第'+str(page)+'页图'+str(fig)+'。CC BY 4.0。',
        'source_pdf_sha256':PAPER_HASH,'embedded_jpeg_sha256':FIGURE_HASH[fig],
        'registered_to_city':False, 'target_period_demonstrated':False,
    }
    if is_course:
        result.update(kind='published_model_centerline', paths=[LUO if rid=='W01' else YI],
                      legend='图例 Northern Wei Luoyang Water System，浅蓝色带。北箭、0—2 km图尺在原图。',
                      assignment='原图未在色带上逐条标名。按城南、洛伊间四通市及两水汇合的上下游关系，将中部干线与南来支分别比读为洛、伊。',
                      endpoints=('西、东两端到图幅边界' if rid=='W01' else '西南图幅边界至接入另一色带处'),
                      method='依原图水色带取中轴折点，人工核读转折与交会。点间取直以复现图示，不量岸宽。',
                      limits='仅供核对2025年作者所绘复原格局。色带、合流点及其图示宽度未经北魏古岸或共同地面控制验证。')
    else:
        result.update(kind='historical_map_symbol', paths=[], label_window_xyxy_px=FIG2_WINDOWS[rid],
                      label=('苍龙海／即古狄泉' if rid=='W15' else '濛汜池'),
                      method='论文引《河南志》图二《后魏京城图》。按原尺寸记录池符和邻近题名所在矩形。',
                      limits='图签窗口用于定位题名。底图原为后世绘制的都城示意；不能描成古池岸。')
    return result


def load(path):
    return json.loads(path.read_text())


def records():
    all_entries=load(ROOT/'research/roads-water-r21/study.json')['water_records']
    rows={}
    for entry in all_entries:
        rid=entry['id']
        if rid not in PHRASES:
            continue
        period, limits=PHRASES[rid]
        category = '复合水工' if rid in ('W07','W34') else (
            '池、泉、陂及池组' if 15 <= int(rid[1:]) <= 30 else '河、渠、壕、沟')
        rows[rid]=dict(id=rid,name=entry['name'],group=category,period=period,
                       source='',relations=[],geometry=figure_geometry(rid),limits=limits)
        if rid in H_TRACES:
            if rows[rid]['geometry']:
                rows[rid]['additional_geometries']=[huang_geometry(rid)]
            else:
                rows[rid]['geometry']=huang_geometry(rid)
        if rid in QIAN_WINDOWS:
            if rows[rid]['geometry']:
                rows[rid].setdefault('additional_geometries',[]).append(qian_geometry(rid))
            else:
                rows[rid]['geometry']=qian_geometry(rid)
        if rid in ('W15','W16'):
            rows[rid]['limits']+=' 钱国祥图九分画天渊池、狄泉，图下正文却以苍龙海释天渊池，与《伽蓝记》的池名对应有异。'
    for folder in ('water-467', 'water-468'):
        data=load(BASE/folder/'readings.json')
        sources={s['id']: s for s in data['sources']}
        for plate in data['plates']:
            nodes={n['id']:n['label'].replace('\n','') for n in plate['nodes']}
            for s in plate['segments']:
                ids=EXTRA_468.get(s['id'],s.get('legacy_water_ids',[])) if folder=='water-468' else s.get('legacy_water_ids',[])
                for rid in ids:
                    # I09 applies to the group, not a separately identified pond inlet.
                    if rid not in rows or (s['id']=='I09' and rid in ('W17','W18','W19','W20','W21')):
                        continue
                    kind=s['relationship_type']
                    basis=s['reading'].replace('。；','。').replace('；','。')
                    if s['id']=='I09':
                        basis='原文在旱魃为害的条件下记谷水注之；西通谷水是群体联系。'
                    row=dict(id=f"{folder}/{s['id']}", **{'from':nodes[s['from']],'to':nodes[s['to']]},
                             kind=KINDS[kind],kind_code=kind,basis=basis,period=PHASES[s['period_class']],
                             locator=s['locator'],sources=[{'title':sources[k]['title'],'url':sources[k]['url']} for k in s['source_ids']],
                             limit=s['limit'].replace('。；','。'), source_url=sources[s['source_ids'][0]]['url'])
                    if s['id']=='I09':
                        row['limit']='古书概言诸海。仅在所述旱情语境记录补水，不得逐池分派通水量。'
                    rows[rid]['relations'].append(row)
    # Add two sharply different historical crossing relationships. Neither is a flow.
    g01=load(ROOT/'research/roads-water-r23/G01.json')
    for i,item in enumerate(g01['readings']):
        source=g01['sources'][2 if i==0 else 0]
        rows['W01']['relations'].append(dict(id='r23/G01-'+str(i+1),**{'from':item['start'],'to':item['end']},
                 kind='文献里距',kind_code='distance',basis=item['evidence'],period=item['scope'],
                 source_url=source['url'],sources=[{'title':source['title'],'url':source['url']}],locator=source['locator'],
                 limit='三条记载起点、年代和所指不同，不合并测距。'))
    g02=load(ROOT/'research/roads-water-r23/G02.json')
    for i,s in enumerate(g02['primary_sources']):
        rows['W31']['relations'].append(dict(id='r23/'+s['id'],**{'from':'城东石桥' if not i else '旅人桥','to':'七里涧'},
                kind='跨越',kind_code='crossing',basis=s['reading'],period='274年纪载' if not i else '282年营建的转述及续修',
                locator=s['locator'],source_url=s['url'],sources=[{'title':s['title'],'url':s['url']}],limit=g02['limits'][i]))
    for row in rows.values():
        refs=dict.fromkeys(s['title'] for r in row['relations'] for s in r['sources'])
        row['source']='；'.join(refs)
    for k in ('W11','W12','W29'):
        idx={'W11':'MW','W12':'ME','W29':'FANGHU'}[k]
        m=next(m for m in data['reported_measurements'] if m['id']==idx)
        rows[k]['reported_measurement']={key:m[key] for key in ('label','period','value_text','meaning','limit','locator')}
    return list(rows.values())


if __name__ == '__main__':
    OUT.write_text(json.dumps(records(),ensure_ascii=False,indent=2)+'\n')
