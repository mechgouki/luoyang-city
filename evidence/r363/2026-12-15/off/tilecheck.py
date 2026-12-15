from pathlib import Path
import numpy as np,subprocess,json,hashlib
base=Path('work/R36.3')
def rgb(p,w,h):return np.frombuffer(subprocess.check_output(['magick',str(p),'-depth','8','rgb:-']),dtype='uint8').reshape(h,w,3)
master=rgb('work/city.jpg',15360,8640)
report={}
for j in range(5):
 for i in range(8):
  key=str(j)+str(i)
  file=base/'tiles'/(key+'.jpg')
  w=1920+(i>0)*16+(i<7)*16; h=1728+(j>0)*16+(j<4)*16
  decoded=rgb(file,w,h)
  y=(j>0)*16;x=(i>0)*16
  original=master[1728*j:1728*j+1728,1920*i:1920*i+1920]
  assert np.array_equal(decoded[y:y+1728,x:x+1920],original),key
  report[key]=dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),width=w,height=h,pixels=1920*1728)
old=rgb(Path(__import__('os').environ['REPO'])/'_site/light-r356/master.jpg',15360,8640)
for line in Path('art/areas.tsv').read_text().splitlines():
 k,x,y,w,h=line.split()
 x,y,w,h=map(int,(x,y,w,h))
 assert np.array_equal(rgb('work/'+k+'-old.png',w,h),old[y:y+h,x:x+w]),k
Path('qa/tiles.json').write_text(json.dumps(dict(verified_pixels=15360*8640,changed_inside_tiles=0,old_crops=10,tiles=report),indent=2)+'\n')
print('40/40 tiles match full-resolution master, 10/10 original PNG crops match R35.6.')
