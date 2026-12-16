from pathlib import Path
import os,json
root=Path(os.environ['EDIN_ROOT'])
src=(root/'EdinTools/steps/import_detail.py').read_text().replace('/detail/*.fbx','/Work/World/Geometry/*.fbx').replace('/Game/Stone','/Game/Folio/Geometry')
exec(src)
parts=json.loads((root/'Work/World/parts.json').read_text())
assert all(A.does_asset_exist('/Game/Folio/Geometry/'+n) for n in parts)
u.log_warning('ALBUM_OK '+str(len(parts)))
