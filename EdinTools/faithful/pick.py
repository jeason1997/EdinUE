"""从原相机对导出网格做射线检查，确认画面部位的原物体和材质。"""
import numpy as np,json,os,sys
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(n):return json.loads((base/(n+'.json')).read_text(encoding='utf8'))
def rot(q):
 w,x,y,z=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
rays=[]
for arg in sys.argv[1:]:
 k,x,y=arg.split(',')
 c=read('Cameras')[k]
 d=rot(c['q'])@np.array([(float(x)-.5)*c['sw'],(.5-float(y))*c['sw']*c['h']/c['w']+c['shift'],-c['lens']])
 rays.append((np.array(c['p']),d/np.linalg.norm(d),[]))
actors={}
for a in read('Actors'):actors.setdefault(a['mesh'],[]).append(a)
for mesh,instances in actors.items():
 with np.load(base/'Meshes'/(mesh+'.npz')) as data:
  v=data['v'];lo=v.min(0);hi=v.max(0);t=None
  for a in instances:
   if min(map(abs,a['s']))<1e-10:continue
   r=rot(a['q']).T/np.array(a['s'])[:,None]
   for origin,direction,hits in rays:
    p=r@(origin-a['p']);d=r@direction
    u=(lo-p)/(d+1e-20);w=(hi-p)/(d+1e-20)
    if max(0,np.minimum(u,w).max())>np.maximum(u,w).min():continue
    if t is None:t=data['t'];slot=data['slot']
    vs=v[t];e=vs[:,1]-vs[:,0];f=vs[:,2]-vs[:,0];h=np.cross(d,f)
    dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    det=dot(h,e);s=p-vs[:,0];q=np.cross(s,e)
    with np.errstate(divide='ignore',invalid='ignore'):
     x=dot(h,s)/det;y=q@d/det;z=dot(q,f)/det
    ids=np.flatnonzero((x>=0)&(y>=0)&(x+y<=1)&(z>0))
    if len(ids):
     j=ids[z[ids].argmin()]
     hits.append((round(float(z[j]),3),mesh,a['name'],a['slots'][slot[j]]))
for k,(_,_,hits) in zip(sys.argv[1:],rays):print(k,sorted(hits)[:3])
