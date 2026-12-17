"""Rebuild and render the other thirteen fixed views after the main build."""
from rebuild import root, run, blender, ue, project, blend, steps, compare
from PIL import Image
import os,sys,json

tools=steps.parent
out=root/'Images/Album'
keys=[f'{i:02}' for i in range(2,15)]
def b(name):
    args=[] if name in ('fbx','panes') else [blend]
    if name in ('pigment','world','surface','finish'):
        args+=['--python-exit-code','5','-P',steps/'export_setup.py']
    run('album_'+name,blender,'-b','--factory-startup','--disable-autoexec',*args,'--python-exit-code','5','-P',tools/f'album_{name}.py')
def command(name,views):
    os.environ['EDIN_VIEWS']=' '.join(views)
    run('album_'+name+views[0],ue,project,'-run=pythonscript','-script='+str(tools/f'album_{name}.py'),'-nullrhi','-unattended','-nosplash','-stdout',marker='ALBUM_OK')
def valid(path,size):
    if not path.exists():return False
    try:
        with Image.open(path) as im:
            if im.size!=size:return False
            im.load()
            return max(b-a for a,b in im.convert('RGB').getextrema())>12
    except OSError:return False
def frame(key,test=False):
    a=json.loads((root/'Work/album.json').read_text())[key]
    size=(a['w'],a['h'])
    preset=('Test' if test else 'Frame')+key
    dest=root/f'Work/Tests/Test{key}_0000.png' if test else out/f'Path{key}_0000.png'
    if test:size=tuple(round(i*.25) for i in size)
    # 材质或关卡脚本变更后不能复用旧版成片。
    import hashlib
    stamp=dest.with_suffix('.sha256')
    version=hashlib.sha256(b''.join((tools/f'album_{n}.py').read_bytes() for n in
        ('maps','material','finish','surface','environment','cloud','panes','fixtures'))).hexdigest()
    if not test and stamp.exists() and stamp.read_text()==version and valid(dest,size):return
    run(preset,ue,project,'/Game/Folio/City'+key,'-game','-RenderOffscreen','-dx12','-unattended','-nosound','-nosplash','-NoScreenMessages','-ResX=622','-ResY=776',f'-LevelSequence=/Game/Folio/Cut{key}.Cut{key}',f'-MoviePipelineConfig=/Game/Folio/{preset}.{preset}','-stdout','-FullStdOutLogOutput',marker='Movie Pipeline completed.')
    if not valid(dest,size):raise RuntimeError(dest)
    if not test:
        from album_audit import check_view
        check_view(out,key,dest)
        stamp.write_text(version)
def gallery():
    rows=[]
    for r in json.loads((root/'Edinburgh/Manifest.json').read_text(encoding='utf8')):
        k=r['id']
        left,right=('CyclesNative.png','Album/Path01_0000.png') if k=='01' else (f'Album/Cycles{k}.png',f'Album/Path{k}_0000.png')
        if all((root/'Images'/n).exists() for n in (left,right)):
            rows.append([k,r['cn'],r['title'],r['w'],r['h'],'Images/'+left,'Images/'+right])
    page=(tools/'Album.template').read_text(encoding='utf8')
    (root/'CompareAlbum.html').write_text(page.replace('__ROWS__',json.dumps(rows)),encoding='utf8')
def main():
    if not (root/'Content/BridgeView.umap').exists():raise SystemExit('Run Rebuild.cmd build first.')
    if not all(valid(root/'Images'/n,(2488,3106)) for n in ('CyclesNative.png','PathNative_0000.png')):compare()
    os.environ.pop('EDIN_METADATA_ONLY',None)
    os.environ['EDIN_VIEWS']=' '.join(keys)
    b('cycles')
    for k,cam in json.loads((root/'Work/album.json').read_text()).items():
        if k in keys and not valid(out/f'Cycles{k}.png',(cam['w'],cam['h'])):
            raise RuntimeError('Invalid Cycles frame '+k)
    if not (root/'Work/World/parts.json').exists():
        b('world')
        run('album_select',sys.executable,tools/'album_select.py')
        b('fbx')
    command('import',keys)
    b('pigment')
    b('surface')
    b('panes')
    run('album_cloud',sys.executable,tools/'album_cloud.py')
    run('album_fixtures',sys.executable,tools/'album_fixtures.py')
    command('environment',keys)
    os.environ['EDIN_VIEWS']=' '.join(['01']+keys)
    b('finish')
    command('material',['01']+keys)
    command('maps',['01']+keys)
    for k in ['01']+keys:
        frame(k)
        gallery()
if __name__=='__main__':main()
