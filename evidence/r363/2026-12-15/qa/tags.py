import os,sys,json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
sha=lambda b:hashlib.sha256(b).hexdigest()
prev=json.load(open('prior.json'))
live=json.load(open('archive/live/build-info.json'))
a,b=prev['files_sha256'],live['files_sha256'];out={}
site='https://mechgouki.github.io/luoyang-city/'
keys=sorted([k for k in a if k.endswith(('.svg','.svgz','.csv')) and a[k]!=b.get(k)]+['plan-r338/overview.svg','high-view-r30/index.html'])
def read(k):
 old=(Path(os.environ['REPO'])/'_site'/k).read_bytes()
 current=urlopen(site+k+'?release='+live['source_commit'],timeout=90).read()
 assert sha(current)==b[k]
 x=old.replace(prev['source_commit'].encode(),live['source_commit'].encode())
 res={'sha_previous':a[k],'sha_live':b[k],'prior_local_match':sha(old)==a[k],'matches_after_replacing_commit':x==current,'replaced_count':old.count(prev['source_commit'].encode())}
 if x!=current:
  import difflib
  print(k,[(line[:110]) for line in difflib.unified_diff(x.decode().splitlines(),current.decode().splitlines(),n=0)][:8])
 out[k]=res
with ThreadPoolExecutor(4) as ex:list(ex.map(read,keys))
print([(k,row['prior_local_match'],row['matches_after_replacing_commit'],row['replaced_count']) for k,row in out.items()])
Path('archive/live/asset-notes.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
