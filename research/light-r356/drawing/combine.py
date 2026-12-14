"""Bundle the authored ink passes in one editable Inkscape document."""
import sys,json,re
from pathlib import Path
root=Path(sys.argv[1]);dest=Path(sys.argv[2])
NAMES=['大地与邙山 · D','院地与田畴 · D','洛水、渠沟、舟影与滩地 · 分级见说明','街道与城墙遗存 · 分级见说明','林丛 · D','无名街坊与市肆 · D','庭院树 · D','宫殿与门阙 · B','宣阳门与永桥 · C','永宁寺木塔 · B','斜光与远雾 · D']
data=json.loads((root/'paint.json').read_text('utf8'))
defs=[];stack=[]
for i,((key,tag),title) in enumerate(zip(data['order'],NAMES),1):
    svg=(root/(key+'.svg')).read_text('utf8')
    d,part=svg.split('<defs>')[1].split('</defs>')
    if d not in defs:defs.append(d)
    add=f'inkscape:groupmode="layer" inkscape:label="{i:02d} {title}" data-kind="{tag}" '
    stack.append(part.split('</svg>')[0].replace('<g id=', '<g '+add+'id=',1))
head='<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="15360" height="8640" viewBox="0 0 15360 8640"><title>北魏盛时洛阳 · 初秋 R35.6</title>'
s=head+'<defs>'+''.join(defs)+'</defs>\n'+'\n'.join(stack)+'</svg>\n'
ids=re.findall(r' id="([^"]+)"',s)
assert len(ids)==len(set(ids)) and len(stack)==11
assert (set(re.findall(r'xlink:href="#([^"]+)"',s)) | set(re.findall(r'url\(#([^)]*)\)',s))) <= set(ids)
dest.write_text(s,encoding='utf8')
