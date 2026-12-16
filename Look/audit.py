import bpy as b, sys, json
from pathlib import Path
from mathutils import Vector
s=b.context.scene
baseline=json.loads(Path(sys.argv[-1]).read_text())
for f in (32,114,192,269,330):
 s.frame_set(f)
 a=[[list(row) for row in b.data.objects[n].matrix_world] for n in ('Dolly','Rise','Breath','Wyrm','Jaw','Gaze','Gaze.001')]
 a+=[s.camera.data.lens,s.camera.data.dof.focus_distance,s.camera.data.dof.aperture_fstop,s.render.fps]
 assert a==baseline[str(f)]
 print('MATCH',f)
 if f not in (269,330):continue
 p=b.data.objects['Rise'].matrix_world.translation;c=s.camera.matrix_world.translation;n=Vector((0,-1,0))
 for sign in (-1,1):
  d=b.data.objects['Wyrm'].matrix_world@Vector((sign*.50,.69,.194))
  u=(d-2*n*(d-p).dot(n)-c).normalized()
  dg=b.context.evaluated_depsgraph_get()
  hit=s.ray_cast(dg,c,u);assert hit[4].name.startswith('Edge')
  ray=u.reflect(hit[2]);second=s.ray_cast(dg,hit[1]+ray*.0001,ray)
  print('Ray',f,sign,hit[4].name,second[4].name)
  assert second[4].name.startswith('Pupil')
b.ops.file.report_missing_files()
