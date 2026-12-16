from pathlib import Path
import numpy as np
from PIL import Image
import oidn as o
import sys, subprocess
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
 rgb=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-pix_fmt','rgb48le','-f','rawvideo','-'])
 a[:]=np.frombuffer(rgb,dtype='<u2').reshape(a.shape)/65535
 o.ExecuteFilter(f)
 if o.GetDeviceError(dev):raise RuntimeError('OIDN')
 c=b*.98+a*.02
 l=(c@[.213,.715,.072])[...,None]
 chroma=c-l
 # Preserve amber in the highlights, suppress magenta in the fog.
 c=l+chroma*(.69+.21*np.clip(l,0,1))
 c*=1+.34*np.exp(-5*l)
 c=c*(1-.18*x*x-.13*y*y)[...,None]
 c=c*[.96,1.015,1.025]+[.005,.009,.011]
 c=c+np.random.default_rng(i).normal(0,.0031,(h,w,1))
 Image.fromarray(np.uint8(np.clip(c*255+.5,0,255))).save(dest/path.name)
