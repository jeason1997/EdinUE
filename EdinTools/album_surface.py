"""按所有机位烘焙原始湿面参数，不包含光照和反射。"""
from pathlib import Path
src=(Path(__file__).parent/'album_pigment.py').read_text(encoding='utf-8-sig')
src=src[:src.index(" if p and p.inputs")] + """
 em.inputs[0].default_value=(0,0,0,1)
 name=m.name.lower()
 water='after the shower' in name
 ground=name.startswith(('wet street','after rain','street repairs','sandstone  /  rainsteps','sandstone  /  step','sandstone  /  flagstone','sandstone  /  kerb','sandstone  /  wornedge','sandstone  /  mossstone'))
 if p and (ground or water):
  cmb=nt.nodes.new('ShaderNodeCombineXYZ')
  nt.links.new(cmb.outputs[0],em.inputs[0])
  for i,prop in enumerate(('Roughness','Coat Roughness','Coat Weight')):
   a=p.inputs[prop]
   if a.is_linked:nt.links.new(a.links[0].from_socket,cmb.inputs[i])
   else:cmb.inputs[i].default_value=a.default_value
  if water:
   cmb.inputs[1].default_value=.01
   cmb.inputs[2].default_value=1.
  print('WET',m.name,flush=True)
""" + src[src.index(" nt.links.new(em.outputs[0],target.inputs[0])"):]
exec(src.replace('Pigment','Surface').replace("'Standard'","'Raw'").replace('s.cycles.samples=3','s.cycles.samples=2'))
