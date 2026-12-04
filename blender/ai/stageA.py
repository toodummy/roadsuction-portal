import bpy,sys,math,mathutils,bmesh
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='hy_white.glb')
obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0]
if len(obs)>1: bpy.ops.object.join()
o=bpy.context.active_object
for e in [x for x in bpy.context.scene.objects if x!=o]: bpy.data.objects.remove(e)
o.parent=None
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
me=o.data
# orient: front at -Y -> rotate 180 about Z so nose is +Y (exports to -Z in three.js)
co=[v.co.copy() for v in me.vertices]
mn=Vector([min(c[i] for c in co) for i in range(3)]);mx=Vector([max(c[i] for c in co) for i in range(3)])
s=5.27/(mx.y-mn.y)
M=mathutils.Matrix.Rotation(math.pi,4,'Z')@mathutils.Matrix.Scale(s,4)@mathutils.Matrix.Translation(-Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z)))
me.transform(M);me.update()
# clean: remove loose small parts, merge doubles
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
bm.to_mesh(me);bm.free()
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='LOOSE');bpy.ops.object.mode_set(mode='OBJECT')
parts=[x for x in bpy.context.scene.objects if x.type=='MESH']
parts.sort(key=lambda x:-len(x.data.vertices));print('PARTS',[len(p.data.vertices) for p in parts[:10]],len(parts))
for p in parts:
  if len(p.data.vertices)<200: bpy.data.objects.remove(p)
parts=[x for x in bpy.context.scene.objects if x.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for p in parts:p.select_set(True)
bpy.context.view_layer.objects.active=parts[0];
if len(parts)>1: bpy.ops.object.join()
o=bpy.context.active_object;o.name='ai_body';me=o.data
d=o.modifiers.new('d','DECIMATE');d.ratio=92000/len(me.polygons);d.use_collapse_triangulate=True
bpy.ops.object.modifier_apply(modifier='d')
co=[v.co for v in me.vertices]
mn=Vector([min(c[i] for c in co) for i in range(3)]);mx=Vector([max(c[i] for c in co) for i in range(3)])
print('TRIS',len(me.polygons),'BB',tuple(mn),tuple(mx))
# contact patches
for sx in(-1,1):
  for sy in(-1,1):
    pts=[c for c in co if c.z<0.04 and c.x*sx>0.4 and c.y*sy>0.5]
    if pts:
      cy=sum(p.y for p in pts)/len(pts);cx=sum(p.x for p in pts)/len(pts)
      print('PATCH',sx,sy,len(pts),round(cx,3),round(cy,3),round(min(p.x for p in pts),3),round(max(p.x for p in pts),3),round(min(p.y for p in pts),3),round(max(p.y for p in pts),3))
# side profile: for x outer slab, y extents by z bin near each axle
bpy.ops.wm.save_as_mainfile(filepath='/workspace/roadsuction-car-work/ai/stageA.blend')
