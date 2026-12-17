"""使用根目录工程，保留现有输入设置。"""
from pathlib import Path
import os,shutil
project=Path(os.environ['EDIN_PROJECT'])
assert project.is_file(),project
p=project.parent
for d in ['Content','Config','Saved']:(p/d).mkdir(exist_ok=True,parents=True)
ini=p/'Config/DefaultEngine.ini'
if not ini.exists():shutil.copyfile(p/'EdinTools/DefaultEngine.ini.template',ini)
s=ini.read_text(encoding='utf-8-sig').replace('/Game/BridgeView','/Game/FullView')
if 'r.ClearCoatNormal=' not in s:s=s.replace('r.PathTracing=True','r.PathTracing=True\nr.ClearCoatNormal=True')
ini.write_text(s,encoding='utf8')
