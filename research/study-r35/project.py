"""R35.1 editable ground plate. No raster synthesis. Run after preparing the frozen inputs."""
from measure import *
from xml.sax.saxutils import escape
from math import cos,sin
D=d['segments'];land=read('data/land.json')
def V(z):return project(cam,z)
def xy(z):return '%.2f %.2f'%tuple(z)
def poly(Q):return 'M'+' '.join(map(xy,Q))
def path(Q):return poly(list(map(V,Q)))
def attr(t):return escape(t, {'"':'&quot;'})
def title(t):return '<title>'+escape(t)+'</title>'
def dot(z,n,color,outline='#fffdf4',w=1.5):
    return '<circle cx="%.2f" cy="%.2f" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>'%(*z,n,color,outline,w)
def pen(l,c,w,dash='',fill='none'):
    return f'<path stroke="{c}" stroke-width="{w}" fill="{fill}" d="{l}"'+(f' stroke-dasharray="{dash}"'if dash else '')+'/>'
def segment(k,t,Q,c,w,dash='',base=0):
    L=path(Q)
    return '<g data-segment="'+attr(k)+'">'+title(t)+(pen(L,'#fff8e9',w+base,dash)if base else '')+pen(L,c,w,dash)+'</g>'
def layer(k,n,vals,hidden=False):
    return '<g id="l-'+k+'" inkscape:groupmode="layer" inkscape:label="'+n+'"'+(' style="display:none"'if hidden else '')+'>\n'+'\n'.join(vals)+'\n</g>\n'
def tag(x,y,n,c,xo=None,yo=None,sz=18):
    w=round(sum(.62 if ord(z)<128 else 1 for z in n)*sz+19)
    s=''
    if xo is not None:
        q=[(xo,yo),(x if x>xo else x+w,y)]
        s+=pen(poly(q),'#fff9eb',3.8)+pen(poly(q),c,1.7)
    return s+f'<rect x="{x}" y="{y-sz*.84:.1f}" width="{w}" height="{sz*1.67:.1f}" rx="3" fill="{c}" stroke="#fff9eb" stroke-width="1.3"/><text fill="#fffdf5" x="{x+9}" y="{y+sz*.35:.2f}" font-size="{sz}" font-weight="600">{escape(n)}</text>'
def group(k,n,elems):return f'<g data-key="{attr(k)}">'+title(n)+''.join(elems)+'</g>'
ink='#114849';plum='#76385a';river='#146393';sun='#c1401f'
begin='<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1672" height="941" viewBox="0 0 1672 941" stroke-linejoin="round" stroke-linecap="round" font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif" role="img" aria-label="洛阳地面透视与画面读点"><title>北魏盛时洛阳 · 地面透视校核 R35.1</title>\n'
layers=[]
grid=[]
for i in range(-5000,6500,500):
    for Q in [[(i,-7000),(i,2250)],[(-4650,i),(5860,i)]] if i<=2250 else [[(i,-7000),(i,2250)]]:
        grid.append(pen(path(Q),'#bdb5a3',1 if i%1000==0 else .5))
for i in range(-7000,-5000,500):grid.append(pen(path([(-4650,i),(5860,i)]),'#bdb5a3',1))
layers.append(layer('grid','项目米网 · 500 m',grid,True))
for name,key,st,col in [('匿名建筑','houses','roof','#a2502e'),('植被','trees','tree','#517641')]:
    v=[]
    for b in land['placements']:
        if (b['kind']=='roof')!=(st=='roof') or b['grade']!='D':continue
        v.append(group(b['id'],'R32 · D · '+b['group'],[pen(path(b['footprint'])+'Z',col,.65,'',col)]))
    layers.append(layer(key,'D · R32 '+name+'试排',['<g opacity=".62">',*v,'</g>'],True))
layers.append(layer('roads','研究道路 · 分段保留',[segment(k,k+' · '+D[k]['name']+' / '+D[k]['role'],D[k]['world'],'#a76227'if k.startswith('R0')else'#96542a',2.7 if k.startswith(('R01','R02')) else 1.75,''if k.startswith('R0')else '8 5',1.65)for k in r['roads']]))
layers.append(layer('water','水笔与河岸 · 不接断口',[segment(b['key'],b['key']+' · '+D[b['key']]['name'],D[b['key']]['world'],river,3.1 if 'bank'in b['kind'] else 2,'10 4'if b['grade']=='C'else'',1.9) for b in r['water'] if b['kind']!='luo_fill']))
wall=[]
for k in ['geo-inner-wall-aboveground','geo-inner-wall-underground','geo-palace-walls','geo-jinyong-bing-wall','geo-yongning-temple-walls']:
    for i,q in enumerate(geo(k)):wall.append(segment(k+'/'+str(i),f[k]['label'],q,ink,3.4 if 'inner'in k else 2.65,'6 4'if 'underground'in k else'',2.6))
layers.append(layer('walls','墙线 · 地下段虚示',wall))
features=[]
for k,v in f.items():
    if k.startswith(('r11-taiji-','r11-yongning-','r11-gate','r11-changhe-','r11-jianchun-')):
        geometry=v['geometry'];t=geometry['type'];z=geo(k)
        obj=dot(V(z),2,ink)if t=='Point'else pen(path(z[0])+'Z',ink,.8,'','#e5d6ac')if t=='Polygon'else pen(path(z),ink,1.1)
        features.append(group(k,v.get('label',k),[obj]))
for b in land['placements']:
    if b['grade']=='B':features.append(group(b['id'],'B · 东西堂尺度试排',[pen(path(b['footprint'])+'Z','#8b5229',1,'2 1','#fcf2d7')]))
layers.append(layer('details','宫门与佛寺 · 尺度参照',features))
gaps=[]
for b in d['gaps']:
    g=[]
    for z in b['points']:
        x,y=V(z);g+= [dot((x,y),4,'#fffdf5',plum,1.6),pen(f'M{x-2:.1f} {y-2:.1f}l4 4m0 -4l-4 4',plum,1.2)]
    gaps.append(group(b['id'],b['id']+' · '+b['label']+' · '+b['status'],g))
layers.append(layer('gaps','24 处关系断点 · 仅标两端',gaps,True))
pins=[]
for k,b in a.items():
    if b['grade']=='D':continue
    z=V(b['world']);pins.append(group(k,k+' · '+b['grade']+' · '+b['reason'],[dot(z,3.5 if b['grade']=='A'else 2.7,{'A':ink,'B':'#a05926','C':plum}[b['grade']])]))
labels=[('geo-jinyong-bing-reference','金墉城',495,174),('geo-daxia-gate','大夏门',638,129),('geo-guangmo-gate','广莫门',905,101),('geo-taiji-hall-reference','太极殿',896,316),('geo-changhe-palace-gate','阊阖门',891,404),('geo-yongning-pagoda-reference','永宁寺',482,533),('w_dashi','大市 · 候选',178,614),('market_small','小市 · 候选',1478,539),('xuan-corridor','宣阳门 · 范围',875,703),('bridge-N','永桥 · 候选',898,862)]
for k,n,x,y in labels:pins.append(tag(x,y,n,plum if a[k]['grade']=='C'else ink,*V(a[k]['world'])))
layers.append(layer('pins','A—C · 名址参照',pins,True))
match=[]
for j,b in enumerate(points[:4]):
    z=b['projected'];x,y=b['home'];match.append(group(b['id'],b['name'],[dot([x,y],8,'none','#fffffa',3),dot(z,4,ink),pen(f'M{x-7} {y}h14m-7 -7v14',ink,2)]))
layers.append(layer('fit','首页定框 · 两角两端',match))
for key,field in [('home','home'),('view','observed')]:
    for role,index in [('check',4),('scenario',8)]:
        c=ink if role=='check' else plum
        lines=[];dots=[];names=[]
        for i,b in enumerate(points[index:8 if index==4 else 11]):
            z=b['projected'];obs=b[field]
            L=poly([obs,z]);dash='7 5'if role=='scenario' else ''
            lines.extend([pen(L,'#fffdf5',5,dash),pen(L,c,2.8,dash)])
            dots.append(group(b['id'],b['name']+' · '+str(b['delta_'+field])+' px',[dot(z,7.5,c,'#fffdf5',2.3),dot(obs,7,sun,'#fffdf5',2.4)]))
            x,y=[(923,252),(961,470),(925,522),(925,571),(983,647),(970,765),(981,855)][index+i-4]
            names.append(tag(x,y,b['name'],c,*obs,20))
        if index==8:names.append(tag(436,906,'南端在原幅下方 28 px',c,749,940,17))
        layers.append(layer(key+'-'+role,('首页' if key=='home'else'写实第三稿')+(' · 留出' if index==4 else' · 候选'),lines+names+dots,key=='home'or index==8))
(p/'data/registration.svg').write_text(begin+''.join(layers)+'</svg>\n')
def vals(q):return [min(x)for x in zip(*q)]+[max(x)for x in zip(*q)]
anchors=[V(b['world']) for b in a.values()]
pts=[V(point) for key in r['roads']+[b['key']for b in r['water']if b['kind']!='luo_fill']for point in D[key]['world']]
print('anchors/points',vals(anchors),vals(pts),'outside',sum(not(0<=x<=1672 and 0<=y<=941)for x,y in anchors),len(wall))

