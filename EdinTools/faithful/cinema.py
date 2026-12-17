"""离线逐一渲染全尺寸相机，校验后更新高清滑块。"""
import json,sys,os,subprocess,ctypes
from PIL import Image,ImageStat
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run as r
b=r.b
tag='Radius' if os.getenv('RADIUS_TEST')=='1' else 'Cinema'
base=r.base
cams=json.loads((base/'Cameras.json').read_text(encoding='utf8'))
def frame(k):return base/tag/(tag+k+'_0000.png')
def valid(k):
 p=frame(k)
 if not p.exists():return False
 try:
  with Image.open(p) as im, Image.open(r.refs(k)) as ref:
   return im.size==ref.size==(cams[k]['w'],cams[k]['h']) and ImageStat.Stat(im.convert('L')).stddev[0]>2
 except OSError:return False
def gallery():
 rows=[[k,tag,v['name'],v['w'],v['h'],r.refs(k).relative_to(r.root).as_posix(),frame(k).relative_to(r.root).as_posix()] for k,v in cams.items() if valid(k)]
 if rows:
  s=(r.here.parent/'Album.template').read_text(encoding='utf8')
  (r.root/('Compare'+tag+'.html')).write_text(s.replace('__ROWS__',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
def render(k):
 log=b.logs/(tag+k+'.log')
 args=[b.ue,r.project,'/Engine/Maps/Entry','-ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=False','-ini:Engine:[/Script/Engine.RendererSettings]:r.Lumen.Supported=False','-ini:Engine:[/Script/NNEDenoiser.NNEDenoiserSettings]:MaximumTileSizeOverride=768','-corelimit=3','-norhithread','-NoAsyncLoadingThread','-NoAsyncPostLoad','-NoAsyncStaticMeshCompilation','-NoAsyncTextureCompilation','-game','-RenderOffscreen','-dx12','-unattended','-nosound','-nosplash','-NoScreenMessages','-ResX=640','-ResY=480','-MoviePipelineConfig=/Game/Render'+tag+k+'.Render'+tag+k,'-stdout','-FullStdOutLogOutput']
 if tag=='Cinema':
  opts=['r.PathTracing.LightGridMaxCount 256','r.PathTracing.LightGridResolution 128','r.RayTracing.Culling 0','r.PathTracing.ApproximateCaustics 0','r.PathTracing.MaxBounces','r.PathTracing.MaxPathIntensity','r.PathTracing.SamplesPerPixel','r.PathTracing.Denoiser','r.PathTracing.VisibleLights','r.PathTracing.FilterWidth','r.PathTracing.EnableReferenceDOF','r.PathTracing.LightGridAxis 2','r.Streaming.FullyLoadUsedTextures 1','r.PathTracing.MISMode','r.PathTracing.EnableEmissive','r.PathTracing.MaxRaymarchSteps','r.RayTracing.Geometry.StaticMeshes','r.RayTracing.Geometry.InstancedStaticMeshes.Culling 0','r.TextureStreaming','r.ScreenPercentage','r.Streaming.MipBias']
  args.append('-ExecCmds='+','.join(opts))
 print(k,log,flush=True)
 with log.open('wb') as f:
  p=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT)
  stats=(ctypes.c_ulonglong*8)()
  stats[4]=2**63
  while p.poll() is None:
   try:p.wait(1)
   except subprocess.TimeoutExpired:
    stats=(ctypes.c_ulonglong*8)()
    stats[0]=64
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stats)) and stats[4]<1400*1024**2:
     p.terminate();p.wait();print('内存保护',flush=True);break
 msg=log.read_text(encoding='utf8',errors='replace')
 if 'Movie Pipeline completed' not in msg or 'Failed to compile Material' in msg or 'LogShaderCompilers: Error' in msg or not valid(k):
  if 'Movie Pipeline completed' not in msg and stats[4]<1400*1024**2:raise MemoryError(log)
  raise RuntimeError(log)
 gallery()
if __name__=='__main__':
 if 'setup' in sys.argv:
  if tag=='Cinema':
   r.blend('author_audit',r.here/'author_audit.py',marker='FULL_OK')
   r.python('coverage_grid')
  r.ue('offline')
  if tag=='Cinema':r.ue('offline_verify')
 if 'gallery' in sys.argv:gallery()
 for k in (list(cams) if 'all' in sys.argv else sys.argv[1:]):
  if k in cams and ('refresh' in sys.argv or not valid(k)):
   if frame(k).exists():
    import time
    frame(k).rename(frame(k).with_suffix('.'+str(time.time_ns())+'.png.bak'))
   import time
   for attempt in range(3):
    try:render(k);break
    except MemoryError:
     if attempt==2:raise
     time.sleep(20+attempt*20)
   time.sleep(6)
