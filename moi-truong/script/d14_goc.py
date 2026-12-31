# -*- coding: utf-8 -*-
"""D14: lưới gốc của nhân vật. DVK_TAM=<tạm> blender -b --factory-startup --python-exit-code 1 -P d14_goc.py -- <bộ> [xem]
xem: chỉ dựng và lưu <TAM>/<bộ>_xem.blend để nhìn khối, không trải UV, không xuất."""
import os, sys, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A_ = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.argv = sys.argv[:1]+['--', 'khong_co']
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import d14_bo as B, d06_nguoi as D
from d00_lib import Luoi, hop8, L
PX = 2048; sc = bpy.context.scene
# ------------------------------------------------------------ lưới tứ giác (tam giác: đỉnh cuối lặp lại)
def tam(F): T = np.stack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]], 1).reshape(-1, 3); return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
def gon(V, F, *k): dg, G = np.unique(F, return_inverse=True); return (V[dg], G.reshape(-1, 4), *[a[dg] for a in k])
def canh(F):
    """cạnh duy nhất, cạnh của từng mặt, số mặt kề"""
    E = np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2); E.sort(1); ok = E[:, 0] != E[:, 1]; k, inv, so = np.unique(E, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); return k, inv.reshape(-1, 4), so, k[:, 0] != k[:, 1]
def chia(V, F):
    """chia bốn, giữ nguyên thứ tự đỉnh cũ ở đầu; trả thêm ma trận gốc (4 đỉnh, 4 trọng số)"""
    n = len(V); E, fe, so, ok = canh(F); m = V[E].mean(1); c = V[F].mean(1); a = n+fe; k = n+len(E)+np.arange(len(F)); G = np.concatenate([np.stack([F[:, i], a[:, i], k, a[:, i-1]], 1) for i in range(4)]); goc = np.r_[np.repeat(np.arange(n)[:, None], 4, 1), np.c_[E, E], F]; return np.r_[V, m, c], G, goc, np.tile(np.arange(len(F)), 4)
def ke_(F): E, _, so, ok = canh(F); return E[ok], so[ok]
def muot(V, F, lan=1, k=.5, giu=None):
    E, _ = ke_(F); d = np.bincount(E.ravel(), minlength=len(V)).clip(1)[:, None]
    for _ in range(lan): S = np.stack([np.bincount(E[:, 0], V[E[:, 1], c], len(V))+np.bincount(E[:, 1], V[E[:, 0], c], len(V)) for c in range(3)], 1)/d; W = V+(S-V)*k; V = W if giu is None else np.where(giu[:, None], V, W)
    return V
def phap(V, F): return D.phap(V, tam(F))
def bv(V, F): return BVHTree.FromPolygons([tuple(p) for p in V], [tuple(t) for t in tam(F)])
def luoi_(f, nu, nv, kin=False):
    P = np.array([f(i/nu, j/nv) for j in range(nv+1) for i in range(nu if kin else nu+1)], float); N = nu if kin else nu+1; I = np.arange(nu); J = np.arange(nv)[:, None]; a = J*N+I; b = J*N+(I+1) % N; return P, np.stack([a, b, b+N, a+N], -1).reshape(-1, 4)
def ob_(ten, V, F):
    me = bpy.data.meshes.new(ten); me.from_pydata(V.tolist(), [], [tuple(dict.fromkeys(f)) for f in F.tolist()]); o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o); return o
def don(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]
# ------------------------------------------------------------ vải
def vai(V, F, ghim, can, khung=45, co=-.05, nang=.3, uon=.4, cang=15., ho=.005, keo=5., nghi=None, dong=None):
    """mô phỏng vải; ghim 0..1; can: [(V, F, hở)] vật cản đứng yên; dong(t) -> (V vải, [V vật cản]) với t 0..1: vật cản và chỗ ghim chuyển động"""
    o = ob_('vai', V, F); g = o.vertex_groups.new(name='g'); [g.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(ghim) if w > .001]; cs = []; BUOC = 8
    def khoa_(ob, ds):
        ob.shape_key_add(name='goc')
        for i, P in enumerate(ds):
            k = ob.shape_key_add(name='k%d' % i); k.data.foreach_set('co', P.astype('f').ravel()); T0 = 1+i*khung_d/(len(ds)-1)
            for f, v in ((T0-khung_d/(len(ds)-1), 0.), (T0, 1.), (T0+khung_d/(len(ds)-1), 0. if i < len(ds)-1 else 1.)): k.value = v; k.keyframe_insert('value', frame=f)
        ac = ob.data.shape_keys.animation_data.action
        try: fs = ac.fcurves
        except AttributeError: fs = [c for l in ac.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
        for c in fs:
            for q in c.keyframe_points: q.interpolation = 'LINEAR'
    khung_d = 30; ds = [dong(i/BUOC) for i in range(BUOC+1)] if dong else None; tong = khung+(khung_d if dong else 0)
    if dong: khoa_(o, [d[0] for d in ds])
    m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 8; s.mass = nang; s.tension_stiffness = s.compression_stiffness = cang; s.shear_stiffness = cang*.4; s.bending_stiffness = uon; s.tension_damping = s.compression_damping = keo; s.air_damping = 2; s.vertex_group_mass = 'g'; s.pin_stiffness = 1; s.shrink_min = co; c = m.collision_settings; c.collision_quality = 4; c.distance_min = .003; c.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = tong; s.use_dynamic_mesh = False
    if nghi is not None: k = o.shape_key_add(name='nghi'); k.data.foreach_set('co', nghi.astype('f').ravel()); k.value = 0; s.rest_shape_key = k
    for i, (Vc, Fc, h) in enumerate(can):
        q = ob_('can%d' % i, Vc, Fc); q.modifiers.new('k', 'COLLISION'); q.collision.thickness_outer = h; q.collision.thickness_inner = .02; q.collision.cloth_friction = 12; cs.append(q)
        if dong and ds[0][1][i] is not None: khoa_(q, [d[1][i] for d in ds]); q.modifiers.move(0, 0)
    sc.frame_start, sc.frame_end = 1, tong
    for f in range(1, tong+1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.empty(len(V)*3); e.vertices.foreach_get('co', P); P = P.reshape(-1, 3); [bpy.data.objects.remove(q) for q in [o]+cs]; return P
def day_ra(V, bvh, ho):
    """đẩy điểm nằm trong vật cản ra ngoài"""
    V = V.copy()
    for i, p in enumerate(V):
        q, n, _, d = bvh.find_nearest(Vector(p), .08)
        if q is not None and (Vector(p)-q)@n < ho: V[i] = q+n*ho
    return V
# ------------------------------------------------------------ phần
class Phan:
    """một phần của lưới gốc. V, F thấp; dao: đảo UV từng mặt; ids, w: gắn vào đỉnh nền; W: trọng số xương (đè w); cao: (V, F) nhiều tam giác"""
    def __init__(s, ten, vl, V, F, dao=None, ids=None, w=None, W=None, guong=False, he=1., nhuom=False, huong=None, uv=None, tron=60., cao=None, mep=None, duong=None, mh=None, bo=False, dinh=()):
        n = len(V); s.ten, s.vl, s.V, s.F = ten, vl, np.asarray(V, float), np.asarray(F, int); s.dao = np.zeros(len(F), int) if dao is None else np.asarray(dao); s.ids = ids; s.w = w; s.W = W; s.guong, s.nhuom, s.huong, s.uv, s.tron, s.cao, s.mep, s.duong, s.mh, s.bo, s.dinh = guong, nhuom, huong, uv, tron, cao, mep, duong, mh, bo, list(dinh); s.he = np.broadcast_to(np.asarray(he, float), len(F)).copy(); s.gc = None; s.nghi = None; s.tap = None
class Goc:
    def __init__(s, N, bo):
        s.N, s.bo, s.ds = N, bo, []; s.x = D.Xac(N, 'goc'); s.V = N['V']; nh = N['nh']; Q = {f for f, _ in N['F']}; s.uv = {}; [s.uv.setdefault(f, u) for f, u in N['F']]; s.dom = s.x.dom; s.mat = {k: np.array([f if len(f) == 4 else (*f, f[-1]) for f, _ in N['F'] if all(v in g for v in f)]) for k, g in nh.items() if k in ('body', 'helper-tights', 'helper-skirt', 'helper-l-eye', 'helper-r-eye', 'helper-hair')}
        a = s.V[sorted(nh['helper-r-eye'] | nh['helper-l-eye'])]; s.mz = a[:, 2].mean(); nv = len(s.V); kk = KDTree(nv); [kk.insert(p, i) for i, p in enumerate(s.V)]; kk.balance(); s.doi = np.array([kk.find((-p[0], p[1], p[2]))[1] for p in s.V]); s.nhan = []; s.kd = {k: s._kd(sorted(nh[k])) for k in ('body', 'helper-tights', 'helper-skirt')}; s.tuong = None; s.mp = vai
    def _kd(s, ix): k = KDTree(len(ix)); [k.insert(s.V[i], i) for i in ix]; k.balance(); return k
    def lay(s, nhom, chon, ngoai=0.):
        F = s.mat[nhom]; ok = np.array([chon(i) for i in range(len(s.V))]) if callable(chon) else chon; F = F[ok[F].all(1)]; ix, G = np.unique(F, return_inverse=True); G = G.reshape(-1, 4); V = s.V[ix]; n = phap(V, G); c = ngoai(V, s.dom[ix]) if callable(ngoai) else ngoai; return V+n*np.reshape(c, (-1, 1)), G, ix, n
    def gan(s, V, k='helper-tights', so=3):
        """gắn điểm tự do vào các đỉnh nền gần nhất"""
        r = [s.kd[k].find_n(p, so) for p in V]; I = np.array([[q[1] for q in a]+[a[0][1]]*(4-so) for a in r]); d = np.array([[q[2] for q in a]+[1e9]*(4-so) for a in r]); w = 1/(d+.002)**2; w[d > 1e8] = 0; return I, w/w.sum(1, keepdims=True)
    def xg(s, ten, n): return np.tile(s.x.xuong(ten), (n, 1))
    def them(s, p): s.ds.append(p); return p
P4 = lambda ix: (np.repeat(np.asarray(ix)[:, None], 4, 1), np.tile([1., 0, 0, 0], (len(ix), 1)))
def hop_gan(ids, w, goc):
    """trọng số sau chia(): trung bình của tối đa 4 đỉnh gốc (đỉnh gốc gắn 1:1)"""
    return ids[goc][..., 0], np.full(goc.shape, .25)
def muot_mep(V, F, lan=12, bo=None):
    """làm trơn riêng các vòng mép hở (cổ áo, gấu, miệng ủng) để không răng cưa"""
    E, fe, so, ok = canh(F); E = E[ok & (so == 1)]; V = V.copy(); d = np.bincount(E.ravel(), minlength=len(V)); m = d == 2; m = m if bo is None else m & ~bo
    for i in range(2*lan): S = np.stack([np.bincount(E[:, 0], V[E[:, 1], c], len(V))+np.bincount(E[:, 1], V[E[:, 0], c], len(V)) for c in range(3)], 1)/np.maximum(d, 1)[:, None]; V[m] += (S-V)[m]*(.5 if i % 2 == 0 else -.51)
    return V
def tach_x(V, F): return F[(V[F].mean(1)[:, 0] > 0)]      # nửa phải, nửa kia lấy gương
def mep_duong(V, F, dao):
    """điểm dày dọc mép hở (mep) và đường may giữa các mảnh (duong)"""
    E, fe, so, ok = canh(F); f1 = np.full(len(E), -1); f1[fe.ravel()] = np.repeat(dao, 4); f0 = np.full(len(E), -1); f0[fe.ravel()[::-1]] = np.repeat(dao, 4)[::-1]; dv = lambda k: np.concatenate([V[E[k, 0]]*(1-t)+V[E[k, 1]]*t for t in np.linspace(0, 1, 5)]) if k.any() else np.zeros((0, 3)); return dv(ok & (so == 1)), dv(ok & (so > 1) & (f0 != f1))
def cach(P, Q, xa=1.):
    if not len(Q): return np.full(len(P), xa)
    k = KDTree(len(Q)); [k.insert(q, i) for i, q in enumerate(Q)]; k.balance(); return np.array([k.find(p)[2] for p in P])
def loc(F, dao, lan=2):
    """bớt răng cưa của ranh giới mảnh: theo số đông các mặt kề"""
    E, fe, so, ok = canh(F); ke = [[] for _ in E]; [ke[e].append(i) for i in range(len(F)) for e in fe[i]]
    for _ in range(lan):
        m = dao.copy()
        for i in range(len(F)):
            q = [dao[j] for e in fe[i] if ok[e] for j in ke[e] if j != i]
            if len(q) >= 3 and max(q.count(a) for a in set(q)) >= 3: m[i] = max(set(q), key=q.count)
        dao = m
    return dao
def nhan_vai(V, F, dao, sd, tho=.0006, vien=.018, xich=False):
    """chi tiết hình học của vải: gấu gập, đường may, nhăn nhỏ"""
    n = phap(V, F); mp, du = mep_duong(V, F, dao); a = cach(V, mp); b = cach(V, du); d = tho*B.fb(V, 24, sd, 3)
    if not xich: d += .0016*B.ss(vien+.003, vien-.003, a)-.0011*np.exp(-((a-vien)/.0028)**2); d += .0011*np.exp(-((b-.005)/.003)**2)-.0013*np.exp(-(b/.0022)**2)
    else: d += .0012*B.ss(.016, .010, a)
    return V+n*d[:, None], mp, du
# ------------------------------------------------------------ da, tay
def da(G, mat_=None, he_mat=2.2, guong_tay=True, xe=None):
    """đầu, cổ, bàn tay: UV gốc MakeHuman làm đảo (không đường nối trên mặt). Bỏ khoang miệng, hốc mắt."""
    N, V, dom = G.N, G.V, G.dom; F = G.mat['body']; uv = np.array([(G.uv[tuple(dict.fromkeys(f))]*2)[:4] if len(set(f)) == 4 else [*G.uv[tuple(dict.fromkeys(f))], G.uv[tuple(dict.fromkeys(f))][-1]] for f in F.tolist()]); c = uv.mean(1); x, y = c[:, 0]*1000, (1-c[:, 1])*1000; tay = (y > 795) & (x > 360) & (x < 770); dau = (x > 630) & (y < 860); co = (y < 110) & (x > 300) & (x < 460); than = ~tay & ~dau & (x < 760) & (y < 240)
    la = lambda i, k: np.array([[dom[v].startswith(k) for v in f] for f in F]).all(1); tren = V[F][..., 2].min(1); cang = np.array([[dom[v].startswith('lowerarm') for v in f] for f in F]).all(1) & (np.abs(V[F][..., 0]).min(1) > .40)
    k = dau | tay | (than & (tren > 1.44) & (np.abs(V[F][..., 0]).max(1) < .13)) | (than & cang)
    if mat_ is not None: k &= ~mat_(V[F].mean(1))
    if guong_tay: k &= ~((tay | (than & cang)) & (V[F].mean(1)[:, 0] < 0))
    if G.bo != 'NhaVua':      # bỏ mảnh thân, bàn chân lẫn vào và các mặt không bao giờ thấy (khoang miệng, trong mí, sâu lỗ mũi, cẳng tay sâu trong ống áo)
        c = V[F].mean(1); t_ = tay | (than & cang); k &= np.where(t_, (np.abs(c[:, 0]) > .415), (c[:, 2] > 1.40) & (np.abs(c[:, 0]) < .2)); b_ = bv(V, F); nn = phap(V, F)[F].mean(1); g_ = np.arange(48)+.5; ph = np.arccos(1-2*g_/48); th = math.pi*(1+5**.5)*g_; H_ = np.c_[np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)]; n0 = k.sum()
        for i in np.flatnonzero(k): o_ = Vector(c[i]+nn[i]*.0006); k[i] = sum(b_.ray_cast(o_, Vector(h), .15)[0] is None for h in H_ if h@nn[i] > .15) >= 2
        print('   bo mat khuat', n0-k.sum(), 'con', k.sum(), flush=True)
    F, uv, tay = F[k], uv[k], (tay | cang)[k]; dau = dau[k]; ix, Q = np.unique(F, return_inverse=True); Q = Q.reshape(-1, 4); W = V[ix]; ids, w = P4(ix); c = W[Q].mean(1); mat = dau & (np.abs(c[:, 0]) < .075) & (c[:, 1] < -.03); he = np.where(mat, he_mat, np.where(tay, 1.7, 1.))
    dd = np.where(TOC(x[k], y[k]) & ~tay, 1, 0); he = np.where(~tay, np.where(dd == 1, .8, he_mat), 1.7)
    for ten, m, g in (('dau', ~tay, False), ('tay', tay, guong_tay)):
        q, iv = np.unique(Q[m], return_inverse=True); iv = iv.reshape(-1, 4); G.them(Phan(ten, 'da', W[q], iv, dd[m], ids[q], w[q], guong=g, he=he[m], uv=uv[m], mh=uv[m], tron=180))
def mat(G):
    F = G.mat['helper-l-eye']; F = F if G.V[F[0, 0], 0] > 0 else G.mat['helper-r-eye']; ix, Q = np.unique(F, return_inverse=True); Q = Q.reshape(-1, 4); V = G.V[ix]; ids, w = P4(ix); c = V.mean(0); k = V[Q].mean(1)[:, 1] < c[1]+.002; Q = Q[k]; q, iv = np.unique(Q, return_inverse=True); G.them(Phan('mat', 'mat', V[q], iv.reshape(-1, 4), None, ids[q], w[q], guong=True, he=1.6, tron=180))
# ------------------------------------------------------------ áo quần
def quan_ung(G, he_q=1., he_u=1.):
    V, dom = G.V, G.dom; la = lambda *k: np.array([d.startswith(k) for d in dom]); z = V[:, 2]
    W, F, ix, n = G.lay('helper-tights', ~la('spine', 'clav', 'upper', 'lower', 'hand', 'neck', 'head') & (z > .30) & (z < (.50 if G.bo == 'NhaVua' else .86)), lambda V, d: .008-.022*B.ss(.50, .66, V[:, 2])); F = tach_x(W, F); W, F, ix = gon(W, F, ix); c = W[F].mean(1); nn = phap(W, F)[F].mean(1); d = loc(F, (nn[:, 0]*np.where(c[:, 0] > .07, 1, .2)+.35*nn[:, 1] > 0).astype(int)); ong_(G, 'quan', 'vai', W, F, ix, d, he_q, 21, lambda V, a: .0045*np.maximum(0, B.vn(V*[1, 1, 1], (7, 7, 26), 5))*B.ss(.25, .5, V[:, 2])+.004*np.maximum(0, B.vn(V, (9, 9, 34), 9))*np.exp(-((V[:, 2]-.50)/.08)**2))
    W, F, ix, n = G.lay('helper-tights', la('calf', 'foot', 'ball') & (z < .40), lambda V, d: .013+.010*B.ss(.33, .37, V[:, 2])); W = muot_mep(W, F); F = tach_x(W, F); W, F, ix = gon(W, F, ix); c = W[F].mean(1); nn = phap(W, F)[F].mean(1); x0 = c[(c[:, 2] > .2)][:, 0].mean(); d = np.where(nn[:, 2] < -.6, 2, (nn[:, 0]+.0*nn[:, 1] > 0).astype(int)); d = loc(F, d)
    ong_(G, 'ung', 'da_thuoc', W, F, ix, d, he_u, 33, lambda V, a: .004*np.maximum(0, B.vn(V, (8, 8, 40), 15))*np.exp(-((V[:, 2]-.13)/.05)**2)+.0025*B.fb(V, (10, 10, 22), 16, 2)-.004*np.exp(-((V[:, 2]-.022)/.004)**2)+.004*B.ss(.022, .014, V[:, 2])-.0022*np.exp(-((V[:, 2]-.342)/.003)**2))
def ong_(G, ten, vl, W, F, ix, dao, he, sd, nep):
    """quần, ủng: nhăn bằng hàm số trên lưới chia ba lần"""
    V2, F2 = W, F; dd = dao
    gc = []
    for _ in range(3): V2, F2, g, cha = chia(V2, F2); dd = dd[cha]; gc.append(g)
    V2 = muot(V2, F2, 6); V2 = V2+phap(V2, F2)*nep(V2, 0)[:, None]; V2, mp, du = nhan_vai(V2, F2, dd, sd); ids, w = P4(ix); p = G.them(Phan(ten, vl, W, F, dao, ids, w, guong=True, he=he, cao=(V2, F2), mep=mp, duong=du, tron=180)); p.gc = gc
def ao(G, xich=False, vay=.46, he=1., muc=0, nhuom=True):
    """thân áo có tay và vạt váy, mô phỏng vải trên người đứng"""
    V, dom = G.V, G.dom; la = lambda *k: np.array([d.startswith(k) for d in dom]); z = V[:, 2]; vl = 'xich' if xich else 'ao'; ng = G.mat['helper-tights']; bd = G.mat['body']; can = [(*gon(V, ng), .010), (*gon(V, bd[(np.abs(V[bd].mean(1)[:, 0]) > .3)]), .004)]; t0 = time.time()
    W, F, ix, n = G.lay('helper-tights', ~la('hand', 'head', 'thumb', 'index', 'middle', 'ring', 'pinky') & ((z > .985) | (la('lowerarm') & (np.abs(V[:, 0]) > .3))) & ((z < 1.505) | ((G.bo != 'NhaVua') & (np.hypot(V[:, 0], V[:, 1]+.01) > .088) & (z < 1.60))) & ~((np.hypot(V[:, 0], V[:, 1]+.02) < .078) & (z > 1.44)), lambda p, d: np.array([.034+(.034*B.ss(.33, .50, abs(o[0])) if G.bo == 'NhaVua' else 0) if q.startswith('lowerarm') else .026 if q.startswith('upperarm') else .019 for o, q in zip(p, d)])); W = muot_mep(muot(W, F, 1, .3), F)
    if G.bo == 'NhaVua':
        for e, t_ in ((1, 'l'), (-1, 'r')): h_, d_, _ = N_X(G, 'lowerarm_'+t_); d_ = (d_-h_)/np.linalg.norm(d_-h_); W += d_*(.085*B.ss(.36, .54, W[:, 0]*e))[:, None]
    nn = phap(W, F)[F].mean(1); c = W[F].mean(1); tay = np.abs(c[:, 0])-(.205+.10*(1.42-c[:, 2])) > 0; d = np.where(nn[:, 1] < 0, 0, 1)+np.where(tay, np.where(c[:, 0] > 0, 2, 4), 0); d = loc(F, d, 3)
    V1, F1, g1, c1 = chia(W, F); V2, F2, _, c2 = chia(V1, F1); d1 = d[c1]; d2 = d1[c2]; mp, _ = mep_duong(V2, F2, d2); a = cach(V2, mp); co_ = (np.abs(V2[:, 0]) < .16) & (V2[:, 2] > 1.40); lung = V2[:, 2] < 1.075; gh = np.where(co_, B.ss(.035, .012, a), 0)+np.where(lung, B.ss(1.075, 1.05, V2[:, 2]), 0); gh = np.maximum(gh, .25*B.ss(.02, .005, a)*(~co_)); S = G.mp(V2, F2, gh.clip(0, 1), can, 50, -.035 if xich else -.075, .8 if xich else .3, .25 if xich else .5); print('   vai than', len(V2), round(time.time()-t0), 's', np.abs(S-V2).max().round(3), flush=True)
    _luu(G, 'than_ao', vl, S, F2, d2, [W, V1][muc], [F, F1][muc], [d, d1][muc], ix, g1 if muc else None, he, nhuom, xich, 41, V2)
    W, F, ix, n = G.lay('helper-skirt', (z > vay) & (z < 1.075), lambda p, d: .014+.05*B.ss(1.0, .5, p[:, 2])); W = muot_mep(muot(W, F, 1, .3), F); nn = phap(W, F)[F].mean(1); d = loc(F, np.where(nn[:, 1] < 0, 0, 1), 3); V1, F1, g1, c1 = chia(W, F); V2, F2, _, c2 = chia(V1, F1); d1 = d[c1]; d2 = d1[c2]; an = np.arctan2(V2[:, 0], -V2[:, 1]); k = B.ss(1.02, .72, V2[:, 2]); g_ = np.stack([np.sin(an), -np.cos(an), 0*an], 1); V2 = V2+g_*(k*(.044 if G.bo == 'NhaVua' else .026)*np.sin(an*(13 if G.bo == 'NhaVua' else 7 if xich else 9)+1.2*np.sin(an*2+.7)))[:, None]; gh = B.ss(1.0, 1.03, V2[:, 2]); V2 = V2*[1, 1, 0]+np.c_[0*V2[:, :2], np.where(V2[:, 2] < .95, .95-(.95-V2[:, 2])*(1.42 if G.bo == 'NhaVua' else 1), V2[:, 2])]; V2 = V2*np.c_[np.tile(1+(.24 if G.bo == 'NhaVua' else 0)*B.ss(.92, .35, V2[:, 2]), (2, 1)).T, np.ones(len(V2))]; V1 = V2[:len(V1)]; S = G.mp(V2, F2, gh, can, 50, -.15 if G.bo == 'NhaVua' else -.02, .8 if xich else .45 if G.bo == 'NhaVua' else .3, .25 if xich else .2 if G.bo == 'NhaVua' else .5); print('   vai vay', len(V2), round(time.time()-t0), 's', flush=True)
    _luu(G, 'vay', vl, S, F2, d2, [W, V1][1], [F, F1][1], [d, d1][1], ix, g1, he, nhuom, xich, 47, V2)
def gap_mep(V, F, dao, day, chon):
    """gập mép vải vào trong một đoạn day: cho mép có bề dày; trả thêm chỉ số đỉnh gốc"""
    E = {}; [E.setdefault((min(a, b), max(a, b)), []).append((i, a, b)) for i, f in enumerate(F.tolist()) for a, b in zip(f, f[1:]+f[:1]) if a != b]; N = phap(V, F); m = [q[0] for q in E.values() if len(q) == 1 and chon[q[0][1]] and chon[q[0][2]]]; b = sorted({v for q in m for v in q[1:]}); k = {v: len(V)+i for i, v in enumerate(b)}
    if not m: return V, F, dao, np.arange(len(V))
    return np.r_[V, V[b]-N[b]*day], np.r_[F, [(q[2], q[1], k[q[1]], k[q[2]]) for q in m]], np.r_[dao, [dao[q[0]] for q in m]], np.r_[np.arange(len(V)), b]
def noi_vien(ten, R, F, S):
    """long bào: nâng dải viền cổ, cửa tay, gấu, vạt trước lên khỏi mặt nhung"""
    ax = np.abs(R[:, 0])
    if ten == 'vay': k = np.maximum(B.ss(.212, .198, R[:, 2]-R[:, 2].min()), B.ss(.053, .043, ax)*(R[:, 1] < -.02))
    else: a = cach(R, mep_duong(R, F, np.zeros(len(F), int))[0]); k = np.maximum(B.ss(.050, .040, a)*(ax < .16)*(R[:, 2] > 1.36), B.ss(.112, .100, a)*(ax > .30)); k = np.maximum(k, B.ss(.20, .19, ax)*B.ss(1.098, 1.106, R[:, 2])*B.ss(1.302, 1.294, R[:, 2])*(R[:, 1] < -.02)*.6)
    return S+phap(S, F)*(.0045*k)[:, None]
def _luu(G, ten, vl, S, F2, d2, W, F, d, ix, g, he, nhuom, xich, sd, R=None):
    S = muot(S, F2, 1, .4); S = noi_vien(ten, R, F2, S) if G.bo == 'NhaVua' else S; L1 = muot(S, F2, 2)[:len(W)]; L1[:] = .6*L1+.4*S[:len(W)]; ids, w = P4(ix); ids, w = (ids, w) if g is None else (ids[g][..., 0], np.full(g.shape, .25)); V3, F3, _, c3 = chia(S, F2); V3 = muot(V3, F3, 2); V3, mp, du = nhan_vai(V3, F3, d2[c3], sd, xich=xich); ng = np.array(W, float)
    if G.bo == 'NhaVua': c_ = lambda V: (V[:, 2] < .9) if ten == 'vay' else (V[:, 2] > 1.15); R3 = np.array(R); R3 = np.r_[R3, R3[chia(S, F2)[2][len(S):]].mean(1)]; L1, F, d, ix_ = gap_mep(L1, F, d, .008, c_(ng)); ids, w, ng = ids[ix_], w[ix_], ng[ix_]; V3, F3, _, _ = gap_mep(V3, F3, np.zeros(len(F3), int), .008, c_(R3))
    G.them(Phan(ten, vl, L1, F, d, ids, w, he=he, nhuom=nhuom, cao=(V3, F3), mep=mp, duong=du, tron=180)).nghi = ng
N_X = lambda G, n: G.N['X'][n]
def bv_ao(G, *t): V, F, k = [], [], 0; [(V.append(p.V), F.append(p.F+sum(map(len, V[:-1])))) for p in G.ds if p.ten in t]; return bv(np.vstack(V), np.vstack(F))
def dai(G, vang='dong', duoi=True):
    """thắt lưng da có khóa, đuôi đai thả xuống vạt áo"""
    b = bv_ao(G, 'than_ao', 'vay'); P = []; n = 40
    for i in range(n): t = 2*math.pi*i/n; d = Vector((math.sin(t), -math.cos(t), 0)); q = b.ray_cast(Vector((0, -.02, 1.035))+d*.45, -d)[0]; P.append(np.array(q))
    P = np.array(P); r = (P-[0, -.02, 0])*[1, 1, 0]; k = np.linalg.norm(r, axis=1); [k.__setitem__(slice(None), np.maximum(k, (np.roll(k, 1)+np.roll(k, -1))/2)) for _ in range(6)]; u = r/np.linalg.norm(r, axis=1, keepdims=True); u[:, 2] = 0; tam_ = np.array([0, -.02, 1.035]); f = lambda i, dr, dz: tam_+u[i % n]*(k[i % n]+dr)+[0, 0, dz-.010*math.sin(2*math.pi*i/n)]; mc = [(-.004, -.027), (.0055, -.025), (.0075, 0), (.0055, .025), (-.004, .027)]; V = np.array([f(i, *m) for i in range(n+1) for m in mc]); F = np.array([(i*5+j, i*5+5+j, i*5+6+j, i*5+1+j) for i in range(n) for j in range(4)]); G.them(cung(G, 'dai', 'da_thuoc', V, F, 'spine_01', kd='helper-tights', dao=np.zeros(len(F), int), hu=(1, 0), chia_=3))
    if not duoi: return f
    y = f(0, .009, 0)[1]; v_ = bv_ao(G, 'vay'); w = []
    for j in range(8):
        z = 1.04-.036*j; q = v_.ray_cast(Vector((-.055, -.6, min(z, 1.0))), Vector((0, 1, 0)))[0]; yy = min(q[1]-.006, y) if q else y; w.append((yy, z))
    V = np.array([(-.055+s*.017*(1 if j < 7 else .35)+.004*j, w[j][0]+(.002 if s else 0)*0-.0025*(s == 0), w[j][1]) for j in range(8) for s in (-1, 0, 1)]); F = np.array([(j*3+a, j*3+3+a, j*3+4+a, j*3+1+a) for j in range(7) for a in (0, 1)]); G.them(cung(G, 'duoi_dai', 'da_thuoc', V, F, None, kd='helper-skirt', dao=np.zeros(len(F), int), chia_=3))
    t = Luoi('t'); t.ong([(s*.034, y-.004-.002*c, 1.035+c*.034) for s, c in ((-1, -1), (-1.08, 0), (-1, 1), (0, 1.12), (1, 1), (1.08, 0), (1, -1), (0, -1.12), (-1, -1))], .0052, 'x', 7); t.ong([(-.036, y-.004, 1.035), (0, y-.013, 1.036), (.034, y-.008, 1.036)], [.0042, .0042, .003], 'x', 6); G.them(luoi_cung(G, 'khoa', vang, t, 'spine_01'))
# ------------------------------------------------------------ vật cứng
def han(V, T): W, iv = np.unique(np.round(V, 6), axis=0, return_inverse=True); T = iv.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; return W, T
def cung(G, ten, vl, V, F, xuong, kd='body', dao=None, hu=None, chia_=3, he=1., nen=.0005, dinh=(), cao=None, tron=50., mm=4):
    if G.bo == 'NhaVua' and G.tuong is not None: I, w = None, None
    else: I, w = G.gan(V, kd)
    V2, F2 = np.asarray(V, float), np.asarray(F, int)
    if cao is None:
        for _ in range(chia_): V2, F2, _, _ = chia(V2, F2)
        V2 = muot(V2, F2, mm); V2 = V2+phap(V2, F2)*(nen*B.fb(V2, 60, len(ten)*7, 3)+.6*nen*np.minimum(0, B.vn(V2, 38, len(ten))))[:, None]
    else: V2, F2 = cao
    if len(dinh): V2, F2 = rivet(V2, F2, dinh)
    return Phan(ten, vl, V, F, dao, I, w, W=None if xuong is None else G.xg(xuong, len(V)), he=he, uv='smart' if dao is None else None, cao=(V2, F2), huong=hu, tron=tron)
def rivet(V, F, dinh):
    for c, n, r in dinh:
        q = Vector(n).to_track_quat('Z', 'Y').to_matrix(); a, f = luoi_(lambda u, v: np.array(c)+np.array(q@Vector((r*math.cos(v*1.57)*math.cos(6.2832*u), r*math.cos(v*1.57)*math.sin(6.2832*u), r*.6*math.sin(v*1.57)-.0003))), 12, 5, True); F = np.r_[F, f+len(V)]; V = np.r_[V, a]
    return V, F
def luoi_cung(G, ten, vl, t, xuong, **k): V, T, *_ = t.gop(); V, T = han(V, T); return cung(G, ten, vl, V, np.c_[T, T[:, 2]], xuong, **k)
def mu(G):
    """mũ sắt bốn mảnh tán đinh, vành, sống mũi; mũ trùm xích bên dưới"""
    N = G.N; Q = G.V[list(N['nh']['scalp'])]; c = (Q.min(0)+Q.max(0))/2; a, b, z0, z1 = np.ptp(Q[:, 0])/2+.024, np.ptp(Q[:, 1])/2+.024, c[2]+.004, Q[:, 2].max()+.075; h = lambda q: (1-q**1.9)**.62; f = lambda p, q, d=0.: np.array([c[0]+(a*h(q)+d)*math.sin(p), c[1]-(b*h(q)+d)*math.cos(p), z0+(z1-z0)*q])
    V, F = luoi_(lambda u, q: f(2*math.pi*u, q*.985), 28, 9, True); dao = np.array([int((i % 28)//7) for i in range(len(F))]); V2, F2 = luoi_(lambda u, q: f(2*math.pi*u, q*.985), 280, 90, True); V2 = V2+phap(V2, F2)*(.0009*B.fb(V2, 22, 3, 2)-.0045*np.maximum(0, B.vn(V2, 17, 8)-.45)-.007*np.exp(-(((V2-f(.7, .45))**2).sum(1))/.022**2)-.006*np.exp(-(((V2-f(-2.1, .3))**2).sum(1))/.018**2))[:, None]; G.them(cung(G, 'mu', 'sat', V, F, 'head', dao=dao, cao=(V2, F2), tron=180, he=1.1))
    vanh = [(-.001, -.004), (.006, -.003), (.0066, .010), (.006, .024), (-.001, .025)]; n = 28; V = np.array([f(2*math.pi*i/n, 0., d)+[0, 0, z] for i in range(n+1) for d, z in vanh]); F = np.array([(i*5+j, i*5+5+j, i*5+6+j, i*5+1+j) for i in range(n) for j in range(4)]); G.them(cung(G, 'vanh_mu', 'dong', V, F, 'head', dao=np.zeros(len(F), int), hu=(1, 0), dinh=[(f(2*math.pi*(i+.5)/24, 0, .0065)+[0, 0, .0105], (math.sin(2*math.pi*(i+.5)/24), -math.cos(2*math.pi*(i+.5)/24), 0), .0042) for i in range(24)]))
    for i in range(2):      # hai dải bắt chéo che mối ghép
        g = i*math.pi/2; R = [f(g if s <= 1 else g+math.pi, (s if s <= 1 else 2-s)*.985, .0058)+[0, 0, .004*(1-abs(s-1))] for s in np.linspace(.10, 1.90, 15)]; w = np.array([math.cos(g), math.sin(g), 0]); V = np.array([p+w*k*.011-(0 if k == 0 else .003)*np.array([0, 0, .5]) for p in R for k in (-1, 0, 1)]); F = np.array([(j*3+k, j*3+3+k, j*3+4+k, j*3+1+k)[::-1] for j in range(14) for k in (0, 1)]); F = F if (phap(V, F)[21] @ np.array([0, 0, 1.])) > 0 else F[:, ::-1]; G.them(cung(G, 'gan_mu%d' % i, 'dong', V, F, 'head', dao=np.zeros(len(F), int), hu=(0, 1), dinh=[(p+[0, 0, .0], (np.array(p)-c)/np.linalg.norm(np.array(p)-c), .0036) for p in R[1::2] if p[2] < z1-.03]))
    t = Luoi('t'); y = c[1]-b; t.vat(np.array([(x*(1.25 if z < z0-.05 else .85), yy-(.012 if z < z0-.05 else 0), z) for x in (-.0135, .0135) for yy in (y-.0125, y-.007) for z in (z0-.088, z0+.024)]), 'x', b=.0022); G.them(luoi_cung(G, 'song_mui', 'dong', t, 'head'))
def trum(G):
    """mũ trùm xích: bọc đầu, cổ, phủ vai, chừa mặt"""
    N = G.N; b = BVHTree.FromPolygons([tuple(p) for p in G.V], [tuple(t) for t in tam(G.mat['body'])]); Q = G.V[list(N['nh']['scalp'])]; c = (Q.min(0)+Q.max(0))/2; mz = G.mz; top = Q[:, 2].max(); R = []; nu, nv = 30, 17
    mo = lambda z: math.radians(66)*max(0, 1-((z-(mz-.035))/.092)**2)**.5      # nửa góc hở của mặt theo độ cao
    for j in range(nv+1):
        t = j/nv
        for i in range(nu+1):
            if t < .24: e = math.pi/2*(1-t/.24); z = c[2]+.02+(top-c[2]-.02)*math.sin(e); r = math.cos(e); g = 2*math.pi*i/nu; o = np.array([c[0]+.13*r*math.sin(g), c[1]-.14*r*math.cos(g), z]); d = Vector((c[0], c[1], c[2]))-Vector(o); q = b.ray_cast(Vector(np.array(o)-np.array(d)*2), d)[0]; p = np.array(q)+(np.array(o)-c)/np.linalg.norm(np.array(o)-c)*.016
            elif t < .78: z = c[2]+.02-(t-.24)/.54*(c[2]+.02-1.475); m = mo(z); g = m+(2*math.pi-2*m)*i/nu; d = Vector((math.sin(g), -math.cos(g), 0)); cy = np.interp(z, [1.47, 1.56, mz], [-.005, -.03, c[1]]); q = b.ray_cast(Vector((0, cy, z))+d*.35, -d)[0]; k = (np.array(q)-[0, cy, z]) if q else np.array(d)*.07; k = k if np.linalg.norm(k) > .066 else np.array(d)*.066; k = k*min(1, .135/np.linalg.norm(k)); p = np.array([0, cy, z])+k+np.array(d)*.015
            else: s = (t-.78)/.22; g = 2*math.pi*i/nu; r = .085+.050*s; o = Vector((r*1.25*math.sin(g), -.01-r*math.cos(g), 1.70)); q = b.ray_cast(o-Vector((0, 0, .16)), Vector((0, 0, -1)))[0]; p = np.array([o[0], o[1], min(1.475-.02*s, max(1.475-.075*s, (q[2] if q and q[2] < 1.52 else 1.46-.05*s)+.030-.022*s))])
            R.append(p)
    P = np.array(R).reshape(nv+1, nu+1, 3); kin = np.array([mo(np.interp(j/nv, [0, .24, .78, 1], [9, c[2]+.02, 1.475, 1.4])) == 0 for j in range(nv+1)]); P[kin, 0] = P[kin, -1] = (P[kin, 0]+P[kin, -1])/2
    for _ in range(3):      # làm mượt tai, cằm
        S = P.copy(); S[1:-1, 1:-1] = .5*P[1:-1, 1:-1]+.125*(P[:-2, 1:-1]+P[2:, 1:-1]+P[1:-1, :-2]+P[1:-1, 2:]); m = (P[1:-1, 0]+P[:-2, 0]+P[2:, 0])/3; S[1:-1, 0] = m; m = (P[1:-1, -1]+P[:-2, -1]+P[2:, -1])/3; S[1:-1, -1] = m; m = kin; S[m, 0] = S[m, -1] = (S[m, 0]+S[m, -1]+S[m, 1]+S[m, -2])/4; P = S
    V = P.reshape(-1, 3); N_ = nu+1; F = np.array([(j*N_+i, j*N_+N_+i, j*N_+N_+i+1, j*N_+i+1) for j in range(nv) for i in range(nu)]); V, T = han2(V, F); c_ = V[T].mean(1); F = T; F = F if (phap(V, F)*(V-c)).sum() > 0 else F[:, ::-1]; d = np.where(V[F].mean(1)[:, 0] > 0, 0, 1); d = loc(F, d, 1); V2, F2, dd = V, F, d
    for _ in range(3): V2, F2, _, a = chia(V2, F2); dd = dd[a]
    V2 = muot(V2, F2, 6); z = V2[:, 2]; k = B.ss(mz-.07, 1.52, z); V2 = V2+phap(V2, F2)*(k*(.006*B.vn(V2, (9, 9, 30), 3)+.004*np.abs(B.vn(V2, (14, 14, 40), 5)))+.001*B.fb(V2, 30, 4, 2))[:, None]; V2, mp, du = nhan_vai(V2, F2, dd, 51, xich=True); I, w = G.gan(V, 'body'); G.them(Phan('trum', 'xich', V, F, d, I, w, he=1.1, cao=(V2, F2), mep=mp, duong=du[:0], tron=180))
def han2(V, F): W, iv = np.unique(np.round(V, 5), axis=0, return_inverse=True); F = iv.reshape(-1)[F]; return W, F[np.array([len(set(f)) > 2 for f in F.tolist()])]
def bao(G):
    """bao bố trùm đầu, buộc ở cổ"""
    N = G.N; b = BVHTree.FromPolygons([tuple(p) for p in G.V], [tuple(t) for t in tam(G.mat['body'])]); c = N['X']['head'][0]; Q = G.V[list(N['nh']['scalp'])]; top = Q[:, 2].max()+.02; c = np.array([0, (Q[:, 1].min()+Q[:, 1].max())/2-.008, 0]); r = lambda q: .128*(max(.001, 1-(1-min(1, q/.30))**2.2)**.5)*(1 if q < .52 else 1-.44*B.ss(.52, .78, q)+.30*B.ss(.80, 1, q)); f = lambda u, q: (c[0]+r(q)*.93*math.sin(6.2832*u), c[1]*(1-B.ss(.5, .8, q))-.018*B.ss(.5, .8, q)-r(q)*1.06*math.cos(6.2832*u), top-.365*q)
    V, F = luoi_(f, 30, 15, True); F = F[:, ::-1] if (phap(V, F)[100]@(V[100]-[c[0], c[1], V[100, 2]])) < 0 else F; d = np.where(V[F].mean(1)[:, 1] < c[1], 0, 1); V1, F1, _, c1 = chia(V, F); V2, F2, _, c2 = chia(V1, F1); d2 = d[c1][c2]; q = (top-V2[:, 2])/.365; gh = np.exp(-((q-.78)/.035)**2); S = vai(V2, F2, gh, [(*gon(G.V, G.mat['body']), .005), (*gon(G.V, G.mat['helper-tights']), .012)], 45, -.05, .3, .6); V3, F3, _, c3 = chia(S, F2); V3 = muot(V3, F3, 2); V3, mp, du = nhan_vai(V3, F3, d2[c3], 61); I, w = G.gan(V, 'body'); W = G.xg('head', len(V)); k = B.ss(.62, .85, (top-V[:, 2])/.365)[:, None]; W = W*(1-k)+G.xg('neck_01', len(V))*k; G.them(Phan('bao', 'bao', muot(S, F2, 1)[:len(V)], F, d, I, w, W=W, he=1., cao=(V3, F3), mep=mp, duong=du, tron=180))
# ------------------------------------------------------------ lọn tóc, túm lông
def lon(ten, vl, so, dai_, rong, nd, ns, r, sd, xoan=.0, tua=.5, he=3.):
    """dải mẫu: mặt thấp cong nhẹ thuôn nhọn, mặt cao là bó sợi thật; lọn trên đầu dùng chung UV các dải này"""
    rg = np.random.default_rng(sd); ds = []; he_r = lambda t: np.where(t < tua, 1-.12*(t/tua), .88*(1-((t-tua)/(1-tua))**1.6)+.07)
    for k in range(so):
        t = np.linspace(0, 1, nd+1); V = np.array([(s*rong/2*he_r(np.array(q)), -.22*rong*(1-s*s), -dai_*q) for q in t for s in (-1, 0, 1)]); F = np.array([(j*3+a, j*3+3+a, j*3+4+a, j*3+1+a) for j in range(nd) for a in (0, 1)]); P, Q = [], []; m = 26; u = np.linspace(0, 1, m); nen, fn = luoi_(lambda a, b: ((a-.5)*rong*1.1*float(he_r(np.array(b))), -.22*rong*(1-(2*a-1)**2)+.0011, -dai_*b), 6, 24); P.append(nen); Q.append(fn); n0 = len(nen)
        for i in range(ns):
            x0 = rg.uniform(-1, 1)*.98; ph, bi = rg.uniform(0, 6.28, 2); am = rg.uniform(.02, .10)*(1+xoan*4); L_ = rg.uniform(.80, 1.0) if i % 3 else rg.uniform(.45, .8); q = u*L_; x = (x0*he_r(q)+am*np.sin(q*rg.uniform(3, 8)*(1+xoan)+ph)*q)*rong/2; x = np.clip(x, -rong*.54*he_r(q), rong*.54*he_r(q)); s = x/(rong/2*he_r(q)+1e-6); y = -.22*rong*(1-np.clip(s, -1, 1)**2)*1.+rg.uniform(-.0016, .0008)-.0009*np.sin(q*9+bi); C = np.stack([x, y, -dai_*q], 1); rr = r*rg.uniform(.7, 1.3)*np.interp(u, [0, .6, 1], [1, 1, .25]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.cross(T, [0, 1., 0]); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(T, a); g = np.arange(5)*2*math.pi/5; R = (C[:, None]+(a[:, None]*np.cos(g)[None, :, None]+b[:, None]*np.sin(g)[None, :, None])*rr[:, None, None]).reshape(-1, 3); f = np.array([(j*5+e, j*5+(e+1) % 5, j*5+5+(e+1) % 5, j*5+5+e) for j in range(m-1) for e in range(5)]); P.append(R); Q.append(f+n0); n0 += len(R)
        ds.append(Phan('%s_%d' % (ten, k), vl, V+[k*rong*1.6, 0, 0], F, None, he=he, uv=np.array([[(s_*rong/2*float(he_r(np.array(t[j])))+rong/2, dai_*(1-t[j])) for j, s_ in ((v//3, v % 3-1) for v in f)] for f in F]), cao=(np.vstack(P)+[k*rong*1.6, 0, 0], np.vstack(Q)), bo=True, tron=180))
    return ds
def trong(goc, n0, huong, dai_, rong, bvh, nd, sd, ho=.004, tang=.012, nang=.5, lech=.35, dung=.35, roi=0.):
    """mọc các lọn: goc (n,3), n0 pháp tuyến da, huong(p) hướng chải, dai_(p, i). Trả danh sách (tâm từng đốt, pháp tuyến ngoài, bề rộng)"""
    rg = np.random.default_rng(sd); ra = []
    for i, (p, n) in enumerate(zip(goc, n0)):
        l = dai_(p, i)*rg.uniform(.8, 1.12); b = l/nd; h = np.array(huong(p), float)+rg.normal(0, lech*.35, 3); h /= np.linalg.norm(h); d = n*dung+h*(1-dung); q = p-n*.004; C, M = [q], [n]; o = ho+tang*rg.uniform(0, 1)
        for j in range(nd):
            d = d/np.linalg.norm(d); q = q+d*b; r = bvh.find_nearest(Vector(q), .12)
            if r[0] is not None:
                m = np.array(r[1]); k = (q-np.array(r[0]))@m
                if k < o: q = q+m*(o-k); d = d-min(0, d@m)*m
                M.append(m)
            else: M.append(M[-1])
            u = roi*(j+1)/nd; d = d/np.linalg.norm(d)*(1-nang)+(h*.35*(1-u)+np.array([0, 0, -1.])*(.65+.35*u))*nang*(1+u)/(1+roi*.3); C.append(q)
        ra.append((np.array(C), np.array(M), rong*rg.uniform(.75, 1.25)))
    return ra
def dung_lon(ra, ten, so, nd, he_r, sd, hep=False):
    """-> V, F, chỉ số (dải, đỉnh dải) cho UV chung"""
    rg = np.random.default_rng(sd); V, F, K = [], [], []; k = 0
    for C, M, r in ra:
        T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; X = np.cross(T, M); X /= np.linalg.norm(X, axis=1)[:, None]+1e-9; Y = np.cross(X, T); t = np.linspace(0, 1, nd+1); w = he_r(t)*r/2; P = np.stack([C-X*w[:, None], C+Y*(r*.22), C+X*w[:, None]], 1).reshape(-1, 3); d = int(rg.integers(so)); V.append(P); F.append(np.array([(j*3+a, j*3+3+a, j*3+4+a, j*3+1+a) for j in range(nd) for a in (0, 1)])+k); K.append(np.c_[np.full(len(P), d), np.arange(len(P))]); k += len(P)
    V, F, K = np.vstack(V), np.vstack(F), np.vstack(K)
    if hep: i = np.arange(len(V)); m = i % 3 != 1; F = np.array([(c, c+3, c+5, c+2) for c in i[(i % 3 == 0) & (K[:, 1] < 3*nd)]]); q = np.cumsum(m)-1; V, F, K = V[m], q[F], K[m]
    return V, F, K
HE_R = lambda tua: (lambda t: np.where(t < tua, 1-.12*(t/tua), .88*(1-((np.maximum(t, tua)-tua)/(1-tua))**1.6)+.07))
HE_M = lambda tua: (lambda t: HE_R(tua)(t)*np.interp(t, [0, .2], [.3, 1]))      # gốc lọn cũng thuôn, không để lộ góc vuông
def rai(V, F, chon, n, sd):
    """n điểm rải đều theo diện tích trên các mặt chon"""
    T = tam(F[chon]); a = np.linalg.norm(np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), axis=1); rg = np.random.default_rng(sd); N = phap(V, F); C = []; Q = []
    # chọn điểm xa nhau: rải gấp 6 rồi loại dần
    i = rg.choice(len(T), n*6, p=a/a.sum()); u = rg.random((n*6, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1-u, u); w = np.c_[1-u.sum(1), u]; P = (V[T[i]]*w[..., None]).sum(1); M = (N[T[i]]*w[..., None]).sum(1); M /= np.linalg.norm(M, axis=1)[:, None]; r = math.sqrt(a.sum()/2/n)*.86; giu = []
    for j in range(len(P)):
        if len(giu) < n and (not giu or np.min(((P[giu]-P[j])**2).sum(1)) > r*r): giu.append(j)
    return P[giu], M[giu]
# ------------------------------------------------------------ tóc, râu trên người đứng
def vung_uv(G, f):
    """mặt của thân có tâm UV gốc (thang 1000, gốc trên trái) thỏa f(x, y)"""
    F = G.mat['body']; c = np.array([np.mean(G.uv[tuple(dict.fromkeys(q))], 0) for q in F.tolist()]); return F[f(c[:, 0]*1000, (1-c[:, 1])*1000) & (G.V[F][..., 2].min(1) > 1.40) & (np.abs(G.V[F][..., 0]).max(1) < .13)]
RIA = lambda x, y: (x > 871) & (x < 886) & (np.abs(y-516) < 44) & (np.abs(y-516) > 2)      # râu mép: ngay dưới mũi
RAU_C = lambda x, y: RAU(x, y) & ~((x < 890) & (np.abs(y-516) < 50))
RAU = lambda x, y: (x > np.where(np.abs(y-516) > 45, 884, 872)) & (x < 975) & (np.abs(y-516) < 118) & ~((x > 884) & (x < 926) & (np.abs(y-516) < 27)) & ~((x < 893) & (np.abs(y-516) < 62) & ~((x > 876) & (np.abs(y-516) > 8) & (np.abs(y-516) < 40)))
TOC = lambda x, y: (y > 180) & (y < 850) & (x > 630) & (((x < 768) & (np.abs(y-516) < 95)) | ((x < 800) & (np.abs(y-516) >= 95)) | ((np.abs(y-516) > 185) & (x < 845))) & ~((x < 760) & (y < 235))
def bv_nguoi(G, *lop):
    V = [G.V]; F = [np.vstack([G.mat['body'], G.mat['helper-tights'][G.V[G.mat['helper-tights']][..., 2].mean(1) < 1.50]])]; k = len(G.V)
    for p in G.ds:
        if p.ten in lop: V.append(p.V); F.append(p.F+k); k += len(p.V)
    return bv(np.vstack(V), np.vstack(F))
def toc_rau(G, bm, toc, rau_):
    """toc = (số lọn, dài, rộng), rau_ = (số, dài, rộng)"""
    ez = G.mz; cy = -.03; ds = []
    if toc:
        P, M = rai(G.V, vung_uv(G, TOC), np.arange(len(vung_uv(G, TOC))), toc[0], 5); o = np.argsort(P[:, 2]); P, M = P[o], M[o]
        hu = lambda p: (np.sign(p[0]+1e-6)*(.25+.9*max(0, min(1, (-p[1]-.02)/.08))), .55*max(0, min(1, (-p[1]+.02)/.08))+.15, -.8); ds += trong(P, M, hu, lambda p, i: toc[1]*(1-.35*B.ss(ez+.02, ez-.10, p[2])), toc[2], bm, 5, 7, .002, .012, .5, .4, .06)
    if rau_:
        F = vung_uv(G, RAU); P, M = rai(G.V, F, np.arange(len(F)), rau_[0], 6); o = np.argsort(P[:, 2]); P, M = P[o], M[o]; mieng = ez-.072
        ds += trong(P, M, lambda p: (np.sign(p[0]+1e-6)*(1.4 if p[2] > mieng and abs(p[0]) < .03 else -.25*(abs(p[0]) > .03)), -.25, -1), lambda p, i: rau_[1]*(.45 if p[2] > mieng else 1-.55*min(1, abs(p[0])/.06)), rau_[2], bm, 5, 8, .002, .010, .45, .45, .30)
    return ds
TUA_TOC = .5
def linh(bo):
    N = D.nguoi(tuoi=.6, co=.68, beo=.5, cao=.55, net=[('eye-left-closure', .8), ('eye-right-closure', .8), ('mouth-compression', .1)]); G = Goc(N, bo); don(); x = bo == 'LinhGiap'
    if x: trum(G); mz = G.mz; da(G, lambda c: (c[:, 2] > mz+.062) | (c[:, 1] > -.055) & (np.abs(c[:, 0]) < .2) | (c[:, 2] < 1.52) & (np.abs(c[:, 0]) < .2), 2.4)
    else: da(G, None, 2.2)
    mat(G); quan_ung(G); ao(G, x, .46, 1., 0); dai(G, 'dong')
    G.loc = {}
    if x: mu(G)
    else:
        bao(G); G.ds += lon('soi_toc', 'toc', 6, .24, .030, 5, 95, .00042, 7, .25, .5, 2.2); ds = toc_rau(G, bv_nguoi(G, 'than_ao'), (112, .20, .034), None); G.loc = {}; luu_lon(G, 'toc', ds, 8); ds = toc_rau(G, bv_nguoi(G, 'than_ao'), None, (98, .10, .0185)); luu_lon(G, 'rau', ds, 9)
    return G
def luu_lon(G, ten, ds, sd):
    V, F, K = dung_lon(ds, 'soi_toc', 6, 5, HE_M(.5), sd); I, w = G.gan(V, 'body'); t = np.tile(np.repeat(np.linspace(0, 1, 6), 3), len(ds)); a = G.x.gan(V, True); W = G.xg('head', len(V))*(1-.5*t[:, None])+a*.5*t[:, None]; G.loc[ten] = dict(V=V, F=F, K=K, ids=I, w=w, W=W)
# ------------------------------------------------------------ xem thử khối
MAU = dict(da=(.62, .42, .32), mat=(.8, .8, .75), vai=(.10, .09, .08), ao=(.42, .015, .04), xich=(.22, .23, .25), da_thuoc=(.16, .08, .04), sat=(.35, .36, .38), dong=(.55, .36, .12), vang=(.8, .5, .12), bao=(.45, .36, .22), toc=(.12, .07, .04), toc_bac=(.62, .6, .56), long=(.72, .69, .62), choang=(.16, .02, .05), kiem=(.5, .5, .52), nhung=(.28, .05, .04), ngua=(.2, .1, .05), bom=(.03, .02, .015), ngoc_do=(.35, .005, .015), ngoc_lam=(.01, .03, .30), ngoc_tim=(.14, .02, .25), ngoc_luc=(.01, .16, .05), trai=(.75, .70, .60), duoi=(.02, .015, .012))
def xem(G, cam, cao=False, ra=None, an=()):
    don(); [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; vl = {}
    def v(n):
        if n not in vl: m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*MAU.get(n, (.5, .1, .5)), 1); b.inputs['Roughness'].default_value = .55 if n in ('xich', 'sat', 'vang', 'dong') else .8; b.inputs['Metallic'].default_value = .8*(n in ('xich', 'sat', 'vang', 'dong', 'kiem')); vl[n] = m
        return vl[n]
    for p in G.ds:
        if p.bo or p.ten in an: continue
        if p.ten in ('dau_x',): continue
        V, F = p.cao if cao and p.cao else (p.V, p.F); o = ob_(p.ten, V, F); o.data.materials.append(v(p.vl)); o.data.shade_smooth()
        if p.guong and hasattr(p, 'V2'): q = ob_(p.ten+'g', p.V2, p.F[:, ::-1]); q.data.materials.append(v(p.vl)); q.data.shade_smooth()
        elif p.guong: q = bpy.data.objects.new(p.ten+'g', o.data); q.scale = (-1, 1, 1); sc.collection.objects.link(q)
    if G.bo == 'NhaVua':
        cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=B.MT+'fbx/LauDai/SM_NgaiVang.fbx')
        for o in set(bpy.data.objects)-cu:
            if o.name.startswith('UCX'): bpy.data.objects.remove(o); continue
            for i, m_ in enumerate(o.data.materials): o.data.materials[i] = v('da_thuoc' if 'DaDo' in m_.name else 'vang' if 'Vang' in m_.name else 'ngua' if 'Go' in m_.name else 'vai')
    mv = {p.ten: p.vl for p in G.ds}; tong = len(G.nhan)
    for i_, (t, V, F) in enumerate(G.nhan): o = ob_(t, V+[9.*(hasattr(G, 'con') and G.con[i_] == 'B'), 0, 0], F); o.data.materials.append(v(mv[t])); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.7)
    for t, l in getattr(G, 'loc', {}).items():
        if t in an: continue
        o = ob_(t, l['V']+[9.*(hasattr(G, 'con') and t[0] == 'B'), 0, 0], l['F']); o.data.materials.append(v(l.get('vl', 'toc'))); o.data.shade_smooth()
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.world = w; s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.2; s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = Vector((.7, .75, -.75)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.eevee.use_raytracing = False; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x = 760; sc.render.resolution_y = 1000
    for i, q in enumerate(cam): c = bpy.data.cameras.new('c'); c.clip_start = .02; c.angle = math.radians(q[6]); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = q[:3]; o.rotation_euler = (Vector(q[3:6])-Vector(q[:3])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; sc.render.filepath = '%s_%d.jpg' % (ra or B.TAM+G.bo, i); bpy.ops.render.render(write_still=True)
# ------------------------------------------------------------ nhà vua: dựng ở dáng ngồi, vải mô phỏng khi ngồi xuống
def vua():
    m_, x_, DG, K = D.vua_tho(); N = x_.N; G = Goc(N, 'NhaVua'); don(); u, v, y = L.NGAI; TAY = 3.328; TI = 1.13; xs = G.x.xg
    def dat_(t):
        g = {n: [(a, d*t) for a, d in q] for n, q in DG.items()}; T = D.dang(N, g); A = np.stack([T[n] for n in xs]); k = K.copy(); k[:3, 3] += np.array([-.12, 0, .42])*(1-t)**1.5; return A, k
    def lbs(V, W, t=1.): A, k = dat_(t); P = np.einsum('ij,jkl,il->ik', W, A, np.c_[V, np.ones(len(V))])[:, :3]; return P@k[:3, :3].T+k[:3, 3]
    Wd = lambda V, kd='helper-tights': (lambda I, w: np.einsum('ij,ijk->ik', w, G.x.Wm[I]))(*G.gan(V, kd)); hop = lambda x0, x1, y0, y1, z0, z1: (hop8(x0, x1, y0, y1, z0, z1), np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]))
    def hop_day(*a):
        V, F = hop(*a)
        for _ in range(4): V, F, _, _ = chia(V, F)
        return V, F
    tay_vin = [(*hop_day(v-.65, v+.46, s*.44-(.32 if s < 0 else 0), s*.44+(.32 if s > 0 else 0), TAY-.30, TAY), .004) for s in (-1, 1)]; ghe = (*hop_day(v-.34, v+.6, -.46, .46, 2.75, 2.945), .004); lung = (*hop_day(v+.485, v+.62, -.52, .52, 2.7, 4.6), .006); san = [(*hop_day(v-.72, v+.6, -.6, .6, 2.2, 2.452), .004), (*hop_day(v-1.7, v-.70, -1.2, 1.2, 1.9, 2.255), .004)]; Fn = np.vstack([G.mat['helper-tights'], G.mat['body'][np.abs(G.V[G.mat['body']].mean(1)[:, 0]) > .30]]); Vn, Fn, ixn = gon(G.V, Fn, np.arange(len(G.V))); Wn = G.x.Wm[ixn]
    def mp(V2, F2, gh, can, khung, co, nang, uon, W2=None, ghe_=False, ho=.012, kh=80): W2 = Wd(V2) if W2 is None else W2; lo = [] if co != -.15 else [(*hop_day(v-.47, v-.33, -.27, .29, 2.60, 2.93), .004), (*hop_day(v-.64, v-.33, -.34, .36, 2.452, 2.57), .004)]; tg = [(Vn, Fn, ho), *lo, *tay_vin, lung, *san]+([ghe] if ghe_ else []); return vai(lbs(V2, W2, 0), F2, gh, tg, kh, co, nang, uon, dong=lambda t: (lbs(V2, W2, t), [lbs(Vn, Wn, t)]+[b[0]+[.20*(1-t), 0, 0] for b in lo]+[None]*(len(tg)-1-len(lo))))
    # đồ cứng dựng ở tư thế nghỉ rồi đặt theo xương
    da(G, None, 2.4); mat(G); quan_ung(G, .3, .6); G.mp = lambda V2, *a: V2; g_ = len(G.ds); ao(G, False, .10, 1., 1, False); f = dai(G, 'vang', False); P = f(0, .0, 0); y0 = P[1]
    trong_ds = [p for p in G.ds if p.ten not in ('than_ao', 'vay')]; G.ds = []
    for p in trong_ds:
        p.nghi = np.array(p.V); cg = p.W is not None; W = p.W if cg else np.einsum('ij,ijk->ik', p.w, G.x.Wm[p.ids])
        if p.guong: V_ = p.V*[-1, 1, 1]; W_ = Wd(V_, 'body' if p.vl in ('da', 'mat') else 'helper-tights') if 0 else G.x.Wm[G.doi[p.ids[:, 0]]]; p.V2 = lbs(V_, W_)
        if p.cao:
            if cg: Wc = np.tile(p.W[0], (len(p.cao[0]), 1))
            else:
                Wc = W
                for g in p.gc: Wc = Wc[g].mean(1)
            p.cao = (lbs(p.cao[0], Wc), p.cao[1]); p.mep = p.mep if p.mep is None else np.zeros((0, 3)); p.duong = p.mep
        p.V = lbs(p.V, W); G.ds.append(p)
    G.nhan = [(a, lbs(V, G.xg('spine_01', len(V))), F) for a, V, F in G.nhan]
    G.tuong = True; G.mp = mp; ao(G, False, .10, 1., 1, False); G.f_dai = f
    # cổ lông: vòng khăn hở trước ngực; áo choàng nối dưới, thả sau lưng và hai bên
    H0 = G.x.tree
    def vong(p, q, r0=.078, r1=.30, gap=.62):
        g = gap+(2*math.pi-2*gap)*p; r = r0+(r1-r0)*q; k = (math.sin(g)*r*1.10, -math.cos(g)*r*.70-.015); h = H0.ray_cast(Vector((k[0], k[1], 1.62)), Vector((0, 0, -1)))[0]; z = h[2] if h and h[2] > 1.05 else 0; z = max(z, 1.53-.62*max(0, q-.12)**1.25) if q < .5 else (z if z > 1.53-.62*(q-.12)**1.25 else 1.53-.62*(q-.12)**1.25); return np.array((k[0], k[1]-.0, min(z, 1.54)+.034))
    V, F = luoi_(vong, 44, 9); F = F if (phap(V, F)[:, 2].mean() > 0) else F[:, ::-1]; V1, F1, _, c1 = chia(V, F); V2, F2, _, c2 = chia(V1, F1); q = np.repeat(np.linspace(0, 1, 10), 45); qq = q
    for g in (chia(V, F)[2], chia(V1, F1)[2]): qq = qq[g].mean(1)
    W2 = Wd(V2); S = mp(V2, F2, B.ss(.16, .06, qq), None, 0, .0, .7, 6., W2, False, .034); dao = np.array([min(2, int(3*(i % 44)/44)) for i in range(len(F))]); V3, F3 = muot(S, F2, 2), F2; V3 = V3+phap(V3, F3)*(.004*B.fb(V3, 14, 71, 3))[:, None]; Lg = V3[:len(V)]; mp_, du = mep_duong(V3, F3, dao[c1][c2]); G.them(Phan('co_long', 'long', Lg, F, dao, he=.8, cao=(V3, F3), mep=mp_, duong=du[:0], tron=180)); print('   co long', flush=True)
    def choang(p, q):
        g = 1.12+(2*math.pi-2.24)*p; a = vong((g-.62)/(2*math.pi-1.24), .55)-[0, 0, .018]; b = np.array((math.sin(g), -math.cos(g)*.75, 0)); s = q*(.62+.50*math.sin(math.pi*p)**.7); l = max(0, s-.16); return a+b*(min(s, .16)*.75+.16*l)+[0, 0, -(.35*min(s, .16)+l*.97)]+b*.02*math.sin(g*8+.7)*min(1, q*2)
    V, F = luoi_(choang, 36, 16); F = F if ((phap(V, F)*(V*[1, 1, 0]))[:, :2].sum() > 0) else F[:, ::-1]; V1, F1, g1, c1 = chia(V, F); V2, F2, g2, c2 = chia(V1, F1); q = np.repeat(np.linspace(0, 1, 17), 37); qq = q
    for g in (g1, g2): qq = qq[g].mean(1)
    S = mp(V2, F2, B.ss(.10, .04, qq), None, 0, -.02, .4, .8, Wd(V2), True, .026); dao = np.array([min(3, int(4*(i % 36)/36)) for i in range(len(F))]); V3, F3, _, c3 = chia(S, F2); V3 = muot(V3, F3, 2); V3, mp_, du = nhan_vai(V3, F3, dao[c1][c2][c3], 77); q1 = muot(S, F2, 1)[:len(V1)]; pq = np.array([(i/36, j/16) for j in range(17) for i in range(37)]); pq = np.r_[pq, pq[g1[len(pq):]].mean(1)]; q1, F1, dc, ix_ = gap_mep(q1, F1, dao[c1], .009, pq[:, 1] > .02); V3, F3, _, _ = gap_mep(V3, F3, np.zeros(len(F3), int), .009, np.ones(len(V3), bool)); pq = pq[ix_]; p_ = G.them(Phan('choang', 'choang', q1, F1, dc, he=.75, cao=(V3, F3), mep=mp_, duong=du, tron=180)); p_.nghi = np.c_[pq[:, 0]*1.8, 0*pq[:, 0], -pq[:, 1]*.95]; print('   ao choang', flush=True)
    # mặt đệm tay vịn: phủ lên trên, không lún
    def kep(P):
        k = (np.abs(P[:, 1]) > .43) & (P[:, 0] < v+.35) & (P[:, 0] > v-.66) & (P[:, 2] < TAY+.012) & (P[:, 2] > TAY-.30); P[k, 2] = TAY+.004+.008*np.exp(np.clip((P[k, 2]-TAY)/.05, -9, 0)); k = (P[:, 0] > v-.33) & (np.abs(P[:, 1]) < .44) & (P[:, 2] < 2.99) & (P[:, 2] > 2.80) & (P[:, 0] < v+.45); P[k, 2] = 2.99
    for p in G.ds:
        for P in [p.V]+([p.V2] if p.guong else [])+([p.cao[0]] if p.cao else []): kep(P)
    than = {p.ten: p for p in G.ds}; Vb, Fb = [], []; k = 0
    for P in (than['vay'].V, than['vay'].cao[0]): q = (P[:, 0] > v-.75) & (P[:, 2] < 2.460); P[q, 2] = 2.454+.006*np.exp(np.clip((P[q, 2]-2.46)/.05, -9, 0))      # mặt bệ ngai cao 2.45
    u_ = than['ung']      # lùi ủng vào dưới gấu áo, cổ ủng giữ nguyên
    for P, l_ in [(u_.V, .145), (u_.cao[0], .145), (u_.V2, .035)]: P[:, 0] += l_*B.ss(2.95, 2.62, P[:, 2])
    for n in ('dau', 'than_ao', 'vay', 'co_long'): Vb.append(than[n].V); Fb.append(than[n].F+k); k += len(than[n].V)
    bm = bv(np.vstack(Vb), np.vstack(Fb)); G.loc = {}
    # tóc, râu mọc ở dáng ngồi, rủ theo trọng lực
    Pn = lbs(G.V, G.x.Wm); M3 = (K[:3, :3]/TI)@D.dang(N, DG)['head'][:3, :3]; U = lambda *a: M3@np.array(a, float)
    def moc_(F, n, sd): P, M = rai(G.V, F, np.arange(len(F)), n, sd); o = np.argsort(P[:, 2]); P, M = P[o], M[o]; W = Wd(P, 'body'); return P, lbs(P, W), M@M3.T
    ez = G.mz; P, Q, M = moc_(vung_uv(G, TOC), 380, 5); vt = {tuple(np.round(q, 9)): p for p, q in zip(P, Q)}; goc_ = lambda q: vt[tuple(np.round(q, 9))]
    hu = lambda q: (lambda p: U(np.sign(p[0]+1e-6)*(.3+1.0*max(0, min(1, (-p[1]-.02)/.08))), .6*max(0, min(1, (-p[1]+.03)/.08))+.2, -.8))(goc_(q)); ds = trong(Q, M, hu, lambda q, i: .36*(1-.35*B.ss(ez+.02, ez-.10, goc_(q)[2])), .025, bm, 6, 7, .003, .013, .45, .30, .04, 1.); [None]; luu_vua(G, 'toc', ds, 8, 'soi_toc', 6, 6, 'toc_bac', bm)
    P, Q, M = moc_(vung_uv(G, lambda x, y: TOC(x, y) & (x < 762) & (np.abs(y-516) < 230)), 115, 51); vt.update({tuple(np.round(q, 9)): p for p, q in zip(P, Q)}); ds = trong(Q, M, hu, lambda q, i: .20, .021, bm, 6, 52, .010, .008, .45, .2, .02, 1.); luu_vua(G, 'toc_dinh', ds, 53, 'soi_toc', 6, 6, 'toc_bac', bm)
    P, Q, M = moc_(vung_uv(G, RAU_C), 345, 6); vt.update({tuple(np.round(q, 9)): p for p, q in zip(P, Q)}); hu = lambda q: (lambda p: U(-.22*np.sign(p[0])*(abs(p[0]) > .03), -.22, -1))(goc_(q)); ds = trong(Q, M, hu, lambda q, i: .27*(1-.60*min(1, abs(goc_(q)[0])/.065)), .0125, bm, 6, 8, .0015, .011, .32, .30, .10, .6); luu_vua(G, 'rau', ds, 9, 'soi_toc', 6, 6, 'toc_bac', bm)
    P, Q, M = moc_(vung_uv(G, RIA), 130, 61); print('   ria', len(P)); vt.update({tuple(np.round(q, 9)): p for p, q in zip(P, Q)}); hu = lambda q: (lambda p: U(np.sign(p[0]+1e-6)*(.75+12*abs(p[0])), -.12, -1.0))(goc_(q)); ds = trong(Q, M, hu, lambda q, i: .062+.9*abs(goc_(q)[0]), .0068, bm, 6, 62, .0012, .005, .25, .25, .06, .5); luu_vua(G, 'ria', ds, 63, 'soi_toc', 6, 6, 'toc_bac', bm)
    # túm lông thú trên cổ áo
    p = than['co_long']; Q, M = rai(p.V, p.F, np.arange(len(p.F)), 6900, 15); tam_ = Pn[G.kd['body'].find((0, 0, 1.52))[1]]; bl = bv(p.V, p.F); hu = lambda q: (q-tam_)*[1, 1, .2]+[0, 0, -.32]; ds = trong(Q, M, hu, lambda q, i: .036, .0115, bl, 1, 16, .0015, .006, .30, .35, .10); luu_vua(G, 'long', ds, 17, 'soi_long', 6, 1, 'long', None)
    G.ds += lon('soi_toc', 'toc_bac', 6, .30, .030, 6, 95, .00042, 7, .25, .5, 2.2)+lon('soi_long', 'long', 6, .040, .016, 1, 70, .00030, 19, .5, .25, 3.0)+lon('soi_duoi', 'duoi', 2, .062, .013, 4, 60, .00036, 23, .4, .55, 3.0)
    P, M = rai(p.V, p.F, np.arange(len(p.F)), 44, 31); ds = trong(P+M*.010, M, hu, lambda q, i: .066, .017, bl, 4, 32, .013, .003, .35, .15, .1); luu_vua(G, 'duoi', ds, 33, 'soi_duoi', 2, 4, 'duoi', None); trang_suc(G, v, y, lbs, than); kiem_(G, v, y); return G
def luu_vua(G, ten, ds, sd, dai_, so, nd, vl, bvh): V, F, K_ = dung_lon(ds, dai_, so, nd, HE_M(.5) if nd > 2 else lambda t: 1-.86*t, sd, nd < 3); V = day_ra(V, bvh, .002) if bvh else V; G.loc[ten] = dict(V=V, F=F, K=K_, vl=vl, dai=dai_)
def kiem_(G, v, y):
    """thanh kiếm xuyên ngực: lưỡi thép có rãnh, chắn tay, cán bọc da, chuôi vàng"""
    p, d = np.array((.06, v-.60, y+B.KIEM)), np.array((-.05, 1., -.11)); d /= np.linalg.norm(d); w = np.array((0, 0, 1.)); w -= (w@d)*d; w /= np.linalg.norm(w); n = np.cross(d, w); BL = lambda P: np.column_stack([P[:, 1], -P[:, 0], P[:, 2]]); Q = lambda a, b, c: p+d*a+w*b+n*c; dai_ = 1.15; pf = [(1, 0), (.55, .75), (.30, .62), (0, .50), (-.30, .62), (-.55, .75), (-1, 0), (-.55, -.75), (-.30, -.62), (0, -.50), (.30, -.62), (.55, -.75)]; R = [(t, float(np.interp(t, [0, .88, 1], [.027, .018, .0012])), float(np.interp(t, [0, .88, 1], [.0042, .0028, .0008]))) for t in (0, .15, .3, .45, .6, .75, .88, .95, 1)]
    P0, D0 = BL(p[None])[0], BL(d[None])[0]; W0 = BL(w[None])[0]; N0 = BL(n[None])[0]; q = next(q for q in G.ds if q.ten == 'than_ao'); h = bv(q.V, q.F).ray_cast(Vector(P0), Vector(D0)); print('   kiem vao ao tai', np.array(h[0]).round(3), 'cach chuoi %.3f' % h[3], 'sau lung', np.array(bv(q.V, q.F).ray_cast(h[0]+Vector(D0)*.03, Vector(D0))[0] or (0, 0, 0)).round(3), flush=True)
    for X in (q.V, q.cao[0]): e = X-np.array(h[0]); s_ = e@D0; a_, b_ = e@W0, e@N0; rr = np.hypot(np.maximum(0, np.abs(a_)-.024), b_); k = np.abs(s_) < .10; X += D0*(k*(.016*np.exp(-(rr/.013)**2)-.006*np.exp(-((rr-.024)/.011)**2)+.0032*np.cos(9*np.arctan2(b_, a_))*np.exp(-((rr-.030)/.022)**2)))[:, None]
    V = np.array([Q(dai_*t, a*x, b*z) for t, a, b in R for x, z in pf]); F = np.array([(i*12+j, i*12+(j+1) % 12, i*12+12+(j+1) % 12, i*12+12+j) for i in range(len(R)-1) for j in range(12)]); c = V.mean(0); F = F if ((phap(V, F)*(V-c)).sum() > 0) else F[:, ::-1]; V = BL(V); dao = np.array([(j//6) for i in range(len(R)-1) for j in range(12)]); G.them(cung(G, 'luoi_kiem', 'kiem', V, F, None, dao=dao, chia_=2, mm=0, nen=.00015, tron=30, he=1.3))
    t = Luoi('t'); t.vat(np.array([Q(a, b, c) for a in (-.024, .0) for b in (-.062, .062) for c in (-.0135, .0135)]), 'x', b=.005); t.vat(np.array([Q(a, b, c) for a in (-.130, -.116) for b in (-.044, .044) for c in (-.0135, .0135)]), 'x', b=.004); [t.ong([Q(-.127, b, 0), Q(-.143, b, 0), Q(-.153-.009*(b == 0), b, 0)], [.019, .018, .006], 'x', 10, det=.7) for b in (-.027, 0, .027)]; t.V = [BL(q) for q in t.V]; G.them(luoi_cung(G, 'chan_kiem', 'vang', t, None, he=1.3)); t = Luoi('t'); t.ong([Q(-.022, 0, 0), Q(-.065, 0, 0), Q(-.118, 0, 0)], [.0145, .0168, .0138], 'x', 12, det=.75); t.V = [BL(q) for q in t.V]; G.them(luoi_cung(G, 'can_kiem', 'da_thuoc', t, None, he=1.3))
# ------------------------------------------------------------ trang sức: mẫu phẳng (x dọc theo vành, z cao, -y ra ngoài), dùng lại nhiều lần qua phép đặt
def ong_day(P, r, n=6, kin=False):
    t = Luoi('t'); t.ong(np.array(P, float), r, 'x', n); V, T, *_ = t.gop(); V, T = han(V, T); return V, np.c_[T, T[:, 2]]
def gop_(ds): V, F, k = [], [], 0; [(V.append(a), F.append(b+len_)) for (a, b), len_ in zip(ds, np.cumsum([0]+[len(a) for a, _ in ds]))]; return np.vstack(V), np.vstack(F)
def cau(c, r, n=10, m=5, det=1.):
    a, f = luoi_(lambda u, v: np.array(c)+[r*math.cos(v*1.5708)*math.cos(6.2832*u), -det*r*math.sin(v*1.5708), r*math.cos(v*1.5708)*math.sin(6.2832*u)], n, m, True); return a, f
def mau_(G, ten, vl, V, F, cao=None, dinh=(), he=1., chia_=2, dao=None, nen=.00025, hu=None):
    """phần mẫu của bộ VuongMien, nằm phẳng; cao: danh sách lưới thêm vào bản nhiều tam giác (dây xoắn, hạt)"""
    V, F = np.asarray(V, float), np.asarray(F, int); V2, F2 = V, F
    for _ in range(chia_): V2, F2, _, _ = chia(V2, F2)
    V2 = muot(V2, F2, 1, .4); V2 = V2+phap(V2, F2)*(nen*B.fb(V2, 260, len(ten)*7+1, 3)+nen*.8*np.minimum(0, B.vn(V2, 150, len(ten))))[:, None]; V2, F2 = gop_([(V2, F2), *(cao or [])]); p = Phan(ten, vl, V, F, dao, uv='smart' if dao is None else None, he=he, cao=(V2, F2), bo=True, tron=40, huong=hu); p.tap = 'VuongMien'; G.them(p); return p
def tam_phang(h, d0, d1, vien=.0):
    """tấm đùn từ đường bao h [(x, z)] ngược chiều kim: mặt trước ở -y=d1; mép vát nhẹ"""
    from mathutils.geometry import tessellate_polygon
    h = np.array(h, float); m = len(h); S_ = .5*sum(h[j-1][0]*h[j][1]-h[j][0]*h[j-1][1] for j in range(m)); h = h if S_ > 0 else h[::-1]; e = np.roll(h, -1, 0)-np.roll(h, 1, 0); e /= np.linalg.norm(e, axis=1)[:, None]+1e-12; tr = h-np.c_[e[:, 1], -e[:, 0]]*vien; V = np.r_[np.c_[tr[:, 0], np.full(m, -d1), tr[:, 1]], np.c_[h[:, 0], np.full(m, -(d1-vien)), h[:, 1]], np.c_[h[:, 0], np.full(m, -d0), h[:, 1]]]; T = []
    for q in tessellate_polygon([[Vector((x, z, 0)) for x, z in tr]]):
        a, b, c = q; k = (tr[b]-tr[a])[0]*(tr[c]-tr[a])[1]-(tr[b]-tr[a])[1]*(tr[c]-tr[a])[0]; q = (a, b, c) if k > 0 else (a, c, b); T += [(*q, q[2]), (q[0]+2*m, q[2]+2*m, q[1]+2*m, q[1]+2*m)]
    for j in range(m):
        k = (j+1) % m
        for a, b in ((m, 0), (2*m, m)): T.append((a+j, a+k, b+k, b+j))
    return V, np.array(T), tr
def xoan(c, r0, vong, g0, chieu, d, r=.00042):
    """dây vàng cuộn hình xoắn ốc trên mặt tấm"""
    t = np.linspace(0, 1, 26); g = g0+chieu*vong*6.2832*t; q = r0*(1-.80*t); return ong_day(np.c_[c[0]+q*np.cos(g), np.full(26, -d), c[1]+q*np.sin(g)], r, 5)
def day_vien(h, d, r=.00055):
    """dây xoắn hai sợi chạy theo đường bao"""
    P = np.vstack([h, h[:1]]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(24, int(L_[-1]/.0004)); t = np.linspace(0, L_[-1], n); x, z = np.interp(t, L_, P[:, 0]), np.interp(t, L_, P[:, 1]); ds = []
    for s_ in (0, math.pi): f = t/.0022*6.2832+s_; dx, dz = np.gradient(x), np.gradient(z); k = np.hypot(dx, dz)+1e-12; ds.append(ong_day(np.c_[x-dz/k*r*np.cos(f), -d-r*np.sin(f), z+dx/k*r*np.cos(f)], r*1.05, 5))
    return ds
def mau_vang(G, R16):
    """R16: độ dài một phần mười sáu vành (m). Trả bảng đường bao để đặt đá"""
    hat = lambda n, L_, z, d, r: [cau((L_*((i+.5)/n-.5)+.0002*math.sin(i*7.1), -d, z+.0001*math.sin(i*5.3)), r*(1+.07*math.sin(i*3.7+L_*900)), 14, 7, 1.25) for i in range(n)]
    def ray(ten, h, n, L_, day, seg): pf = [(-.0014, 0), (day, 0), (day+.0007, .0012), (day-.0006, .0018), (day-.0006, h-.0018), (day+.0007, h-.0012), (day, h), (-.0014, h), (-.0014, 0)]; V = np.array([(L_*(i/seg-.5), -d, z) for i in range(seg+1) for d, z in pf]); m = len(pf); F = np.array([(i*m+j, i*m+m+j, i*m+m+1+j, i*m+1+j) for i in range(seg) for j in range(m-1)]); F = F if phap(V, F)[m*(seg//2)+3][1] < 0 else F[:, ::-1]; dao = np.array([0 if j < 6 else 1 for i in range(seg) for j in range(m-1)]); mau_(G, ten, 'vang', V, F, hat(n, L_, h/2, day-.0008, h*.5-.0013), he=1.2, dao=dao, hu=(1, 0))
    ray('ray', .0084, 7, R16, .0030, 5); ray('vanh', .0070, 16, R16*2, .0026, 12)
    for ten, r, n in (('lon', .0094, 14), ('nho', .0052, 10)):
        q = lambda pr: luoi_(lambda u, v: (lambda a, h: (a*math.cos(6.2832*u), -h, a*math.sin(6.2832*u)))(*pr[int(round(v*(len(pr)-1)))]), n, len(pr)-1, True); V, F = q([(r*1.30, -.001), (r*1.26, r*.30), (r*1.05, r*.44), (r*.95, r*.30)]); F = F if phap(V, F)[n][1] < 0 or True else F; t_ = V[n]*[1, 0, 1]; F = F if phap(V, F)[n]@t_ > 0 else F[:, ::-1]; dv = [cau((r*1.30*math.cos(a), -.0004, r*1.30*math.sin(a)), r*.085, 8, 4) for a in np.arange(int(26 if ten == 'lon' else 18))*6.2832/(26 if ten == 'lon' else 18)]; mau_(G, 'o_'+ten, 'vang', V, F, dv, he=1.3, nen=.00035)
        V, F = q([(r*1.0, r*.26), (r*.90, r*.62), (r*.55, r*.90), (r*.02, r*1.0)]); F = F if phap(V, F)[n]@(V[n]*[1, 0, 1]) > 0 else F[:, ::-1]; V2, F2 = luoi_(lambda u, v: (r*math.cos(v*1.5708)*math.cos(6.2832*u), -r*.26-r*.74*math.sin(v*1.5708), r*math.cos(v*1.5708)*math.sin(6.2832*u)), 48, 14, True); F2 = F2 if phap(V2, F2)[60]@(V2[60]*[1, 0, 1]) > 0 else F2[:, ::-1]
        for m_ in (('do', 'lam') if ten == 'lon' else ('do', 'lam', 'tim', 'luc')): p = mau_(G, 'da_%s_%s' % (ten, m_), 'ngoc_'+m_, V, F, he=1.3, chia_=0, nen=0); p.cao = (V2, F2)
    # khung thoi
    w, h_ = .0145, .0112; pf = [(1.0, -.001), (1.0, .0022), (.93, .0032), (.76, .0030), (.70, .0018), (.70, -.001)]; g4 = [(1, 0), (0, 1), (-1, 0), (0, -1)]; V = np.array([(x*w*k, -d, z*h_*k) for x, z in g4 for k, d in pf]); m = len(pf); F = np.array([(i*m+j, (i+1) % 4*m+j, (i+1) % 4*m+j+1, i*m+j+1) for i in range(4) for j in range(m-1)]); F = F if phap(V, F)[2][1] < 0 else F[:, ::-1]; dv = [cau((x0*w*.86*(1-t)+x1*w*.86*t, -.0030, z0*h_*.86*(1-t)+z1*h_*.86*t), .00075, 8, 4) for (x0, z0), (x1, z1) in zip(g4, g4[1:]+g4[:1]) for t in np.linspace(.08, .92, 9)]; mau_(G, 'thoi', 'vang', V, F, dv, he=1.3)
    # hai thanh cong nối ô tròn với khung thoi, hạt ở giữa
    ds = []; R_ = R16; hz = .0112
    for s_ in (-1, 1): ds.append(ong_day([(R_*t, -.0012, s_*hz*(1.02-1.05*math.sin(math.pi*t)**1.0*.82)) for t in np.linspace(.0, 1, 9)][1:-1], .00125, 5))
    V, F = gop_(ds); mau_(G, 'cong', 'vang', V, F, chia_=2); V, F = cau((R_*.50, -.0008, 0), .0030, 8, 3); F = F if phap(V, F)[8]@(V[8]-[R_*.5, -.0008, 0]) > 0 else F[:, ::-1]; V2, F2 = cau((R_*.50, -.0008, 0), .0030, 24, 10); F2 = F2 if phap(V2, F2)[24]@(V2[24]-[R_*.5, -.0008, 0]) > 0 else F2[:, ::-1]; p = mau_(G, 'ngoc_trai', 'trai', V, F, chia_=0); p.cao = (V2, F2)
    # thập tự pattée: bốn nhánh loe, viền vuông mảnh, khe hở giữa các nhánh
    a = .0245; nh = []
    for k in range(4):
        q = [(x, z) for x, z in [(.0030, .0052), (.0052, .0100), (.0098, .0165), (.0178, .0226), (.0212, .0245), (-.0212, .0245), (-.0178, .0226), (-.0098, .0165), (-.0052, .0100), (-.0030, .0052)]]; c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; nh.append([(x*c-z*s_, x*s_+z*c) for x, z in q])
    ds = []; cao = []
    for k, h in enumerate(nh):
        V, F, tr = tam_phang(h, -.0014, .0022, .0006); ds.append((V, F)); cao += day_vien(np.array(tr)*1.0, .0022, .0005); c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; R = lambda x, z: (x*c-z*s_, x*s_+z*c)
        for e in (-1, 1): cao += [xoan(R(e*.0105, .0205), .0026, 1.6, k*1.57+1.57*e, e, .0022), xoan(R(e*.0036, .0098), .0011, 1.2, k*1.57, e, .0022, .0003)]
        cao += [cau((*R(x, .0232)[:1], -.0021, R(x, .0232)[1]), .0006, 6, 3) for x in np.linspace(-.017, .017, 14)]
    V, F, _ = tam_phang([(.0058*math.cos(g), .0058*math.sin(g)) for g in np.arange(12)*math.pi/6], -.0012, .0018, .0004); ds.append((V, F))
    for k in range(4): c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; V, F, _ = tam_phang([(x*c-z*s_, x*s_+z*c) for x, z in ((-a, a-.0016), (a, a-.0016), (a, a+.0006), (-a, a+.0006))], -.0012, .0024, .0004); ds.append((V, F))
    V, F = gop_(ds); mau_(G, 'thap', 'vang', V, F, cao, he=1.4)
    # hoa huệ: cánh giữa nhọn, hai cánh bên cuộn xuống, cuống có đai
    giua = [(0, .058), (.0045, .050), (.0092, .042), (.0096, .034), (.0070, .027), (.0042, .021), (-.0042, .021), (-.0070, .027), (-.0096, .034), (-.0092, .042), (-.0045, .050)]; ben = lambda e: [(e*x, z) for x, z in [(.0040, .0195), (.0052, .0270), (.0090, .0345), (.0150, .0375), (.0205, .0345), (.0225, .0275), (.0212, .0205), (.0180, .0165), (.0172, .0205), (.0162, .0255), (.0130, .0265), (.0105, .0225), (.0092, .0170)]]; cuong = [(-.0062, 0), (.0062, 0), (.0040, .008), (.0048, .0205), (-.0048, .0205), (-.0040, .008)]; ngang = [(-.0115, .0150), (.0115, .0150), (.0122, .0172), (.0115, .0194), (-.0115, .0194), (-.0122, .0172)]; ds = []; cao = []
    for h, d0, d1 in ((giua, -.0014, .0026), (ben(1), -.0014, .0020), (ben(-1), -.0014, .0020), (cuong, -.0014, .0018), (ngang, -.0018, .0034)): V, F, tr = tam_phang(h, d0, d1, .0006); ds.append((V, F)); cao += day_vien(tr, d1, .00048)
    cao += [xoan((e*.0128, .0232+.006), .0022, 1.5, 0, e, .0020) for e in (-1, 1)]+[cau((0, -.0026, z), .0009, 8, 4) for z in (.0245, .0475, .0505, .053)]+[cau((x, -.0034, .0172), .0009, 8, 4) for x in np.linspace(-.0095, .0095, 8)]; V, F = gop_(ds); mau_(G, 'hue', 'vang', V, F, cao, he=1.4)
    # bản đai: tấm vuông viền hạt, dây cuộn; trâm tròn
    V, F, tr = tam_phang([(-.0225, -.026), (.0225, -.026), (.0225, .026), (-.0225, .026)], -.002, .0028, .0012); cao = day_vien(tr*.95, .0028, .0006)+day_vien(tr*.72, .0028, .0005)+[cau((x*.0186, -.0028, z*.0222), .0011, 8, 4) for x, z in [(-1+2*i/9, s_) for i in range(10) for s_ in (-1, 1)]+[(s_, -1+2*i/11) for i in range(1, 11) for s_ in (-1, 1)]]+[xoan((ex*.0105, ez*.0125), .0036, 1.8, 0, ex*ez, .0028, .0005) for ex in (-1, 1) for ez in (-1, 1)]; mau_(G, 'ban_dai', 'vang', V, F, cao, he=1.2)
    n = 28; pf = [(.034, -.002), (.034, .0022), (.031, .0042), (.027, .0030), (.018, .0040), (.013, .0062), (.0015, .0066)]; V, F = luoi_(lambda u, v: (lambda a, h: (a*math.cos(6.2832*u), -h, a*math.sin(6.2832*u)))(*pf[int(round(v*(len(pf)-1)))]), n, len(pf)-1, True); F = F if phap(V, F)[n]@(V[n]*[1, 0, 1]) > 0 else F[:, ::-1]; cg = lambda R0, m, r, d: [cau((R0*math.cos(a), -d, R0*math.sin(a)), r, 8, 4) for a in np.arange(m)*6.2832/m]; cao = cg(.0325, 60, .0014, .0030)+cg(.0285, 72, .0009, .0034)+cg(.0158, 40, .0009, .0050)+[xoan((.0222*math.cos(a), .0222*math.sin(a)), .0032, 1.8, a, 1 if i % 2 else -1, .0036, .0005) for i, a in enumerate(np.arange(16)*6.2832/16)]; mau_(G, 'tram', 'vang', V, F, cao, he=1.3)
def trang_suc(G, v, y, lbs, than):
    N = G.N; Q = G.V[list(N['nh']['scalp'])]; c = (Q.min(0)+Q.max(0))/2; a, b, z0 = np.ptp(Q[:, 0])/2+.021, np.ptp(Q[:, 1])/2+.017, c[2]+.030; g = np.linspace(0, 2*math.pi, 721); X = np.c_[a*np.sin(g), -b*np.cos(g)]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; TL = l[-1]; goc_ = lambda s: np.interp(np.mod(s, TL), l, g); R16 = TL/16; mau_vang(G, R16); print('   chu vi vuong mien %.3f' % TL); M = {p.ten: p for p in G.ds if p.bo}; W1 = lambda n, V: lbs(V, G.xg(n, len(V))); rg = np.random.default_rng(1016)
    def cong_(V, s0, h0, k=1., lat=False, H=None, ng=0., xoay=0., nghieng=0.):
        """mẫu phẳng -> trên vành: s0 vị trí dọc vành, h0 độ cao; loe dần lên trên"""
        V = V*[(-1 if lat else 1)*k, k, k]; ca, sa = math.cos(xoay), math.sin(xoay); V = np.c_[V[:, 0]*ca-V[:, 2]*sa, V[:, 1], V[:, 0]*sa+V[:, 2]*ca]; h = V[:, 2]+h0+(H(V[:, 0]+s0) if H else 0); t = goc_(s0+V[:, 0]); d = -V[:, 1]+ng+.10*h+nghieng*np.maximum(0, V[:, 2])**1.0; n = np.c_[np.sin(t)/a, -np.cos(t)/b]; n /= np.linalg.norm(n, axis=1)[:, None]; return np.c_[c[0]+a*np.sin(t)+n[:, 0]*d, c[1]-b*np.cos(t)+n[:, 1]*d, z0+h]
    def dat(ten, s0, h0, k=1., lat=False, **kw): p = M[ten]; G.nhan.append((ten, W1('head', cong_(p.V, s0, h0, k, lat, **kw)), p.F[:, ::-1] if lat else p.F))
    def da_(co, mau, s0, h0, k=1., ng=.0): k *= rg.uniform(.95, 1.05); q = dict(ng=ng, xoay=rg.uniform(-.3, .3)); dat('o_'+co, s0, h0, k, **q); dat('da_%s_%s' % (co, mau), s0, h0, k, **q)
    H = lambda s: .0145*np.abs(np.cos(np.pi*s/(2*R16)))**2.6; hb = .0200
    for i in range(16):
        s0 = i*R16; dat('ray', s0, 0); dat('ray', s0, .0322); dat('cong', s0, hb, lat=False); dat('ngoc_trai', s0, hb)
        if i % 2 == 0: da_('lon', 'do' if i % 4 == 0 else 'lam', s0, hb, 1., .0008)
        else: dat('thoi', s0, hb, rg.uniform(.97, 1.03), xoay=rg.uniform(-.03, .03)); da_('nho', 'tim' if i % 4 == 1 else 'luc', s0, hb, 1.02, .0014)
    for i in range(8):
        s0 = i*2*R16; dat('vanh', s0+R16, .0385, H=H); da_('nho', 'tim' if i % 2 else 'lam', s0, .0455, .72 if i % 2 else 1.20, .0016)
        if i % 2 == 0:
            h = .0560+.0245; dat('thap', s0, h, 1., nghieng=.0); da_('lon', 'do', s0, h, .80, .0018); [da_('nho', 'lam', s0+dx, h+dz, .82, .0020) for dx, dz in ((0, .0168), (0, -.0168), (.0168, 0), (-.0168, 0))]
        else: h = .0525; dat('hue', s0, h, 1., nghieng=.16); da_('lon', 'lam', s0, h+.0365, .66, .0024+.16*.0365); [da_('nho', 'do', s0+e*.0165, h+.0315, .66, .0018+.16*.0315) for e in (-1, 1)]
    # đai: quanh eo áo sau mô phỏng; bản vàng lắp sát nhau, khóa tròn lớn ở giữa
    p = than['dai']; m = 41; P = p.V.reshape(m, 5, 3); C = P[:, 2].mean(0); ra = P[:, 2]-C; ra /= np.linalg.norm(ra, axis=1)[:, None]; tr = (P[:, 4]-P[:, 0]).mean(0); tr /= np.linalg.norm(tr); e1 = ra[0]-tr*(ra[0]@tr); e1 /= np.linalg.norm(e1); e2 = np.cross(tr, e1); goc2 = lambda Q: np.arctan2((Q-C)@e2, (Q-C)@e1); tt = goc2(P[:-1, 2]); o_ = np.argsort(tt); rb = np.hypot((P[:-1, 2]-C)@e1, (P[:-1, 2]-C)@e2)[o_]; tt = tt[o_]; hb_ = ((P[:-1, 2]-C)@tr)[o_]
    for ten in ('than_ao', 'vay'):      # áo bị đai thắt vào: phần phồng ra ngoài đai được ép lại, loe dần khi xa đai
        for Q in (than[ten].V, than[ten].cao[0]): t = goc2(Q); a1, a2 = (Q-C)@e1, (Q-C)@e2; rr = np.hypot(a1, a2); h = (Q-C)@tr-np.interp(t, tt, hb_, period=2*math.pi); lim = np.interp(t, tt, rb, period=2*math.pi)-.0075+.9*np.maximum(0, h-.028); k = (rr > lim) & (h < .16); f = np.where(k, 1+(lim/np.maximum(rr, 1e-6)-1)*B.ss(-.034, -.020, h), 1); Q += e1*(a1*(f-1))[:, None]+e2*(a2*(f-1))[:, None]
    P = p.V.reshape(m, 5, 3); T0 = P[:, 2]; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T0, axis=0), axis=1))]; LD = ln[-1]; so = int(LD//.0475); buoc = LD/so; up = P[:, 4]-P[:, 0]; up /= np.linalg.norm(up, axis=1)[:, None]
    def tren_dai(V, s0, k=1., ng=0.):
        s = np.mod(s0+V[:, 0]*k, LD); I = lambda A: np.stack([np.interp(s, ln, A[:, i]) for i in range(3)], 1); n = I(ra); n /= np.linalg.norm(n, axis=1)[:, None]; return I(T0)+n*(-V[:, 1]*k+ng+.0015)[:, None]+I(up)*V[:, 2:]*k
    D_ = lambda ten, s0, k=1., ng=0.: G.nhan.append((ten, tren_dai(M[ten].V, s0, k, ng), M[ten].F))
    for i in range(1, so): q = 'do' if i % 2 else 'lam'; D_('ban_dai', i*buoc); D_('o_lon', i*buoc, .86, .0024); D_('da_lon_'+q, i*buoc, .86, .0024)
    D_('tram', 0, 1.18, .004); D_('o_lon', 0, 1.25, .010); D_('da_lon_do', 0, 1.25, .010); [(D_('o_nho', dx, .8, .0085), D_('da_nho_'+q, dx, .8, .0085)) for dx, q in ((-.0265, 'luc'), (.0265, 'luc'))]
    # trâm cài áo choàng: trên lông ở ngực phải
    cl = than['co_long']; bl = bv(cl.V, cl.F); h = next(h for h in (bl.ray_cast(Vector((v-.6, w_, y+z_)), Vector((1, 0, 0))) for z_ in (1.36, 1.33, 1.30, 1.26, 1.4) for w_ in (.15, .17, .19, .13)) if h[0]); n = -np.array(h[1]) if np.array(h[1])[0] > 0 else np.array(h[1]); n = n*.6+np.array([-1, 0, .15])*.4; n /= np.linalg.norm(n); up_ = np.array([0, 0, 1.])-n*n[2]; up_ /= np.linalg.norm(up_); x_ = np.cross(up_, n); O = np.array(h[0])+n*.022
    for ten, k, ng, dx, dz in (('tram', 1.25, 0, 0, 0), ('o_lon', 1.15, .007, 0, 0), ('da_lon_lam', 1.15, .007, 0, 0), *[(t_, .7, .0045, .0275*math.cos(e), .0275*math.sin(e)) for e in (0, 1.57, 3.14, 4.71) for t_ in ('o_nho', 'da_nho_do')]): V = M[ten].V*k; G.nhan.append((ten, O+x_*(V[:, :1]+dx)+up_*(V[:, 2:]+dz)+n*(-V[:, 1:2]+ng), M[ten].F))
# ------------------------------------------------------------ ngựa: một lưới gốc đứng thẳng (x phải, y tới đầu, z cao), hai dáng chết
def _ngua_khoi(o_vx, tron):
    """khối thịt: ống ngang elip và bắp cơ, hợp bằng voxel remesh"""
    def ong(P, n=20):
        P = np.array(P, float); C = P[:, :3]; T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; g = np.arange(n)*2*math.pi/n; m = len(C)
        V = [c+a*r1*np.array([1., 0, 0])+b*r2*np.array([0, -t_[2], t_[1]]) for c, t_, r1, r2 in zip(C, T_, P[:, 3], P[:, 4]) for a, b in zip(np.cos(g), np.sin(g))]+[C[0], C[-1]]
        F = [(i*n+j, i*n+(j+1) % n, i*n+n+(j+1) % n, i*n+n+j) for i in range(m-1) for j in range(n)]+[(m*n, (j+1) % n, j, j) for j in range(n)]+[(m*n+1, m*n-n+j, m*n-n+(j+1) % n, m*n-n+(j+1) % n) for j in range(n)]; return np.array(V), np.array(F)
    def cau_(c, r, xo=0.): V, F = luoi_(lambda u, v: np.array([math.cos(6.2832*u)*math.sin(math.pi*max(.001, min(.999, v))), math.sin(6.2832*u)*math.sin(math.pi*max(.001, min(.999, v))), math.cos(math.pi*v)])*r, 16, 10, True); a, b = math.cos(xo), math.sin(xo); return np.c_[V[:, 0], V[:, 1]*a-V[:, 2]*b, V[:, 1]*b+V[:, 2]*a]+c, F
    ds = [ong([(0, -1.00, 1.13, .10, .13), (0, -.92, 1.15, .20, .24), (0, -.76, 1.15, .275, .30), (0, -.55, 1.13, .280, .315), (0, -.30, 1.085, .275, .300), (0, -.05, 1.055, .295, .310), (0, .20, 1.045, .295, .325), (0, .42, 1.06, .270, .345), (0, .62, 1.09, .235, .33), (0, .78, 1.12, .18, .25), (0, .86, 1.13, .10, .14)], 26),
          ong([(0, .50, 1.18, .15, .30), (0, .68, 1.30, .135, .265), (0, .86, 1.45, .108, .215), (0, 1.02, 1.60, .088, .17), (0, 1.14, 1.715, .078, .135), (0, 1.21, 1.77, .06, .09)], 22),
          ong([(0, 1.10, 1.80, .060, .06), (0, 1.17, 1.775, .085, .115), (0, 1.27, 1.70, .092, .140), (0, 1.37, 1.615, .076, .122), (0, 1.48, 1.52, .058, .092), (0, 1.58, 1.435, .052, .074), (0, 1.66, 1.365, .055, .070), (0, 1.715, 1.32, .045, .052), (0, 1.735, 1.305, .024, .026)], 20)]
    for e in (-1, 1):
        ds += [ong([(e*.155, .56, 1.16, .075, .15), (e*.165, .60, 1.00, .085, .13), (e*.150, .575, .86, .072, .098), (e*.140, .575, .74, .056, .074), (e*.132, .585, .62, .043, .054), (e*.130, .592, .545, .046, .056), (e*.130, .592, .49, .042, .048), (e*.130, .582, .40, .030, .038), (e*.130, .580, .28, .028, .036), (e*.130, .585, .205, .036, .044), (e*.130, .605, .145, .031, .036), (e*.130, .628, .10, .036, .040)], 16), ong([(e*.130, .620, .115, .044, .050), (e*.130, .640, .055, .054, .064), (e*.130, .655, .0, .061, .076)], 16),
               ong([(e*.140, -.70, 1.22, .10, .22), (e*.165, -.70, 1.04, .115, .215), (e*.165, -.665, .90, .098, .17), (e*.150, -.665, .78, .072, .115), (e*.140, -.715, .67, .050, .074), (e*.135, -.790, .575, .040, .060), (e*.133, -.800, .50, .038, .054), (e*.132, -.785, .40, .032, .042), (e*.132, -.765, .28, .031, .040), (e*.132, -.750, .205, .038, .046), (e*.132, -.725, .145, .032, .037), (e*.132, -.700, .10, .036, .041)], 16), ong([(e*.132, -.705, .115, .044, .050), (e*.132, -.685, .055, .053, .063), (e*.132, -.670, .0, .060, .074)], 16),
               cau_((e*.17, .50, 1.13), (.085, .13, .24), .35), cau_((e*.155, .47, .95), (.06, .11, .10)), cau_((e*.195, -.72, 1.08), (.095, .17, .22), -.25), cau_((e*.135, -.60, .86), (.07, .09, .12)), cau_((e*.062, 1.235, 1.665), (.034, .075, .085), .6), cau_((e*.078, 1.315, 1.735), (.018, .036, .026), -.6), cau_((e*.034, 1.675, 1.385), (.022, .030, .026)), cau_((e*.08, .82, 1.06), (.075, .06, .10)),
               ong([(e*.045, 1.125, 1.835, .026, .018), (e*.058, 1.115, 1.885, .031, .017), (e*.064, 1.12, 1.94, .022, .013), (e*.060, 1.13, 1.985, .005, .004)], 10)]
    V, F = gop_(ds); o = ob_('n', V, F); k = o.modifiers.new('r', 'REMESH'); k.mode = 'VOXEL'; k.voxel_size = o_vx; k = o.modifiers.new('s', 'SMOOTH'); k.iterations = tron; k.factor = .5; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); F = np.array([tuple(f.vertices) if len(f.vertices) == 4 else (*f.vertices, f.vertices[-1]) for f in e.polygons]); bpy.data.objects.remove(o); return W, F
def _ngua_chitiet(V, F):
    """bản nhiều tam giác: sườn hằn, rãnh cơ, gân mạch, khóe mắt, mũi, miệng, nếp cổ, móng có gờ"""
    N = phap(V, F); x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; g = lambda a, b, c, r: np.exp(-(((x-a)/r[0])**2+((y-b)/r[1])**2+((z-c)/r[2])**2)); h = np.zeros(len(V))
    h += .0075*np.sin((y+.10*(z-1.05))*2*math.pi/.072)*B.ss(-.42, -.25, y)*B.ss(.36, .22, y)*B.ss(1.27, 1.12, z)*B.ss(.80, .92, z)*B.ss(.14, .20, x)
    h -= .012*np.exp(-((y-.33-.22*(z-1.05))/.022)**2)*B.ss(.86, .98, z)*B.ss(1.36, 1.2, z)*B.ss(.1, .16, x); h -= .011*np.exp(-((y+.47+.25*(z-1.05))/.03)**2)*B.ss(.88, 1., z)*B.ss(1.32, 1.2, z)*B.ss(.1, .16, x)
    m = B.vn(V+.05*np.stack([B.vn(V, 9, 3), B.vn(V, 9, 4), B.vn(V, 9, 5)], 1), (11, 11, 7), 6); vung = B.ss(.55, .72, z)*B.ss(-.45, -.55, y)*B.ss(1.0, .85, z)+B.ss(.45, .6, y)*B.ss(1.1, .95, z)*B.ss(.35, .5, z)+B.ss(1.15, 1.22, y)*B.ss(1.55, 1.40, y)*.9+.8*B.ss(-.1, .05, y)*B.ss(.95, .85, z)*(y < .4); h += .0042*np.exp(-(m/.07)**2)*np.clip(vung, 0, 1)
    o = np.array([1.335, 1.742]); e = np.hypot(y-o[0], z-o[1]); h -= .010*np.exp(-((e-.026)/.007)**2)*(x > .05); h += .006*np.exp(-(e/.017)**2)*(x > .05); h -= .006*np.exp(-(((y-o[0])*.75+(z-o[1])*.66)/.0035)**2)*(e < .026)*(x > .05)
    h -= .022*g(.040, 1.690, 1.392, (.02, .014, .020)); s_ = (y-1.60)*.72-(z-1.36)*.69; q = (y-1.66)*.69+(z-1.335)*.72; h -= .008*np.exp(-(q/.0055)**2)*B.ss(-.07, -.03, s_)*(y > 1.5)*(z < 1.46)
    h -= .006*np.exp(-(np.sin((y*.8+z*.6)*2*math.pi/.075)/.35)**2)*B.ss(1.03, 1.10, y)*B.ss(1.24, 1.16, y)*(z < 1.68)*(z > 1.4); mong = z < .098; h += np.where(mong, .0025*np.sin(z*2*math.pi/.017)*.5+.004*np.exp(-((z-.092)/.008)**2), 0); h += (.0016*B.fb(V, 30, 8, 3)+.0007*B.fb(V, 120, 9, 2))*(~mong); return V+N*h[:, None]
def ngua():
    G = object.__new__(Goc); G.N = None; G.bo = 'Ngua'; G.ds = []; G.nhan = []; G.loc = {}; G.V = np.zeros((1, 3)); G.con = []; don(); V3, F3 = _ngua_khoi(.0105, 9); V3 = _ngua_chitiet(V3, F3); o = ob_('t', *_ngua_khoi(.0175, 5)); k = o.modifiers.new('d', 'DECIMATE'); k.ratio = 9400/(2*len(o.data.polygons)); k.use_symmetry = True; k.symmetry_axis = 'X'; k.use_collapse_triangulate = True; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); F = np.array([(*f.vertices, f.vertices[-1])[:4] for f in e.polygons]); bpy.data.objects.remove(o); b3 = bv(V3, F3)
    W = np.array([np.array(b3.find_nearest(Vector(p))[0]) for p in W])
    c = W[F].mean(1); n = phap(W, F)[F].mean(1); x, y, z = c.T; tr = np.where((z < .90) & (y > .30), 1, np.where((z < .90) & (y < -.40), 2, 0)); tr = np.where(z < .100, tr+4, tr); dau = ((y-1.12)*.75-(z-1.62)*.66 > .02) & (y > 1.02); tr = np.where(dau & (tr == 0), 3, tr); ngoai = n[:, 0]*np.sign(x) > -.1; dao = tr*4+(x > 0)*2+np.where(np.isin(tr, (1, 2, 5, 6)), ngoai*1, 0); de = (tr > 3) & (n[:, 2] < -.6); dao = np.where(de, 40+tr*2+(x > 0), dao); dao = loc(F, dao, 3); r_ = lambda ten, vl, V, F, **k: G.them(Phan(ten, vl, V, F, bo=True, **k)); r_('than', 'ngua', W, F, dao=dao, cao=(V3, F3), tron=180, he=np.where(tr == 3, 1.9, np.where(tr == 0, .85, 1.05)))
    b1 = bv(W, F); dan = lambda P, d, ho: np.array([(lambda h: np.array(h[0])-np.array(u)*ho if h[0] is not None else q)(b1.ray_cast(Vector(np.array(q)-np.array(u)*1.0), Vector(u), 1.4)) for q, u in zip(P, d)])
    def vong_(g, y, ho, zc=1.06): return dan([(0, y, zc)], [np.array([-math.sin(g), 0, -math.cos(g)])], ho)[0]
    def tam_ngua(ten, vl, f, nu, nv, he=1., day=.006, **k):
        V, F = luoi_(f, nu, nv); g1 = np.array([np.array(b1.find_nearest(Vector(q))[1]) for q in V]); F = F if (phap(V, F)*g1).sum() > 0 else F[:, ::-1]; V1, F1 = V, F; V2, F2 = V, F
        for _ in range(3): V2, F2, _, _ = chia(V2, F2)
        V2 = muot(V2, F2, 2); mp, du = mep_duong(V2, F2, np.zeros(len(F2), int)); a = cach(V2, mp); V2 = V2+phap(V2, F2)*((.0035 if vl == 'vai' else .0018)*B.fb(V2, 13, 5, 3)+.003*B.ss(.022, .014, a))[:, None]; V1, F1, d1, ix = gap_mep(V1, F1, np.zeros(len(F1), int), day, np.ones(len(V1), bool)); V2, F2, _, _ = gap_mep(V2, F2, np.zeros(len(F2), int), day, np.ones(len(V2), bool)); return r_(ten, vl, V1, F1, dao=d1, cao=(V2, F2), mep=mp, duong=du[:0], he=he, tron=180, **k)
    fr = lambda u, v: .012*math.sin(u*23+3*v)*abs(2*u-1)**2; tam_ngua('chan', 'vai', lambda u, v: vong_((u-.5)*3.35+.03*math.sin(v*7), -.30+.66*v+fr(u, v), .016+.006*math.sin(v*9+u*14)*abs(2*u-1)), 26, 10, .95, .009, nhuom=True)
    yen = lambda u, v: vong_((u-.5)*(1.5+.55*math.sin(math.pi*v)), -.20+.44*v, .034+.276*max(0, abs(2*v-1)-.62)**1.15*max(0, 1-abs(2*u-1)**2*1.5)+.012*math.cos((u-.5)*3)); tam_ngua('yen', 'da_thuoc', yen, 16, 12, 1.3, .012)
    tam_ngua('dai_bung', 'da_thuoc', lambda u, v: vong_(math.pi+(u-.5)*3.9, .10+.075*v, .008), 26, 1, 1.1, .005); tam_ngua('dai_nguc', 'da_thuoc', lambda u, v: (lambda a: dan([(0, .30, 1.10+.05*v)], [(-math.sin(a), -math.cos(a), 0)], .008)[0])((u-.5)*3.3), 22, 1, 1.1, .005)
    for e, m_ in ((1, 't'), (-1, 'p')): tam_ngua('day_dang_'+m_, 'da_thuoc', lambda u, v, e=e: vong_(e*(.95+.62*u), .06+.035*v, .036-.012*u), 6, 1, 1.1, .004)
    q0 = np.array([0, .75, -.66]); q0 /= np.linalg.norm(q0); up_ = np.array([0, .66, .75]); up_ /= np.linalg.norm(up_); C0 = np.array([0, 1.20, 1.755])
    def quai(ten, s0): return tam_ngua(ten, 'da_thuoc', lambda u, v: (lambda a: dan([C0+q0*(s0+.024*v)], [-(np.array([math.sin(a), 0, 0])+up_*math.cos(a))], .005)[0])(2*math.pi*u), 18, 1, 1.6, .003)
    quai('cuong_mui', .33); quai('cuong_tran', .035)
    for e, m_ in ((1, 't'), (-1, 'p')): tam_ngua('cuong_ma_'+m_, 'da_thuoc', lambda u, v, e=e: dan([C0+q0*(.05+.29*u)+up_*(-.035-.02*u+.020*v)], [(-e, 0, 0)], .005)[0], 8, 1, 1.6, .003); tk = dan([C0+q0*.415-up_*.055], [(-e, 0, 0)], .004)[0]; V_, F_ = ong_day([tk+.024*np.array([0, math.cos(a), math.sin(a)]) for a in np.linspace(0, 6.2832, 11)], .0045, 6); r_('khoen_'+m_, 'sat', V_, F_, uv='smart', he=1.6)
    # hai dáng chết: xoay từng khớp chân, gập cổ, rồi đặt nằm nghiêng
    def dang(P, gt, cg):
        P = np.array(P, float); x0, y0, z0 = P.T.copy(); xoay_ = lambda P, y_, z_, a, w: np.c_[P[:, 0], y_+(P[:, 1]-y_)*np.cos(a*w)-(P[:, 2]-z_)*np.sin(a*w), z_+(P[:, 1]-y_)*np.sin(a*w)+(P[:, 2]-z_)*np.cos(a*w)]
        for (e, tr_), (a1, a2, a3) in gt.items():
            k = (np.sign(x0) == e)*1.*(B.ss(.36, .50, y0) if tr_ else B.ss(-.42, -.56, y0))*B.ss(.015, .075, np.abs(x0))*(z0 < 1.05); J = ((.63, .15, a3), (.592, .52, a2), (.57, .86, a1)) if tr_ else ((-.73, .15, a3), (-.79, .55, a2), (-.68, .87, a1))
            for (yj, zj, a), r in zip(J, (.05, .07, .15)): P = np.where((k > 0)[:, None], xoay_(P, yj, zj, a, k*B.ss(zj+r, zj-r, z0)), P)
            if e > 0: P[:, 0] -= .20*k*B.ss(1.0, .25, z0)
        w = B.ss(.55, 1.05, (y0-.35)*.8+(z0-1.15)*.6)*(y0 > .4)*(z0 > 1.0); return np.where((w > 0)[:, None], xoay_(P, .66, 1.28, cg, w), P)
    nam = lambda P: np.column_stack([P[:, 2]-.75, P[:, 1]-.2, P[:, 0]+.285]); DA = {(-1, 1): (.30, -.75, -.5), (1, 1): (-.28, -.35, -.5), (-1, 0): (-.10, .35, -.3), (1, 0): (.30, .10, -.25)}, {(-1, 1): (.05, -.25, -.4), (1, 1): (.42, -1.05, -.7), (-1, 0): (.22, .15, -.2), (1, 0): (-.25, .55, -.4)}
    for ic, (ch, gt, cg) in enumerate(zip('AB', DA, (-.16, .10))):
        rg = np.random.default_rng(ic+3); ha = max(0, nam(dang(W, gt, cg))[W[:, 1]*.8+W[:, 2]*.6 > 1.9][:, 2].min())      # đầu cổ nặng rơi chạm đất
        def dat2(P): X = nam(dang(P, gt, cg)); z_ = X[:, 2]-ha*B.ss(1.15, 1.75, P[:, 1]*.8+P[:, 2]*.6)*(P[:, 1] > .5)*(P[:, 2] > 1.); return np.c_[X[:, :2], np.where(z_ < .035, .004+.031*np.exp(np.clip((z_-.035)/.09, -9, 0)), z_)]
        for p in list(G.ds): G.nhan.append((p.ten, dat2(p.V), p.F[:, ::-1])); G.con.append(ch)      # đặt nằm đổi chỗ x, z nên phải lật mặt
        X = dat2(W); FL = F[:, ::-1]; Vb, Fb = gop_([(X, FL), (np.array([(x, y, 0.) for x in (-3, 3) for y in (-3, 3)]), np.array([(0, 2, 3, 1)]))]); bm = bv(Vb, Fb); NX_ = phap(X, FL)
        k = (np.abs(W[:, 0]) < .045) & (W[:, 1] > .42) & (W[:, 1] < 1.19) & (phap(W, F)[:, 2] > .2) & (W[:, 2] > 1.35); I = rg.choice(np.flatnonzero(k), 125); Q = X[I]+rg.normal(0, .006, (125, 3)); e = np.where(rg.random(125) < .8, 1, -1); hg = {tuple(np.round(q, 9)): e_ for q, e_ in zip(Q, e)}; ds = trong(Q, NX_[I], lambda q: np.array([-.9, .10, .45*hg[tuple(np.round(q, 9))]]), lambda q, i: .27, .032, bm, 5, 71+ic, .004, .014, .5, .45, .30, .9)
        Q = X[np.argmin(np.linalg.norm(W-[0, -1.0, 1.24], axis=1))]+rg.normal(0, .014, (62, 3)); ds2 = trong(Q, np.tile([.15, -.95, .25], (62, 1)), lambda q: np.array([-.55+.5*ic, -.62, -.2]), lambda q, i: .62, .042, bm, 6, 81+ic, .004, .035, .28, .55, .35, .8)
        for t_, d, nd in (('bom', ds, 5), ('duoi', ds2, 6)): V, F_, K = dung_lon(d, 'soi_'+t_, 6, nd, HE_M(.55), 91+ic); V = day_ra(V, bm, .002); V[:, 2] = np.maximum(V[:, 2], .003); G.loc[ch+'_'+t_] = dict(V=V, F=F_, K=K, vl='bom', dai='soi_'+t_)
    G.ds += lon('soi_bom', 'bom', 6, .27, .040, 5, 80, .00048, 7, .2, .55, 1.5)+lon('soi_duoi', 'bom', 6, .62, .052, 6, 95, .00060, 9, .2, .55, 1.0); T_ = lambda c: sum(int(2*len(p_)-(p_[:, 3] == p_[:, 2]).sum()) for (t, V, p_), h in zip(G.nhan, G.con) if h == c)+sum(2*len(l['F']) for t, l in G.loc.items() if t[0] == c); print('NGUA tam giac', T_('A'), T_('B'), 'cao', len(F3)*2, flush=True); return G
# ------------------------------------------------------------ UV, xuất
def thanh_phan(F, dao):
    """tách mỗi đảo thành các mảnh liền nhau"""
    E, fe, so, ok = canh(F); cha = np.arange(len(F))
    def tim(a):
        while cha[a] != a: cha[a] = cha[cha[a]]; a = cha[a]
        return a
    dau = {}
    for i in range(len(F)):
        for e in fe[i]:
            if not ok[e]: continue
            k = (e, dao[i])
            if k in dau: a, b = tim(i), tim(dau[k]); cha[a] = b
            else: dau[k] = i
    return np.unique([tim(i) for i in range(len(F))], return_inverse=True)[1]
def trai(p):
    """UV mét cho từng góc mặt (n,4,2) và đảo"""
    V, F = p.V, p.F; n = np.array([len(dict.fromkeys(f)) for f in F.tolist()])
    if isinstance(p.uv, np.ndarray): U = np.array(p.uv, float); D_ = thanh_phan(F, p.dao); D_ = D_ if not p.bo else np.zeros(len(F), int)
    else:
        o = ob_('trai', V, F); me = o.data; me.uv_layers.new(name='UVMap'); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); D_ = None if p.uv == 'smart' else thanh_phan(F, p.dao)
        if D_ is not None:
            kE = {}; [kE.setdefault(tuple(sorted((a, b))), []).append(i) for i, f in enumerate(F.tolist()) for a, b in zip(f, f[1:]+f[:1]) if a != b]
            for e in me.edges: q = kE.get(tuple(sorted(e.vertices)), []); e.use_seam = len({D_[i] for i in q}) > 1
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0) if D_ is None else bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0); bpy.ops.object.mode_set(mode='OBJECT'); q = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', q); q = q.reshape(-1, 2); U = np.zeros((len(F), 4, 2))
        for i, (pl, f) in enumerate(zip(me.polygons, F.tolist())): vt = {me.loops[l].vertex_index: q[l] for l in pl.loop_indices}; U[i] = [vt[a] for a in f]
        bpy.data.objects.remove(o)
        if D_ is None:      # đảo của smart_project: mặt kề có chung UV ở cạnh chung
            cha = list(range(len(F))); T_ = lambda a: a if cha[a] == a else T_(cha[a]); kE = {}
            for i, f in enumerate(F.tolist()):
                for a in range(4):
                    b = (a+1) % 4
                    if f[a] != f[b]: k = tuple(sorted([(f[a], *np.round(U[i, a], 5)), (f[b], *np.round(U[i, b], 5))])); kE.setdefault(k, []).append(i)
            for q in kE.values():
                for b in q[1:]: cha[T_(b)] = T_(q[0])
            D_ = np.unique([T_(i) for i in range(len(F))], return_inverse=True)[1]
    c = lambda A: np.abs((A[:, 1]-A[:, 0])[:, 0]*(A[:, 2]-A[:, 0])[:, 1]-(A[:, 1]-A[:, 0])[:, 1]*(A[:, 2]-A[:, 0])[:, 0])/2; su = c(U[:, [0, 1, 2]])+c(U[:, [0, 2, 3]]); Q = V[F]; S = (np.linalg.norm(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]), axis=1)+np.linalg.norm(np.cross(Q[:, 2]-Q[:, 0], Q[:, 3]-Q[:, 0]), axis=1))/2; hu = np.array(p.huong if p.huong is not None else (0, 1), float); up = np.array([0, 0, 1.])
    G3 = p.nghi if p.nghi is not None and np.shape(p.nghi) == np.shape(V) else V
    for d in range(D_.max()+1):
        k = D_ == d; a = U[k].reshape(-1, 2); a = a-a.mean(0); a = a*math.sqrt(S[k].sum()/max(su[k].sum(), 1e-12))
        if not isinstance(p.uv, np.ndarray):
            z = G3[F[k]].reshape(-1, 3)
            if p.huong is None: z = z[:, 2]; g = np.linalg.lstsq(np.c_[a, np.ones(len(a))], z, rcond=None)[0][:2]; g = g/(np.linalg.norm(g)+1e-12); R = np.array([[g[1], -g[0]], [g[0], g[1]]]); a = a@R.T if np.linalg.norm(g) > .5 else a
            else: C = np.cov(a.T); w, e = np.linalg.eigh(C); e = e[:, 1]; R = np.array([[e[0], e[1]], [-e[1], e[0]]]); a = a@R.T; a = a if hu[0] else np.c_[-a[:, 1], a[:, 0]]
        U[k] = a.reshape(-1, 4, 2)
    lat = ((U[:, 1]-U[:, 0])[:, 0]*(U[:, 2]-U[:, 0])[:, 1]-(U[:, 1]-U[:, 0])[:, 1]*(U[:, 2]-U[:, 0])[:, 0]); lat = np.bincount(D_, lat) < 0; U[lat[D_], :, 0] *= -1; return U, D_, S
def tach(p, U, D_):
    """vật cứng: tách đỉnh ở cạnh gắt nằm trên mép đảo; trả (đỉnh mới -> đỉnh cũ, F mới)"""
    if p.tron >= 180: return np.arange(len(p.V)), p.F
    F = p.F; Q = p.V[F]; n = np.cross(Q[:, 2]-Q[:, 0], np.where((F[:, 3] == F[:, 2])[:, None], Q[:, 2]-Q[:, 1], Q[:, 3]-Q[:, 1])); n /= np.linalg.norm(n, axis=1)[:, None]+1e-15; kE = {}; gv = {}; goc_ = []; G_ = F.copy()
    for i, f in enumerate(F.tolist()): [kE.setdefault(tuple(sorted((a, b))), []).append(i) for a, b in zip(f, f[1:]+f[:1]) if a != b]
    qd = {}; [qd.setdefault(v, []).append(i) for i, f in enumerate(F.tolist()) for v in set(f)]; cs = math.cos(math.radians(38))
    for v, fs in qd.items():      # các mặt quanh đỉnh gom nhóm qua cạnh không gắt
        cha = {i: i for i in fs}
        def T_(a):
            while cha[a] != a: a = cha[a]
            return a
        for i in fs:
            for w in F[i]:
                if w == v: continue
                for j in kE.get(tuple(sorted((v, int(w)))), []):
                    if j != i and (D_[i] == D_[j] or n[i]@n[j] > cs): cha[T_(i)] = T_(j)
        for i in fs:
            k = (v, T_(i))
            if k not in gv: gv[k] = len(goc_); goc_.append(v)
            G_[i][F[i] == v] = gv[k]
    return np.array(goc_), G_
def xuat_(ob, f): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]; bpy.ops.export_scene.fbx(filepath=f, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False)
def dong_goi(G, tap, cao=True):
    """UV chung của một texture set, FBX thấp và cao cho Painter, npz cho d14_mat_na; ghi p.U4, p.tv, p.Ft để dựng lưới game"""
    don(); ds = [p for p in G.ds if (p.tap or G.bo) == tap]; t0 = time.time(); UU, DD, k = [], [], 0; B_ = []
    for p in ds: U, D_, S = trai(p); p.tv, p.Ft = tach(p, U, D_); he = np.bincount(D_, p.he*S)/np.maximum(np.bincount(D_, S), 1e-12); p.UM = U; B_.append((p, U*he[D_][:, None, None], D_+k, S)); k += D_.max()+1
    U = np.vstack([b[1] for b in B_]); D_ = np.concatenate([b[2] for b in B_]); F = np.arange(len(U)*4).reshape(-1, 4); tg = np.concatenate([p.F[:, 3] == p.F[:, 2] for p in ds]); lo = np.full((k, 2), 1e9); np.minimum.at(lo, D_, U.min(1)); hi = np.full((k, 2), -1e9); np.maximum.at(hi, D_, U.max(1)); bu = (hi-lo).max()+.05; ot = np.stack([np.arange(k) % 40*bu, np.arange(k)//40*bu], 1); U = U-lo[D_][:, None]+ot[D_][:, None]
    key = np.c_[D_.repeat(4), np.round(U.reshape(-1, 2), 7)]; uq, iv = np.unique(key, axis=0, return_inverse=True); iv = iv.reshape(-1, 4); fs = [tuple(dict.fromkeys(f)) for f in iv.tolist()]; ok = np.array([len(f) > 2 for f in fs]); me = bpy.data.meshes.new('goi'); me.from_pydata(np.c_[uq[:, 1:], 0*uq[:, 0]].tolist(), [], [f for f, a in zip(fs, ok) if a]); o = bpy.data.objects.new('goi', me); sc.collection.objects.link(o); me.uv_layers.new(name='UVMap'); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); me.uv_layers[0].data.foreach_set('uv', uq[vi, 1:].astype('f').ravel()); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=3./PX, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); q = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', q); W = np.zeros((len(uq), 2)); W[vi] = q.reshape(-1, 2); N4 = W[iv]; bpy.data.objects.remove(o)
    a = 0; low, high = [], []; Z = {n: [] for n in ('V', 'T', 'U', 'UM', 'nghi', 'mh', 'P', 'D')}; nv = 0; ten = []; vl = []; mp, du = {}, {}; md = {}; bi = 0
    for i, (p, u_, d_, S) in enumerate(B_):
        m = len(p.F); p.U4 = N4[a:a+m]; a += m; dich = np.zeros(3)
        if p.bo: dich = np.array([(bi % 12)*.35, (bi//12)*.8, -3.]); bi += 1
        c = lambda A: np.abs((A[:, 1]-A[:, 0])[:, 0]*(A[:, 2]-A[:, 0])[:, 1]-(A[:, 1]-A[:, 0])[:, 1]*(A[:, 2]-A[:, 0])[:, 0])/2; su = (c(p.U4[:, [0, 1, 2]])+c(p.U4[:, [0, 2, 3]])).sum(); md[p.ten] = round(math.sqrt(su/S.sum())*PX); V = p.V[p.tv]; nn = V+dich; me = bpy.data.meshes.new(p.ten+'_low'); F_ = [tuple(dict.fromkeys(f)) for f in p.Ft.tolist()]; me.from_pydata(nn.tolist(), [], F_); lp = me.uv_layers.new(name='UVMap'); vals = np.concatenate([[u[f.index(x)] for x in dict.fromkeys(f)] for f, u in zip(p.Ft.tolist(), p.U4)]); lp.data.foreach_set('uv', vals.astype('f').ravel()); me.materials.append(bpy.data.materials.get('LdHero'+tap) or bpy.data.materials.new('LdHero'+tap)); me.shade_smooth(); q = bpy.data.objects.new(p.ten+'_low', me); sc.collection.objects.link(q); md_ = q.modifiers.new('t', 'TRIANGULATE'); low.append(q)
        if cao:
            Vc, Fc = p.cao if p.cao else (p.V, p.F)
            if not p.cao: q = ob_(p.ten+'_high', Vc+dich, Fc); q.modifiers.new('s', 'SUBSURF').levels = 2
            else: q = ob_(p.ten+'_high', Vc+dich, Fc)
            q.data.shade_smooth(); high.append(q)
        for h in ([0, 1, 2], [0, 2, 3]): Z['T'].append(p.Ft[:, h]+nv); Z['U'].append(p.U4[:, h]); Z['UM'].append(p.UM[:, h]); Z['mh'].append((p.mh if p.mh is not None else 0*p.U4)[:, h]); Z['P'].append(np.full(m, i)); Z['D'].append(d_)
        Z['V'].append(V); Z['nghi'].append(((p.nghi if p.nghi is not None else p.V)[p.tv])); nv += len(V); ten.append(p.ten); vl.append(p.vl); mp['mep_%d' % i] = np.zeros((0, 3)) if p.mep is None else p.mep; du['duong_%d' % i] = np.zeros((0, 3)) if p.duong is None else p.duong
    xuat_(low, B.TAM+tap+'_low.fbx'); lo_, hi_ = np.min([v.min(0) for v in Z['V']], 0), np.max([v.max(0) for v in Z['V']], 0); bb = np.array([np.array(o.matrix_world@Vector(c)) for o in low for c in o.bound_box]); np.savez(B.TAM+tap+'.npz', **{n: np.concatenate(v) for n, v in Z.items()}, ten=np.array(ten), vl=np.array(vl), cheo=np.linalg.norm(bb.max(0)-bb.min(0)), **mp, **du); print('goi', tap, k, 'dao, UV', N4.min().round(4), N4.max().round(4), 'day %.3f' % sum(np.abs(np.cross(np.c_[u[:, 1]-u[:, 0], 0*u[:, 0, :1]], np.c_[u[:, 2]-u[:, 0], 0*u[:, 0, :1]])[:, 2]).sum()/2 for u in Z['U']), round(time.time()-t0), 's px/m', md, flush=True)
    if cao: xuat_(high, B.TAM+tap+'_high.fbx'); print('high', os.path.getsize(B.TAM+tap+'_high.fbx')//2**20, 'MB', round(time.time()-t0), 's', flush=True)
def luu_game(G):
    """npz thường trực: các mảnh lưới game, UV thật; vua là lưới đã ngồi, lính là tư thế nghỉ kèm trọng số"""
    M = {p.ten: p for p in G.ds}; ra = {}; ds = []; tri = lambda F: np.r_[F[:, [0, 1, 2]], F[:, [0, 2, 3]]]; ut = lambda U: np.r_[U[:, [0, 1, 2]], U[:, [0, 2, 3]]]; ok_ = lambda T: (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    def ghi(ten, slot, V, F, U4, lat=False, W=None, ids=None, w=None, mau=.5):
        T, U = tri(F), ut(U4); k = ok_(T); T, U = T[k], U[k]
        if lat: T, U = T[:, ::-1], U[:, ::-1]
        i = len(ds); ds.append((ten, slot, mau)); ra.update({'V%d' % i: V, 'T%d' % i: T, 'U%d' % i: U})
        if ids is not None: ra['I%d' % i], ra['w%d' % i] = ids, w
        if W is not None: ra['W%d' % i] = W
    nh = G.bo != 'NhaVua'; rg = np.random.default_rng(5); ts = lambda p: 'LdHero'+(p.tap or G.bo)+('_Vai' if p.nhuom and p.vl != 'xich' else '')
    for p in G.ds:
        if p.bo: continue
        t = p.tv; ghi(p.ten, ts(p), p.V[t], p.Ft, p.U4, W=p.W[t] if nh and p.W is not None else None, ids=p.ids[t] if nh else None, w=p.w[t] if nh else None)
        if p.guong: ghi(p.ten, ts(p), (p.V2 if not nh else p.V*[-1, 1, 1])[t], p.Ft, p.U4, True, ids=G.doi[p.ids[t]] if nh else None, w=p.w[t] if nh else None)
    for i_, (ten, V, F) in enumerate(G.nhan): p = M[ten]; lat = not np.array_equal(F, p.F); ghi((G.con[i_]+'_' if hasattr(G, 'con') else '')+ten, ts(p), V[p.tv], p.Ft, p.U4, lat)
    if G.bo == 'NhaVua':      # giữ đúng trần 90 nghìn tam giác: bớt vài sợi râu cuối danh sách
        du_ = sum(len(ra['T%d' % i]) for i in range(len(ds)))+sum(2*len(l['F']) for l in G.loc.values())-89990; n_ = max(0, -(-du_//24))*12; l = G.loc['rau']; l['F'] = l['F'][:len(l['F'])-n_]; l['V'], l['K'] = l['V'][:l['F'].max()+1], l['K'][:l['F'].max()+1]
    for ten, l in G.loc.items():
        so = l.get('dai', 'soi_toc'); F = l['F']; K = l['K']; q = {k: {} for k in np.unique(K[:, 0])}; [q[k].update(zip(M['%s_%d' % (so, k)].F.ravel().tolist(), M['%s_%d' % (so, k)].U4.reshape(-1, 2))) for k in q]; U4 = np.array([[q[K[v, 0]][K[v, 1]] for v in f] for f in F.tolist()]); ghi(ten, ts(M[so+'_0']), l['V'], F, U4, W=l.get('W'), ids=l.get('ids'), w=l.get('w'))
    ra['goc'] = G.V; ra['ten'] = np.array([d[0] for d in ds]); ra['slot'] = np.array([d[1] for d in ds]); np.savez_compressed(B.NPZ(G.bo), **ra); print('luu', B.NPZ(G.bo), os.path.getsize(B.NPZ(G.bo))//1024, 'KB', sum(len(ra['T%d' % i]) for i in range(len(ds))), 'tg')
import pickle
class Vo: pass
def luu_tam(G): q = {k: getattr(G, k) for k in ('bo', 'ds', 'nhan', 'doi', 'loc', 'V', 'con') if hasattr(G, k)}; pickle.dump({**q, 'ds': [p.__dict__ for p in q['ds']]}, open(B.TAM+G.bo+'.pkl', 'wb'))
def nap_tam(bo):
    G = Vo(); G.__dict__.update(pickle.load(open(B.TAM+bo+'.pkl', 'rb'))); ds = []
    for d in G.ds: p = Vo(); p.__dict__.update(d); ds.append(p)
    G.ds = ds; return G
if __name__ == '__main__':
    bo = A_[0]; t0 = time.time(); G = nap_tam(bo) if 'lai' in A_ else linh(bo) if bo.startswith('Linh') else vua() if bo == 'NhaVua' else ngua() if bo == 'Ngua' else None; 'lai' in A_ or luu_tam(G)
    for p in G.ds: print('  %-10s %-9s thap %6d tg, cao %7d, dao %d' % (p.ten, p.vl, len(tam(p.F))*(2 if p.guong else 1), 0 if p.cao is None else 2*len(p.cao[1]), p.dao.max()+1))
    if hasattr(G, 'loc'): print('  dat lai', len(G.nhan), sum(len(tam(F)) for _, _, F in G.nhan), {k: len(tam(l['F'])) for k, l in G.loc.items()}, 'TONG', sum(len(tam(p.F))*(2 if p.guong else 1) for p in G.ds if not p.bo)+sum(len(tam(F)) for _, _, F in G.nhan)+sum(len(tam(l['F'])) for l in G.loc.values()))
    print('dung', round(time.time()-t0), 's')
    if 'xuat' in A_:
        if bo == 'NhaVua': dong_goi(G, 'VuongMien')
        dong_goi(G, bo); luu_game(G)
    if 'thu' in A_: an = A_[A_.index('thu')+1:]; xem(G, [(.3, -1.2, 1.7, 0, -.05, 1.42, 34), (1.2, -.6, 1.6, 0, -.05, 1.42, 34)], False, B.TAM+bo+'_thu', an)
    if 'xem' in A_ and bo == 'NhaVua':
        q = next(p for p in G.ds if p.ten == 'dau').V.mean(0); print('dau', q)
        for i, c in enumerate((False, True)): xem(G, [(24.0, 0, 3.9, 26, 0, 3.45, 42), (24.6, -1.5, 4.1, 26, 0, 3.5, 40), (q[0]-.95, q[1]-.12, q[2]-.10, *(q+[0, 0, .03]), 30), (22.6, .9, 3.7, 26, 0, 3.2, 44)], c, B.TAM+bo+'_'+'tc'[i])
    elif 'xem' in A_ and bo == 'Ngua': [xem(G, [(-2.4, -.6, 2.4, .1, 0, .15, 50), (2.0, -1.8, 1.9, .2, .1, .15, 60), (1.3, 1.9, 1.1, .65, .9, .1, 40)], c, B.TAM+bo+'_'+'tc'[i]) for i, c in enumerate((False,))]
    elif 'xem' in A_: xem(G, [(0, -3.2, 1.2, 0, 0, .9, 36), (1.6, -2.4, 1.6, 0, 0, 1.0, 40), (.25, -.62, 1.62, 0, -.05, 1.6, 34)], False, B.TAM+bo+'_t', ('bao',) if len(A_) < 3 else ()); xem(G, [(0, -3.2, 1.2, 0, 0, .9, 36), (-1.8, 2.4, 1.5, 0, 0, 1.0, 40), (-.35, -.62, 1.66, 0, -.05, 1.6, 34)], True, B.TAM+bo+'_c', ('bao',) if len(A_) < 3 else ('toc', 'rau'))
