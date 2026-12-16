"""Diagnostic sheets from existing renders, never used as scene inputs."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np
frames=(32,114,192,269,330)
folder=Path('compare');folder.mkdir(exist_ok=True)
font=Path('/usr/share/fonts/truetype/dejavu')
def label(canvas,pos,text,size=22,style='Sans',fill='#bac7cf'):
 ImageDraw.Draw(canvas).text(pos,text,fill=fill,font=ImageFont.truetype(str(font/('DejaVu'+style+'.ttf')),size),anchor='lt')
board=Image.new('RGB',(2020,2420),'#0c1015')
label(board,(50,39),'THE LAST OATH',55,'Serif','#eee5d9')
label(board,(1510,55),'LOOK DEVELOPMENT    /    02',25,'Sans','#c59162')
label(board,(50,139),'01     /     ИСХОДНАЯ ПРОБА')
label(board,(1040,139),'02     /     СВЕТ И МАТЕРИАЛЫ')
stats=['frame,version,mean_luma_srgb,pixels_any_channel_ge_250_pct']
for j,i in enumerate(frames):
 pair=Image.new('RGB',(1280,1192),'#0c1015')
 label(pair,(24,19),f'THE LAST OATH     /     {i:04d}      •      LOOK 01',20,'Sans','#d5b894')
 label(pair,(24,617),f'THE LAST OATH     /     {i:04d}      •      LOOK 02',20,'Sans','#d5b894')
 for k,root in enumerate((Path('../Look/stills'),Path('stills'))):
  p=Image.open(root/f'{i:04d}.png').convert('RGB')
  assert p.size==(1280,536)
  a=np.asarray(p,dtype=float)
  stats.append(f'{i},{k+1},{(a@[.2126,.7152,.0722]).mean():.3f},{100*(a.max(2)>=250).mean():.4f}')
  pair.paste(p,(0,57+k*596))
  board.paste(p.resize((930,389),Image.Resampling.LANCZOS),(50+990*k,182+440*j))
 label(board,(989,366+440*j),f'{i:03d}',21,'SansMono','#d9a171')
 pair.save(folder/f'{i:04d}.jpg',quality=96,subsampling=0)
label(board,(50,2371),'CYCLES     /     54 mm     /     1280 × 536     /     AgX                                          ПЯТЬ КОНТРОЛЬНЫХ КАДРОВ',21)
board.save('Comparison.jpg',quality=95,subsampling=0)
Path('exposure.csv').write_text('\n'.join(stats)+'\n')
