"""Build 76 road dossiers from location statements and independently framed figure readings."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "research/roads-water-r24/roads.json"
QIAN = "钱国祥《汉魏洛阳城城门与宫院门的考察研究》，《华夏考古》2018年第6期"
QIAN_URL = "https://k.sina.cn/article_2145932192_7fe853a001900gcbp.html?from=history"
FIGURES = {
    6: ("图六 北魏太极殿附近宫院门位置图", [453, 570], "223/w453h570/20190301/gRa5-htstzcc0180657.jpg", "0c8bbaaa229a5228739f4f94ca98e4e623a532b7cc8c7daef1491e105cabfa6d"),
    7: ("图七 太极殿东閤门平面示意图", [457, 408], "65/w457h408/20190301/U_NG-htstzcc0180712.jpg", "b221cf2eeeea435ef0221283bb0ab8cf413d483591b7f72a2d25814012d4fe48"),
    8: ("图八 太极殿宫院屋宇式院门平面示意图", [458, 424], "82/w458h424/20190301/U8g4-htstzcc0180727.jpg", "a8ed68478d4d4afeedddfe16908b87292e14a1bef535ecd51bb26592cff66dca"),
    9: ("图九 太极殿宫院廊道式院门平面示意图", [472, 451], "123/w472h451/20190301/66uX-htstzcc0180764.jpg", "de7c28a14571e789177a117fbbb5f5ea5d209dfbd033b3e8714fbbaed2338ecf"),
}
# The photographed publication is the sole coordinate reference for these paths.
# Screen axes and cropped edges are deliberately not converted into field coordinates.
def path(pid, name, kind, points):
    return dict(id=pid, name=name, kind=kind, points=points)


def figure(number, paths, note):
    label, size, urlpart, digest = FIGURES[number]
    return dict(frame=f"Q18-F{number:02}-sina", source=QIAN, locator=label, source_url=QIAN_URL,
                image_url=f"https://k.sinaimg.cn/n/translate/{urlpart}/w700d1q75cms.jpg",
                sha256=digest, image_size=size, axes="原幅左上为原点，x向右、y向下，单位像素",
                paths=paths, note=note, change="R24 对公开转载的发表图逐笔新增目读",
                common_frame=False)


def palace_figures():
    east_road = figure(7, [
        path("Q7-P05-W", "门南铺砖路图示西缘", "路面边缘", [[190,222],[190,357]]),
        path("Q7-P05-E", "门南铺砖路图示东缘", "路面边缘", [[282,222],[282,357]])],
        "取灰色铺砖路与两侧浅色地面的界线；南端止于图框，北端止于门基图示边缘。")
    context = figure(6, [
        path("Q6-P05-W", "门南道路总图西缘", "路面边缘", [[184,400],[184,528]]),
        path("Q6-P05-E", "门南道路总图东缘", "路面边缘", [[225,400],[225,528]])],
        "总图显示东閤门介于太极殿和太极东堂之间，向南的铺砖路只取图示范围。与放大图七分框。")
    threshold = figure(7, [
        path("Q7-G06-TH", "门限石沟槽近中线", "门限横断", [[202,147],[235,147],[275,147]]),
        path("Q7-G06-W", "西侧隔墙内端", "墙端", [[198,143],[198,162]]),
        path("Q7-G06-E", "东侧隔墙内端", "墙端", [[279,143],[279,162]])],
        "图示门限位于相向两隔墙之间，线段横跨通道；正文约4米为门道宽，4.3米另指础心间距。")
    roof_gate = figure(8, [
        path("Q8-G08-TH-N", "门限槽北段", "门限纵断", [[223,188],[223,218]]),
        path("Q8-G08-TH-S", "门限槽南段", "门限纵断", [[223,233],[223,252]]),
        path("Q8-G08-D", "砖砌暗渠示意带的中线局部", "暗渠图示", [[45,150],[46,225],[216,225],[286,225],[389,225],[443,225]]),
        path("Q8-G08-R", "门东标注铺砖路的灰带一缘", "路面边缘", [[291,248],[388,248]])],
        "只截取图八可读标记。渠带与门限投影相交，中断表示图上遮挡；流向、高程、上游下游及该砖路同P06的身份均待核。")
    corridor = figure(9, [
        path("Q9-G09-TH", "隔墙开口的门限沟槽", "门限横断", [[186,193],[224,193],[266,193]]),
        path("Q9-G09-IN", "庭院内侧踏道的图示折边", "踏道边", [[184,70],[184,42],[274,42],[274,70]]),
        path("Q9-G09-OUT", "庭院外侧踏道的图示折边", "踏道边", [[183,339],[183,359],[273,359],[273,339]])],
        "图为一个廊道式门实例；保留庭院内外踏道及隔墙门限。踏道两侧的雨落沟不据图面接成地下水道；不能复制成每处院门。")
    return {"P05":[east_road,context], "G06":[threshold], "G08":[roof_gate], "G09":[corridor]}


def east_gate_figures():
    """Source-frame readings of Huang's interpretive diagram, preserving obscured ink."""
    north = [
        path("H4-N1", "御道图示北缘，建春门外至渠线前", "研究图路缘", [[64,163],[110,164]]),
        path("H4-N2", "北缘，渠线与马市附近纵道之间", "研究图路缘", [[123,164],[190,165]]),
        path("H4-N3", "北缘，越图示交叉后至涧西", "研究图路缘", [[228,166],[300,167],[495,171],[740,172]]),
        path("H4-N4", "北缘，涧东至郭门西", "研究图路缘", [[776,173],[878,173]])]
    south = [
        path("H4-S1", "御道图示南缘，建春门外至渠线前", "研究图路缘", [[66,168],[109,169]]),
        path("H4-S2", "南缘，渠线与马市附近纵道之间", "研究图路缘", [[124,169],[191,170]]),
        path("H4-S3", "南缘，越图示交叉后至涧西", "研究图路缘", [[224,171],[300,172],[491,175],[740,177]]),
        path("H4-S4", "南缘，涧东至郭门西", "研究图路缘", [[777,177],[878,177]])]
    lower = [path("H4-DY1", "东阳门外北缘的近门一段", "研究图路缘", [[106,361],[181,363]]),
             path("H4-DY2", "东阳门外南缘的近门一段", "研究图路缘", [[105,366],[181,368]])]
    groups = {"O07":north+south,"T09":north+south,"O08":lower,"T11":lower,
              "B03":[path("H4-QILI","图题旅人桥（七里桥）所指过涧处","图上符号",[[760,175]])],
              "G10":[path("H4-EG","标作东郭门的门符，门道数未图示","图上符号",[[888,174]])]}
    return {k: dict(frame="HUANG-2026-FIG4",paths=v, image_size=[957,404],
                    sha256="724c347c9c42bb467c2ae7344341ef23b20c5538aa570784224ff02819e11556",
                    locator="第三节第一项图4，城东阳渠与道路研究示意",
                    source="黄学超《汉魏洛阳城周边的水利建设》，《中国历史地理论丛》2026年第3辑",
                    source_url="https://www.sohu.com/a/1082362449_121124389",
                    image_url="https://q8.itc.cn/q_70/images03/20260929/c557a8c2930c43f1ba434159a5b6a5c9.png",
                    note="R24 目读作者复原图。笔段止于可读图线，跳过墙门、水路、文字等交叠处；截点和双线显示间距均无实测含义。"
                         "门、桥或道路在同一幅图中的位置仅代表作者解释。多个档案可对应同一笔，不能重复合计。",
                    common_frame=False,origin_kind="published_reconstruction") for k,v in groups.items()}


def ward_geometry(rid):
    items=[
        ("F01","居中纵街（报道宽约22米）",[[145,94],[145,146]]),
        ("F02","西侧次级纵街（距居中纵街约86米）",[[35,100],[35,140]]),
        ("F03","东侧次级纵街（距居中纵街约86米）",[[255,100],[255,140]]),
        ("F04","居中横街",[[115,120],[175,120]]),
        ("F05","北侧次级横街（距居中横街约40米）",[[121,39],[169,39]]),
        ("F06","南侧次级横街（距居中横街约40米）",[[121,201],[169,201]])]
    return dict(frame="BAIMA-2024-RELATIONS", origin_kind="project_schematic", focus_path=rid,
                locator="白马寺北魏里坊六街：本项目据2024年度发掘汇报重绘的相对关系图",
                image_size=[290,240], paths=[path(key, name+("〔本条〕" if key==rid else ""),"方位示意短线",points)
                                            for key,name,points in items],
                source="郭晓涛《制里割宅：北魏洛阳里坊考古新进展》，2024年度河南考古工作成果交流会",
                source_url="https://www.sohu.com/a/844439767_121124392",
                note="北在上。报道指出三纵三横，两条居中道路解释为中央十字；其余道路各用一截短线表明相对方位。"
                     "报告未说明间距的测量基准，图上不设比例尺，两端、各次级交叉口和坊界未定位。"
                     "南坊门至中央十字距离也未公布。图中坐标仅为排版，未取得六街共同考古原图。",
                common_frame=False)

def read(file):
    return json.loads((ROOT / file).read_bytes())


# Each relation specifies the order in which its statement is read, not a traffic direction.
PAIRS = {
    "X01":[("西明门—青阳门大道","铜驼街","考古报道交会")],
    "X02":[("西阳门外大道北缘","白马寺坊门缺口","发掘位置"),("坊门缺口","坊内居中纵街","南北向接续")],
    "T01":[("宫前御道","左卫府","道东"),("宫前御道","右卫府","道西")],
    "T04":[("千秋门内道","西游园","道北")],
    "T08":[("建春门内御道","勾盾、典农、籍田三署","道南")],
    "T10":[("东石桥北大道","建阳里","道西"),("东石桥北大道","绥民里","道东")],
    "T15":[("桥南御道","四夷馆","道东"),("桥南御道","四夷里","道西")],
    "T22":[("东石桥南道","景兴尼寺","同道，所在一侧未载")],
    "T23":[("承明门","金墉城前东西大道","文献称两者相当")],
    "T24":[("杜子休宅门","御道","临道，未给门前里程")],
    "T25":[("大夏门内","宫城西北角附近","调查所述残段")],
    "T26":[("乐里道","东出阳渠处","水流转折叙述中的道路参照")],
    "P01":[("太极殿宫院东墙","司马门内道路","路在墙东"),("仓窖区西墙","司马门内道路","路在墙西")],
    "P02":[("二号宫门南侧铺砖段","二号宫门北侧铺砖段","南北门路")],
    "P03":[("二号宫门","南侧东西道路","距门南约23米，量距基点未明")],
    "P04":[("二号宫门","北侧东西道路","距门北约40米，量距基点未明")],
    "P05":[("东閤门","门南铺砖路","南北通行关系")],
    "P06":[("西端单门道","东堂北侧横道","门在道路西端"),("东堂北侧横道","发掘区东边","路延出发掘区")],
    "P07":[("东北角院落东围廊","夹道","夹道一侧"),("太极殿宫院东墙","夹道","夹道另一侧")],
    "P08":[("宫内仓窖区南侧道路","东西两侧仓窖","道路分隔")],
    "P09":[("千秋门","显阳殿北道路","西侧相通"),("显阳殿北道路","永巷东折门址","发掘转折与研究比定")],
    "P10":[("宫城西墙","墙外北魏路面","路面东接宫墙")],
    "P11":[("宫城东南角","东墙外道路探沟","沿墙往北约230米")],
    "F01":[("南坊门缺口","坊内居中纵街","坊门接入"),("坊内居中纵街","坊内居中横街","中央十字")],
    "F02":[("坊内居中纵街","西侧次级纵街","向西约86米")],
    "F03":[("坊内居中纵街","东侧次级纵街","向东约86米")],
    "F04":[("坊内居中横街","坊内居中纵街","中央十字")],
    "F05":[("坊内居中横街","北侧次级横街","向北约40米")],
    "F06":[("坊内居中横街","南侧次级横街","向南约40米")],
    "F07":[("里坊间道路集合","白马寺北魏里坊","共同分隔坊区，个体未分条")],
    "G01":[("宫前阊阖门门基","西、中、东三门道","门基内分道")],
    "G02":[("建春门门基","北、中、南三门道","门基内分道")],
    "G03":[("二号宫门三门道","门南北铺砖道路","门路对应，各道接点待核")],
    "G04":[("宫城西垣","神虎门三门道","西侧宫门比定")],
    "G05":[("宫城东墙","东掖门三门道","东墙最南侧门址")],
    "G06":[("东閤门地面门道","南侧铺砖路","地面通路"),("太极主殿","太极东堂","上层阁道解释")],
    "G07":[("西端单门道","东堂北侧东西横道","道路西端开门")],
    "G08":[("东堂北侧宫院","屋宇式单门道","宫院西端开门")],
    "G09":[("庭院内踏道","廊房隔墙门限","同一示例门，分处内侧及隔墙"),("隔墙门限","庭院外踏道","同一示例门，庭院内外可通")],
    "G10":[("七里桥","东郭三门","向东一里")],
    "G11":[("西阳门外大道北缘","白马寺居中纵街","经约7.5米缺口相接")],
    "G12":[("二号宫门","三号宫门","三号居北"),("三号宫门","太极殿","太极殿居北")],
    "G13":[("永巷东端折角","单门道","门控制折角南北交通")],
    "G14":[("太极殿北侧东西廊庑","三处门道","同一廊庑门道组")],
    "B02":[("东石桥","桥北大道","桥北路段"),("东石桥","桥南道路","桥南路段")],
    "B03":[("崇义里","七里桥","桥在里东"),("七里桥","东郭三门","桥东一里")],
    "B04":[("宣阳门","洛水永桥","门外四里"),("永桥","桥南御道","通至河以南地段")],
    "B05":[("城西阊阖门","长分桥","出城七里")],
}
RELATION_LABEL = dict(north_of="在其北", south_of="在其南", east_of="在其东", west_of="在其西",
                      outside_gate="门外", inside_gate="门内", inside="在内", outside="在外",
                      in_front_of="在前", faces="面对", crosses="跨越", related_gate="关联城门",
                      associated_with_gate="关联城门", on_south_road_of="南侧道路沿线",
                      associated_access_via="通行关系", eastward_extent_to="东向所及",
                      passes="经过", has_north="北侧有", crosses_or_on_water="跨越或设于水上")


def joined(value):
    return " ".join(value) if isinstance(value,list) else (value or "")


def place_edges(record, places):
    # A temple mentioned by a source is a road anchor, never its implied endpoint.
    canonical = set(record["entity_ids"])
    target_keys = canonical | {places[key]["name"] for key in canonical
                               if places[key].get("type") in {"road", "bridge", "道路", "桥"}}
    edges = []
    for place in places.values():
        for entry in place.get("location_constraints", []):
            target = entry.get("target_id") or entry.get("target")
            if not isinstance(target,str) or entry.get("relation") not in RELATION_LABEL:
                continue
            if place["id"] not in canonical and target not in target_keys:
                continue
            other = places.get(target,{}).get("name") or entry.get("target_name") or target
            basis = entry.get("source_quote") or place.get("source_quote") or ""
            if not basis:
                continue
            edges.append({"from":place["name"], "to":other,"kind":RELATION_LABEL[entry["relation"]],
                          "basis":basis, "source":place.get("source_ref"),"source_url":place.get("source_url"),
                          "status":entry.get("evidence_kind") or entry.get("basis") or "据文献整理",
                          "distance":entry.get("distance_text") or entry.get("distance_original")})
    return edges


def original_geometry(record, frames, sources):
    refs = record.get("geometry_refs", [])
    if not refs:
        return None
    frame = frames[refs[0]["frame_id"]]
    paths = []
    for ref in refs:
        native = ref["native_geometry"]
        if isinstance(native,dict):
            coords = native["coordinates"]
            if native["type"] == "MultiPoint":
                parts = [[point] for point in coords]
            else:
                parts = coords
        elif ref["kind"] == "source_passage_polygon":
            parts = [native]
        else:
            parts = native
        for coords in parts:
            n = len(paths) + 1
            names = {"endpoint_only":"图面读点", "source_trace":"来源图原笔段", "symbol":"图示桥符读点",
                     "trace":"后出复原图原笔段", "directional_arrows":"发表图走向箭杆",
                     "source_passage_polygon":"门道局部轮廓"}
            label = names[ref["kind"]]
            paths.append(path(f"{record['id']}-S{n:02}",f"{label} {n}",label,coords))
    source_ids = frame.get("source_refs") or record["source_refs"]
    source = sources.get(source_ids[-1] if frame.get("source_refs") else source_ids[0],{})
    frame_url = frame.get("image",{}).get("source_url") or source.get("url")
    size = frame.get("image_size")
    if size is None and frame.get("image",{}).get("width"):
        size = [frame["image"]["width"],frame["image"]["height"]]
    return dict(frame=frame["id"], paths=paths, image_size=size, source=frame.get("name") or frame.get("title"),
                locator=frame.get("locator") or refs[0]["source_path"], source_url=frame_url,
                note=refs[0]["scope"], change="继承并逐段关联原图笔迹／读点",common_frame=False)


def make():
    cat = read("research/roads-r62/catalog.json")
    places = {p["id"]:p for p in read("research/v2.4/data/places.json")["entities"]}
    sources = {s["id"]:s for s in cat["sources"]}
    frames = {f["id"]:f for f in cat["frames"]}
    local = read("research/roads-water-r23/local-map.json")
    jcframe = next(f for f in local["frames"] if f["id"]=="Q18-F02-sina")
    new = palace_figures()
    east = east_gate_figures()
    result = []
    for r in cat["records"]:
        rid = r["id"]
        if rid.startswith("R"):
            continue
        refs = [sources[s] for s in r["source_refs"]]
        source = next((s for s in refs if s.get("url")),refs[0])
        origin = (source.get("title") or source["id"]) + ("，"+str(source["locator"]) if source.get("locator") else "")
        edges = place_edges(r, places)
        pairs = PAIRS.get(rid, [])
        if rid.startswith("O"):
            pairs = [(r["start"],r["end"],"后出复原图内的地段关系")]
        for a,b,kind in pairs:
            if any({edge["from"], edge["to"]} == {a, b} and not any(ch in kind for ch in "里米")
                   for edge in edges):
                continue
            edges.append({"from":a,"to":b,"kind":kind,"basis":r["locatable_segment"],"source":origin})
        if not edges:
            raise ValueError(f"No attested relation: {rid}")
        primary = original_geometry(r,frames,sources)
        secondary = []
        if rid in new:
            primary,*secondary = new[rid]
        if rid in east:
            if primary:
                secondary.append(east[rid])
            else:
                primary=east[rid]
        if rid in {"F01","F02","F03","F04","F05","F06"}:
            primary=ward_geometry(rid)
        if rid=="G02":
            primary = dict(frame=jcframe["id"],paths=[path(x["id"], x["name"], "门道局部图示", x["xy"])
                           for x in local["linework"] if x["frame"]==jcframe["id"]],
                           image_url=jcframe["image_url"], image_size=jcframe["frame_size_px"], sha256=jcframe["sha256"],
                           source=QIAN, locator=jcframe["figure"], source_url=QIAN_URL,
                           note="R23继承；北门道下暗渠与南门道车辙分读。暗渠的汉晋相及北魏填塞不与通车年段合并。",common_frame=False)
        limits = joined(r["missing_evidence"])
        if rid=="G08":
            limits += " 图八的屋宇门与P06西端G07单门道是否同址仍待验证。"
        if rid in new:
            source_url=QIAN_URL
            origin=QIAN+"，"+primary['locator']
            for edge in edges:
                if rid=="G09":
                    edge.update(basis=primary["locator"],source=origin,source_url=source_url)
        else:
            source_url=source.get("url","")
        result.append(dict(id=rid,name=r["name"], group=r["group"],period=r["period"],
                           source=origin,source_url=source_url,source_ids=r["source_refs"],
                           source_catalog="research/roads-r62/catalog.json",source_record_id=rid,
                           start=r["start"],end=r["end"],segment=r["locatable_segment"],
                           quote=r.get("source_quote",""),relations=edges, geometry=primary,
                           supplementary_geometry=secondary,limits=limits,
                           reported_metrics=r.get("reported_metrics",[]),full_target_route=False))
    if len(result)!=76 or len({row["id"] for row in result})!=76:
        raise ValueError("Expected 76 distinct source records.")
    return result


if __name__=="__main__":
    DEST.parent.mkdir(exist_ok=True)
    DEST.write_text(json.dumps(make(), ensure_ascii=False,indent=2)+"\n")
