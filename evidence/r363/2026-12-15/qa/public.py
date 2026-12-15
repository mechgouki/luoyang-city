"""Independent R36.3 public inventory, document, data and image verification."""
import sys,os,time,json,re,hashlib,io,datetime,subprocess,shutil
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote
from urllib.request import build_opener,HTTPRedirectHandler,Request
from concurrent.futures import ThreadPoolExecutor,as_completed
from pypdf import PdfReader
from PIL import Image
SITE='https://mechgouki.github.io/luoyang-city/'
P='places-r363/'
BASE='330d9ca04067080c0fe25caf3f8181e57271fa53'
sha=lambda b:hashlib.sha256(b).hexdigest()
out=Path('archive/live');out.mkdir(exist_ok=True,parents=True)
tmp=Path('work/live-check');tmp.mkdir(exist_ok=True,parents=True)
commit=sys.argv[1]
assert re.fullmatch('[0-9a-f]{40}',commit)
prev=Path('archive/previous/build-info.json').read_bytes()
assert sha(prev)=='0cba44c04d71862695a24a482e217216760e7e63e3843a75a79fc6261bb8b167'
prior=json.loads(prev);assert prior['source_commit']==BASE
before=prior['files_sha256']
repo=Path(os.environ['REPO'])
pub=repo/'research/places-r363'
master='a15ffed896461f2efe12e9d6372c4dc0738f9f3368f19caaa362cf9c5729c082'
class Direct(HTTPRedirectHandler):
 def redirect_request(self,*a):raise ValueError('unexpected redirect')
def read(path,expected=None):
 assert re.fullmatch(r'[\w.-]+(?:/[\w.-]+)*',path) and not {'..','.'}.intersection(path.split('/'))
 fail=[]
 for n,pause in enumerate([0,3,8,12,18,30]):
  if pause:time.sleep(pause)
  url=SITE+quote(path)+(f'?rev={commit}&read={n}' if n else '')
  try:
   req=Request(url,headers={'User-Agent':'Luoyang-R36.3-Acceptance','Cache-Control':'no-cache','Accept-Encoding':'identity'})
   with build_opener(Direct()).open(req,timeout=80) as r:
    if r.status!=200 or r.geturl()!=url:raise ValueError('unexpected response')
    data=r.read(100000001)
   sig=sha(data)
   if len(data)>100000000 or not len(data):raise ValueError('unexpected length')
   if expected and sig!=expected:raise ValueError(f'sha mismatch {sig}')
   if path=='build-info.json' and json.loads(data)['source_commit']!=commit:raise ValueError('previous commit still visible')
   return data,dict(path=path,sha256=sig,bytes=len(data),url=url,status=200,previous_attempts=fail)
  except (OSError,HTTPException,KeyError,ValueError) as e:fail.append(str(e))
 raise RuntimeError((path,fail))
start,initial=read('build-info.json')
(out/'build-info.json').write_bytes(start)
b=json.loads(start); f=b['files_sha256']; info=b['places_r363']
assert b['source_commit']==commit
assert info['version']=='places-r363.1' and info['input_commit']==BASE and info['master_sha256']==master
assert info['new_field_points']==info['new_water_links']==0 and info['dimensions']==[15360,8640]
assert info['period']==[516,528] and info['page']==P+'index.html'
assert all(prior[k]==b[k] for k in ('axis_r36','light_r356','high_view_r30'))
assets={k for k in f if k.startswith(P)}
renamed=(set(f)-set(before))-assets
missing=set(before)-set(f)
assert len(renamed)==len(missing)==11
replacements={BASE:commit}
def revised(data):
 for a,b2 in replacements.items():data=data.replace(a.encode(),b2.encode())
 return data
mapped={}
for path in (*sorted(missing),'index.html','v3.0-dual.html','release.json'):
 assert sha((Path('archive/previous')/path).read_bytes())==before[path]
for _ in range(12):
 for path in sorted(missing):
  assert re.fullmatch('_assets/[a-f0-9]{20}-(?:runtime[.]js|data[.]json)',path)
  digest=sha(revised((Path('archive/previous')/path).read_bytes()))
  target=path.replace(before[path][:20],digest[:20])
  if target in renamed and f[target]==digest:
   replacements[before[path][:20]]=digest[:20]
   mapped[path]=target
assert set(mapped)==missing and set(mapped.values())==renamed
print('Rebuilt hashed filenames using only the new commit and dependent digests:',len(mapped))

assert '.nojekyll' in f and len(assets)==33 and len(f)==1839
unchanged=[k for k in before if k.startswith(('light-r356/','axis-r36/')) and '/archive/' not in k]
assert all(before[k]==f[k] for k in unchanged)
changed=[k for k in sorted(before) if before[k]!=f.get(k)]
pictures=[k for k in before if Path(k).suffix.lower() in ('.jpeg','.png','.webp','.jpg','.tif','.tiff')]
changed_images=[k for k in pictures if before[k]!=f.get(k)]
print('prior bitmap differences',changed_images,flush=True)
hero={prior['high_view_r30'][k] for k in ('art_full','art_small')}
assert all(before[k]==f[k] for k in hero)
paths=assets|hero|renamed|{k for k in f if k.startswith('axis-r36/')}|{'index.html','v3.0-dual.html','release.json','light-r356/master.jpg','light-r356/mobile.jpg','light-r356/geometry/anchors.json','light-r356/geometry/control.svg','light-r356/index.html','light-r356/finish.pdf','high-view-r30/index.html'}|set(changed_images)
payload={}; rows={}
with ThreadPoolExecutor(max_workers=5) as ex:
 futs={ex.submit(read,k,f[k]):k for k in sorted(paths)}
 for task in as_completed(futs):
  k=futs[task];payload[k],rows[k]=task.result()
  if len(rows)%12==0 or len(rows)==len(paths):print(len(rows),len(paths),flush=True)
for k in assets:
 if not k.startswith(P+'archive/'):assert payload[k]==(pub/k[len(P):]).read_bytes(),k
nav='<a href="./places-r363/index.html">街坊与山水</a>'.encode()
for k in ['index.html','v3.0-dual.html']:
 assert payload[k].count(nav)==1 and payload[k].replace(nav,b'')==payload[P+'archive/'+k]
for k in ('index.html','v3.0-dual.html','release.json'):
 assert revised((Path('archive/previous')/k).read_bytes())==payload[P+'archive/'+k]
for k,v in mapped.items():assert revised((Path('archive/previous')/k).read_bytes())==payload[v]
rebuilt=json.loads(payload[P+'archive/build-info.json'])
updated={**rebuilt['files_sha256'],**{k:f[k] for k in assets|{'index.html','v3.0-dual.html','release.json'}}}
assert b=={**rebuilt,'places_r363':info,'files_sha256':updated}
assert json.loads(payload['release.json'])['places_r363']==info
reg=json.loads(payload[P+'register.json'])
assert reg['gaps']==24 and reg['controls']==28 and reg['outside']==0 and reg['changed_pixels']==3296346
assert reg['unchanged_questions']==['07','08','09'] and reg['audit_ids']==[str(k) for k in range(10,17)]
assert reg['geometry_sha256']==f['light-r356/geometry/anchors.json']
assert reg['old_sha256']==f['light-r356/master.jpg'] and reg['new_sha256']==master
assert len(reg['regions'])==10
for r in reg['regions']:
 for a in ('new','old'):
  with Image.open(io.BytesIO(payload[P+'plates/'+r['id']+'-'+a+'.webp'])) as photo:
   assert list(photo.size)==r['crop'][2:]
   photo.load()
urls={}
for name,src in [('web',payload[P+'atlas.pdf']),('print',Path('work/R36.3-atlas.pdf').read_bytes())]:
 pages=PdfReader(io.BytesIO(src)).pages;assert len(pages)==12
 urls[name]=[[(o.get_object().get('/A') or {}).get('/URI','') for o in page.annotations or []] for page in pages]
 for i,r in enumerate(reg['regions'],1):assert SITE+P+'index.html#'+r['id'] in urls[name][i]
assert urls['web']==urls['print']
(tmp/'old.jpg').write_bytes(payload['light-r356/master.jpg'])
(tmp/'city.dat').write_bytes(payload[P+'city.dat'])
# Replay with the reviewed, byte-matched script from the checkout.
code="""const codec=require(process.argv[1]),fs=require('fs');const bytes=codec.apply(fs.readFileSync('old.jpg'),fs.readFileSync('city.dat'));fs.writeFileSync('result.jpg',bytes);"""
subprocess.run(['node','-e',code,str(pub.resolve()/'city.js')],cwd=tmp,check=True)
result=(tmp/'result.jpg').read_bytes()
assert sha(result)==master and result==Path('work/city.jpg').read_bytes()
with Image.open(io.BytesIO(result)) as img:assert img.size==(15360,8640) and img.format=='JPEG'
end,last=read('build-info.json',sha(start))
assert end==start
summary=dict(status='passed',checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),commit=commit,prior=BASE,previous_sha256=sha(prev),manifest=[initial,last],public_files=len(f)-1,topic=len(assets),reads=len(rows),old_bitmaps=len(pictures),changed_bitmaps=changed_images,derived_asset_names=mapped,prior_paths_with_updated_bytes=changed,unchanged_axis_and_light=len(unchanged),regions=10,atlas_pages=12,atlas_links=urls['web'],master_sha256=master,master_bytes=len(result),rows=[rows[k] for k in sorted(rows)])
(out/'independent.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in summary.items() if k not in ('manifest','prior_paths_with_updated_bytes','atlas_links','rows')})
