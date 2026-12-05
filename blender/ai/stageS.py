import bpy,bmesh
o=bpy.data.objects['ai_body'];bpy.context.view_layer.objects.active=o;o.select_set(True)
n0=len(o.data.polygons)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.symmetrize(direction='POSITIVE_X',threshold=0.004)
bpy.ops.mesh.remove_doubles(threshold=0.002)
# smooth the lower front splitter / bumper edge region
bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
for v in o.data.vertices: v.select=(v.co.y>1.7 and v.co.z<0.2)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.vertices_smooth(factor=0.6,repeat=4)
bpy.ops.object.mode_set(mode='OBJECT')
m=o.modifiers.new('ls','LAPLACIANSMOOTH');m.lambda_factor=0.3;m.iterations=2;m.use_volume_preserve=True;m.use_normalized=True
bpy.ops.object.modifier_apply(modifier='ls')
print('SYM',n0,len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath='/workspace/roadsuction-car-work/ai/stageS.blend')
import numpy as np,math
o=bpy.data.objects['ai_body'];me=o.data
mat=me.materials[0];img=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'][0].image
W,H=img.size;px=np.array(img.pixels[:],dtype=np.float32).reshape(H,W,4)
uv=me.uv_layers.active.data
cm=bpy.data.materials.new('Carbon');cm.diffuse_color=(.02,.02,.025,1);me.materials.append(cm);ci=len(me.materials)-1
WH=[(-1,1.35,.40),(1,1.35,.40),(-1,-1.60,.41),(1,-1.60,.41)]
n=0
for p in me.polygons:
  c=p.center
  if any(c.x*sx>0.6 and math.hypot(c.y-yc,c.z-r)<r+0.03 for sx,yc,r in WH): continue
  u=sum(uv[l].uv.x for l in p.loop_indices)/p.loop_total;v=sum(uv[l].uv.y for l in p.loop_indices)/p.loop_total
  t=px[min(H-1,max(0,int(v*H))),min(W-1,max(0,int(u*W)))]
  r,g,b=t[0],t[1],t[2];l=max(r,g,b)
  red=(r-max(g,b))/max(l,1e-3)
  if red<0.45 and (l<0.45 or c.z<0.45) and not (c.z>0.85 and abs(c.x)<0.8 and -1.2<c.y<1.3):  # keep greenhouse textured
    p.material_index=ci;n+=1
print('CARBON',n)
bpy.ops.wm.save_as_mainfile(filepath='/workspace/roadsuction-car-work/ai/stageS.blend')
