import os
import unreal as u
from pathlib import Path
root=Path(os.environ['EDIN_ROOT'])
src=(root/'EdinTools/steps/surfaces.py').read_text(encoding='utf-8')
exec(src[:src.index('def custom')])
for f in ['Calton.hdr','CloudCover.hdr','WetMap.png']:
 if not A.does_asset_exist('/Game/'+f.split('.')[0]):
  t=u.AssetImportTask();setp(t,filename=str(root/f),destination_path='/Game',automated=True,save=True)
  T.import_asset_tasks([t])
wetmap=A.load_asset('/Game/WetMap')
setp(wetmap,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
A.save_loaded_asset(wetmap,False)
pos=expr(u.MaterialExpressionWorldPosition,-2500,-600)
pin=u.CustomInput();setp(pin,input_name='P')
coord=expr(u.MaterialExpressionCustom,-2100,-620,code='return float2(.5+P.x/4000.,1.+P.y/16000.);',inputs=[pin],output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
wire(pos,'',coord,'P')
wet=expr(u.MaterialExpressionTextureSample,-1710,-650,texture=wetmap,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
wire(coord,'',wet,'UVs')
ins['Film']=(wet,'');ins['PointWS']=(pos,'')
exec(src[src.index('def custom'):src.index('custom(defs+')])
defs+="""
float3 loc=PointWS*.01;
float inMap=step(abs(loc.x),19.8)*step(-159.8,loc.y)*step(loc.y,-1.);
float ground=max(street,pool)*inMap;
float moisture=saturate(Film.b);
float ripple=saturate(Film.g);
float skyPane=step(.26,Paint.b)*step(.04,Paint.b-Paint.r)*step(125.,-loc.y);
float drift=.5+.5*sin(loc.x*2.4+loc.y*1.77+sin(loc.z*.77));
"""
custom(defs+"""
float3 c=Paint;
float grain=clamp(Rock.g*2.5,.30,1.6);
c*=lerp(1.,grain*(.51+.77*stain)*(.86+.23*drift)*float3(1.11,.99,.93),wall);
float3 tar=lerp(c,float3(.045,.036,.031),pool);
tar=lerp(tar,clamp(Film.r*.29,.011,.21)*float3(1.12,.97,.92),.74);
c=lerp(c,tar*(.79+.26*clamp(Tar.g*20.,.3,1.8)),ground);
c=lerp(c,float3(.013,.017,.021)*(.56+.85*stain),window);
return lerp(c,c*float3(.55,.5,.48)*(.6+.77*stain),skyPane);
""",False,-680,u.MaterialProperty.MP_BASE_COLOR)
custom(defs+"""
float r=lerp(Gloss,.61+.23*stain,wall);
r=lerp(r,clamp(ripple*.70+.022,.043,.38),ground);
return lerp(r,.11+.16*stain,window);
""",True,-220,u.MaterialProperty.MP_ROUGHNESS)
custom(defs+"""
return normalize(float3(RockN.xy*wall*.41+RoadN.xy*ground*(.009+.085*ripple)+RockN.xy*window*.06,1));
""",False,270,u.MaterialProperty.MP_NORMAL)
custom(defs+"""
return lerp(lerp(lerp(.37,.21,wall),.17+.28*moisture,ground),.67,window);
""",True,760,u.MaterialProperty.MP_SPECULAR)
M.recompile_material(mat);A.save_loaded_asset(mat,False)
u.log_warning('WET_READY')

