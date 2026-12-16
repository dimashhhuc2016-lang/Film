from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import sys,os
root=Path(sys.argv[1] if len(sys.argv)>1 else 'graded')
folder=Path('Stills');folder.mkdir(exist_ok=True)
for n in (1,72,181,242,280,300,318,334,335,360):
 Image.open(root/f'{n:04}.png').crop((0,92,1280,628)).save(folder/f'{n:04}.png')
shots=[
(32,'Взгляд','54 мм   /   Макроплан. Холодный свет удерживает взгляд.','Только ветер, пульс и короткий вдох.'),
(46,'Уязвимость','Веки смыкаются. Камера почти неподвижна.','Слышно, как выдох возвращается от металла.'),
(114,'Забрало','Отъезд раскрывает форму шлема и шрамы на стали.','Вдали начинает трещать дерево.'),
(150,'Осада','За плечами проступают обломки стен.','Скрип ремня прерывает ровный ритм дыхания.'),
(192,'Подъём','Камера уходит вправо. В кадр входит клинок.','Металлический призвук, затем первый шаг.'),
(226,'Ожидание','Фокус переходит на сталь. Поле отражения ещё пусто.','Второй шаг. Низкая частота остаётся в воздухе.'),
(269,'Свидетель','Два взгляда встречаются в разных плоскостях.','Тяжёлое дыхание вытесняет шум города.'),
(330,'Решение','Возврат фокуса к человеку. Пасть наполняется светом.','Рёв обрывается до выдоха.'),
(350,'Клятва','Склейка через черноту. Холодная сталь букв.','Один удар и затухание.')]
im=Image.new('RGB',(2460,1740),'#0c1015');d=ImageDraw.Draw(im)
def text(x,y,value,size,c='#bbc2c8',style='Sans'):
 d.text((x,y),value,font=ImageFont.truetype(os.getenv('FONTDIR','/usr/share/fonts/truetype/dejavu')+'/DejaVu'+style+'.ttf',size),fill=c,anchor='lt')
text(60,47,'THE LAST OATH',56,'#e4e6e5','Serif')
text(1685,68,'ПЛАН  01      /      CYCLES      /      24 КАДРА В СЕКУНДУ',23,'#d59b67')
for j,(i,title,cam,snd) in enumerate(shots):
 x=60+j%3*790;y=152+j//3*515
 pic=Image.open(root/f'{i:04}.png').crop((0,92,1280,628))
 pic.save(folder/f'{i:04}.png')
 im.paste(pic.resize((760,318),Image.Resampling.LANCZOS),(x,y))
 text(x,y+340,f'{i:03}    {(i-1)//24:02}″{(i-1)%24:02}',23,'#dc9f68','SansMono')
 text(x+194,y+336,title,30,'#f3efea','Serif')
 text(x,y+390,cam,20);text(x,y+426,snd,20,'#8997a4')
d.line((60,1686,2400,1686),fill='#544238',width=2)
text(60,1702,'РАСКАДРОВКА ПО АНИМАТИКУ     /     ВРЕМЯ В СЕКУНДАХ И КАДРАХ     /     2,39 ∶ 1',17)
im.save('Storyboard.jpg',quality=95,subsampling=0)
