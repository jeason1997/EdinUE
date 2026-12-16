import os
from pathlib import Path
p=Path(os.environ['EDIN_ROOT']+'/EdinTools/steps')
sh=(p/'shower.py').read_text(encoding='utf-8')
exec(sh[sh.index('glaze='):sh.index('exec(glaze)')])
exec(glaze.split('exec(stage)\nm=A.')[0])
extra="""
float distant=smoothstep(139.,149.,-loc.y)*(1.-smoothstep(213.,217.,-loc.y))*max(street,pool)*(1.-smoothstep(6.,8.,abs(loc.x)));
float slope=step(.96,abs(Parameters.TangentToWorld[2].z))*smoothstep(159.,175.,-loc.y)*(1.-smoothstep(211.,216.,-loc.y))*(1.-smoothstep(7.,9.,abs(loc.x)))*(1.-smoothstep(.4,.85,abs(loc.z-(62.7+(.065*(-loc.y-210.))))))*step(Paint.r,.45);
distant=max(distant,slope);
ground=max(ground,distant);
float rain=.5+.21*sin(loc.x*3.+sin(loc.y*1.9))+.22*sin(loc.y*2.7+sin(loc.x*4.))+.07*sin(loc.x*13.+loc.y*7.);
water=lerp(water,.68+.32*smoothstep(.34,.61,rain),distant);
water=max(water,.97*slope);
shore=max(shore,distant);
"""
assert 'float patch=' in stage
stage=stage.replace('float patch=',extra+'float patch=')
exec(stage)
import json,math
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
L.load_level('/Game/BridgeView')
m=A.load_asset('/Game/BeamLens') if A.does_asset_exist('/Game/BeamLens') else T.create_asset('BeamLens','/Game',u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(m)
setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
n=M.create_material_expression(m,u.MaterialExpressionConstant3Vector,-400,-200)
setp(n,constant=u.LinearColor(1.4,1.22,.91,1))
M.connect_material_property(n,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(m);A.save_loaded_asset(m,False)
sphere=A.load_asset('/Engine/BasicShapes/Sphere')
actors={}
for o in E.get_all_level_actors():
 name=o.get_actor_label()
 if name.startswith('BeamLens_'):E.destroy_actor(o)
 else:actors[name]=o
for l in json.loads((root/'lighting.json').read_text(encoding='utf-8')):
 key=l['name']
 if key not in ['Dipped beam.0'+str(v) for v in (18,19,22,23)]:continue
 x,y,z=l['p'];dx,dy,dz=l['d']
 pos=u.Vector(x*100,-y*100,z*100)
 o=actors.get('Calton_'+key)
 if not o:
  o=E.spawn_actor_from_class(u.PointLight,pos);o.set_actor_label('Calton_'+key)
 o.modify()
 c=o.get_component_by_class(u.PointLightComponent);c.modify();c.set_mobility(u.ComponentMobility.MOVABLE)
 setp(c,intensity_units=u.LightUnits.LUMENS,attenuation_radius=2400.,source_radius=7.,cast_shadows=False)
 c.set_light_color(u.LinearColor(1.,.84,.64,1));c.set_intensity(1.4)
 b=E.spawn_actor_from_class(u.StaticMeshActor,pos);b.set_actor_label('BeamLens_'+key)
 sm=b.static_mesh_component;sm.set_static_mesh(sphere);sm.set_material(0,m);setp(sm,cast_shadow=False)
 b.set_actor_location(pos,False,True);b.set_actor_scale3d(u.Vector(.115,.04,.061))
 b.set_actor_rotation(u.Rotator(roll=0,pitch=0,yaw=-math.degrees(math.atan2(dx,-dy))),False)
assert L.save_current_level()
u.log_warning('READY_FINAL')

