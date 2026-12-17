"""原尺寸三组对照，逐镜头校验，保留原始电影队列。"""
import os,sys,subprocess,time,ctypes,json
from pathlib import Path
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import cinema as c,three
from PIL import Image,ImageStat
r=c.r
def run(t,k):
 path=c.base/t/(t+k+'_0000.png')
 log=c.b.logs/(t+k+'.log')
 if path.exists():return
 if t=='Lumen' and not (r.project.parent/'Content'/('RenderLumen'+k+'.uasset')).exists():
  os.environ['ZONE_KEYS']=k
  r.ue('lumen_jobs')
 args=[c.b.ue,r.project,'/Engine/Maps/Entry','-ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=False','-corelimit=3','-norhithread','-NoAsyncLoadingThread','-NoAsyncPostLoad','-NoAsyncStaticMeshCompilation','-NoAsyncTextureCompilation','-game','-RenderOffscreen','-dx12','-unattended','-nosound','-nosplash','-NoScreenMessages','-ResX=640','-ResY=480','-MoviePipelineConfig=/Game/Render'+t+k+'.Render'+t+k,'-stdout','-FullStdOutLogOutput']
 if t=='Lumen':
  args+=['-ini:Engine:[SystemSettings]:r.DistanceFields.SupportEvenIfHardwareRayTracingSupported=0','-ExecCmds=r.DynamicGlobalIlluminationMethod 1,r.ReflectionMethod 1,r.Lumen.HardwareRayTracing 1,r.Lumen.HardwareRayTracing.LightingMode 2,r.RayTracing,r.RayTracing.Shadows,r.Shadow.Denoiser,r.RayTracing.Shadows.SamplesPerPixel,r.Lumen.Reflections.HardwareRayTracing,r.Lumen.ScreenProbeGather.HardwareRayTracing,r.Lumen.DiffuseIndirect.Allow,r.Lumen.Reflections.Allow,r.ScreenPercentage 100,r.Streaming.FullyLoadUsedTextures 1']
 else:
  return c.render(k)
 if t=='Lumen' and k=='01':args[-1]+=',r.RayTracing.Shadows.MaxBatchSize 1,r.Shadow.Denoiser.MaxBatchSize 1'
 print(t,k,flush=True)
 with log.open('wb') as f:
  p=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT)
  while p.poll() is None:
   a=(ctypes.c_ulonglong*8)();a[0]=64
   if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(a)) and a[4]<1400*1024**2:
    p.terminate();p.wait();raise MemoryError(log)
   time.sleep(.5)
 msg=log.read_text(encoding='utf8',errors='replace')
 assert 'Movie Pipeline completed' in msg and 'Failed to compile Material' not in msg and 'LogShaderCompilers: Error' not in msg
 assert 'r.Lumen.HardwareRayTracing = "1"' in msg and 'r.Shadow.Denoiser = "2"' in msg
 with Image.open(path) as im:
  assert im.size==(c.cams[k]['w'],c.cams[k]['h']) and ImageStat.Stat(im.convert('L')).stddev[0]>2
if __name__=='__main__':
 for k in sys.argv[2:] or c.cams:
  try:run(sys.argv[1],k)
  except (SystemExit,Exception) as e:print('FAILED',k,repr(e),flush=True)
  three.build()
  time.sleep(4)
