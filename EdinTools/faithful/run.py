"""原始材质转换、关卡生成、离线全尺寸路径追踪入口。"""
import os,sys,subprocess,json,argparse
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import rebuild as b
root=b.root
# 本机精简检出可复用完整数据目录，UE 工程始终使用主目录入口。
os.environ['EDIN_PROJECT']=str(b.project)
if not (root/'tools/build.py').exists() and (root/'Work/Verify/tools/build.py').is_file():
 root=b.root=root/'Work/Verify'
 b.blend=root/'Waverley Bridge - Prints.blend'
 os.environ['EDIN_ROOT']=root.as_posix()
 os.chdir(root)
base=root/'Work/Full'
base.mkdir(exist_ok=True,parents=True)
project=Path(os.environ.get('EDIN_PROJECT',root/'EdinUE.uproject'))
os.environ['UE_CMD']=b.ue
for key in ['FAMILIES','TRIAL','LIMIT','REVIEW']:os.environ.pop(key,None)
def python(name):
 b.run('full_'+name,sys.executable,here/(name+'.py'))
def blend(name,path,source=True,marker=None):
 b.run('full_'+name,b.blender,'-b','--factory-startup','--disable-autoexec',*([b.blend] if source else []),'--python-exit-code','5','-P',path,marker=marker)
def ue(name):
 b.run('full_'+name,b.ue,project,'-run=pythonscript','-script='+str(here/(name+'.py')),'-nullrhi','-unattended','-nosplash','-stdout','-NoSound','-NoShaderCompile',marker='FULL_OK')
def setup():
 b.prepare()
 python('initialize')
 blend('extract',here/'extract.py',marker='COMPLETE')
 blend('pack',here/'pack.py',False,'PACK_DONE')
 blend('sky',b.steps/'sky.py')
 (root/'Work/World').mkdir(exist_ok=True)
 b.run('full_cloud',sys.executable,here.parent/'album_cloud.py')
def materials():
 python('translate')
 ue('materials')
 ue('dome')
def assemble():
 python('audit')
 ue('assemble')
 ue('verify')
 ue('jobs')
 ini=project.parent/'Config/DefaultEngine.ini'
 ini.write_text(ini.read_text(encoding='utf8').replace('/Engine/Maps/Entry','/Game/FullView'),encoding='utf8')
def refs(k):
 a=root/'Images/Album'/('Cycles'+k+'.png')
 if k=='01' and not a.exists():a=root/'Images/CyclesNative.png'
 return a
def gallery():
 rows=[]
 for k,v in json.loads((base/'Cameras.json').read_text(encoding='utf8')).items():
  frames=sorted((base/'Renders').glob('Full'+'Proof'+k+'_*.png'))
  if frames and refs(k).exists():
   rows.append([k,'低清验收',v['name'],v['w'],v['h'],refs(k).relative_to(root).as_posix(),frames[0].relative_to(root).as_posix(),round(v['w']/4),round(v['h']/4)])
 if rows:
  tmpl=(here.parent/'Album.template').read_text(encoding='utf8')
  tmpl=tmpl.replace("row[3]+' × '+row[4]","'Blender '+row[3]+' × '+row[4]+'  /  UE '+row[7]+' × '+row[8]")
  (root/'CompareFull.html').write_text(tmpl.replace('__ROWS__',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
def render(key):
 # 根据本机两次完整加载失败时的消耗预留余量，不替用户修改系统设置。
 if os.name=='nt':
  import ctypes
  status=(ctypes.c_ulonglong*8)()
  status[0]=ctypes.sizeof(status)
  if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
   free=status[4]/2**30
   if free<float(os.getenv('EDIN_MIN_FREE_GB','24')):
    raise SystemExit(f'当前可提交内存余量 {free:.1f} GiB，低于完整场景预估安全余量。保留画质并暂停渲染。')

 prefix='Full'
 name=prefix+'Cut'+key
 cfg=prefix+'Proof'+key
 label=prefix.lower()+'_frame'+key
 old=list((base/'Renders').glob(cfg+'_*.png'))
 times={p:p.stat().st_mtime_ns for p in old}
 b.run(label,b.ue,project,'/Engine/Maps/Entry','-ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=False','-ini:Engine:[/Script/Engine.RendererSettings]:r.Lumen.Supported=False','-corelimit=3','-norhithread','-NoAsyncLoadingThread','-NoAsyncPostLoad','-NoAsyncStaticMeshCompilation','-NoAsyncTextureCompilation','-game','-RenderOffscreen','-dx12','-unattended','-nosound','-nosplash','-NoScreenMessages','-ResX=640','-ResY=480','-MoviePipelineConfig=/Game/RenderFull'+key+'.RenderFull'+key,'-stdout','-FullStdOutLogOutput',marker='Movie Pipeline completed')
 log=(b.logs/(label+'.log')).read_text(encoding='utf8',errors='replace')
 if 'Failed to compile Material' in log or 'LogShaderCompilers: Error' in log:raise RuntimeError(label+' 材质编译报错')
 from PIL import Image,ImageStat
 frames=list((base/'Renders').glob(cfg+'_*.png'))
 if not frames or frames[0].stat().st_mtime_ns==times.get(frames[0]):raise FileNotFoundError(cfg)
 with Image.open(frames[0]) as im:
  if ImageStat.Stat(im.convert('L')).stddev[0]<2:raise RuntimeError(label+' 输出接近纯色')
 gallery()
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('stage',choices=['zones','build','setup','verify','geometry','materials','assemble','render','proof','gallery','references','all'])
 ap.add_argument('views',nargs='*',choices=None)
 args=ap.parse_args()
 keys=args.views or ['13','14','01']
 if keys==['all']:keys=[f'{i:02}' for i in range(1,15)]
 assert all(k in [f'{i:02}' for i in range(1,15)] for k in keys)
 def do(s):return args.stage in ('all','build',s)
 if args.stage=='zones':
  python('zone_select')
  for k in (keys if args.views else [f'{i:02}' for i in range(1,15)]):
   os.environ['ZONE_KEYS']=k
   ue('zones')
 if do('setup'):setup()
 if do('geometry'):python('batches')
 if do('materials'):materials()
 if do('assemble'):assemble()
 if args.stage=='verify':ue('verify')
 if args.stage in ('references','render','all'):
  missing=[k for k in keys if not refs(k).exists()]
  if missing:
   os.environ['EDIN_VIEWS']=' '.join(missing)
   blend('references',here.parent/'album_cycles.py')
 if args.stage in ('render','all'):
  subprocess.run([sys.executable,here/'cinema.py','setup','refresh',*keys],check=True)
 if args.stage=='proof':
  for key in keys:render(key)
 if args.stage=='references':gallery()
 if args.stage=='gallery':subprocess.run([sys.executable,here/'cinema.py','gallery'],check=True)
