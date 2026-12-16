"""Measure primary reflection at the actual iris centres, assuming a locally smooth surface."""
import bpy as b
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
blade=b.data.objects['Rise'];dragon=b.data.objects['Wyrm']
for f in (220,242,252,268,280,300,330):
 s.frame_set(f)
 deps=b.context.evaluated_depsgraph_get()
 c=s.camera.matrix_world.translation
 n=Vector((0,-1,0));p=blade.matrix_world.translation
 for side in (-1,1):
  d=dragon.matrix_world@Vector((side*.50,.69,.194))
  virtual=d-2*n*(d-p).dot(n)
  u=(virtual-c).normalized()
  k=(p-c).dot(n)/u.dot(n)
  hit=c+u*k
  v=u.reflect(n)
  ndc=world_to_camera_view(s,s.camera,hit)
  a=s.ray_cast(deps,c,u)
  r=s.ray_cast(deps,hit+v*.0001,v)
  print(f,side,'pixel',round(ndc.x*1280),round((1-ndc.y)*536),'incident',a[4].name if a[0] else '-', 'reflected',r[4].name if r[0] else '-', 'error',round((v-(d-hit).normalized()).length,7))
