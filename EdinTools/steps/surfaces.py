import os
import unreal as u
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def gettex(name,source):
 if not A.does_asset_exist('/Game/'+name):
  t=u.AssetImportTask();setp(t,filename=os.environ['EDIN_ROOT']+'/materials/'+source+'.jpg',destination_path='/Game',destination_name=name,automated=True,save=True)
  T.import_asset_tasks([t])
 tex=A.load_asset('/Game/'+name)
 assert tex
 if name.endswith('N'):
  setp(tex,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel=True)
  A.save_loaded_asset(tex,False)
 return tex
d={n:gettex(n,s) for n,s in [('RockN','sandstone_cracks/nor_gl_2k'),('RoadN','worn_asphalt/nor_gl_2k'),('Tar','worn_asphalt/Diffuse_2k'),('Age','grey_plaster_03/Diffuse_2k')]}
d['Rock']=A.load_asset('/Game/Sandstone')
mat=A.load_asset('/Game/Facade')
M=u.MaterialEditingLibrary;M.delete_all_material_expressions(mat)
def expr(cls,x,y,**kw):
 obj=M.create_material_expression(mat,cls,x,y);setp(obj,**kw);return obj
def wire(a,out,b,pin):assert M.connect_material_expressions(a,out,b,pin),pin
v=expr(u.MaterialExpressionVertexColor,-1300,-350)
uv=expr(u.MaterialExpressionTextureCoordinate,-1300,-100,coordinate_index=1)
ins={'Paint':(v,''),'Gloss':(v,'A'),'Zones':(uv,'')}
for i,(name,tex) in enumerate(d.items()):
 smp=expr(u.MaterialExpressionTextureSample,-1300,120+310*i,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if name.endswith('N') else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
 ins[name]=(smp,'')
def custom(code,scalar,y,prop):
 inputs=[]
 for k in ins:
  a=u.CustomInput();setp(a,input_name=k);inputs.append(a)
 node=expr(u.MaterialExpressionCustom,-480,y,inputs=inputs,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3,description=str(prop))
 for k,(obj,out) in ins.items():wire(obj,out,node,k)
 assert M.connect_material_property(node,'',prop)
defs="""
float pool=1-smoothstep(.015,.05,length(Paint-float3(.791,.847,.913))); float wall=step(0.76,Zones.x);
float street=step(0.48,Zones.x)*(1-wall);
float window=1-smoothstep(.009,.024,length(Paint-float3(.035,.05,.06)));
float stain=saturate((Age.g-.13)*3.75);
float wet=smoothstep(.11,.4,Age.g);
"""
custom(defs+"""
float3 c=Paint;
float grain=clamp(Rock.g*2.5,.30,1.6);
c*=lerp(1.,grain*(.57+.67*stain),wall);
c*=lerp(1.,clamp(Tar.g*21.,.28,1.45)*(.42+.38*wet),street);
c=lerp(c,float3(.007,.014,.018),window);
return lerp(c,float3(.032,.035,.038),pool);
""",False,-680,u.MaterialProperty.MP_BASE_COLOR)
custom(defs+"""
float r=lerp(Gloss,.69+.23*stain,wall);
r=lerp(r,.085+.25*wet,street);
return lerp(r,.055,max(window,pool));
""",True,-220,u.MaterialProperty.MP_ROUGHNESS)
custom(defs+"""
return normalize(float3(RockN.xy*wall*.48+RoadN.xy*street*(.018+.11*wet),1));
""",False,270,u.MaterialProperty.MP_NORMAL)
custom(defs+"""
return lerp(lerp(.37,.21,wall),.77,max(pool,window));
""",True,760,u.MaterialProperty.MP_SPECULAR)
M.recompile_material(mat)
assert A.save_loaded_asset(mat,False)
u.log_warning('PBR_READY')

