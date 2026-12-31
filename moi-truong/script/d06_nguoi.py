# -*- coding: utf-8 -*-
"""D06, D07: người chết dựng từ MPFB (MakeHuman, CC0). blender -b --factory-startup --python-exit-code 1 -P d06_nguoi.py [-- tên...]
Mỗi dáng: người cơ bản -> đồ (từ phần áo quần phụ trợ của MakeHuman) -> tạo dáng bằng xương -> ép sát đất -> fbx/TuSi/SM_Xac_*.fbx. Gốc lưới ở giữa hông chiếu xuống đất, đầu hướng +v."""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, numpy as np, addon_utils
from mathutils import Matrix, Vector, Quaternion, Euler
from mathutils.bvhtree import BVHTree
from d00_lib import *
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
G = lambda P: np.column_stack([-P[:, 1], P[:, 0], P[:, 2]])      # Blender -> (u, v, y) theo ngược hàm ra() của d00_lib.xuat
import bl_ext.user_default.mpfb as _mp; NET = os.path.dirname(_mp.__file__)+'/data/targets/expression/units/caucasian/'      # nét mặt: mí mắt khép, miệng hé
def nguoi(tuoi=.6, co=.68, beo=.5, cao=.55, seed=0, net=()):
    """người đứng, có xương; trả (V nghỉ, mặt, UV, nhóm, trọng số, xương)"""
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; m = TS.get_default_macro_info_dict(); m.update(gender=1., age=tuoi, muscle=co, weight=beo, height=cao, proportions=.6); m['race'] = dict(asian=0., caucasian=1., african=0.)
    b = HS.create_human(mask_helpers=False, macro_detail_dict=m); [TS.load_target(b, NET+t+'.target.gz', weight=w) for t, w in net]; r = HS.add_builtin_rig(b, 'game_engine'); dg = bpy.context.evaluated_depsgraph_get(); b.modifiers[0].show_viewport = False; dg.update(); e = b.evaluated_get(dg).to_mesh(); V = np.array([v.co[:] for v in e.vertices]); g = {x.index: x.name for x in b.vertex_groups}; nh = {}; W = {}
    for v in b.data.vertices:
        for q in v.groups:
            n = g[q.group]
            if n in r.data.bones: W.setdefault(n, []).append((v.index, q.weight))
            elif q.weight > .5: nh.setdefault(n, set()).add(v.index)
    uv = b.data.uv_layers.active.data; F = [(tuple(p.vertices), [tuple(uv[l].uv) for l in p.loop_indices]) for p in b.data.polygons]; M = {}
    for n, l in W.items(): a = np.zeros(len(V)); a[[i for i, _ in l]] = [w for _, w in l]; M[n] = a
    t = sum(M.values()); t[t == 0] = 1; M = {n: a/t for n, a in M.items()}; X = {q.name: (np.array(q.head_local), np.array(q.tail_local), q.parent.name if q.parent else None) for q in r.data.bones}; return dict(V=V, F=F, nh=nh, W=M, X=X)
def dang(N, xoay):
    """xoay: {xương: [(trục thế giới, độ), ...]} quay quanh đầu xương trong tư thế nghỉ, cộng dồn theo cây xương. Trả ma trận 4x4 mỗi xương"""
    T = {}
    def tinh(n):
        if n in T: return T[n]
        h, _, cha = N['X'][n]; A = tinh(cha) if cha else np.eye(4); R_ = Matrix.Identity(4)
        for truc, d in xoay.get(n, []): R_ = Matrix.Rotation(math.radians(d), 4, Vector(truc)) @ R_
        K = np.eye(4); K[:3, 3] = h; K2 = np.eye(4); K2[:3, 3] = -h; T[n] = A @ K @ np.array(R_) @ K2; return T[n]
    [tinh(n) for n in N['X']]; return T
def uon(N, V, T, W=None):
    W = W or N['W']; o = np.zeros_like(V); H = np.c_[V, np.ones(len(V))]
    for n, a in W.items(): i = np.nonzero(a)[0]; o[i] += (H[i]@T[n].T)[:, :3]*a[i, None] if len(i) else 0
    return o
def phap(V, T): n = np.zeros_like(V); f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); [np.add.at(n, T[:, k], f) for k in range(3)]; return n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
RG = np.random.default_rng(1016)
class Xac:
    nam = False      # xác nằm/ngồi trên đất: áp dụng ru()
    """gom các lớp ở tư thế nghỉ (tọa độ Blender), mỗi đỉnh có trọng số xương; dung() tạo dáng, ép đất, trả Luoi"""
    def __init__(s, N, ten): s.N, s.ten, s.lop = N, ten, []; nt = N['nh']; s.xg = list(N['X']); s.Wm = np.stack([N['W'].get(n, np.zeros(len(N['V']))) for n in s.xg], 1); s.dom = np.array(s.xg)[s.Wm.argmax(1)]; F = [f for f, _ in N['F'] if all(v in nt['body'] or v in nt['helper-tights'] for v in f)]; s.tree = BVHTree.FromPolygons([tuple(v) for v in N['V']], F); a = sorted(nt['helper-tights']); from mathutils.kdtree import KDTree; s.kd = KDTree(len(a)); [s.kd.insert(N['V'][q], q) for q in a]; s.kd.balance(); b = [q for q in nt['body'] if s.dom[q] in ('head', 'neck_01')]; s.kd2 = KDTree(len(b)); [s.kd2.insert(N['V'][q], q) for q in b]; s.kd2.balance()
    def them(s, V, T, U, m, W, mau=(0, 0, 1, .5), day=0.): s.lop.append([np.array(V, float), np.array(T, int), np.array(U, float), m, np.array(W), np.tile(mau, (len(V), 1)) if np.ndim(mau) == 1 else np.array(mau), day])
    def cat(s, nhom, chon, m, phong=.0, o=None, mau=(0, 0, 1, .5), sua=None, day=0.):
        """lấy các mặt của nhóm mà mọi đỉnh thỏa chon(i); phong: đẩy ra ngoài theo pháp tuyến (số hoặc hàm(vị trí, xương))"""
        N = s.N; g = N['nh'][nhom]; F = [(f, u) for f, u in N['F'] if all(v in g for v in f) and all(chon(v) for v in f)]; ix = sorted({v for f, _ in F for v in f}); k = {v: i for i, v in enumerate(ix)}; V = N['V'][ix].copy(); T = np.array([(k[f[0]], k[f[q]], k[f[q+1]]) for f, _ in F for q in range(1, len(f)-1)]); n = phap(V, T); c = np.array([phong(V[i], s.dom[v]) if callable(phong) else phong for i, v in enumerate(ix)]); V += n*c[:, None]
        if sua: V = np.array([sua(p, s.dom[v]) for p, v in zip(V, ix)])
        if o is None: U = np.array([(u[0], u[q], u[q+1]) for f, u in F for q in range(1, len(f)-1)])
        else:      # trụ: u quanh trục xương trội, v dọc; đủ cho vải lặp
            goc = {b: (N['X'][b][0], N['X'][b][1]-N['X'][b][0]) for b in s.xg}; nhb = lambda b: 'spine_01' if b.startswith(('spine', 'pelvis', 'clav', 'neck', 'head')) or nhom == 'helper-skirt' else b; q = []
            for f, _ in F:
                b = nhb(s.dom[f[0]]); h, t = goc[b]; t = np.array([0, 0, 1.]) if b == 'spine_01' else t/np.linalg.norm(t); a = np.cross(t, (0, 1., 0)); a /= np.linalg.norm(a); c_ = np.cross(t, a); P = N['V'][list(f)]-h; an = np.arctan2(P@c_, P@a); an = np.where(an-an[0] > np.pi, an-2*np.pi, np.where(an-an[0] < -np.pi, an+2*np.pi, an)); r = .16 if b == 'spine_01' else .07; w = np.stack([an*r/o, P@t/o], 1); q += [(w[0], w[i], w[i+1]) for i in range(1, len(f)-1)]
            U = np.array(q)
        s.them(V, T, U, m, s.Wm[ix], mau, day); return V, n
    def gan(s, V, dau=False): return np.array([s.Wm[(s.kd2 if dau else s.kd).find(p)[1]] for p in V])
    def luoi(s, f, nu, nv, m, o=.6, W=None, mau=(0, 0, 1, .5), dau=False, uv=None, day=0.):
        t = Luoi('t'); t.mat(f, nu, nv, m, o=o, uv=uv); V, T, U, _, _ = t.gop(); s.them(V, T, U, m, s.gan(V, dau) if W is None else np.tile(s.xuong(W), (len(V), 1)), mau, day)
    def xuong(s, n): a = np.zeros(len(s.xg)); a[s.xg.index(n)] = 1; return a
    def hinh(s, f, m, xuong, mau=(0, 0, 1, .5)):
        """f(Luoi): khối cứng gắn một xương"""
        t = Luoi('t'); f(t); V, T, U, M, C = t.gop()
        for i, n in enumerate(t.slot): k = M == i; s.them(V, T[k], U[k], n, np.tile(s.xuong(xuong), (len(V), 1)), C)
    @staticmethod
    def ru(ds, o=.04, xich=.085):
        """thân thể rủ xuống đất: trừ đi mặt đáy (điểm thấp nhất mỗi cột đứng, làm mượt) nên không phần nào treo lơ lửng"""
        P = np.concatenate(ds); a = P[:, :2].min(0)-6*o; n = np.ceil((P[:, :2].max(0)-a)/o).astype(int)+7; k = ((P[:, :2]-a)/o).astype(int); M = np.full(n, np.inf); np.minimum.at(M, (k[:, 0], k[:, 1]), P[:, 2]); c = np.isfinite(M); w = np.exp(-.5*(np.arange(-6, 7)*o/xich)**2)
        lam = lambda A: np.apply_along_axis(lambda r: np.convolve(r, w, 'same'), 1, np.apply_along_axis(lambda r: np.convolve(r, w, 'same'), 0, A)); G_ = lam(np.where(c, M, 0))/np.maximum(lam(c.astype(float)), 1e-9); o_ = []
        for p in ds: q = (p[:, :2]-a)/o-.5; i = np.floor(q).astype(int); f = q-i; g = sum(G_[i[:, 0]+x, i[:, 1]+y]*(f[:, 0] if x else 1-f[:, 0])*(f[:, 1] if y else 1-f[:, 1]) for x in (0, 1) for y in (0, 1)); o_.append(np.column_stack([p[:, :2], p[:, 2]-g]))
        return o_
    def dung(s, xoay, cuoi=None, dat_=True, lun=.0, mem=0):
        T_ = dang(s.N, xoay); A = np.stack([T_[n] for n in s.xg]); K = np.eye(4) if cuoi is None else np.array(cuoi); m = Luoi(s.ten); ds = []
        for V, T, U, vl, W, C, day in s.lop:
            H = np.c_[V, np.ones(len(V))]; P = np.einsum('ij,jkl,il->ik', W, A, H)[:, :3]; P = P@K[:3, :3].T+K[:3, 3]; ds.append(P)
        if dat_: ds = s.ru(s.ru(ds))
        elif s.nam:      # ngồi: chân rủ xuống sàn, thân hạ nguyên khối theo xương chậu để không méo
            chan = np.array([n.startswith(('thigh', 'calf', 'foot', 'ball')) for n in s.xg]); hong = s.xg.index('pelvis'); g = s.ru(ds); d = min((p[l[4][:, hong] > .5, 2].min() for p, l in zip(ds, s.lop) if (l[4][:, hong] > .5).any()))+.03
            ds = [np.column_stack([p[:, :2], p[:, 2]*(1-w)+q[:, 2]*w-d*(1-w)]) for p, q, w in zip(ds, g, (l[4][:, chan].sum(1) for l in s.lop))]
        if dat_:
            z = np.concatenate(ds)[:, 2]; z0 = np.percentile(z, 6)+lun; ds = [np.column_stack([p[:, :2], np.where(p[:, 2]-z0 < .02, .004+.016*np.exp(np.clip((p[:, 2]-z0-.02)/.05, -9, 0)), p[:, 2]-z0)]) for p in ds]
        for P, (V, T, U, vl, W, C, day) in zip(ds, s.lop):
            if day: n = phap(P, T); k = len(P); P2 = np.r_[P, P-n*day]; T2 = np.r_[T, T[:, ::-1]+k]; m.them(G(P2), T2, np.r_[U, U[:, ::-1]], vl, np.r_[C, C])
            else: m.them(G(P), T, U, vl, C)
        m.goc_sac = 180 if any('Hero' in l[3] for l in s.lop) else 60; return m
def MAU_THAN(V, tam_, r=.17, k=1.):
    """vết máu quanh vết thương: loang méo, chảy dài xuống; màu đỉnh R"""
    d = V-np.array(tam_); q = V*37+np.array(tam_)*90; nh = (np.sin(q[:, 0]*1.3+2*np.sin(q[:, 2]*.7))+np.sin(q[:, 2]*1.1+1.7*np.sin(q[:, 0]*.9))+.6*np.sin(q[:, 0]*3.1+q[:, 2]*2.3))/2.6; e = np.linalg.norm(d*np.where(d[:, 2:] < 0, [1.35, 1, .48], [1.2, 1, 1.15]), axis=1)/r*.95
    return np.column_stack([np.clip(k*(1.2-e+.38*nh), 0, 1), np.zeros(len(V)), np.ones(len(V)), np.full(len(V), .5)])
def la(d, *k): return any(d.startswith(q) for q in k)
def mac(x, ao='LdVaiNau', quan='LdVaiDen', giap=False, vay=.46, co=True, dai='LdDaThuoc', mau_o=None):
    """áo dài tới gối (hoặc giáp xích), quần, ủng, thắt lưng"""
    D, V = x.dom, x.N['V']; vl = 'LdGiap' if giap else ao; than = lambda i: la(D[i], 'spine', 'pelvis', 'clav', 'upperarm', 'lowerarm', 'neck') and V[i][2] > .93 and V[i][2] < 1.50; tay = lambda p, d: (.020+.018*(d.startswith('lowerarm'))) if d.startswith(('lower', 'upper')) else .017
    x.cat('body', lambda i: la(D[i], 'head', 'neck', 'hand', 'index', 'middle', 'pinky', 'ring', 'thumb') or (D[i].startswith('lowerarm') and abs(V[i][0]) > .42), 'LdNguoi', mau=(0, 0, 1, .5)); [x.cat(h, lambda i: True, 'LdNguoi', mau=(0, .0, .6, .5)) for h in ('helper-l-eye', 'helper-r-eye')]
    x.cat('helper-tights', lambda i: not la(D[i], 'spine', 'clav', 'upper', 'lower', 'hand', 'neck', 'head') and V[i][2] > .28 and V[i][2] < 1.05, quan, .006, o=.8, mau=(0, .1, .9, .4))
    x.cat('helper-tights', lambda i: la(D[i], 'calf', 'foot', 'ball') and V[i][2] < .40, 'LdDaThuoc', lambda p, d: .012+.012*(p[2] > .34), o=.7, mau=(0, .15, 1, .5))
    x.cat('helper-tights', than, vl, tay, o=.5 if giap else .8); x.cat('helper-skirt', lambda i: V[i][2] > vay, vl, .012, o=.5 if giap else .8, day=.006)
    for L_ in x.lop[-2:]: L_[5] = MAU_THAN(L_[0], mau_o or (.05, -.14, 1.22), .20)
    a = np.linspace(0, 2*np.pi, 33); P = []
    for t in a: d = Vector((math.sin(t), -math.cos(t), 0)); q = x.tree.ray_cast(Vector((0, -.02, 1.04))+d*.25, -d); P.append(np.array(q[0] if q[0] else (0, 0, 1.04))+np.array(d)*.034)
    P = np.array(P); x.luoi(lambda p, q: P[min(32, round(p*32))]+np.array([0, 0, .055*(q-.5)-.012*math.sin(p*6.28)]), 32, 1, dai, o=.5, W='spine_01', day=.008); x.hinh(lambda t: t.vat(hop8(-.035, .035, P[0][1]-.014, P[0][1]+.0, 1.005, 1.075), 'LdVang', b=.004), None, 'spine_01')
def non(x, kieu=0, mieng=True):
    """mũ sắt chóp nhọn có thanh che mũi, kiểu Norman"""
    h = x.N['X']['head'][0]; V = x.N['V'][list(x.N['nh']['scalp'])]; c = (V.min(0)+V.max(0))/2; a, b, z0, z1 = np.ptp(V[:, 0])/2+.022, np.ptp(V[:, 1])/2+.022, c[2]+.005, V[:, 2].max()+.075
    def f(p, q): t = 2*math.pi*p; k = (1-q**1.9)**.62; y = c[1]-b*k*math.cos(t); return (c[0]+a*k*math.sin(t), y, z0+(z1-z0)*q)
    x.luoi(f, 28, 9, 'LangSat', o=.5, W='head', mau=(0, .1, 1, .6), day=.004); x.hinh(lambda t: (t.ong([(c[0]+(a+.004)*math.sin(g), c[1]-(b+.004)*math.cos(g), z0) for g in np.linspace(0, 2*math.pi, 29)], .010, 'LdVang' if kieu else 'LangSat', 6, mau=(0, .3, 1, .5)), t.vat(hop8(-.013, .013, c[1]-b-.012, c[1]-b-.005, z0-.085, z0+.02), 'LangSat', b=.003), [t.ong([f(g, q) for q in np.linspace(0, .97, 8)], .008, 'LangSat', 5, mau=(0, .3, 1, .5)) for g in (0, .25, .5, .75)]), None, 'head')
def co_giap(x):
    """mũ trùm xích: bọc đầu, cổ, chừa mặt"""
    V, D = x.N['V'], x.dom; mat_ = lambda p: p[1] < -.075 and 1.585 < p[2] < 1.745 and abs(p[0]) < .062; x.cat('body', lambda i: la(D[i], 'head', 'neck', 'clav', 'spine_03') and V[i][2] > 1.42 and not mat_(V[i]), 'LdGiap', .013, o=.5)
def rau(x, dai_=.10,  vl='LdToc', toc=True, dai_toc=1.40, ra_=0., tran=(-.10, 1.72, .07)):
    V, D = x.N['V'], x.dom; m = [p for p in V[list(x.N['nh']['body'])] if 1.52 < p[2] < 1.80]; b = x.tree
    def f(p, q):
        g = (p-.5)*2.5; h = 1.615+.035*abs(math.sin(g))-.03*math.cos(g)*(0); d = Vector((math.sin(g), -math.cos(g), 0)); r = b.ray_cast(Vector((0, -.045, h))+d*.4, -d)[0]; r = np.array(r) if r else np.array((0, -.045, h))+np.array(d)*.08; w = 1-.75*q**1.4*abs(math.sin(g)); return (r[0]*w*(1+.25*math.sin(q*3)), r[1]-.012-(ra_*q**.8+.028*math.sin(math.pi*min(1, q*1.15)))*math.cos(g), r[2]-dai_*q*(.35+.65*math.cos(g)**2)+.004*math.sin(p*60))
    x.luoi(f, 26, 9, vl, W='head', uv=(0, 0, .5, .35), day=.018, mau=(0, 0, 1, .5)); x.luoi(lambda p, q: (.052*(2*p-1), (lambda r: r[1] if r else -.14)(b.ray_cast(Vector((.045*(2*p-1), -.5, 1.638)), Vector((0, 1, 0)))[0])-.012, 1.644-.020*q-.030*abs(2*p-1)**1.5), 10, 2, vl, W='head', uv=(.5, 0, .8, .06), day=.012)
    if toc: x.cat('helper-hair', lambda i: V[i][2] > dai_toc and not (V[i][1] < tran[0] and V[i][2] < tran[1] and abs(V[i][0]) < tran[2]), vl, .004, o=.5, day=.006); L_ = x.lop[-1]; L_[4] = np.tile(x.xuong('head'), (len(L_[0]), 1))*.6+x.gan(L_[0])*.4
def kiem(m, p, d, len_=(0, 0, 1), dai=.82, mau=.0):
    """kiếm Viking: p gốc lưỡi (sát chắn tay), d hướng mũi, len_ hướng bề rộng lưỡi; mau: máu trên lưỡi"""
    p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); w = np.array(len_, float); w -= (w@d)*d; w /= np.linalg.norm(w); n = np.cross(d, w); L_ = [(0, .026, .0032), (.55, .023, .0028), (.88, .017, .0022), (1, .001, .001)]; V, T = [], []
    for t, a, b in L_: c = p+d*dai*t; V += [c+w*a, c+w*a*.35+n*b, c+w*a*.0+n*b*.55, c-w*a*.35+n*b, c-w*a, c-w*a*.35-n*b, c-n*b*.55, c+w*a*.35-n*b]
    for i in range(3): T += [t for j in range(8) for t in ((i*8+j, i*8+(j+1) % 8, i*8+8+(j+1) % 8), (i*8+j, i*8+8+(j+1) % 8, i*8+8+j))]
    V, T = np.array(V), np.array(T); U = np.column_stack([(V-p)@w*2, (V-p)@d]); m.them(V, T, U[T], 'LangSat', np.column_stack([np.zeros(len(V)), np.full(len(V), .15), np.ones(len(V)), np.full(len(V), .8)]))
    q = lambda a, b, c: p+d*a+w*b+n*c; m.vat(np.array([q(a, b, c) for a in (-.022, .0) for b in (-.058, .058) for c in (-.013, .013)]), 'LdVang', b=.005); m.ong([q(-.022, 0, 0), q(-.065, 0, 0), q(-.115, 0, 0)], [.0145, .0165, .0135], 'LdDaThuoc', 8, det=.75); m.vat(np.array([q(a, b, c) for a in (-.128, -.115) for b in (-.042, .042) for c in (-.013, .013)]), 'LdVang', b=.004); [m.ong([q(-.126, b, 0), q(-.142, b, 0), q(-.152-.008*(b == 0), b, 0)], [.018, .017, .006], 'LdVang', 8, det=.7) for b in (-.026, 0, .026)]
# ---------------------------------------------------------------- nhà vua (theo ảnh: râu tóc bạc, áo choàng cổ lông, vương miện, áo dài sáng, đai chạm)
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NET_VUA = [('eye-left-closure', .85), ('eye-right-closure', .85), ('eyebrows-left-inner-up', .35), ('eyebrows-right-inner-up', .35), ('mouth-depression', .25)]
MAT_TAY_VIN = 3.328-L.NGAI[2]      # mặt đệm tay vịn của SM_NgaiVang
def vua_tho():
    """bản dựng thô, giữ để d14_goc lấy dáng và chỗ ngồi"""
    N = nguoi(tuoi=.86, co=.62, beo=.62, cao=.60, net=NET_VUA); x = Xac(N, 'SM_NhaVua'); V = N['V']; O = (.02, -.15, 1.24); mac(x, 'LdBao', 'LdVaiDen', vay=.10, mau_o=O); rau(x, .33, 'LdTocBac', True, 1.24, .10, (-.055, 1.785, .085)); s = x.N['nh']['scalp']; Q = V[list(s)]; c = (Q.min(0)+Q.max(0))/2; a, b, z = np.ptp(Q[:, 0])/2+.018, np.ptp(Q[:, 1])/2+.012, c[2]+.035
    # tay áo rộng, vạt áo choàng, cổ lông
    def vai_(p, q, r0=.085, r1=.33, day_=.05):
        g = 2*math.pi*p; r = r0+(r1-r0)*q; k = np.array((math.sin(g)*r*1.12, -math.cos(g)*r*.72-.02)); h = x.tree.ray_cast(Vector((k[0], k[1], 1.62)), Vector((0, 0, -1)))[0]; z_ = h[2] if h and h[2] > 1.05 else None
        if z_ is None or z_ < 1.52-q*.62: z_ = 1.50-.50*q**1.3
        return (k[0], k[1], min(z_, 1.52)+day_*(1-.5*q)+.012*math.sin(g*9+q*4)*q)
    x.luoi(vai_, 56, 10, 'LdLong', o=.55, day=.045, mau=(.1, 0, 1, .5))
    x.luoi(lambda p, q: (lambda g, k: np.array(vai_(p, 1.))+np.array((math.sin(g)*.05*q, -math.cos(g)*.03*q+.03*q, -.42*q))*k)(2*math.pi*p, .4+.6*abs(math.sin(math.pi*p))), 56, 6, 'LdVaiNau', o=.8, day=.012, mau=(.1, .1, 1, .3))
    x.hinh(lambda t: (t.xoay((c[0], c[1], z), [(1.0, 0), (1.03, .006), (1.0, .012), (1.0, .034), (1.03, .040), (1., .046)], 'LdVang', 40, eo=lambda g, h: a*math.sqrt(1/((math.cos(g))**2+(a/b)**2*math.sin(g)**2))-1), [t.ong([(c[0]+a*1.01*math.cos(g), c[1]+b*1.01*math.sin(g), z+.04), (c[0]+a*1.05*math.cos(g), c[1]+b*1.05*math.sin(g), z+.04+h*.6), (c[0]+a*1.03*math.cos(g), c[1]+b*1.03*math.sin(g), z+.04+h)], [.012, .016, .002], 'LdVang', 6) for g, h in ((2*math.pi*i/12, .055 if i % 3 == 0 else .03) for i in range(12))]), None, 'head')
    x.hinh(lambda t: ([t.vat(hop8(-.028, .028, -.205-.012*(i > 4), -.192-.012*(i > 4), 1.0-i*.062, 1.055-i*.062), 'LdVang' if i % 2 == 0 else 'LdDaThuoc', b=.004) for i in range(8)], t.xoay((.0, -.225, 1.33), [(.035, 0), (.035, .008), (.02, .014), (.001, .02)], 'LdVang', 14, truc=(0, -1, 0))), None, 'spine_01')
    D = {'spine_01': [(X_, 1)], 'spine_02': [(X_, 2), (Y_, 3)], 'spine_03': [(X_, 3), (Y_, 3)], 'neck_01': [(X_, 9), (Y_, 7)], 'head': [(X_, 12), (Y_, 9), (Z_, -8)], 'thigh_l': [(Y_, -7), (X_, -84)], 'thigh_r': [(Y_, 9), (X_, -82)], 'calf_l': [(X_, 74)], 'calf_r': [(X_, 86)], 'foot_l': [(X_, 8)], 'upperarm_l': [(Y_, 6.7), (X_, -49.6)], 'upperarm_r': [(Y_, -5.6), (X_, -42.3)], 'lowerarm_l': [(X_, 0), (Z_, -6.5)], 'lowerarm_r': [(X_, -.3), (Z_, -7)], 'hand_l': [(X_, 12.5)], 'hand_r': [(X_, 31.9)]}      # dò bằng máy: cẳng tay, bàn tay nằm trên mặt da tay vịn
    for k in ('index', 'middle', 'ring', 'pinky'): [D.__setitem__('%s_0%d_%s' % (k, i, b), [(X_, 26)]) for i in (1, 2, 3) for b in 'lr']
    u, v, y = L.NGAI; hx = N['X']['pelvis'][0]; K = np.array(Matrix.Rotation(math.radians(-90), 4, 'Z')); K[:3, :3] *= 1.13; K[:3, 3] = np.array([v+.12, -u, y+.2+.535+.11])-K[:3, :3]@hx; m = x.dung(D, K, dat_=False); z = L.NGAI[2]+MAT_TAY_VIN
    for i, V_ in enumerate(m.V):      # vải và da trong vùng tay vịn không lún qua mặt đệm: phủ lên trên
        k = (np.abs(V_[:, 0]) > .43) & (V_[:, 1] < v+.35) & (V_[:, 2] < z+.012) & (V_[:, 2] > z-.30); V_[k, 2] = z+.004+.008*np.exp(np.clip((V_[k, 2]-z)/.05, -9, 0))
    kiem(m, (.06, v-.60, y+1.33), (-.05, 1., -.11), dai=1.15); return m, x, D, K
def va_lo(T, U, nhieu):
    """vá lỗ nhỏ (kẽ ngón, lỗ mũi) do bước bỏ mặt khuất để lại; UV lấy theo mép lỗ, không chạm miệng lớn (cổ tay, mắt, cổ)"""
    e = {(int(f[k]), int(f[(k+1) % 3])): (i, k) for i, f in enumerate(T) for k in range(3)}; sau = {}
    for (a, b) in e:
        if (b, a) not in e: sau.setdefault(b, []).append(a)      # đi ngược mép để mặt vá cùng chiều
    dT, dU, xong = [], [], set(); uv = lambda a, b: U[e[(b, a)][0]][(e[(b, a)][1]+1) % 3]
    for a0 in list(sau):
        if a0 in xong or len(sau[a0]) != 1: continue
        v = [a0]
        while len(v) <= nhieu and len(sau.get(v[-1], ())) == 1 and sau[v[-1]][0] != a0: v.append(sau[v[-1]][0])
        if len(v) > nhieu or len(v) < 3 or sau.get(v[-1], [None])[0] != a0 or len(set(v)) != len(v): continue
        xong.update(v); q = np.array([uv(v[i], v[(i+1) % len(v)]) for i in range(len(v))])
        if np.ptp(q, axis=0).max() > .04: q[:] = q[0]
        for i in range(1, len(v)-1): dT.append([v[0], v[i], v[i+1]]); dU.append([q[0], q[i], q[i+1]])
    return (np.r_[T, np.array(dT, T.dtype)], np.r_[U, np.array(dU, U.dtype)]) if dT else (T, U)
def tu_npz(bo):
    """các mảnh lưới đã vẽ bằng Painter (d14_goc.py): [(tên, slot, V, T, UV, ids, w, W)], lưới người gốc"""
    Z = np.load(DVK+'/models/moi-truong/nguon/LauDai/LdHero_%s.npz' % bo); g = lambda k: Z[k] if k in Z else None
    va = lambda t, i: va_lo(Z['T%d' % i], Z['U%d' % i], 14 if t == 'tay' else 7) if t in ('tay', 'dau') and bo != 'NhaVua' else (Z['T%d' % i], Z['U%d' % i])
    return [(str(t), str(s), Z['V%d' % i], *va(str(t), i), g('I%d' % i), g('w%d' % i), g('W%d' % i)) for i, (t, s) in enumerate(zip(Z['ten'], Z['slot']))], Z['goc']
def vua():
    m = Luoi('SM_NhaVua'); r = np.random.default_rng(1042); tam_ = np.array([L.NGAI[1]-.10, -.03, L.NGAI[2]+1.07])
    for ten, slot, V, T, U, *_ in tu_npz('NhaVua')[0]:
        if ten == 'tay': k = V[T][..., 2].min(1) > L.NGAI[2]+.5; T, U = T[k], U[k]      # mảnh bàn chân trần lẫn trong đảo UV bàn tay, nằm dưới ủng
        C = np.tile((0, 0, 1, .5), (len(V), 1)).astype(float)
        if ten in ('rau', 'ria', 'long'): C[:, 0] = np.clip(1.15-np.linalg.norm((V-tam_)*[.5, 1, 1], axis=1)/.12, 0, .85)
        if ten in ('toc', 'toc_dinh', 'rau', 'ria', 'long', 'duoi'): k = {'duoi': 15, 'long': 4}.get(ten, 21); C[:, 3] = np.repeat(r.random(len(V)//k+1), k)[:len(V)]
        m.them(G(V), T, U, slot, C)
    m.goc_sac = 180; return m
# ---------------------------------------------------------------- lính chết: dáng + đồ
rt = lambda truc, d: np.array(Matrix.Rotation(math.radians(d), 4, truc))
NGUA, SAP = rt('X', -90), rt('X', 90); NGH = lambda d: rt('Y', d)@rt('X', -90)
def tay_nam(k=26): return {'%s_0%d_%s' % (n, i, b): [(X_, k)] for n in ('index', 'middle', 'ring', 'pinky') for i in (1, 2, 3) for b in 'lr'}
def T(**k): return {**tay_nam(), **{n: ([v] if isinstance(v[0], tuple) and not isinstance(v[0][0], tuple) and len(v) == 2 else list(v)) for n, v in k.items()}}
DANG = {      # tên: (ma trận nằm, xoay xương)
 'Ngua1': (NGUA, T(upperarm_l=((Y_, -38), (X_, 8)), upperarm_r=((Y_, -8), (X_, 6)), lowerarm_l=((X_, 30), (Z_, 10)), lowerarm_r=((X_, 8), (Z_, 45)), thigh_l=((Y_, -13), (X_, -4)), thigh_r=((Y_, 16), (X_, -34)), calf_r=((X_, 58), (Y_, 6)), head=((Z_, 38), (X_, 4)), foot_l=((X_, 24), (Z_, 22)), foot_r=((X_, 12), (Z_, -8)), spine_02=((Y_, 5), (Z_, 4)))),
 'Ngua2': (NGUA, T(upperarm_l=((Y_, -96), (X_, 6)), upperarm_r=((Y_, 34), (X_, 8)), lowerarm_l=((X_, 26), (Z_, -30)), lowerarm_r=((X_, 28), (Z_, 20)), thigh_l=((Y_, -26), (X_, 0)), thigh_r=((Y_, 6), (X_, 2)), calf_l=((X_, 12), (Y_, 22)), head=((Z_, -52), (X_, -6)), foot_l=((X_, 26), (Z_, 34)), foot_r=((X_, 28), (Z_, -26)), spine_01=((Y_, -7),), spine_03=((Y_, -6),))),
 'Ngua3': (NGUA, T(upperarm_l=((Y_, 26), (X_, -26)), upperarm_r=((Y_, -30), (X_, -30)), lowerarm_l=((X_, 6), (Z_, -72)), lowerarm_r=((X_, 4), (Z_, 66)), thigh_l=((Y_, -5), (X_, -10)), thigh_r=((Y_, 9), (X_, 0)), calf_l=((X_, 22),), head=((Z_, 18), (X_, 8)), foot_l=((X_, 22), (Z_, 24)), foot_r=((X_, 26), (Z_, -30)))),
 'Ngua4': (rt('Y', 14)@NGUA, T(upperarm_l=((Y_, -64), (X_, 20)), upperarm_r=((Y_, 70), (X_, 4)), lowerarm_l=((X_, 34), (Z_, 24)), lowerarm_r=((X_, 20), (Z_, 24)), thigh_l=((Y_, -30), (X_, -22)), thigh_r=((Y_, 2), (X_, -14)), calf_l=((X_, 48), (Y_, 12)), calf_r=((X_, 30),), head=((Z_, 58), (Y_, 8)), foot_l=((X_, 16),), foot_r=((X_, 26), (Z_, -12)), spine_02=((Z_, 10),))),
 'Sap1': (SAP, T(upperarm_l=((Y_, -100), (X_, -6)), upperarm_r=((Y_, -18), (X_, 8)), lowerarm_l=((X_, 34), (Z_, 6)), lowerarm_r=((X_, 40), (Z_, 20)), thigh_l=((Y_, -10), (X_, 3)), thigh_r=((Y_, 24), (X_, -8)), calf_r=((X_, 10), (Y_, -34)), head=((Z_, 62), (X_, -12)), neck_01=((X_, -10),), foot_l=((X_, 58),), foot_r=((X_, 52), (Z_, -30)))),
 'Sap2': (SAP, T(upperarm_l=((Y_, -52), (X_, 0)), upperarm_r=((Y_, 88), (X_, -4)), lowerarm_l=((X_, 36), (Z_, -46)), lowerarm_r=((X_, 36), (Z_, 10)), thigh_l=((Y_, -34), (X_, -10)), thigh_r=((Y_, 4), (X_, 4)), calf_l=((X_, 6), (Y_, 48)), head=((Z_, -66), (X_, -10)), neck_01=((X_, -12),), foot_l=((X_, 50),), foot_r=((X_, 60),), spine_02=((Y_, 9),))),
 'Sap3': (SAP, T(upperarm_l=((Y_, 30), (X_, 24)), upperarm_r=((Y_, -34), (X_, 20)), lowerarm_l=((X_, 40), (Z_, 6)), lowerarm_r=((X_, 42), (Z_, -4)), thigh_l=((Y_, -7), (X_, 2)), thigh_r=((Y_, 10), (X_, 2)), head=((Z_, 58), (X_, -14)), neck_01=((X_, -8),), foot_l=((X_, 60),), foot_r=((X_, 60), (Z_, 16)))),
 'Nghieng1': (NGH(72), T(upperarm_l=((Y_, 58), (X_, -14)), upperarm_r=((Y_, -18), (X_, -46)), lowerarm_l=((X_, -30), (Z_, -30)), lowerarm_r=((X_, -10), (Z_, 26)), thigh_l=((X_, -58), (Y_, -4)), thigh_r=((X_, -38), (Y_, 2)), calf_l=((X_, 74),), calf_r=((X_, 60),), head=((X_, 18), (Y_, 8)), spine_01=((X_, 12),), spine_02=((X_, 10),), spine_03=((X_, 12),), foot_l=((X_, 24),), foot_r=((X_, 24),))),
 'Nghieng2': (NGH(-68), T(upperarm_l=((Y_, -10), (X_, -30)), upperarm_r=((Y_, 60), (X_, -22)), lowerarm_l=((X_, -46), (Z_, -20)), lowerarm_r=((X_, 10), (Z_, 14)), thigh_l=((X_, -20), (Y_, -4)), thigh_r=((X_, -66), (Y_, 4)), calf_l=((X_, 34),), calf_r=((X_, 80),), head=((X_, 6), (Y_, -14)), spine_02=((X_, 10), (Y_, -5)), foot_l=((X_, 30),), foot_r=((X_, 20),))),
 'Ngoi1': (rt('X', -14), T(thigh_l=((Y_, -12), (X_, -72)), thigh_r=((Y_, 16), (X_, -74)), calf_l=((X_, 4), (Y_, -6)), calf_r=((X_, 44),), spine_01=((X_, 6),), spine_02=((X_, 10), (Y_, 6)), spine_03=((X_, 10), (Y_, 5)), neck_01=((X_, 18), (Y_, 10)), head=((X_, 24), (Y_, 14), (Z_, -14)), upperarm_l=((Y_, 18), (X_, 10)), upperarm_r=((Y_, -14), (X_, 14)), lowerarm_l=((X_, 24), (Z_, -28)), lowerarm_r=((X_, 20), (Z_, 10)), foot_l=((X_, 16), (Z_, 20)), foot_r=((X_, 6), (Z_, -14)))),
 'Ngoi2': (rt('X', -10), T(thigh_l=((Y_, -26), (X_, -80)), thigh_r=((Y_, 6), (X_, -74)), calf_l=((X_, 60),), calf_r=((X_, 2),), spine_01=((X_, 10),), spine_02=((X_, 14), (Y_, -8)), spine_03=((X_, 14), (Y_, -8)), neck_01=((X_, 20), (Y_, -14)), head=((X_, 20), (Y_, -16), (Z_, 10)), upperarm_l=((Y_, 14), (X_, -10)), upperarm_r=((Y_, -26), (X_, -4)), lowerarm_l=((X_, 6), (Z_, -44)), lowerarm_r=((X_, 28), (Z_, -8)), foot_r=((X_, 20), (Z_, -24)))),
}
for n in ('1', '2', '3', '4'):      # treo cổ: buông thõng, đầu gục lệch, mũi chân chúc xuống
    s_ = 1 if n in '13' else -1; sau = n in '12'; DANG['Treo'+n] = (rt('X', 3), T(neck_01=((Y_, 16*s_), (X_, 14)), head=((Y_, 26*s_), (X_, 22), (Z_, -12*s_)), spine_02=((Y_, 3*s_),), upperarm_l=((Y_, 34 if sau else 38), (X_, 22 if sau else 2)), upperarm_r=((Y_, -34 if sau else -38), (X_, 22 if sau else 4)), lowerarm_l=((X_, 40), (Z_, -46 if sau else -8)), lowerarm_r=((X_, 40), (Z_, 46 if sau else 8)), thigh_l=((Y_, 2), (X_, -3)), thigh_r=((Y_, -2), (X_, 4-6*(n == '3'))), calf_l=((X_, 7),), calf_r=((X_, 12),), foot_l=((X_, 44), (Z_, 8)), foot_r=((X_, 48), (Z_, -8))))
DO = {      # tên xác: (dáng, đồ, thân, vết máu)
 'A': ('Ngua1', dict(ao='LdVaiDo', giap=True), 'non', (.02, -.16, 1.18)), 'B': ('Sap1', dict(ao='LdVaiXanh'), 'toc', (.0, .10, 1.25)), 'C': ('Nghieng1', dict(ao='LdVaiNau'), 'rau', (.06, -.14, 1.10)), 'D': ('Ngua2', dict(ao='LdVaiLuc'), 'rau', (-.05, -.15, 1.28)), 'E': ('Sap2', dict(ao='LdVaiDo', giap=True), 'giap', (-.06, .1, 1.2)), 'F': ('Ngoi1', dict(ao='LdVaiDo', giap=True), 'non', (.03, -.16, 1.12)), 'G': ('Ngua3', dict(ao='LdVaiVang'), 'non', (0, -.16, 1.15)), 'H': ('Nghieng1', dict(ao='LdVaiXanh', giap=True), 'giap', (.05, -.14, 1.2)), 'I': ('Sap3', dict(ao='LdVaiNau'), 'rau', (.04, .1, 1.2)), 'K': ('Ngua1', dict(ao='LdVaiDen', giap=True), 'non', (.08, -.14, 1.1)), 'L': ('Ngoi2', dict(ao='LdVaiLuc'), 'non', (-.04, -.16, 1.1)), 'M': ('Ngua2', dict(ao='LdVaiDo', giap=True), 'giap', (0, -.16, 1.3)), 'N': ('Sap1', dict(ao='LdVaiXanh', giap=True), 'non', (.05, .1, 1.15)), 'O': ('Ngua3', dict(ao='LdBao'), 'toc', (.03, -.16, 1.2)),
 'TreoA': ('Treo1', dict(ao='LdBao'), 'bao', (0, -.16, 1.2)), 'TreoB': ('Treo2', dict(ao='LdVaiNau'), 'rau', (.05, -.16, 1.1)), 'TreoC': ('Treo3', dict(ao='LdVaiXanh'), 'bao', (.05, -.16, 1.1)), 'TreoD': ('Treo4', dict(ao='LdVaiDo', giap=True), 'giap', (0, -.16, 1.1))}
def dau_(x, k):
    if k == 'non': co_giap(x); non(x, int(RG.integers(2)))
    if k == 'giap': co_giap(x)
    if k == 'toc': x.cat('helper-hair', lambda i: x.N['V'][i][2] > 1.50 and not (x.N['V'][i][1] < -.10 and x.N['V'][i][2] < 1.72 and abs(x.N['V'][i][0]) < .07), 'LdToc', .003, o=.5, day=.006); x.lop[-1][4] = np.tile(x.xuong('head'), (len(x.lop[-1][0]), 1))
    if k == 'rau': rau(x, .11, 'LdToc', True, 1.50, .02)
    if k == 'bao':      # trùm bao bố che mặt
        c = x.N['X']['head'][0]; x.luoi(lambda p, q: (lambda g, r: (r*math.sin(g)*(1+.06*math.sin(g*5+q*7)), c[1]-.02-r*1.12*math.cos(g)*(1+.05*math.sin(g*7+q*5)), 1.815-.36*q))(2*math.pi*p, .118*min(1, (q*5)**.5)*(1 if q < .6 else 1-.38*((q-.6)/.4)) if q > .001 else .001), 30, 14, 'LdBao', o=.6, W='head', mau=(.15, .1, 1, .5), day=.004)
MAU_AO = dict(LdVaiDo='Do', LdVaiXanh='Xanh', LdVaiNau='Nau', LdVaiLuc='Luc', LdVaiDen='Den', LdVaiVang='Vang', LdBao='Bao')
CAN = dict(non=('dau', 'mat', 'trum', 'mu', 'vanh_mu', 'gan_mu0', 'gan_mu1', 'song_mui'), giap=('dau', 'mat', 'trum'), toc=('dau', 'mat', 'toc'), rau=('dau', 'mat', 'toc', 'rau'), bao=('bao',))
_npz = {}
def linh(ten):
    """lưới và UV từ d14_goc: đổi vóc dáng theo người mới, tạo dáng, ép đất; mọi xác cùng đồ dùng chung texture"""
    dg, do, k, o = DO[ten]; h = sum(map(ord, ten)); kh = .30+.55*((h*13) % 10)/9; N = nguoi(tuoi=.45+.3*((h*7) % 10)/10, co=.6+.03*(h % 6), beo=.42+.03*(h % 7), cao=.48+.02*(h % 7), net=[('eye-left-closure', kh), ('eye-right-closure', min(1, kh+.1)), ('mouth-open', .12*(h % 3)*(k in ('toc', 'rau')))]); x = Xac(N, 'SM_Xac_'+ten); bo = 'LinhGiap' if do.get('giap') else 'LinhVai'; r = np.random.default_rng(h)
    for b in dict.fromkeys((bo, 'LinhGiap' if k in ('non', 'giap') else bo)):
        if b not in _npz: _npz[b] = tu_npz(b)
        ds, V0 = _npz[b]; dl = N['V']-V0; 
        for t, slot, V, T, U, I, w, W in ds:
            dau = t in CAN[k]
            if dau and b != ('LinhGiap' if k in ('non', 'giap') else bo): continue
            if not dau and (b != bo or t in sum(CAN.values(), ())): continue
            P = V+np.einsum('ij,ijk->ik', w, dl[I]); W_ = np.einsum('ij,ijk->ik', w, x.Wm[I]) if W is None else W; C = MAU_THAN(P, o, .22) if t in ('than_ao', 'vay', 'dai', 'duoi_dai') else np.tile((0, 0, 1, .5), (len(P), 1)).astype(float)
            if t in ('dau', 'trum', 'mu', 'toc', 'rau', 'bao') and h % 3 == 0: C[:, 0] = MAU_THAN(P, P[len(P)//3 if t != 'dau' else np.argmax(P[:, 2]-3*P[:, 1])], .085, .85)[:, 0]
            if t in ('toc', 'rau'): C[:, 3] = np.repeat(r.random(len(P)//18+1), 18)[:len(P)]
            if t == 'rau': n_ = max(0, sum(len(T_) for q, _, _, T_, *_ in ds if q != 'bao')+(400 if ten.startswith('Treo') else 0)-24990); n_ = -(-n_//20)*20; T, U = T[np.r_[n_//2:len(T)//2, len(T)//2+n_//2:len(T)]], U[np.r_[n_//2:len(U)//2, len(U)//2+n_//2:len(U)]]      # trần 25 nghìn tam giác: bớt vài sợi râu thấp nhất
            x.lop.append([P, T, U, slot.replace('_Vai', '_'+MAU_AO[do.get('ao', 'LdVaiNau')]), W_, C, 0.])
    if ten.startswith('Treo'):      # thòng lọng: vòng quanh cổ, dây thẳng lên 1,2 m; gốc lưới = đầu dây
        K, D = DANG[dg]; K = K.copy(); K[:3, :3] *= 1.06; m = x.dung(D, K, dat_=False); c = x.N['X']['neck_01'][0]; A = dang(N, D)['neck_01']; q = G((K@A@np.array([*c, 1.]))[None, :3])[0]+[0, 0, .05]; tr = q+[-.075, 0, .10]; m.ong([q+[.085*math.cos(t), .075*math.sin(t), .025*math.cos(t+math.pi)] for t in np.linspace(0, 2*math.pi, 17)], .014, 'LdBao', 7); m.ong([tr-[0, 0, .1], tr, tr+[0, 0, .14]], [.024, .027, .022], 'LdBao', 8); m.ong([tr, tr+[0, 0, .6], tr+[.0, 0, 1.4]], .013, 'LdBao', 7); g = tr+[0, 0, 1.4]; m.V = [v-g for v in m.V]; return m
    K, D = DANG[dg]; K = K.copy(); K[:3, :3] *= 1.06; x.nam = True; m = x.dung(D, K, dat_=not dg.startswith('Ngoi'))
    if dg.startswith('Ngoi'):
        z = np.concatenate(m.V)[:, 2]; z0 = 0.; m.V = [np.column_stack([v[:, :2], np.maximum(v[:, 2]-z0, .004)]) for v in m.V]
    c = np.concatenate(m.V)[:, :2]; c = (c.min(0)+c.max(0))/2 if not dg.startswith('Ngoi') else np.array([np.concatenate(m.V)[:, 0].min(), 0.]); m.V = [v-[c[0], c[1], 0] for v in m.V]; return m      # xác ngồi: gốc ở lưng, tựa vào tường
def main():
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; import d00_lib; d00_lib.FBX = os.environ.get('DVK_FBX', d00_lib.FBX)      # DVK_FBX: xuất thử ra chỗ khác
    if not a or 'SM_NhaVua' in a: print('XAC', 'SM_NhaVua', xuat(vua(), 'LauDai'))
    for t in DO:
        if a and t not in a and '*' not in a: continue
        q = xuat(linh(t), 'TuSi'); print('XAC', t, q['tam_giac'], q['hop'], flush=True)
if __name__ == '__main__' and 'thu' in sys.argv:
    N = nguoi(); [print('NHOM', n, len(s), [round(float(x), 2) for x in (*N['V'][list(s)].min(0), *N['V'][list(s)].max(0))]) for n, s in N['nh'].items() if n in ('body', 'helper-tights', 'helper-skirt', 'helper-hair', 'scalp', 'helper-l-eye')]; print('SUM', min(sum(N['W'].values())[list(N['nh']['helper-skirt'])]), {k: round(float(v[list(N['nh']['helper-skirt'])].sum())) for k, v in N['W'].items() if v[list(N['nh']['helper-skirt'])].sum() > 1})
if __name__ == '__main__' and 'thu' not in sys.argv: main()
