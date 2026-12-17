"""从实时关卡创建离线快照。逐一检查场景组件与光源，不改实时关卡。"""
import os,json,math,collections
from pathlib import Path
import unreal as u
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(n):return json.loads((base/(n+'.json')).read_text(encoding='utf8'))
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def get(o,k):
 try:return o.get_editor_property(k)
 except Exception:return None
def props(o,keys):
 return {k:get(o,k) for k in keys.split()}
A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
test=os.getenv('RADIUS_TEST')=='1'
tag='Radius' if test else 'Cinema'
level='/Game/'+tag+'View'
assert L.load_level(level)
cams={a.get_actor_label():a for a in E.get_all_level_actors() if isinstance(a,u.CineCameraActor)}
saved=read('CinemaSettings')
assert len(saved['lights'])==len(read('Lights'))
for l in saved['lights'].values():
 assert all(l[k] for k in ('cast_shadows','affect_reflection','affect_global_illumination'))
 assert l['specular_scale']==l['diffuse_scale']==1 and not l['max_draw_distance']
for t in saved['textures'].values():assert not t['max_texture_size'] and not t['lod_bias']
for m in saved['meshes'].values():assert m['support_ray_tracing'] and m['lods']==1
for n,val in dict(visible_in_ray_tracing='True',cast_shadow='True',hidden_in_game='False',ld_max_draw_distance='0.0').items():
 assert set(saved['components'][n])=={val}
audit={}
for k,o in read('Cameras').items():
 jobs=A.load_asset('/Game/RenderCinema'+k).get_jobs()
 assert len(jobs)==1
 j=jobs[0];cfg=j.get_configuration()
 def setting(cls):
  v=cfg.find_setting_by_class(cls)
  assert v and v.is_enabled(),str(cls)
  return v
 aa=setting(u.MoviePipelineAntiAliasingSetting)
 pt=setting(u.MoviePipelineDeferredPass_PathTracer)
 out=setting(u.MoviePipelineOutputSetting)
 setting(u.MoviePipelineImageSequenceOutput_PNG)
 res=get(out,'output_resolution')
 cam=cams[o['name']].get_cine_camera_component()
 pp=get(cam,'post_process_settings')
 for name,v in dict(current_focal_length=o['lens'],current_aperture=o['fstop']).items():assert abs(get(cam,name)-v)<.001
 for name,v in dict(sensor_width=o['sw'],sensor_vertical_offset=o['shift']).items():assert abs(get(get(cam,'filmback'),name)-v)<.001
 assert abs(get(get(cam,'focus_settings'),'manual_focus_distance')-o['focus']*100)<.001
 assert abs(get(pp,'auto_exposure_bias')-o['ev'])<.001 and get(pp,'vignette_intensity')==0
 d=dict(map=get(j,'map').export_text(),sequence=get(j,'sequence').export_text(),w=res.x,h=res.y,**props(aa,'spatial_sample_count temporal_sample_count override_anti_aliasing anti_aliasing_method'),**props(pt,'reference_motion_blur disable_multisample_effects'))
 assert (res.x,res.y)==(o['w'],o['h']) and d['spatial_sample_count']*d['temporal_sample_count']==512
 assert 'CinemaView' in d['map'] and 'CinemaCut'+k in d['sequence'],str(d)
 for name in 'max_bounces samples_per_pixel enable_denoiser enable_reference_dof max_path_intensity'.split():
  p='path_tracing_'+name
  assert get(pp,'override_'+p),p
  d[p]=get(pp,p)
 assert d['path_tracing_max_bounces']==24 and d['path_tracing_enable_denoiser'] and d['path_tracing_enable_reference_dof']==read('AuthorSettings')['cameras'][k]['dof']['use_dof']
 g=cfg.find_setting_by_class(u.MoviePipelineGameOverrideSetting)
 d['game']=props(g,'texture_streaming use_lod_zero cinematic_quality_settings disable_hlod') if g else '引擎默认'
 audit[k]=d
(base/'CinemaAudit.json').write_text(json.dumps(audit,ensure_ascii=False,default=str,indent=2),encoding='utf8')
u.log_warning('FULL_OK')
