import os,gc
from pathlib import Path
import unreal as u

root = Path(os.environ["EDIN_ROOT"])
for name in os.environ["EDIN_STEPS"].split():
    path = root / "EdinTools/steps" / (name + ".py")
    u.log_warning("EDIN_STEP " + name)
    ns={"__file__": str(path), "__name__":"__main__"}
    exec(compile(path.read_text(encoding="utf8"), str(path), "exec"), ns)
    ns.clear()
    gc.collect()
    u.SystemLibrary.collect_garbage()
u.log_warning("EDIN_GROUP_COMPLETE")
