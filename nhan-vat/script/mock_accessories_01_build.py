"""mock_accessories_01_build.py -- <ban_sao_Knight_mock.blend> [ten luoi can xuat, cach nhau dau phay; mac dinh ca 3]
Dung SM_Crown, SM_EarFeather (gan xuong head) va SM_Lotus (gan xuong hand_l) -> models/nhan-vat/fbx/PhuKien/*.fbx + Accessories_mock.blend.
Chi DOC ma tran xuong tu BAN SAO cua Knight_mock.blend. Vi tri lay bang cach khop camera voi 205921.png va 205939.png roi quy ve (azimut, chieu cao) tren vanh.
Toa do thiet ke vuong mien: x = 2*azimut(do), duong = ben trai nhan vat; h = mm tren tam vanh; o = mm ra ngoai mat trong cua vanh."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector as V, Matrix
_a = sys.argv[sys.argv.index('--') + 1:]; src = _a[0]; ONLY = _a[1].split(',') if len(_a) > 1 else ['SM_Crown', 'SM_EarFeather', 'SM_Lotus']
OUT = DVK+'/models/nhan-vat/fbx/PhuKien/'; BL = DVK+'/models/nhan-vat/blender/Accessories_mock.blend'; os.makedirs(OUT, exist_ok=True)
# ---- xuong (doc tu ban sao)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src.replace('\\', '/')) as (f, t): t.objects = ['Armature']; t.actions = ['AS_Idle']
arm = bpy.data.objects['Armature']; sc = bpy.context.scene; sc.collection.objects.link(arm); vl = bpy.context.view_layer
HB = arm.data.bones['head'].matrix_local.copy(); LB = arm.data.bones['hand_l'].matrix_local.copy()
arm.data.pose_position = 'POSE'; arm.animation_data_create(); arm.animation_data.action = bpy.data.actions['AS_Idle']
try: arm.animation_data.action_slot = bpy.data.actions['AS_Idle'].slots[0]
except Exception as e: print('slot', e)
sc.frame_set(0); vl.update(); LP = arm.pose.bones['hand_l'].matrix.copy(); PIN = (arm.pose.bones['thumb_03_l'].tail + arm.pose.bones['index_02_l'].tail) / 2      # tay trai o khung 0 cua Idle; diem kep giua dau ngon cai va dot 2 ngon tro
# ---- vat lieu
def mat(n, c, m, r):
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes['Principled BSDF']; lin = [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r; x.diffuse_color = (*lin, 1); x.metallic = m; x.roughness = r; return x
SPEC = {'M_Silver': ('#B9BDC6', 1, .25), 'M_Gem': ('#0E5C8F', 0, .08), 'M_Feather': ('#C6D2EC', 0, .55), 'M_Petal': ('#9CCBEC', 0, .45), 'M_Stem': ('#5E6B32', 0, .5)}
MT = {k: mat(k, *v) for k, v in SPEC.items()}
# ---- bo gom luoi
class Mesh:
    def __init__(s, slots): s.v = []; s.f = []; s.m = []; s.sm = []; s.uv = []; s.col = []; s.slots = slots
    def add(s, vs, fs, slot, smooth=True, uv=None, col=None):
        b = len(s.v); s.col += list(col) if col is not None else [(1, 1, 1)] * len(vs); s.v += [tuple(p) for p in vs]; k = s.slots.index(slot)
        for f in fs: s.f.append([b + i for i in f]); s.m.append(k); s.sm.append(smooth); s.uv.append([uv[i] for i in f] if uv else None)
    def make(s, name, frame, sharp=55):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        for x in s.slots: me.materials.append(MT[x])
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.sm)
        uv = me.uv_layers.new(name='UVMap')
        for p, u in zip(me.polygons, s.uv):
            for li, q in zip(p.loop_indices, u or [(0, 0)] * p.loop_total): uv.data[li].uv = q
        if any(c != (1, 1, 1) for c in s.col):   # mau dinh sRGB
            ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
            for l in me.loops: ca.data[l.index].color_srgb = (*s.col[l.vertex_index], 1)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE'); bm.to_mesh(me); bm.free()
        # recalc dua ca khoi ve mot phia; dam bao phia do la phia ngoai (the tich duong) cho tung khoi roi
        flip_inward(me); me.set_sharp_from_angle(angle=math.radians(sharp)); 
        for p, k in zip(me.polygons, range(len(me.polygons))): pass
        me.transform(frame.inverted()); ob.matrix_world = frame; me.update(); return ob
def islands(me):
    par = list(range(len(me.vertices)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges: par[fd(e.vertices[0])] = fd(e.vertices[1])
    d = {}
    for p in me.polygons: d.setdefault(fd(p.vertices[0]), []).append(p.index)
    return list(d.values())
def flip_inward(me):
    co = [v.co for v in me.vertices]; bad = []
    for g in islands(me):
        c = co[me.polygons[g[0]].vertices[0]]; vol = sum((co[me.polygons[i].vertices[0]] - c).dot((co[me.polygons[i].vertices[1]] - c).cross(co[me.polygons[i].vertices[2]] - c)) for i in g)
        if vol < 0: bad += g
    if bad:
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in bad]); bm.to_mesh(me); bm.free()
def cr(P, n):                                   # Catmull-Rom, lay mau deu theo do dai
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, 16, endpoint=False): o.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    o = np.array(o + [P[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(u, s, o[:, k]) for k in range(o.shape[1])], 1)
nz = lambda v: v / (np.linalg.norm(v) + 1e-12)
def sweep(M, P, nrm, a, b, slot, ns=6, closed=False, ph=.5, capv=0.):
    """ong bop det: P diem (m), nrm phap tuyen ngoai, a ban rong trong mat vanh, b ban day (m, theo diem). Hai dau nhon kin."""
    n = len(P); vs = []; fs = []; uv = []
    for i in range(n):
        T = nz((P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])); N = nz(nrm[i] - T * nrm[i].dot(T)); B = np.cross(T, N)
        for k in range(ns): t = 2 * math.pi * k / ns + ph * math.pi; vs.append(P[i] + B * a[i] * math.cos(t) + N * b[i] * math.sin(t)); uv.append((k / ns, i / n))
    for i in range(n if closed else n - 1):
        for k in range(ns): j = (i + 1) % n; fs.append((i * ns + k, i * ns + (k + 1) % ns, j * ns + (k + 1) % ns, j * ns + k))
    if not closed:
        for i, q in ((0, 1), (n - 1, n - 2)):
            c = len(vs); vs.append(P[i] + nz(P[i] - P[q]) * max(a[i], b[i]) * 1.1); uv.append((.5, i / n + (capv if i else -capv))); fs += [(i * ns + k, i * ns + (k + 1) % ns, c) for k in range(ns)]
    M.add(vs, fs, slot, True, uv)
def ball(M, c, r, slot, nu=10, nv=6):
    vs = [c + V((0, 0, r))] + [c + V((r * math.sin(math.pi * j / nv) * math.cos(2 * math.pi * i / nu), r * math.sin(math.pi * j / nv) * math.sin(2 * math.pi * i / nu), r * math.cos(math.pi * j / nv))) for j in range(1, nv) for i in range(nu)] + [c - V((0, 0, r))]
    I = lambda j, i: 1 + (j - 1) * nu + i % nu; L = len(vs) - 1
    fs = [(0, I(1, i), I(1, i + 1)) for i in range(nu)] + [(I(j, i), I(j + 1, i), I(j + 1, i + 1), I(j, i + 1)) for j in range(1, nv - 1) for i in range(nu)] + [(L, I(nv - 1, i + 1), I(nv - 1, i)) for i in range(nu)]
    M.add(vs, fs, slot, True, [(.5, 1)] + [(i / nu, 1 - j / nv) for j in range(1, nv) for i in range(nu)] + [(.5, 0)])
# ================= VUONG MIEN
_az = np.arange(0, 121.); _sm = lambda k, v: np.convolve(np.pad(np.interp(_az, k, v), 8, 'reflect'), np.hanning(19)[1:-1] / np.hanning(19).sum(), 'valid')
_R = _sm([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120], [119, 120.5, 118.5, 114.5, 109, 104, 101.5, 100, 98, 96, 90.5, 87, 85]); _Z = _sm([0, 20, 35, 55, 63, 80, 92, 100, 108, 120], [1952, 1951, 1944, 1931, 1923, 1909, 1903, 1902, 1905, 1906])
WX = ([0, 29, 53, 64, 76, 104, 131, 240], [0, 36, 61, 68, 80, 107, 133, 240])       # gian phan truoc theo so do lai tren concept
warp = lambda x: math.copysign(np.interp(abs(x), *WX), x)
def pos(x, h, o=0., w=True):
    a = (warp(x) if w else x) / 2; aa = min(abs(a), 119.); r = np.interp(aa, _az, _R) + o; z = np.interp(aa, _az, _Z) + h
    r += -.10 * h * math.exp(-(aa / 45) ** 2) if h > 0 else -.45 * h
    t = math.radians(a); return np.array([r * math.sin(t), 10 - r * math.cos(t), z]) / 1000
rad = lambda x: np.array([math.sin(math.radians(warp(x) / 2)), -math.cos(math.radians(warp(x) / 2)), .08])
C = Mesh(['M_Silver', 'M_Gem'])
def vine(pts, wa, wb=None, n=14, o=2.2, ns=5, prof='tail', both=True, bow=0.):
    """pts (x,h[,o]); prof: tail = day o goc, nhon o ngon; leaf = phinh giua; even = deu"""
    ns = 4 if wa < 1.7 else ns; P = [(p[0], p[1], p[2] if len(p) > 2 else o) for p in pts]; Q = cr(P, n); t = np.linspace(0, 1, n + 1)
    k = {'tail': np.clip(1.05 - .8 * t ** 1.6, .12, 1) * np.clip(.55 + t * 3, 0, 1), 'leaf': .12 + .88 * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .8, 'even': np.clip(np.minimum(.35 + t * 6, .35 + (1 - t) * 6), 0, 1)}[prof]
    wa *= 1.22; wb = (wb * 1.12) if wb else wa * .72; Q[:, 2] += bow * np.sin(np.pi * t)
    for s in ((1, -1) if both else (1,)): sweep(C, np.array([pos(s * q[0], q[1], q[2]) for q in Q]), [rad(s * q[0]) for q in Q], k * wa / 1000, np.maximum(k, .3) * wb / 1000, 'M_Silver', ns)
def curl(cx, cy, r0, r1, a0, turn, n=7):        # xoan oc quanh (cx,cy); a0, turn theo do
    return [(cx + (r0 + (r1 - r0) * i / n) * math.cos(math.radians(a0 + turn * i / n)), cy + (r0 + (r1 - r0) * i / n) * math.sin(math.radians(a0 + turn * i / n))) for i in range(n + 1)]
# vanh: mot thanh duc co 3 go noi, vuot nhon ve hai duoi, vong xuong o giua tran
PR = [(-4.4, 0), (-5, 1.8), (-3.6, 3.8), (-1.9, 2.2), (-.6, 2.3), (.6, 3.4), (1.8, 2.2), (2.7, 2.5), (3.9, 4.1), (5.2, 1.9), (4.5, 0)]
xs = np.linspace(-212, 212, 49); vs = []; uv = []; fs = []; m = len(PR)
for i, x in enumerate(xs):
    a = abs(x) / 2; k = float(np.interp(a, [0, 8, 20, 60, 85, 100, 106], [.72, .85, 1, .95, .62, .34, .12])); dip = -5 * math.exp(-(a / 7) ** 2)
    for j, (h, o) in enumerate(PR): vs.append(pos(x, 0, o * (.35 + .65 * k), False) + np.array([0, 0, (h * k + dip) / 1000])); uv.append((j / m, i / 48))
for i in range(48):
    for j in range(m): fs.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
fs += [tuple(range(m)), tuple(48 * m + j for j in range(m))]; C.add(vs, fs, 'M_Silver', True, uv)
# mui nhon chu V xuong tran + go cheo chay doc vanh
vine([(118, -1, 2.6), (90, -5.2, 2.8), (60, -6.6, 2.8), (36, -6.4, 2.8), (21, -9, 2.4), (11, -16.5, 2), (5, -24, 1.8), (.9, -32, 1.8)], 2.2, 1.8, 24, prof='even')
vine([(44, 1, 4), (28, -1.5, 4), (15, -7, 3.6), (7.5, -14, 3), (3.6, -21, 2.6), (1.6, -27, 2.4)], 1.6, 1.3, 12, prof='tail')
vine([(150, 4.5, 2.6), (120, 5.6, 3), (92, 5.4, 3.4), (66, 7.2, 3.4), (50, 6.2, 3.4), (30, 6.4, 3.4)], 1.5, 1.3, 16, prof='leaf')
# cuon hinh tim om tinh the giua
vine([(20, 4), (10, 9), (5.5, 20), (6.8, 33), (8.2, 44), (6.6, 55)] + curl(11.2, 62.5, 5, 1.8, 190, -330, 9), 1.75, 1.3, 31, o=2.4)
vine([(2.5, 3), (12.5, 11), (18, 25), (15.5, 38)] + curl(9.5, 36, 6.5, 2, 45, 330), 1.6, 1.25, 24, o=5.2)
vine([(8, 1), (2.5, 9), (2.2, 18), (6, 26)], 1.7, 1.2, 8, o=6.2, prof='leaf')
# la lua va cuon om tinh the canh
vine([(30, 4), (21, 12), (19.5, 26), (24, 38), (22, 51)], 3.0, 1.5, 12, o=2.8, prof='leaf', bow=1.5)
vine([(40, 4), (33, 10), (32, 20), (37, 29), (36, 39)], 2.7, 1.4, 11, o=3.0, prof='leaf', bow=1.5)
vine([(22, 3), (29, 9), (31, 17), (27, 24)] + curl(24.5, 20, 3.4, 1.4, 60, 250, 5), 1.35, 1.1, 14, o=5.0)
vine([(62, 4), (51, 6.5), (45, 13), (46, 21), (51, 27), (50, 33)], 2.2, 1.3, 12, o=2.6, prof='leaf', bow=1.2)
vine([(34, 4), (42, 6), (47, 11)] + curl(43, 13, 4, 1.5, -20, 290, 6), 1.3, 1.1, 14, o=5.2)
# moc luoi liem, cuon nho, nhanh bi
vine([(74, 5), (64, 10), (57.5, 20), (57.5, 32), (64, 43)], 1.9, 1.3, 13, o=2.4)
vine([(59, 17), (56.5, 11), (52, 8.5)], 1.2, 1.0, 5, o=3.4)
vine([(56, 5), (66, 7), (77, 10)] + curl(76, 17, 6, 1.7, -60, 400, 9), 1.5, 1.2, 20, o=3.2)
vine([(84, 4), (92, 8), (99, 17.5), (106, 18), (112, 12), (110, 5)], 1.5, 1.4, 12, o=4.4, prof='even')
vine([(90, 3), (106, 6), (118, 17), (127, 30), (131.5, 45), (131, 62)], 2.3, 2.0, 15, o=2.6)
vine([(121, 21), (132, 32), (142, 42), (149, 52)], 1.6, 1.4, 9, o=2.6)
vine([(112, 6), (126, 8), (139, 15), (147, 15.5), (148, 9)], 1.5, 1.2, 12, o=2.8)
# o do tinh the: cuong noi vanh + hai chau om chan da (khong de da lo lung)
vine([(0, -4), (0, 12), (0, 27)], 2.0, 1.8, 5, o=1.8, prof='even', both=False)
vine([(.5, 9), (4.4, 17), (5.2, 27), (3.6, 37)], 1.85, 1.3, 5, o=4.2, prof='leaf')
vine([(24, 3), (26, 12), (26.8, 23)], 1.75, 1.6, 4, o=.8, prof='even')
vine([(25.8, 13), (22.2, 20), (22.4, 27), (24.6, 35)], 1.6, 1.3, 5, o=3.0, prof='leaf')
vine([(26.4, 13), (31, 20), (32, 27), (30.6, 35)], 1.6, 1.3, 5, o=3.0, prof='leaf')
vine([(41, 2), (42.2, 8), (43.2, 14)], 1.75, 1.6, 4, o=.8, prof='even')
vine([(41.6, 6), (38.8, 12), (40, 19), (43.4, 26)], 1.6, 1.3, 5, o=3.0, prof='leaf')
vine([(42.4, 6), (47.6, 11), (50, 18), (50.6, 26)], 1.6, 1.3, 5, o=3.0, prof='leaf')
def crystal(x0, h0, x1, h1, w, d, o, seed):
    rnd = np.random.RandomState(seed); p0, p1 = pos(x0, h0, o), pos(x1, h1, o); ax = p1 - p0; T = nz(ax); N = nz(rad(x0) - T * rad(x0).dot(T)); B = np.cross(T, N); vs = [p0]
    for t, k in ((.14, .9), (.79, 1.)):
        for i in range(6): a = math.pi / 3 * i + .3; j = 1 + .16 * (rnd.rand() - .5); vs.append(p0 + ax * (t + (.12 * (rnd.rand() - .5) if t > .5 else 0)) + (B * math.cos(a) * w / 2 + N * math.sin(a) * d / 2) * k * j / 1000)
    vs.append(p1 + B * w * .1 / 1000)
    fs = [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)] + [(1 + i, 7 + i, 7 + (i + 1) % 6, 1 + (i + 1) % 6) for i in range(6)] + [(13, 7 + (i + 1) % 6, 7 + i) for i in range(6)]
    C.add(vs, fs, 'M_Gem', False, [(.5, 0)] + [(i / 6, .16) for i in range(6)] + [(i / 6, .72) for i in range(6)] + [(.5, 1)])
crystal(0, 24, 0, 72, 12, 9.5, 1.8, 1)
for s in (1, -1): crystal(s * 26.5, 20, s * 30, 59, 11, 9, .8, 4 + s); crystal(s * 42.5, 10, s * 53, 46, 10.5, 8.5, .8, 8 + s)
def marquise(h, w, l, o):                       # da mat nhieu canh co o bac
    c = pos(0, h, o); N = nz(rad(0) + np.array([0, 0, .42])); B = np.array([1., 0, 0]); T = np.cross(N, B); n = 8
    q = [(math.cos(2 * math.pi * i / n) * abs(math.cos(2 * math.pi * i / n)) ** .15, math.sin(2 * math.pi * i / n)) for i in range(n)]
    vs = [c + (B * x * w / 2 + T * y * l / 2) / 1000 for x, y in q] + [c + (B * x * w * .28 + T * y * l * .3 + N * 2.2) / 1000 for x, y in q] + [c - N * .002]
    C.add(vs, [tuple(range(8, 16))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [((i + 1) % n, i, 16) for i in range(n)], 'M_Gem', False, [(.5 + x / 2, .5 + y / 2) for x, y in q] * 2 + [(.5, .5)])
    P = np.array([c + (B * math.cos(t) * (w / 2 + .5) + T * math.sin(t) * (l / 2 + .5)) / 1000 for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]); sweep(C, P, [N] * 12, [.0011] * 12, [.0013] * 12, 'M_Silver', 4, True)
marquise(-10.5, 7.5, 13, 5); marquise(-21.5, 4.4, 7, 4.2)
for s in (1, -1):
    ball(C, V(pos(s * 104, 11, 5)), .006, 'M_Gem'); ball(C, V(pos(s * 131, 68.5, 2.6)), .0062, 'M_Gem')
    c = pos(s * 131, 63, 2.6); P = np.array([c + np.array([math.cos(t), math.sin(t), 0]) * .0034 for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]); sweep(C, P, [np.array([0, 0, 1.])] * 10, [.0011] * 10, [.0011] * 10, 'M_Silver', 4, True)
crown = C.make('SM_Crown', HB)
# ================= LONG VU (ben phai nhan vat = -X)
F = Mesh(['M_Feather']); ROOT = np.array([-.1035, -.044, 1.8865])
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); ss = lambda x: (lambda q: q * q * (3 - 2 * q))(min(max(x, 0.), 1.))
CB, CM, CT = hx('#98B5E0'), hx('#BCCCE8'), hx('#E6ECF7'); RB, RT = hx('#7593C6'), hx('#A9B9D9')     # goc, giua, ngon; song goc, song ngon
def feather(ang, L, W, flare, bend, lift, seed, NR=72):
    """ang: do, tu huong len nga ra sau; flare: xoe ra ngoai; bend: ngon cong ve phia sau/duoi (ti le L); lift: lop chong ra ngoai (mm).
    Vo kin: mat truoc va mat sau la hai tam rieng (cach nhau ~1,3 mm), chi chung dinh o mep rang cua, canh mep sac nen phap tuyen moi mat dung phia.
    36 to moi ben: moi to = 1 hang go + 1 hang ranh, sau ~0,35 mm, con lai de mau dinh ganh."""
    rnd = np.random.RandomState(seed); a, fl = math.radians(ang), math.radians(flare); back = np.array([-math.sin(fl), math.cos(fl), 0]); up = nz(np.array([-math.sin(fl) * .55, 0, 1.]))
    D = nz(up * math.cos(a) + back * math.sin(a)); N = np.cross(back, up); N = nz(N - D * N.dot(D)); N = -N if N[0] > 0 else N; S = np.cross(D, N); Sb = nz(back * math.cos(a) - up * math.sin(a)); T0 = .07
    def mid(t):                                 # song long: goc cam vao toc, than cong nhe
        return ROOT + D * L * t + Sb * bend * L * (t * t - .35 * t) + N * (lift / 1000 * ss(t / .13) - .011 * (1 - ss(t / .13)) + .009 * math.sin(t * 2.3) * (L / .118))
    def half(t): q = min(max((t - T0) / (1 - T0), 0), 1); return max(W / 2 * math.sin(math.pi * q ** .80) ** .90 * (1 - .10 * q), .0007)
    split = {sd: set(rnd.choice(np.arange(20, NR - 12, 2), 3, replace=False)) for sd in (-1, 1)}
    vs = [mid(0.)]; uv = [(.5, 0.)]; col = [tuple(RB)]; fs = []
    for i in range(1, NR):
        t = i / NR; c = mid(t); w = half(t); tip = i % 2; k = ss(w / .004); damp = 1 - t ** 8; base = CB + (CM - CB) * ss(t / .5) if t < .5 else CM + (CT - CM) * ss((t - .5) / .45)
        row = {}
        for sd in (-1, 1):
            wf = (1.0 + .025 * (rnd.rand() - .5)) if tip else (.972 - .02 * rnd.rand()); wf = .87 if (not tip and i in split[sd]) else wf; g = (.00017 if tip else -.00017) * k; sh = 1.0 if tip else .90
            row[sd] = [(c + S * sd * w * .42 + D * w * .50 * damp + N * (.0007 * k + g + .0002), (.5 + sd * .19, t), base * (1.0 if tip else .80)),
                       (c + S * sd * w * wf + D * w * 1.22 * damp + N * (-.0006 * k + g * .5), (.5 + sd * .45 * wf, t), np.minimum((base * .6 + CT * .4) * (1.03 if tip else .87), 1))]
        rc = RB + (RT - RB) * t
        for q in (row[-1][1], row[-1][0], (c + N * .0003, (.5, t), rc * .95), row[1][0], row[1][1], (c - N * .0011, (.5, t), rc * .95)): vs.append(q[0]); uv.append(q[1]); col.append(tuple(q[2]))
    vs.append(mid(1.)); uv.append((.5, 1.)); col.append(tuple(CT)); e = len(vs) - 1; I = lambda i, j: 1 + (i - 1) * 6 + j; ring = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
    for p, q in ring:
        fs.append((0, I(1, p), I(1, q))); fs.append((I(NR - 1, p), e, I(NR - 1, q)))
        for i in range(1, NR - 1): fs.append((I(i, p), I(i + 1, p), I(i + 1, q), I(i, q)))
    F.add(vs, fs, 'M_Feather', True, uv, col)
    n0 = len(F.v); m = 11; ts = np.linspace(.0, .955, m); P = np.array([mid(t) for t in ts]) - N * .0003; h = 1 - ts; sweep(F, P, [N] * m, .00045 + .00105 * h, .00095 + .00065 * h, 'M_Feather', 4, ph=0., capv=.03)
    n1 = len(F.v); F.col[n0:n1] = [tuple(RB + (RT - RB) * ts[min(i // 4, m - 1)]) if i < 4 * m else tuple(RB if i == 4 * m else RT) for i in range(n1 - n0)]
feather(93, .092, .031, 24, .13, 0, 3); feather(72, .101, .034, 20, .12, 3, 5); feather(43, .117, .037, 15, .13, 6, 8); feather(12, .120, .034, 9, .05, 9, 13)
feat = F.make('SM_EarFeather', HB, 75)
_m = feat.data; _n = [None] * len(_m.loops)      # goc nao phap tuyen muot lech qua xa mat (khe rang cua) thi keo ve phap tuyen mat
for p in _m.polygons:
    for li in p.loop_indices: v = _m.corner_normals[li].vector.copy(); d = v.dot(p.normal); _n[li] = v if d > .35 else (v + p.normal * (1.0 - d)).normalized()
_m.normals_split_custom_set(_n)
# ================= HOA SEN: dung quanh goc = diem kep, +Z doc cuong, roi xoay theo tay trai o khung 0 cua Idle
S = Mesh(['M_Petal', 'M_Stem']); zz = np.array([0, 0, 1.])
stem = cr([(-.012, 0, -.158), (-.006, 0, -.08), (0, 0, 0), (.002, 0, .06), (.009, .002, .115), (.021, .004, .148)], 17); k = np.linspace(0, 1, 18)
sweep(S, stem, [np.array([0, 1., 0])] * 18, .0027 + .0016 * k ** 2, .0027 + .0016 * k ** 2, 'M_Stem', 7)
top = stem[-1]; AX = nz(nz(stem[-1] - stem[-3]) + zz * .25); E1 = nz(np.cross(AX, [0, 1., 0])); E2 = np.cross(AX, E1)
def petal(az, L, W, open_, curlv, z0, nl, nw=4):
    a = math.radians(az); d = E1 * math.cos(a) + E2 * math.sin(a); s = np.cross(AX, d); vs = []; uv = []; fs = []; p = np.array([.0035, z0]); th = math.radians(open_); g = []
    for i in range(nl + 1):
        t = i / nl; w = W / 2 * max(math.sin(math.pi * min(t ** .82 * .94 + .06, 1.)) ** .85 if t < 1 else 0, .03); g.append((p.copy(), w, t, th)); p = p + np.array([math.sin(th), math.cos(th)]) * L / nl; th += math.radians(curlv) / nl
    for side in (0, 1):
        for q, w, t, h in g:
            n2 = np.array([-math.cos(h), math.sin(h)])                  # phia trong long hoa
            for j in range(nw + 1):
                u = j / nw * 2 - 1; cup = w * .42 * u * u; off = side * .0011 * (1 - u * u) + side * .00012; r, z = q + n2 * (cup - off); vs.append(top + d * r + s * u * w + AX * z); uv.append((.5 + u * .45, t))
    m = nw + 1; b = (nl + 1) * m
    for i in range(nl):
        for j in range(nw): x = i * m + j; fs += [(x, x + 1, x + m + 1, x + m), (b + x + 1, b + x, b + x + m, b + x + m + 1)]
        for j in (0, nw): x = i * m + j; fs.append((x, x + m, b + x + m, b + x))
    for i in (0, nl):
        for j in range(nw): x = i * m + j; fs.append((x, b + x, b + x + 1, x + 1))
    S.add(vs, fs, 'M_Petal', True, uv)
for i in range(6): petal(i * 60 + 8, .044 + .003 * (i % 2), .027, 66 + 8 * (i % 3 - 1), -34, .0002 * i, 6)
for i in range(5): petal(i * 72 + 40, .029, .017, 38 + 5 * (i % 2), -24, .0022 + .0002 * i, 4, 2)
ball(S, V(top + AX * .006), .0055, 'M_Stem', 8, 5)
# khung sen trong khong gian tay: huong cuong chon bang quet goc o tu the Idle: gan concept nhat ma cuong va hoa khong cham tay/giap co tay (cach >= 1,5 cm)
zw = V((math.tan(math.radians(20)), -math.tan(math.radians(10)), 1)).normalized(); xw = V((1, -.35, 0)); xw = (xw - zw * xw.dot(zw)).normalized(); RW = Matrix((xw, zw.cross(xw), zw)).transposed()
ROT_L = LP.to_3x3().normalized().inverted() @ RW; LOC_L = LP.inverted() @ PIN                                   # trong truc hand_l
me_frame = Matrix.Identity(4); lotus = S.make('SM_Lotus', me_frame, 60); lotus.data.transform(ROT_L.to_4x4()); lotus.matrix_world = LB @ Matrix.Translation(LOC_L)
# ---- xuat
def sel(o):
    for x in vl.objects: x.select_set(False)
    o.select_set(True); vl.objects.active = o
bpy.data.objects.remove(arm); info = {}
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for o in (crown, feat, lotus):
    info[o.name] = {'tris': len(o.data.polygons), 'slots': [m.name for m in o.data.materials]}
    if o.name not in ONLY: continue
    w = o.matrix_world.copy(); o.matrix_world = Matrix.Identity(4); vl.update(); sel(o)
    bpy.ops.export_scene.fbx(filepath=OUT + o.name + '.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, object_types={'MESH'}, colors_type='SRGB')
    o.matrix_world = w
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=BL, compress=True)
R = lambda v, n=4: [round(x, n) for x in v]
note = {'M_Silver': 'bac SANG cua vuong mien. Trung ten slot voi M_Silver cua SK_NuHiepSi (day xich, bac toi #6E7078, rough 0,35): can MI rieng, vi du MI_Crown_Silver, nhu cach MI_Sword_Silver dang lam cho SM_KiemVong', 'M_Gem': 'xanh duong trong; neu muon da sang hon thi tang emissive nhe, khong can translucent', 'M_Feather': 'MAU DINH RGB (gia tri sRGB, tu pow 2.2 roi noi vao BaseColor): goc xanh lam nhat, ngon trang xanh, song dam hon, ranh to toi hon ~20%. Khong dung mau dinh thi pha theo UV.v nhu cu (0 o goc, 1 o ngon) van dung. TAT two-sided: moi long la vo kin co mat truoc va mat sau rieng, phap tuyen dung phia. Nen them subsurface/two-sided foliage nhe neu nguoc sang con toi', 'M_Petal': 'UV.v = 0 o long hoa, 1 o ngon canh: co the pha #DCEEF8 (long) sang #6FB2E0 (ngon)', 'M_Stem': 'cuong va nhuy'}
def item(n, bone, loc, vis, extra):
    return dict({'mesh': n, 'file': n + '.fbx', 'bone': bone, 'attach_rule': 'SnapToTarget (location, rotation), scale 1', 'transform': {'location_cm': R(loc, 3), 'rotation': [0, 0, 0], 'scale': [1, 1, 1]}, 'default_visible': vis, 'collision': False, 'tris': info[n]['tris'],
                 'slots': {k: {'color': SPEC[k][0], 'metallic': SPEC[k][1], 'roughness': SPEC[k][2], 'ghi_chu': note[k]} for k in info[n]['slots']}}, **extra)
PV = [0, -17.5, -1.0]
json.dump({'don_vi': 'cm, do (rotation = pitch, yaw, roll), theo truc cuc bo cua xuong trong UE (Blender lat dau Y)', 'color': 'sRGB hex',
    'truc_xuong_head_trong_UE': {'+X': 'ben trai nhan vat', '-Y': 'len dinh dau', '+Z': 'ra truoc mat'},
    'items': [
        item('SM_Crown', 'head', (0, 0, 0), True, {'luu_y': 'Kieu bang-do ho sau gay nhu tuong (205958, 210509), khong phai vong kin. Luoi da xoay san theo truc xuong head, xem rieng se thay nam nghieng.',
            'khi_doi_toc': {'diem_giu_p_cm': PV, 'cong_thuc': 'location_cm = p*(1 - s) + d, tinh rieng tung truc; s = scale, d = do dich mong muon. p la tam vanh, nho vay scale khong lam vanh chay len xuong.',
                'scale': 'X = rong trai-phai, Z = truoc-sau, Y = cao cua cac nhanh. Toc day them t cm moi ben: s_X = s_Z = 1 + t/10,5. Vi du toc day them 0,5 cm: scale (1.048, 1, 1.048), location (0, 0, 0.048).',
                'dich': 'nang vanh h cm: Y = -h. Dua ra truoc f cm: Z = +f. Nghieng truoc/sau: xoay quanh X, roi bu vi tri de tam p dung yen.',
                'kiem': 'mat trong cua vanh nen cach mat toc 0-5 mm; neu can sua sau hon thi doi bang _R (ban kinh theo azimut, mm) va _Z (cao do vanh, mm) trong mock_accessories_01_build.py roi chay lai.'}}),
        item('SM_EarFeather', 'head', (0, 0, 0), True, {'luu_y': 'Ben phai nhan vat (-X). Goc chum long o phia tren truoc chop tai nhu anh 205921/205939, ngon toa len va ra sau.', 'goc_long_vu_trong_truc_xuong_cm': R(((HB.inverted() @ V(ROOT))[k] * q for k, q in ((0, 100), (1, -100), (2, 100))), 2), 'khi_doi_toc': 'Toc ben phai day them t cm: location_cm X = -t. Khong can scale. Goc 4 long cam vao toc khoang vai mm; khong co hat da va moc bac (cac hat thuoc vuong mien).'}),
        item('SM_Lotus', 'hand_l', (LOC_L.x * 100, -LOC_L.y * 100, LOC_L.z * 100), False, {'luu_y': 'Goc toa do = diem ngon tay kep cuong. Huong cuong da xoay san theo hand_l o khung 0 cua AS_Idle. An mac dinh: tay trai chua co tu the cam hoa trong 4 clip, cac ngon chua kep vao cuong. Khi co clip cam hoa, chinh lai transform.'})],
    'rest_kiem': {'head': [R(r) for r in HB], 'hand_l': [R(r) for r in LB]}}, open(OUT + 'attach.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('INFO ' + json.dumps(info) + ' lotus ' + str(LOC_L))
