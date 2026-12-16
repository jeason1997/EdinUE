"""One projected diffuse texture per fixed gate. Lighting, depth, reflections and shading run in UE."""
import os,json,math
from pathlib import Path
import unreal as u
root=Path(os.environ['EDIN_ROOT'])
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
M=u.MaterialEditingLibrary
folder='/Game/Folio'
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def asset(cls,factory,name):
 return A.load_asset(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else T.create_asset(name,folder,cls,factory())
def texture(name):
 if not A.does_asset_exist(folder+'/'+name):
  task=u.AssetImportTask()
  setp(task,filename=str(root/'Work/World'/(name+'.png')),destination_path=folder,destination_name=name,automated=True,save=True)
  T.import_asset_tasks([task])
 t=A.load_asset(folder+'/'+name)
 assert t
 return t
def vec(v):return 'float3('+','.join(f'{x:.8f}' for x in v)+')'
def create(key,a):
 global mat
 name='Block'+key
 mat=asset(u.Material,u.MaterialFactoryNew,name)
 M.delete_all_material_expressions(mat)
 setp(mat,two_sided=True)
 def expr(cls,x,y,**kw):
  obj=M.create_material_expression(mat,cls,x,y);setp(obj,**kw);return obj
 def wire(src,s,dst,d):assert M.connect_material_expressions(src,s,dst,d)
 def custom(inputs,code,typ,x,y):
  pins=[]
  for k in inputs:
   pin=u.CustomInput();setp(pin,input_name=k);pins.append(pin)
  out=expr(u.MaterialExpressionCustom,x,y,code=code,inputs=pins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+typ))
  for k,(n,s) in inputs.items():wire(n,s,out,k)
  return out
 pos=expr(u.MaterialExpressionWorldPosition,-2400,-1200)
 f=a['direction'];r=[f[1]/math.hypot(*f[:2]),-f[0]/math.hypot(*f[:2]),0.]
 up=[r[1]*f[2],-r[0]*f[2],r[0]*f[1]-r[1]*f[0]]
 proj=f"""float3 p=float3(W.x,-W.y,W.z)*.01-{vec(a['p'])};
float k={a['mm']/a['sw']:.8f}/max(.02,dot(p,{vec(f)}));
return float2(.5+k*dot(p,{vec(r)}),.5+{a['w']/a['h']:.8f}*({a['shift']/a['sw']:.8f}-k*dot(p,{vec(up)})));"""
 gate=custom({'W':(pos,'')},proj,'2',-2100,-1200)
 pig=expr(u.MaterialExpressionTextureSample,-1650,-1200,texture=texture('Pigment'+key))
 wire(gate,'',pig,'UVs')
 v=expr(u.MaterialExpressionVertexColor,-1400,-840)
 zone=expr(u.MaterialExpressionTextureCoordinate,-1400,-690,coordinate_index=1)
 ins={'Paint':(v,''),'Gloss':(v,'A'),'Zones':(zone,''),'Pigment':(pig,''),'Coverage':(pig,'A'),'UVGate':(gate,'')}
 for i,n in enumerate(['RockN','RoadN','Age','Tar']):
  tex=A.load_asset('/Game/'+n)
  sampler=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if n.endswith('N') else u.MaterialSamplerType.SAMPLERTYPE_COLOR
  smp=expr(u.MaterialExpressionTextureSample,-1400,-400+300*i,texture=tex,sampler_type=sampler)
  ins[n]=(smp,'')
 defs="""
float stone=step(.78,Zones.x);
float road=1.-step(.065,abs(Zones.x-.6));
float pane=1.-step(.06,abs(Zones.x-.245));
float shine=saturate(Age.g*.72+Tar.g*2.7);
float film=smoothstep(.21,.47,shine);
float pool=1.-smoothstep(.012,.052,length(Paint-float3(.791,.847,.913)));
float glossArea=max(road,pool);
float inGate=step(max(abs(UVGate.x-.5),abs(UVGate.y-.5)),.5)*Coverage;
"""
 if key=='09':
  # Surfaces seen through the shopfront use their own colours, not projected glazing.
  ins['WorldPoint']=(pos,'')
  defs+='float behind=step(3338.,WorldPoint.x);inGate*=1.-behind;'
 def channel(body,prop,y,scalar=False):
  m=custom(ins,defs+body,'1' if scalar else '3',-550,y)
  assert M.connect_material_property(m,'',getattr(u.MaterialProperty,'MP_'+prop))
 channel("""
float3 col=lerp(Paint, Pigment, inGate*.94);
col=lerp(col,float3(.014,.026,.039)*(.64+.55*shine),pane);
col=lerp(col,lerp(col,float3(.045,.037,.034),pool)*(.86-.3*film),glossArea);
return col;
""",'BASE_COLOR',-640)
 channel("float r=lerp(Gloss,.71+.12*shine,stone);r=lerp(r,lerp(.285,.055,max(film,pool)),glossArea);return lerp(clamp(r,.032,.94),.058+.062*shine,pane);",'ROUGHNESS',-260,True)
 channel("return normalize(float3(RockN.xy*(stone*.33+pane*.082)+RoadN.xy*glossArea*lerp(.19,.012,max(film,pool)),1));",'NORMAL',90)
 channel("return lerp(lerp(.34,.225,stone),.67,pane);",'SPECULAR',390,True)
 # The source uses linked random multipliers. Reading the unconnected socket default loses these lights.
 import ast
 lights={}
 for line in (root/'src/finishes.py').read_text(encoding='utf8').splitlines():
  if line.startswith(('GLOW={','GLOW.update({')):
   lights.update(ast.literal_eval(line[line.index('{'):line.rindex('}')+1]))
 code='float powerOut=saturate(Zones.y)*8.; if(abs(Gloss-.34)<.005){'
 for col,watts in lights.values():
  rgb=[((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(col)]
  code+=f'if(distance(Paint,{vec(rgb)})<.006)powerOut={float(watts):.5f};'
 if key=='09':code+='}if(behind>.5){powerOut*=.215;'
 channel(code+'}return powerOut*Paint;','EMISSIVE_COLOR',710)
 if key in ('09','12','13'):
  # Clear the pub entrance and lantern panes so the interior geometry is visible.
  setp(mat,blend_mode=u.BlendMode.BLEND_MASKED)
  region='26.77,-286.62,88.0' if key!='09' else '33.15,-239.8,75.0'
  extent='.36,.36,.32' if key!='09' else '.35,3.4,1.5'
  mask=custom({'W':(pos,''),'Z':(zone,'')},f'return (abs(Z.x-.245)<.06 && all(abs(W*.01-float3({region}))<float3({extent}))) ? 0. : 1.;','1',-410,1010)
  assert M.connect_material_property(mask,'',u.MaterialProperty.MP_OPACITY_MASK)
 M.recompile_material(mat)
 assert A.save_loaded_asset(mat,False)
cams=json.loads((root/'Work/album.json').read_text())
for key in os.getenv('EDIN_VIEWS',' '.join(sorted(cams)[1:])).split():create(key,cams[key])
u.log_warning('ALBUM_OK')
