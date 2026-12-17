import os,json,unreal as u
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
u.log_warning('FULL_DATA '+str([k for k in dir(u.StaticMeshComponent) if 'primitive_data' in k]))
for i,f in enumerate(json.loads((base/'Programs.json').read_text())):
 if os.getenv('FAMILIES') and str(i) not in os.environ['FAMILIES'].split():continue
 m=u.EditorAssetLibrary.load_asset('/Game/City/Functions/'+f['name'])
 assert m
 u.MaterialEditingLibrary.recompile_material(m)
 u.log_warning('FULL_LOAD '+str(i))
u.log_warning('FULL_OK')
