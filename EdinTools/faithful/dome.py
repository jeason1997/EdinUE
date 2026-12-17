"""主射线使用原始云层，反射和间接光仍由天光计算。"""
from pathlib import Path
import os,unreal as u
root=Path(os.environ['EDIN_ROOT'])
exec((root/'EdinTools/album_material.py').read_text(encoding='utf-8-sig').split('def create(')[0])
mat=asset(u.Material,u.MaterialFactoryNew,'WeatherSky')
M.delete_all_material_expressions(mat)
setp(mat,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED,shading_model=u.MaterialShadingModel.MSM_UNLIT)
def node(cls,x,y,**kw):
 o=M.create_material_expression(mat,cls,x,y);setp(o,**kw);return o
def wire(a,b,k):assert M.connect_material_expressions(a,'',b,k),k
def shader(a,x,typ,code):
 i=u.CustomInput();setp(i,input_name='VIn')
 c=node(u.MaterialExpressionCustom,x,0,inputs=[i],output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+typ),code=code)
 wire(a,c,'VIn')
 return c
eye=node(u.MaterialExpressionCameraVectorWS,-1700,0)
uv=shader(eye,-1400,'2','float3 d=normalize(-VIn); return float2(frac(atan2(d.y,d.x)*.159154943+.9999999),acos(clamp(d.z,-1.,1.))*.318309886);')
cloud=node(u.MaterialExpressionTextureSample,-1050,0,texture=texture('CloudField'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
wire(uv,cloud,'UVs')
emit=shader(cloud,-550,'3','float3 v=exp2(VIn*3.)-1.;return v;')
assert M.connect_material_property(emit,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
switch=node(u.MaterialExpressionPathTracingRayTypeSwitch,-420,500)
pins=M.get_material_expression_input_names(switch)
u.log_warning('PINS '+str(pins))
for j,pin in enumerate(pins):
 wire(node(u.MaterialExpressionConstant,-780,350+j*130,r=float(j==0)),switch,str(pin))
assert M.connect_material_property(switch,'',u.MaterialProperty.MP_OPACITY_MASK)
M.recompile_material(mat);assert A.save_loaded_asset(mat,False)

u.log_warning('FULL_DATA '+str([k for k in dir(u.StaticMeshComponent) if 'primitive_data' in k]))
u.log_warning('FULL_OK')
