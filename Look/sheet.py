from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
w=820;h=344
sheet=Image.new('RGB',(1824,2070),'#101318')
d=ImageDraw.Draw(sheet)
def write(x,y,txt,size,color='#b5bcc6',font='Sans'):
 ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+font+'.ttf',size)
 d.text((x,y),txt,fill=color,font=ft,anchor='lt')
write(58,36,'THE LAST OATH',43,'#eee4d6','Serif')
write(1270,53,'LOOK  DEVELOPMENT     /     01',23,'#cf9866')
write(58,116,'АНИМАТИК',21)
write(942,116,'СВЕТОВАЯ ПРОБА     /     CYCLES     /     AgX',21)
for k,i in enumerate((32,114,192,269,330)):
 for j,folder in enumerate((Path('../Stills'),Path('stills'))):
  p=Image.open(folder/f'{i:04}.png')
  assert p.size==(1280,536)
  sheet.paste(p.resize((w,h),Image.Resampling.LANCZOS),(58+j*884,155+k*372))
 write(888,311+k*372,str(i).zfill(3),20,'#cf9866','SansMono')
write(58,2024,'Проверка материалов и посадки лица     /     Шлем, доспехи, окружение и дракон остаются из аниматика',21)
sheet.save('Comparison.jpg',quality=95,subsampling=0)
