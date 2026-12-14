"""北魏洛阳 R35.1 • 固定首页构图的地面透视。只读本地原始材料。"""
from pathlib import Path
from math import hypot, sqrt
import json, csv, hashlib
p=Path(__file__).resolve().parent
read=lambda f:json.loads((p/f).read_text())
d=read("data/plan.json");a=read("ref/anchors.json");r=read('ref/paint.json')
f=d['features']
meta=read('ref/independent.json')
geo=lambda k:f[k]['geometry']['coordinates']
nw=geo('geo-inner-wall-underground')[2][-1]
ne=geo('geo-inner-wall-aboveground')[0][3]
raw=[
('inner_nw','西北折角',nw,(625,202),(624,203)),
('inner_ne','东北折角',ne,(1030,202),(1031,203)),
('inner_w_cross','横街西端','geo-xiyang-gate',(589,451),(587,456)),
('inner_e_cross','横街东端','geo-dongyang-gate',(1070,451),(1072,456)),
('taiji_base','太极殿','geo-taiji-hall-reference',(834,266),(835,267)),
('changhe','阊阖门','geo-changhe-palace-gate',(839,453),(840,460)),
('yongning_base','永宁寺塔基','geo-yongning-pagoda-reference',(750,550),(749,561)),
('yongning_s_gate','永宁寺南门','r11-yongning-YN11-GATE-S',(751,567),(753,591)),
('xuanyang','宣阳门走廊','xuan-corridor',(845,619),(845,629)),
('bridge_n','永桥北端','bridge-N',(848,736),(848,740)),
('bridge_s','永桥南端','bridge-S',(871,828),(870,843))]
points=[]
for i,(k,n,w,h,v)in enumerate(raw):
    rec=meta[k]
    q=dict(id=k,name=n,role='fit'if i<4 else'check'if i<8 else'scenario',world=w if type(w)==list else a[w]['world'],key=['geo-inner-wall-underground/2/-1','geo-inner-wall-aboveground/0/3'][i]if i<2 else w,home=h,observed=v,grade='形态'if i<4 else a[w]['grade'],reader=rec)
    points.append(q)
def mid(z,w):return [(a+b)/2 for a,b in zip(z,w)]
def calibration(pt,screen,ratio=1):
    (x,y),(l,s),(u,v),(i,j)=[b['world']for b in pt[:4]]
    (g,h),(G,H),(o,e),(O,E)=screen[:4]
    x0,y0=mid((u,v),(i,j));u0,v0=mid((o,e),(O,E))
    m,n=mid((x,y),(l,s));a,b=mid((g,h),(G,H))
    k=(O-o)/(i-u)
    q=(k*(l-x)/(G-g)-1)/(n-y0)*ratio
    b1=((a-u0)*(1+q*(n-y0))-k*(m-x0))/(n-y0)
    t=(v0-b)*(1+q*(n-y0))/(n-y0)
    return dict(x0=x0,y0=y0,u0=u0,v0=v0,k=k,q=q,shear=b1,t=t)
def project(cam,z):
    x=z[0]-cam['x0'];y=z[1]-cam['y0'];den=1+cam['q']*y
    return [cam['u0']+(cam['k']*x+cam['shear']*y)/den,cam['v0']-cam['t']*y/den]
def inv(cam,z):
    dy=cam['v0']-z[1];y=dy/(cam['t']-dy*cam['q'])
    return [( (z[0]-cam['u0'])*(1+cam['q']*y)-cam['shear']*y)/cam['k']+cam['x0'],y+cam['y0']]
obs=[x['home'] for x in points]
cam=calibration(points,obs)
bound=[inv(cam,z)for z in [(0,0),(1672,0),(1672,941),(0,941)]]
length=lambda u,v:hypot(u[0]-v[0],u[1]-v[1])
for x in points:
    z=project(cam,x['world']);x['projected']=z
    for k in ['home','observed']:
        x['delta_'+k]=[round(t-s,2)for s,t in zip(x[k],z)]
        x['error_'+k]=round(length(z,x[k]),2)
    x['reader_shift_px']=round(length(z,project(calibration(points,[b['reader']['home'] for b in points]),x['world'])),2)
    x['affine_shift_px']=round(length(z,project(calibration(points,obs,0),x['world'])),2)
    x['sensitivity_px']=round(max(length(z,project(calibration(points,obs,s),x['world'])) for s in (.8,1.2)),2)
stats={}
for role in ['fit','check']:
    for key in ['home','observed']:
        b=[x['error_'+key] for x in points if x['role']==role]
        stats[role+'_'+key]=round(sqrt(sum(e*e for e in b)/len(b)),2)
out=dict(version="R35.1",size=[1672,941],bounds=bound,camera=cam,points=points,stats=stats)
(p/'data/frame.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
with (p/'data/residuals.csv').open('w',encoding='utf-8-sig') as fh:
    w=csv.writer(fh);w.writerow('key name role source grade X_m Y_m U_px V_px base obsU obsV dU dV distance_px reading2_U reading2_V readerRadius refitShift affineShift q20Shift'.split())
    for b in points:
        for k,fld in [('home','home'),('view','observed')]:
            w.writerow([b['id'],b['name'],b['role'],b['key'],b['grade'],*b['world'],*b['projected'],k,*b[fld],*b['delta_'+fld],b['error_'+fld],*b['reader'][k],b['reader']['uncertainty'],b['reader_shift_px'],b['affine_shift_px'],b['sensitivity_px']])
if __name__=='__main__':
    print(cam,stats)
    for x in points:print(x['name'],x['delta_observed'],x['sensitivity_px'],x['affine_shift_px'])

