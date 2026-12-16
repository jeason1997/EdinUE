import os
from pathlib import Path
base=Path(os.environ['EDIN_ROOT']+'/EdinTools/steps')
source=(base/'vehicles.py').read_text(encoding='utf-8').split('exec(s)')[0]
exec(source)
s=s[:s.index('M.recompile_material(mat)')]
s=s.replace('assert M.connect_material_property(node,\'\',prop)','outputs[prop]=node')
outputs={}
s=s.replace('.129+.078*stain','.232+.093*stain').replace('float3(.81,.78,.78)','float3(.73,.72,.72)').replace('.05+.08*Age.g+.076*Tar.g','.012+.081*Age.g+.11*Tar.g').replace('return .36;','return Paint.r>.55?.16:(Paint.r<.08?.421:.387);')
exec(s)
setp(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT,use_material_attributes=True)
attrs=expr(u.MaterialExpressionMakeMaterialAttributes,100,0)
names=M.get_material_expression_input_names(attrs)
u.log_warning('PINS '+str(names))
def connect(node,name):
 key=next(str(k) for k in names if str(k).replace(' ','').lower()==name.lower())
 wire(node,'',attrs,key)
for k,n in outputs.items():connect(n,k.name[3:].replace('_',''))
custom(defs+'return (1.-step(.005,abs(Gloss-.274)))*(Paint.r>.55?.27:.83-.24*stain);',True,2350,'coat')
custom(defs+'return .068+.072*stain+.035*wet;',True,2740,'coatrough')
connect(outputs['coat'],'ClearCoat');connect(outputs['coatrough'],'ClearCoatRoughness')
assert M.connect_material_property(attrs,'',u.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
M.recompile_material(mat);A.save_loaded_asset(mat,False)
u.log_warning('COATED')
