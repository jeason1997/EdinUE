import os
from pathlib import Path
p=Path(os.environ['EDIN_ROOT']+'/EdinTools/steps')
exec((p/'mask.py').read_text(encoding='utf-8').split('exec(s)')[0])
exec(s.split('exec(stage)')[0])
setp(wet,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=0)
stage=stage.replace("exec(src[src.index('def custom'):src.index('custom(defs+')])",'')
exec(src[src.index('def custom'):src.index('custom(defs+')])
stage=stage.replace('float ripple=saturate(Film.g);','''float ripple=saturate(Film.g);
float water=max(pool,max(smoothstep(.76,.835,moisture),1.-smoothstep(.06,.155,ripple)));
float shore=smoothstep(.44,.76,moisture);
float patch=lerp(.32,.14,shore);
float variation=.5+.5*sin(loc.x*8.32+sin(loc.z*3.1)+loc.y*6.25);
''')
stage=stage.replace('float pane=max(window,skyPane);','float pane=max(window,skyPane);')
stage=stage.replace('float3(.014,.017,.021),float3(.124,.137,.144),stain*Historic.g','float3(.012,.018,.024),float3(.185,.209,.227),saturate(.35*stain+.32*variation+.38*Historic.g)')
stage=stage.replace('return c*(1.-.13*ground','c*=lerp(1.,lerp(1.19,.51,water),ground); return c*(1.-.13*ground')
stage=stage.replace('clamp(ripple*.40+.031,.043,.38)','lerp(.28+.17*stain-.14*shore,.026+.034*stain,water)')
stage=stage.replace('.11+.16*stain,window','.043+.067*stain,max(window,skyPane)')
stage=stage.replace('(.006+.16*ripple)','lerp(.16+.20*ripple,.009,water)').replace('RockN.xy*window*.06','RockN.xy*max(window,skyPane)*.11')
stage=stage.replace('.175+.30*moisture,ground),.67,window','.225+.11*water,ground),.88,max(window,skyPane)')
exec(stage)
m=A.load_asset('/Game/AutoGlass')
M.delete_all_material_expressions(m)
mat=m
def cst(x,y,val):
 return expr(u.MaterialExpressionConstant,x,y,r=val)
def attach(n,prop):assert M.connect_material_property(n,'',prop)
fr=expr(u.MaterialExpressionFresnel,-900,0,exponent=3.,base_reflect_fraction=.075)
mix=expr(u.MaterialExpressionLinearInterpolate,-450,0,const_a=.29,const_b=.84)
wire(fr,'',mix,'Alpha');attach(mix,u.MaterialProperty.MP_OPACITY)
attach(cst(-300,260,.095),u.MaterialProperty.MP_ROUGHNESS)
attach(cst(-300,400,.975),u.MaterialProperty.MP_SPECULAR)
attach(expr(u.MaterialExpressionConstant3Vector,-400,-260,constant=u.LinearColor(.105,.132,.148,1)),u.MaterialProperty.MP_BASE_COLOR)
M.recompile_material(mat);A.save_loaded_asset(mat,False)
u.log_warning('READY_FINAL')
