from pathlib import Path
import hashlib,json,sys
out=Path('proof')
load=lambda f:json.loads((out/'reports'/f).read_bytes())
h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
combined=load('build-info.json');production=combined['source_commit']
http=load('live-http.json')
assert http['commit']==production==sys.argv[1]
assert http['checked_files']==len(combined['files_sha256'])-1==1847
assert http['gates_r364']==load('second-http-check.json')['gates_r364']
results={}
for device in ('desktop','mobile'):
 allr={a:load(a+'-'+device+'.json') for a in ['old','pr','first','build','prelive','live']}
 for phase,j in allr.items():
  assert j['source_commit']==(production if phase in ('first','build','prelive','live') else sys.argv[2])
  assert j['status']=='passed' and not j['page_errors'] and len(j['screenshots'])>=108
  gd=j['gates_r364']
  assert gd['status']=='passed' and gd['ledger']==16 and gd['old_gaps']==24
  assert len(gd['images'])==7
  for v in gd['images'].values():assert h(out/'screens'/(v+'.png'))==v
  assert gd['downloads']==allr['live']['gates_r364']['downloads']
  for k,v in gd['downloads'].items():
   if not k.endswith('.svg'):assert combined['files_sha256']['gates-r364/'+k]==v
   else:assert h(Path('qa/unpack/R36/gates-r364')/(k.rsplit('-',1)[-1]))==v
 old=allr['pr']['screenshots']
 res={}
 for phase,j in allr.items():
  images=j['screenshots']
  assert sorted(images)==sorted(old)
  diff=[k for k in images if images[k]!=old[k]]
  res[phase]=dict(total=len(old),unchanged_since_pr=len(old)-len(diff),different=diff,
                  gates_different=[k for k in diff if '-r364-' in k])
 print(device,[(k,t['different'][:7]) for k,t in res.items()])
 results[device]=res
assert load('live-mobile.json')['gates_r364']['downloads']==load('live-desktop.json')['gates_r364']['downloads']
for device in ('desktop','mobile','narrow'):
 j=load('second-'+device+'.json')
 assert not j['errors'] and j['source_commit']==production and j['status']=='passed'
 assert j['downloads']==load('live-desktop.json')['gates_r364']['downloads']
 assert len(j['screenshots'])==7
 for name,digest in j['screenshots'].items():
  assert h(Path('qa/public')/name)==digest
  if device=='narrow':(out/'narrow'/name).write_bytes((Path('qa/public')/name).read_bytes())
(out/'comparison.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
print('OK',len(list((out/'screens').glob('*.png'))),len(http['files']))
