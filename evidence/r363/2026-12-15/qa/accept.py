"""Extract the actual Actions reports and match their screenshots and asset digests."""
import sys,json,io,hashlib,re,os,zipfile,datetime,shutil
from pathlib import Path,PurePosixPath
from PIL import Image
root=Path('archive')
ci=Path('ci')
pub=Path(os.environ['REPO'])/'research/places-r363'
def sha(data):return hashlib.sha256(data).hexdigest()
def write(p,d):
 p.parent.mkdir(exist_ok=True,parents=True)
 if isinstance(d,bytes):p.write_bytes(d)
 else:p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def load(p):return json.loads(p.read_bytes())
SITE='https://mechgouki.github.io/luoyang-city/'
HEAD='855d0296c633b43f1113e3c1a753ec53c0af665b'
preview='b374bb407ef512a9095e8876aaec369fdc75d861'
PHASE=sys.argv[1]
COMMIT=sys.argv[2] if len(sys.argv)>2 else None
name={'pr':'homepage-r28-build-evidence','build':'homepage-r28-build-evidence','live':'homepage-r28-live-evidence','http':'roads-water-r22-live-evidence'}
ids=['10a','10b','10c','10d']+list(map(str,range(11,17)))
web=load(pub/'manifest.json')
reg=load(pub/'register.json')
actions=root/'actions'
def artifact(phase):
 meta=load(ci/(phase+'.meta.json'))
 zip_path=ci/(phase+'.zip')
 assert meta['name']==name[phase]
 assert zip_path.stat().st_size==meta['size_in_bytes'] and 'sha256:'+sha(zip_path.read_bytes())==meta['digest']
 assert not meta['expired']
 wf=meta.get('workflow_run',{})
 item={k:v for k,v in meta.items() if k in ('id','name','size_in_bytes','digest','created_at','updated_at','expired','expires_at','head_sha','run_id')}
 item.update({k:v for k,v in dict(head_sha=wf.get('head_sha'),run_id=wf.get('id')).items() if v})
 if item.get('head_sha'):assert item['head_sha']==(HEAD if phase=='pr' else COMMIT)
 write(actions/phase/'artifact.json',item)
 z=zipfile.ZipFile(zip_path);names=z.namelist()
 assert z.testzip() is None and len(names)==len(set(names))
 assert all(not PurePosixPath(k).is_absolute() and '..' not in PurePosixPath(k).parts and '\\' not in k for k in names)
 return z,item
def check_place(d,device,ver):
 assert d['device']==device and d['status']=='passed' and d['source_commit']==ver
 assert d['frames']==ids and d['deep_link']=='16' and d['compare']=='12' and d['modes']==['old','split','new']
 assert d['page'].endswith('/places-r363/index.html')
 assert set(d['images'].keys())==set(ids+['old','split']) and len(set(d['images'].values()))==12
 rows=d['downloads']
 assert set(rows)=={'12-new.webp','atlas.pdf','city.jpg'}
 for key,value in rows.items():
  ref={'12-new.webp':'plates/12-new.webp','atlas.pdf':'atlas.pdf'}.get(key)
  assert value['sha256']==(web[ref] if ref else reg['new_sha256'])
  assert value['bytes']==((pub/ref).stat().st_size if ref else 31597499)
def browser(phase):
 z,record=artifact(phase)
 docs={};images={};count={}
 for device in ['desktop','mobile']:
  raw=z.read(device+'.json');r=json.loads(raw);docs[device]=r
  assert r['status']=='passed' and r['device']==device and r['page_errors']==[]
  ver=r['source_commit']
  if phase=='pr':assert ver in {HEAD,preview},ver
  else:assert ver==COMMIT
  assert r['places_r363']['page']==r['destinations']['街坊与山水']
  if phase=='live':assert r['places_r363']['page']==SITE+'places-r363/index.html'
  check_place(r['places_r363'],device,ver)
  for k in ['axis_r36','light_r356']:
   assert r[k]['status']=='passed' and r[k]['source_commit']==ver
  for path,sig in r['screenshots'].items():
   data=z.read(path)
   assert sha(data)==sig and path.startswith(device+'-') and path.endswith('.png')
   if path.startswith(device+'-r363-'):
    with Image.open(io.BytesIO(data)) as image:
     assert image.format=='PNG' and image.width>=300 and image.height>=200
     image.verify()
    key=path[len(device+'-r363-'):-4]
    assert r['places_r363']['images'][key]==sig
    outkey=Path('screens')/path
    target=actions/outkey
    if target.is_file() and sha(target.read_bytes())!=sig:outkey=Path(phase)/path
    write(actions/outkey,data)
    images[path]=dict(path=outkey.as_posix(),bytes=len(data),sha256=sig)
  count[device]=len(r['screenshots'])
  write(actions/phase/(device+'.json'),raw)
 z.close()
 assert len(images)==24 and len(set(d['source_commit'] for d in docs.values()))==1
 summary=dict(status='passed',head=record.get('head_sha'),commit=ver,checked_screenshots=sum(count.values()),screenshots_by_device=count,topic_images=images)
 write(actions/phase/'summary.json',summary)
 print(phase,ver,count,'R36.3',len(images),flush=True)
 return docs
def http():
 z,record=artifact('http')
 raw=z.read('live-http.json');z.close();report=json.loads(raw);write(actions/'http/live-http.json',raw)
 assert report['status']=='passed' and report['commit']==COMMIT and report['base_url'].rstrip('/')+'/'==SITE
 info=load(root/'live/build-info.json');hs=info['files_sha256'];assert info['source_commit']==COMMIT
 files={f['path']:f for f in report['files']}
 assert len(files)==len(report['files'])==report['checked_files']==1838
 assert set(hs)-set(files)=={'.nojekyll'} and not set(files)-set(hs)
 for path,f in files.items():
  assert f['status']=='passed' and f['sha256']==hs[path] and f['bytes']>=0
 section=report['places_r363']
 assert section['issues']==list(map(str,range(10,17))) and section['regions']==10 and section['pages']==12 and section['gaps']==24
 assert section['master_sha256']==reg['new_sha256'] and section['delta_sha256']==web['city.dat'] and section['atlas_sha256']==web['atlas.pdf']
 independent=load(root/'live/independent.json')
 assert independent['commit']==COMMIT and independent['status']=='passed'
 for row in independent['rows']:
  assert all(files[row['path']][k]==row[k] for k in ('sha256','bytes'))
 for device in ['desktop','mobile','compact']:
  r=load(Path('qa/live')/(device+'.json'))
  check_place(r,device,COMMIT)
  assert r['page']==SITE+'places-r363/index.html'
  write(root/'live'/(device+'.json'),r)
  for key,digest in r['images'].items():
   name=device+'-r363-'+key+'.png'
   data=(Path('qa/live')/name).read_bytes()
   assert sha(data)==digest
   if device=='compact' or sha((actions/'screens'/name).read_bytes())!=digest:write(root/'live'/name,data)
 result=dict(status='passed',commit=COMMIT,files=len(files),bytes=sum(a['bytes'] for a in files.values()),topic_files=sum(k.startswith('places-r363/') for k in files),independent_reads=len(independent['rows']),http_retries=report.get('http_retries'),versions=section)
 write(actions/'http/summary.json',result)
 print('Public HTTPS',len(files),result['bytes'],result['topic_files'])
 return result
if PHASE in ['pr','build','live']:browser(PHASE)
if PHASE=='all':
 docs={stage:browser(stage) for stage in ['pr','build','live']}
 comparisons={}
 for x,y in [('pr','build'),('build','live')]:
  a,b=docs[x],docs[y]
  pair={}
  for device in ['desktop','mobile']:
   ref=a[device]['screenshots'];data=b[device]['screenshots']
   assert set(ref)==set(data)
   diff=[key for key,v in ref.items() if data[key]!=v]
   pairs=[key for key in diff if '-r363-' in key]
   assert a[device]['places_r363']['downloads']==b[device]['places_r363']['downloads']
   pair[device]=dict(screenshots=len(data),identical=len(data)-len(diff),differences=diff,places_identical=12-len(pairs),places_changed=pairs)
  comparisons[x+'--'+y]=pair
  print(x,y,[(k,v['identical'],v['places_identical']) for k,v in pair.items()])
 pages=http()
 write(actions/'comparison.json',dict(commit=COMMIT,comparisons=comparisons))
