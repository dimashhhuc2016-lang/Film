"""Non-rendering smoke test for the saved scene and map importer."""
from pathlib import Path
import bpy as b, sys, tempfile, json
from shutil import copyfile
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from library import create,PRESETS
s=b.context.scene
assert s.render.engine=='CYCLES' and s.cycles.device=='GPU'
assert s.render.use_motion_blur and s.camera.data.dof.use_dof
assert s.view_settings.view_transform=='AgX' and s.render.fps==24
assert (s.render.resolution_x,s.render.resolution_y)==(3840,1608)
assert s.render.image_settings.file_format=='OPEN_EXR_MULTILAYER'
assert s.cycles.use_denoising and s.view_layers[0].cycles.denoising_store_passes
with b.data.libraries.load(str(root/'Materials.blend'),assets_only=True) as (src,dst):
    assert set(src.materials)=={'Oath04 • '+k for k in PRESETS}
print('PASS: prepared scene and 9 material assets')
# Reuse one public CC0 fixture solely to test wiring, never save it.
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'Steel';p.mkdir()
    try:create(Path(d))
    except FileNotFoundError:pass
    else:raise AssertionError('Missing rights record accepted')
    (p/'rights.json').write_text(json.dumps(dict(author='MakeHuman',source='brown_eye.png',license='CC0',reviewed=True,free=True,adaptation=True,film=True)))
    for k in ['BaseColor','NormalGL','Anisotropy','Micro','SSS','Roughness','Metallic','Wear','Height']:
        copyfile(root.parent/'Look/assets/brown_eye.png',p/(k+'.png'))
    m=create(Path(d))[0];g=m.node_tree;h=g.nodes.get('Principled BSDF')
    for k in ['Base Color','Normal','Anisotropic','Subsurface Weight','Roughness','Metallic']:assert h.inputs[k].is_linked
    assert g.nodes.get('Material Output').inputs['Displacement'].is_linked
print('PASS: rights guard and map wiring')
