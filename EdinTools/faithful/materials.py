"""将翻译出来的材质连接到 UE 的物理着色通道，按节点结构共用父材质。"""
import os,json,hashlib
from pathlib import Path
import unreal as u
root=Path(os.environ['EDIN_ROOT']);base=root/'Work/Full'
T=u.AssetToolsHelpers.get_asset_tools();A=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
programs=json.loads((base/'Programs.json').read_text(encoding='utf8'))
lib=(Path(__file__).parent/'surface.ush').read_text(encoding='utf8')
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def asset(path,c,f):
 if A.does_asset_exist(path):return A.load_asset(path)
 folder,name=path.rsplit('/',1)
 return T.create_asset(name,folder,c,f())
cache={}
def tex(desc):
 path,space=desc
 name='Scan'+hashlib.sha1((path+space).encode()).hexdigest()[:10]
 if name in cache:return cache[name]
 dst='/Game/City/Textures'
 if A.does_asset_exist(dst+'/'+name):
  cache[name]=A.load_asset(dst+'/'+name)
  assert cache[name],path
  return cache[name]
 else:
  task=u.AssetImportTask()
  put(task,filename=str(root/path),destination_name=name,destination_path=dst,automated=True,save=False)
  T.import_asset_tasks([task])
 x=A.load_asset(dst+'/'+name)
 assert x,path
 if space!='sRGB':
  put(x,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
 else:put(x,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,srgb=True)
 assert A.save_loaded_asset(x,False)
 cache[name]=x;return x
def node(cls,x,y,**kw):
 n=M.create_material_expression(mat,cls,x,y);put(n,**kw);return n
def wire(n,d,p='',pin=''):
 if not M.connect_material_expressions(n,pin,d,p):raise RuntimeError((str(n),str(d),p,pin))
def build(f):
 global mat
 mode=f['mode']
 mat=asset('/Game/City/Functions/'+f['name'],u.Material,u.MaterialFactoryNew)
 M.delete_all_material_expressions(mat)
 put(mat,use_material_attributes=True,two_sided=True,tangent_space_normal=False,shading_model={'coat':u.MaterialShadingModel.MSM_CLEAR_COAT,'leaf':u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE}.get(mode,u.MaterialShadingModel.MSM_DEFAULT_LIT))
 if mode=='glass':
  put(mat,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,translucency_lighting_mode=u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
 inputs={k:node(u.MaterialExpressionTextureCoordinate,-2100,i*155,coordinate_index=i) for i,k in enumerate(['OrigUV','Face','LocalXY','ZGX','GenYZ'])}
 for i,(k,c) in enumerate([('World',u.MaterialExpressionWorldPosition),('NormalIn',u.MaterialExpressionVertexNormalWS),('Eye',u.MaterialExpressionCameraVectorWS)]):
  inputs[k]=node(c,-2100,850+175*i)
 for i,k in enumerate(['Mist','Axle','SeedVal']):
  inputs[k]=node(u.MaterialExpressionScalarParameter,-1740,850+195*i,parameter_name=k,use_custom_primitive_data=True,primitive_data_index=i)
 for i,k in enumerate(['InvX','InvY','InvZ']):
  inputs[k]=node(u.MaterialExpressionVectorParameter,-1350,850+195*i,parameter_name=k,use_custom_primitive_data=True,primitive_data_index=4+4*i,default_value=u.LinearColor(float(i==0),float(i==1),float(i==2),0.))
 d=next(iter(f['members'].values()))
 for i,(k,j) in enumerate(f['params'].items()):
  v=d['values'][j]
  if isinstance(v,list):inputs[k]=node(u.MaterialExpressionVectorParameter,-1750,-175*i,parameter_name=k,default_value=u.LinearColor(*v,1))
  else:inputs[k]=node(u.MaterialExpressionScalarParameter,-1750,-175*i,parameter_name=k,default_value=float(v))
 for i,t in enumerate(d['tex']):
  k='Tex'+str(i)
  inputs[k]=node(u.MaterialExpressionTextureObjectParameter,-1400,-300*i,parameter_name=k,texture=tex(t),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR if t[1]=='sRGB' else u.MaterialSamplerType.SAMPLERTYPE_MASKS)
 pins=[]
 for k in inputs:
  p=u.CustomInput();put(p,input_name=k);pins.append(p)
 outputs=[]
 names=['Metallic','Roughness','Specular','EmissiveColor','Normal','ClearCoat','ClearCoatRoughness','Opacity','SubsurfaceColor','UnderNormal']
 V=u.CustomMaterialOutputType
 for k in names:
  p=u.CustomOutput()
  put(p,output_name='E'+k,output_type=V.CMOT_FLOAT3 if k in ('Normal','UnderNormal','EmissiveColor','SubsurfaceColor') else V.CMOT_FLOAT1)
  outputs.append(p)
 h=node(u.MaterialExpressionCustom,-900,-80,inputs=pins,additional_outputs=outputs,output_type=V.CMOT_FLOAT3,code=lib+f['code'])
 for k,n in inputs.items():wire(n,h,k)
 a=node(u.MaterialExpressionMakeMaterialAttributes,-400,0)
 wire(h,a,'BaseColor')
 for k in names[:-1]:
  if k.startswith('ClearCoat') and mode!='coat':continue
  if k=='Opacity' and mode!='glass':continue
  if k=='SubsurfaceColor' and mode!='leaf':continue
  wire(h,a,k,'E'+k)
 if mode=='coat':
  under=node(u.MaterialExpressionClearCoatNormalCustomOutput,-350,680)
  wire(h,under,'','EUnderNormal')
 assert M.connect_material_property(a,'',u.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
 M.recompile_material(mat)
 assert A.save_loaded_asset(mat,False)
 for name,m in f['members'].items():
  path=bindings[name]
  ins=asset(path,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
  M.set_material_instance_parent(ins,mat)
  for k,j in f['params'].items():
   v=m['values'][j]
   if isinstance(v,list):M.set_material_instance_vector_parameter_value(ins,k,u.LinearColor(*v,1))
   else:M.set_material_instance_scalar_parameter_value(ins,k,float(v))
  for i,t in enumerate(m['tex']):M.set_material_instance_texture_parameter_value(ins,'Tex'+str(i),tex(t))
  M.update_material_instance(ins)
  assert A.save_loaded_asset(ins,False)
 u.log_warning('FULL_PROGRAM '+f['name'])
bindings={n:'/Game/City/Materials/MAT%04d'%i for i,n in enumerate(sorted(n for f in programs for n in f['members']))}
(base/'Bindings.json').write_text(json.dumps(bindings,ensure_ascii=False),encoding='utf8')
for i,f in enumerate(programs):
 if os.getenv('FAMILIES') and str(i) not in os.environ['FAMILIES'].split():continue
 build(f)
 if i%15==0:u.SystemLibrary.collect_garbage()
u.log_warning('FULL_OK')
