"""Run from Look02 with ../Look/Look.blend open. No access to reference images."""
import bpy as b, os, math, random
from math import sin,cos,pi,sqrt
from mathutils import Vector
random.seed(81)
R=random.uniform
s=b.context.scene;D=b.data;O=D.objects
s.frame_set(32)
s.view_settings.exposure=-.85
s.render.filepath='//raw/'
s.cycles.samples=64;s.cycles.adaptive_threshold=.055
s.cycles.volume_bounces=1
def group(name):
 c=D.collections.new('LD02 • '+name);s.collection.children.link(c);return c
def new(c,name,data,p=None):
 o=O.new(name,data);c.objects.link(o);o.parent=p;return o
def mat(n,col,rough=.5,metal=0):
 m=D.materials.new(n);m.use_nodes=True
 h=m.node_tree.nodes.get('Principled BSDF');h.inputs[0].default_value=(*col,1)
 h.inputs['Roughness'].default_value=rough;h.inputs['Metallic'].default_value=metal
 return m
def node(g,t):return g.nodes.new('ShaderNode'+t)
def plug(g,a,h,k):g.links.new(a,h.inputs[k])
def color(h,k,v):h.inputs[k].default_value=(*v,1)
def pattern(g,scale,low,high,t=.33,u=.66):
 n=node(g,'TexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4
 plug(g,node(g,'TexCoord').outputs['Object'],n,'Vector')
 r=node(g,'ValToRGB');A,B=r.color_ramp.elements;A.position=t;B.position=u;A.color=(*low,1);B.color=(*high,1);plug(g,n.outputs[0],r,0)
 return r.outputs[0]
def bump(g,h,a,d,k):
 n=node(g,'Bump');n.inputs['Strength'].default_value=k;n.inputs['Distance'].default_value=d
 plug(g,a,n,'Height');plug(g,n.outputs[0],h,'Normal')
def shader(n):
 g=D.materials[n].node_tree;return g,g.nodes.get('Principled BSDF')
for name in ['Blackened iron','Nickel','Old brass']:
 g,h=shader(name);brass=name=='Old brass'
 plug(g,pattern(g,39,(.05,.024,.012) if brass else (.115,.126,.136),(.34,.18,.07) if brass else (.30,.34,.36),.37,.57),h,0)
 plug(g,pattern(g,75,(.16,)*3,(.49,)*3,.45,.66),h,'Roughness')
 bump(g,h,pattern(g,810,(0,)*3,(1,)*3,.29,.69),.000038,.18)
 h.inputs['Coat Weight'].default_value=.24;h.inputs['Coat Roughness'].default_value=.135
g,h=shader('Honed')
plug(g,pattern(g,205,(.003,)*3,(.031,)*3,.52,.71),h,'Roughness')
color(h,0,(.69,.71,.72))
g,h=shader('LD • dermis')
h.inputs['Coat Weight'].default_value=.21;h.inputs['Coat Roughness'].default_value=.19
plug(g,pattern(g,280,(.28,)*3,(.55,)*3),h,'Roughness')
g,h=shader('LD • wet eye')
sat=node(g,'HueSaturation');sat.inputs['Saturation'].default_value=.40
plug(g,h.inputs[0].links[0].from_socket,sat,'Color');plug(g,sat.outputs[0],h,0)
for name in ['Basalt','Ivory']:
 g,h=shader(name);v=node(g,'TexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=13
 plug(g,node(g,'TexCoord').outputs['Object'],v,'Vector')
 ramp=node(g,'ValToRGB');a,z=ramp.color_ramp.elements;a.position=.015;z.position=.091
 plug(g,v.outputs[0],ramp,0);bump(g,h,ramp.outputs[0],.024,.62)
 h.inputs['Coat Weight'].default_value=.14
g,h=shader('Amber');h.inputs['Emission Strength'].default_value=1.1
color(h,'Emission Color',(1,.19,.012))
for n,factor in [('Furnace',.23)]:
 g,h=shader(n)
 for fc in g.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   k.co.y*=factor;k.handle_left.y*=factor;k.handle_right.y*=factor
for o in s.objects:
 if o.type!='LIGHT':continue
 d=o.data
 if o.name.startswith('Catch'):
  d.energy=.055 if o.location.x>0 else .053;d.shadow_soft_size=.00175
  d.color=(.57,.72,.84) if o.location.x>0 else (1,.45,.17)
  o.location.x-=.004
 if o.name=='Rim':
  o.location=(-.28,-.48,.85);d.energy=36;d.shadow_soft_size=.29;d.color=(.61,.76,.87)
 if o.name=='Rim.001':d.energy=27;d.color=(.52,.68,.78)
 if o.name=='Rim.002':d.energy=24
 if o.name=='Moon':d.energy=330
 if o.name=='Lava':d.energy=170
 if o.name in ['Ignition','Maw']:
  for fc in d.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    factor=.33 if o.name=='Ignition' else .34
    k.co.y*=factor;k.handle_left.y*=factor;k.handle_right.y*=factor
# Hand groom rooted directly on evaluated HM08 lid edges.
H=O['Breath'];face=O['HM08 • continuous'].evaluated_get(b.context.evaluated_depsgraph_get())
eyes=group('Groom');hair=mat('Umber',(.016,.006,.003),.58)
def strokes(c,name,m,r,p=None):
 d=D.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=0;d.materials.append(m)
 return new(c,name,d,p)
def strand(o,points,cycle=False):
 l=o.data.splines.new('POLY');l.points.add(len(points)-1)
 for q,(x,y,z,r) in zip(l.points,points):q.co=(x,y,z,1);q.radius=r
 l.use_cyclic_u=cycle
def surface(x,z):return face.ray_cast((x,-.045,z),(0,1,0))[1].y
for side in [-1,1]:
 for up in [1,-1]:
  o=strokes(eyes,'Lash',hair,.000069,H)
  for j in range(102 if up==1 else 65):
   x=side*R(.023,.045)
   zs=[i*.0001 for i in range(-73,50) if surface(x,i*.0001)>.021]
   if not zs:continue
   z=(max(zs) if up==1 else min(zs))+up*R(.0006,.00118)
   y=surface(x,z)+.0001;dx=side*R(-.0006,.0023);length=R(.0021,.0049)*(1 if up==1 else .63)
   strand(o,[(x+dx*t,y-length*t,z+up*length*(1.15*t*t-.47*t),1.0-t*.95) for t in (0,.25,.5,.75,1)])
  driver=o.driver_add('location',2).driver;var=driver.variables.new();var.name='blink';var.type='SINGLE_PROP'
  target=var.targets[0];target.id_type='KEY';target.id=O['Eyelid'].data.shape_keys;target.data_path='key_blocks["Blink"].value'
  driver.expression='max(0,(blink-.36)/.64)*'+str(-.007 if up==1 else .002)
 brow=strokes(eyes,'Brow',hair,.000092,H)
 for j in range(250):
  x=R(.012,.054);z=.007+(x-.012)*.17+R(-.003,.003)
  strand(brow,[(side*(x+t*.004),surface(side*(x+t*.004),z+t*.0015)-.00025,z+t*.0015,1.1-t) for t in (0,.33,.67,1)])
# Camera-distance grooming detail, neutral by frame 114.
rng=random.Random(491)
for obj in [o for o in eyes.objects if o.name.startswith('Brow')]:
 d=obj.data
 obj.shape_key_add(name='Medium');detail=obj.shape_key_add(name='Close');idx=0
 for line in d.splines:
  root=line.points[0].co.copy();side=1 if root.x>0 else -1
  ln=rng.uniform(.0018,.005);rise=rng.uniform(.0006,.0029)
  z0=root.z+rng.uniform(-.0014,.0027)+.0018
  for k,pt in enumerate(line.points):
   t=k/3; x=root.x+side*ln*t;z=z0+rise*t-.0008*t*t
   detail.data[idx].co=(x,surface(x,z)-.00017-.00022*sin(pi*t),z)
   detail.data[idx].radius=rng.uniform(.54,.91)*(1-.96*t);idx+=1
 for frame,value in [(70,1.0),(114,0.0)]:
  detail.value=value;detail.keyframe_insert("value",frame=frame)
  d.bevel_depth=.000092-.000037*value;d.keyframe_insert("bevel_depth",frame=frame)
# Smooth handoff to the established mid-shot hair asset.
# Actual interlinked rings in the visible collar.
mail=strokes(group('Mail'),'Riveted rings',D.materials['Nickel'],.00049,H)
for j in range(10):
 for i in range(53):
  a=(i-26+.5*(j%2))*.055
  def ring(t):
   r=.136+.0024*sin(t)*(-1)**j
   u=a+.033*cos(t)
   return (r*sin(u),.061-r*cos(u),-.102-.0048*j-.014*cos(a)+.0036*sin(t),1)
  strand(mail,[ring(i*pi/9) for i in range(18)],True)
# No background plates. Stone voussoirs extruded along the arch.
city=group('Abbey');rock=D.materials['Ruins']
g,h=shader('Ruins');color(h,0,(.076,.068,.054))
def arch(x,y,z,r):
 for j in range(21):
  if j==14:continue
  t=j*pi/21;vs=[]
  for yy in (y,y+.25):
   for u,rad in [(t,r),(t+.144,r),(t+.144,r+.17),(t,r+.17)]:
    vs.append((x+rad*cos(u),yy,z+rad*sin(u)+R(-.008,.008)))
  d=D.meshes.new('Voussoir');d.from_pydata(vs,[],[(0,1,2,3),(7,6,5,4)]+[(k,k+4,(k+1)%4+4,(k+1)%4) for k in range(4)]);d.materials.append(rock);d.update()
  o=new(city,'Voussoir',d);be=o.modifiers.new('Edges','BEVEL');be.width=.009;be.segments=2
for i,o in enumerate(sorted(D.collections['PV.Streets'].objects,key=lambda o:o.name)):
 a=i//12;z=i%12
 o.location=((-.94,-.48,.56,1.02,1.29)[a]+R(-.009,.009),1.53+R(-.026,.026),-.9+.087*z)
 o.scale=(.088+R(-.01,.01),.132,.044);o.rotation_euler=(0,R(-.05,.05),0)
for x in [-.71,.79]:arch(x,1.39,.10,.145)
for o in D.collections['PV.Atmosphere'].objects:
 if o.type=='CURVE':o.hide_render=True
# Backlit cloud depth and rain behind the knight.
sky=group('Rain')
mist=mat('Storm',(.2,.2,.2));g=mist.node_tree;output=g.nodes.get('Material Output')
g.links.remove(output.inputs[0].links[0]);v=node(g,'VolumePrincipled')
plug(g,pattern(g,1.65,(.015,)*3,(.29,)*3,.31,.64),v,'Density')
color(v,'Color',(.39,.46,.54));v.inputs['Anisotropy'].default_value=.22
plug(g,v.outputs[0],output,'Volume')
b.ops.mesh.primitive_cube_add(location=(0,2.4,.15));o=b.context.object;o.name='Cloud domain';o.scale=(2.8,1.92,1.6);o.data.materials.append(mist);o.display_type='WIRE'
for x,c,w,z in [(-.71,(1,.19,.035),37,-.14),(.79,(1,.18,.031),50,-.08),(0,(.53,.71,.87),160,.51)]:
 d=D.lights.new('Haze','POINT');d.energy=w;d.color=c;d.shadow_soft_size=.35
 new(sky,'Haze',d).location=(x,1.91,z)
rain=mat('Cold rain',(.36,.43,.48),.17,.54)
for j in range(3):
 o=strokes(sky,'Rain streaks',rain,.00038)
 for i in range(530):
  x=R(-1.3,1.3);y=R(.29,1.65);z=R(-1.2,1.2);h=R(.023,.091)
  strand(o,[(x,y,z,.04),(x+.07*h,y,z-.5*h,.73),(x+.14*h,y,z-h,.03)])
 for k,expr in enumerate(['-.14*((frame*0.0'+str(6+j)+')%0.72)',None,'-((frame*0.0'+str(6+j)+')%0.72)']):
  if expr:o.driver_add('location',k).driver.expression=expr
s.frame_set(32)
# Vary radiance across the existing animated throat.
g,h=shader('Furnace')
hot=pattern(g,9,(.076,.002,.0002),(1,.35,.035),.33,.68)
plug(g,hot,h,'Emission Color')
for o in D.collections['PV.Dragon'].objects:
 if o.name.startswith('Amber'):
  ctr=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
  for v in o.data.vertices:
   v.co.x=ctr.x+.78*(v.co.x-ctr.x);v.co.z=ctr.z+.77*(v.co.z-ctr.z)
# Soft glint on upper edges.
d=D.lights.new('High window','AREA');d.shape='RECTANGLE';d.energy=3.0;d.size=.44;d.size_y=.13;d.color=(.59,.71,.79)
o=new(sky,'High window',d);o.location=(.46,-.34,.32)
o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Look02.blend'),compress=True)
