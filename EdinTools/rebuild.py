"""Build Waverley Bridge from a full clone. Run with Python 3.12."""
from pathlib import Path
import argparse, os, sys, subprocess, shutil, json

root = Path(__file__).resolve().parents[1]
os.chdir(root)
os.environ.update(EDIN_ROOT=root.as_posix(), PYTHONUTF8='1')
logs = root/'Work'/'Logs'
for d in (logs,root/'Work/Tests',root/'Images'):
    d.mkdir(parents=True,exist_ok=True)

def tool(variable, name, fallback):
    path = Path(os.environ.get(variable) or shutil.which(name) or fallback)
    if not path.is_file():
        raise SystemExit(f'Set {variable} to the full path of {name}.')
    return str(path.resolve())

blender=tool('BLENDER','blender.exe',Path(os.environ.get('LOCALAPPDATA',''))/'Programs/Blender Foundation/Blender 5.2/blender.exe')
os.environ['BLENDER']=blender
ue=tool('UE_CMD','UnrealEditor-Cmd.exe',Path(os.environ.get('ProgramFiles',''))/'Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe')
project=root/'EdinUE.uproject'
# UE inserts a machine-specific AndroidFileServer token on first launch.
ini=root/'Config/DefaultEngine.ini'
if not ini.exists():
    shutil.copyfile(root/'EdinTools/DefaultEngine.ini.template',ini)
blend=root/'Waverley Bridge - Prints.blend'
steps=root/'EdinTools/steps'

def run(label,*args,marker=None):
    log=logs/(label+'.log')
    print(label,log,flush=True)
    with log.open('wb') as f:
        rc=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT).returncode
    data=log.read_text(encoding='utf8',errors='replace')
    if rc or (marker and marker not in data) or 'LogPython: Error:' in data:
        print(data[-1500:])
        raise SystemExit(f'{label} failed. See {log}')

def prepare():
    if not (root/'tools/build.py').exists():
        raise SystemExit('Run from a full checkout, not the sparse development tree.')
    if sys.version_info[:2]!=(3,12):
        raise SystemExit('Use CPython 3.12')
    manifest=json.loads(Path('manifests/materials.json').read_text(encoding='utf8'))
    for a in manifest['assets']:
        for f in a['files']:
            d=(root/f['path']).parent
            if not d.resolve().is_relative_to(root/'materials'):raise ValueError(d)
            d.mkdir(parents=True,exist_ok=True)
    for attempt in range(3):
        try:
            run('fetch',sys.executable,'tools/assets.py','fetch')
            break
        except SystemExit:
            if attempt==2:raise
    run('verify',sys.executable,'tools/assets.py','check')
    if not blend.exists():
        run('prepare',sys.executable,'tools/build.py','prepare')
        run('prints',sys.executable,'tools/build.py','prints')
    if not blend.is_file():raise FileNotFoundError(blend)

def blender_step(name,source=True):
    opts=[blend] if source else []
    if source and name!='native':opts.extend(['--python-exit-code','5','-P',steps/'export_setup.py'])
    run(name,blender,'-b','--factory-startup','--disable-autoexec',*opts,'--python-exit-code','5','-P',steps/(name+'.py'))

def export():
    if any(Path(p).exists() for p in ('mesh','focus','detail','fixed','glass')):
        raise SystemExit('Export folders already exist. Use a clean clone or resume at the UE stage.')
    for name in ('export_scene','overrides','light','sky','atlas','albedo','focus','detail','fixpaint','glazing'):
        blender_step(name,name not in ('focus','detail','fixpaint','glazing'))
    for folder,count in [('mesh',135),('focus',23),('detail',23),('fixed',6),('glass',1)]:
        actual=len(list(Path(folder).glob('*.fbx')))
        if actual!=count:raise SystemExit(f'{folder}: expected {count}, got {actual}')

groups=['import_detail correct','build','adjust enhance','fleet weather relight','vehicles skydome low','shower aa headlights','path1080 pt_audit']
def assemble(start=0):
    if start==0 and Path('Content/BridgeView.umap').exists():
        raise SystemExit('Existing map protected. Rebuild in a fresh clone.')
    for i,names in enumerate(groups):
        if i<start:continue
        os.environ['EDIN_STEPS']=names
        run('ue'+str(i),ue,project,'-run=pythonscript','-script='+str(root/'EdinTools/ue_group.py'),'-nullrhi','-unattended','-nosplash','-stdout',marker='EDIN_GROUP_COMPLETE')
    for asset in ['BridgeView.umap','View01.uasset','PathNative.uasset','Proof.uasset','LumenProof.uasset']:
        if not (root/'Content'/asset).exists():raise FileNotFoundError(asset)

def render(preset):
    run(preset,ue,project,'/Game/BridgeView','-game','-RenderOffscreen','-dx12','-unattended','-nosound','-nosplash','-NoScreenMessages','-ResX=622','-ResY=776','-LevelSequence=/Game/View01.View01',f'-MoviePipelineConfig=/Game/{preset}.{preset}','-stdout','-FullStdOutLogOutput',marker='Movie Pipeline completed.')
def compare():
    blender_step('native')
    render('PathNative')
    from PIL import Image
    for n in ['CyclesNative.png','PathNative_0000.png']:
        with Image.open(root/'Images'/n) as im:
            assert im.size==(2488,3106)
            im.verify()
    template=(root/'EdinTools/CompareNative.template').read_text(encoding='utf8')
    device=os.environ.get('CYCLES_BACKEND','OPTIX').replace('NONE','CPU')
    (root/'CompareNative.html').write_text(template.replace('OptiX',device),encoding='utf8')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('stage',nargs='?',default='all',choices=('all','prepare','export','ue','proof','lumen','compare','build','album'))
    ap.add_argument('--resume-group',type=int,choices=range(len(groups)),default=0)
    a=ap.parse_args()
    if a.stage=='album':
        import album
        album.main()
    if a.stage in ('all','build','prepare'):prepare()
    if a.stage in ('all','build','export'):export()
    if a.stage in ('all','build','ue'):assemble(a.resume_group)
    if a.stage=='proof':render('Proof')
    if a.stage=='lumen':render('LumenProof')
    if a.stage in ('all','compare'):compare()
    if a.stage in ('all','compare','proof'):subprocess.run([sys.executable,'EdinTools/check_frames.py'], check=True)
