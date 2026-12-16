import bpy as b,json,sys
s=b.context.scene
res={}
for f in (32,114,192,269,330):
 s.frame_set(f)
 res[f]=[[list(row) for row in b.data.objects[n].matrix_world] for n in ('Dolly','Rise','Breath','Wyrm','Jaw','Gaze','Gaze.001')]
 res[f]+= [s.camera.data.lens,s.camera.data.dof.focus_distance,s.camera.data.dof.aperture_fstop,s.render.fps]
path=sys.argv[-1]
json.dump(res,open(path,'w'),indent=1)
