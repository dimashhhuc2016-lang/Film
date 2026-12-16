"""Offline inspection in a disposable, factory-startup Blender process. No scene save."""
from pathlib import Path
import bpy as b, sys, json
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
if len(argv)!=2 or argv[0]!='--rights-reviewed':
 raise SystemExit('Confirm download terms and permission, then use --rights-reviewed PATH')
path=Path(argv[1]).resolve(strict=True)
b.ops.wm.read_factory_settings(use_empty=True)
ext=path.suffix.lower()
opts={'filepath':str(path)}
if ext=='.blend':b.ops.wm.open_mainfile(**opts,load_ui=False,use_scripts=False)
elif ext in ('.glb','.gltf'):b.ops.import_scene.gltf(**opts)
elif ext=='.fbx':b.ops.import_scene.fbx(**opts)
elif ext=='.obj':b.ops.wm.obj_import(**opts)
else:raise ValueError('Expected .blend, .glb, .gltf, .fbx or .obj')
meshes=[o for o in b.context.scene.objects if o.type=='MESH']
assert meshes,'No meshes in active scene'
verts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
report={'file':path.name,'mesh_count':len(meshes),
 'vertex_count':sum(len(o.data.vertices) for o in meshes),
 'triangles':sum(len(p.vertices)-2 for o in meshes for p in o.data.polygons),
 'scene_size_BU':[round(max(v[i] for v in verts)-min(v[i] for v in verts),5) for i in range(3)],
 'without_uv':[o.name for o in meshes if not o.data.uv_layers],
 'rigs':{a.name:[k.name for k in a.bones] for a in b.data.armatures},
 'bound_meshes':[o.name for o in meshes if o.find_armature()],
 'shape_keys':{o.name:list(o.data.shape_keys.key_blocks.keys()) for o in meshes if o.data.shape_keys},
 'images':{i.name:{'size':list(i.size),'packed':bool(i.packed_file),'color_space':i.colorspace_settings.name} for i in b.data.images if i.type=='IMAGE'}}
print('INVENTORY',json.dumps(report,ensure_ascii=False))
