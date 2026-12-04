# Studio beauty renders of car.blend (Cycles CPU). blender -b car.blend -P render.py -- outdir [samples] [shots]
import bpy, math, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index('--')+1:]
OUT = argv[0]; SAMP = int(argv[1]) if len(argv) > 1 else 48; SHOTS = argv[2].split(',') if len(argv) > 2 else ['front', 'rear', 'side']
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMP; S.cycles.use_denoising = True
import os; S.render.resolution_x, S.render.resolution_y = (1280, 720) if os.environ.get('HQ') else (960, 540); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.cycles.max_bounces = 6; S.cycles.transmission_bounces = 4
w = bpy.data.worlds.new('studio'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = .45; ramp.color_ramp.elements[0].color = (.02, .022, .026, 1)
ramp.color_ramp.elements[1].position = .75; ramp.color_ramp.elements[1].color = (.55, .6, .68, 1)
nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); fl = bpy.context.active_object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; p = fm.node_tree.nodes['Principled BSDF']
p.inputs['Base Color'].default_value = (.035, .036, .04, 1); p.inputs['Roughness'].default_value = .28; fl.data.materials.append(fm)
def area(loc, size, e, col=(1, 1, 1), sz=None):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = e; L.data.color = col
    L.data.shape = 'RECTANGLE'; L.data.size = size; L.data.size_y = sz or size
    L.rotation_euler = (Vector((0, 0, 0))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return L
area((0, 0, 6), 3.5, 2600, sz=8)          # long softbox overhead
area((-6, 3, 2.5), 3, 900, (1, .95, .9))  # key
area((6, -3, 2.0), 3, 700, (.8, .9, 1))   # rim
area((0, -7, 1.5), 4, 350)
area((0, 7, 1.5), 4, 350)
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
SH = {'front': ((-4.4, 5.6, 1.35), (0, .25, .5), 40), 'rear': ((4.6, -5.8, 1.5), (0, -.2, .55), 40), 'side': ((-8.0, 0, .85), (0, 0, .58), 45),
      'top': ((-3.2, 3.6, 3.6), (0, 0, .4), 40), 'wheel': ((-2.2, 2.6, .55), (-.9, 1.64, .4), 45), 'night': ((-4.4, 5.6, 1.35), (0, .25, .5), 40)}
for name in SHOTS:
    loc, tgt, lens = SH[name]; co.location = loc; cam.lens = lens
    co.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    S.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True); print('RENDERED', name)
