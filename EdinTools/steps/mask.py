import os
from pathlib import Path
p=Path(os.environ['EDIN_ROOT']+'/EdinTools/steps')
s=(p/'review.py').read_text(encoding='utf-8')
s=s[:s.index('L=u.get_editor_subsystem')]
s=s.replace('smoothstep(60.,64.,loc.z)','smoothstep(68.5,71.2,loc.z)*smoothstep(.009,.018,(loc.z-65.77)/max(-loc.y,1.))*(1.-max(street,pool))')
s=s.replace('stage=src',"""src=src.replace('float ground=max(street,pool)*inMap;', 'float ground=max(street,pool)*inMap*(1-smoothstep(148.,159.8,-loc.y));')
src=src.replace('Film.r*.255','Film.r*.27').replace('float3(1.12,.97,.92)','float3(1.29,.978,.83)').replace('ripple*.47+.029','ripple*.40+.031')
src=src.replace('float3 c=Paint;', 'float3 c=lerp(Paint,float3(.045,.039,.035),pool);')
src=src.replace('return c;', 'return c*(1.-.13*ground*smoothstep(4.,6.,abs(loc.x)));')
stage=src""")
exec(s)
u.log_warning('MASK_SAVED')
