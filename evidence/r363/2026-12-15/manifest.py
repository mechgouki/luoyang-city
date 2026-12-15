import hashlib,json,os
from pathlib import Path
d=Path(os.environ['REPO'])/'research/places-r363'
files={p.relative_to(d).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(d/'manifest.json').write_text(json.dumps(files,indent=2)+'\n')
