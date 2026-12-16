"""Read-only checks on the two approved frames and the off-camera geometry."""
import bpy as b, json, os, hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene;O=b.data.objects
base=json.loads(Path('../Look/baseline.json').read_text())
assert s.render.engine=='CYCLES' and s.render.fps==24 and s.frame_end==334
assert all('References' not in im.filepath for im in b.data.images)
assert not any(n.type in {'TEX_IMAGE','TEX_ENVIRONMENT'} for n in b.data.materials['Honed'].node_tree.nodes)
for i in ('Helmet','Armour','Dragon','Jaw','Steel','Streets'):
 a=O['IN.'+i];assert len(a.children)>0 and all(o.parent==a for o in b.data.collections['PV.'+i].objects)
 print(i,len(a.children))
for f in (32,330):
 s.frame_set(f)
 assert [list(r) for r in s.camera.matrix_world]==base[str(f)][0]
 assert s.camera.data.dof.focus_distance==base[str(f)][-3]
 print(f,'lens',s.camera.data.lens,'aperture',s.camera.data.dof.aperture_fstop,'focus',s.camera.data.dof.focus_distance)
 assert not any(not dr.driver.is_valid for o in s.objects if o.animation_data for dr in o.animation_data.drivers)
dg=b.context.evaluated_depsgraph_get();c=s.camera.matrix_world.translation
for name in ('Pupil.002','Pupil.004'):
 obj=O[name];d=obj.matrix_world@(sum((v.co for v in obj.data.vertices),Vector())/len(obj.data.vertices))
 assert world_to_camera_view(s,s.camera,d).z<0
 n=Vector((0,-1,0));p=O['Rise'].matrix_world.translation
 u=(d-2*n*(d-p).dot(n)-c).normalized()
 hit=s.ray_cast(dg,c,u);point=hit[1];ray=u.reflect(hit[2])
 q=s.ray_cast(dg,point+ray*.0001,ray)
 screen=world_to_camera_view(s,s.camera,point)
 print(name,hit[4].name,q[4].name if q[4] else 'miss',round(screen.x*1280),round((1-screen.y)*536))
 assert 0<screen.x<1 and 0<screen.y<1
 assert hit[4].name.startswith('Edge') and q[4]==obj
print('Image sources',[(i.name,bool(i.packed_file)) for i in b.data.images if i.type=='IMAGE'])
b.ops.file.report_missing_files()
