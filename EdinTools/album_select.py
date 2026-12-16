"""Two depth passes select the neighbourhood of each camera, retaining large occluders."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,json
from scipy.ndimage import minimum_filter,maximum_filter
root=Path(os.environ['EDIN_ROOT'])
world=root/'Work/World'
paths=sorted(world.glob('raw*.npy'))
cams=json.loads((root/'Work/album.json').read_text())
views=[]
W=400
for key,cam in list(cams.items())[1:]:
 d=np.array(cam['direction'],'f')
 r=np.cross(d,[0.,0.,1.]);r/=np.linalg.norm(r)
 up=np.cross(r,d)
 h=round(W*cam['h']/cam['w'])
 views.append((key,np.array(cam['p'],'f'),np.array([r,up,d],'f').T,W*cam['mm']/cam['sw'],h,W*cam['shift']/cam['sw'],np.full((h,W),2000,'f')))
def project(a,r,view):
 key,p,basis,f,h,dy,zbuf=view
 x,y,z=((a-p)@basis).T
 # Include near objects and reflective geometry just outside the gate.
 ok=(z+r>0.04)&(np.abs(x)<(z*.59*W/f+r*2))&(np.abs(y-z*dy/f)<(z*.59*h/f+r*2))
 i=np.flatnonzero(ok)
 den=np.maximum(z[i],.02)
 X=x[i]*f/den+W*.5
 Y=y[i]*f/den+h*.5-dy
 return i,den,X,Y
totals=np.zeros(13,dtype=int)
for step in range(2):
 for idx,path in enumerate(paths):
  raw=np.load(path)
  tri=raw[:,:9].reshape(-1,3,3)
  center=tri.mean(1)
  radius=np.max(np.abs(tri-center[:,None,:]),(1,2))*1.45
  if step:
   area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
   mask=np.zeros(len(tri),'uint16')
  for n,view in enumerate(views):
   key,p,basis,f,h,dy,zbuf=view
   i,z,x,y=project(center,radius,view)
   if not len(i):continue
   ix=np.clip(x.astype('i'),0,W-1);iy=np.clip(y.astype('i'),0,h-1)
   if not step:
    good=(radius[i]<2.5)&(x>0)&(x<W)&(y>0)&(y<h)&(z>.2)&(raw[i,13]!=1)&(raw[i,13]!=3)
    np.minimum.at(zbuf,(iy[good],ix[good]),z[good])
    continue
   rr=radius[i]
   projected=area[i]*(f/z*cams[key]['w']/W)**2
   delta=z-zbuf[iy,ix]
   close=(delta<np.maximum(2.2,z*.034)+rr)&(projected>.32)
   keep=close|((projected>100)&(delta<18+rr))|((area[i]>.7)&(projected>30))|(rr>4)
   keep&=(area[i]>1.e-10)
   ids=i[keep]
   mask[ids]|=1<<n
   totals[n]+=len(ids)
  if step:np.save(world/('vis'+path.name[3:]),mask)
  if idx%25==0:print('step',step,idx,totals,flush=True)
 if not step:
  for key,p,basis,f,h,dy,zbuf in views:
   zbuf[:]=maximum_filter(minimum_filter(zbuf,3),5)
print('SELECTED',totals,flush=True)
hist=sum((np.bincount(np.load(world/('vis'+p.name[3:])),minlength=8192) for p in paths))
print('UNIQUE',hist[1:].sum(),len(hist[hist>4000]),hist[hist<=4000].sum())
np.save(world/'counts.npy',hist)
