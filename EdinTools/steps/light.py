import bpy,json,math
s=bpy.context.scene
print('EV',s.view_settings.exposure)
for n in s.world.node_tree.nodes:
 print(n.type,n.label,[(i.name,str(i.default_value)[:45]) for i in n.inputs if not i.is_linked and i.type in ('VALUE','VECTOR')][:5])
lights=[]
for ob in s.objects:
 if ob.type!='LIGHT' or ob.hide_render:continue
 d=ob.data;x,y,z=ob.matrix_world.translation
 if d.type=='SUN' or (y>0 and y<450 and abs(x)<.2*y+15):
  lights.append(dict(name=ob.name,type=d.type,p=[x,y,z],d=list(-ob.matrix_world.col[2].xyz),c=list(d.color),energy=d.energy,r=getattr(d,'shadow_soft_size',getattr(d,'size',.2)),angle=getattr(d,'angle',0)))
json.dump(lights,open('lighting.json','w'))
print('lights',len(lights))
for l in lights[::max(1,len(lights)//7)]:print(l['name'],l['type'],l['energy'],l['p'])
for m in bpy.data.materials:
 if m.name.startswith('After the shower') or 'Ashlar' in m.name:print('MAT',m.name)
