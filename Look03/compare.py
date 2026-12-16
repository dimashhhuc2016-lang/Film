"""Static review sheet only. Reference originals are read here, never by Blender."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib
root=Path('..')
for line in (root/'References/SHA256SUMS').read_text().splitlines():
 expected,path=line.split()
 assert hashlib.sha256((root/path).read_bytes()).hexdigest()==expected
sheet=Image.new('RGB',(2020,1560),'#0a0e12')
d=ImageDraw.Draw(sheet)
def label(x,y,t,k=22,c='#adb8c3',style='Sans'):
 d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+style+'.ttf',k),fill=c,anchor='lt')
label(50,34,'THE LAST OATH',50,'#f2e7d5','Serif')
label(1530,54,'LOOK DEVELOPMENT    /    03',24,'#c89465')
for j,(frame,reference,title) in enumerate([(32,'01-HUMANITY','ВЗГЛЯД'),(330,'03-THE-DRAGON','ОТРАЖЕНИЕ')]):
 x=50+j*990
 label(x,122,f'{frame:04d}    /    {title}',25,'#e2b384')
 for i,(tag,src) in enumerate([('УТВЕРЖДЁННЫЙ РЕФЕРЕНС',root/'References'/f'{reference}.png'),('LOOK 02',root/'Look02/stills'/f'{frame:04}.png'),('LOOK 03',Path('stills')/f'{frame:04}.png')]):
  pic=Image.open(src).convert('RGB')
  if i:assert pic.size==(1280,536)
  pic.thumbnail((930,400),Image.Resampling.LANCZOS)
  label(x,181+455*i,tag,19)
  sheet.paste(pic,(x,216+455*i))
sheet.save('Comparison.jpg',quality=96,subsampling=0)
