# -*- coding: utf-8 -*-
"""D04: tường đá chi tiết của lâu đài bằng SDF của a17_02_geom (cùng viên đá, cùng texture với thành cũ).
<python venv có numpy scipy scikit-image fast-simplification> d04_tuong.py <thư mục npz> [tên mảnh...]
Mỗi mặt tường của bo_cuc chia thành mảnh, mỗi mảnh một npz; d04_ghep.py gắn va chạm và xuất FBX."""
import os, sys, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, a17_02_geom as A
from a17_02_geom import Mesh, Look, Sdf, Kit, wallmesh, noise, smooth, Rx, Ry, Rz
from d00_lib import L, MAT, dau_tuong, thap_cao, MAI
NG2 = L.NG/2; THAP = {('v', -22), ('h', 28), ('h', 18), ('v', -8)}
class Nhin(Look):
    """Rêu, vết nước chỉ ở ngoài trời; trong nhà chỉ còn bụi, muội. Quanh lỗ bắn ám khói."""
    def __init__(s, h, k, seed): super().__init__(1.0, .62, ledges=[(9.3, 1.2), (14.1, 1.4), (23.6, 1.6)], seed=seed, up=.7, fk=.55); s.h, s.k = h, k
    def __call__(s, p, n, cav, rnd=0.):
        C = super().__call__(p, n, cav, rnd); u, v, y = p[:, 0], p[:, 1], p[:, 2]; tr = np.zeros(len(p), bool)
        for q in L.PHONG:      # trong nhà: nằm trong một phòng, lùi khỏi mặt ngoài
            if q[0] == 'ngam': continue
            y0, y1 = L.TANG[q[2]]-.4, L.TANG[q[3]]+L.H1; m = .45; tr |= (u > q[4]-m) & (u < q[6]+m) & (v > q[5]-m) & (v < q[7]+m) & (y > y0) & (y < y1)
        ngoai = np.zeros(len(p), bool); a = u if s.h == 'h' else v; b = v if s.h == 'h' else u
        for (t, h, k), ds in L.tuong().items():
            if (h, k) != (s.h, s.k): continue
            hs = -1 if L.phong_o(*(((ds[0][0]+.5), k-.5) if h == 'h' else (k-.5, ds[0][0]+.5)), t) is None else 1
            for a0, a1, ng in ds:
                if ng: m_ = (a0+a1)/2; hs = -1 if L.phong_o(*((m_, k-.5) if h == 'h' else (k-.5, m_)), t) is None else 1; ngoai |= (a > a0-.8) & (a < a1+.8) & (y > L.TANG[t]-.4) & (y < L.TANG[t]+L.H1) & ((b-k)*hs > .4)
        tr &= ~ngoai; C[:, 0] = np.where(tr, C[:, 0]*.12, C[:, 0]); C[:, 3] = np.where(tr, C[:, 3]*.15, C[:, 3])
        d = L.vo(s.h, s.k, a, y); C[:, 1] = np.clip(C[:, 1]+.75*np.exp(-np.maximum(d, 0)/.7)*(.7+.35*noise(p, 1.1, 8)), 0, 1); return C
def huong_ngoai(h, k, a, t):
    q = lambda e: L.phong_o(*((a, k+e) if h == 'h' else (k+e, a)), t); return -1 if q(-.5) is None else 1
def mep(h, k):
    """Hàm giữ tường: dương = còn. Gồm lỗ bắn, tháp gãy, đỉnh lởm chởm."""
    def f(x, y, z):
        a = x if h == 'h' else y; b = np.minimum(L.vo(h, k, a, z), 3.)
        if (h, k) in THAP:
            u, v = (a, np.full_like(a, k)) if h == 'h' else (np.full_like(a, k), a); m = (v > 17.2) & (u < -7.2) & (z > (24.2 if (h, k) == ('v', -8) else 14.6)); b = np.where(m, np.minimum(b, thap_cao(np.clip(u, -22, -8), np.clip(v, 18, 28))+.7*np.sin(a*1.9)+.4*np.sin(a*4.3+1)-z), b)
        return b
    return f
def hop(S, h, k, a0, a1, d0, d1, y0, y1): S.add(*((a0, a1, k+d0, k+d1) if h == 'h' else (k+d0, k+d1, a0, a1)), y0, y1)
def khoet(S, h, k, c, w, y0, y1, d0, d1):
    """Khoét vòm tròn: rộng w, chân y0, đỉnh y1."""
    r = w/2; X = S.X if h == 'h' else S.Y; B = S.Y if h == 'h' else S.X; sp = y1-r; q = np.maximum(np.where(S.Z > sp, np.hypot(X-c, S.Z-sp)-r, np.abs(X-c)-r), y0-S.Z); S.d = np.maximum(S.d, -np.maximum(q, np.abs(B-k-(d0+d1)/2)-(d1-d0)/2))
def vanh(K, h, k, c, w, y0, y1, mat, sg, th=.26, dp=.34, nho=.05, bau=True, res=.2):
    """Vành đá quanh lỗ. mat: khoảng từ tim tường tới mặt, sg: phía."""
    r = w/2; sp = y1-r; n = max(5, round(math.pi*(r+th/2)/.34)); n += 1-n % 2; tam = k+sg*(mat+nho-dp/2); D = (dp,)
    def da(a, y, kt, g=0.):
        R = (Ry(-math.degrees(g)) if h == 'h' else Rx(math.degrees(g))) if g else None; ct, sz = ((a, tam, y), (kt[0], dp, kt[1])) if h == 'h' else ((tam, a, y), (dp, kt[0], kt[1])); K.b(ct, sz, rot=R, r=.025, res=res, chips=1, cd=.05)
    for i in range(n):
        g = math.pi*(i+.5)/n; q = r+th/2+(.03 if i % 2 else 0); da(c+q*math.cos(g), sp+q*math.sin(g), (th+(.06 if i % 2 else 0), math.pi/n*(r+th/2)-.012), g)
    m = max(1, round((sp-y0)/.38)); hh = (sp-y0)/m
    for s in (-1, 1):
        for i in range(m): x = th*(1.45 if i % 2 else .95); da(c+s*(r+x/2), y0+(i+.5)*hh, (x, hh-.012))
    if bau: da(c, y0-.09, (w+2*th+.1, .18))
TRU = {('h', 0): [(-12, 23), (-6, 23.2), (6, 23.2), (12, 13.6), (-18, 9.), (18, 9.)], ('h', 28): [(8.6, 23), (14.2, 13.4), (-14, 13.4), (-18.2, 20)], ('v', -22): [(10, 13.4), (18, 17), (26, 24)], ('v', 22): [(10, 13.4), (18, 13.4), (6, 9)]}
MANH = {('h', 0): [-22.75, -12.02, -2.02, 8.75, 22.75], ('h', 28): [-22.75, -15.02, -8.02, .02, 8.75, 22.75], ('h', 8): [-22.75, -8.02, 22.75], ('h', 18): [-22.75, 0, 22.75], ('v', -22): [-.8, 14.02, 28.8], ('v', -8): [-.8, 8.02, 18.02, 28.8], ('v', 8): [-.8, 9.02, 18.02, 28.8], ('v', 22): [-.8, 14.02, 28.8]}
def ds_manh():
    o = []
    for h, k in MAT:
        M = MANH.get((h, k), [-22.75, 22.75] if h == 'h' else [-.8, 28.8])
        for i, (a, b) in enumerate(zip(M, M[1:])): o.append(('SM_LauDai_Tuong_%s%s%d' % (h, 'm' if k < 0 else '', abs(k))+('' if i == 0 else '_%s' % 'BCDE'[i-1]), h, k, a, b))
    return o
def manh(ten, h, k, A0, A1, out, hh=.05):
    t0 = time.time(); T = L.tuong(); hop_, cua, cs = [], [], []
    for t in range(6):
        ds = T.get((t, h, k), [])
        for i, (a, b, ng) in enumerate(ds):
            d = L.NG if ng else L.TR; p = a if i and ds[i-1][1] == a else dau_tuong(h, k, a, 0, d); q = b if i+1 < len(ds) and ds[i+1][0] == b else dau_tuong(h, k, b, 1, d); hop_.append((p, q, -d/2, d/2, L.TANG[t]-.3 if t else -.5, L.TANG[t]+4.5+.02)); 
    if (h, k) in THAP: p, q = ((-22.7, -7.3) if k == 28 else (-21.42, -8.58)) if h == 'h' else ((17.3, 27.42) if k == -22 else (17.3, 27.42)); hop_.append((p, q, -.6, .6, 24. if (h, k) == ('v', -8) else 14., 35.))
    hoi = [(m[1:3] if m[7] == 'v' else m[3:5], m[5], m[6]) for m in MAI if (h == 'h') == (m[7] == 'v') and k in ((m[3], m[4]) if m[7] == 'v' else (m[1], m[2])) and not (k == 8 and m[0] in ('SW', 'SE')) and not (k == -8)]
    hop_ = [r for r in hop_ if r[1] > A0 and r[0] < A1]; hoi = [r for r in hoi if r[0][1] > A0 and r[0][0] < A1]
    if not hop_: return None
    a0, a1 = max(A0, min(r[0] for r in hop_)), min(A1, max(r[1] for r in hop_)); y1 = max([r[5] for r in hop_]+[r[2] for r in hoi]); tru = [(c, z) for c, z in TRU.get((h, k), []) if a0 < c < a1]; m = .16; dr = .72+(.42 if (h, k) in TRU else 0)
    if (h, k) in THAP: y1 = min(y1, 34.6)
    lo, hi = ((a0-m, k-dr-m, -.45), (a1+m, k+dr+m, y1+m)) if h == 'h' else ((k-dr-m, a0-m, -.45), (k+dr+m, a1+m, y1+m)); S = Sdf(lo, hi, hh)
    # mảnh giữa: khối chạy quá mép lưới nên không có mặt bịt lộ
    for r in hop_: hop(S, h, k, max(r[0], a0-1 if r[0] < a0 else r[0]), r[1], *r[2:])
    for (p, q), yb, yt in hoi:
        X = S.X if h == 'h' else S.Y; B = S.Y if h == 'h' else S.X; c = (p+q)/2; doc = (yt-yb)/((q-p)/2); f = 1/math.hypot(1, doc); g = np.maximum(np.maximum((S.Z-yt+.32+doc*np.abs(X-c))*f, yb-.6-S.Z), np.abs(B-k)-.45); S.d = np.minimum(S.d, g)
    look = Nhin(h, k, 700+abs(k)*3+(h == 'v')); K = Kit(ten, look, 900+abs(hash_(ten)) % 500); K.dec = .62; giu = mep(h, k); K.keep = lambda x, y, z: giu(x, y, z)-.15
    for c, z in tru: s = huong_ngoai(h, k, c+.01, 0 if z < 23.5 else 0); d = sorted((s*.5, s*(.7+.32))); hop(S, h, k, c-.62, c+.62, *d, -.5, z-.5); d = sorted((s*.5, s*(.7+.16))); hop(S, h, k, c-.62, c+.62, *d, z-.6, z)
    trong = lambda c: A0-.01 <= c <= A1
    for t, hu, u, v, w, cao in L.CUA:
        kk, c = (v, u) if hu == 'h' else (u, v)
        if (hu, kk) != (h, k) or not (A0-w < c < A1+w): continue
        khoet(S, h, k, c, w, L.TANG[t]-.02, L.TANG[t]+cao, -1.2, 1.2); ng = next((q[2] for q in T[(t, h, k)] if q[0] <= c < q[1]), False)
        if trong(c): [vanh(K, h, k, c, w, L.TANG[t], L.TANG[t]+cao, (L.NG if ng else L.TR)/2, s, th=.42 if t == 0 and k == 0 else .3, bau=False) for s in (-1, 1)]
    for t, hu, kk, c, y0, w, y1_ in L.cua_so():
        if (hu, kk) != (h, k) or not (A0-w < c < A1+w): continue
        s = huong_ngoai(h, k, c, t); khoet(S, h, k, c, w, y0, y1_, -1.2, 1.2); khoet(S, h, k, c, w*1.7, y0-.1, y1_+w*.3, *sorted((-s*.25, -s*1.2)))
        if trong(c): vanh(K, h, k, c, w, y0, y1_, .7, s, th=.22 if w < 1.2 else .34)
    # gờ đá ngang ở từng tầng, mặt ngoài
    for t in range(1, 6):
        for p, q, ng in T.get((t-1, h, k), []):
            if not ng: continue
            p, q = max(p-.7, a0), min(q+.7, a1); s = huong_ngoai(h, k, (max(p, a0)+min(q, a1))/2, t-1); y = L.TANG[t]-.42
            if q-p > .5: K.row(p, q, (lambda a, b, s=s, y=y: (a, b, *sorted((k+s*.45, k+s*.80)), y, y+.24)) if h == 'h' else (lambda a, b, s=s, y=y: (*sorted((k+s*.45, k+s*.80)), a, b, y, y+.24)), .95, res=.3, r=.03)
    dt = sum((min(r[1], a1)-max(r[0], a0))*(r[5]-r[4]) for r in hop_)*2; wallmesh(K.ms, look, S, int(min(62000, max(5000, dt*68))), keep=giu, seed=abs(k) % 3, var=2 if h == 'v' else 1, missing=.004, islands=False)
    np.random.seed(1); K.finish(out); bo = bo_lo_lung(os.path.join(out, ten+'.npz')); print('MANH', ten, 'tg', K.ms.tris()-bo, 'lo lung bo', bo, '%.0fs' % (time.time()-t0), flush=True)
def bo_lo_lung(f):
    """Bỏ cụm đá không chạm vào tường: gom các mảnh liền gần nhau dưới 9 cm, cụm nhỏ hơn 1,6 m thì xóa. Trả số tam giác đã bỏ."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; from scipy.spatial import cKDTree
    d = dict(np.load(f)); V, T = d['V'], d['T'].astype(int); K_ = np.unique(np.round(V/.0005).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); n = K_.max()+1; E = K_[T]; g = lambda a, b, m: cc(coo_matrix((np.ones(len(a)), (a, b)), (m, m)), directed=False)[1]
    lb = g(np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 2]], n)[E[:, 0]]; P = V[T]; q = np.concatenate([P.mean(1), P[:, 0], (P[:, 0]+P[:, 1])/2, (P[:, 1]+P[:, 2])/2, (P[:, 2]+P[:, 0])/2]); l5 = np.tile(lb, 5); lon = np.bincount(lb).argmax(); m = lb.max()+1
    nho = l5 != lon; A_, B_ = [], []; dd, _ = cKDTree(q[~nho]).query(q[nho], distance_upper_bound=.09); k = np.unique(l5[nho][np.isfinite(dd)]); A_.append(k); B_.append(np.full(len(k), lon))
    con = nho & ~np.isin(l5, k)
    if con.any(): t = cKDTree(q[con]); pr = t.query_pairs(.09, output_type='ndarray'); lc = l5[con]; A_.append(lc[pr[:, 0]]); B_.append(lc[pr[:, 1]]); dk, jk = cKDTree(q[nho & np.isin(l5, k)]).query(q[con], distance_upper_bound=.09) if np.isin(l5, k).any() else (np.full(con.sum(), np.inf), None); ok = np.isfinite(dk); A_.append(lc[ok]); B_.append(np.full(ok.sum(), lon))
    c = g(np.concatenate(A_), np.concatenate(B_), m)[lb]; giu = np.ones(len(T), bool)
    for i in np.unique(c):
        if i == c[lb == lon][0]: continue
        w = c == i; giu[w] = np.linalg.norm(np.ptp(P[w].reshape(-1, 3), axis=0)) > 1.6
    if giu.all(): return 0
    d['T'], d['UV'], d['M'] = d['T'][giu], d['UV'][giu], d['M'][giu]; np.savez(f, **d); return int((~giu).sum())
def hash_(s): return sum(ord(c)*31**i for i, c in enumerate(s)) % 99991
def tuong_chan(ten, out, hh=.06):
    """tường chắn sân thượng, hai tháp góc; mặt trước thiếu một mảng do đá bắn"""
    t0 = time.time(); look = Look(1.3, .7, ledges=[(24.9, 1.5)], seed=77, up=1.4, fk=.8); K = Kit(ten, look, 1042); K.dec = .7; f = mep('h', 0); giu = lambda x, y, z: np.where(y < 1.4, f(x, y, z), 3.); K.keep = lambda x, y, z: giu(x, y, z)-.12; S = Sdf((-8.95, -1.75, 23.5), (9.75, 29.75, 29.7), hh); y0 = 23.6
    for a, b, c, d in ((-8.0, 8.7, -.68, -.12), (8.12, 8.68, -.6, 28.6), (-8.0, 8.7, 28.12, 28.68), (-8.68, -8.12, 8.2, 17.6)): S.add(a, b, c, d, y0, 25.05)
    ds = lambda a, b: [(p, p+.92) for p in np.arange(a, b-.9, 1.62)]
    for p, q in ds(-7.8, 6.3): K.merlon(S, p, q, -.70, -.10, 25., 25.95, low=K.g.random() < .2); K.merlon(S, p, q, 28.1, 28.7, 25., 25.95, low=K.g.random() < .2)
    for p, q in ds(1.9, 26.2): K.merlon(S, 8.1, 8.7, p, q, 25., 25.95, low=K.g.random() < .2)
    for p, q in ds(9., 17.4): K.merlon(S, -8.7, -8.1, p, q, 25., 25.95, low=K.g.random() < .3)
    for v in (0, 28):
        S.add(6.5, 9.5, v-1.5, v+1.5, 23.6, 28.4)
        for a in (6.5, 7.65, 8.8): K.merlon(S, a, a+.7, v-1.5, v-1.0, 28.4, 29.3, low=K.g.random() < .2); K.merlon(S, a, a+.7, v+1.0, v+1.5, 28.4, 29.3, low=K.g.random() < .2)
        [K.merlon(S, *x, v-.35, v+.35, 28.4, 29.3) for x in ((6.5, 7.), (9., 9.5))]; S.cut(6.9, 9.1, v-1.1, v+1.1, 28.1, 29.6)
    wallmesh(K.ms, look, S, 56000, keep=giu, seed=2, var=1, missing=.006, islands=False); K.finish(out); bo = bo_lo_lung(os.path.join(out, ten+'.npz')); print('MANH', ten, K.ms.tris()-bo, '%.0fs' % (time.time()-t0), flush=True)
def chay(a):
    try: tuong_chan(a[0], a[-1]) if a[0] == 'SM_LauDai_TuongChan' else manh(*a)
    except Exception: import traceback; print('HONG', a[0], traceback.format_exc(), flush=True)
if __name__ == '__main__':
    from multiprocessing import Pool
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); ds = [(*m, out) for m in ds_manh()+[('SM_LauDai_TuongChan',)] if not sys.argv[2:] or m[0] in sys.argv[2:]]
    with Pool(min(4, len(ds))) as p: p.map(chay, ds, chunksize=1)
