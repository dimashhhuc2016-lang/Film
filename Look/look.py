import os,sys,bpy as b
from pathlib import Path
sys.path.insert(0,os.getcwd())
from fit import *
s=b.context.scene;O=b.data.objects
H=O['Breath']
def collection(n):
 c=b.data.collections.new(n);s.collection.children.link(c);return c
def move(o,c):
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
replaced=collection('00 | Previs face • hidden')
replaced.hide_render=True;replaced.hide_viewport=True
for o in list(H.children):
 n=o.name.split('.')[0]
 if n in ['Skin','Eyelid','Lids'] or n=='Oxide' and (o.type=='MESH' or o.data.bevel_depth<.0006):move(o,replaced)
 if n=='Gaze':
  for child in list(o.children):move(child,replaced)
def material(n,c,r):
 m=b.data.materials.new(n);m.use_nodes=True;g=m.node_tree;h=g.nodes.get('Principled BSDF')
 h.inputs[0].default_value=(*c,1);h.inputs['Roughness'].default_value=r
 return m,g,h
def variation(g,h,sz,strength,depth,lo,hi):
 noise=g.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=sz;noise.inputs['Detail'].default_value=5
 tex=g.nodes.new('ShaderNodeTexCoord');g.links.new(tex.outputs['Object'],noise.inputs[0])
 bump=g.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=depth
 g.links.new(noise.outputs[0],bump.inputs['Height']);g.links.new(bump.outputs[0],h.inputs['Normal'])
 ramp=g.nodes.new('ShaderNodeValToRGB');A,B=ramp.color_ramp.elements;A.color=(*lo,1);B.color=(*hi,1);A.position=.3;B.position=.69
 g.links.new(noise.outputs[0],ramp.inputs[0]);return ramp.outputs[0]
skin,g,h=material('LD • dermis',(.37,.13,.07),.51)
h.inputs['Subsurface Weight'].default_value=.04;h.inputs['Subsurface Scale'].default_value=.001
g.links.new(variation(g,h,1470,.32,.00016,(.18,.047,.022),(.55,.265,.14)),h.inputs[0])
# Reduce exaggerated pore contrast for macro coverage.
ramp=next(n for n in g.nodes if n.type=='VALTORGB').color_ramp
bump=next(n for n in g.nodes if n.type=='BUMP')
for frame,amount,low,high in [(114,.14,(.195,.065,.037),(.34,.155,.091)),(192,.32,(.18,.047,.022),(.55,.265,.14))]:
 for stop,col in zip(ramp.elements,(low,high)):
  stop.color=(*col,1);stop.keyframe_insert('color',frame=frame)
 bump.inputs['Strength'].default_value=amount;bump.inputs['Strength'].keyframe_insert('default_value',frame=frame)
eye,g,h=material('LD • wet eye',(.2,.2,.2),.12)
h.inputs['Coat Weight'].default_value=.55;h.inputs['Coat Roughness'].default_value=.055
tex=g.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(str((src/'brown_eye.png').resolve()));tex.image.pack()
alpha=g.nodes.new('ShaderNodeMixShader');clear=g.nodes.new('ShaderNodeBsdfTransparent');g.links.new(tex.outputs['Alpha'],alpha.inputs[0]);g.links.new(clear.outputs[0],alpha.inputs[1]);g.links.new(h.outputs[0],alpha.inputs[2]);g.links.new(alpha.outputs[0],g.nodes.get('Material Output').inputs[0])
g.links.new(tex.outputs[0],h.inputs[0])
face=collection('01 | MakeHuman • CC0')
def part(n,p,uv,fs,m,parent):
 ids=sorted({i for q in fs for i,j in q});ix={i:k for k,i in enumerate(ids)}
 d=b.data.meshes.new(n);d.from_pydata(p[ids].tolist(),[],[[ix[i] for i,j in q] for q in fs]);d.update()
 layer=d.uv_layers.new();layer.data.foreach_set('uv',[z for q in fs for i,j in q for z in uv[j]])
 d.polygons.foreach_set('use_smooth',[True]*len(fs));d.materials.append(m)
 o=O.new(n,d);face.objects.link(o);o.parent=parent
 mod=o.modifiers.new('Surface','SUBSURF');mod.levels=1;mod.render_levels=2
 if n.startswith('HM08 • continuous'):
  from blink import transfer
  transfer(o,ids)
 return o
part('HM08 • continuous',head,t,[q for q in f if min(head[i,2] for i,j in q)>-.175],skin,H)
for sign,ctrl in [(-1,'Gaze'),(1,'Gaze.001')]:
 part('HM08 • eye',eyes-[sign*.032,.014,0],te,[q for q in fe if eyes[q[0][0],0]*sign>0],eye,O[ctrl])
for name in ['Blackened iron','Nickel','Honed']:
 g=b.data.materials[name].node_tree;h=g.nodes.get('Principled BSDF');blade=name=='Honed'
 h.inputs['Metallic'].default_value=1
 if not blade:h.inputs[0].default_value=(.42,.47,.52,1)
 out=variation(g,h,680 if blade else 420,.02 if blade else .29,.000009 if blade else .00019,((.012,)*3 if blade else (.21,)*3),((.055,)*3 if blade else (.53,)*3))
 g.links.new(out,h.inputs['Roughness'])
for o in s.objects:
 if o.type=='LIGHT' and o.name.startswith('Catch'):
  o.data.shadow_soft_size=.004;o.data.energy=.068;o.location.z=.004
 if o.type=='LIGHT' and o.name.startswith('Rim'):o.data.shadow_soft_size=.16
for idx,(name,parent) in enumerate([('Helmet','Breath'),('Armour','Breath'),('Dragon','Wyrm'),('Jaw','Jaw'),('Steel','Rise'),('Streets',None),('Atmosphere',None)],2):
 c=collection('%02d | %s • import'%(idx,name))
 o=O.new('IN.'+name,None);c.objects.link(o);o.empty_display_size=.035
 if parent:o.parent=O[parent]
s.cycles.samples=64;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055;s.cycles.adaptive_min_samples=12
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4
s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
s.view_settings.exposure=-.45
s.camera.data.dof.aperture_fstop=16
for old in list(b.data.scenes):
 if old!=s:b.data.scenes.remove(old)
for txt in list(b.data.texts):b.data.texts.remove(txt)
from groups import organize
organize()
b.data.texts.load(str(Path('attach.py').resolve()),internal=True)
s.render.filepath='//raw/';s.frame_set(32)
s.render.use_persistent_data=True
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Look.blend'),compress=True)
