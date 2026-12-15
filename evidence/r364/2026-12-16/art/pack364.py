from pathlib import Path
from fontTools.ttLib import TTFont
import fitz,io,sys,re
full=Path('read.ttf').read_bytes()
def index(font):
 f=TTFont(io.BytesIO(font))
 return {k:f.getGlyphID(v) for k,v in f.getBestCmap().items()}
idx=index(full)
for ver in (sys.argv[1:] or ['lo','hi']):
 doc=fitz.open('guide-'+ver+'.pdf')
 for i in range(1,doc.xref_length()):
  if doc.xref_get_key(i,'FontFile2')[0]=='xref':
   n=int(doc.xref_get_key(i,'FontFile2')[1].split()[0]); assert index(doc.xref_stream(n)).items()<=idx.items()
   doc.update_stream(n,full);doc.xref_set_key(n,'Length1',str(len(full)))
 doc.set_metadata(dict(title='北魏洛阳 · 城门与永桥',subject='盛时洛阳 R36.4，图源校读及十六处审图索引'))
 doc.set_toc([[1,s,i+1] for i,s in enumerate(['城门与永桥','07  东阳门与东壕','08  宣阳门方向','09  永桥两岸','六组端点','原文与图源','全卷索引'])])
 doc.save('reduced-'+ver+'.pdf',garbage=4,deflate=True,use_objstms=1)
 print(ver,Path('reduced-'+ver+'.pdf').stat().st_size)
