import os
import unreal as u,glob,os
A=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def setp(obj,**kw):
 for k,v in kw.items():obj.set_editor_property(k,v)
for f in sorted(glob.glob(os.environ['EDIN_ROOT']+'/glass/*.fbx')):
 name=os.path.basename(f)[:-4]
 if A.does_asset_exist('/Game/Glass/'+name):continue
 task=u.AssetImportTask();opt=u.FbxImportUI()
 setp(opt,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=False)
 data=opt.get_editor_property('static_mesh_import_data')
 setp(data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 setp(task,filename=f,destination_path='/Game/Glass',destination_name=name,automated=True,save=True,options=opt)
 tools.import_asset_tasks([task])
 if not task.imported_object_paths:raise RuntimeError(f)
 mesh=A.load_asset(task.imported_object_paths[0])
 u.log_warning('CITY '+str((name,mesh.get_bounding_box(),mesh.get_num_triangles(0))))
 u.SystemLibrary.collect_garbage()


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
mat=A.load_asset('/Game/Fleet') if A.does_asset_exist('/Game/Fleet') else T.create_asset('Fleet','/Game',u.Material,u.MaterialFactoryNew())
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

setp(mat,blend_mode=u.BlendMode.BLEND_MASKED)
custom("""
return step(.011,abs(Gloss-.14)+length(Paint-float3(.035,.05,.06)));
""",True,1180,u.MaterialProperty.MP_OPACITY_MASK)
custom("""
float3 light=0;
if(abs(Gloss-.279)<.007){
 if(distance(Paint,float3(.7157,.0595,.016))<.014)light=float3(7.271,.19,.018);
 if(distance(Paint,float3(.5647,.0097,.008))<.014)light=float3(2.447,.022,.002);
 if(distance(Paint,float3(.1912,.0037,.0044))<.014)light=float3(.19,.008,.001);
 if(distance(Paint,float3(1,.9387,.7379))<.014)light=float3(6.717,6.,4.6);
 if(distance(Paint,float3(.7084,.6654,.5029))<.014)light=float3(2.184,1.8,1.2);
 if(distance(Paint,float3(.6445,.314,.0467))<.014)light=float3(.95,.52,.12);
 if(distance(Paint,float3(.6514,.624,.5457))<.014)light=float3(.86,.84,.8);
}
return light;
""",False,1570,u.MaterialProperty.MP_EMISSIVE_COLOR)
custom("""
if(abs(Gloss-.274)<.003)return .36;
if(abs(Gloss-.154)<.005)return .89;
if(abs(Gloss-.261)<.004)return .77;
return .04;
""",True,1950,u.MaterialProperty.MP_METALLIC)
M.recompile_material(mat);A.save_loaded_asset(mat,False)
fleet=mat
mat=A.load_asset('/Game/AutoGlass') if A.does_asset_exist('/Game/AutoGlass') else T.create_asset('AutoGlass','/Game',u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(mat)
setp(mat,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
for i,(p,x) in enumerate([(u.MaterialProperty.MP_OPACITY,.245),(u.MaterialProperty.MP_ROUGHNESS,.074),(u.MaterialProperty.MP_SPECULAR,.67)]):
 node=expr(u.MaterialExpressionConstant,-400,180*i,r=x);assert M.connect_material_property(node,'',p)
node=expr(u.MaterialExpressionConstant3Vector,-400,-220,constant=u.LinearColor(.034,.055,.067,1))
assert M.connect_material_property(node,'',u.MaterialProperty.MP_BASE_COLOR)
M.recompile_material(mat);A.save_loaded_asset(mat,False)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
L.load_level('/Game/BridgeView')
for o in E.get_all_level_actors():
 if o.get_actor_label() in ['Bridge_018','Bridge_019']:
  o.modify();o.static_mesh_component.modify();o.static_mesh_component.set_material(0,fleet)
 if o.get_actor_label()=='VehicleGlazing':E.destroy_actor(o)
 if isinstance(o,u.DirectionalLight):
  light=o.get_component_by_class(u.DirectionalLightComponent);light.modify();light.set_intensity(.72);light.set_light_color(u.LinearColor(1,.83,.73,1))
 if isinstance(o,u.SkyLight):
  light=o.get_component_by_class(u.SkyLightComponent);light.modify();light.set_intensity(1.64);light.set_light_color(u.LinearColor(1,.93,.86,1))
o=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
o.set_actor_label('VehicleGlazing')
sm=o.static_mesh_component;sm.set_static_mesh(A.load_asset('/Game/Glass/Laminated'));sm.set_material(0,mat);setp(sm,cast_shadow=False)
assert L.save_current_level()
u.log_warning('FLEET_READY')
