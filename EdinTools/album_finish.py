"""保存石阶涂层的真实法线扰动、车窗粗糙度与玻璃类别，不烘焙任何光照。"""
from pathlib import Path
src=(Path(__file__).parent/'album_pigment.py').read_text(encoding='utf-8-sig')
src=src[:src.index(" if p and p.inputs")] + """
 em.inputs[0].default_value=(0,0,0,1)
 name=m.name.lower()
 if p and name.startswith('sandstone  /  ') and name.split()[-1] in ('rainsteps','step','wornedge','flagstone','mossstone','kerb'):
  geom=nt.nodes.new('ShaderNodeNewGeometry')
  norm=p.inputs['Coat Normal']
  v=nt.nodes.new('ShaderNodeVectorMath');v.operation='SUBTRACT'
  nt.links.new(norm.links[0].from_socket if norm.is_linked else geom.outputs['Normal'],v.inputs[0])
  nt.links.new(geom.outputs['Normal'],v.inputs[1])
  enc=nt.nodes.new('ShaderNodeVectorMath');enc.operation='MULTIPLY_ADD'
  nt.links.new(v.outputs[0],enc.inputs[0])
  enc.inputs[1].default_value=(6,6,0)
  enc.inputs[2].default_value=(.5,.5,1.)
  nt.links.new(enc.outputs[0],em.inputs[0])
  print('STEP',m.name,flush=True)
 elif p and name.startswith('traffic') and 'glazing' in name:
  r=p.inputs['Roughness']
  enc=nt.nodes.new('ShaderNodeCombineXYZ')
  scale=nt.nodes.new('ShaderNodeMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=4.
  if r.is_linked:nt.links.new(r.links[0].from_socket,scale.inputs[0])
  else:scale.inputs[0].default_value=r.default_value
  nt.links.new(scale.outputs[0],enc.inputs[0])
  enc.inputs[1].default_value=.95 if 'backlight' in name else .72 if 'smoke' in name else .22
  enc.inputs[2].default_value=.5
  nt.links.new(enc.outputs[0],em.inputs[0])
  print('GLAZING',m.name,flush=True)
""" + src[src.index(" nt.links.new(em.outputs[0],target.inputs[0])"):]
src=src.replace('half=18/cam.data.lens','half=(18 if cam.data.sensor_fit=="HORIZONTAL" else 18*w/h)/cam.data.lens').replace('2*z*cam.data.shift_y*half','z*cam.data.shift_y*cam.data.sensor_width/cam.data.lens')
exec(src.replace('Pigment','Finish').replace("'Standard'","'Raw'").replace('s.cycles.samples=3','s.cycles.samples=2'))
