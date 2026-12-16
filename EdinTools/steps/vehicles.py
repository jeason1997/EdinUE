import os
from pathlib import Path
p=Path(os.environ['EDIN_ROOT']+'/EdinTools/steps')
s=(p/'fleet.py').read_text(encoding='utf-8')
s=s[s.index('import unreal as u\n'):s.index('fleet=mat')]
s=s.replace('float3 c=Paint;',"""float3 c=Paint;
if(abs(Gloss-.274)<.006){
 float dirt=saturate(.05+.08*Age.g+.076*Tar.g);
 c=lerp(Paint*float3(.81,.78,.78)*(.92+.17*stain),float3(.084,.071,.061),dirt);
}""").replace('float r=lerp(Gloss,.69+.23*stain,wall);','float r=lerp(Gloss,.69+.23*stain,wall); if(abs(Gloss-.274)<.006)r=.129+.078*stain;')
exec(s)
q=(p/'review.py').read_text(encoding='utf-8')
q=q.replace('float ground=max(street,pool)*inMap;', 'float ground=max(street,pool)*inMap;')
q=q.replace('stage=src',"""src=src.replace('float ground=max(street,pool)*inMap;', 'float ground=max(street,pool)*inMap*(1-smoothstep(148.,159.8,-loc.y));')
src=src.replace('Film.r*.255','Film.r*.281').replace('float3(1.12,.97,.92)','float3(1.29,.978,.83)').replace('ripple*.47+.029','ripple*.40+.031')
stage=src""")
exec(q.replace("u.log_warning('READY_FINAL')",''))
for actor in E.get_all_level_actors():
 label=actor.get_actor_label()
 if not label.startswith('Bridge_'):continue
 i=int(label[-3:])
 if i not in (0,1,2,18,19,20):continue
 sm=actor.static_mesh_component
 mesh=A.load_asset('/Game/Corrected/Street%03d'%i)
 assert mesh
 actor.modify();sm.modify();sm.set_static_mesh(mesh);sm.set_material(0,A.load_asset('/Game/Fleet' if i in (18,19) else '/Game/Facade'))
assert L.save_current_level()
u.log_warning('READY_FINAL')
