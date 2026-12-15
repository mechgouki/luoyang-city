from PIL import Image,ImageChops
from pathlib import Path
import io,json,hashlib,zipfile,sys
import numpy as np
phases=sys.argv[1:] or ['pr','build']
diffs={}
for first,second in zip(phases,phases[1:]):
    with zipfile.ZipFile('verify36/'+first+'.zip') as a, zipfile.ZipFile('verify36/'+second+'.zip') as b:
        parse=lambda z:{Path(k).name:k for k in z.namelist() if k.endswith('.png')}
        A,B=parse(a),parse(b); assert set(A)==set(B)
        changed={}
        for name in sorted(A):
            m,n=a.read(A[name]),b.read(B[name])
            if m==n:continue
            x,y=map(lambda raw:Image.open(io.BytesIO(raw)).convert('RGBA'),(m,n))
            assert x.size==y.size,(name,x.size,y.size)
            d=np.asarray(ImageChops.difference(x,y))
            vals=d.max(axis=2)
            v,u=np.where(vals>0)
            changed[name]=dict(size=x.size,pixels=int(len(u)),max_delta=int(d.max()),mean_delta=float(np.mean(d)),bounds=[int(u.min()),int(v.min()),int(u.max()),int(v.max())] if len(u) else None)
            for key,data in [(first,m),(second,n)]:
                Path('work/'+key+'-'+name).write_bytes(data)
        diffs[first+'-to-'+second]=dict(total=len(A),byte_equal=len(A)-len(changed),pixel_equal=len(A)-sum(1 for x in changed.values() if x['pixels']),changed=changed)
print(json.dumps(diffs,indent=2))
Path('work/shot-diff.json').write_text(json.dumps(diffs,indent=2)+'\n')
