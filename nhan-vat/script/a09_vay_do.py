"""a09_vay_do.py -- do vay che hong / dui tren (A09 lan 3). Mo Knight_Rig.blend (khong luu).
-- do <ra.json> <clip.pkl|clip.fbx>...      : dinh than (hong, dui tren) nam ngoai vay theo khung, vay duoi san, toc do xoay xuong vay
-- anh <thu muc> <nhan> <clip> <khung,..> <az,..> : anh Workbench"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, os, json, math, pickle, numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
R0 = DVK+'/'; sys.path.insert(0, R0 + 'models/nhan-vat/script'); import a09_secondary as S
rig = S.Rig(bpy.data.objects['Armature'], bpy.data.objects['SK_NuHiepSi']); BI = rig.BI
CL = ['dress', 'armor_dress', 'armor_dragon']; SKB = [i for i, n in enumerate(rig.BN) if n.startswith('skirt')]
def load(p):
    if p.lower().endswith('.fbx'): D, P, _ = S.read_fbx(rig, p); return D, P
    bn, D, P, _ = pickle.load(open(p, 'rb')); assert bn == rig.BN; return D, P
FA = np.array([list(f[:3]) for f in rig.F] + [[f[0], f[2], f[3]] for f in rig.F if len(f) == 4]); PA = np.r_[rig.Fp, [p for f, p in zip(rig.F, rig.Fp) if len(f) == 4]]
kb = rig.PN.index('body_low1'); FB = FA[PA == kb]; ALL = np.arange(len(rig.co))
def normals(q, F, n): fn = np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]); o = np.zeros((n, 3)); [np.add.at(o, F[:, k], fn) for k in range(3)]; return S.nrm(o)
cu, cF = rig.sub(CL); ks = [rig.PN.index(n) for n in rig.PN if n not in ('eyes',)]
ids = rig.ids(['body_low1']); c0 = rig.co; ids = ids[(c0[ids, 2] > .60) & (c0[ids, 2] < 1.06) & (np.abs(c0[ids, 0]) < .30)]
_h = [BI[n] for n in rig.BN if n.startswith(('hand', 'lowerarm', 'upperarm', 'thumb', 'index', 'middle', 'ring', 'pinky')) or n.startswith('BI')] if False else [i for i, n in enumerate(rig.BN) if n.startswith(('hand', 'lowerarm', 'thumb', 'index', 'middle', 'ring', 'pinky'))]
ids = np.array([v for v in ids if not np.isin(rig.wi[v][rig.wv[v] > 0], _h).any()])
def hits(t, q, n, mx=.6): return np.array([t.ray_cast(V(a + b * .0005), V(b), mx)[0] is not None for a, b in zip(q, n)])
Ad = [(math.sin(math.radians(a)) * math.cos(e), -math.cos(math.radians(a)) * math.cos(e), math.sin(e)) for a in range(0, 360, 30) for e in (math.radians(4), math.radians(22))]
kst = [i for i, n in enumerate(rig.PN) if n not in CL + ['khan'] and not n.startswith(('hair', 'eye'))]; FS = FA[np.isin(PA, kst)]; Ad = np.array(Ad)
_g = {}
for i, v in enumerate(ids): _g.setdefault(tuple(np.floor(c0[v] / .018).astype(int)), i)
ids = ids[sorted(_g.values())]                                          # mot dinh moi o 18 mm: dem deu theo dien tich da
def rays(D, P, q=None):                                                  # cap (dinh, huong nhin) khong bi than, giay, giap khac che; phan con lai chi vay moi che duoc
    q = rig.skin(rig.fk(D, P), ALL) if q is None else q; n = normals(q, FB, len(q)); ta = BVHTree.FromPolygons(q.tolist(), FS.tolist()); yw = S.yaw_of(D[BI['pelvis']]); W = Ad @ yw.T; r = []
    for k, d in enumerate(W):
        for i in np.where(n[ids] @ d > .15)[0]:
            o = q[ids[i]] + n[ids[i]] * .0008 + d * .0005
            if ta.ray_cast(V(o), V(d), 3)[0] is None: r.append((i, k, V(o), V(d)))
    return q, r
def seen(q, r):                                                          # so huong (tren 24) nhin thay tung dinh
    t = BVHTree.FromPolygons(q[cu].tolist(), cF); v = np.zeros(len(ids), int)
    for i, k, o, d in r: v[i] += t.ray_cast(o, d, 3)[0] is None
    return v
_q, _r = rays(np.tile(np.eye(3), (len(rig.BN), 1, 1)), rig.H.copy()); v0 = seen(_q, _r); SET = v0 <= 1          # hong, dui tren duoc vay che kin luc dung nghi
def cover(D, P, view=False): q, r = rays(D, P); v = seen(q, r); return v >= 3, v, q      # ho = nhin thay tu 3 / 24 huong quanh nguoi tro len
gi_, gF_ = rig.sub(S.BOOT + S.FOOT); da_, daF = rig.sub(['dress', 'armor_dress'])
def catg(q): return len(BVHTree.FromPolygons(q[da_].tolist(), daF).overlap(BVHTree.FromPolygons(q[gi_].tolist(), gF_)))      # cap mat vay cat giap giay
def measure(D, P, fr=None, view=True):
    r = []
    for f in (range(len(D)) if fr is None else fr):
        o, v, q = cover(D[f], P[f]); e = o & SET; x = c0[ids][:, 0]; zc = q[cu][:, 2]
        r.append(dict(k=int(f), ho=int(e.sum()), phai=int((e & (x < 0)).sum()), trai=int((e & (x > 0)).sum()), nhin=round(float(v[SET].sum()) / 24, 1), san=round(float(zc.min() * 100), 2), duoi_san=int((zc < -.005).sum()), cat=catg(q)))
    return r
def spin(D, P):                                                          # do/khung cua tung xuong vay (goc tuyet doi va so voi hong), giat cm/khung2 dau xuong
    pv = BI['pelvis']; L = np.einsum('fji,fbjk->fbik', D[:, pv], D[:, SKB]); a = lambda X: np.degrees(np.arccos(np.clip((np.einsum('fbij,fbij->fb', X[1:], X[:-1]) - 1) / 2, -1, 1))); T = P[:, SKB] + np.einsum('fbij,bj->fbi', D[:, SKB], (rig.T - rig.H)[SKB]); j = np.linalg.norm(T[2:] - 2 * T[1:-1] + T[:-2], axis=2) * 100; return a(D[:, SKB]), a(L), j
if __name__ == '__main__' and '--' in sys.argv:
    av = sys.argv[sys.argv.index('--') + 1:]
    if av[0] == 'do':
        J = {'so_dinh_do': int(SET.sum()), 'nghi_nhin': round(float(v0[SET].sum()), 1)}
        for p in av[2:]:
            D, P = load(p); n = os.path.basename(p).split('.')[0].replace('clip_', ''); st = 1 if len(D) < 90 else 6; r = measure(D, P, range(0, len(D), st)); a, l, j = spin(D, P); J[n] = dict(khung=r, xoay_max=round(float(a.max()), 1), xoay_max_o=[int(a.max(1).argmax()), rig.BN[SKB[int(a.max(0).argmax())]]], giat_max=round(float(j.max()), 1), giat_max_o=[int(j.max(1).argmax()) + 1, rig.BN[SKB[int(j.max(0).argmax())]]])
            print('DO', n, 'ho max', max(r, key=lambda x: x['ho']), 'nhin max', max(r, key=lambda x: x['nhin']), 'san min', min(x['san'] for x in r), 'cat giay max', max((x['cat'], x['k']) for x in r), 'so khung cat', sum(x['cat'] > 0 for x in r), {k: v for k, v in J[n].items() if k != 'khung'}, flush=True)
        json.dump(J, open(av[1], 'w'), indent=0); print('TAP', J['so_dinh_do'], J['nghi_nhin'])
    if av[0] == 'anh':
        sc = bpy.context.scene; out, lab, src, fr, az = av[1:6]; tgt = av[6] if len(av) > 6 else None; D, P = load(src); os.makedirs(out, exist_ok=True)
        for o in list(bpy.data.objects): o.hide_render = True
        COL = dict(dress=(.12, .28, .75, 1), armor_dress=(.10, .12, .30, 1), armor_dragon=(.85, .85, .9, 1), khan=(.05, .15, .45, 1), body_low1=(.95, .55, .42, 1)); me = bpy.data.meshes.new('x'); me.from_pydata(c0.tolist(), [], rig.F); mats = {}
        for i, n in enumerate(rig.PN): m = bpy.data.materials.new(n); m.diffuse_color = COL.get(n, (.35, .33, .42, 1)); me.materials.append(m)
        for n_, c_ in (('ho', (.9, .05, .05, 1)), ('khongdo', (.95, .75, .5, 1))): m = bpy.data.materials.new(n_); m.diffuse_color = c_; me.materials.append(m)
        Fb = np.where(rig.Fp == kb)[0]; inS = np.zeros(len(c0), bool); inS[ids[SET]] = True; me.polygons.foreach_set('material_index', rig.Fp.astype(np.int32)); me.polygons.foreach_set('use_smooth', [True] * len(rig.F)); ob = bpy.data.objects.new('x', me); sc.collection.objects.link(ob)
        g = bpy.data.meshes.new('g'); g.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('g'); m.diffuse_color = (.5, .5, .47, 1); g.materials.append(m); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60; sh = sc.display.shading; sc.render.engine = 'BLENDER_WORKBENCH'; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = False; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 420; sc.render.resolution_percentage = 100
        for f in map(int, fr.split(',')):
            q = rig.skin(rig.fk(D[f], P[f]), ALL); me.vertices.foreach_set('co', q.ravel()); me.update(); eo = np.zeros(len(c0), bool); eo[:] = False; e_ = cover(D[f], P[f])[0] & SET; from mathutils.kdtree import KDTree; kd = KDTree(len(ids)); [kd.insert(c0[v], i) for i, v in enumerate(ids)]; kd.balance(); eo = np.array([kd.find(x)[2] < .03 and e_[kd.find(x)[1]] for x in c0]); mi = rig.Fp.copy(); k_ = len(rig.PN)
            for j in Fb: mi[j] = k_ if all(eo[v] for v in rig.F[j]) else kb
            me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update(); c = P[f, BI['pelvis']] + np.array([0, 0, -.12]); 
            for a in map(float, az.split(',')):
                t = math.radians(a); d = np.array([math.sin(t) * .98, -math.cos(t) * .98, .2]); cam.location = V(c + d * 2.6); cam.rotation_euler = V(-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{out}/{lab}_{f:02d}_{int(a):+04d}.png'; bpy.ops.render.render(write_still=True)
        print('ANH xong')
