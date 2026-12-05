import bpy
tot=0
for o in bpy.context.scene.objects:
  if o.type!='MESH' or o.name=='tail': continue
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  m=o.modifiers.new('s','SUBSURF');m.levels=1;m.render_levels=1;m.uv_smooth='PRESERVE_BOUNDARIES';m.boundary_smooth='PRESERVE_CORNERS'
  bpy.ops.object.modifier_apply(modifier='s')
  n=len(o.data.polygons)*2
  tgt=(70000 if o.name=='ai_body' else 5000)
  if n>tgt:
    d=o.modifiers.new('d','DECIMATE');d.ratio=tgt/n;d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
  bpy.ops.object.shade_smooth_by_angle(angle=0.9)
  o.data.calc_loop_triangles();tot+=len(o.data.loop_triangles);print('OBJ',o.name,len(o.data.loop_triangles))
print('TOT',tot)
bpy.ops.wm.save_as_mainfile(filepath='/workspace/roadsuction-car-work/ai/stageBT2.blend')
