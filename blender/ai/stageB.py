import bpy,bmesh,math,sys,collections
from mathutils import Vector
o=bpy.data.objects['ai_body'];me=o.data
bpy.context.view_layer.objects.active=o;o.select_set(True)
bm=bmesh.new();bm.from_mesh(me)
def cut(co,no,flt):
  g=[f for f in bm.faces if flt(f.calc_center_median())]
  ge={e for f in g for e in f.edges}|set(g)|{v for f in g for v in f.verts}
  bmesh.ops.bisect_plane(bm,geom=list(ge),plane_co=co,plane_no=no)
for sx in (1,-1):
  cut((0,1.08,0),(0.24*sx,1,0),lambda c:c.z>0.8 and c.x*sx>=-0.02 and c.y>0.2 and abs(c.x)<0.9)
  cut((0,-1.0,0),(-0.24*sx,1,0),lambda c:c.z>0.8 and c.x*sx>=-0.02 and c.y<0 and abs(c.x)<0.9)
for sx in (1,-1): cut((sx*0.86,0,0),(1,0,0),lambda c:c.y>1.7 and c.z<0.5)
cut((0,0,0.44),(0,0,1),lambda c:c.y>1.7 and abs(c.x)<1.0 and c.z<0.6)
cut((0,0,0.21),(0,0,1),lambda c:c.z<0.35)
cut((0,0,0.9),(0,0,1),lambda c:abs(c.x)<0.9 and -1.3<c.y<1.3 and c.z>0.7)
bmesh.ops.triangulate(bm,faces=bm.faces)
rz=[f for f in bm.faces if (lambda c:(c.y<-2.25 and abs(c.x)<0.97 and 0.17<c.z<0.87))(f.calc_center_median())]
print('REARDEL',len(rz));bmesh.ops.delete(bm,geom=rz,context='FACES')
bm.to_mesh(me);bm.free();me.update()
# concavity via dirty vertex colors
bpy.ops.object.mode_set(mode='VERTEX_PAINT')
bpy.ops.paint.vertex_color_dirt(blur_strength=1,blur_iterations=1,clean_angle=180,dirt_angle=0,dirt_only=False)
bpy.ops.object.mode_set(mode='OBJECT')
ca=me.color_attributes.active_color
dirt=[0]*len(me.vertices)
if ca.domain=='POINT':
  for i,c in enumerate(ca.data): dirt[i]=c.color[0]
else:
  cnt=[0]*len(me.vertices)
  for l in me.loops: dirt[l.vertex_index]+=ca.data[l.index].color[0];cnt[l.vertex_index]+=1
  dirt=[d/max(c,1) for d,c in zip(dirt,cnt)]
import statistics
print('DIRT',min(dirt),statistics.median(dirt),max(dirt))
W=[('FL',-1,1.38,.38),('FR',1,1.38,.38),('RL',-1,-1.675,.39),('RR',1,-1.675,.39)]
NAMES=['Paint','Smoke','Carbon','Matte','LightEmissive','TailEmissive','Rubber','RimDark','Caliper','Trim','Chrome']
COL={'Paint':(.75,.05,.05,1),'Smoke':(.05,.05,.07,1),'Carbon':(.15,.15,.17,1),'Matte':(.01,.01,.01,1),'LightEmissive':(1,1,1,1),'TailEmissive':(1,0,0,1),'Rubber':(.03,.03,.03,1),'RimDark':(.12,.12,.13,1),'Caliper':(0,.8,1,1),'Trim':(.3,.3,.3,1),'Chrome':(.9,.9,.9,1)}
me.materials.clear()
for n in NAMES:
  m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.diffuse_color=COL[n];me.materials.append(m)
TH=float(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 0.42
wheelof=[None]*len(me.polygons)
for p in me.polygons:
  c=p.center;n=p.normal;dv=sum(dirt[v] for v in p.vertices)/len(p.vertices)
  m='Paint'
  for nm,sx,yc,r in W:
    d=math.hypot(c.y-yc,c.z-r)
    if c.x*sx>0.70 and d<r+0.012:
      wheelof[p.index]=nm
      m='Rubber' if d>0.75*r else ('Caliper' if (abs(c.x)<0.86 and 0.3*r<d<0.62*r and c.z>r and (c.y-yc)*1>0) else 'RimDark')
      break
  if wheelof[p.index] is None:
    if c.z>0.90 and abs(c.x)<0.80 and -1.0+0.24*abs(c.x)<c.y<1.08-0.24*abs(c.x): m='Smoke'
    elif c.z<0.21: m='Carbon'
    elif (c.y<-2.3 and abs(c.x)<0.99 and 0.17<c.z<0.885) or (c.y<-2.0 and abs(c.x)<0.95 and 0.17<c.z<0.85): m='Matte'
    elif c.y>1.7 and 0.21<c.z<0.44 and abs(c.x)<0.86 and n.y>-0.2: m='Matte'
    elif c.y>1.7 and c.z<0.44: m='Paint'
    elif c.y<-1.9 and n.z>0.6 and c.z>0.8: m='Paint'
    elif c.y>1.85 and 0.42<c.z<0.72 and 0.35<abs(c.x)<1.0 and dv<TH+0.1: m='LightEmissive'
    elif c.y>1.9 and c.z<0.45 and dv<TH+0.08: m='Matte'
    elif dv<TH: m='Matte'
  p.material_index=NAMES.index(m)

bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
nbr=[[g.index for e in f.edges for g in e.link_faces if g.index!=f.index] for f in bm.faces];bm.free()
SM={NAMES.index(x) for x in ('Paint','Matte')}
for it in range(6):
  lab=[p.material_index for p in me.polygons];new=lab[:]
  for i,l in enumerate(lab):
    if l not in SM or wheelof[i]: continue
    cnt=collections.Counter(lab[j] for j in nbr[i] if lab[j] in SM)
    if cnt:
      b,k=cnt.most_common(1)[0]
      if k>=2 and b!=l: new[i]=b
  for p in me.polygons: p.material_index=new[p.index]
import collections;print('MATS',collections.Counter(NAMES[p.material_index] for p in me.polygons))
# separate wheels
bm=bmesh.new();bm.from_mesh(me)
bm.faces.ensure_lookup_table()
for nm,sx,yc,r in W:
  fs=[bm.faces[i] for i,w in enumerate(wheelof) if w==nm]
  nb=bmesh.new()
  vm={}
  for f in fs:
    vs=[]
    for v in f.verts:
      if v.index not in vm: vm[v.index]=nb.verts.new(v.co-Vector((0,yc,r)))
      vs.append(vm[v.index])
    try: nf=nb.faces.new(vs);nf.material_index=f.material_index
    except ValueError: pass
  wm=bpy.data.meshes.new('wheel_'+nm);nb.to_mesh(wm);nb.free()
  for mm in me.materials: wm.materials.append(mm)
  wo=bpy.data.objects.new('wheel_'+nm,wm);wo.location=(0,yc,r);bpy.context.scene.collection.objects.link(wo)
  for f in wm.polygons: f.use_smooth=True
  print('WHEEL',nm,len(wm.polygons))
bmesh.ops.delete(bm,geom=[bm.faces[i] for i,w in enumerate(wheelof) if w],context='FACES')
bm.to_mesh(me);bm.free()
for f in me.polygons: f.use_smooth=True
bm=bmesh.new();bm.from_mesh(me)
def box(x0,x1,y0,y1,z0,z1,mat):
  r=bmesh.ops.create_cube(bm,size=1)
  vs=r['verts']
  for v in vs: v.co.x=x0 if v.co.x<0 else x1; v.co.y=y0 if v.co.y<0 else y1; v.co.z=z0 if v.co.z<0 else z1
  for f in {f for v in vs for f in v.link_faces}: f.material_index=NAMES.index(mat);f.smooth=False
def ring(cx,cz,r0,r1,y0,y1,mat,seg=28):
  r=bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r1,depth=y1-y0,matrix=__import__('mathutils').Matrix.Translation((cx,(y0+y1)/2,cz))@__import__('mathutils').Matrix.Rotation(math.pi/2,4,'X'))
  for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index=NAMES.index(mat);f.smooth=True
box(-0.975,0.975,-2.35,-2.28,0.40,0.92,'Matte');box(-0.93,0.93,-2.25,-2.15,0.13,0.42,'Matte');box(-0.93,0.93,-2.36,-2.20,0.38,0.41,'Carbon')
box(-0.955,0.955,-2.39,-2.36,0.80,0.845,'TailEmissive')
for sx in (-1,1):
  box(sx*0.93-0.025,sx*0.93+0.025,-2.39,-2.36,0.62,0.845,'TailEmissive')
for k in range(5):
  z=0.585+k*0.045;box(-0.84,0.84,-2.38,-2.36,z,z+0.018,'Carbon')
for x in (-0.78,-0.52,-0.26,0,0.26,0.52,0.78):
  box(x-0.012,x+0.012,-2.44,-2.22,0.12,0.38,'Carbon')
for sx in (-1,1):
  ring(sx*0.32,0.48,0.06,0.085,-2.42,-2.36,'Chrome')
  ring(sx*0.32,0.48,0.0,0.065,-2.425,-2.36,'Matte')
bm.to_mesh(me);bm.free()
me.color_attributes.remove(me.color_attributes.active_color) if me.color_attributes else None
bpy.ops.wm.save_as_mainfile(filepath='/workspace/roadsuction-car-work/ai/stageB.blend')
