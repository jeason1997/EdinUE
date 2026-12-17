"""分批构建几何。进程达到单批预算便释放，不简化模型。"""
from pathlib import Path
import json,os,subprocess,time
root=Path(os.environ['EDIN_ROOT'])
base=root/'Work/Full'
project=Path(os.environ.get('EDIN_PROJECT',root/'EdinUE.uproject'))
script=Path(__file__).resolve().with_name('ingest.py')
files=sorted((base/'Meshes').glob('M*.npz'))
def batch(lo,hi):
 if all((base/'Imported'/(p.stem+'.json')).is_file() and (project.parent/'Content/City/Geometry'/(p.stem+'.uasset')).exists() for p in files[lo:hi]):return
 while not (base/'Index.json').exists() and not (base/'FBX'/(files[hi-1].stem+'.fbx')).exists():
  if time.monotonic()-started>3600:raise TimeoutError('FBX')
  time.sleep(3)
 log=base/f'geo{lo}.log'
 print(lo,hi,flush=True)
 with log.open('wb') as handle:
  r=subprocess.run([os.environ['UE_CMD'],project,'-run=pythonscript','-script='+str(script),'-nullrhi','-unattended','-nosplash','-stdout','-NoSound','-NoShaderCompile'],env={**os.environ,'START':str(lo),'END':str(hi)},stdout=handle,stderr=subprocess.STDOUT)
 if r.returncode or 'FULL_OK' not in log.read_text(encoding='utf8',errors='replace'):raise RuntimeError(log)
lo=total=0
started=time.monotonic()
for i,p in enumerate(files):
 total+=p.stat().st_size
 if total>220000000 or i-lo>=349:
  batch(lo,i+1);lo=i+1;total=0
batch(lo,len(files))
print('GEOMETRY_DONE')
