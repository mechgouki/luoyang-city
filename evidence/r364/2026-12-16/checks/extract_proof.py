from pathlib import Path
import json,zipfile,sys,hashlib
sha=lambda x:hashlib.sha256(x).hexdigest()
D=Path('proof')
def save(path,raw):
 p=D/path
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def js(o):return (json.dumps(o,indent=2,ensure_ascii=False)+'\n').encode()
for phase in sys.argv[1:]:
 path=Path('ci')/(phase+'.zip')
 meta=json.loads(path.with_suffix('.meta.json').read_bytes())
 assert 'sha256:'+sha(path.read_bytes())==meta['digest']
 save('reports/'+phase+'-artifact.json',js({k:meta.get(k) for k in ('id','name','size_in_bytes','digest','created_at','expires_at','workflow_run')}))
 with zipfile.ZipFile(path) as z:
  find=lambda k:next(n for n in z.namelist() if n==k or n.endswith('/'+k))
  if phase=='http':
   raw=z.read(find('live-http.json'));http=json.loads(raw);info=json.load(open('proof/reports/build-info.json'))
   assert http['status']==http['gates_r364']['status']=='passed'
   assert info['source_commit']==http['commit']
   expected={k:v for k,v in info['files_sha256'].items() if k not in http['build_control_not_published']}
   files=http['files']
   assert len(files)==http['checked_files']==len(expected)
   assert {a['path']:a['sha256'] for a in files if a['status']=='passed'}==expected
   print(phase,http['commit'],len(files),sum(a['bytes']for a in files))
   save('reports/live-http.json',raw);continue
  for device in ('desktop','mobile'):
   raw=z.read(find(device+'.json'));d=json.loads(raw)
   assert d['status']=='passed' and not d['page_errors']
   r=d['gates_r364'];assert r['status']=='passed' and len(r['images'])==7 and r['ledger']==16
   assert r['source_commit']==d['source_commit']
   records=d['screenshots'];assert len(records)>=108
   save('reports/'+phase+'-'+device+'.json',raw)
   for k,h in records.items():
    png=z.read(find(k));assert sha(png)==h,k
    if '-r364-' in k:
     assert h in r['images'].values()
     save('screens/'+h+'.png',png)
   print(phase,device,d['source_commit'],len(records),len(r['images']),len(r['downloads']))
