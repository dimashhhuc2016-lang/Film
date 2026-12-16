"""Local launcher. Python 3.10+ stdlib, Blender 4.3.2. Never renders a sequence."""
import argparse, csv, json, os, platform, shutil, subprocess, sys
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent
LOCAL=ROOT/'local'
BASE=ROOT.parent/'Look03/Look03.blend'
FRAMES=(32,330)

def call(args):
    try:
        return subprocess.check_output(args,timeout=15,stderr=subprocess.DEVNULL,text=True,errors='replace').strip()
    except (OSError,subprocess.SubprocessError):
        return ''

def blender():
    choices=[os.getenv('BLENDER_BIN'),shutil.which('blender'),
             '/Applications/Blender.app/Contents/MacOS/Blender']
    for root in [Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Blender Foundation',Path('/opt')]:
        choices.extend(sorted(root.glob('*[Bb]lender*/*blender.exe'), reverse=True))
    for f in choices:
        if f and Path(f).is_file():return str(Path(f).resolve())
    raise SystemExit('Install Blender 4.3.2 or set BLENDER_BIN to its executable.')

def host():
    cpu=platform.processor()
    ram=None
    graphics=[]
    if sys.platform=='win32':
        def ps(command):return call(['powershell.exe','-NoProfile','-NonInteractive','-Command',command])
        cpu=ps('(Get-CimInstance Win32_Processor).Name') or cpu
        value=ps('(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory')
        if value.isdigit():ram=int(value)
        graphics=ps('(Get-CimInstance Win32_VideoController).Name').splitlines()
    else:
        try:ram=os.sysconf('SC_PAGE_SIZE')*os.sysconf('SC_PHYS_PAGES')
        except (ValueError,OSError):pass
        if sys.platform=='darwin':
            cpu=call(['sysctl','-n','machdep.cpu.brand_string'])
            graphics=call(['system_profiler','SPDisplaysDataType','-detailLevel','mini']).splitlines()
        elif Path('/proc/cpuinfo').exists():
            cpu=next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),cpu)
            graphics=[x for x in call(['lspci']).splitlines() if any(k in x for k in ('VGA','3D controller','Display controller'))]
    nv=call(['nvidia-smi','--query-gpu=name,memory.total,memory.free,driver_version','--format=csv,noheader,nounits'])
    vram=[]
    for row in csv.reader(nv.splitlines(),skipinitialspace=True):
        if len(row)==4 and row[1].isdigit() and row[2].isdigit():
            vram.append(dict(name=row[0],total_MiB=int(row[1]),free_MiB=int(row[2]),driver=row[3]))
    for p in Path('/sys/class/drm').glob('card[0-9]*/device/mem_info_vram_total'):
        try:
            total=int(p.read_text());used=int(p.with_name('mem_info_vram_used').read_text())
            vram.append(dict(name=p.parents[1].name,total_MiB=total//2**20,free_MiB=(total-used)//2**20))
        except (OSError,ValueError):pass
    return dict(os=platform.system(),cpu=cpu,threads=os.cpu_count(),graphics=graphics,
                ram_GiB=round(ram/2**30,2) if ram else None,vram=vram,
                disk_free_GiB=round(shutil.disk_usage(ROOT).free/2**30,2))

def budget(memory,seconds):
    # Conservative planning envelopes, not measured scene allocation.
    v=memory or 0
    return dict(max_samples=1024 if v>=20 and seconds<20 else 512 if v>=10 else 256,
                texture_pool_GiB=round(v*.35,2) if v else None,
                initial_triangle_target=20000000 if v>=20 else 8000000 if v>=10 else 3000000 if v else None,
                benchmark_seconds=seconds,available_memory_GiB=memory)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['prepare','audit','bench','proofs'])
    parser.add_argument('--scene',type=Path,default=ROOT/'Look04.blend')
    parser.add_argument('--backend',choices=['OPTIX','CUDA','HIP','METAL','ONEAPI'])
    parser.add_argument('--free-gib',type=float,help='Verified free VRAM on selected GPU (GiB)')
    args=parser.parse_args()
    exe=blender()
    out=LOCAL/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    out.mkdir(parents=True)
    print(out,flush=True)
    report={'stage':args.stage,'runs':[]}
    def save():
        (out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    def job(mode,device='CPU',frame=330,samples=16):
        tag=f'{mode}-{device}-{frame}'
        fn=out/(tag+'.json')
        source=BASE if mode=='prepare' else args.scene.resolve()
        if not source.is_file():raise SystemExit(f'Missing scene {source}')
        cmd=[exe,'--factory-startup','-b',str(source),'--python-exit-code','1','-P',str(ROOT/'worker.py'),'--',mode,device,str(frame),str(samples),str(fn)]
        print(tag,flush=True)
        with (out/(tag+'.log')).open('wb') as log:
            rc=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT).returncode
        data=json.loads(fn.read_text(encoding='utf8')) if not rc and fn.exists() else {'error':f'See {tag}.log','exit':rc}
        report['runs'].append(data);save()
        print(json.dumps(data,ensure_ascii=False),flush=True)
        return data
    if args.stage=='prepare':
        if 'error' in job('prepare'):raise SystemExit(1)
        return
    report['host']=host();save()
    info=job('audit')
    if 'error' in info:raise SystemExit(1)
    if args.stage=='audit':return
    cpu=job('bench')
    if 'error' in cpu:raise SystemExit('CPU benchmark failed')
    results=[]
    for backend in info['devices']:
        if args.backend and args.backend!=backend:continue
        test=job('bench',backend)
        if 'seconds' in test:results.append(test)
    if not results:
        raise SystemExit('No successful GPU test. CPU timing saved. No production render started.')
    best=min(results,key=lambda r:r['seconds'])
    report['selected']=best['backend']
    report['speedup']=cpu['seconds']/best['seconds']
    cards=report['host']['vram']
    mem=args.free_gib
    if mem is None and len(cards)==1 and (cards[0]['name']==best['device'] or (best['backend']=='HIP' and cards[0]['name'].startswith('card'))):
        mem=cards[0]['free_MiB']/1024
    report['budget']=budget(mem,best['seconds'])
    save()
    if args.stage!='proofs':return
    if not info.get('oidn_available'):raise SystemExit('Install official Blender with OpenImageDenoise before proofs')
    if shutil.disk_usage(out).free<6*2**30:raise SystemExit('Less than 6 GiB free; no proofs rendered.')
    for frame in FRAMES:
        result=job('proof',best['backend'],frame,report['budget']['max_samples'])
        if 'error' in result:raise SystemExit('Proof failed. Inspect its log.')
    report['mean_frame_seconds']=sum(r['seconds'] for r in report['runs'] if r.get('mode')=='proof')/len(FRAMES)
    save()

if __name__=='__main__':main()
