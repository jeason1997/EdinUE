import os
from pathlib import Path
root=Path(os.environ['EDIN_ROOT'])
src=(root/'EdinTools/steps/weather.py').read_text(encoding='utf-8')
exec(src[:src.index("exec(src[src.index('def custom')")])
if not A.does_asset_exist('/Game/FacadeColor'):
 t=u.AssetImportTask();setp(t,filename=str(root/'FacadeColor.png'),destination_path='/Game',automated=True,save=True)
 T.import_asset_tasks([t])
pin=u.CustomInput();setp(pin,input_name='W')
coord2=expr(u.MaterialExpressionCustom,-2110,-1050,code='float d=max(-W.y,100.); return float2(.5+W.x*3.729/d,.65872505-(W.z-6577.)*2.9877656/d);',inputs=[pin],output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
wire(pos,'',coord2,'W')
alb=expr(u.MaterialExpressionTextureSample,-1700,-1120,texture=A.load_asset('/Game/FacadeColor'))
wire(coord2,'',alb,'UVs');ins['Historic']=(alb,'')
src=(root/'EdinTools/steps/weather.py').read_text(encoding='utf-8')
src=src[src.index("exec(src[src.index('def custom')"):]
src=src.replace('float3 loc=', 'float3 loc=').replace('float ground=max(street,pool)*inMap;',"""float ground=max(street,pool)*inMap;
float architectural=smoothstep(113.,131.,-loc.y)*smoothstep(60.,64.,loc.z)*step(.002,Historic.r+Historic.g+Historic.b)*step(abs(loc.x),-.1339*loc.y)*step(abs((loc.z-65.77)/max(-loc.y,1.)-.05313),.167);
float glazing=max(window,skyPane);
""".replace('float glazing=max(window,skyPane);',''))
src=src.replace('return lerp(c,c*float3(.55,.5,.48)*(.6+.77*stain),skyPane);',"""
c=lerp(c,c*float3(.44,.45,.48)*(.5+.77*stain),skyPane);
float pane=max(window,skyPane);
float3 stone=Historic*float3(1.33,1.28,1.22);
stone*=lerp(.85,1.13,stain);
float3 glassColor=lerp(float3(.014,.017,.021),float3(.124,.137,.144),stain*Historic.g);
c=lerp(c,lerp(stone,glassColor,pane),architectural*lerp(.80,.48,pane));
return c;""")
src=src.replace('ripple*.70+.022','ripple*.47+.029').replace('.009+.085*ripple','.006+.16*ripple').replace('Film.r*.29','Film.r*.255').replace('.17+.28*moisture','.175+.30*moisture')
stage=src
src=(root/'EdinTools/steps/surfaces.py').read_text(encoding='utf-8')
exec(stage)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
L.load_level('/Game/BridgeView')
for o in E.get_all_level_actors():
 if isinstance(o,u.CineCameraActor):
  comp=o.get_cine_camera_component();comp.modify();pp=comp.get_editor_property('post_process_settings')
  setp(pp,color_gain=u.Vector4(1.02,1.,1.01,1.),color_saturation=u.Vector4(1.,1.,1.,.81),color_contrast=u.Vector4(1.,1.,1.,.965),auto_exposure_bias=.71)
  setp(comp,post_process_settings=pp)
 if o.get_actor_label().startswith('Calton_Dipped beam'):
  c=o.get_component_by_class(u.PointLightComponent);c.modify();c.set_intensity(.38)
assert L.save_current_level()
u.log_warning('READY_FINAL')

