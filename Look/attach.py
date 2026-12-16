"""Blender text editor: select imported roots already positioned, make IN.* active, Run Script."""
import bpy as b
ctx=b.context;anchor=ctx.view_layer.objects.active
if not anchor or not anchor.name.startswith('IN.') or 'source_collection' not in anchor:
 raise ValueError('Select the import anchor last')
selected=set(ctx.selected_objects)-{anchor}
roots=[o for o in selected if o.parent is None]
if not roots:
 raise ValueError('Select top level imported objects')
protected={'Rise','Wyrm','Jaw','Breath','Dolly','Gaze','Gaze.001'}
for o in roots:
 if o.name in protected or o.name.startswith('IN.') or o.type in {'CAMERA','LIGHT'} or any(c.name.startswith('PV.') for c in o.users_collection):
  raise ValueError(o.name)
for o in roots:
 mat=o.matrix_world.copy();o.parent=anchor;o.matrix_parent_inverse=anchor.matrix_world.inverted();o.matrix_world=mat
source=b.data.collections[anchor['source_collection']]
source.hide_render=True;source.hide_viewport=True
