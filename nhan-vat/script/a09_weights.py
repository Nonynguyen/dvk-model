"""a09_weights.py -- Knight_Rig.blend (PARTS + Armature) -> trong so, cat dai vien, gop SK_NuHiepSi. Chay lai duoc.
Giu: thu tu dinh goc cua tung mesh, UV, phap tuyen tuy chinh. Mat da bo di chi lay tu body_hidden.json (a09_hide.py)."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, math, json, os, csv
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.interpolate import poly_3d_calc
ROOT = DVK+'/'; OUT = os.environ.get('A09_OUT') or ROOT + 'models/nhan-vat/blender/Knight_Rig.blend'; HID = os.environ.get('A09_HID') or ROOT + 'models/nhan-vat/script/a09_body_hidden.json'; EXP = ROOT + 'models/nhan-vat/fbx/'; REP = ROOT + 'kit/reports/A09/01/'
if os.environ.get('A09_OUT'): EXP = REP = os.path.dirname(OUT) + '/thu/'                                    # chay thu: khong ghi vao thu muc xuat
D = bpy.data.objects; sc = bpy.context.scene; vl = bpy.context.view_layer; arm = D['Armature']; ad = arm.data; rc = bpy.data.collections['RIG']; pc = bpy.data.collections['PARTS']; pc.hide_viewport = False
if 'SK_NuHiepSi' in D: D.remove(D['SK_NuHiepSi'])
arm.animation_data_clear(); [bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.data.orphans_purge(do_recursive=True)
BN = [b.name for b in ad.bones]; BI = {n: i for i, n in enumerate(BN)}; NB = len(BN); H = {b.name: np.array(b.head_local) for b in ad.bones}; T = {b.name: np.array(b.tail_local) for b in ad.bones}; OLD = set(sc['old_bones'])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
co = lambda n: np.array([v.co[:] for v in D[n].data.vertices])
one = lambda n, m: (lambda a: (a.__setitem__((slice(None), BI[n]), 1.0), a)[1])(np.zeros((m, NB)))
def lim(w, k=4, eps=.004):
    w = np.where(w < eps, 0, w); th = -np.sort(-w, axis=1)[:, k - 1:k]; o = np.argsort(-w, axis=1)[:, k:]; w = w.copy(); np.put_along_axis(w, o, 0, 1); s = w.sum(1, keepdims=True); assert (s > 0).all(); return w / s
def islands(me):
    p = list(range(len(me.vertices)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for e in me.edges: p[f(e.vertices[0])] = f(e.vertices[1])
    g = {}
    for i in range(len(p)): g.setdefault(f(i), []).append(i)
    return list(g.values())
W = {}; PN = [o.name for o in pc.objects]
# ---------- da: heat tren xuong chinh, roi tach xuong xoan ----------
BODY = D['body_low1']; FINE = BODY.data; BODY.data = bpy.data.meshes['body_tho']                                    # tinh tren luoi tho, noi suy len luoi min bang SUBSURF cap 1
aux = [n for n in BN if n.startswith(('skirt', 'cape', 'pauldron', 'chain', 'star', 'hair')) or '_twist_' in n or '_half_' in n or n in ('root', 'Sword_R')]
FNG = ('thumb', 'index', 'middle', 'ring', 'pinky')
def heat(name, ok):
    st = {b.name: b.use_deform for b in ad.bones}
    for b in ad.bones: b.use_deform = b.name not in aux and ok(b.name)
    o = D[name]; t = o.copy(); t.data = o.data.copy(); rc.objects.link(t); t.vertex_groups.clear()
    small = [i for k in islands(t.data) if len(k) < 20 for i in k]; bm = bmesh.new(); bm.from_mesh(t.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in small], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(t.data); bm.free()
    for x in vl.objects: x.select_set(False)
    t.select_set(True); arm.select_set(True); vl.objects.active = arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    gn = {g.index: g.name for g in t.vertex_groups}; w = np.zeros((len(t.data.vertices), NB))
    for v in t.data.vertices:
        for g in v.groups: w[v.index, BI[gn[g.group]]] = g.weight
    kd = KDTree(len(w)); [kd.insert(v.co, i) for i, v in enumerate(t.data.vertices)]; kd.balance(); r = w[[kd.find(p)[1] for p in co(name)]]; print('HEAT', name, 'trong', int((r.sum(1) < 1e-4).sum()))
    D.remove(t)
    for n, v in st.items(): ad.bones[n].use_deform = v
    return r
def side(n): return n[-2:]
bP = co('body_low1'); bme = D['body_low1'].data; bN = np.array([v.normal[:] for v in bme.vertices]); X, Y, Zc = bP.T
w = heat('body_low1', lambda n: not (n.endswith('_r') and n.startswith(('hand',) + FNG)) and not n.startswith(('foot', 'ball')))
for n in BN:                                                             # khong cho chan / tay ben kia keo
    if n[-2:] in ('_l', '_r') and n.startswith(('thigh', 'calf', 'clavicle', 'upperarm', 'lowerarm')): sg = 1 if n.endswith('_l') else -1; w[:, BI[n]] *= ss(-.035, .02, X * sg)
em = w.sum(1) < 1e-3
for i in np.where(em)[0]:
    c = [n for n in BN if n not in aux and not n.startswith(('foot', 'ball', 'hand_r'))]; d = []
    for n in c: a, b = H[n], T[n]; t = np.clip((bP[i] - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d.append(np.linalg.norm(bP[i] - a - t * (b - a)))
    w[i, BI[c[int(np.argmin(d))]]] = 1
w /= w.sum(1, keepdims=True)
adj = [[] for _ in bP]
for e in bme.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
kd = KDTree(len(bP)); [kd.insert(p, i) for i, p in enumerate(bP)]; kd.balance()
for i, p in enumerate(bP): adj[i] += [j for _, j, d in kd.find_range(p, 1e-5) if j != i]                    # dinh trung vi tri (duong noi) phai cung trong so
ea = np.array([(i, j) for i, a in enumerate(adj) for j in a]); deg = np.bincount(ea[:, 0], minlength=len(bP))[:, None]
def lap(w, n, mask, lam=.5):
    for _ in range(n): m = np.zeros_like(w); np.add.at(m, ea[:, 0], w[ea[:, 1]]); w = w + lam * mask[:, None] * (m / np.maximum(deg, 1) - w)
    return w
head = (Zc > 1.79) & (np.abs(X) < .2)
w = lap(w, 4, np.where(head | (np.abs(X) > .60), 0, 1.0)); w[head] = 0; w[head, BI['head']] = 1
k = ss(1.70, 1.79, Zc) * (np.abs(X) < .2); w *= (1 - k)[:, None]; w[:, BI['head']] += k                         # ham/go: head
def legmat(P):
    r = np.zeros((len(P), NB)); z = P[:, 2]
    for s, m in (('_l', P[:, 0] > 0), ('_r', P[:, 0] <= 0)):
        th = ss(.475, .60, z); zf = np.where(z > .30, 1, ss(.10, .165, z)); t = np.where(z < .10, 1 - ss(-.05, 0, P[:, 1]), 0)
        r[m, BI['thigh' + s]] = th[m]; r[m, BI['calf' + s]] = (zf * (1 - th))[m]; r[m, BI['foot' + s]] = ((1 - zf) * (1 - t))[m]; r[m, BI['ball' + s]] = ((1 - zf) * t)[m]
    return r
leg = (Zc < .85) & (np.abs(X) < .30); k = np.where(leg, 1 - ss(.72, .85, Zc), 0)[:, None]; w = w * (1 - k) + legmat(bP) * k
def torso(P):                                                           # than cung: chi theo do cao, vung chuyen hep
    z = P[:, 2]; r = np.zeros((len(P), NB)); a, b, c = ss(1.09, 1.17, z), ss(1.205, 1.285, z), ss(1.325, 1.405, z)
    r[:, BI['pelvis']] = 1 - a; r[:, BI['spine_01']] = a * (1 - b); r[:, BI['spine_02']] = a * b * (1 - c); r[:, BI['chest']] = a * b * c; return r
def twist(w, P):
    w = w.copy()
    for s in ('_l', '_r'):
        for bone, tw, nx, f in (('upperarm', 'upperarm_twist_01', 'lowerarm', lambda t: 1 - ss(.10, .85, t)), ('lowerarm', 'lowerarm_twist_01', 'hand', lambda t: ss(.20, .92, t)), ('thigh', 'thigh_twist_01', 'calf', lambda t: 1 - ss(.10, .80, t))):
            a, c = H[bone + s], H[nx + s]; t = (P - a) @ (c - a) / ((c - a) @ (c - a)); k = f(t); q = w[:, BI[bone + s]].copy(); w[:, BI[tw + s]] += q * k; w[:, BI[bone + s]] = q * (1 - k)
    return w
def half(w):                                                             # chia vung chuyen cho xuong nua goc: cha -> nua -> con, khop khong xep
    w = w.copy()
    for s in ('_l', '_r'):
        for h, U, L in (('lowerarm_half', ('upperarm' + s, 'upperarm_twist_01' + s), ('lowerarm' + s, 'lowerarm_twist_01' + s)), ('calf_half', ('thigh' + s, 'thigh_twist_01' + s), ('calf' + s,)), ('thigh_half', ('pelvis',), ('thigh' + s, 'thigh_twist_01' + s))):
            u, l = [BI[n] for n in U], [BI[n] for n in L]; a, b = w[:, u].sum(1), w[:, l].sum(1); t = a + b; r = b / np.maximum(t, 1e-9); m = (a > 1e-4) & (b > 1e-4)
            w[m, BI[h + s]] += (t * (1 - np.abs(2 * r - 1)))[m]; w[np.ix_(m, u)] *= (t * np.maximum(0, 1 - 2 * r) / np.maximum(a, 1e-9))[m][:, None]; w[np.ix_(m, l)] *= (t * np.maximum(0, 2 * r - 1) / np.maximum(b, 1e-9))[m][:, None]
    return w
W['body_low1'] = lim(half(twist(lim(w, 3), bP)))
def subsurf(w):                                                          # vertex group -> modifier SUBSURF 1 -> trong so noi suy; kiem so dinh, vi tri
    t = bpy.data.objects.new('t_sub', BODY.data.copy()); rc.objects.link(t); gs = {j: t.vertex_groups.new(name=BN[j]) for j in np.nonzero(w.sum(0))[0]}
    for i, r in enumerate(w):
        for j in np.nonzero(r)[0]: gs[j].add([i], float(r[j]), 'REPLACE')
    m = t.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; dg = bpy.context.evaluated_depsgraph_get(); e = t.evaluated_get(dg); me = e.to_mesh(preserve_all_data_layers=True, depsgraph=dg); gn = {g.index: g.name for g in t.vertex_groups}; assert len(me.vertices) == len(FINE.vertices) == 13847 and all(tuple(a.vertices) == tuple(b.vertices) for a, b in zip(me.polygons, FINE.polygons))
    r = np.zeros((len(me.vertices), NB))
    for v in me.vertices:
        for g in v.groups: r[v.index, BI[gn[g.group]]] = g.weight
    d = np.linalg.norm(np.array([v.co[:] for v in me.vertices]) - np.array([v.co[:] for v in FINE.vertices]), axis=1); print('SUBSURF dinh', len(r), 'lech toa do max mm %.2f, giu nguyen %d' % (d.max() * 1000, (d < 5e-5).sum()), 'tong truoc chuan hoa %.4f..%.4f' % (r.sum(1).min(), r.sum(1).max())); D.remove(t); return lim(r)
W['body_low1'] = subsurf(W['body_low1']); BODY.data = FINE; bP = co('body_low1'); bme = FINE; bN = np.array([v.normal[:] for v in bme.vertices]); X, Y, Zc = bP.T
adj = [[] for _ in bP]
for e in bme.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
kd = KDTree(len(bP)); [kd.insert(p, i) for i, p in enumerate(bP)]; kd.balance()
for i, p in enumerate(bP): adj[i] += [j for _, j, d in kd.find_range(p, 1e-5) if j != i]
ea = np.array([(i, j) for i, a in enumerate(adj) for j in a]); deg = np.bincount(ea[:, 0], minlength=len(bP))[:, None]
def bvh(n): return BVHTree.FromPolygons(co(n).tolist(), [tuple(f.vertices) for f in D[n].data.polygons])
bt = bvh('body_low1'); bpoly = [tuple(f.vertices) for f in bme.polygons]
def near(tree, src, polys, P, Wm):                                       # noi suy trong so tu mat gan nhat
    r = np.zeros((len(P), NB))
    for i, p in enumerate(P): loc, _, fi, _ = tree.find_nearest(V(p)); vs = polys[fi]; r[i] = np.array(poly_3d_calc([V(src[v]) for v in vs], loc)) @ Wm[list(vs)]
    return r
skin = lambda P, w=None: near(bt, bP, bpoly, np.asarray(P), W['body_low1'] if w is None else w)
def fold(w, f):                                                          # don anh huong
    w = w.copy()
    for n in BN:
        t = f(n)
        if t != n: w[:, BI[t]] += w[:, BI[n]]; w[:, BI[n]] = 0
    return w
# ---------- cung ----------
def rigid(n, f):
    P = co(n)
    if isinstance(f, str): W[n] = one(f, len(P)); return
    r = np.zeros((len(P), NB))
    for k in islands(D[n].data): r[k, BI[f(P[k].mean(0))]] = 1        # ca manh roi theo mot xuong
    W[n] = r
LR = lambda b: (lambda c: b + ('_l' if c[0] > 0 else '_r'))
for n in ('giap_bap_chan', 'phan_V', 'giap_co_chan'): rigid(n, LR('calf'))
P = co('giap_bap_chan'); k = ss(.46, .56, P[:, 2])                         # tam ong chan vuot qua goi: phan tren khop quay nua goc nhu mieng che goi that
for s_, m in (('_l', P[:, 0] > 0), ('_r', P[:, 0] <= 0)): r = W['giap_bap_chan']; r[m, BI['calf' + s_]] = (1 - k)[m]; r[m, BI['calf_half' + s_]] = k[m]
for n in ('giap_canh_chim_ngoai', 'giap_canh_chim__trong'): rigid(n, LR('thigh'))
for n in ('than_cao_got', 'ornament_got_chan_01'): rigid(n, LR('foot'))
for n in ('giap_mui_chan1', 'orrnament_mui_chan', 'orrnament_mui_chan_L_mirror'): rigid(n, LR('ball'))
rigid('armor_dragon', lambda c: 'skirt_l_01' if c[0] > 0 else 'skirt_r_01')
for n in ('Ornament', 'vien_ngoc', 'vong_co'): rigid(n, 'chest')
rigid('vong_co.001', 'neck'); rigid('eyes', 'head'); rigid('eyelash_l', 'head'); rigid('eyelash_r', 'head')
for n in ('giap_ba_vai', 'giap_canh_chim_01', 'giap_canh_chim_03'): rigid(n, 'pauldron_r')
rigid('giap_bao_ve_khuy_tay', 'lowerarm_r')
for n in ('giap_canh_tay_01', 'giap_gang_tay', 'vong_tay_da'): rigid(n, 'lowerarm_twist_01_r')                # ong tay xoay theo co tay nhu mot khoi
for n in ('giap_mu_ban_tay_001', 'giap_mu_ban_tay_002', 'giap_mu_ban_tay_003', 'giap_mu_ban_tay_004'): rigid(n, 'hand_r')
rigid('mieng_vai_tay', 'lowerarm_twist_01_l'); rigid('day_vai_deo_tay', 'hand_l'); rigid('giap_canh_tay_02', 'upperarm_r')
for n in ('vong_tay', 'vong_tay1'): rigid(n, 'upperarm_l')
wrist = H['hand_r']; plates = []
for i, n in enumerate(FNG, 1):
    ob = 'finger_armor_0%d' % i; P = co(ob); I = sorted(islands(D[ob].data), key=lambda k: np.linalg.norm(P[k].mean(0) - wrist)); r = np.zeros((len(P), NB))
    for k, idx in enumerate(I):
        b = '%s_0%d_r' % (n, k + 1); r[idx, BI[b]] = 1; ren = {a: j for j, a in enumerate(idx)}; plates.append((b, BVHTree.FromPolygons([V(P[a]) for a in idx], [[ren[v] for v in f.vertices] for f in D[ob].data.polygons if f.vertices[0] in ren])))
    W[ob] = r
for j in range(1, 5): plates.append(('hand_r', bvh('giap_mu_ban_tay_00%d' % j)))
g = heat('hand_low', lambda n: n.endswith('_r') and n.startswith(('hand', 'lowerarm') + FNG)); g[g.sum(1) < 1e-3, BI['hand_r']] = 1; g /= g.sum(1, keepdims=True); gP = co('hand_low')
g[:, BI['lowerarm_twist_01_r']] += g[:, BI['lowerarm_r']]; g[:, BI['lowerarm_r']] = 0
for i, p in enumerate(gP):
    d, b = min(((lambda q: q[3] if q[0] else 9)(t.find_nearest(V(p))), nm) for nm, t in plates); k = 1 - float(ss(.005, .013, d)); g[i] *= 1 - k; g[i, BI[b]] += k
W['hand_low'] = lim(g)
# ---------- giap than: nguc cung theo chest, bung chia vung; da nam duoi giap di cung giap ----------
W['giap_body'] = lim(torso(co('giap_body'))); W['giap_chan'] = lim(half(legmat(co('giap_chan'))))
P = co('giap_xich'); q = skin(P); ub = bvh('giap_canh_tay_02'); d = np.array([ub.find_nearest(V(p))[3] for p in P]); k = ((1 - ss(.012, .03, d)) * ss(-.425, -.375, P[:, 0]))[:, None]; W['giap_xich'] = lim(q * (1 - k) + one('upperarm_r', len(P)) * k)
# ---------- vay: ham dung chung cho armor_dress va dress de hai lop khong cat nhau ----------
CH = ['skirt_fl', 'skirt_l', 'skirt_bl', 'skirt_b', 'skirt_br', 'skirt_r', 'skirt_fr']; C0 = np.array([0, .02])
def poly(c, n): return np.array([H['%s_0%d' % (c, k + 1)] for k in range(n)] + [T['%s_0%d' % (c, n)]])
RZ = {c: (lambda J: np.c_[np.hypot(J[:, 0], J[:, 1] - .02), J[:, 2]])(poly(c, 5)) for c in CH}
AG = {c: (lambda J: np.degrees(np.arctan2(J[:, 0], -(J[:, 1] - .02))) % 360)(poly(c, 5)) for c in CH}
def param(J, q):                                                         # tham so doan gan nhat tren duong gap khuc
    best = (9e9, 0)
    for k in range(len(J) - 1):
        d = J[k + 1] - J[k]; t = (q - J[k]) @ d / (d @ d); tc = min(1, max(0, t)); e = np.linalg.norm(q - J[k] - tc * d)
        if e < best[0] - 1e-9: best = (e, k + tc)
    return best[1]
def hat(t, m, h=.42):                                                    # trong so m xuong tu tham so t
    r = np.zeros(m); left = 1.0
    for k in range(m): s = 1.0 if k == m - 1 else 1 - float(ss(k + 1 - h, k + 1 + h, t)); r[k] = left * s; left *= 1 - s
    return r
def skirt(P):
    r = np.zeros((len(P), NB))
    for i, p in enumerate(P):
        a = math.degrees(math.atan2(p[0], -(p[1] - .02))) % 360; q = np.array([math.hypot(p[0], p[1] - .02), p[2]]); ts = {c: param(RZ[c], q) for c in CH}
        A = [(AG[c][min(4, int(ts[c]))] * (1 - ts[c] % 1) + AG[c][min(5, int(ts[c]) + 1)] * (ts[c] % 1), c) for c in CH]; A = [(A[-1][0] - 360, A[-1][1])] + A + [(A[0][0] + 360, A[0][1])]
        for (a0, c0), (a1, c1) in zip(A, A[1:]):
            if a0 <= a < a1: break
        t = float(ss(0, 1, (a - a0) / max(1e-6, a1 - a0)))
        for c, k in ((c0, 1 - t), (c1, t)): h = hat(ts[c], 5); r[i, [BI['%s_0%d' % (c, j + 1)] for j in range(5)]] += h * k
    k = ss(.96, 1.10, P[:, 2])[:, None]; return r * (1 - k) + torso(P) * k                # eo vay cong theo cung ham than voi ao nguc
# ---------- khan ----------
kax = np.array(sc['khan_ax'][:]); KJ = {c: poly(c, 5) for c in ('cape_f', 'cape', 'cape_b')}; KJ['cape'] = poly('cape', 5)
def cape(P):
    r = np.zeros((len(P), NB))
    for i, p in enumerate(P):
        u = p[:2] @ kax; U = [np.interp(p[2], KJ[c][::-1, 2], KJ[c][::-1, :2] @ kax) for c in ('cape_f', 'cape', 'cape_b')]
        U[1] = min(max(U[1], U[0] + .3 * (U[2] - U[0])), U[0] + .7 * (U[2] - U[0])); U[0], U[2] = min(U[0], U[1] - .10), max(U[2], U[1] + .10); f = 1 - float(ss(U[0], U[1], u)); b = float(ss(U[1], U[2], u))
        for c, k in (('cape_f', f), ('cape', 1 - f - b), ('cape_b', b)): h = hat(param(KJ[c][:, 2:3], p[2:3]), 5); r[i, [BI['%s_0%d' % (c, j + 1)] for j in range(5)]] += h * k
    k = ss(1.44, 1.56, P[:, 2])[:, None]; r *= 1 - k; r[:, BI['clavicle_r']] += k[:, 0]; return r
# ---------- cat dai vien (dinh goc giu chi so; dinh moi o cuoi) ----------
KEEP = {}; TRIM = {}
def trim(name, width):
    o = D[name]; key = name + '_goc'
    if key not in bpy.data.meshes: k = o.data.copy(); k.name = key; k.use_fake_user = True
    src = bpy.data.meshes[key]; o.data = src.copy(); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); ly = bm.faces.layers.int.new('src')
    for f in bm.faces: f[ly] = f.index
    bm.verts.ensure_lookup_table(); nv = len(bm.verts)
    def comps(E):
        E = set(E); r = []
        while E:
            st = [E.pop()]; g = []
            while st:
                e = st.pop(); g.append(e)
                for v in e.verts:
                    for q in v.link_edges:
                        if q in E: E.discard(q); st.append(q)
            r.append(g)
        return r
    if name in ('armor_dress', 'mieng_vai_tay'):
        E_ = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .9 and (name != 'armor_dress' or max(v.co.z for v in e.verts) < 1.17)]; E_ = [e for g in comps(E_) if sum(x.calc_length() for x in g) > (.5 if name == 'armor_dress' else .15) for e in g]
    else: best = max(comps(e for e in bm.edges if e.is_boundary), key=len); top = 1.08 if name == 'dress' else 1.50; E_ = [e for e in best if min(v.co.z for v in e.verts) < top]
    es = set(E_); on = {v for e in E_ for v in e.verts}
    def near_(v):
        S = {v}; fr = {v}
        for _ in range(3): fr = {e.other_vert(x) for x in fr for e in x.link_edges} - S; S |= fr
        return [(e.verts[0].co, e.verts[1].co) for e in {e for x in S for e in x.link_edges if e in es}]
    def dist(p, sg):
        r = 9
        for a, c in sg: d = c - a; t = max(0, min(1, (p - a).dot(d) / max(1e-12, d.length_squared))); r = min(r, (p - a - d * t).length)
        return r
    cross = [e for e in bm.edges if e not in es and e.verts[0] in on and e.verts[1] in on and e.calc_length() > 2.2 * width]
    if cross: bmesh.ops.subdivide_edges(bm, edges=cross, cuts=1, use_grid_fill=False)
    dv = {v: dist(v.co, near_(v)) for v in bm.verts}; new = []
    for e in list(bm.edges):
        a, c = e.verts; da, dc = dv[a], dv[c]
        if (da - width) * (dc - width) < 0 and min(abs(da - width), abs(dc - width)) > 5e-4: _, v = bmesh.utils.edge_split(e, a, (width - da) / (dc - da)); dv[v] = width; new.append(v)
    ns = set(new) | {v for v in bm.verts if abs(dv.get(v, 9) - width) <= 5e-4}
    for f in list(bm.faces):
        q = [v for v in f.verts if v in ns]
        if len(q) == 2 and not any(set(e.verts) == set(q) for e in f.edges): bmesh.utils.face_split(f, q[0], q[1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); bm.faces.index_update(); bm.faces.ensure_lookup_table()
    TRIM[name] = {f.index for f in bm.faces if max(dv.get(v, 9) for v in f.verts) <= width + 6e-4}; fs = [f[ly] for f in bm.faces]; bm.to_mesh(o.data); bm.free(); me = o.data
    dmax = max((me.vertices[i].co - src.vertices[i].co).length for i in range(nv)); cn = [c.vector.copy() for c in src.corner_normals]; su = src.uv_layers[0].data; N = []; du = 0; mu = me.uv_layers[0].data
    for f, s in zip(me.polygons, fs):                                    # phap tuyen + UV goc noi suy lai tu mat goc: hinh va bong giu nguyen
        sf = src.polygons[s]; pts = [src.vertices[v].co for v in sf.vertices]
        for l in f.loop_indices:
            k = poly_3d_calc(pts, me.vertices[me.loops[l].vertex_index].co); n = sum((cn[a] * x for a, x in zip(sf.loop_indices, k)), V()); N.append(n.normalized()); uv = sum((V(su[a].uv) * x for a, x in zip(sf.loop_indices, k)), V((0, 0))); du = max(du, (uv - V(mu[l].uv)).length)
    KEEP[name] = N; print('VIEN', name, 'dinh goc', nv, '->', len(me.vertices), 'lech dinh goc %.1e' % dmax, 'lech UV max %.1e' % du, 'mat vien', len(TRIM[name]))
for n, wd in (('armor_dress', .010), ('dress', .011), ('mieng_vai_tay', .0045)): trim(n, wd)
W['mieng_vai_tay'] = one('lowerarm_twist_01_l', len(D['mieng_vai_tay'].data.vertices))
W['dress'] = lim(skirt(co('dress'))); W['armor_dress'] = lim(skirt(co('armor_dress'))); W['khan'] = lim(cape(co('khan')))
# khan v2: ham cape() chi phu thuoc vi tri nen hai lop gap canh nhau luon cung trong so; doi chieu voi cach noi suy tu mat gan nhat cua khan cu
kcm = bpy.data.meshes['khan_cu']; kcP = np.array([v.co[:] for v in kcm.vertices]); kcF = [tuple(p.vertices) for p in kcm.polygons]; kcW = lim(cape(kcP)); kP = co('khan'); kT = near(BVHTree.FromPolygons(kcP.tolist(), kcF), kcP, kcF, kP, kcW); kE = np.array([e.vertices[:] for e in D['khan'].data.edges]); kL = np.linalg.norm(kP[kE[:, 0]] - kP[kE[:, 1]], axis=1)
for nm, x in (('ham vi tri', W['khan']), ('noi suy be mat', kT)): j = np.abs(x[kE[:, 0]] - x[kE[:, 1]]).sum(1) / 2; print('KHAN chenh trong so giua dinh noi nhau', nm, 'max %.3f p99 %.3f' % (j.max(), np.percentile(j, 99)), 'canh >0.2:', int((j > .2).sum()), '/', len(j))
j = np.abs(W['khan'] - kT).sum(1) / 2; print('KHAN lech hai cach max %.3f tb %.4f' % (j.max(), j.mean()))
# ---------- da duoi giap di cung lop ngay tren no (chay tren luoi min) ----------
cover = np.zeros(len(bP), bool); W0 = W['body_low1'].copy(); wb = W0.copy()                       # W0: da chua theo giap, dung cho xich de mat xich khong tach roi
for n, ok, rc_ in (('giap_canh_tay_01', X < -.36, .05), ('giap_gang_tay', X < -.36, .05), ('giap_ba_vai', (X < -.045) & (X > -.20) & (Zc > 1.55), .06), ('giap_canh_tay_02', X < -.15, .05), ('giap_body', np.abs(X) < .24, .06), ('vong_co.001', np.abs(X) < .24, .06), ('giap_xich', X > -.52, .05), ('armor_dress', (Zc > .89) & (np.abs(X) < .26), .075), ('dress', (Zc > .90) & (Y > .02) & (np.abs(X) < .26), .075)):
    t = bvh(n); pl = [tuple(f.vertices) for f in D[n].data.polygons]; sP = co(n); c = 0
    for i in np.where(ok & (Zc < 1.79))[0]:
        if n in ('armor_dress', 'dress') and cover[i]: continue
        h = t.ray_cast(V(bP[i]) - V(bN[i]) * .012, V(bN[i]), rc_)
        if h[0] is not None:
            if n in ('armor_dress', 'dress'): k = float(ss(.89, .97, Zc[i])); wb[i] = wb[i] * (1 - k) + torso(bP[i:i + 1])[0] * k; cover[i] = Zc[i] > .96; c += 1; continue     # mong bam hong, khong day qua vay cong
            vs = pl[h[2]]; wb[i] = np.array(poly_3d_calc([V(sP[v]) for v in vs], h[0])) @ W[n][list(vs)]; cover[i] = True; c += 1
    print('DA duoi', n, c)
dist = np.full(len(bP), 99); dist[cover] = 0; fr = list(np.where(cover)[0])                                       # lan 6 vong ra ngoai mep giap cho muot
for r in range(1, 7):
    nx = []
    for i in fr:
        for j in adj[i]:
            if dist[j] == 99: dist[j] = r; nx.append(j)
    fr = nx
# da dinh vai phai (giua co va giap vai) di cung chest nhu giap than: khong phong len khi lay da, khong trum len mep giap vai
pv = bvh('giap_ba_vai'); dv_ = np.full(len(bP), 9.); I_ = np.where((X < -.055) & (X > -.20) & (Zc > 1.57) & (Zc < 1.72))[0]; dv_[I_] = [pv.find_nearest(V(p))[3] for p in bP[I_]]
kv = (1 - ss(.018, .050, dv_)) * ss(.058, .085, -X) * (1 - ss(.115, .145, -X)); gb = bvh('giap_body'); tight = np.zeros(len(bP), bool)
for i in np.where(cover & (np.abs(X) < .2) & (Zc > 1.1))[0]: h = gb.ray_cast(V(bP[i]) + V(bN[i]) * .0002, V(bN[i]), .009); tight[i] = h[0] is not None       # nam sat ngay duoi giap nguc: giu dung trong so giap
kt = np.where(tight & (X < -.05), 1.0, 0.0); wb = wb * (1 - kt)[:, None] + torso(bP) * kt[:, None]      # duoi ca hai lop: theo giap nguc, khong theo ao xich
kv = np.where(tight, 0, kv); wb = wb * (1 - kv)[:, None]; wb[:, BI['chest']] += kv
hold = np.where(tight, .22, np.where(kv > .6, .35, 1.0)); wb = lap(wb, 5, np.where(dist < 7, hold, 0)); wb = lap(wb, 12, np.where((dist > 0) & (dist < 7), hold, 0)); W['body_low1'] = lim(wb); j = np.abs(W['body_low1'][ea[:, 0]] - W['body_low1'][ea[:, 1]]).sum(1) / 2; print('DA chenh trong so giua dinh noi nhau max %.3f p99 %.3f' % (j.max(), np.percentile(j, 99)))
# ao xich mong (cach da 1-3 mm): lay lai trong so tu da CUOI CUNG de hai lop khong truot len nhau
P = co('giap_xich'); q = skin(P); d = np.array([ub.find_nearest(V(p))[3] for p in P]); k = ((1 - ss(.012, .03, d)) * ss(-.425, -.375, P[:, 0]))[:, None]; W['giap_xich'] = lim(q * (1 - k) + one('upperarm_r', len(P)) * k)
jm = np.argsort(-j)[:5]; print('DA cho nhay nhat', [(round(float(j[i]), 2), bP[ea[i, 0]].round(3).tolist()) for i in jm])
# ---------- xich: moi mat xich mot bo trong so ----------
def links(n):
    C = co(n); I = islands(D[n].data); c = np.array([C[k].mean(0) for k in I]); d = np.linalg.norm(c[:, None] - c[None], axis=2); np.fill_diagonal(d, 9); st = np.median(d.min(1)); path = [int(np.argmax([np.sort(r)[1] / st for r in d]))]; left = set(range(len(c))) - set(path)
    while left: j = min(left, key=lambda j: d[path[-1], j]); path.append(j); left.discard(j)
    return I, c, path
def per(n, c, I, wl): r = np.zeros((len(D[n].data.vertices), NB)); [r.__setitem__(k, wl[i]) for i, k in enumerate(I)]; W[n] = r
up = lambda n: n.replace('upperarm_twist_01', 'clavicle').replace('upperarm', 'clavicle') if n.startswith('upperarm') else n
for n in ('chains_5_low', 'chains_6_low', 'chains_tay_1_low', 'chains_tay_2_low', 'chains_tay_3_low', 'chains_4_low'):
    I, c, path = links(n); wl = skin(c, W0); wl = wl if 'tay' in n else fold(wl, up)
    if 'tay' not in n: k = ss(.058, .085, -c[:, 0]) * (1 - ss(.115, .145, -c[:, 0])) * ss(1.57, 1.60, c[:, 2]); wl = wl * (1 - k)[:, None]; wl[:, BI['chest']] += k      # vat qua dinh vai phai: cung chest nhu da va giap ben duoi
    if n == 'chains_5_low':
        k = (ss(1.64, 1.50, c[:, 2]) if False else 1 - ss(1.50, 1.64, c[:, 2])) * (c[:, 1] > .03); wl = wl * (1 - k[:, None]); wl[:, BI['chain_back_m_01']] += k
    if n == 'chains_4_low':
        lo = path.index(int(np.argmin(c[:, 2])))
        for a, i in enumerate(path):
            if c[i, 1] < .03 and c[i, 2] > 1.6: continue
            s = ('l' if c[path[0], 0] > 0 else 'r') if a <= lo else ('r' if c[path[0], 0] > 0 else 'l'); J = poly('chain_back_' + s, 5); t = param(J, c[i]); k = 1 - float(ss(1.60, 1.665, c[i, 2])); r = np.zeros(NB); r[[BI['chain_back_%s_0%d' % (s, j + 1)] for j in range(5)]] = hat(t, 5, .3); wl[i] = wl[i] * (1 - k) + r * k
    per(n, c, I, lim(wl))
at = bvh('armor_dress'); aP = co('armor_dress'); apl = [tuple(f.vertices) for f in D['armor_dress'].data.polygons]; dressw = lambda P: near(at, aP, apl, np.asarray(P), W['armor_dress'])
for n, b in (('chains_dress_1_low', 'chain_front_c_01'), ('chains_dress_4_low', 'chain_front_l_01'), ('chain_dress_3_low', 'chain_front_r_01'), ('chains_dress_2_low', 'chain_front_r2_01')):
    I, c, path = links(n); wl = lim(dressw(c), 3); s = np.zeros(len(c)); s[path] = np.linspace(0, 1, len(path)); k = np.clip(5 * s * (1 - s), 0, 1)[:, None]; wl = wl * (1 - k); wl[:, BI[b]] += k[:, 0]; per(n, c, I, lim(wl))
I, c, path = links('chains_dress_5_low'); J = poly('chain_side_l', 3); wl = np.zeros((len(c), NB))
for i in range(len(c)): wl[i, [BI['chain_side_l_0%d' % (j + 1)] for j in range(3)]] = hat(param(J, c[i]), 3, .3)
per('chains_dress_5_low', c, I, lim(wl))
for n, b in (('star', 'star_c_01'), ('star1', 'star_l_01'), ('star2', 'star_r_01'), ('moc_khoa_1', 'chain_front_c_01'), ('moc_khoa_3', 'chain_front_l_01'), ('moc_khoa_4', 'chain_front_r_01'), ('moc_khoa_2', 'chain_cross_01'), ('Sphere_003', 'chain_cross_01')): W[n] = one(b, len(D[n].data.vertices))
assert set(W) == set(PN), set(PN) ^ set(W)
# ---------- gop ----------
SLOT = {'armor_upper1': 'ArmorUpper', 'blinn35': 'ArmorUpper', 'blinn29': 'ArmorLower', 'blinn34': 'Cloth', 'blinn31': 'PK', 'head': 'Head', 'body1': 'Body', 'eyes1': 'Eye'}; ORDER = ['ArmorUpper', 'ArmorLower', 'Cloth', 'PK', 'Head', 'Body', 'Eye']
COL = {'ArmorUpper': (.10, .11, .16), 'ArmorLower': (.13, .14, .22), 'Cloth': (.27, .43, .68), 'PK': (.22, .23, .27), 'Head': (.83, .61, .51), 'Body': (.83, .61, .51), 'Eye': (.07, .14, .46)}
hidden = set(json.load(open(HID))['faces']) if os.path.exists(HID) and not os.environ.get('A09_GIU_DA') else set(); verts, faces, uvs, mi, nrm, Wall, part, fsrc = [], [], [], [], [], [], [], []
for pi, n in enumerate(PN):
    me = D[n].data; b0 = len(verts); verts += [v.co.copy() for v in me.vertices]; Wall.append(W[n]); part += [pi] * len(me.vertices); uv = me.uv_layers[0].data; N = KEEP.get(n) or [c.vector.copy() for c in me.corner_normals]; names = [SLOT[m.name.split('.')[0]] for m in me.materials]
    for f in me.polygons:
        if n == 'body_low1' and f.index in hidden: continue
        faces.append([b0 + v for v in f.vertices]); mi.append(ORDER.index(names[f.material_index])); uvs += [uv[l].uv[:] for l in f.loop_indices]; nrm += [N[l] for l in f.loop_indices]; fsrc.append((pi, f.index))
Wall = np.vstack(Wall); used = sorted({v for f in faces for v in f}); ren = {v: i for i, v in enumerate(used)}; print('DINH khong mat nao dung (bo)', len(verts) - len(used))
part = [part[v] for v in used]; Wall = Wall[used]; me = bpy.data.meshes.new('SK_NuHiepSi'); me.from_pydata([verts[v] for v in used], [], [[ren[v] for v in f] for f in faces])
for n in ORDER: m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); me.materials.append(m)
me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [True] * len(faces)); ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', [x for u in uvs for x in u]); me.update()
assert not me.validate(), 'validate sua luoi'; me.normals_split_custom_set(nrm); err = np.array([(a.vector - b).length for a, b in zip(me.corner_normals, nrm)]); lp = np.array([fsrc[p.index][0] for p in me.polygons for _ in p.loop_indices]); print('PHAP TUYEN lech max %.4f' % err.max(), 'goc >0.02:', int((err > .02).sum()), '/', len(err), {PN[i]: int(((err > .02) & (lp == i)).sum()) for i in set(lp[err > .02])}, 'dai min', min(n.length for n in nrm))
at_ = me.attributes.new('part', 'INT', 'POINT'); at_.data.foreach_set('value', part); sc['part_names'] = PN
sk = bpy.data.objects.new('SK_NuHiepSi', me); rc.objects.link(sk); sk.parent = arm; md = sk.modifiers.new('Armature', 'ARMATURE'); md.object = arm
G = {b.name: sk.vertex_groups.new(name=b.name) for b in ad.bones if b.use_deform}
for i, r in enumerate(Wall):
    for j in np.nonzero(r)[0]: G[BN[j]].add([i], float(r[j]), 'REPLACE')
# ---------- dai vien -> json: chi so mat trong SK + da giac UV ----------
os.makedirs(EXP, exist_ok=True); gt = {'ghi_chu': 'mat = chi so polygon trong SK_NuHiepSi (thu tu FBX); uv = da giac UV (goc duoi trai, V len tren) de to mask vang; KHAN KHONG CON trong danh sach: khan da thay bang khan_v2, chi so mat khan trong ban truoc la theo luoi cu', 'mesh': {}}; k = 0; loops = me.loops
for fi, (pi, f) in enumerate(fsrc):
    n = PN[pi]
    if f in TRIM.get(n, ()): g = gt['mesh'].setdefault(n, {'slot': ORDER[mi[fi]], 'mat': [], 'uv': []}); g['mat'].append(fi); g['uv'].append([[round(x, 6) for x in ul.data[l].uv] for l in me.polygons[fi].loop_indices])
json.dump(gt, open(EXP + 'gold_trim_faces.json', 'w', encoding='utf8'), ensure_ascii=False)
os.makedirs(REP, exist_ok=True)
with open(REP + 'weights.csv', 'w', newline='', encoding='utf8') as f:
    c = csv.writer(f); c.writerow(['mesh', 'dinh', 'max_anh_huong', 'tong_min', 'tong_max', 'xuong'])
    for n in PN: x = W[n]; c.writerow([n, len(x), int((x > 0).sum(1).max()), round(float(x.sum(1).min()), 4), round(float(x.sum(1).max()), 4), ' '.join(BN[j] for j in np.nonzero(x.sum(0))[0])])
cnt = (Wall > 0).sum(1); tot = Wall.sum(1); un = [b.name for b in ad.bones if b.use_deform and Wall[:, BI[b.name]].max() == 0]
print('CHECK dinh', len(me.vertices), 'tris', sum(len(f.vertices) - 2 for f in me.polygons), 'xuong', NB, 'max', cnt.max(), 'trong', int((cnt == 0).sum()), 'tong %.5f..%.5f' % (tot.min(), tot.max()), 'da bo', len(hidden), 'xuong khong co dinh', un)
print('SLOT', {n: sum(len(f.vertices) - 2 for f in me.polygons if f.material_index == i) for i, n in enumerate(ORDER)})
pc.hide_viewport = True; pc.hide_render = True; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
