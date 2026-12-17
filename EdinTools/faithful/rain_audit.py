"""验收工具。只读取成片和 Cycles 湿面参数，不参与任何材质的生成。"""
import json,sys
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[2]
base=root/'Work/Full'
def load(path):
 a=cv2.imread(str(path),cv2.IMREAD_COLOR)
 if a is None:raise FileNotFoundError(path)
 return a
def check(key,frame):
 v=load(frame)
 h,w=v.shape[:2]
 ref=root/('Images/CyclesNative.png' if key=='01' else 'Images/Album/Cycles'+key+'.png')
 if not ref.exists():ref=root/'Images/Album'/('Cycles'+key+'.png')
 src=cv2.resize(load(ref),(w,h),interpolation=cv2.INTER_AREA)
 a,b=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(float) for x in (src,v)]
 report={'view':key,'mean_abs_rgb':round(float(np.abs(v.astype(float)-src).mean()),2)}
 mask=root/'Work/World'/('Surface'+key+'.png')
 if mask.exists():
  coat,smooth,rough=cv2.resize(load(mask),(w,h),interpolation=cv2.INTER_NEAREST).transpose(2,0,1)
  for typ,valid in [('water',(coat>248)&(smooth<6)),('film',(coat>227)&(coat<240)&(smooth<15))]:
   if valid.sum()<30:continue
   report[typ]=dict(n=int(valid.sum()),mae=round(float(np.abs(a-b)[valid].mean()),2),bias=round(float((b-a)[valid].mean()),2))
 return report
if __name__=='__main__':
 out=[]
 for frame in sorted((base/'Renders').glob('FullProof*_0000.png')):
  key=frame.stem[9:11]
  out.append(check(key,frame))
 (base/'RainAudit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
 print(json.dumps(out))
