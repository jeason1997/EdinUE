"""创建隔离的完整工程，不改动旧关卡。"""
from pathlib import Path
import os,json,shutil
root=Path(os.environ['EDIN_ROOT'])
p=root/'Work/Full/City'
for d in ['Content','Config','Saved']:(p/d).mkdir(exist_ok=True,parents=True)
cfg=json.loads((root/'EdinUE.uproject').read_text())
for name in ['USDImporter','InterchangeOpenUSD']:
 cfg['Plugins'].append(dict(Name=name,Enabled=True))
(p/'FullCity.uproject').write_text(json.dumps(cfg,indent=2))
ini=(root/'EdinTools/DefaultEngine.ini.template').read_text()
ini=ini.replace('r.PathTracing=True','r.PathTracing=True\nr.ClearCoatNormal=True').replace('/Game/BridgeView','/Engine/Maps/Entry')
(p/'Config/DefaultEngine.ini').write_text(ini)
