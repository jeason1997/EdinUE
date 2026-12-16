import unreal
_args = unreal.SystemLibrary.get_command_line().lower().split()
if '-game' not in _args and not any(x.startswith('-run=') for x in _args):
    import bridge_fly
    bridge_fly.install()
