"""Blender background worker. A render invocation is always a single still."""
import bpy as b, sys, json, time, os
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
mode,backend,frame,samples,reply=sys.argv[sys.argv.index('--')+1:]
frame=int(frame);samples=int(samples);reply=Path(reply)
if frame not in (32,330) or mode not in ('prepare','audit','bench','proof','validate'):raise ValueError('Unsupported request')
s=b.context.scene;cy=s.cycles;r=s.render;vl=s.view_layers[0]
result=dict(blender=b.app.version_string,mode=mode,backend=backend,frame=frame)
def production():
    r.engine='CYCLES';r.resolution_percentage=100;r.resolution_x=3840;r.resolution_y=1608;r.fps=24
    r.use_motion_blur=True;r.motion_blur_shutter=.35
    s.camera.data.dof.use_dof=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    cy.samples=samples;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.008;cy.adaptive_min_samples=48
    cy.max_bounces=12;cy.diffuse_bounces=4;cy.glossy_bounces=5;cy.transmission_bounces=8;cy.volume_bounces=2
    cy.use_denoising=True
    try:cy.denoiser='OPENIMAGEDENOISE'
    except TypeError:
        if mode=='proof':raise RuntimeError('Install an official Blender build with OpenImageDenoise')
    cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cy.denoising_prefilter='ACCURATE';cy.denoising_use_gpu=False
    vl.cycles.use_denoising=True;vl.cycles.denoising_store_passes=True
    for p in ('combined','z','normal','diffuse_direct','diffuse_indirect','diffuse_color','glossy_direct','glossy_indirect','glossy_color','transmission_direct','transmission_indirect','emit','environment','cryptomatte_object','cryptomatte_material'):
        setattr(vl,'use_pass_'+p,True)
    vl.cycles.use_pass_volume_direct=True;vl.cycles.use_pass_volume_indirect=True
    cfg=r.image_settings;cfg.file_format='OPEN_EXR_MULTILAYER';cfg.color_depth='32';cfg.exr_codec='ZIP'
    r.use_file_extension=True;r.use_persistent_data=False
    r.filepath='//local/proofs/'
def devices():
    p=b.context.preferences.addons['cycles'].preferences
    p.refresh_devices()
    choices={}
    for dev in p.devices:
        if dev.type in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
            choices.setdefault(dev.type,[]).append(dev.name)
    return p,choices
def select():
    if backend=='CPU':
        cy.device='CPU';result['device']='CPU';return
    p,choices=devices()
    if backend not in choices:raise RuntimeError('No matching GPU')
    p.compute_device_type=backend
    chosen=next(x for x in p.devices if x.type==backend)
    chosen_id=chosen.id
    for dev in p.devices:dev.use=(dev.id==chosen_id and dev.type==backend)
    if not p.has_active_device():raise RuntimeError('Cycles GPU not enabled')
    cy.device='GPU';result['device']=chosen.name
    result['oidn_gpu_capability']=bool(p.has_oidn_gpu_devices())
    result['optix_denoiser_capability']=bool(p.has_optixdenoiser_gpu_devices())
    cy.denoising_use_gpu=result['oidn_gpu_capability']
def check():
    assert s.camera and s.camera.name=='Dolly' and r.engine=='CYCLES'
    assert s.frame_start==1 and s.frame_end==334 and r.fps==24
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(3840,1608,100)
    assert r.use_motion_blur and s.camera.data.dof.use_dof and cy.use_denoising
    assert r.image_settings.file_format=='OPEN_EXR_MULTILAYER'
    assert vl.use_pass_glossy_indirect and vl.cycles.denoising_store_passes
    assert not any('References/' in i.filepath.replace(chr(92),'/') for i in b.data.images)
    assert all(b.data.objects.get('IN.'+i) for i in ('Helmet','Armour','Dragon','Jaw','Steel','Streets'))
    b.ops.file.report_missing_files()
    result['materials']=[m.name for m in b.data.materials if m.name.startswith('Oath04')]
    result['samples']=cy.samples
    result['render_size']=[r.resolution_x,r.resolution_y]
if mode=='prepare':
    from library import create
    # Deliver only templates without third-party data. A local rebuild stays private.
    samples=512;production();cy.device='GPU'
    delivery=root/'Delivery'/'Maps'
    local=delivery.exists() or (root/'Look04.blend').exists()
    dest=reply.parent if local else root
    materials=create(delivery)
    s.frame_set(32);check()
    b.data.libraries.write(str(dest/'Materials.blend'),set(materials),fake_user=True,compress=True)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(dest/'Look04.blend'),compress=True,relative_remap=True)
    result['destination']=str(dest)
elif mode=='validate':
    check()
elif mode=='audit':
    check()
    prefs,result['devices']=devices()
    result['denoise_by_backend']={}
    for api in result['devices']:
        prefs.compute_device_type=api
        for dev in prefs.devices:dev.use=(dev.type==api)
        result['denoise_by_backend'][api]=dict(oidn=prefs.has_oidn_gpu_devices(),optix=prefs.has_optixdenoiser_gpu_devices())
    try:
        cy.denoiser='OPENIMAGEDENOISE'
        result['oidn_available']=True
    except TypeError:result['oidn_available']=False
    result['mesh_instances']=sum(o.type=='MESH' for o in s.objects)
    result['base_triangles']=sum(len(p.vertices)-2 for o in s.objects if o.type=='MESH' for p in o.data.polygons)
else:
    if mode=='proof' and (backend=='CPU' or samples not in (256,512,1024)):raise ValueError('Invalid proof configuration')
    production();select();s.frame_set(frame)
    if mode=='bench':
        if samples!=16 or frame!=330:raise ValueError('Invalid benchmark')
        r.resolution_x=960;r.resolution_y=402;cy.use_adaptive_sampling=False
        cy.use_denoising=False;vl.cycles.use_denoising=False
        r.image_settings.file_format='PNG';r.image_settings.color_depth='8'
    else:check()
    stem=reply.with_suffix('')
    target=stem.with_suffix('.png' if mode=='bench' else '.exr')
    r.filepath=str(target)
    result.update(samples=samples,size=[r.resolution_x,r.resolution_y],gpu_denoise_requested=bool(cy.use_denoising and cy.denoising_use_gpu))
    t=time.perf_counter()
    status=b.ops.render.render(write_still=True)
    result['seconds']=round(time.perf_counter()-t,3)
    if 'FINISHED' not in status or not target.exists() or target.stat().st_size<1024:raise RuntimeError('No valid still')
    if mode=='proof':
        if target.open('rb').read(4)!=bytes.fromhex('762f3101'):raise RuntimeError('Invalid EXR header')
        r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
        preview=stem.with_suffix('.png')
        b.data.images['Render Result'].save_render(str(preview),scene=s)
        if not preview.is_file():raise RuntimeError('Missing preview')
reply.write_text(json.dumps(result,indent=2),encoding='utf8')
