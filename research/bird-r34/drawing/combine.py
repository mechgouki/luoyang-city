"""Bundle the authored ink passes in one editable Inkscape document."""
import sys,json,re
from pathlib import Path
root=Path(sys.argv[1]);dest=Path(sys.argv[2])
NAMES=['底纸','田野与邙山 · D','院落庭地 · D','河川晕色与舟船 · D','图源墙段、街路与水岸 · 分级见说明','林丛 · D','匿名建筑与街市 · D','庭树 · D','殿阁、门阙与浮桥 · B/C','永宁寺九层木塔 · B','光色 · D']
data=json.loads((root/'paint.json').read_text('utf8'))
defs=[];stack=[]
for i,((key,tag),title) in enumerate(zip(data['order'],NAMES),1):
    svg=(root/(key+'.svg')).read_text('utf8')
    d,part=svg.split('<defs>')[1].split('</defs>')
    if d not in defs:defs.append(d)
    add=f'inkscape:groupmode="layer" inkscape:label="{i:02d} {title}" data-kind="{tag}" '
    stack.append(part.split('</svg>')[0].replace('<g id=', '<g '+add+'id=',1))
head='<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="9600" height="5400" viewBox="0 0 9600 5400"><title>北魏盛时洛阳 · R34</title>'
s=head+'<defs>'+''.join(defs)+'</defs>\n'+'\n'.join(stack)+'</svg>\n'
ids=re.findall(r' id="([^"]+)"',s)
assert len(ids)==len(set(ids)) and len(stack)==11
assert (set(re.findall(r'xlink:href="#([^"]+)"',s)) | set(re.findall(r'url\(#([^)]*)\)',s))) <= set(ids)
dest.write_text(s,encoding='utf8')

