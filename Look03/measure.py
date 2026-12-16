"""Measure visible lid gap at eye centre in HM08 local space, without rendering."""
import bpy as b
from pathlib import Path
import numpy as np
s=b.context.scene
s.frame_set(32)
obj=s.objects['HM08 • continuous']
def gaps():
 mesh=obj.evaluated_get(b.context.evaluated_depsgraph_get())
 widths=[]
 for sign in (-1,1):
  opening=[]
  for z in np.arange(-.009,.008,.00005):
   hit,pt,_,_=mesh.ray_cast((sign*.032,-.045,z),(0,1,0))
   if hit and pt.y>.021:opening.append(z)
  widths.append(round(float((max(opening)-min(opening))*1000),2))
 return widths
print('GAPS_MM',Path(b.data.filepath).name,gaps())
