"""复核每个网格导入后的三角形、槽位、UV 及所有实例材质绑定。"""
import os,json,collections,numpy as np
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(key):return json.loads((base/(key+'.json')).read_text(encoding='utf8'))
idx=read('Index');actors=read('Actors');mats=read('Bindings')
near_zero={};problems=[];diff={};count=0;slots={}
for k,v in idx.items():
 if not (base/'Imported'/(k+'.json')).exists():
  problems.append((k,'missing'));continue
 d=read('Imported/'+k);count+=1
 slots[k]=[int(x[5:]) for x in d['slots']]
 if sorted(slots[k])!=v['slots'] or d['uv']!=5:problems.append((k,'channels'))
 if d['tris']!=v['tris']:
  diff[k]=v['tris']-d['tris']
  with np.load(base/'Meshes'/(k+'.npz')) as a:
   pos=a['v'].astype('d');tri=a['t']
  n=0
  for i in range(0,len(tri),100000):
   p=pos[tri[i:i+100000]]
   n+=int(np.sum(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)<2e-10))
  near_zero[k]=n
for o in actors:
 for i in slots.get(o['mesh'],[]):
  if i>=len(o['slots']) or o['slots'][i] not in mats:problems.append((o['name'],i))
flags=collections.Counter(k for f in read('Programs') for m in f['members'].values() for k in m['flags'])
report=dict(meshes=count,actors=len(actors),materials=len(mats),flags=flags,errors=problems,triangle_deltas=diff,near_zero_area=near_zero)
(base/'Audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print(count,len(problems),problems[:3],len(diff),sum(diff.values()),flags)
if problems:raise RuntimeError('请检查 Audit.json')
