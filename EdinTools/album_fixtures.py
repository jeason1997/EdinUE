"""核对每盏补光灯附近是否已有原作者建好的发光体。"""
from pathlib import Path
import json,numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[1]
world=root/'Work/World'
lights=json.loads((root/'lighting.json').read_text(encoding='utf8'))
points=np.array([l['p'] for l in lights])
matches={}
for f in sorted(world.glob('bucket*.bin')):
    bits=int(f.stem[6:])
    if bits>=8192:continue
    a=np.memmap(f,dtype='f',mode='r').reshape(-1,15)
    luminous=(abs(a[:,12]-.34)<.002)&(a[:,9]>.91)&(a[:,10]>.34)
    if not luminous.any():continue
    xyz=a[luminous,:9].reshape(-1,3,3).mean(1)
    d,_=cKDTree(xyz).query(points)
    for i in np.where(d<.295)[0]:
        label='Calton_Bulb'+str(i)
        matches[label]=matches.get(label,0)|bits
        print(label,lights[i]['name'],round(d[i],3))
(world/'fixtures.json').write_text(json.dumps(matches))
