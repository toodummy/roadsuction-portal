# ROADSUCTION "VANTA GT" - original procedural hypercar built in Blender (bpy). Not modelled on any real car or brand.
# Usage: blender -b -P car.py -- [--level N] [--out file.blend] [--game]
# Design coordinates are written in game space (x right, y up, z backwards; nose at -z) and converted with B().
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k, d):
    return argv[argv.index(k)+1] if k in argv else d
LEVEL = int(arg('--level', '2')); OUT = arg('--out', '/workspace/roadsuction-car-work/blender/car.blend'); GAME = '--game' in argv
TSEG = 64 if GAME else 128

def B(x, y, z): return Vector((x, -z, y))
cl = lambda v, a, b: max(a, min(b, v))
def ss(a, b, v):
    t = cl((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
lerp = lambda a, b, t: a+(b-a)*t
def mono(K):
    n = len(K); X = [k[0] for k in K]; Y = [k[1] for k in K]
    d = [(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(n-1)]; m = [0]*n; m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n-1): m[i] = 0 if d[i-1]*d[i] <= 0 else (d[i-1]+d[i])/2
    for i in range(n-1):
        if d[i] == 0: m[i] = m[i+1] = 0; continue
        a = m[i]/d[i]; b = m[i+1]/d[i]; h = a*a+b*b
        if h > 9: t = 3/math.sqrt(h); m[i] = t*a*d[i]; m[i+1] = t*b*d[i]
    def f(z):
        if z <= X[0]: return Y[0]
        if z >= X[-1]: return Y[-1]
        i = 0
        while z > X[i+1]: i += 1
        h = X[i+1]-X[i]; t = (z-X[i])/h; t2 = t*t; t3 = t2*t
        return (2*t3-3*t2+1)*Y[i]+(t3-2*t2+t)*h*m[i]+(-2*t3+3*t2)*Y[i+1]+(t3-t2)*h*m[i+1]
    return f

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
def srgb(h):
    c = [((h >> 16) & 255)/255, ((h >> 8) & 255)/255, (h & 255)/255]
    return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def mat(name, col, met=0., rough=.5, coat=0., coatr=.03, emis=None, es=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = srgb(col); p.inputs['Metallic'].default_value = met; p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = coatr
    if emis is not None: p.inputs['Emission Color'].default_value = srgb(emis); p.inputs['Emission Strength'].default_value = es
    return m
M = {
 'Paint': mat('Paint', 0xff2a0c, .5, .3, 1, .02),
 'Glass': mat('Glass', 0x0b121a, .0, .02, 1, .0),
 'Chrome': mat('Chrome', 0xf2f4f7, 1, .06),
 'Carbon': mat('Carbon', 0x16181c, .35, .32, .8, .08),
 'Rubber': mat('Rubber', 0x111214, 0, .85),
 'Rim': mat('Rim', 0x8b9098, 1, .22, .6, .05),
 'RimDark': mat('RimDark', 0x1b1d21, .9, .35),
 'Trim': mat('Trim', 0x07080a, .3, .25, .7, .05),
 'Matte': mat('Matte', 0x050607, .1, .8),
 'Disc': mat('Disc', 0x6e7278, .9, .4),
 'Caliper': mat('Caliper', 0x0fc4f0, .2, .3, 1, .05, emis=0x00b8ff, es=.15),
 'LightEmissive': mat('LightEmissive', 0xf4f8ff, 0, .2, emis=0xeaf4ff, es=12),
 'TailEmissive': mat('TailEmissive', 0xff1a1a, 0, .3, emis=0xff1a1a, es=10),
 'ThrusterEmissive': mat('ThrusterEmissive', 0x0a1a20, 0, .3, emis=0x5fd0ff, es=8),
 'Smoke': mat('Smoke', 0x05070a, .3, .05, 1, .0),
}
CAR = bpy.data.collections.new('VANTA_GT'); S.collection.children.link(CAR)
def relink(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    CAR.objects.link(o); return o
def obj_from_bm(name, bm, mats, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(M[m])
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); CAR.objects.link(o); return o
def mod_apply(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items(): setattr(m, k, v)
    return m
def apply_all(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)

# ---------------- body profile (LAVA RED design language)
zF, zR = -2.64, 2.62
Yb = mono([[zF, .2], [-2.3, .15], [-1.5, .13], [1.5, .13], [2.3, .17], [zR, .24]])
W = mono([[zF, .72], [-2.45, .9], [-2.05, .99], [-1.64, 1.03], [-1.2, 1.0], [-.5, .94], [.2, .95], [.9, 1.06], [1.55, 1.11], [2.2, 1.08], [zR, 1.0]])
Ysh = mono([[zF, .34], [-2.4, .5], [-2.05, .66], [-1.64, .8], [-1.2, .75], [-.75, .64], [0, .63], [.6, .72], [1.15, .86], [1.6, .91], [2.2, .86], [zR, .79]])
Ybl = mono([[zF, .38], [-2.4, .52], [-1.9, .64], [-1.3, .69], [-.9, .74], [0, .8], [.8, .86], [1.5, .92], [2.2, .92], [zR, .86]])
Ydk = mono([[zF, .37], [-2.4, .49], [-1.9, .58], [-1.4, .64], [-.95, .71], [0, .79], [1.5, .93], [2.2, .94], [zR, .88]])
Wb = mono([[zF, .48], [-2.0, .66], [-1.3, .73], [-.8, .79], [0, .81], [1.0, .87], [1.6, .9], [2.2, .86], [zR, .78]])
zA, zC = -1.02, 1.95
Ycab = mono([[zA, .72], [-.75, .93], [-.4, 1.08], [0, 1.155], [.4, 1.165], [.85, 1.1], [1.3, 1.0], [1.95, .92]])
Wrc = mono([[zA, .66], [-.4, .62], [.3, .58], [.9, .5], [1.5, .4], [zC, .34]])
def cab(z): return 0 if (z <= zA or z >= zC) else max(0, Ycab(z)-Ydk(z))
Yc = lambda z: Ydk(z)+cab(z)
cw = lambda z: ss(0, .1, cab(z))
WHL = [(.86, -1.64, .385, .30, 'F'), (.92, 1.6, .405, .36, 'R')]
def ef(z):
    f = max(0, .13-(z-zF))/.13; r = max(0, .14-(zR-z))/.14; q = max(f, r); return math.sqrt(max(0, 1-q*q))
def scoop(x, y, z):
    ax = abs(x)
    if ax < .6: return x
    wz = ss(-.05, .75, z)*(1-ss(1.06, 1.16, z)); wy = ss(.3, .42, y)*(1-ss(.66, .76, y))
    return x-math.copysign(.09*wz*wy*ss(.6, .85, ax), x)
def warpf(z):
    return (.39-.454*(z+.85))*ss(-1.7, -1.15, z)*(1-ss(1.35, 1.85, z))
def half(z):
    w = W(z); ysh = Ysh(z); c = cw(z); yc = Yc(z); wb = Wb(z); ybl = max(Ybl(z), ysh+.035)
    wr = lerp(wb*.62, Wrc(cl(z, zA, zC)), c); yb = Yb(z)
    p5 = (wb, ybl); p6 = (wr, ybl+(yc-ybl)*lerp(.55, .88, c)); p7 = (wr*.5, yc-.005-.012*c)
    L = lambda a, b, t: (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
    mid = L(p5, p6, .5); mid = (mid[0]+.012*c, mid[1])
    return [(w*.55, yb), (w*.9, yb), (w*.95, yb+.1), (w*.985, lerp(yb+.1, ysh, .55)), (w*.997, ysh-.028), (w, ysh), (w*.985, ysh+.014), (w*.93, ysh+.045),
            p5, L(p5, p6, .07), mid, L(p5, p6, .93), p6, L(p6, p7, .14), p7, (0, yc)]
NC = 16
A_COL = [0]*10+[.5, 1, 1, 1, 1, 1]
RN = 2*NC
def colclass(k): return k if k < NC else (2*NC-2-k if k < 2*NC-1 else -1)
def ring(z):
    hz = [half(z+A_COL[j]*warpf(z))[j] for j in range(NC)]
    pts = [list(p) for p in hz]+[[-hz[j][0], hz[j][1]] for j in range(NC-2, -1, -1)]+[[0, hz[0][1]]]
    e = ef(z); ym = (Yb(z)+Yc(z))/2; out = []
    for k, (x, y) in enumerate(pts):
        jj = colclass(k); ze = z+A_COL[max(jj, 0)]*warpf(z)
        if e < 1: x *= e; y = ym+(y-ym)*max(e, .3)
        out.append(B(scoop(x, y, ze), y, ze))
    return out
zs = [zF+(zR-zF)*i/88 for i in range(89)]
for i in range(1, 7): zs += [zF+.13*(i/7)**2, zR-.14*(i/7)**2]
zs = sorted(set(round(z, 4) for z in zs))
bm = bmesh.new(); rings = [[bm.verts.new(p) for p in ring(z)] for z in zs]
for i in range(len(zs)-1):
    for k in range(RN):
        k2 = (k+1) % RN
        f = bm.faces.new((rings[i][k], rings[i][k2], rings[i+1][k2], rings[i+1][k]))
        ja, jb = colclass(k), colclass(k2)
        jl = min(max(ja, 0), max(jb, 0)); jh = max(ja, jb)
        zc = (zs[i]+zs[i+1])/2; zec = zc+A_COL[max(jh, 0)]*warpf(zc)
        mi = 0
        if ja == -1 or jb == -1 or jh <= 0: mi = 4
        elif jl >= 9 and jh <= 11 and -.84 <= zc <= 1.0: mi = 1
        elif jl >= 13 and (zA+.03 <= zec <= -.1 or .66 <= zec <= 1.45): mi = 1
        elif jl >= 3 and jh <= 4 and .86 <= zec <= 1.07: mi = 4
        elif jh <= 4 and zc < -2.36: mi = 4
        elif jh <= 4 and zc > 2.42: mi = 2
        elif jl >= 1 and jh <= 2 and -1.15 <= zc <= 1.1: mi = 2
        f.material_index = mi
for rr in (rings[0], rings[-1]):
    f = bm.faces.new(rr); f.material_index = 4
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
body = obj_from_bm('body', bm, ['Paint', 'Glass', 'Carbon', 'Trim', 'Matte'])
for e in body.data.edges: pass
sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = LEVEL; sub.render_levels = LEVEL; sub.quality = 3
apply_all(body)
# glass -> own object (2 mm proud), black ceramic border band on the body
bm = bmesh.new(); bm.from_mesh(body.data)
gl = [f for f in bm.faces if f.material_index == 1]
border = [f for f in gl if any(any(g.material_index != 1 for g in e.link_faces) for e in f.edges)]
for f in border: f.material_index = 3
gfaces = [f for f in bm.faces if f.material_index == 1]
gb = bmesh.new(); vm = {}
for f in gfaces:
    vs = []
    for v in f.verts:
        if v not in vm: vm[v] = gb.verts.new(v.co+v.normal*.002)
        vs.append(vm[v])
    gb.faces.new(vs)
for f in gfaces: f.material_index = 3
bm.to_mesh(body.data); bm.free()
glass = obj_from_bm('glass', gb, ['Glass'])

bpy.context.view_layer.update()
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
def hit(o, d):
    dv = B(*d)
    loc, n, i, dist = bvh.ray_cast(B(*o), dv)
    if loc is None: return None
    if n.dot(dv) > 0: n = -n
    return (loc, n)
def ribbon(name, hits, h, off, mname, thick=.004):
    hits = [x for x in hits if x]
    if len(hits) < 2: return None
    bm = bmesh.new(); rows = []
    for k, (p, n) in enumerate(hits):
        t = (hits[min(k+1, len(hits)-1)][0]-hits[max(k-1, 0)][0]).normalized()
        u = n.cross(t).normalized()
        if u.z < 0: u = -u
        c = p+n*off
        rows.append((bm.verts.new(c-u*h/2), bm.verts.new(c+u*h/2)))
    for k in range(len(rows)-1):
        a, b = rows[k], rows[k+1]; bm.faces.new((a[0], b[0], b[1], a[1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, [mname])
    if thick: mod_apply(o, 'SOLIDIFY', thickness=thick, offset=0)
    return o

# ---------------- panel gaps + wheel arches (boolean)
def slab(name, pts, gw=.0045):
    """pts: list of (a,b) cross-section endpoints (Vector) along a path; builds a thin wall of width gw"""
    bm = bmesh.new(); rows = []
    for k, (a, b) in enumerate(pts):
        pa = pts[max(k-1, 0)]; pb = pts[min(k+1, len(pts)-1)]
        t = ((pb[0]+pb[1])/2-(pa[0]+pa[1])/2).normalized(); u = (b-a).normalized(); nrm = t.cross(u).normalized()*gw/2
        rows.append([bm.verts.new(a-nrm), bm.verts.new(a+nrm), bm.verts.new(b+nrm), bm.verts.new(b-nrm)])
    for k in range(len(rows)-1):
        r1, r2 = rows[k], rows[k+1]
        for i in range(4): bm.faces.new((r1[i], r1[(i+1) % 4], r2[(i+1) % 4], r2[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, ['Matte'], smooth=False)
side_path = lambda pts, s: [(B(s*.55, y, z), B(s*1.35, y, z)) for (z, y) in pts]
top_path = lambda pts, y0, y1: [(B(x, y0, z), B(x, y1, z)) for (x, z) in pts]
cut = []
for s in (-1, 1):
    cut.append(slab('cut', side_path([(-1.12+.1*t, .262+.5*t) for t in (0, .25, .5, .75, 1)], s)))
    cut.append(slab('cut', side_path([(-1.12+1.42*t, .262) for t in (0, .5, 1)], s)))
    cut.append(slab('cut', side_path([(.3+.26*t**1.6, .262+.56*t) for t in [i/8 for i in range(9)]], s)))
    cut.append(slab('cut', top_path([(s*.6, -2.32), (s*.61, -1.8), (s*.6, -1.3), (s*.56, -1.04)], .45, 1.0)))
    cut.append(slab('cut', top_path([(s*.62, 1.5), (s*.64, 1.8), (s*.62, 2.12)], .7, 1.25)))
cut.append(slab('cut', top_path([(-.58, -1.04), (0, -1.06), (.58, -1.04)], .45, 1.0)))
cut.append(slab('cut', top_path([(-.62, 2.12), (0, 2.16), (.62, 2.12)], .7, 1.25)))
for (x0, wz, r, w, _) in WHL:
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=64 if GAME else 96, radius=r+.055, depth=.9, location=B(s*1.0, r, wz), rotation=(0, math.pi/2, 0))
        cut.append(bpy.context.active_object)
bpy.ops.object.select_all(action='DESELECT')
for c in cut: c.select_set(True)
bpy.context.view_layer.objects.active = cut[0]; bpy.ops.object.join(); cutter = bpy.context.active_object
def vol(o):
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(signed=True); bm.free(); return v
print('BODY VOLUME before', vol(body))
bo = body.modifiers.new('bool', 'BOOLEAN'); bo.object = cutter; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'; bo.use_self = True; bo.use_hole_tolerant = True
apply_all(body); bpy.data.objects.remove(cutter)
print('BODY VOLUME after', vol(body), len(body.data.polygons))
mod_apply(body, 'SOLIDIFY', thickness=.01, offset=-1, use_rim=True); apply_all(body)
for (x0, wz, r, w, _) in WHL:
    for s in (-1, 1):
        R = r+.05; bm = bmesh.new(); segs = 48; xs = [.58, 1.02 if wz < 0 else 1.08]; rows = []
        for i in range(segs+1):
            a = math.radians(-25+230*i/segs); rows.append([bm.verts.new(B(s*x, r+R*math.sin(a), wz-R*math.cos(a))) for x in xs])
        for i in range(segs): bm.faces.new((rows[i][0], rows[i][1], rows[i+1][1], rows[i+1][0]))
        obj_from_bm('liner', bm, ['Matte'])

# ---------------- lights
def place(o, loc, mname):
    o.data.materials.append(M[mname]); relink(o); return o
for s in (-1, 1):
    hp = [hit((s*(.38+.48*t), .47+.09*t*t, -4), (0, 0, 1)) for t in [i/12 for i in range(13)]]
    ribbon('head_housing', hp, .075, .003, 'Smoke', .006)
    ribbon('head_led', [(p+Vector((0, 0, .022)), n) for (p, n) in [h for h in hp if h]], .012, .01, 'LightEmissive', .004)
    ribbon('drl_fang', [hit((s*(.38-.07*t), .47-.12*t, -4), (0, 0, 1)) for t in [i/6 for i in range(7)]], .012, .008, 'LightEmissive', .004)
    for k in (.6, .74):
        h = hit((s*k, .465, -4), (0, 0, 1))
        if h:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.024, location=h[0]+h[1]*.012); place(bpy.context.active_object, 0, 'LightEmissive')
            bpy.ops.mesh.primitive_torus_add(major_radius=.03, minor_radius=.005, major_segments=24, minor_segments=6, location=h[0]+h[1]*.008); t = bpy.context.active_object
            t.rotation_euler = Vector((0, 0, 1)).rotation_difference(h[1]).to_euler(); place(t, 0, 'Chrome')
tl = [hit((-.97+1.94*i/24, .745, 4), (0, 0, -1)) for i in range(25)]
ribbon('tail_band', [(p+Vector((0, 0, -.025)), n) for (p, n) in [h for h in tl if h]], .1, .003, 'Smoke', .006)
ribbon('tail_bar', tl, .022, .008, 'TailEmissive', .004)
for s in (-1, 1):
    ribbon('tail_c', [hit((s*(.86-.1*math.sin(a)), .745-.13*(1-math.cos(a))/2, 4), (0, 0, -1)) for a in [math.pi*i/8 for i in range(9)]], .016, .009, 'TailEmissive', .004)
# ---------------- aero + details
def box(name, size, loc, mname, bev=.006, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(M[mname])
    if bev: b = o.modifiers.new('bev', 'BEVEL'); b.width = bev; b.segments = 2
    return relink(o)
hf = hit((0, .3, -4), (0, 0, 1)); fz = -hf[0].y if hf else zF
hf2 = hit((0, .16, -4), (0, 0, 1)); fz2 = -hf2[0].y if hf2 else fz
box('splitter', (1.46, .22, .02), B(0, .12, fz2+.06), 'Carbon', .004)
box('splitter_edge', (1.46, .008, .006), B(0, .132, fz2-.045), 'ThrusterEmissive', 0)
ht = hit((0, .45, 4), (0, 0, -1)); tz = -ht[0].y if ht else zR
box('diffuser', (1.62, .45, .016), B(0, .215, tz-.2), 'Carbon', .004, rot=(-.1, 0, 0))
for x in (-.7, -.52, -.16, .16, .52, .7): box('diff_fin', (.012, .36, .06), B(x, .255, tz-.18), 'Carbon', .003, rot=(-.1, 0, 0))
for x in (-.3, .3):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.12, depth=.26, end_fill_type='NOTHING', location=B(x, .39, tz-.08), rotation=(math.pi/2, 0, 0))
    o = place(bpy.context.active_object, 0, 'RimDark'); o.modifiers.new('sol', 'SOLIDIFY').thickness = .012
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=.105, fill_type='NGON', location=B(x, .39, tz-.06), rotation=(math.pi/2, 0, 0)); place(bpy.context.active_object, 0, 'ThrusterEmissive').name = 'thruster'
    bpy.ops.mesh.primitive_torus_add(major_radius=.122, minor_radius=.008, major_segments=48, minor_segments=8, location=B(x, .39, tz+.05), rotation=(math.pi/2, 0, 0)); place(bpy.context.active_object, 0, 'ThrusterEmissive')
def airfoil(c=.4, t=.09, n=20):
    up, lo = [], []
    for i in range(n+1):
        x = (1-math.cos(math.pi*i/n))/2
        yt = 5*t*(.2969*math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4); cam = .06*(1-(2*x-1)**2)
        up.append((x*c, (cam+yt)*c)); lo.append((x*c, (cam-yt)*c))
    return up+lo[::-1][1:-1]
af = airfoil(); bm = bmesh.new(); span = 1.92; rows = []
for k in range(9):
    xx = -span/2+span*k/8; q = (abs(xx)/(span/2))**2
    rows.append([bm.verts.new(B(xx, 1.16+p[1]+.025*q-p[0]*.12, 2.12+.03*q+p[0])) for p in af])
n = len(af)
for k in range(8):
    for i in range(n): bm.faces.new((rows[k][i], rows[k][(i+1) % n], rows[k+1][(i+1) % n], rows[k+1][i]))
bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
obj_from_bm('wing', bm, ['Carbon'])
for s in (-1, 1):
    box('wing_end', (.012, .46, .16), B(s*.965, 1.17, 2.32), 'Carbon', .004)
    h = hit((s*.42, 3, 2.18), (0, -1, 0)); y0 = h[0].z if h else .94
    bm = bmesh.new(); pts = [(0, 0), (-.03, .1), (.02, .2), (.1, .25), (.15, .25), (.07, .19), (.04, .1), (.07, 0)]; np_ = len(pts)
    for kx in (-.009, .009):
        for (zz, yy) in pts: bm.verts.new(B(s*.42+kx, y0-.01+yy*(1.15-y0)/.25, 2.14+zz))
    vs = list(bm.verts); bm.faces.new(vs[:np_]); bm.faces.new(vs[np_:])
    for i in range(np_): bm.faces.new((vs[i], vs[(i+1) % np_], vs[np_+(i+1) % np_], vs[np_+i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj_from_bm('swan_neck', bm, ['Carbon'], smooth=False)
for s in (-1, 1):
    h = hit((s*3, .86, -.72), (-s, 0, 0))
    if h:
        p = h[0]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=p+Vector((s*.14, 0, .085))); m = bpy.context.active_object; m.scale = (.065, .12, .048); place(m, 0, 'Paint').name = 'mirror'
        for poly in m.data.polygons: poly.use_smooth = True
        box('mirror_glass', (.004, .16, .06), p+Vector((s*.172, -.0, .085)), 'Chrome', 0)
        box('mirror_stalk', (.14, .04, .018), p+Vector((s*.07, 0, .05)), 'Trim', .004, rot=(0, s*.45, 0))
    for k in range(3):
        h = hit((s*3, .52, .84+.09*k), (-s, 0, 0))
        pass
    for k in range(4):
        h = hit((s*(.2+.06*k), 3, -1.85+.02*k), (0, -1, 0))
        if h:
            o = box('hood_vent', (.03, .34, .012), h[0], 'Matte', .004); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(h[1]).to_euler()

# ---------------- wheels: separate objects, origin at the hub, spin axis = local X
def lathe(bm, prof, segs, mi, fn=None):
    rows = []; n0 = len(bm.faces)
    for i in range(segs):
        a = 2*math.pi*i/segs
        rows.append([bm.verts.new((ax, (fn(r, ax, a, j) if fn else r)*math.cos(a), (fn(r, ax, a, j) if fn else r)*math.sin(a))) for j, (r, ax) in enumerate(prof)])
    for i in range(segs):
        a, b = rows[i], rows[(i+1) % segs]
        for j in range(len(prof)-1):
            f = bm.faces.new((a[j], b[j], b[j+1], a[j+1])); f.material_index = mi
def make_wheel(name, x0, wz, r, w, s):
    bm = bmesh.new(); hw = w/2
    side = [(r*.72, -hw+.02), (r*.78, -hw+.006), (r*.86, -hw), (r*.93, -hw+.004), (r*.975, -hw+.016), (r*.995, -hw+.04)]
    tread = [(r-(.007 if k in (3, 6, 9) else 0), -hw+.055+(w-.11)*k/12) for k in range(13)]
    prof = side+tread+[(rr, -a) for (rr, a) in side[::-1]]; ntr = len(side)
    def treadfn(rr, ax, a, j):
        if ntr <= j < ntr+13 and rr > r-.001:
            ph = (a*48/(2*math.pi)+(.5 if ax > 0 else 0)) % 1
            if abs(ax) > hw*.45 and ph < .22: return rr-.005
        return rr
    lathe(bm, prof, TSEG, 0, treadfn)
    fx = s*(hw-.012)
    lathe(bm, [(r*.72, hw-.02), (r*.7, 0), (r*.7, -hw+.02)], 48, 2)
    lathe(bm, [(r*.74, fx), (r*.72, fx+s*.012), (r*.7, fx+s*.004)], 64, 3)
    lathe(bm, [(r*.33, s*(hw-.14)), (r*.6, s*(hw-.14)), (r*.6, s*(hw-.11)), (r*.33, s*(hw-.11)), (r*.33, s*(hw-.14))], 48, 4)
    lathe(bm, [(r*.16, fx-s*.075), (r*.3, fx-s*.075), (r*.3, s*(hw-.12))], 32, 2)
    for k in range(24):
        a2 = 2*math.pi*k/24; vs = []
        for (rad, dd) in ((r*.38, .0), (r*.56, .05)):
            for yy in (-.006, .006):
                ca, sa = math.cos(a2+dd), math.sin(a2+dd); vs.append(bm.verts.new((s*(hw-.1095), rad*ca-yy*sa, rad*sa+yy*ca)))
        bm.faces.new((vs[0], vs[1], vs[3], vs[2])).material_index = 2
    NS = 7
    for k in range(NS*2):
        ang = (k//2)*2*math.pi/NS+(.1 if k % 2 else -.1); ca, sa = math.cos(ang), math.sin(ang); vs = []
        for (rad, ww, dz) in ((r*.17, .05, -.065), (r*.45, .036, -.022), (r*.715, .03, 0)):
            for (yy, xx) in ((-ww/2, -.014), (ww/2, -.014), (ww/2, .014), (-ww/2, .014)):
                vs.append(bm.verts.new((fx-s*.016+s*dz+xx, rad*ca-yy*sa, rad*sa+yy*ca)))
        for o4 in (0, 4):
            for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                f = bm.faces.new([vs[o4+i] for i in q]); f.material_index = 1
        bm.faces.new([vs[i] for i in (3, 2, 1, 0)]).material_index = 1; bm.faces.new([vs[i] for i in (8, 9, 10, 11)]).material_index = 1
    lathe(bm, [(0.001, fx-s*.05), (r*.18, fx-s*.05), (r*.2, fx-s*.07)], 32, 1)
    for k in range(5):
        a = 2*math.pi*k/5; cy, cz = math.cos(a)*r*.11, math.sin(a)*r*.11
        r1 = [bm.verts.new((fx-s*.05, cy+.011*math.cos(2*math.pi*i/6), cz+.011*math.sin(2*math.pi*i/6))) for i in range(6)]
        r2 = [bm.verts.new((fx-s*.028, cy+.011*math.cos(2*math.pi*i/6), cz+.011*math.sin(2*math.pi*i/6))) for i in range(6)]
        for i in range(6): bm.faces.new((r1[i], r1[(i+1) % 6], r2[(i+1) % 6], r2[i])).material_index = 3
        bm.faces.new(r2).material_index = 3
    lathe(bm, [(0.001, fx-s*.03), (r*.065, fx-s*.03), (r*.07, fx-s*.045)], 24, 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, ['Rubber', 'Rim', 'RimDark', 'Chrome', 'Disc'])
    o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    o.location = B(s*x0, r, wz); return o
for (x0, wz, r, w, ax) in WHL:
    for s, sd in ((-1, 'L'), (1, 'R')):
        make_wheel(f'wheel_{ax}{sd}', x0, wz, r, w, s)
        bm = bmesh.new(); prof = [(r*.48, -.03), (r*.66, -.03), (r*.66, .03), (r*.48, .03)]; segs = 10; rows = []
        for i in range(segs+1):
            a = math.radians(20+70*i/segs) if wz < 0 else math.radians(-90+70*i/segs)
            rows.append([bm.verts.new((s*(w/2-.09)+ax_, rr*math.cos(a), rr*math.sin(a))) for (rr, ax_) in prof])
        for i in range(segs):
            for j in range(4): bm.faces.new((rows[i][j], rows[i][(j+1) % 4], rows[i+1][(j+1) % 4], rows[i+1][j]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        c = obj_from_bm(f'caliper_{ax}{sd}', bm, ['Caliper'])
        c.data.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); c.location = B(s*x0, r, wz)
        bv = c.modifiers.new('bev', 'BEVEL'); bv.width = .008; bv.segments = 2
bpy.ops.wm.save_as_mainfile(filepath=OUT)
tri = 0; dg = bpy.context.evaluated_depsgraph_get()
for o in CAR.objects:
    if o.type == 'MESH':
        e = o.evaluated_get(dg); m = e.to_mesh(); tri += sum(len(p.vertices)-2 for p in m.polygons); e.to_mesh_clear()
print('SAVED', OUT, 'objects', len(CAR.objects), 'tris', tri)
