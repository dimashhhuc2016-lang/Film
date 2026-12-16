# Reuse original timing and MakeHuman orbital weights for the closed phase.
import bpy as b,json,math
from pathlib import Path
import numpy as np
def transfer(mesh,ids):
 weights=json.loads(Path('assets/lids.json').read_text())
 mesh.shape_key_add(name='Basis')
 key=mesh.shape_key_add(name='LD Blink')
 index={v:i for i,v in enumerate(ids)}
 for bone,values in weights.items():
  group=mesh.vertex_groups.new(name=bone)
  for vid,w in values:
   if vid not in index:continue
   j=index[vid];group.add([j],w,'REPLACE')
   point=key.data[j];x,y,z=point.co
   angle=w*(.58 if '03.' in bone else -.205)
   c,s=math.cos(angle),math.sin(angle)
   point.co=(x,.014+(y-.014)*c-z*s,(y-.014)*s+z*c)
 source=b.data.objects['Eyelid'].data.shape_keys
 fc=key.driver_add('value');v=fc.driver.variables.new();v.name='lid';v.type='SINGLE_PROP'
 target=v.targets[0];target.id_type='KEY';target.id=source;target.data_path='key_blocks["Blink"].value'
 fc.driver.expression='max(0,(lid-0.36)/0.64)'
