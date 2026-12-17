"""按镜头视锥选择物体，保留近场和反射边界。"""
import numpy as np,json,os,itertools
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(n):return json.loads((base/(n+'.json')).read_text(encoding='utf8'))
def rot(q):
 w,x,y,z=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
A=read('Actors');I=read('Index');L=read('Lights')
corners=np.array(list(itertools.product([0,1],repeat=3)))
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Work/zoneLib'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
mode={m:f['mode'] for f in read('Programs') for m in f['members']}
scene=EmbreeScene();glass=EmbreeScene()
trees=[scene,glass];lookup=[[],[]];refs=[]
B=np.empty((len(A),8,3))
from collections import defaultdict
by=defaultdict(list)
for i,a in enumerate(A):by[a['mesh']].append(i)
for k,idx in by.items():
 with np.load(base/'Meshes'/(k+'.npz')) as d:v=d['v'];tri=d['t'];slot=d['slot']
 for i in idx:
  a=A[i];xyz=np.ascontiguousarray((v*a['s'])@rot(a['q']).T+a['p'],dtype='f')
  B[i]=np.where(corners,xyz.min(0),xyz.max(0))
  g=np.isin(slot,[j for j,m in enumerate(a['slots']) if mode.get(m)=='glass'])
  for b,mask in enumerate((~g,g)):
   if mask.any():
    refs.append(TriangleMesh(trees[b],xyz,np.ascontiguousarray(tri[mask],dtype='i')))
    lookup[b].append(i)
print('索引',list(map(len,lookup)),flush=True)
out={}
for k,c in read('Cameras').items():
 ids=set();reflected=np.zeros(len(A),dtype=int);points=[];origin=np.array(c['p'],dtype='f')
 def trace(b,o,d,secondary=False,limit=None):
  q=trees[b].run(np.ascontiguousarray(o,dtype='f'),np.ascontiguousarray(d,dtype='f'),output=1)
  ok=q['geomID']>=0
  if limit is not None:ok&=q['tfar']<=limit+.01
  ix,cnt=np.unique(q['geomID'][ok],return_counts=True)
  which=np.array(lookup[b])[ix]
  if secondary:reflected[which]+=cnt
  else:ids.update(which.tolist())
  return q,ok
 for y in np.linspace(-.56,.56,17)[:-1]:
  yy,xx=np.mgrid[y:y+.07:144j,-.56:.56:2304j]
  rays=np.stack((xx*c['sw'],yy*c['sw']*c['h']/c['w']+c['shift'],xx*0-c['lens']),axis=-1).reshape(-1,3)@rot(c['q']).T
  rays/=np.linalg.norm(rays,axis=1)[:,None]
  o=np.broadcast_to(origin,rays.shape)
  for b in [0,1]:
   q,ok=trace(b,o,rays,limit=wall if b else None)
   if not b:wall=q['tfar']
   sel=np.flatnonzero(ok)[::12]
   if not len(sel):continue
   p=origin+rays[sel]*q['tfar'][sel,None]
   if b==0:points.append(p[::32])
   n=q['Ng'][sel];n/=np.maximum(1e-12,np.linalg.norm(n,axis=1)[:,None])
   r=rays[sel];r=r-2*(n*r).sum(1)[:,None]*n
   trace(0,p+.005*r,r,True)
 d=np.linalg.norm(np.maximum(0,np.maximum(B.min(1)-origin,origin-B.max(1))),axis=1)
 ids.update(np.flatnonzero((d<12)|(reflected>=25)).tolist())
 pp=np.concatenate(points)
 lights=[i for i,o in enumerate(L) if o['kind']=='SUN' or np.linalg.norm(pp-o['p'],axis=1).min()<max(8,o['energy']**.5*2.5)+4]
 out[k]=dict(actors=sorted(ids),lights=lights)
 print(k,len(ids),len(lights),sum(I[m]['tris'] for m in {A[i]['mesh'] for i in ids})//1000,flush=True)
 (base/'Zones.json').write_text(json.dumps(out))
