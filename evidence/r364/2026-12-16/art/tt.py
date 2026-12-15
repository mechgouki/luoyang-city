from fontTools import subset
from fontTools.ttLib import TTFont,newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from pathlib import Path
from html.parser import HTMLParser
class Text(HTMLParser):
 def handle_data(self,data): chars.update(data)
chars=set()
Text().feed(Path('paper-lo.html').read_text())
font=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',fontNumber=2)
opts=subset.Options();opts.layout_features=[];opts.hinting=False
ss=subset.Subsetter(options=opts);ss.populate(text=''.join(chars));ss.subset(font)
src=font.getGlyphSet()
glyf=newTable('glyf');glyf.glyphs={}
for name in font.getGlyphOrder():
 p=TTGlyphPen(None)
 src[name].draw(Cu2QuPen(p,max_err=1.2,reverse_direction=True))
 glyf.glyphs[name]=p.glyph()
del font['CFF ']
font.sfntVersion='\x00\x01\x00\x00'
font['glyf']=glyf;font['loca']=newTable('loca')
t=font['maxp'];t.tableVersion=0x00010000
for a in ('maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements','maxComponentDepth'):setattr(t,a,0)
t.maxZones=1
font['post'].formatType=3.0
font.save('read.ttf')
