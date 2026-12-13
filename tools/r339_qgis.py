"""Generate and relocate the editable QGIS 3.40 project. Invoke with system Python and GDAL."""
import os,sys
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from osgeo import osr,ogr,gdal
from qgis.core import (QgsApplication, QgsProject, Qgis, QgsVectorLayer, QgsRectangle, QgsReferencedRectangle,
    QgsPalLayerSettings,QgsTextFormat,QgsTextBufferSettings,QgsVectorLayerSimpleLabeling,
    QgsMapSettings,QgsMapRendererParallelJob,QgsLineSymbol,QgsMarkerSymbol,QgsFillSymbol,
    QgsPrintLayout,QgsLayoutItemMap,QgsLayoutPoint,QgsLayoutSize,QgsLayoutItemLabel)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor,QFont
from r339_data import *

# Top layer first. Hollow marks are typographic positions, never new archaeological points.
# Key, display name, geometry, visibility, colour, line width / diameter, pattern
spec=[
 ('breaks','断口端点 · 只核读',1,False,'#ad2317',3,'cross'),
 ('source','来源图 · 位置参照',1,True,'#183931',2.3,'square'),
 ('candidate','文献方位 · 空心候选',1,True,'#9f3729',1.9,'circle'),
 ('parts','局部构件',3,True,'#587262',.3,'solid'),
 ('detail','门址与寺院线',2,True,'#245648',.34,'solid'),
 ('wall','墙段 · 据来源图',5,True,'#234940',.9,'solid'),
 ('edge','外郭相关遗存范围',5,True,'#8b8268',.46,'dash dot'),
 ('axis','南北主轴',2,True,'#965922',.52,'solid'),
 ('bridge','永桥 · 过河候选',2,True,'#a3241e',.54,'dash'),
 ('street','城街',2,True,'#b87d4a',.37,'solid'),
 ('gate','门道与对读线',2,True,'#b58457',.34,'dash'),
 ('south','南郊读线',2,True,'#a78261',.32,'dash'),
 ('localroad','宫门与寺院局部路段',2,True,'#9d611b',.27,'solid'),
 ('river','水道与岸线',2,True,'#28768c',.48,'solid'),
 ('ditch','寺沟',2,True,'#28768c',.36,'solid'),
 ('r_compare','道路对照 · 不续接',2,False,'#907250',.3,'dot'),
 ('w_compare','水系对照 · 不续接',2,False,'#4d8899',.3,'dot'),
 ('marks','局部门符',1,False,'#607260',1.6,'square'),
 ('notes','异图题签',1,False,'#71786b',1.4,'diamond'),
 ('scales','尺度片 · 非建筑复原',3,False,'#857755',.2,'dash'),
 ('old_signs','旧题签 · 封存对照',1,False,'#928066',1.5,'cross'),
 ('catalogue','文献目录 · 339 条',100,False,'',0,''),
 ('relations','文献关系 · 302 条',100,False,'',0,'')]
by_feature=dict(zip('封存旧签 尺度片 参照点 外郭范围 墙段 构件面 构件线'.split(),'old_signs scales source edge wall parts detail'.split()))
by_segment=dict(zip('异图题签 局部门符 水系 寺沟 水系对照 主轴 城街 门道 过河候选 南郊读线 局部路段 道路对照'.split(),
                    'notes marks river ditch w_compare axis street gate bridge south localroad r_compare'.split()))
fields='uid name caption class phase period limits source url linked'.split()

def package(d,folder):
    osr.UseExceptions();ogr.UseExceptions();gdal.UseExceptions()
    c=osr.SpatialReference();c.ImportFromEPSG(4610);c.SetProjCS('Luoyang | Xian 1980 local AEQD')
    lon,lat=d['frame']['origin_longitude_latitude'];c.SetAE(lat,lon,0,0)
    assert abs(c.GetSemiMajor()-6378140)<.001 and abs(c.GetInvFlattening()-298.257)<1e-6
    db=ogr.GetDriverByName('GPKG').CreateDataSource(str(folder/'Luoyang.gpkg'))
    layers={}
    for key,title,g,*rest in spec:
        layer=db.CreateLayer(key,c if g!=100 else None,g,options=['SPATIAL_INDEX=NO'] if g!=100 else [])
        layers[key]=layer
        for field in fields:layer.CreateField(ogr.FieldDefn(field,ogr.OFTString))
    def add(key,uid,name,caption,kind,phase='',period='',limits='',source='',url='',linked='',geo=None):
        lay=layers[key];f=ogr.Feature(lay.GetLayerDefn())
        for fld,val in zip(fields,[uid,name,caption,kind,phase,period,limits,source,url,linked]):
            f.SetField(fld,str(clean(val)))
        if geo:
            geom=ogr.CreateGeometryFromJson(json.dumps(geo));assert geom.GetGeometryType()==lay.GetGeomType()
            f.SetGeometry(geom)
        assert lay.CreateFeature(f)==0
    db.StartTransaction()
    records={p['id']:p for p in rows(d)}
    for k,p in records.items():
        params=(k,p['name'],p['short'],p['role'],p['phase'],p['period'],p['rule']+p['detail'],p['source'],p['url'],p['carrier'])
        add('catalogue',*params)
        if p['role']=='方位候选':add('candidate',*params,geo=dict(type='Point',coordinates=p['xy']))
    for r in d['relations']:
        add('relations',r['id'],r['label'],r['label'],r['kind'],r['status'],limits=r['method'],source=r['refs'],
            linked=clean(r['a'])+' | '+clean(r['b']))
    for k,v in d['features'].items():
        kind=featureclass(k,v);link=SOURCE_KEYS.get(k,'')
        caption=records[link]['short'] if link else v['label'].replace('遗址位置参考','').replace('位置参考','')
        add(by_feature[kind],k,v['label'],caption,kind,period=v['period'],limits=v['limits'],source=v['source_frame_id'],linked=link,geo=v['geometry'])
    for k,v in d['segments'].items():
        kind=segclass(k,v);xy=v['world'];geom=dict(type='Point',coordinates=xy[0]) if len(xy)==1 else dict(type='LineString',coordinates=xy)
        add(by_segment[kind],k,v['name'],v['name'],kind,v['stage'],v['period'],v['limits'],clean(v['source'])+' '+clean(v['locator']),v['url'],v['records'],geom)
    for g in d['gaps']:
        for j,p in enumerate(g['points']):
            add('breaks',g['id']+'-'+'AB'[j],g['label'],g['id'],'断口端点',limits=g['note'],linked=g[['one','two'][j]],geo=dict(type='Point',coordinates=p))
    db.CommitTransaction()
    totals={k:l.GetFeatureCount() for k,l in layers.items()}
    db.Close()
    (folder/'frame.json').write_bytes(encode(dict(input_sha256=used(d),base=SOURCE,frame=d['frame'],counts=totals)))
    return totals

def label(layer,candidate):
    pal=QgsPalLayerSettings();pal.fieldName='caption';pal.dist=1.5
    tf=QgsTextFormat();tf.setFont(QFont('Noto Sans CJK SC'));tf.setSize(9 if candidate else 11)
    tf.setColor(QColor('#914333' if candidate else '#183931'))
    buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(.8);buf.setColor(QColor('#fffef7'));tf.setBuffer(buf)
    pal.setFormat(tf);pal.priority=3 if candidate else 9
    layer.setLabeling(QgsVectorLayerSimpleLabeling(pal));layer.setLabelsEnabled(True)

def project(folder,counts):
    p=QgsProject.instance();p.clear();p.setFileName(str(folder/'Luoyang.qgz'));p.setFilePathStorage(Qgis.FilePathType.Relative)
    p.setTitle(TITLE+' · 图源与文献 R33.9');p.setBackgroundColor(QColor('#fbf8ee'))
    groups=[p.layerTreeRoot().addGroup(x) for x in ['位置与文献','遗存与构件','道路与水系','校核对照 · 默认隐藏','文献表']]
    for i,(key,name,g,visible,color,width,style) in enumerate(spec):
        l=QgsVectorLayer(str(folder/'Luoyang.gpkg')+'|layername='+key,name,'ogr')
        assert l.isValid() and l.featureCount()==counts[key],key
        l.setDisplayExpression('"name"');l.setCustomProperty('r339/id',key)
        if g==1:
            sym=QgsMarkerSymbol.createSimple(dict(name=style,color='255,255,250,0' if key=='candidate' else color,outline_color=color,outline_width='.28',size=str(width)))
            if key in ['source','candidate']:label(l,key=='candidate')
        elif g==3:sym=QgsFillSymbol.createSimple(dict(color='202,215,199,145',outline_color=color,outline_width=str(width),outline_style=style))
        elif g!=100:sym=QgsLineSymbol.createSimple(dict(line_color=color,line_width=str(width),line_style=style))
        if g!=100:l.renderer().setSymbol(sym)
        if key=='source':
            assert l.crs().isValid() and not l.crs().isGeographic()
            p.setCrs(l.crs())
        p.addMapLayer(l,False);node=groups[0 if i<3 else 1 if i<7 else 2 if i<15 else 3 if g!=100 else 4].addLayer(l)
        node.setItemVisibilityChecked(visible)
    extent=QgsRectangle(-5420,-8050,6730,2900)
    p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent,p.crs()))
    layout=QgsPrintLayout(p);layout.initializeDefaults();layout.setName('A1 · 工作底图 1∶22 000')
    layout.pageCollection().pages()[0].setPageSize(QgsLayoutSize(841,594))
    item=QgsLayoutItemMap(layout);layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(15,35));item.attemptResize(QgsLayoutSize(811,535))
    item.zoomToExtent(extent);item.setScale(22000);item.setFrameEnabled(True)
    for text,y,sz in [(TITLE+'   /   R33.9   ·   图源核对用工作底图',8,38),
        ('北向上   ｜   主图 1 ∶ 22 000   ｜   空心为文献方位，断口未续接   ｜   印刷请使用分层原图或配套 PDF',574,21)]:
        lab=QgsLayoutItemLabel(layout);layout.addLayoutItem(lab);lab.setText(text)
        lab.setFont(QFont('Noto Sans CJK SC',sz));lab.adjustSizeToText();lab.attemptMove(QgsLayoutPoint(15,y))
    assert p.layoutManager().addLayout(layout)
    assert p.write(),p.error()
    p.clear()

def reopen(folder,counts,proof):
    p=QgsProject.instance();p.clear();assert p.read(str(folder/'Luoyang.qgz')),p.error()
    assert p.crs().isValid() and 'aeqd' in p.crs().toProj()
    assert len(p.mapLayers())==len(spec)
    for l in p.mapLayers().values():
        k=l.customProperty('r339/id')
        assert l.isValid() and Path(l.source().split('|')[0]).resolve()==folder/'Luoyang.gpkg' and l.featureCount()==counts[k],k
        assert not l.isSpatial() or l.crs()==p.crs()
    assert len(p.layoutManager().layouts())==1
    print(p.crs().toProj(),counts)
    settings=QgsMapSettings();settings.setLayers([l for l in p.layerTreeRoot().layerOrder() if l.isSpatial() and p.layerTreeRoot().findLayer(l.id()).isVisible()])
    settings.setDestinationCrs(p.crs());settings.setExtent(p.viewSettings().defaultViewExtent())
    settings.setOutputSize(QSize(1700,1500));settings.setBackgroundColor(QColor('#fbf8ee'))
    job=QgsMapRendererParallelJob(settings);job.start();job.waitForFinished()
    assert not job.errors() and job.renderedImage().save(str(proof))
    p.clear()
if __name__=='__main__':
    app=QgsApplication([],False);app.initQgis()
    try:
        d=json.loads((SITE/PRIOR/'study.json').read_bytes());check(d)
        z=SRC/'gis.zip'
        if '--check' not in sys.argv:
            with TemporaryDirectory() as td:
                folder=Path(td).resolve();counts=package(d,folder);project(folder,counts)
                with ZipFile(z,'w',ZIP_DEFLATED,compresslevel=9) as out:
                    for file in ['Luoyang.gpkg','Luoyang.qgz','frame.json']:out.write(folder/file,file)
                    out.write(SRC/'GIS.md','README.md')
        with TemporaryDirectory() as td:
            folder=Path(td).resolve()
            with ZipFile(z) as data:data.extractall(folder)
            meta=json.loads((folder/'frame.json').read_bytes());assert used(d)==meta['input_sha256']
            reopen(folder,meta['counts'],Path('qgis-proof.png'))
    finally:app.exitQgis()

