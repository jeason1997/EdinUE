from pathlib import Path
patch=""" me.shade_flat()
 p=v[t];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-10)
 flat=np.abs(n[:,2])>.78
 side=np.abs(n[:,0])>np.abs(n[:,1])
 u=np.where((side&~flat)[:,None],p[:,:,1],p[:,:,0])
 w=np.where(flat[:,None],p[:,:,1],p[:,:,2])
 uv=np.stack([u,w],axis=2).astype('f')/3.2
 center=p.mean(axis=1);x,y,z=center.T
 stone=(y>120)&(c[:,0]>c[:,2]*1.1)&(c[:,0]<c[:,1]*2.1)&(c[:,0]>.06)
 road=flat&(z<65.9)&(z>60)&(np.abs(x)<13)&(y<160)&(c[:,0]<.55)&(c[:,0]<c[:,1]*1.5)
 c[road,3]=np.minimum(c[road,3],.20)
 c[road,:3]*=.65
 c[stone,:3]*=.77
 me.uv_layers.new(name='Projection').data.foreach_set('uv',uv.ravel())
 weight=np.where(stone,.88,np.where(road,.6,.035)).astype('f')
 me.uv_layers.new(name='Detail').data.foreach_set('uv',np.repeat(np.stack([weight,weight],axis=1),3,axis=0).ravel())
 attr=me.color_attributes"""
exec(open('EdinTools/steps/focus.py').read().split('depth=')[0].replace("Path('focus')","Path('detail')").replace(' attr=me.color_attributes',patch).replace("colors_type='LINEAR'","mesh_smooth_type='FACE',colors_type='LINEAR'"))
for f in sorted(Path('focus').glob('*.fbx')):
 g=get(get(parse(str(f))[0],b'Objects'),b'Geometry')
 v=arr(g,b'Vertices',3).astype('f');t=arr(g,b'PolygonVertexIndex',3).astype('i');t[:,2]=~t[:,2]
 col=get(g,b'LayerElementColor');c=arr(col,b'Colors',4)[arr(col,b'ColorIndex',3)[:,0]].astype('f')
 vs.append(v);ts.append(t);cs.append(c);cnt=len(v);flush()
