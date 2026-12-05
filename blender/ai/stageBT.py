import bpy,bmesh,math
o=bpy.data.objects['ai_body'];me=o.data
bm=bmesh.new();bm.from_mesh(me)
for v in bm.verts:
  if abs(v.co.x)<0.08 and -0.4<v.co.y<0.05 and v.co.z>1.31: v.co.z=1.31
dl=[f for f in bm.faces if (lambda c:(c.z<0.10 and c.y>1.75) or (c.z<0.17 and c.y<-2.0 and abs(c.x)<0.97))(f.calc_center_median())]
print('DEL',len(dl));bmesh.ops.delete(bm,geom=dl,context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.to_mesh(me);bm.free()
W=[('FL',-1,1.35,.385),('FR',1,1.35,.385),('RL',-1,-1.60,.39),('RR',1,-1.60,.39)]
for nm,sx,yc,r in W:
  o=bpy.data.objects['ai_body']
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
  n=0
  for p in o.data.polygons:
    c=p.center
    if c.x*sx>0.68 and math.hypot(c.y-yc,c.z-r)<r+0.015: p.select=True;n+=1
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.separate(type='SELECTED');bpy.ops.object.mode_set(mode='OBJECT')
  w=[x for x in bpy.context.selected_objects if x!=o][0];w.name='wheel_'+nm;w.data.name='wheel_'+nm
  bpy.context.scene.cursor.location=(0,yc,r)
  bpy.ops.object.select_all(action='DESELECT');w.select_set(True);bpy.context.view_layer.objects.active=w
  bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
  print('WHEEL',nm,n,len(w.data.polygons))
for x in bpy.context.scene.objects:
  if x.type=='MESH':
    bpy.ops.object.select_all(action='DESELECT');x.select_set(True);bpy.context.view_layer.objects.active=x
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
    x.data.materials[0].name='CarTex'
tm=bpy.data.materials.new('TailEmissive')
tb=bmesh.new()
import numpy as np
pts=[]
for i in range(19):
  x0=i*0.1-0.95;ys=[v.co.y for v in me.vertices if x0<=v.co.x<x0+0.1 and 0.74<v.co.z<0.9]
  if ys: pts.append((x0+0.05,min(ys)))
P=np.array(pts);A=np.c_[np.ones(len(P)),P[:,0]**2,P[:,0]**4];cf=np.linalg.lstsq(A,P[:,1],rcond=None)[0]
yf=lambda x:cf[0]+cf[1]*x*x+cf[2]*x**4-0.01
N=40;row=[]
for i in range(N+1):
  x=-0.93+1.86*i/N;y=yf(x)
  row.append([tb.verts.new((x,y,z)) for z in (0.795,0.822)]+[tb.verts.new((x,y+0.03,z)) for z in (0.822,0.795)])
for i in range(N):
  a_,b_=row[i],row[i+1]
  for k in range(4): tb.faces.new((a_[k],a_[(k+1)%4],b_[(k+1)%4],b_[k]))
tb.faces.new(row[0][::-1]);tb.faces.new(row[-1])
bmesh.ops.recalc_face_normals(tb,faces=tb.faces)
print('TAILFIT',cf)
tl=bpy.data.meshes.new('tail');tb.to_mesh(tl);tb.free();tl.materials.append(tm)
to=bpy.data.objects.new('tail',tl);bpy.context.scene.collection.objects.link(to)
bpy.ops.object.select_all(action='DESELECT');to.select_set(True);bo=bpy.data.objects['ai_body'];bo.select_set(True);bpy.context.view_layer.objects.active=bo;bpy.ops.object.join()
bpy.ops.wm.save_as_mainfile(filepath='/workspace/roadsuction-car-work/ai/stageBT.blend')
