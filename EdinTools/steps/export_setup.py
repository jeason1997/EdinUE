import bpy
s=next(s for s in bpy.data.scenes if s.name.startswith("01 "))
bpy.context.window.scene=s
# Match the geometry of the original UE conversion. This is an unsaved export process.
for o in bpy.data.objects:
 for modifier in o.modifiers:
  if modifier.type in {"BEVEL","SUBSURF"}: modifier.show_render=False
s.render.use_simplify=True
s.cycles.texture_limit_render="512"
s.render.simplify_subdivision_render=0
