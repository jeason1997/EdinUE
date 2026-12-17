"""在原画幅的固定区域检查积水、湿台阶、云层，避免空白或过暗的旧版混入。"""
from pathlib import Path
import numpy as np
from PIL import Image

def region_metrics(path,key):
    with Image.open(path) as im:
        h=round(540*im.height/im.width)
        a=np.asarray(im.convert('RGB').resize((540,h),Image.Resampling.LANCZOS),float).mean(axis=2)
    if key=='13':
        sky=a[:95,270:368]
        ground=a[-65:,220:365]
    else:
        sky=a[:84,295:506]
        ground=a[311:333,292:420]
    return sky,ground

def check(base,key,path):
    sky,ground=region_metrics(path,key)
    ref,floor=region_metrics(base/f'Cycles{key}.png',key)
    corr=np.corrcoef(sky.ravel(),ref.ravel())[0,1]
    print(key,'sky correlation %.3f, ground mean %.1f / %.1f, contrast %.1f / %.1f' %
        (corr,ground.mean(),floor.mean(),ground.std(),floor.std()))
    if not (corr>.50 and abs(sky.mean()-ref.mean())<20 and abs(ground.mean()-floor.mean())<25 and ground.std()>floor.std()*.55):
        raise RuntimeError('Check sky and wet surfaces in '+str(path))

def check_view(base,key,path):
    """核对每个机位的分辨率、构图、明暗、色偏和可见湿面。"""
    src=base.parent/'CyclesNative.png' if key=='01' else base/f'Cycles{key}.png'
    with Image.open(src) as a,Image.open(path) as b:
        if a.size!=b.size:raise ValueError(f'{key} size mismatch')
        size=(540,round(540*a.height/a.width))
        ref,img=[np.asarray(im.convert('RGB').resize(size,Image.Resampling.LANCZOS),float) for im in (a,b)]
    x,y=ref.mean(2),img.mean(2)
    corr=np.corrcoef(x.ravel(),y.ravel())[0,1]
    delta=np.abs((img-ref).mean((0,1))).max()
    print(f'{key} layout {corr:.3f}, max mean channel delta {delta:.1f}',flush=True)
    if not (corr>.62 and delta<38):
        raise RuntimeError('Review framing and tone '+key)
    # 限定在原片顶部连通的明亮天空，避开室内灯光。
    if key!='10':
        sky=np.minimum.accumulate(ref.min(2)>153,axis=0)
        sky[size[1]//3:]=False
        if sky.sum()>1000 and x[sky].std()>3:
            sc=np.corrcoef(x[sky],y[sky])[0,1]
            print(f'{key} sky {sc:.3f}, deviation {y[sky].std():.1f} / {x[sky].std():.1f}')
    surface=base.parents[1]/'Work/World'/f'Surface{key}.png'
    if surface.exists():
        with Image.open(surface) as m:
            field=np.asarray(m.convert('RGB').resize(size))
        wet=field[:,:,2]>96
        wet[:size[1]//2]=False
        if wet.sum()>800:
            print(f'{key} wet mean {y[wet].mean():.1f} / {x[wet].mean():.1f}')
            if abs((y[wet]-x[wet]).mean())>42:raise RuntimeError('Review ground '+key)
    if key in ('13','14'):check(base,key,path)

if __name__=='__main__':
    base=Path(__file__).resolve().parents[1]/'Images/Album'
    for i in range(1,15):
        key=f'{i:02}'
        check_view(base,key,base/f'Path{key}_0000.png')
