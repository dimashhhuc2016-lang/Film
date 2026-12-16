import bpy as b, math,random,os
from math import *
from mathutils import Vector
random.seed(4)
R=random.uniform
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=1
s.cycles.use_denoising=False
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=0
s.cycles.glossy_bounces=1
s.cycles.use_adaptive_sampling=False
s.render.use_persistent_data=True
s.render.resolution_x=1280;s.render.resolution_y=536
s.render.resolution_percentage=100
s.render.fps=24;s.frame_end=360
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Storm');s.world.color=(.009,.016,.027)
def obj(name,data=None,p=(0,0,0),parent=None):
 o=b.data.objects.new(name,data);s.collection.objects.link(o);o.parent=parent;o.location=p;return o
def key(o,path,f,v):
 setattr(o,path,v);o.keyframe_insert(path,frame=f)
def mat(name,c,m=0,r=.5,n=0,e=0):
 a=b.data.materials.new(name);a.use_nodes=True;t=a.node_tree
 h=t.nodes.get('Principled BSDF');i=h.inputs
 i['Base Color'].default_value=(*c,1);i['Metallic'].default_value=m;i['Roughness'].default_value=r
 if e:i['Emission Color'].default_value=(*c,1);i['Emission Strength'].default_value=e
 if n:
  noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=n;noise.inputs['Detail'].default_value=4
  mix=t.nodes.new('ShaderNodeValToRGB');A,B=mix.color_ramp.elements
  A.position=.32;B.position=.69;A.color=(*(x*.14 for x in c),1);B.color=(*c,1)
  t.links.new(noise.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],i[0])
  bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.00045 if n>15 else .045
  t.links.new(noise.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],i['Normal'])
 return a
steel=mat('Blackened iron',(.32,.35,.37),.72,.35,58)
rim=mat('Nickel',(.52,.51,.46),.78,.24,100)
gold=mat('Old brass',(.48,.22,.07),.74,.35,32)
dark=mat('Oxide',(.018,.012,.01),.2)
skin=mat('Skin',(.47,.21,.115),0,.54,95)
lid=mat('Lids',(.29,.084,.043),0,.5,34)
white=mat('Sclera',(.62,.52,.45),0,.27,20)
iris=mat('Iris',(.24,.42,.34),0,.32,16)
black=mat('Pupil',(.002,.001,.001),0,.24)
fire=mat('Embers',(1,.073,.003),e=3)
glint=mat('Wet',(1,.78,.45),e=3)
def mesh(name,vs,fs,a,P=None,smooth=True):
 d=b.data.meshes.new(name);d.from_pydata(vs,[],fs);d.materials.append(a);d.update()
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(fs))
 return obj(name,d,parent=P)
def grid(name,N,M,fn,a,P=None,sm=True):
 return mesh(name,[fn(i/N,j/M) for j in range(M+1) for i in range(N+1)],[(k,k+1,k+N+2,k+N+1) for j in range(M) for i in range(N) for k in [j*(N+1)+i]],a,P,sm)
def oval(p,r,a,P=None,N=20):
 x,y,z=p;X,Y,Z=r
 return grid(a.name,N,N//2,lambda u,v:(x+X*cos(tau*u)*sin(pi*v),y+Y*sin(tau*u)*sin(pi*v),z-Z*cos(pi*v)),a,P)
def line(pts,r,a,P=None):
 d=b.data.curves.new(a.name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=1;d.resolution_u=4
 l=d.splines.new('BEZIER');l.bezier_points.add(len(pts)-1)
 for q,p in zip(l.bezier_points,pts):
  q.co=p[:3];q.handle_left_type=q.handle_right_type='AUTO';q.radius=p[3] if len(p)>3 else 1
 return obj(a.name,d,parent=P) if d.materials.append(a) is None else None
def light(name,p,c,w,P=None,typ='POINT'):
 d=b.data.lights.new(name,typ);d.color=c;d.energy=w;return obj(name,d,p,P)
cam=obj('Dolly',b.data.cameras.new('Scope'));s.camera=cam;cam.data.lens=54;cam.data.clip_start=.005
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=16
for f,x,d,z,aim,focus in [(1,0,.191,0,0,.19),(66,.001,.202,0,0,.20),(112,.009,.42,.004,0,.42),(153,.02,.78,.015,.025,.78),(192,.032,.91,.01,.057,.9),(222,.042,.92,.004,.079,.39),(280,.053,.91,0,.088,.38),(310,.057,.90,0,.087,.38),(333,.058,.90,0,.087,.9)]:
 key(cam,'location',f,(x,-d,z));key(cam,'rotation_euler',f,(Vector((aim,0,-.021*min(1,(d-.19)/.6)))-cam.location).to_track_quat('-Z','Y').to_euler());key(cam.data.dof,'focus_distance',f,focus)
for p,c,w in [((-.6,-.6,.72),(.56,.75,1),41),((.5,.15,.37),(.33,.56,1),65),((-.5,.2,-.25),(1,.19,.04),35)]:
 light('Rim',p,c,w)
hot=light('Ignition',(.34,-.49,-.13),(1,.21,.027),1)
for f,w in [(1,.1),(53,1.3),(110,.6),(180,3),(225,7),(250,1),(288,2),(334,95)]:key(hot.data,'energy',f,w)
H=obj('Breath')
for f in range(1,360,12):key(H,'location',f,(0,0,.0013*sin(f*.074)))
oval((0,.048,0),(.096,.045,.11),dark,H)
for sign in [-1,1]:
 x=.032*sign
 oval((x,.023,0),(.048,.019,.046),skin,H,48)
 eye=obj('Gaze',None,(x,.014,0),H)
 oval((0,0,0),(.015,.015,.015),white,eye,48)
 for rad,y,a in [(.0066,-.0146,dark),(.00595,-.0149,iris),(.0027,-.01555,black)]:
  oval((0,y,0),(rad,.00064,rad),a,eye,48)
 for j in range(85):
  u=R(0,tau);rr=R(.0033,.005)
  line([(rr*cos(u),-.01555,rr*sin(u)),(.0058*cos(u),-.01516,.0058*sin(u),.1)],R(.000018,.000078),dark if j%2 else gold,eye)
 for dx,dz,r,a in [(-.002,.002,.00052,glint),(.002,-.001,.00028,fire),(.0027,-.0009,.00015,fire)]:oval((dx,-.01628,dz),(r,r*.25,r*.65),a,eye,10)
 for f,v in [(1,0),(28,.001),(32,-.0006),(87,0),(190,.0008),(300,.0008),(316,0)]:key(eye,'location',f,(x+v,.014,.00035))
 for side in [-1,1]:
  def edge(u,v,op=1):
   t=2*u-1;dx=t*.016;dz=.001*t*sign+(.0056 if side>0 else -.004)*max(0,1-t*t)**.69*op+side*.021*v
   return (x+dx,-.0031+.006*t*t+.004*v-.0015*sin(v*5),dz)
  o=grid('Eyelid',48,10,edge,skin,H);o.shape_key_add(name='Open');k=o.shape_key_add(name='Blink')
  for j,q in enumerate(k.data):q.co=edge((j%49)/48,(j//49)/10,-.04)
  for f,v in [(1,.12),(40,.05),(45,1),(48,1),(56,.15),(240,0),(305,0),(330,.36)]:key(k,'value',f,v)
  for v in [.31,.42,.54]:
   line([(*edge(u/16,v),sin(pi*u/16)) for u in range(17)],.00038,lid,H)
  for j in range(25):
   t=R(-1,1);xx=x+t*.021
   line([(xx,.0002,.009+sign*t*.004),(xx+sign*.006,-.001,.012+sign*t*.004,.05)],.00051,dark,H)
# forged visor
def plate(u,v,side):
 t=(u-.5)*3.95;z=side*(.011+.004*cos(t*3)+v*(.127 if side==1 else .141))
 k=(1-.93*v**3)**.5 if side==1 else 1-.34*v**2
 return (.117*k*sin(t),.077-.094*k*cos(t)-(.009+.046*sin(v*pi) if side<0 else .009)*exp(-abs(t)*3),z)
for side in [-1,1]:
 grid('Visor',128,44,lambda u,v:plate(u,v,side),steel,H)
 for v,r,a in [(0,.0019,rim),(.036,.00085,dark),(.05,.00056,gold),(.83,.002,rim)]:
  line([plate(j/80,v,side) for j in range(81)],r,a,H)
 for j in range(13):
  u=.14+j*.06
  oval(plate(u,.75,side),(.0038,)*3,gold,H)
 for j in range(95):
  u=R(.21,.78);v=R(.02,.77)
  line([(*plate(u,v,side),.08),plate(u+.007,v+.024,side),(*plate(u+.013,v+.048,side),.05)],R(.00006,.00036),rim if j%3 else dark,H)
 for j in range(65):
  r=R(.0003,.00145);oval(plate(R(.23,.77),R(.06,.8),side),(r,r,r*1.35),rim,H,8)
for side in [-1,1]:
 for j in range(7):
  u=.5+side*(.048+j*.023)
  line([plate(u,v,-1) for v in [.29,.38,.48,.56]],.0033,dark,H)
 for j in range(4):
  grid('Pauldron',48,16,lambda u,v:(side*(.191+(.12+.007*j)*sin(u*tau)*sin(.01+v*1.55)),.083-.16*cos(u*tau)*sin(.01+v*1.55),-.238-.043*j+.102*cos(.01+v*1.55)),steel if j%2==0 else rim,H)
oval((0,.081,-.32),(.223,.178,.225),steel,H)
for j in range(9):
 line([(.119*sin(i*.1),.061-.13*cos(i*.1),-.118-j*.009-.02*cos(i*.1)) for i in range(-19,20)],.005,rim if j%3==0 else dark,H)
for side in [-1,1]:
 light('Catch',(.033*side,-.036,.003),(.6,.76,1),.046)
 oval((side*.191,.083,-.15),(.057,.066,.021),steel,H)
# blade in camera foreground
mirror=mat('Honed',(.74,.78,.79),1,.021)
B=obj('Rise')
for f,x,z,a in [(1,.31,-1.46,1.3),(144,.31,-1.46,1.3),(171,.23,-.76,.73),(199,.134,-.3,.32),(222,.11,-.19,.175),(278,.106,-.168,.14),(334,.106,-.163,.135)]:
 key(B,'location',f,(x+z*sin(a),-.54,z));key(B,'rotation_euler',f,(0,a,0))
for side in [-1,1]:
 for l,h,y,w,a in [(0,.039,0,0,mirror),(.039,.04,0,.001,dark),(.04,.047,.001,.005,rim)]:
  grid('Edge',1,2,lambda u,v:(side*(l+u*(h-l))*(1-v*.14),u*w+(1-u)*y,v*.63),a,B,False)
 for j in range(120):
  x=side*R(0,.035);z=R(0,.58)
  line([(x,-.00004,z,.05),(x+.0003,-.00004,z+.009),(x+.001,-.00004,z+R(.012,.06),.05)],R(.000012,.000085),rim if j%2 else dark,B)
line([(-.15,0,-.045,.35),(-.088,0,-.01), (0,0,0,1.4),(.088,0,-.01),(.15,0,-.045,.35)],.012,gold,B)
line([(0,0,0),(0,0,-.27)],.016,dark,B)
for j in range(8):oval((0,-.014,-.04-.024*j),(.034,.024,.014),steel,B)
# wyrm facing positive Y
D=obj('Wyrm');D.scale=(.73,)*3
for f,x,y,z in [(1,6,-11,2),(212,6,-11,2),(242,2.52,-9,.21),(266,1.32,-8,-.09),(299,1.1,-7.7,-.06),(335,.99,-7.24,.08)]:key(D,'location',f,(x,y,z))
scale=mat('Basalt',(.13,.092,.078),.24,.46,12)
horn=mat('Ivory',(.45,.28,.14),.12,.46,9)
amber=mat('Amber',(1,.34,.018),e=4)
oval((0,-.32,.1),(.89,1,.95),scale,D,44)
oval((0,-1.25,-1),(1.2,1.32,2),scale,D,36)
oval((0,.63,-.25),(.58,.85,.39),scale,D,42)
J=obj('Jaw',None,(0,.02,-.64),D)
oval((0,.65,-.13),(.55,.79,.19),scale,J,40)
for f,a in [(1,0),(286,0),(334,-.52)]:key(J,'rotation_euler',f,(a,0,0))
throat=mat('Furnace',(1,.092,.003),e=.01)
e=throat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
for f,v in [(1,0),(289,0),(310,2),(334,10)]:key(e,'default_value',f,v)
oval((0,.54,-.74),(.43,.24,.31),throat,D)
for side in [-1,1]:
 def pt(x,y,z,r=1):return (side*x,y,z,r)
 for i in range(6):
  z=.59-i*.192
  line([pt(.53,0,z,1.25),pt(.89,.01,z+.19),pt(1.34-i*.07,-.54,z+.41),pt(1.58-i*.07,-1.14,z+.96-i*.133,.02)],.182-i*.016,scale if i else horn,D)
 line([pt(.36,.03,.69),pt(.52,-.08,1.13,.77),pt(.7,-.77,1.52,.5),pt(.69,-1.07,1.99,.01)],.24,horn,D)
 for j in range(8):
  line([pt(.27+j*.049,.76-j*.075,.39+j*.048),pt(.36+j*.061,.75-j*.077,.51+j*.052,.74),pt(.55+j*.066,.5-j*.075,.73+j*.06,.01)],.113,scale,D)
 for x,y,z,r,a in [(.5,.53,.2,(.275,.14,.208),dark),(.5,.635,.194,(.17,.09,.106),amber),(.49,.722,.194,(.025,.014,.101),black),(.44,.723,.227,(.018,)*3,glint),(.28,1.342,-.29,(.149,.093,.083),black)]:
  oval(pt(x,y,z)[:3],r,a,D)
 line([pt(.19,.85,.18,.45),pt(.44,.74,.305),pt(.7,.57,.45),pt(1.07,.1,.76,.03)],.109,scale,D)
 for j in range(10):
  x=.052*j;y=1.38-.41*(j/10)**2
  line([pt(x,y,-.47),pt(x,y+.01,-.56,.74),pt(x,y-.04,-.66-(.14 if j==7 else 0),.02)],.038,horn,D)
  line([pt(x,y,-.06),pt(x,y,.086,.02)],.032,horn,J)
 for j in range(70):
  x=R(.02,.53);y=R(.46,1.33);z=-.25+.39*sqrt(max(0,1-(x/.58)**2-((y-.63)/.85)**2))
  oval((side*x,y,z),(.068,.095,.054),scale,D,8)
light('Lava',(-1,2,1.6),(1,.23,.04),430,D)
light('Moon',(2,.8,2.7),(.48,.69,1),510,D)
lava=light('Maw',(0,1.7,-.82),(1,.105,.006),0,D)
for f,v in [(1,0),(289,0),(334,125)]:key(lava.data,'energy',f,v)
# charred masonry
rock=mat('Ruins',(.08,.071,.061),0,.87,10)
for j in range(90):
 x=R(-2,2);z=R(-1,.74);y=R(1.4,3.8)
 if abs(x)<.57 or x<-.83:
  b.ops.mesh.primitive_cube_add(location=(x,y,z),rotation=(R(-.2,.2),R(-.2,.2),R(-.4,.4)))
  o=b.context.object;o.scale=(.29,.19,.126);o.data.materials.append(rock)
for x in [-.78,.74,1.08]:
 light('Pyre',(x,.72,-.16),(1,.13,.012),20)
 for j in range(14):
  X=x+R(-.096,.096);y=R(.85,1.25);z=R(-.42,-.19)
  line([(X,y,z),(X+.022,y,z+.08,.61),(X+R(.03,.065),y,z+R(.11,.38),.02)],R(.004,.021),fire)
for j in range(135):
 x=R(-.78,.64);y=R(-.3,1);z=R(-.6,.6);r=R(.00045,.0019)
 o=oval((0,0,0),(r,r,2*r),fire if j%4==0 else rim,None,6)
 key(o,'location',1,(x,y,z));key(o,'location',336,(x+R(.14,.72),y,z+R(.35,.8)*(1 if j%4==0 else -1)))
s.cycles.use_denoising=False
s.render.filepath='//frames/'
s.render.film_transparent=False
s.render.image_settings.compression=8;s.frame_set(270)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Oath.blend'),compress=True)
