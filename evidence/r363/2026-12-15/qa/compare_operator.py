"""Check the three supplementary browser widths on the rebuilt page and the official site."""
from pathlib import Path
import hashlib,json,sys
dest=Path('archive/live')
sha=lambda b:hashlib.sha256(b).hexdigest()
info=json.loads((dest/'build-info.json').read_bytes())
details={}
for dev,width in [('desktop',1440),('mobile',390),('compact',320)]:
 old=json.loads(Path('qa/local',dev+'.json').read_bytes())
 path=Path('qa/live',dev+'.json')
 live=json.loads(path.read_bytes())
 assert old['status']==live['status']=='passed' and live['source_commit']==info['source_commit']
 assert live['page']=='https://mechgouki.github.io/luoyang-city/places-r363/index.html'
 for field in ['frames','images','downloads','modes','deep_link','compare']:assert old[field]==live[field]
 assert len(live['images'])==12 and len(live['frames'])==10
 assert live['downloads']['city.jpg']['sha256']==info['places_r363']['master_sha256']
 assert live['downloads']['atlas.pdf']['sha256']==info['files_sha256']['places-r363/atlas.pdf']
 assert live['downloads']['12-new.webp']['sha256']==info['files_sha256']['places-r363/plates/12-new.webp']
 (dest/(dev+'.json')).write_bytes(path.read_bytes())
 links={}
 for key,value in live['images'].items():
  fn=f'{dev}-r363-{key}.png'
  body=Path('qa/live',fn).read_bytes()
  assert sha(body)==sha(Path('qa/local',fn).read_bytes())==value
  ref=Path('archive/actions/screens',fn)
  if not ref.is_file() or sha(ref.read_bytes())!=value:
   ref=dest/fn;ref.write_bytes(body)
  links[key]=ref.relative_to('archive').as_posix()
 details[dev]=dict(width=width,identical=12,links=links,download_bytes={k:v['bytes'] for k,v in live['downloads'].items()})
(dest/'three-widths.json').write_text(json.dumps(details,ensure_ascii=False,indent=2)+'\n')
print(info['source_commit'],'3 widths, 36 screenshots, 9 downloads match')
