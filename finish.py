import os,time,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import oidn as o
from pathlib import Path
src=Path(sys.argv[1] if len(sys.argv)>1 else 'frames')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'graded')
out.mkdir(exist_ok=True)
dev=o.NewDevice();o.CommitDevice(dev)
w,h=1280,536
a=np.zeros((h,w,3),np.float32);b=np.empty_like(a)
f=o.NewFilter(dev,'RT')
for name,data in [('color',a),('output',b)]:o.SetSharedFilterImage(f,name,data,o.FORMAT_FLOAT3,w,h)
o.CommitFilter(f)
y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j].astype('f')
vig=(1-.29*x*x-.21*y*y)[...,None]
def grade(path):
 a[:]=np.array(Image.open(path).convert('RGB'))/255
 o.ExecuteFilter(f)
 return np.uint8(np.clip((b*.92+a*.08)*vig*302-3,0,255))
if os.getenv('CHECK'):
 for path in sys.argv[3:]:
  Image.fromarray(grade(path)).save(out/Path(path).name)
 quit()
def title(i):
 mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
 for text,size,spacing,ypos in [('THE LAST OATH',78,14,244),('EVEN LEGENDS FEAR THE FIRE.',20,7,332)]:
  font=ImageFont.truetype(os.getenv('FONT','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'),size)
  widths=[font.getlength(c)+spacing for c in text];u=(w-sum(widths)+spacing)/2
  for c,width in zip(text,widths):
   d.text((u,ypos),c,255,font=font,anchor='lm');u+=width
 m=np.array(mask,dtype='f')/255
 edge=np.maximum(m-np.roll(m,1,axis=0),0)
 tex=np.random.default_rng(42).normal(0,14,m.shape)
 color=m[...,None]*(165+tex[...,None]+43*np.cos(23*y[...,None]))*[.86,.94,1]+edge[...,None]*100
 color+=np.array(mask.filter(ImageFilter.FIND_EDGES))[...,None]*np.exp(-6*(x[...,None]-(i-350)*.078)**2)*[.9,.26,.03]
 return np.uint8(np.clip(color*max(0,min(1,(i-339)/3,(360-i)/4)),0,255))
for i in range(1,361):
 dest=out/('%04d.png'%i)
 if os.getenv("RESUME") and dest.exists():continue
 if i<=334:
  path=src/dest.name
  if not path.exists():raise FileNotFoundError(path)
  rgb=grade(path)
  if i<32:rgb=np.uint8(rgb*(.018+.982*np.sin(i/32*np.pi/2)**2))
 else:rgb=title(i)
 canvas=Image.new('RGB',(1280,720));canvas.paste(Image.fromarray(rgb),(0,92));canvas.save(dest,compress_level=1)
 if i%20==0:print(i,flush=True)
