"""从原始灯光记录统一转换照度，保留各光源相对功率。"""
# 根据多机位的原版参考和两次实测校准。这些比例是引擎间近似值。
def intensity(kind,power):
 return power*{'SUN':1.95,'POINT':.48,'AREA':.48}[kind]
sky_power=.86
