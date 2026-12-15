"""Measure the finished JPEG at the R36.1 windows. No re-encoding or rescaling."""
from pathlib import Path
import numpy as np, json, subprocess, hashlib, sys
root=Path(sys.argv[1])
old=root/'light-r356/master.jpg'
new=Path(sys.argv[2])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pixels(p,gray=False):
    opt=['-colorspace','gray','gray:-'] if gray else ['rgb:-']
    return np.frombuffer(subprocess.check_output(['magick',str(p),'-depth','8',*opt]),np.uint8).reshape((8640,15360) if gray else (8640,15360,3))
def frame(p,rect):
    x,y,w,h=rect
    return p[y:y+h,x:x+w]
A=json.loads((root/'axis-r36/audit.json').read_text())
G=json.loads((root/'light-r356/geometry/anchors.json').read_text())
areas={x[0]:list(map(int,x[1:])) for x in [line.split() for line in Path('art/areas.tsv').read_text().splitlines()]}
a,b=pixels(old),pixels(new)
diff=np.zeros(a.shape[:2],bool)
for i in range(0,8640,90):
    diff[i:i+90]=np.any(a[i:i+90]!=b[i:i+90],axis=2)
del a,b
total=int(diff.sum())
regions=[]
for n,rect in areas.items():
    d=frame(diff,rect)
    p=A['items'][int(n[:2])-1]
    assert p['id']==n[:2] and d.sum()
    yy,xx=np.nonzero(d)
    regions.append(dict(id=n,crop=rect,changed=int(d.sum()),envelope=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]))
    d[:]=False
print('Changed pixels',total,'Outside',int(diff.sum()),flush=True)
assert not diff.any()
a,b=pixels(old,True),pixels(new,True)
pairs=[((10479,4365),(1581,4182)),((5774,3463),(2881,1917)),((7303,2251),(1352,1897)),((12324,3677),(2357,2406))]
def measures(xy,uv):
    def calc(img,offset=0):
        return round(float(np.corrcoef(frame(img,(*xy,96,56)).ravel(),frame(img,(uv[0]+offset,uv[1],96,56)).ravel())[0,1]),4)
    return dict(old=calc(a),new=calc(b),old_shifted=calc(a,17),new_shifted=calc(b,17))
for n,(xy,uv) in enumerate(pairs):
    row=regions[n];r=measures(xy,uv)
    target,other=(xy,uv) if n in (0,3) else (uv,xy)
    assert np.array_equal(frame(a,(*other,96,56)),frame(b,(*other,96,56)))
    row.update(window=[*target,96,56],peer=[*other,96,56],correlation=r,first=list(xy))
    print(row,flush=True)
water=[]
for xy in [(8960,2310),(5050,7220)]:
    rect=[*xy,170,68]
    water.append(dict(window=rect,old=round(float(frame(a,rect).std()),2),new=round(float(frame(b,rect).std()),2)))
print(water,flush=True)
assert len(G['gaps'])==24 and all(np.array_equal(frame(a,[round(x)-10,round(y)-10,21,21]),frame(b,[round(x)-10,round(y)-10,21,21])) for gap in G['gaps'] for x,y in gap['ends'])
q=dict(version='R36.3',baseline='R35.6',input_commit='330d9ca04067080c0fe25caf3f8181e57271fa53',old_sha256=sha(old),new_sha256=sha(new),geometry_sha256=sha(root/'light-r356/geometry/anchors.json'),dimensions=[15360,8640],audit_ids=list(map(str,range(10,17))),unchanged_questions=['07','08','09'],identical_gap_ends=48,gaps=24,controls=28,changed_pixels=total,outside=0,regions=regions,pond_and_river=water,market=G['anchors']['w_dashi']['pixel'])
Path('qa/results.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
