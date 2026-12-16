"""Add optional playback of the exported cut alongside the editable camera scene."""
import bpy as b, os
s=b.context.scene
s.name='01 | Scope • Cycles'
s.frame_start=1;s.frame_end=334
s.render.filepath='//frames/'
s.frame_set(269)
marks=[(1,'Eyes'),(45,'Blink'),(73,'Dolly'),(145,'Rise'),(190,'First footfall'),(217,'Reflection'),(242,'First eye'),(269,'Recognition'),(289,'Jaw'),(316,'Resolve'),(334,'Cut')]
for f,n in marks:s.timeline_markers.new(n,frame=f)
for path in ('scene.py','reflection.py','sound.py','finish.py','README.md'):
 if os.path.isfile(path):
  txt=b.data.texts.new(path);txt.from_string(open(path).read())
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
   space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
   space.clip_start=.001
for m in b.data.materials:
 if m.use_nodes:
  h=m.node_tree.nodes.get('Principled BSDF')
  if h:m.diffuse_color=h.inputs[0].default_value
s2=b.data.scenes.new('02 | Playback • 720p')
s2.render.resolution_x=1280;s2.render.resolution_y=720;s2.render.resolution_percentage=100
s2.render.fps=24;s2.frame_end=360;s2.view_settings.view_transform='Standard'
ed=s2.sequence_editor_create()
path='//Last-Oath-720p.mp4'
ed.sequences.new_movie('Review',path,1,1)
ed.sequences.new_sound('Mix','//Furnace.wav',2,1)
for f,n in marks+[(335,'Black'),(340,'Title')]:s2.timeline_markers.new(n,frame=f)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Oath.blend'),compress=True)
