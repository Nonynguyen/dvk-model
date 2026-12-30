"""mock_knight_02_rig.py -- Knight_mock.blend: dung xuong theo tiet dien do, gan trong so, gop SK_NuHiepSi.
Chay lai duoc: PARTS duoc giu nguyen, RIG dung lai tu dau."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, math, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from mathutils.geometry import intersect_point_line
OUT = DVK+'/models/nhan-vat/blender/Knight_mock.blend'
D = bpy.data.objects; sc = bpy.context.scene; V = Vector
for n in ('Armature', 'SK_NuHiepSi'):
    if n in D: bpy.data.objects.remove(D[n])
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
bpy.data.orphans_purge(do_recursive=True)
if 'RIG' in bpy.data.collections: bpy.data.collections.remove(bpy.data.collections['RIG'])
rigc = bpy.data.collections.new('RIG'); sc.collection.children.link(rigc)
partc = bpy.data.collections['PARTS']; partc.hide_viewport = False
W = {}                                    # ten manh -> [ {xuong: w} ] theo dinh
co = lambda n: [v.co.copy() for v in D[n].data.vertices]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

def islands(me):
    par = list(range(len(me.vertices)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges: par[f(e.vertices[0])] = f(e.vertices[1])
    g = {}
    for i in range(len(par)): g.setdefault(f(i), []).append(i)
    return list(g.values())
mean = lambda P: sum(P, V()) / len(P)

TRIM = {}
def trim(name, width):
    import bmesh
    o = D[name]; key = name + '_goc'
    if key not in bpy.data.meshes: k = o.data.copy(); k.name = key; k.use_fake_user = True
    o.data = bpy.data.meshes[key].copy(); bmm = bmesh.new(); bmm.from_mesh(o.data); bmm.normal_update()
    if name == 'mieng_vai_tay': E_ = [e for e in bmm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .9]
    elif name == 'armor_dress': E_ = [e for e in bmm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .9 and max(v.co.z for v in e.verts) < 1.17]
    else:                                                             # chi vong bien lon nhat: mep truoc + gau (hai lo hong ben hong khong co vien trong concept)
        be = {e for e in bmm.edges if e.is_boundary}; best = []
        while be:
            st = [be.pop()]; g = []
            while st:
                e = st.pop(); g.append(e)
                for v in e.verts:
                    for q in v.link_edges:
                        if q in be: be.discard(q); st.append(q)
            best = max(best, g, key=len)
        top = 1.08 if name == 'dress' else 1.50; E_ = [e for e in best if min(v.co.z for v in e.verts) < top]
    if name in ('armor_dress', 'mieng_vai_tay'):                                        # bo cum canh sac ngan (hai ngoi sao dap noi phia sau), chi giu gau
        left = set(E_); keep = []; cum = []
        while left:
            st = [left.pop()]; g = []
            while st:
                e = st.pop(); g.append(e)
                for v in e.verts:
                    for q in v.link_edges:
                        if q in left: left.discard(q); st.append(q)
            L = sum(e.calc_length() for e in g); cum.append(round(L, 3)); keep += g if L > (.5 if name == 'armor_dress' else .15) else []
        print('CUM', sorted(cum, reverse=True)); E_ = keep
    seg = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in E_]
    es = set(E_)
    def near(v):                                                     # chi canh vien trong 3 vong ke tren luoi: tranh to vang lop vai gap nam sat mep cua lop khac
        S_ = {v}; fr = {v}
        for _ in range(3): fr = {e.other_vert(x) for x in fr for e in x.link_edges} - S_; S_ |= fr
        return [(e.verts[0].co, e.verts[1].co) for e in {e for x in S_ for e in x.link_edges if e in es}]
    def dist(p, sg):
        r = 9
        for a, c in sg:
            d = c - a; t = max(0, min(1, (p - a).dot(d) / max(1e-12, d.length_squared))); r = min(r, (p - a - d * t).length)
        return r
    on = {v for e in E_ for v in e.verts}; cross = [e for e in bmm.edges if e not in set(E_) and e.verts[0] in on and e.verts[1] in on and e.calc_length() > 2.2 * width]
    bmesh.ops.subdivide_edges(bmm, edges=cross, cuts=1, use_grid_fill=False) if cross else None
    es &= set(bmm.edges); dv = {v: dist(v.co, near(v)) for v in bmm.verts}; new = []
    for e in list(bmm.edges):
        a, c = e.verts; da, dc = dv[a], dv[c]
        if (da - width) * (dc - width) < 0 and min(abs(da - width), abs(dc - width)) > 5e-4: 
            _, v = bmesh.utils.edge_split(e, a, (width - da) / (dc - da)); dv[v] = width; new.append(v)
    ns = set(new) | {v for v in bmm.verts if abs(dv.get(v, 9) - width) <= 5e-4}
    for f in list(bmm.faces):
        q = [v for v in f.verts if v in ns]
        if len(q) == 2 and not any(set(e.verts) == set(q) for e in f.edges): bmesh.utils.face_split(f, q[0], q[1])
    bmesh.ops.triangulate(bmm, faces=[f for f in bmm.faces if len(f.verts) > 4])
    bmm.verts.index_update(); bmm.faces.index_update(); bmm.faces.ensure_lookup_table()
    TRIM[name] = {f.index for f in bmm.faces if max(dv.get(v, 9) for v in f.verts) <= width + 6e-4}
    A = sum(f.calc_area() for f in bmm.faces if f.index in TRIM[name]); Lg = sum((c - a).length for a, c in seg)
    print('VIEN', name, 'mat', len(TRIM[name]), '/', len(bmm.faces), 'dai bien %.2f m, be rong tb %.1f mm' % (Lg, A / max(Lg, 1e-6) * 1000)); bmm.to_mesh(o.data); bmm.free()
for n_, w_ in (('armor_dress', .010), ('dress', .011), ('khan', .010), ('mieng_vai_tay', .0045)): trim(n_, w_)

# ---------- khop ngon tay phai: do tu manh giap tung dot + luoi hand_low ----------
hand = co('hand_low'); wrist = V((-.615, -.055, 1.272))
FN = ['thumb', 'index', 'middle', 'ring', 'pinky']; F = {}
fpiece = {}
for i, n in enumerate(FN, 1):
    ob = 'finger_armor_0%d' % i; P = co(ob)
    isl = sorted(islands(D[ob].data), key=lambda k: (mean([P[a] for a in k]) - wrist).length)
    c = [mean([P[a] for a in k]) for k in isl]; fpiece[ob] = isl
    d01, d12 = (c[1] - c[0]).normalized(), (c[2] - c[1]).normalized()
    def cut(p, d, r=.017):          # tam cua lat cat ngon quanh diem p, vuong goc d
        q = [h for h in hand if abs((h - p).dot(d)) < .007 and (h - p).length < r]
        return mean(q) if len(q) >= 4 else p
    ex = lambda k, d: (min((P[a] - c[k]).dot(d) for a in isl[k]), max((P[a] - c[k]).dot(d) for a in isl[k]))
    start = c[0] + d01 * (ex(0, d01)[0] + (.004 if n == 'thumb' else -.004))
    j1 = (c[0] + d01 * ex(0, d01)[1] + c[1] + d01 * ex(1, d01)[0]) / 2
    j2 = (c[1] + d12 * ex(1, d12)[1] + c[2] + d12 * ex(2, d12)[0]) / 2
    tip = c[2] + d12 * (ex(2, d12)[1] - .012)
    F[n] = [cut(start, d01, .020), cut(j1, d01), cut(j2, d12), cut(tip, d12)]
    if n == 'thumb': F[n][0] = F[n][0] + (F[n][0] - F[n][1]).normalized() * .018
    print('FINGER', n, [tuple(round(x, 3) for x in p) for p in F[n]], 'len', [round((F[n][k + 1] - F[n][k]).length, 3) for k in range(3)])

# ---------- bang xuong ----------
B = []                                     # ten, cha, dau, duoi, deform
def b(n, p, h, t, df=True): B.append((n, p, V(h), V(t), df))
b('root', None, (0, 0, 0), (0, .2, 0), False)
b('pelvis', 'root', (0, .015, 1.02), (0, .012, 1.12)); b('spine_01', 'pelvis', (0, .012, 1.12), (0, .0, 1.235))
b('spine_02', 'spine_01', (0, .0, 1.235), (0, -.002, 1.36)); b('chest', 'spine_02', (0, -.002, 1.36), (0, .025, 1.645))
b('neck', 'chest', (0, .025, 1.645), (0, .0, 1.765)); b('head', 'neck', (0, .0, 1.765), (0, .0, 1.95))
R = lambda p, s: V((-p[0] * s, p[1], p[2]))           # s=1: phai (-X) ; s=-1: trai
for sfx, s in (('_l', -1), ('_r', 1)):
    q = lambda x, y, z: V((-x * s, y, z))
    b('clavicle' + sfx, 'chest', q(.025, .015, 1.60), q(.16, .045, 1.58)); b('upperarm' + sfx, 'clavicle' + sfx, q(.16, .045, 1.58), q(.39, .036, 1.415))
    b('lowerarm' + sfx, 'upperarm' + sfx, q(.39, .036, 1.415), q(.615, -.055, 1.272))
    m = lambda p: V((p.x * s, p.y, p.z))
    b('hand' + sfx, 'lowerarm' + sfx, m(wrist), m(F['middle'][0]))
    for n in FN:
        for k in range(3): b('%s_0%d%s' % (n, k + 1, sfx), 'hand' + sfx if k == 0 else '%s_0%d%s' % (n, k, sfx), m(F[n][k]), m(F[n][k + 1]))
    b('thigh' + sfx, 'pelvis', q(.10, .015, .95), q(.143, .030, .535)); b('calf' + sfx, 'thigh' + sfx, q(.143, .030, .535), q(.162, .055, .125))
    b('foot' + sfx, 'calf' + sfx, q(.162, .055, .125), q(.182, -.025, .020)); b('ball' + sfx, 'foot' + sfx, q(.182, -.025, .020), q(.195, -.105, .012))
SK = {'skirt_fl': (42, (.17, .21, .24, .32)), 'skirt_l': (100, (.19, .22, .235, .40)), 'skirt_b': (180, (.135, .155, .19, .32)),
      'skirt_r': (260, (.19, .22, .235, .40)), 'skirt_fr': (318, (.17, .21, .24, .32))}
SZ = (1.08, .74, .36, .02)
for n, (ang, r) in SK.items():
    a = math.radians(ang); P = [V((math.sin(a) * r[k], .02 - math.cos(a) * r[k], SZ[k])) for k in range(4)]
    for k in range(3): b('%s_0%d' % (n, k + 1), 'pelvis' if k == 0 else '%s_0%d' % (n, k), P[k], P[k + 1])
CP = [(-.20, .10, 1.55), (-.245, .11, 1.15), (-.265, .115, .75), (-.245, .13, .38), (-.27, .13, .02)]; CZ = [p[2] for p in CP]
for k in range(4): b('cape_0%d' % (k + 1), 'clavicle_r' if k == 0 else 'cape_0%d' % k, CP[k], CP[k + 1])
b('pauldron_r', 'clavicle_r', (-.16, .045, 1.58), (-.25, .043, 1.57))
# ---- Sword_R: truc xuong = truc thanh kiem (X canh chem, Y phap tuyen ban tay, Z mui) ----
kn = [F[n][0] for n in FN[1:]]
lat = (F['index'][0] - F['pinky'][0]).normalized()                 # ut -> tro
fwd = (mean(kn) - wrist); fwd = (fwd - lat * fwd.dot(lat)).normalized()
palm = fwd.cross(lat)                                              # phap tuyen, chon phia ngon cong vao
curl = mean([F[n][3] for n in FN[1:]]) - mean(kn)
if palm.dot(curl) < 0: palm = -palm
TILT = math.radians(20); ztip = (lat * math.cos(TILT) + fwd * math.sin(TILT)).normalized(); xedge = (fwd - ztip * fwd.dot(ztip)).normalized()
yax = ztip.cross(xedge)
grip = mean(kn) - fwd * .012 + palm * .037 + lat * .014         # can that day 3,57 cm; dich 14 mm de ngon tro khong cham sung chan tay
print('SWORD palm', palm[:], 'yax.palm', yax.dot(palm), 'grip', grip[:])
b('Sword_R', 'hand_r', grip, grip + yax * .05, False)

ad = bpy.data.armatures.new('SK_NuHiepSi_Skeleton'); arm = bpy.data.objects.new('Armature', ad); rigc.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = ad.edit_bones
for n, p, h, t, df in B:
    e = eb.new(n); e.head = h; e.tail = t; e.use_deform = df
    if p: e.parent = eb[p]
    d = (t - h).normalized(); e.align_roll(V((0, -1, 0)) if abs(d.y) < .9 else V((0, 0, 1)))
eb['Sword_R'].align_roll(ztip); eb['root'].roll = 0
bpy.ops.object.mode_set(mode='OBJECT'); arm.show_in_front = True; ad.display_type = 'STICK'
swm = ad.bones['Sword_R'].matrix_local.to_3x3(); print('SWORD axis err', (swm.col[2] - ztip).length, (swm.col[0] - xedge).length)
print('ROOT', [tuple(round(x, 3) for x in r) for r in ad.bones['root'].matrix_local])

# ---------- trong so ----------
helper = {n for n, *_ in B if n.startswith(('skirt', 'cape', 'pauldron'))}
for n in helper: ad.bones[n].use_deform = False
def heat(name, only=lambda n: True):
    off = [n for n, *_, df in B if df and n not in helper and not only(n)]
    for n in off: ad.bones[n].use_deform = False
    o = D[name]; t = o.copy(); t.data = o.data.copy(); rigc.objects.link(t); t.vertex_groups.clear()
    # ban tam: bo dao nho (<20 dinh), gop dinh trung de heat giai duoc; anh xa lai theo vi tri gan nhat
    small = [i for k in islands(t.data) if len(k) < 20 for i in k]; import bmesh
    bmm = bmesh.new(); bmm.from_mesh(t.data); bmm.verts.ensure_lookup_table()
    bmesh.ops.delete(bmm, geom=[bmm.verts[i] for i in small], context='VERTS'); bmesh.ops.remove_doubles(bmm, verts=bmm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bmm, edges=bmm.edges, dist=1e-5); bmm.to_mesh(t.data); bmm.free()
    print('HEATPREP', name, len(o.data.vertices), '->', len(t.data.vertices))
    for x in bpy.context.view_layer.objects: x.select_set(False)
    t.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    gn = {g.index: g.name for g in t.vertex_groups}
    w = [{gn[g.group]: g.weight for g in v.groups if g.weight > .003} for v in t.data.vertices]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(w)); [kd.insert(v.co, i) for i, v in enumerate(t.data.vertices)]; kd.balance()
    w = [dict(w[kd.find(p)[1]]) for p in co(name)]
    bpy.data.objects.remove(t)
    for n in off: ad.bones[n].use_deform = True
    miss = [i for i, x in enumerate(w) if not x]; print('HEAT', name, 'trong', len(miss), '/', len(w))
    P = co(name)                    # dinh trong: lay theo xuong gan nhat
    for i in miss:
        bd = min((x for x in B if x[4] and x[0] not in helper), key=lambda x: segd(P[i], x[2], x[3])); w[i] = {bd[0]: 1.0}
    return w
def segd(p, a, c):
    q, t = intersect_point_line(p, a, c); t = min(1, max(0, t)); return (p - a.lerp(c, t)).length
def mix(a, c, t):
    r = {k: v * (1 - t) for k, v in a.items()}
    for k, v in c.items(): r[k] = r.get(k, 0) + v * t
    return r
def norm(w):
    it = sorted(((k, v) for k, v in w.items() if v > .005), key=lambda x: -x[1])[:4]; s = sum(v for _, v in it); return {k: v / s for k, v in it}
def legw(p, toe=True):
    s = '_l' if p.x > 0 else '_r'
    if p.z > .30: return {'calf' + s: 1 - ss(.475, .60, p.z), 'thigh' + s: ss(.475, .60, p.z)}
    zf = ss(.10, .165, p.z); t = 1 - ss(-.05, .0, p.y) if toe and p.z < .10 else 0
    return {'calf' + s: zf, 'foot' + s: (1 - zf) * (1 - t), 'ball' + s: (1 - zf) * t}
NOHAND = ('hand_r', 'thumb', 'index', 'middle', 'ring', 'pinky')
body = heat('body_low1', lambda n: not (n.endswith('_r') and n.startswith(NOHAND)) and not n.startswith(('foot', 'ball'))); P = co('body_low1')
for i, p in enumerate(P):
    side = '_l' if p.x > 0 else '_r'; oth = '_r' if p.x > 0 else '_l'
    w = {k: v for k, v in body[i].items() if not (k.endswith(oth) and (k.startswith(('thigh', 'calf')) and abs(p.x) > .03))}
    if not w: w = {'thigh' + side: 1.0}
    if p.z < .85 and abs(p.x) < .30: w = mix(legw(p), w, ss(.72, .85, p.z))
    if 1.0 < p.z < 1.3 and abs(p.x) < .3:            # hong nam duoi giap vay cung: chuyen dui -> pelvis de khong loi qua giap
        k = ss(1.0, 1.07, p.z); w = {a: (v * (1 - k) if a.startswith('thigh') else v) for a, v in w.items()}; w['pelvis'] = w.get('pelvis', 0) + max(0, 1 - sum(w.values()))
    if p.z > 1.79 and abs(p.x) < .2: w = {'head': 1.0}
    body[i] = norm(w)
W['body_low1'] = body; W['hand_low'] = [norm(w) for w in heat('hand_low', lambda n: n.endswith('_r') and n.startswith(NOHAND + ('lowerarm',)))]
# gang: sat manh giap nao thi di theo xuong cua manh do (khoi loi qua giap), thut vao 1.5 mm
plates = []
for i, n in enumerate(FN, 1):
    ob = 'finger_armor_0%d' % i; Q = co(ob)
    for k, isl in enumerate(fpiece[ob]):
        ren = {a: j for j, a in enumerate(isl)}; fs = [[ren[v] for v in f.vertices] for f in D[ob].data.polygons if f.vertices[0] in ren]
        plates.append(('%s_0%d_r' % (n, k + 1), BVHTree.FromPolygons([Q[a] for a in isl], fs)))
for j in range(1, 5):
    ob = 'giap_mu_ban_tay_00%d' % j; plates.append(('hand_r', BVHTree.FromPolygons(co(ob), [tuple(f.vertices) for f in D[ob].data.polygons])))
INSET = {}
for i, v in enumerate(D['hand_low'].data.vertices):
    d, bn_ = min(((lambda r: r[3] if r[0] else 9)(t.find_nearest(v.co)), nm) for nm, t in plates)
    k = 1 - ss(.005, .013, d); W['hand_low'][i] = norm(mix(W['hand_low'][i], {bn_: 1.0}, k)); INSET[i] = v.normal * (-.002 * k)
bm = D['body_low1'].data; polys = [tuple(p.vertices) for p in bm.polygons]
bvh = BVHTree.FromPolygons(P, polys)
def tr(p):
    loc, _, fi, _ = bvh.find_nearest(p); vs = polys[fi]; r = {}
    for vi, k in zip(vs, poly_3d_calc([P[v] for v in vs], loc)):
        for n, v in body[vi].items(): r[n] = r.get(n, 0) + v * k
    return r
def remap(w, f):
    r = {}
    for k, v in w.items(): k = f(k); r[k] = r.get(k, 0) + v
    return r
noleg = lambda k: 'pelvis' if k.startswith(('thigh', 'calf')) else k
def chainlink(k):
    if k.startswith(('clavicle', 'upperarm', 'neck', 'head')): return 'chest'
    return noleg(k)
W['giap_body'] = [norm(remap(tr(p), noleg)) for p in co('giap_body')]
for n in ('giap_xich', 'mieng_vai_tay'): W[n] = [norm(tr(p)) for p in co(n)]
for n in ('giap_chan',): W[n] = [norm(legw(p)) for p in co(n)]
def rigid(n, f): W[n] = [f(p) if callable(f) else {f: 1.0} for p in co(n)]
LR = lambda bn: (lambda p: {bn + ('_l' if p.x > 0 else '_r'): 1.0})
for n in ('giap_bap_chan', 'phan_V', 'giap_co_chan'): rigid(n, LR('calf'))
for n in ('giap_canh_chim_ngoai', 'giap_canh_chim__trong'): rigid(n, LR('thigh'))
for n in ('than_cao_got', 'ornament_got_chan_01'): rigid(n, LR('foot'))
for n in ('giap_mui_chan1', 'orrnament_mui_chan'): rigid(n, LR('ball'))
rigid('armor_dragon', lambda p: {'skirt_l_01' if p.x > 0 else 'skirt_r_01': 1.0})
for n in ('armor_dress', 'chain_dress_3_low', 'chains_dress_1_low', 'chains_dress_2_low', 'chains_dress_4_low', 'chains_dress_5_low',
          'moc_khoa_1', 'moc_khoa_2', 'moc_khoa_3', 'moc_khoa_4', 'star', 'star1', 'star2', 'Sphere_003'): rigid(n, 'pelvis')
for n in ('Ornament', 'vien_ngoc', 'vong_co'): rigid(n, 'chest')
rigid('vong_co.001', 'neck'); rigid('eyes', 'head')
for n in ('giap_ba_vai', 'giap_canh_chim_01', 'giap_canh_chim_03'): rigid(n, 'pauldron_r')
for n in ('giap_bao_ve_khuy_tay', 'giap_canh_tay_01', 'giap_gang_tay', 'vong_tay_da'): rigid(n, 'lowerarm_r')
for n in ('giap_mu_ban_tay_001', 'giap_mu_ban_tay_002', 'giap_mu_ban_tay_003', 'giap_mu_ban_tay_004'): rigid(n, 'hand_r')
for n in ('vong_tay', 'vong_tay1'): rigid(n, 'upperarm_l')
rigid('day_vai_deo_tay', 'hand_l'); rigid('giap_canh_tay_02', 'upperarm_r')
ub = BVHTree.FromPolygons(co('giap_canh_tay_02'), [tuple(f.vertices) for f in D['giap_canh_tay_02'].data.polygons])
for i, p in enumerate(co('giap_xich')):            # luoi xich nam duoi giap bap tay di cung bap tay, khoi loi qua
    k = (1 - ss(.012, .03, ub.find_nearest(p)[3])) * ss(-.425, -.375, p.x); W['giap_xich'][i] = norm(mix(W['giap_xich'][i], {'upperarm_r': 1.0}, k))
for i, n in enumerate(FN, 1):
    ob = 'finger_armor_0%d' % i; w = [None] * len(D[ob].data.vertices)
    for k, isl in enumerate(fpiece[ob]):
        for a in isl: w[a] = {'%s_0%d_r' % (n, k + 1): 1.0}
    W[ob] = w
# xich: moi mat xich mot bo trong so duy nhat (khong cong), noi suy tu than nen chuoi lien mach
for n in ('chains_4_low', 'chains_5_low', 'chains_6_low', 'chains_tay_1_low', 'chains_tay_2_low', 'chains_tay_3_low'):
    p = co(n); w = [None] * len(p)
    for isl in islands(D[n].data):
        x = norm(remap(tr(mean([p[a] for a in isl])), chainlink if not 'tay' in n else (lambda k: k)))
        for a in isl: w[a] = x
    W[n] = w
def chainw(pre, z, Z, n, h=.07):
    r = {}; left = 1.0
    for k in range(n):
        t = 1.0 if k == n - 1 else ss(Z[k + 1] - h, Z[k + 1] + h, z)
        r['%s_0%d' % (pre, k + 1)] = left * t; left *= 1 - t
    return r
AN = sorted((a, n) for n, (a, _) in SK.items())
def skirtw(p):
    a = math.degrees(math.atan2(p.x, -(p.y - .02))) % 360
    for (a0, n0), (a1, n1) in zip(AN, AN[1:] + [(AN[0][0] + 360, AN[0][1])]):
        x = a if a >= AN[0][0] else a + 360
        if a0 <= x < a1: t = ss(0, 1, (x - a0) / (a1 - a0)); break
    w = mix(chainw(n0, p.z, SZ, 3), chainw(n1, p.z, SZ, 3), t)
    return norm(mix(w, {'pelvis': 1.0}, ss(.96, 1.10, p.z)))
W['dress'] = [skirtw(p) for p in co('dress')]
W['khan'] = [norm(mix(chainw('cape', p.z, CZ, 4), {'clavicle_r': 1.0}, ss(1.44, 1.58, p.z))) for p in co('khan')]
for n in helper: ad.bones[n].use_deform = True
missing = {o.name for o in partc.objects} - set(W); assert not missing, missing

# ---------- gop ----------
MAT = {}
def mat(n, c):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = c; MAT[n] = m; return m
def srgb(h): return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)
COL = {'M_Head': ('EBCDBE', 0, .45), 'M_Body': ('EBCDBE', 0, .45), 'M_Eye': ('4A68B5', 0, .08), 'M_ArmorUpper': ('4A4E5E', 1, .38), 'M_ArmorLower': ('565A72', 1, .35), 'M_Chainmail': ('2B2D33', 1, .45),
       'M_ClothUpper': ('505A78', 0, .32), 'M_Cloth': ('8FB0D8', 0, .30), 'M_Silver': ('6E7078', 1, .35), 'M_Glove': ('363944', .6, .45), 'M_LeatherBlue': ('8FAAC6', 0, .5), 'M_Gem': ('0E5C8F', 0, .08), 'M_Gold': ('B8862F', 1, .30), 'M_HairTemp': ('9A9DA6', 0, .45)}
for n, (h, me_, ro) in COL.items(): m = mat(n, srgb(h)); m.metallic = me_; m.roughness = ro
ORDER = [n for n in COL if n != 'M_HairTemp']
BASE = {'head': 'M_Head', 'body1': 'M_Body', 'eyes1': 'M_Eye', 'armor_upper1': 'M_ArmorUpper', 'blinn29': 'M_ArmorLower', 'blinn35': 'M_Chainmail', 'blinn34': 'M_Cloth', 'blinn31': 'M_Silver'}
OVER = {'hand_low': 'M_Glove', 'vong_tay_da': 'M_Glove', 'mieng_vai_tay': 'M_LeatherBlue', 'armor_dress': 'M_ClothUpper', 'vien_ngoc': 'M_Gem', 'ornament_got_chan_01': 'M_Gold', 'orrnament_mui_chan': 'M_Gold'}
def slot(o, mn): return OVER.get(o) or BASE[mn]
# da bi giap che kin (tia theo phap tuyen, ke ca khi xe dich 3 cm moi huong, deu trung giap trong 5 cm) thi bo mat, tranh loi da khi cu dong
COV = ['armor_dress', 'giap_body', 'giap_xich', 'giap_canh_tay_02', 'giap_gang_tay', 'giap_chan', 'giap_bap_chan', 'vong_co.001']; cv, cf = [], []
for n in COV:
    k0 = len(cv); cv += co(n); cf += [[k0 + v for v in f.vertices] for f in D[n].data.polygons]
cb = BVHTree.FromPolygons(cv, cf)
def cover(p, n):
    t = n.orthogonal().normalized(); t2 = n.cross(t)
    return all(cb.ray_cast(p + d - n * .02, n, .07)[0] is not None for d in (V(), t * .03, t * -.03, t2 * .03, t2 * -.03))
hidden = {i for i, p in enumerate(P) if (p.z < .55 and abs(p.x) < .3) or (p.z < 1.72 and cover(p, bm.vertices[i].normal))}; print('DA bi che', len(hidden), '/', len(P))
SINK = {}                                                         # da con lai nhung sat duoi giap (<6 mm): lun 4 mm de khoi loi dom khi cu dong
for i, p in enumerate(P):
    n = bm.vertices[i].normal; h_ = cb.ray_cast(p - n * .02, n, .026)
    if p.z < 1.72 and h_[0] is not None: SINK[i] = n * -.004
print('DA lun', len(SINK))
verts, faces, uvs, mi, sm, allw, src = [], [], [], [], [], [], []
for o in partc.objects:
    me = o.data; b0 = len(verts); verts += [p + (INSET[i] if o.name == 'hand_low' else SINK.get(i, V()) if o.name == 'body_low1' else V()) for i, p in enumerate(co(o.name))]; allw += W[o.name]; assert len(me.uv_layers) == 1
    uv = me.uv_layers[0].data; hid = hidden if o.name == 'body_low1' else set()
    names = [slot(o.name, s.material.name) for s in o.material_slots]
    for f in me.polygons:
        if hid and all(v in hid for v in f.vertices): continue
        faces.append([b0 + v for v in f.vertices]); mi.append(ORDER.index('M_Gold' if f.index in TRIM.get(o.name, ()) else names[f.material_index])); sm.append(f.use_smooth)
        uvs += [tuple(uv[l].uv) for l in f.loop_indices]
used = {v for f in faces for v in f}; ren = {v: i for i, v in enumerate(sorted(used))}
verts = [verts[v] for v in sorted(used)]; allw = [allw[v] for v in sorted(used)]; faces = [[ren[v] for v in f] for f in faces]
me = bpy.data.meshes.new('SK_NuHiepSi'); me.from_pydata(verts, [], faces)
for n in ORDER: me.materials.append(MAT[n])
me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', sm)
ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', [x for u in uvs for x in u]); me.update()
sk = bpy.data.objects.new('SK_NuHiepSi', me); rigc.objects.link(sk); sk.parent = arm
m = sk.modifiers.new('Armature', 'ARMATURE'); m.object = arm
G = {n: sk.vertex_groups.new(name=n) for n, *_, df in B if df}
for i, w in enumerate(allw):
    for k, v in w.items(): G[k].add([i], v, 'REPLACE')
h = D['SM_HairTemp'].data; h.materials.clear(); h.materials.append(MAT['M_HairTemp'])
partc.hide_viewport = True; partc.hide_render = True
# ---------- kiem so ----------
cnt = [len([g for g in v.groups if g.weight > 0]) for v in me.vertices]; tot = [sum(g.weight for g in v.groups) for v in me.vertices]
print('CHECK verts', len(me.vertices), 'tris', sum(len(f.vertices) - 2 for f in me.polygons), 'bones', len(ad.bones), 'maxinf', max(cnt), 'empty', cnt.count(0), 'sum %.5f..%.5f' % (min(tot), max(tot)))
print('SLOT', {n: sum(len(f.vertices) - 2 for f in me.polygons if f.material_index == i) for i, n in enumerate(ORDER)})
use = {}
for w in allw:
    for k in w: use[k] = use.get(k, 0) + 1
print('BONE khong co dinh', [n for n, *_, df in B if df and n not in use])
json.dump({'shift_m': list(sc['shift']), 'grip': list(grip)}, open(DVK+'/kit/reports/MOCK/knight_rig.json', 'w')) if 0 else None
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
