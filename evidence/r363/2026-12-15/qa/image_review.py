"""Compare only differences between PR preview, production build and live browser captures."""
import zipfile,hashlib,json,sys,io
from pathlib import Path
import numpy as np
from PIL import Image
out=Path('archive/actions')
def digest(b):return hashlib.sha256(b).hexdigest()
def inspect(first,second):
 rows=[]
 with zipfile.ZipFile('ci/'+first+'.zip') as x,zipfile.ZipFile('ci/'+second+'.zip') as y:
  for device in ['desktop','mobile']:
   a,b=[json.loads(z.read(device+'.json'))['screenshots'] for z in [x,y]]
   assert set(a)==set(b)
   for k,sig in a.items():
    if b[k]==sig:continue
    d,e=x.read(k),y.read(k)
    assert digest(d)==sig and digest(e)==b[k]
    assert Path(k).name==k
    for tag,data in [(first,d),(second,e)]:
     p=out/tag/k;p.write_bytes(data)
    pics=[np.array(Image.open(io.BytesIO(blob)).convert('RGBA'),dtype='int16') for blob in [d,e]]
    assert pics[0].shape==pics[1].shape
    diff=np.abs(pics[0]-pics[1]);mask=np.any(diff>0,axis=2)
    r,c=np.where(mask)
    rect=[int(c.min()),int(r.min()),int(c.max()+1),int(r.max()+1)] if len(r) else []
    rows.append(dict(file=k,changed_pixels=int(mask.sum()),pixels=mask.size,max_channel_change=int(diff.max()),bounds_xyxy=rect,size=[mask.shape[1],mask.shape[0]],first=sig,second=b[k]))
    print(first,second,k,rows[-1]['changed_pixels'],'of',mask.size,'max',int(diff.max()),rect)
 (out/(first+'-to-'+second+'.json')).write_text(json.dumps(rows,indent=2)+'\n')
inspect('pr','build')
if len(sys.argv)>1:inspect('build','live')
