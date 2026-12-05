import bpy,sys
out=sys.argv[sys.argv.index('--')+1]
for o in list(bpy.context.scene.objects):
  if o.type!='MESH': bpy.data.objects.remove(o)
t=0
for o in bpy.context.scene.objects:
  o.data.calc_loop_triangles();t+=len(o.data.loop_triangles)
  # drop unused material slots
  used={p.material_index for p in o.data.polygons}
print('TRIS',t)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_yup=True,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7,export_draco_position_quantization=14,export_draco_normal_quantization=10,export_materials='EXPORT',export_texcoords=True,export_image_format='WEBP',export_image_quality=88,export_normals=True,export_extras=False,export_cameras=False,export_lights=False)
