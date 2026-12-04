# Game export: blender -b car_game.blend -P export.py -- out.glb
# Applies modifiers, joins all static parts into one 'vanta_body' object (one primitive per material),
# keeps wheel_FL/FR/RL/RR separate with hub origins, exports Draco GLB (+Y up, nose towards -Z in three.js).
import bpy, sys
out = sys.argv[sys.argv.index('--')+1]
col = bpy.data.collections['VANTA_GT']
for o in list(bpy.context.scene.objects):
    if o.name not in col.objects: bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT')
for o in col.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = col.objects[0]
bpy.ops.object.convert(target='MESH')  # applies modifiers on every selected object
static = [o for o in col.objects if not o.name.startswith('wheel_')]
bpy.ops.object.select_all(action='DESELECT')
for o in static: o.select_set(True)
bpy.context.view_layer.objects.active = [o for o in static if o.name == 'body'][0]
bpy.ops.object.join(); b = bpy.context.active_object; b.name = 'vanta_body'
for o in col.objects:
    for p in o.data.polygons: pass
ren = {'wheel_FL': 'wheel_FL', 'wheel_FR': 'wheel_FR', 'wheel_RL': 'wheel_RL', 'wheel_RR': 'wheel_RR'}
tri = 0
for o in col.objects:
    o.data.calc_loop_triangles(); tri += len(o.data.loop_triangles); print('OBJ', o.name, len(o.data.loop_triangles))
print('TRIS', tri)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
    export_draco_normal_quantization=10, export_draco_texcoord_quantization=10, export_materials='EXPORT', export_texcoords=False, export_normals=True,
    export_extras=False, export_cameras=False, export_lights=False)
print('EXPORTED', out)
