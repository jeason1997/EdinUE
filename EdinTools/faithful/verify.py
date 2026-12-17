"""重新加载磁盘上的关卡，逐项核对实例、材质及原始相机位置。"""
import os,json,collections,math
from pathlib import Path
import unreal as u
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(n):return json.loads((base/(n+'.json')).read_text(encoding='utf8'))
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/FullView')
actors=E.get_all_level_actors()
geo={a.get_actor_label():a for a in actors if isinstance(a,u.StaticMeshActor) and str(a.get_folder_path()).startswith('City/')}
cams={a.get_actor_label():a for a in actors if isinstance(a,u.CineCameraActor)}
lamps=[a for a in actors if isinstance(a,(u.PointLight,u.RectLight,u.DirectionalLight))]
names=read('Bindings')
problems=[];slots={};count=0
for o in read('Actors'):
 a=geo.get(o['name'])
 if not a:problems.append(['missing',o['name']]);continue
 sm=a.static_mesh_component
 k=o['mesh']
 if sm.get_editor_property('static_mesh').get_name()!=k:problems.append(['mesh',o['name']])
 if k not in slots:slots[k]=read('Imported/'+k)['slots']
 for j,s in enumerate(slots[k]):
  count+=1
  m=sm.get_material(j)
  if not m or m.get_path_name().split('.')[0]!=names[o['slots'][int(s[5:])]]:problems.append(['material',o['name'],j])
for key,o in read('Cameras').items():
 cam=cams.get(o['name'])
 if not cam:problems.append(['camera',key]);continue
 p=cam.get_actor_location()
 if math.dist(o['p'],(p.x/100,-p.y/100,p.z/100))>.001:problems.append(['position',key])
 for prefix in ['FullCut','FullProof']:
  if not u.EditorAssetLibrary.does_asset_exist('/Game/'+prefix+key):problems.append([prefix,key])
if len(lamps)!=len(read('Lights')):problems.append(['lights',len(lamps)])
d=dict(actors=len(geo),meshes=len(slots),slots=count,cameras=len(cams),lights=len(lamps),errors=problems)
(base/'LevelAudit.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
u.log_warning('FULL_VERIFY '+str(d)[:260])
assert not problems
u.log_warning('FULL_OK')
