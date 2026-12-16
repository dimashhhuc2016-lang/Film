"""Launcher policy tests only. No Blender render and no real timing data."""
import json,sys,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
import run

class TestLocal(unittest.TestCase):
    def launch(self,devices,stage='proofs',failed=()):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            calls=[]
            def fake(cmd,**kwargs):
                mode,api,frame,samples,reply=cmd[-5:]
                calls.append((mode,api,int(frame)))
                result={'mode':mode,'backend':api,'devices':devices,'device':'fixture','oidn_available':True,'seconds':{'CPU':60,'CUDA':15,'OPTIX':8}[api]}
                if api in failed:return run.subprocess.CompletedProcess(cmd,1)
                Path(reply).write_text(json.dumps(result))
                return run.subprocess.CompletedProcess(cmd,0)
            with patch.object(run,'LOCAL',root),patch.object(run,'blender',return_value='mock'),patch.object(run,'host',return_value={'vram':[]}),patch.object(run.shutil,'disk_usage',return_value=type('Disk',(),{'free':20*2**30})),patch.object(run.subprocess,'run',side_effect=fake),patch.object(sys,'argv',['run.py',stage]):
                try:run.main()
                except SystemExit as exc:
                    if not str(exc).startswith('No successful GPU'):raise
            return calls
    def test_selected(self):
        self.assertEqual(self.launch(['CUDA','OPTIX'])[-2:],[('proof','OPTIX',32),('proof','OPTIX',330)])
    def test_failover(self):
        self.assertEqual(self.launch(['CUDA','OPTIX'],failed=['OPTIX'])[-1],('proof','CUDA',330))
    def test_cpu_only(self):
        self.assertEqual([x[0] for x in self.launch([])],['audit','bench'])
    def test_audit_no_render(self):
        self.assertEqual(len(self.launch(['CUDA'],'audit')),1)
    def test_bench_no_proof(self):
        self.assertNotIn('proof',[x[0] for x in self.launch(['CUDA'],'bench')])
    def test_quality(self):
        self.assertEqual([run.budget(m,15)['max_samples'] for m in (None,12,24)],[256,512,1024])

if __name__=='__main__':unittest.main()
