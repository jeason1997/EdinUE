"""将 Blender 作者生成的实际节点图翻译成 UE 材质函数。静态等构图共用父材质。"""
from pathlib import Path
import os,json,collections,re,hashlib
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(k):return json.loads((base/(k+'.json')).read_text(encoding='utf8'))
graphs=read('Graphs')
groups=read('Groups')
def fmt(v):
 return repr(float(v))
class Compiler:
 def __init__(self,g):
  self.nodes={n['name']:n for n in g}
  self.code=[];self.values=[];self.memo={};self.tex=[];self.flags=set();self.heights=[]
  self.bytype={n['kind']:n for n in g}
 def literal(self,v):
  if isinstance(v,list):v=v[:3]
  self.values.append(v);return '@'+str(len(self.values)-1)+'@'
 def pin(self,n,p):
  i=n['inputs'][p] if isinstance(p,int) else next(i for i in n['inputs'] if i[0]==p)
  if not i[3]:return self.literal(i[2])
  name,out=i[3]
  ref,vec=self.get(name,out)
  target=i[1] in ('RGBA','VECTOR')
  if vec and not target:return 'dot('+ref+',float3(.2126,.7152,.0722))'
  if target and not vec:return ref+'.xxx'
  return ref
 def get(self,name,out):
  if (name,out) not in self.memo:
   n=self.nodes[name];expr,vec=self.eval(n,out)
   ref='q'+str(len(self.code))
   self.code.append(('float3 ' if vec else 'float ')+ref+'='+expr+';')
   self.memo[name,out]=(ref,vec)
  return self.memo[name,out]
 def eval(self,n,out):
  k=n['kind'];p=lambda key:self.pin(n,key)
  if k=='VALUE':return self.literal(n['value']),0
  if k=='ATTRIBUTE':return {'Patina':'Face.y','Quarry':'Face.x','Road mist':'Mist','Axle span':'Axle'}[n['attribute_name']],0
  if k=='OBJECT_INFO':return 'SeedVal',0
  if k=='TEX_COORD':return {'Object':'localPos','UV':'float3(OrigUV,0.)','Generated':'boundsPos'}[out],1
  if k=='NEW_GEOMETRY':
   if out=='Pointiness':self.flags.add('pointiness');return 'Curvature',0
   return ('worldPos' if out=='Position' else 'surfN'),1
  if k=='AMBIENT_OCCLUSION':
   self.flags.add('ambient_occlusion')
   return 'occlusion',0
  if k=='GROUP':
   old=self.nodes
   self.nodes={i['name']:i for i in groups[n['group']]}
   prev=self.memo;self.memo={}
   val=self.pin(next(i for i in self.nodes.values() if i['kind']=='GROUP_OUTPUT'),out)
   self.memo=prev;self.nodes=old
   return val,0
  if k=='MAP_RANGE':
   a,b,c,d,e=map(p,range(5))
   return f'lerp({d},{e},saturate(({a}-({b}))/({c}-({b}))))',0
  if k=='MATH':
   op=n['operation']
   pattern={'ADD':'({0}+{1})','MULTIPLY':'({0}*{1})','SUBTRACT':'({0}-({1}))','MULTIPLY_ADD':'({0}*{1}+{2})','FRACT':'frac({0})','MINIMUM':'min({0},{1})','MAXIMUM':'max({0},{1})','ABSOLUTE':'abs({0})','SINE':'sin({0})','FLOOR':'floor({0})','SQRT':'sqrt(max(0.,{0}))','MODULO':'fmod({0},{1})','FLOORED_MODULO':'(frac({0}/{1})*{1})','PINGPONG':'abs(frac(({0}-({1}))/(2.*{1}))*2.*{1}-({1}))'}[op]
   value=pattern.format(*[p(i) if '{'+str(i)+'}' in pattern else '' for i in range(3)])
   return ('saturate('+value+')' if n.get('use_clamp') else value),0
  if k=='VECT_MATH':return p(0)+{'ADD':'+','MULTIPLY':'*'}[n['operation']]+p(1),1
  if k=='MIX_RGB':
   a,b,c=map(p,range(3))
   if n['blend_type']=='MULTIPLY':c=f'({b}*{c})'
   return f'lerp({b},{c},saturate({a}))',1
  if k in ('SEPXYZ','SEPARATE_COLOR'):
   return p(0)+'.'+dict(X='x',Y='y',Z='z',Red='x',Green='y',Blue='z')[out],0
  if k=='TEX_NOISE':
   args=','.join([p(0)+'*'+p('Scale'),p('Detail'),p('Roughness'),p('Lacunarity'),p('Distortion')])
   vals=[f'ops.noise3({args},{j}.)' for j in (0,3,4)]
   return ('float3('+','.join(vals)+')',1) if out=='Color' else (vals[0],0)
  if k=='TEX_VORONOI':
   self.flags.add('voronoi')
   return 'ops.cell3('+p(0)+'*'+p('Scale')+','+p('Randomness')+','+('true' if n['feature']=='DISTANCE_TO_EDGE' else 'false')+').'+('yzw' if out=='Color' else 'x'),out=='Color'
  if k=='TEX_IMAGE':
   spec=[n['file'],n['space']]
   if spec not in self.tex:self.tex.append(spec)
   t='Tex'+str(self.tex.index(spec));v=p(0)
   if n['projection']=='BOX':return f'ops.boxMap({t},{t}Sampler,{v},localN,'+fmt(n['projection_blend'])+')',1
   return f'{t}.SampleLevel({t}Sampler,float2({v}.x,1.-{v}.y),0).rgb',1
  if k=='NORMAL_MAP':
   self.flags.add('normal_map')
   return 'normalize(surfN+('+p(1)+'.r*2.-1.)*axisX*'+p(0)+'+('+p(1)+'.g*2.-1.)*axisY*'+p(0)+')',1
  if k=='BUMP':
   self.flags.add('bump')
   nh=p('Normal') if n['inputs'][-1][3] else 'surfN'
   h=p('Height');strength=p('Strength');dist=p('Distance')
   idx=len(self.heights);self.heights.append(h)
   self.code.append(f'if(index==1)hx{idx}={h};if(index==2)hy{idx}={h};')
   sign='+' if n.get('invert') else '-'
   return f'normalize({nh}{sign}({strength}*{dist}/eps)*((hx{idx}-{h})*axisX+(hy{idx}-{h})*axisY))',1
  if k=='FRESNEL':
   norm=p(1) if n['inputs'][1][3] else 'surfN'
   return 'ops.fr('+p(0)+',dot('+norm+',eyeDir))',0
  raise ValueError((k,out))
 def build(self):
  b=self.bytype['BSDF_PRINCIPLED'];p=lambda x:self.pin(b,x)
  has=lambda x:next(a[3] or a[2] for a in b['inputs'] if a[0]==x)
  mode='opaque'
  rgb=p('Base Color');rough=p('Roughness');metal=p('Metallic');ior=p('IOR');sp=p('Specular IOR Level')
  emission=p('Emission Color')+'*'+p('Emission Strength')
  linked=lambda x:any(i[0]==x and i[3] for i in b['inputs'])
  normal=p('Normal') if linked('Normal') else 'surfN'
  coat=p('Coat Weight');cr=p('Coat Roughness')
  if has('Coat Weight'):mode='coat'
  cn=p('Coat Normal') if linked('Coat Normal') else normal
  if mode=='coat' and (has('Coat IOR')!=1.5 or has('Coat Tint')!=[1.,1.,1.,1.]):
   # 将着色器中的涂层吸收和折射率换算到 UE 固定折射率的清漆模型。
   tint=p('Coat Tint');eta=p('Coat IOR')
   self.code.extend([f'float coatCos=saturate(abs(dot(normalize({cn}),eyeDir)));',
                     f'float filmIndex=max(1.0001,{eta});',
                     'float travel=rsqrt(max(1.e-5,1.-(1.-coatCos*coatCos)/(filmIndex*filmIndex)));',
                     f'float3 filmThrough=lerp(float3(1.,1.,1.),pow(max({tint},1.e-6),travel),saturate({coat}));',
                     f'float filmWeight=saturate({coat}*ops.fr(filmIndex,coatCos)/max(.0001,ops.fr(1.5,coatCos)));'])
   rgb=f'({rgb}*filmThrough)'
   # 原节点的积水边界决定底层从空气接触过渡到水接触的区域。
   boundary=next((n for n in self.nodes.values() if n['tag']=='Puddle boundary' and n['kind']=='MIX_RGB'),None)
   if boundary:
    pool=self.pin(boundary,0)
    self.code.append(f'float substrateIndex={ior}/lerp(1.,filmIndex,saturate({pool}));')
    ior='substrateIndex'
   coat='filmWeight'
  opacity='1.';sub='float3(0.,0.,0.)'
  if 'MIX_SHADER' in self.bytype:
   mix=self.bytype['MIX_SHADER'];factor=self.pin(mix,0)
   if 'BSDF_TRANSPARENT' in self.bytype:
    mode='glass'
    tint=self.pin(self.bytype['BSDF_TRANSPARENT'],0)
    if mix['inputs'][1][3][0]==b['name']:factor='(1.-'+factor+')'
    opacity=f'saturate(1.-(1.-{factor})*dot({tint},float3(.2126,.7152,.0722)))'
    # 透射损失包含吸收。UE 会再次乘覆盖率，只把混合着色器中真正反射的部分分给高光。
    rgb=f'({rgb}*saturate(({factor})/max(1.e-5,{opacity})))'
   else:
    mode='leaf'
    sub=self.pin(self.bytype['BSDF_TRANSLUCENT'],0)+'*'+factor
  elif has('Transmission Weight'):
   mode='glass';opacity='1.-'+p('Transmission Weight')
  if has('Sheen Weight'):self.flags.add('sheen')
  result=dict(BaseColor=rgb,Metallic=metal,Roughness=rough,Specular=f'saturate(25.*{sp}*pow(abs(({ior}-1.)/({ior}+1.)),2.))',EmissiveColor=emission,Normal=normal,ClearCoat=coat,ClearCoatRoughness=cr,Opacity=opacity,SubsurfaceColor=sub,UnderNormal=normal)
  if mode=='coat':result['Normal']=cn
  body=''.join(f'float hx{j}=0.,hy{j}=0.;' for j in range(len(self.heights)))+'\n'
  body+="""float3 surfN=normalize(float3(NormalIn.x,-NormalIn.y,NormalIn.z));
float3 localN=normalize(float3(dot(InvX,surfN)/max(dot(InvX,InvX),1e-12),dot(InvY,surfN)/max(dot(InvY,InvY),1e-12),dot(InvZ,surfN)/max(dot(InvZ,InvZ),1e-12)));
float3 eyeDir=float3(Eye.x,-Eye.y,Eye.z);
float3 axisX=normalize(cross(abs(surfN.z)>.92?float3(0,1,0):float3(0,0,1),surfN));
float3 axisY=cross(surfN,axisX);
float eps=.0005;
float3 resultColor=0.;
float occlusion=1.,Curvature=.5;
"""
  body+=('[loop]for(int index=2;index>=0;index--){' if self.heights else '{int index=0;')
  body+="""
float3 dp=eps*(index==1?axisX:(index==2?axisY:float3(0,0,0)));
float3 localPos=float3(LocalXY,ZGX.x)+float3(dot(InvX,dp),dot(InvY,dp),dot(InvZ,dp));
float3 worldPos=float3(World.x,-World.y,World.z)*.01+dp;
float3 boundsPos=float3(ZGX.y,GenYZ);
"""
  body+='\n'.join(self.code)+'\nif(index==0){\n'
  for k,v in result.items():
   if k in ('Normal','UnderNormal'):v=f'({v}*float3(1.,-1.,1.))'
   body+=('resultColor' if k=='BaseColor' else 'E'+k)+'='+v+';\n'
  body+='}}\nreturn resultColor;'
  return (mode,body,tuple(x[1] for x in self.tex)),dict(values=self.values,tex=self.tex,flags=sorted(self.flags))
def compile_all():
 families=collections.defaultdict(dict)
 for name,g in graphs.items():
  key,params=Compiler(g).build()
  families[key][name]=params
 out=[]
 for j,((mode,code,types),members) in enumerate(families.items()):
  constants=list(zip(*(m['values'] for m in members.values())))
  params={}
  for i,vals in enumerate(constants):
   val=vals[0]
   if any(v!=val for v in vals):
    var='Param'+str(i);params[var]=i;expr=var
   else:expr='float3('+','.join(map(fmt,val))+')' if isinstance(val,list) else fmt(val)
   code=code.replace('@'+str(i)+'@',expr)
  assert '@' not in code
  out.append(dict(name='Family%03d'%j,mode=mode,code=code,params=params,members=members))
 (base/'Programs.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
 print('PROGRAMS',len(out),sum(len(f['members']) for f in out),max(len(f['params']) for f in out))
if __name__=='__main__':compile_all()
