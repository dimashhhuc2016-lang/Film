from pathlib import Path
import numpy as np
from PIL import Image,ImageOps,ImageDraw
import oidn as o
import sys
dest=Path('stills');dest.mkdir(exist_ok=True)
dev=o.NewDevice();o.CommitDevice(dev)
w,h=1280,536
a=np.zeros((h,w,3),np.float32);b=np.empty_like(a)
f=o.NewFilter(dev,'RT')
for name,data in [('color',a),('output',b)]:o.SetSharedFilterImage(f,name,data,o.FORMAT_FLOAT3,w,h)
o.CommitFilter(f)
y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j].astype('f')
for i in [32,114,192,269,330]:
 path=Path(f'raw/{i:04}.png')
 if not path.exists() and 'partial' in sys.argv:continue
 a[:]=np.asarray(Image.open(path).convert('RGB'))/255
 o.ExecuteFilter(f)
 if o.GetDeviceError(dev):raise RuntimeError('OIDN')
 c=(b*.97+a*.03)
 c=c*(1-.18*x*x-.11*y*y)[...,None]
 shadows=(1-c.mean(2))**3
 c=c*(1+.11*shadows[...,None])*[.99,1.,1.045]+shadows[...,None]*[.002,.007,.013]
 Image.fromarray(np.uint8(np.clip(c*258,0,255))).save(dest/path.name)
