import numpy as np
from pathlib import Path
src=Path('assets')
def read(name,body=False):
 v=[];uv=[];faces=[];group=''
 for l in (src/name).read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:])))
  if a[0]=='vt':uv.append(list(map(float,a[1:3])))
  if a[0]=='g':group=a[1]
  if a[0]=='f' and (not body or group=='body'):faces.append([(int(i)-1,int(j)-1) for i,j,*_ in (x.split('/') for x in a[1:])])
 return np.array(v),uv,faces
v,t,f=read('base.obj',True)
for path in sorted(src.glob('*.target')):
 d=np.loadtxt(path);v[d[:,0].astype(int)]+=d[:,1:]
_,te,fe=read('high-poly.obj')
w=np.loadtxt((src/'high-poly.mhclo').read_text().split('verts 0\n')[1].splitlines())
e=np.einsum('ijk,ij->ik',v[w[:,:3].astype(int)],w[:,3:6])+w[:,6:]
def center(r):return (r.min(0)+r.max(0))/2
C=center(e[e[:,0]>0]);K=.032/C[0]
print('Eyes',C,K,e.min(0),e.max(0),len(e),len(fe))
def toscene(a):
 x,y,z=((a-[0,C[1],C[2]])*K).T
 return np.stack((x,.014-z,y),axis=1)
head=toscene(v);eyes=toscene(e)
print('face',head[:13380].min(0),head[:13380].max(0),len(f))
