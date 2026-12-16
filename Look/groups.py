"""Group existing geometry without touching transforms, controller hierarchy or lights."""
import bpy as b
def organize():
 s=b.context.scene; buckets={}
 for o in list(s.collection.objects):
  if o.type not in ('MESH','CURVE'):continue
  p=o.parent.name if o.parent else ''
  group={'Wyrm':'Dragon','Rise':'Steel','Jaw':'Jaw'}.get(p)
  if p=='Breath':
   group='Helmet'
   if o.name.startswith(('Pauldron','Blackened iron')):group='Armour'
   if o.type=='CURVE' and abs(o.data.bevel_depth-.005)<1e-6:group='Armour'
  if not p:group='Streets' if o.name.startswith('Cube') else 'Atmosphere'
  if not group:continue
  if group not in buckets:
   c=b.data.collections.new('PV.'+group);s.collection.children.link(c);buckets[group]=c
  s.collection.objects.unlink(o);buckets[group].objects.link(o)
 for name,c in buckets.items():
  b.data.objects['IN.'+name]['source_collection']=c.name
  print(c.name,len(c.objects))
