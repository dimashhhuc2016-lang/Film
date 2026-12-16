"""Read-only validation. Run inside Blender after opening Look02.blend."""
import bpy as b, sys, json, hashlib, os
from pathlib import Path
from mathutils import Vector
s=b.context.scene
objects=('Dolly','Rise','Breath','Wyrm','Jaw','Gaze','Gaze.001')
def animation(scene):
 out={}
 for name in objects:
  o=scene.objects[name]
  for owner,label in [(o,name),(o.data,name+' data')]:
   ad=getattr(owner,'animation_data',None)
   if not ad or not ad.action:continue
   out[label]=[(fc.data_path,fc.array_index,fc.extrapolation,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in fc.keyframe_points]) for fc in ad.action.fcurves]
 return out
assert not any('references' in str(im.filepath).lower() for im in b.data.images)
print('Image sources',[(i.name,bool(i.packed_file)) for i in b.data.images if i.type=='IMAGE'])
assert not any(dr.driver.is_valid==False for obj in s.objects if obj.animation_data for dr in obj.animation_data.drivers)
source=Path('../Look/Look.blend')
settings=(s.frame_start,s.frame_end,s.render.fps,s.camera.data.lens)
before=animation(s)
with b.data.libraries.load(str(source.resolve()),link=True) as (src,dst):
 dst.scenes=[src.scenes[0]]
old=dst.scenes[0]
assert animation(old)==before and settings==(old.frame_start,old.frame_end,old.render.fps,old.camera.data.lens)
print('Original action channels and Bezier handles match:',sorted(before))
print('Timeline:',settings)
