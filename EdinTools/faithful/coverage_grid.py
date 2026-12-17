"""按 UE 灯光网格的重叠上限扩展作用距离，计算全场 XY 投影的保守上界。"""
import numpy as np,os,json,math
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
src=json.loads((base/'Lights.json').read_text(encoding='utf8'))
lights=[o for o in src if o['kind']!='SUN']
pos=np.array([o['p'][:2] for o in lights])
# 以太阳和天光预留无限光源槽位。当前引擎 RayTracingDefinitions.h 中的总容量为 256。
capacity=256-1-sum(o['kind']=='SUN' for o in src)
n=128
old=np.array([max(8.,math.sqrt(o['energy'])*2.5) for o in lights])
is_auto=np.array([o['name'].startswith(('Dipped beam','Brake glow')) for o in lights])
# 灯光栅格原点和尺寸会随矩形光方向变化。用完整球体的外接矩形和一个完整栅格对角线保守覆盖。
def bound(radius):
 lo=(pos-radius[:,None]).min(0);hi=(pos+radius[:,None]).max(0)
 delta=(hi-lo)/n
 max_distance=np.linalg.norm(delta)*1.5
 counts=np.zeros((n,n),np.int32)
 X,Y=np.ogrid[:n,:n]
 for p,r in zip(pos,radius):
  counts+=((lo[0]+(X+.5)*delta[0]-p[0])**2+(lo[1]+(Y+.5)*delta[1]-p[1])**2 <= (r+max_distance)**2)
 return int(counts.max())
# 对所有车灯，保证最远可见湿路倒影约 40 米处的额外距离窗损失低于 1%。
need=40/(1-math.sqrt(.99))**.25
def candidate(x):return np.maximum(old,np.where(is_auto,max(need,x),x))
lo,hi=0.,float(np.linalg.norm(np.ptp(pos,axis=0)))
for _ in range(20):
 mid=(lo+hi)*.5
 if bound(candidate(mid))<=capacity:lo=mid
 else:hi=mid
r=candidate(math.floor(lo))
assert bound(r)<=capacity and (r>=old).all()
out=dict(resolution=n,max_local=capacity,upper_bound=bound(r),radius_m={o['name']:float(v) for o,v in zip(lights,r)})
(base/'LightCoverage.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('覆盖范围',r.min(),r.max(),bound(r),capacity)
