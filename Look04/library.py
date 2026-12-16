"""Non-destructive Blender assets. No placeholder bitmaps, procedural noise or automatic rights assumptions."""
import bpy as b
from pathlib import Path
import json
# linear RGB / rough / metal / IOR / SSS weight / anisotropy
PRESETS={
 'Steel':((.39,.42,.46),.28,1,1.5,0,.4),
 'Skin':((.34,.126,.068),.49,0,1.4,.31,0),
 'Cornea':((1,1,1),.024,0,1.376,0,0),
 'Tear':((1,1,1),.035,0,1.333,0,0),
 'Scale':((.073,.046,.031),.42,0,1.49,.045,0),
 'Stone':((.137,.128,.116),.79,0,1.51,0,0),
 'Wool':((.059,.009,.008),.8,0,1.46,0,0),
 'Wood':((.064,.032,.016),.71,0,1.48,0,0),
 'Leather':((.048,.022,.012),.44,0,1.48,0,0)}
def create(root):
    assets=[]
    for name,(color,rough,metal,ior,sss,aniso) in PRESETS.items():
        m=b.data.materials.new('Oath04 • '+name)
        m.use_nodes=True;m.use_fake_user=True;m.asset_mark()
        g=m.node_tree;h=g.nodes.get('Principled BSDF');output=g.nodes.get('Material Output')
        h.location=(450,200);output.location=(850,200)
        def node(kind,x,y):
            n=g.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
        def put(k,value):
            h.inputs[k].default_value=value
        put('Base Color',(*color,1));put('Metallic',metal);put('Roughness',rough);put('IOR',ior)
        put('Subsurface Weight',sss);put('Subsurface Scale',.001)
        put('Anisotropic',aniso)
        if name in ('Cornea','Tear'):put('Transmission Weight',1)
        if name=='Wool':put('Sheen Weight',.37)
        if name=='Skin':put('Coat Weight',.085);put('Coat Roughness',.21)
        if name=='Scale':put('Coat Weight',.13)
        maps={};folder=root/name
        # The file is a human approval record, not an automatic license determination.
        if folder.is_dir():
            record=json.loads((folder/'rights.json').read_text(encoding='utf8'))
            if not all(record.get(k) for k in ('author','source','license')) or not all(record.get(k) is True for k in ('reviewed','free','adaptation','film')):
                raise ValueError(f'Unconfirmed rights for {name}')
            m['license']=record['license'];m['source']=record['source']
        for j,key in enumerate(('BaseColor','Roughness','Metallic','NormalGL','Height','Wear','Micro','SSS','Anisotropy')):
            candidates=[p for p in folder.glob(key+'.*') if p.suffix.lower() in ('.png','.exr','.tif','.tiff','.jpg')]
            if not candidates:continue
            if len(candidates)!=1:raise ValueError(f'Ambiguous map {name} {key}')
            img=b.data.images.load(str(candidates[0]))
            img.colorspace_settings.name='sRGB' if key=='BaseColor' else 'Non-Color'
            if not min(img.size):raise ValueError(img.name)
            tex=node('TexImage',-1200,650-j*310);tex.image=img;tex.label=key
            maps[key]=tex.outputs[0]
        for key,socket in [('BaseColor','Base Color'),('Roughness','Roughness'),('Metallic','Metallic'),('SSS','Subsurface Weight'),('Anisotropy','Anisotropic')]:
            if key in maps:g.links.new(maps[key],h.inputs[socket])
        if 'Wear' in maps:
            mix=node('MixRGB',-300,420);mix.label='Wear → roughness'
            g.links.new(maps['Wear'],mix.inputs[0]);mix.inputs[1].default_value=(rough,rough,rough,1)
            if 'Roughness' in maps:g.links.new(maps['Roughness'],mix.inputs[1])
            mix.inputs[2].default_value=(.62,.62,.62,1);g.links.new(mix.outputs[0],h.inputs['Roughness'])
        normal=None
        if 'NormalGL' in maps:
            n=node('NormalMap',-520,-270);g.links.new(maps['NormalGL'],n.inputs['Color']);normal=n.outputs[0]
        if 'Micro' in maps:
            n=node('Bump',-150,-550);n.inputs['Distance'].default_value=.00004;n.inputs['Strength'].default_value=.33
            g.links.new(maps['Micro'],n.inputs['Height'])
            if normal is not None:g.links.new(normal,n.inputs['Normal'])
            normal=n.outputs[0]
        if normal is not None:g.links.new(normal,h.inputs['Normal'])
        if 'Height' in maps:
            n=node('Displacement',40,-880);n.inputs['Scale'].default_value=record.get('height_scale_m',.001)
            n.inputs['Midlevel'].default_value=record.get('height_midlevel',.5)
            g.links.new(maps['Height'],n.inputs['Height']);g.links.new(n.outputs[0],output.inputs['Displacement'])
            if hasattr(m,'displacement_method'):m.displacement_method='BOTH'
        m['maps_loaded']=','.join(maps);assets.append(m)
    return assets
