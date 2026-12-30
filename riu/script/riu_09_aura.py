"""Xem thu aura set, riu dung yen. -- nen | set <dau> <cuoi>   (nen = riu + tung den chop; set = R tia, G vung phat sang)"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math, random
import numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; R = DVK+"/"; O = R + "models/riu/tmp/aura/"; NF = 96
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=R + "models/riu/fbx/SM_RiuVong.fbx"); ax = next(o for o in bpy.data.objects if o.type == 'MESH')
sc = bpy.context.scene; bpy.context.view_layer.update(); M = ax.matrix_world.copy()
def img(p, cs): i = bpy.data.images.load(p); i.colorspace_settings.name = cs; return i
def mat(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes.clear(); N, L = m.node_tree.nodes.new, m.node_tree.links.new; return m, N, L, N('ShaderNodeOutputMaterial')
def T(N, p, cs='Non-Color'): t = N('ShaderNodeTexImage'); t.image = img(p, cs); return t.outputs[0]
def mth(N, L, op, a, b):
    m = N('ShaderNodeMath'); m.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: L(x, m.inputs[i])
    return m.outputs[0]
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
eye, tgt = Vector((.27, -3, .42)), Vector((-.05, 0, .245)); cam.matrix_world = Matrix.Translation(eye) @ (tgt - eye).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = 98; cam.data.clip_start = .01
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; sc.render.image_settings.file_format = 'PNG'
sc.world = w = bpy.data.worlds.new("w"); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
DEN = [(-.42, -.22, .52), (-.36, -.25, .02), (.12, -.28, .62), (.24, -.25, .25)]
if A[0] == 'nen':
    m, N, L, out = mat("riu"); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); t = R + "models/riu/textures/T_Riu_"
    L(T(N, t + "BC.png", 'sRGB'), b.inputs['Base Color']); s = N('ShaderNodeSeparateColor'); L(T(N, t + "ORM.png"), s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    s = N('ShaderNodeSeparateColor'); L(T(N, t + "N.png"), s.inputs[0]); c = N('ShaderNodeCombineColor'); L(s.outputs[0], c.inputs[0]); L(mth(N, L, 'SUBTRACT', 1, s.outputs[1]), c.inputs[1]); L(s.outputs[2], c.inputs[2]); nm = N('ShaderNodeNormalMap'); L(c.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    ax.data.materials.clear(); ax.data.materials.append(m)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
    def lamp(loc, t, sx, sy, e, col):
        l = bpy.data.lights.new("a", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; a = bpy.data.objects.new("a", l); sc.collection.objects.link(a); a.matrix_world = Matrix.Translation(loc) @ (Vector(t) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); return a
    key = [lamp((-1.1, -1, .3), (0, 0, 0), .5, 2.4, 11, (1, .95, .88)), lamp((1.3, -.7, 0), (0, 0, 0), .35, 2.4, 9, (.75, .85, 1)), lamp((0, 1.2, .6), (0, 0, .2), 1, 1, 14, (.7, .82, 1)), lamp((-.5, -3.6, .2), (0, 0, -.1), 1.8, 3.2, 11, (1, .97, .93))]
    chop = []
    for p in DEN: l = bpy.data.lights.new("p", 'POINT'); l.energy = 5; l.shadow_soft_size = .06; l.color = (.38, .6, 1); a = bpy.data.objects.new("p", l); a.location = p; sc.collection.objects.link(a); chop.append(a)
    def go(on, fn):
        for a in key + chop: a.hide_render = a not in on
        sc.render.filepath = O + fn; bpy.ops.render.render(write_still=True)
    bg.inputs[0].default_value = (.012, .013, .018, 1); sc.view_settings.view_transform = 'AgX'; go(key, "nen.png")
    bg.inputs[0].default_value = (0, 0, 0, 1); sc.view_settings.view_transform = 'Standard'
    for i, a in enumerate(chop): go([a], f"den{i}.png")
    sys.exit()
bg.inputs[0].default_value = (0, 0, 0, 1); sc.view_settings.view_transform = 'Standard'
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.eevee.taa_render_samples = 16
m, N, L, out = mat("g"); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); P = R + "models/riu/painter/mask/m_"     # vung phat sang: da quy, men lam, ranh hoa van
g = mth(N, L, 'MAXIMUM', T(N, P + "da_quy.png"), mth(N, L, 'MAXIMUM', mth(N, L, 'MULTIPLY', T(N, P + "lam.png"), .06), mth(N, L, 'MAXIMUM', mth(N, L, 'MULTIPLY', T(N, P + "nen.png"), .40), mth(N, L, 'MULTIPLY', T(N, P + "van_chim.png"), .16))))
c = N('ShaderNodeCombineColor'); L(g, c.inputs[1]); L(c.outputs[0], em.inputs[0]); ax.data.materials.clear(); ax.data.materials.append(m)
m2, N, L, out = mat("t"); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (1, 0, 0, 1); L(em.outputs[0], out.inputs[0])
if A[0] == 'lan':                                         # set mong lan tu vien da ra mep luoi, bam theo mat truoc cua riu
    from mathutils.bvhtree import BVHTree
    NF = 132; me = ax.data; W = [M @ v.co for v in me.vertices]; bv = BVHTree.FromPolygons(W, [p.vertices[:] for p in me.polygons]); DA = np.array([0, .270])
    geo = N('ShaderNodeNewGeometry') if False else m.node_tree.nodes.new('ShaderNodeNewGeometry'); vm = m.node_tree.nodes.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'; LK = m.node_tree.links.new
    sx = m.node_tree.nodes.new('ShaderNodeSeparateXYZ'); LK(geo.outputs['Position'], sx.inputs[0]); cx = m.node_tree.nodes.new('ShaderNodeCombineXYZ'); LK(sx.outputs[0], cx.inputs[0]); LK(sx.outputs[2], cx.inputs[2]); LK(cx.outputs[0], vm.inputs[0]); vm.inputs[1].default_value = (0, 0, .270)
    dv = m.node_tree.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = .8; LK(vm.outputs['Value'], dv.inputs[0]); LK(dv.outputs[0], c.inputs[2])
    def mat_truoc(x, z):
        h = bv.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return h[0].y if h[0] is not None else np.nan
    def bam(P2, off=.005):                                # (x,z) -> 3D sat mat; cho ho thi noi suy
        y = np.array([mat_truoc(x, z) for x, z in P2]); k = np.isnan(y); idx = np.arange(len(y)); y = np.interp(idx, idx[~k], y[~k]) if (~k).any() else np.full(len(y), -.03)
        return np.c_[P2[:, 0], y - off, P2[:, 1]]
    def mep(z):                                           # mep luoi: tia ngang dau tien tu ben trai
        h = [bv.ray_cast(Vector((-1, y, z)), Vector((1, 0, 0)))[0] for y in (0, .001, -.001)]; h = [q.x for q in h if q is not None]; return min(h) if h else None
    def nhieu(n, r, amp):                                 # nhieu gay khuc nhieu tang, hai dau bang 0
        s_ = np.linspace(0, 1, n); o = np.zeros((n, 2)); k_ = 4
        while k_ < n: q = r.normal(size=(k_ + 1, 2)); o += np.c_[np.interp(s_, np.linspace(0, 1, k_ + 1), q[:, 0]), np.interp(s_, np.linspace(0, 1, k_ + 1), q[:, 1])] * amp; amp *= .56; k_ *= 2
        return o * np.minimum(1, np.minimum(s_, 1 - s_) * 9)[:, None]
    cu = bpy.data.curves.new("tia", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 1; cu.materials.append(m2); ob = bpy.data.objects.new("tia", cu); sc.collection.objects.link(ob)
    def ve(P_, rad):
        if len(P_) < 2: return
        s = cu.splines.new('POLY'); s.points.add(len(P_) - 1); s.points.foreach_set('co', np.c_[P_, np.ones(len(P_))].ravel()); s.points.foreach_set('radius', np.broadcast_to(rad, len(P_)).astype(float))
    zs = np.array([.60, .52, .44, .365, .30, .235, .165, .09, .01, -.07]); rg = np.random.default_rng(11); than = []
    for i, z in enumerate(zs):
        z += rg.uniform(-.012, .012); x = mep(z); q = np.array([x + .003, z]); ct = np.array([-.13, DA[1] + (z - DA[1]) * .30]); s_ = np.linspace(0, 1, 97)[:, None]
        than.append(dict(goc=(1 - s_) ** 2 * DA + 2 * s_ * (1 - s_) * ct + s_ ** 2 * q, sd=int(rg.integers(1 << 30)), tre=float(rg.uniform(0, 9)), nhanh=[(int(a), float(rg.choice([-1, 1]) * rg.uniform(.45, 1.0)), float(rg.uniform(.045, .12)), int(rg.integers(1 << 30))) for a in np.sort(rg.integers(14, 88, 6))]))
    em_ = lambda t: t * t * (3 - 2 * t)
    for f in range(int(A[1]), int(A[2])):
        cu.splines.clear(); nhip = f // 3
        for j, T_ in enumerate(than):
            dau = np.clip((f - 8 - T_['tre']) / 62, 0, 1) ** 1.15; duoi = em_(np.clip((f - 100 - T_['tre'] * .6) / 22, 0, 1))      # dau tia bo ra; cuoi vong goc tia roi vien da, chay not ra luoi
            if dau <= 0 or duoi >= 1: continue
            r1 = np.random.default_rng(T_['sd']); r2 = np.random.default_rng(T_['sd'] + 77 * (nhip + 1)); chop = .55 + .45 * r2.random(); chop *= .35 if dau >= 1 and r2.random() < .22 else 1
            P2 = T_['goc'] + nhieu(97, r1, .011) + nhieu(97, r2, .0042); a, b = int(duoi * 96), max(2, int(dau * 96)); P3 = bam(P2); u = np.arange(97) / 96
            rad = .00050 * chop * (1 - .35 * u) + .00035 * np.exp(-((u - dau) / .03) ** 2) * (dau < 1); ve(P3[a:b + 1], rad[a:b + 1])
            for at, goc_, dai, sd in T_['nhanh']:                                                                                # nhanh con moc khi dau tia di qua
                if at >= b or at < a: continue
                k_ = min(1, (b - at) / 14); rn = np.random.default_rng(sd); rj = np.random.default_rng(sd + 31 * (nhip + 1))
                if rj.random() < .30: continue
                d = P2[min(at + 5, 96)] - P2[max(at - 5, 0)]; d /= np.linalg.norm(d) + 1e-9; d = np.array([d[0] * math.cos(goc_) - d[1] * math.sin(goc_), d[0] * math.sin(goc_) + d[1] * math.cos(goc_)])
                Q = P2[at] + np.linspace(0, 1, 33)[:, None] * d * dai; w_ = nhieu(33, rn, .007) + nhieu(33, rj, .003); w_[0] = 0; n_ = max(3, int(33 * k_)); ve(bam(Q + w_)[:n_], .00029 * chop * np.linspace(1, .25, 33)[:n_])
            if dau >= .97 and duoi < .9 and r2.random() < .55:                                                                    # toi mep: tia ngan bat ra
                e0 = P2[96]; d = np.array([-1, r2.uniform(-.8, .8)]); d /= np.linalg.norm(d); l_ = r2.uniform(.02, .07); Q = e0 + np.linspace(0, 1, 17)[:, None] * d * l_ + nhieu(17, r2, .004); ve(np.c_[Q[:, 0], np.full(17, -.002), Q[:, 1]], .00036 * np.linspace(1, .15, 17))
        lan = np.clip((f - 72) / 20, 0, 1) * (1 - em_(np.clip((f - 112) / 18, 0, 1)))                                          # sau khi toi mep, set chay doc luoi
        if lan > 0:
            r = np.random.default_rng(900 + nhip)
            for _ in range(int(5 * lan + .5)):
                z0 = r.uniform(-.10, .58); z = np.linspace(z0, z0 + r.uniform(.05, .13), 25); x = [mep(t) for t in z]
                if any(t is None or t > -.10 for t in x): continue           # vuot dinh luoi thi tia ngang trung mui giao
                Q = np.c_[np.array(x) + .004, z] + nhieu(25, r, .0045); ve(np.c_[Q[:, 0], np.full(25, -.006), Q[:, 1]], .00036 * np.sin(np.linspace(.15, math.pi - .15, 25)))
        r = np.random.default_rng(500 + nhip); e = np.clip(f / 14, 0, 1) * (1 - em_(np.clip((f - 100) / 20, 0, 1)))              # tia li ti quanh vien da
        for _ in range(int(1 + 3 * e)):
            a = r.uniform(0, 2 * math.pi); l_ = r.uniform(.02, .055) * (.4 + .6 * e); Q = DA + np.linspace(0, 1, 17)[:, None] * np.array([math.cos(a), math.sin(a)]) * l_ + nhieu(17, r, .004); ve(bam(Q), .00030 * (.4 + .6 * e) * np.linspace(1, .2, 17))
        sc.render.filepath = O + f"lan_{f:03d}.png"; bpy.ops.render.render(write_still=True)
    sys.exit()
V = np.array([M @ v.co for v in ax.data.vertices]); Nn = np.array([(M.to_3x3() @ v.normal).normalized() for v in ax.data.vertices]); k = (V[:, 2] > -.30) & (Nn[:, 1] < .35); V, Nn = V[k], Nn[k]
wt = np.where(V[:, 2] > .05, 1., .18) * (1 + 2.2 * (np.abs(V[:, 0]) > .10)); wt /= wt.sum(); rs = np.random.default_rng(7)
muc = lambda f: .22 + .78 * (.5 - .5 * math.cos(2 * math.pi * f / NF)) ** 1.6                    # 0.22 nhe -> 1 manh -> nhe, khop vong lap
tia = []                                                                                      # moi tia: khung sinh, tuoi tho, hai dau, co
for f in range(NF):
    e = muc(f)
    for _ in range(rs.poisson(.9 + 2.5 * e)):
        a = rs.choice(len(V), p=wt); d = np.linalg.norm(V - V[a], axis=1); far = .10 + .24 * e * rs.random(); near = np.where((d > far * .55) & (d < far * 1.25))[0]
        if len(near): tia.append((f, int(rs.integers(3, 7)), a, int(rs.choice(near)), .55 + .6 * e * rs.random(), False, int(rs.integers(1 << 30))))
    if rs.random() < .5 * e ** 2: tia.append((f, int(rs.integers(3, 5)), int(rs.choice(np.where(np.abs(V[:, 0]) + (V[:, 2] > .55) * .2 > .14)[0])), -1, 1.15, True, int(rs.integers(1 << 30))))    # tia phong ra ngoai
def frac(p, q, amp, r, n=5):
    L_ = [p, q]
    for _ in range(n):
        o = [L_[0]]
        for a, b in zip(L_, L_[1:]): o += [(a + b) / 2 + r.normal(size=3) * amp * np.linalg.norm(b - a) * (1, .5, 1), b]
        L_ = o
    return np.array(L_)
cu = bpy.data.curves.new("tia", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 1; cu.materials.append(m2); ob = bpy.data.objects.new("tia", cu); sc.collection.objects.link(ob)
def ve(P_, rad):
    s = cu.splines.new('POLY'); s.points.add(len(P_) - 1); s.points.foreach_set('co', np.c_[P_, np.ones(len(P_))].ravel()); s.points.foreach_set('radius', rad)
for f in range(int(A[1]), int(A[2])):
    cu.splines.clear()
    for f0, life, a, b, co, ra, sd in tia:
        t = (f - f0) % NF
        if t >= life: continue
        r = np.random.default_rng(sd + t // 2); fade = (1, 1, .8, .6, .45, .3)[min(t, 5)]; p = V[a] + Nn[a] * .004
        if ra: h = np.array([V[a][0], -.12, V[a][2] - .27]); q = p + h / np.linalg.norm(h) * (.10 + .13 * np.random.default_rng(sd).random())
        else: q = V[b] + Nn[b] * .004
        pt = frac(p, q, .19, r); n = len(pt); s = np.linspace(0, 1, n)
        if not ra: pt += np.outer(np.sin(s * math.pi), ((Nn[a] + Nn[b]) / 2 + (0, -.8, 0)) * .035)     # cong len khoi be mat
        ve(pt, .00115 * co * fade * (1 - .75 * s if ra else .55 + .45 * np.sin(s * math.pi)))
        for _ in range(r.integers(0, 3) + ra):                                                     # nhanh con
            i = int(r.integers(4, n - 5)); dr = pt[i + 4] - pt[i - 4]; q2 = pt[i] + (dr / (np.linalg.norm(dr) + 1e-9) + r.normal(size=3) * .7) * np.linalg.norm(q - p) * .28
            z = frac(pt[i], q2, .2, r, 4); ve(z, .0006 * co * fade * np.linspace(1, .2, len(z)))
    sc.render.filepath = O + f"fx_{f:03d}.png"; bpy.ops.render.render(write_still=True)
