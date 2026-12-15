"""Retrieve a second copy of the public data without using the Actions artifact."""
from pathlib import Path
import hashlib,json,os,sys,time,urllib.request,concurrent.futures as futures
root=Path(os.environ['REPO'])
sys.path.insert(0,str(root/'tools'))
import gates_r364 as pub
base='https://mechgouki.github.io/luoyang-city/'
commit=sys.argv[1]; out=Path('proof/reports');out.mkdir(parents=True,exist_ok=True)
def read_http(k,digest=None):
 for attempt in range(5):
  try:
   with urllib.request.urlopen(urllib.request.Request(base+k,headers={'Cache-Control':'no-cache'}),timeout=90) as response:
    assert response.status==200
    data=response.read()
   if k=='build-info.json':assert json.loads(data)['source_commit']==commit
   if digest:assert pub.sha(data)==digest
   return data
  except Exception as e:
   if attempt>=4:raise
   print(k,'retry',attempt,type(e).__name__,flush=True);time.sleep(5+attempt*6)
raw=read_http('build-info.json'); info=json.loads(raw)
(out/'build-info.json').write_bytes(raw)
prior=json.load(open('prior.json'))
assert prior['source_commit']==pub.BASE
h=info['files_sha256']; old=prior['files_sha256']
new=sorted(set(h)-set(old));removed=sorted(set(old)-set(h))
# Prior runtime/data names include the hash of their source commit and linked data.
# Reproduce the eleven exact names and bytes instead of assuming filenames persist.
import re
topic={pub.FOLDER+k for k in pub.EMITTED}
rebuilt={}
assert len(removed)==11
for k in sorted(removed,key=lambda k: not k.endswith('data.json')):
 assert re.fullmatch(r'_assets/[a-f0-9]{20}-(data.json|runtime.js)',k)
 original=pub.SITE.joinpath(k).read_bytes()
 assert pub.sha(original)==old[k]
 updated=original.replace(prior['source_commit'].encode(),commit.encode())
 for left,right in rebuilt.items():updated=updated.replace(left.encode(),right.encode())
 key='_assets/'+pub.sha(updated)[:20]+'-'+k.split('-',1)[1]
 assert key in h and h[key]==pub.sha(updated),(k,key)
 rebuilt[k]=key
assert set(new)==topic|set(rebuilt.values())
old_vis=[k for k in old if k.startswith(('axis-r36/','places-r363/','light-r356/')) and '/archive/' not in k]
assert all(h[k]==old[k] for k in old_vis)
files=['index.html','v3.0-dual.html','release.json',pub.GEOM,pub.PROJECT,pub.AUDIT,
 'places-r363/register.json','places-r363/atlas.pdf','axis-r36/atlas.pdf','light-r356/mobile.jpg',
 'places-r363/city.dat','axis-r36/axis.jpg','axis-r36/street.jpg','light-r356/master.jpg']+new
files+=['light-r356/zoom/'+str(n)+'.webp' for n in [29,35,36,43,44,51,52,59,60]]
def get(k):return (k,read_http(k,h[k]))
with futures.ThreadPoolExecutor(5) as ex:contents=dict(ex.map(get,files))
r=pub.verify(info,contents.__getitem__)
assert not [k for k in topic if not k.endswith('previous.json') and contents[k]!=(pub.SITE/k).read_bytes()]
for k in ('axis-r36/atlas.pdf','axis-r36/axis.jpg','axis-r36/street.jpg','light-r356/master.jpg','places-r363/city.dat','places-r363/atlas.pdf'):
 assert pub.sha(contents[k])==old[k],k
for k in ('ends.csv','review.json','previous.json'):
 (out/k).write_bytes(contents[pub.FOLDER+k])
report=dict(commit=commit,base=base,status='passed',inventory_sha256=pub.sha(raw),files_sha256={k:h[k] for k in files},new_files=sorted(topic),rebuilt_paths=rebuilt,
            removed_files=sorted(set(removed)-set(rebuilt)),retrieved_and_checked=len(files),unchanged_prior_focus_files=len(old_vis),earlier_revision=pub.BASE,
            prior_focus_inventory={k:old[k] for k in old_vis},gates_r364=r)
(out/'second-http-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(commit,len(files),r['status'],len(topic),len(rebuilt),len(old_vis))
