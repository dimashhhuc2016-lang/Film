"""Run in Look03 on the unchanged Look02 scene."""
from pathlib import Path
import bpy as b, os, sys, math, random
from mathutils import Vector
from mathutils.kdtree import KDTree
import numpy as np
from math import sin,cos,pi
here=Path.cwd()
sys.path.insert(0,str(here.parent/'Look'))
os.chdir('../Look')
from fit import head,f,K
os.chdir(here)
D=b.data;O=D.objects;s=b.context.scene
s.frame_set(32)
s.render.filepath='//raw/'
s.cycles.samples=80;s.cycles.adaptive_min_samples=16;s.cycles.adaptive_threshold=.044
# HM08 vertex order from the original extraction.
ids=sorted({i for q in f if min(head[i,2] for i,j in q)>-.175 for i,j in q})
face=O['HM08 • continuous']
assert np.allclose([v.co[:] for v in face.data.vertices],head[ids],atol=1e-6)
delta=np.zeros_like(head)
for path in sorted(Path('morphs').glob('*.target')):
 assert 'released as CC0' in path.read_text()
 a=np.loadtxt(path)
 if path.name.startswith('eyebrows'):strength=.22 if 'trans' in path.name else .16
 else:strength=(.53 if 'height2' in path.name else .42)*(.94 if path.name.startswith('l-') else 1.05)
 delta[a[:,0].astype(int)]+=a[:,[1,3,2]]*[K,-K,K]*strength
key=face.shape_key_add(name='Resolve • MakeHuman',from_mix=False)
for pt,v in zip(key.data,(head+delta)[ids]):pt.co=v
for frame,val in [(1,.78),(32,.89),(45,0),(48,0),(57,.74),(192,.74),(269,.62),(330,1)]:
 key.value=val;key.keyframe_insert('value',frame=frame)
# Attach hair to local lid displacement; keep previous blink driver.
tree=KDTree(len(ids))
for i in ids:tree.insert(head[i],i)
tree.balance()
def deform(p):
 w=np.zeros(3);total=0
 for _,i,d in tree.find_n(p,5):
  k=1/(.0002+d)**2;w+=k*delta[i];total+=k
 return Vector(w/total)
for o in D.collections['LD02 • Groom'].objects:
 d=o.data;shifts=[]
 for line in d.splines:
  shift=deform(line.points[0].co.xyz)
  shifts.extend([shift]*len(line.points))
 if d.shape_keys:
  for shape in d.shape_keys.key_blocks:
   for q,w in zip(shape.data,shifts):q.co+=.87*w
 else:
  o.shape_key_add(name='Basis')
  groom=o.shape_key_add(name='Resolve')
  for q,w in zip(groom.data,shifts):q.co+=w
  dr=groom.driver_add('value').driver
  v=dr.variables.new();v.name='resolve';v.type='SINGLE_PROP';t=v.targets[0];t.id_type='KEY';t.id=face.data.shape_keys;t.data_path=key.path_from_id('value');dr.expression='resolve'
# Route existing geometry through its matching socket, without moving controls.
for part in ['Helmet','Armour','Dragon','Jaw','Steel','Streets']:
 anchor=O['IN.'+part]
 for o in D.collections['PV.'+part].objects:
  assert o.parent==anchor.parent
  o.parent=anchor
# Give the dragon a three-quarter pose. Rotate the skull with its jaw and lights.
dragon=O['Wyrm']
dragon.delta_rotation_euler=(.016,-.075,.54)
dragon.delta_location=(.24,0,.005)
dragon.scale=(.81,.85,.77)
steel=O['Rise']
steel.delta_rotation_euler.y=.27;steel.delta_location.x=-.044
s.camera.data.dof.aperture_fstop=19
for i,k in [(1,19),(165,19),(228,59),(284,70),(330,53)]:
 s.camera.data.dof.aperture_fstop=k;s.camera.data.dof.keyframe_insert('aperture_fstop',frame=i)
def shader(n):
 g=D.materials[n].node_tree;return g,g.nodes.get('Principled BSDF')
def node(g,name):return g.nodes.new('ShaderNode'+name)
def link(g,a,n,k):g.links.new(a,n.inputs[k])
def noise(g,scale,low,high,x=.31,y=.71,stretch=(1,1,1)):
 n=node(g,'TexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5
 tex=node(g,'TexCoord');v=node(g,'VectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=stretch
 link(g,tex.outputs['Object'],v,0);link(g,v.outputs[0],n,0)
 r=node(g,'ValToRGB');A,B=r.color_ramp.elements;A.position=x;B.position=y;A.color=(*low,1);B.color=(*high,1);link(g,n.outputs[0],r,0)
 return r.outputs[0]
def bump(g,h,channel,depth,strength):
 m=node(g,'Bump');m.inputs['Distance'].default_value=depth;m.inputs['Strength'].default_value=strength
 link(g,channel,m,'Height');link(g,m.outputs[0],h,'Normal')
# Dense corrosion islands break up a broader brushed base.
for name in ['Blackened iron','Nickel']:
 g,h=shader(name)
 link(g,noise(g,48,(.039,.028,.019),(.23,.27,.28),.295,.45),h,0)
 link(g,noise(g,62,(.22,)*3,(.52,)*3,.39,.66),h,'Roughness')
 bump(g,h,noise(g,390,(0,)*3,(1,)*3,.29,.43),.000095,.29)
 h.inputs['Coat Weight'].default_value=.12
g,h=shader('Honed')
link(g,noise(g,80,(.005,)*3,(.126,)*3,.58,.705,(14,2,.75)),h,'Roughness')
bump(g,h,noise(g,138,(0,)*3,(1,)*3,.59,.65,(12,2,.65)),.000004,.06)
g,h=shader('LD • dermis')
h.inputs['Coat Weight'].default_value=.12
link(g,noise(g,1150,(.12,.044,.023),(.31,.142,.085)),h,0)
bump(g,h,noise(g,1830,(0,)*3,(1,)*3,.32,.61),.000068,.19)
# A narrow warm reflection, with no image nodes or decals.
for name in ['Catch','Catch.001']:
 o=O[name];o.data.energy=.05 if name=='Catch' else .043;o.data.shadow_soft_size=.00115
 o.location.z=.0025
O['Catch'].data.color=(1,.55,.24)
O['High window'].data.energy=1.5
g,h=shader('Amber')
h.inputs['Emission Strength'].default_value=.15
h.inputs['Roughness'].default_value=.23
link(g,noise(g,31,(.045,.012,.002),(.82,.32,.018)),h,0)
# Existing cranial plates, with variable cell size and edge height.
g,h=shader('Basalt')
v=next(n for n in g.nodes if n.type=='TEX_VORONOI')
link(g,noise(g,1.3,(9,)*3,(13,)*3),v,'Scale')
link(g,noise(g,8,(.033,.018,.011),(.18,.146,.119)),h,0)
link(g,noise(g,24,(.23,)*3,(.51,)*3),h,'Roughness')
O['Moon'].data.energy=690;O['Moon'].location=(2,1.52,2.1)
O['Lava'].data.energy=260
g,h=shader('Furnace')
link(g,noise(g,6,(.008,.0006,.0001),(1,.42,.056),.46,.74,(1.75,1,1)),h,'Emission Color')
# Angle the reflected skyline using the existing masonry on the far side of the street.
c=D.collections.new('LD03 • Reverse street');s.collection.children.link(c)
for i,o in enumerate(D.collections['PV.Streets'].objects):
 copy=o.copy();c.objects.link(copy)
 copy.location=(o.location.x*2.85+.22,-11.8+.45*sin(i),o.location.z*3.3-.1)
 copy.scale=o.scale*3.4
for o in D.collections['LD02 • Abbey'].objects:
 copy=o.copy();c.objects.link(copy);copy.scale=(2.85,2.85,3.3);copy.location=(.22,-16,-.1)
g,h=shader('Storm')
vol=next(n for n in g.nodes if n.type=='PRINCIPLED_VOLUME')
link(g,noise(g,1.9,(.006,)*3,(.22,)*3,.29,.675),vol,'Density')
# Vary the strength of the close-up response with shot distance.
g,h=shader('LD • dermis')
ramp=h.inputs[0].links[0].from_node.color_ramp
height=h.inputs['Normal'].links[0].from_node.inputs['Strength']
for frame,a,z,k in [(65,(.161,.058,.035),(.255,.108,.068),.082),(155,(.12,.044,.023),(.31,.142,.085),.19)]:
 for e,col in zip(ramp.elements,(a,z)):
  e.color=(*col,1);e.keyframe_insert('color',frame=frame)
 height.default_value=k;height.keyframe_insert('default_value',frame=frame)
g,h=shader('LD • wet eye')
mix=node(g,'MixRGB');mix.blend_type='MULTIPLY';mix.inputs[2].default_value=(.57,.53,.49,1)
link(g,h.inputs[0].links[0].from_socket,mix,1);link(g,mix.outputs[0],h,0)
for frame,val in [(65,.84),(155,0)]:
 mix.inputs[0].default_value=val;mix.inputs[0].keyframe_insert('default_value',frame=frame)
s.frame_set(32);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(here/'Look03.blend'),compress=True)
