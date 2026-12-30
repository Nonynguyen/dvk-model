# -*- coding: utf-8 -*-
"""L04/L05: bộ mô-đun dựng nhà cháy, dùng chung cho 15 nhà (l04_nha.py ghép).
Hệ trục như l02: x dọc mặt nhà, y lên, z ra phố, thuận tay phải. Mọi mảnh là một túi (đỉnh, mặt) riêng để kiểm lơ lửng.
KhoiGhi ghi lại từng lời gọi công thức của l02 (tường, sàn, thang…) nên l02 đổi số thì phần nhìn thấy đổi theo."""
import os, sys, math, random, inspect
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
sys.path[:0] = [DVK+'/pipeline/lang', DVK+'/models/moi-truong/script']; sys.dont_write_bytecode = True
import numpy as np, bo_cuc as L, l02_khoi_tho as T
from mathutils.geometry import delaunay_2d_cdt
A_ = lambda *v: np.array(v, float)
def dv(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-9)
muot = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
def nhieu(P, lam, hat=0):
    """Nhiễu giá trị 3D, -1..1, bước sóng lam (mét)."""
    P = np.asarray(P, float)/lam+hat*17.31+400; i = np.floor(P).astype(np.int64); f = P-i; f = f*f*(3-2*f); o = 0
    for c in range(8):
        d = np.array([c >> 2 & 1, c >> 1 & 1, c & 1]); q = i+d; h = (q[..., 0]*73856093 ^ q[..., 1]*19349663 ^ q[..., 2]*83492791) & 0xffffffff; h = (h ^ (h >> 13))*1274126177 & 0xffffffff; h = h ^ (h >> 16)
        o = o+(h % 65536)/32767.5*np.prod(np.where(d, f, 1-f), -1)
    return o-1

# ---------------------------------------------------------------- ghi lại công thức l02
class KhoiGhi(T.Khoi):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.ev, s._sau, s._cha, s._nc = [], 0, None, ''
def _ghi(ten):
    goc = getattr(T.Khoi, ten); ky = inspect.signature(goc)
    def f(s, *a, **k):
        b = ky.bind(s, *a, **k); b.apply_defaults(); p = dict(b.arguments); p.pop('s'); p.update(p.pop('k', {})); i0 = len(s.ds); ev = None
        if s._sau == 0 or ten == 'tuong': ev = dict(loai=ten, p=p, cha=s._cha if s._sau else None, nc=s._nc); s.ev.append(ev)
        cu = s._cha; s._cha = ev if ten == 'nha' else cu; s._sau += 1
        try: goc(s, *a, **k)
        finally: s._sau -= 1; s._cha = cu
        if ev: ev['k'] = s.ds[i0:]
    return f
for _t in ('hop', 'xoay', 'dai', 'tron', 'tuong', 'nha', 'san', 'lan_can', 'thang', 'keo'): setattr(KhoiGhi, _t, _ghi(_t))
def _nc(ten):
    goc = getattr(T, ten)
    def f(k, *a, **q):
        k._nc = ten
        try: goc(k, *a, **q)
        finally: k._nc = ''
    setattr(T, ten, f)
_nc('mong'); _nc('chan_cua'); T.Khoi = KhoiGhi
def cong_thuc(ma):
    b = L.nha(ma); g = L.luoi_nha(b); b['san'] = float(L.cao(g[:, 0], g[:, 1]).max())+.15; k, d = T.CT[ma](b); song = {id(q[0]) for q in k.ds}
    for e in k.ev: e['song'] = [q for q in e['k'] if id(q[0]) in song]
    return b, k, d

# ---------------------------------------------------------------- hình cơ bản
def _hop24():
    """Khối 6 mặt vát cạnh: 24 đỉnh, 26 mặt. Góc c = bit x,y,z; đỉnh 3c+k nằm trên mặt trục k."""
    g = [A_(*(1 if c >> (2-k) & 1 else -1 for k in range(3))) for c in range(8)]; P = np.array([[g[c]*[1 if j == k else .8 for j in range(3)] for k in range(3)] for c in range(8)]).reshape(24, 3); F = []
    for k in range(3):
        for s in (0, 1): F.append([3*c+k for c in range(8) if (c >> (2-k) & 1) == s])
        o = [j for j in range(3) if j != k]
        for a in (0, 1):
            for b in (0, 1): F.append([3*c+j for c in range(8) if (c >> (2-o[0]) & 1) == a and (c >> (2-o[1]) & 1) == b for j in o])
    F += [[3*c, 3*c+1, 3*c+2] for c in range(8)]; R = []
    for f in F:
        q = P[f]; m = q.mean(0); n = dv(m); u = dv(q[0]-m); v = np.cross(n, u); R.append(tuple(np.array(f)[np.argsort(np.arctan2((q-m)@v, (q-m)@u))]))
    return R
F24 = _hop24(); F24T = [f[::-1] for f in F24]
F8 = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; F8T = [f[::-1] for f in F8]
def goc8(x0, x1, y0, y1, z0, z1): return np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
def quay(ry=0, rx=0, rz=0):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])@np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def cach_doan(P, A, B):
    """Khoảng cách từ các điểm P tới các đoạn A-B (2D): ma trận (điểm, đoạn)."""
    P, A, B = np.atleast_2d(P).astype(float), np.atleast_2d(A).astype(float), np.atleast_2d(B).astype(float); d = B-A; t = np.clip(((P[:, None]-A)*d).sum(-1)/np.maximum((d*d).sum(-1), 1e-12), 0, 1); return np.linalg.norm(P[:, None]-A-d*t[..., None], axis=2)
def trong(P, V):
    x, y = P[:, 0:1], P[:, 1:2]; a, b = V, np.roll(V, -1, 0); d = b[:, 1]-a[:, 1]; d = np.where(abs(d) < 1e-12, 1e-12, d); return (((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0]-a[:, 0])*(y-a[:, 1])/d+a[:, 0])).sum(1) % 2 == 1
def khoang(ok, us):
    """Các khoảng liền nhau của us có ok đúng."""
    o, a = [], None
    for i, k in enumerate(ok):
        if k and a is None: a = i
        if a is not None and (not k or i == len(ok)-1): j = i if k else i-1; o.append((us[a], us[j])) if j > a else 0; a = None
    return o

class Nha:
    """Gom mảnh. chay: cháy nền của mảnh 0..1; L: tọa độ riêng để trải UV (mét); goc: mảnh gốc nằm trên đất."""
    def __init__(s, ten, hat=1): s.ten, s.m, s.r, s.duong, s.tk, s.dam_h = ten, [], random.Random(hat*7+1), [], False, .2      # tk: nhà lớn, bớt chi tiết nhỏ
    def u(s, a, b): return a+(b-a)*s.r.random()
    def co(s, p): return s.r.random() < p
    def them(s, V, F, mat, L=None, chay=.25, reu=0., goc=False, lech=True, loai='', tho=False):
        V = np.asarray(V, float); s.m.append(dict(tho=tho, V=V, F=F, mat=mat, L=V if L is None else np.asarray(L, float), chay=chay, reu=reu, goc=goc, o=(s.r.random()*3, s.r.random()*3) if lech else (0, 0), loai=loai))
    # --- khối
    def da8(s, P, mat='Da', e=.03, **k):
        """Khối 8 góc bất kỳ, vát cạnh e."""
        P = np.asarray(P, float); V = np.empty((24, 3))
        for c in range(8):
            d = [P[c ^ (4 >> j)]-P[c] for j in range(3)]; d = [q/max(np.linalg.norm(q), 1e-6)*min(e, np.linalg.norm(q)*.35) for q in d]
            for i in range(3): V[3*c+i] = P[c]+sum(d[j] for j in range(3) if j != i)
        t = np.linalg.det(np.array([P[4]-P[0], P[2]-P[0], P[1]-P[0]])) > 0; s.them(V, F24 if t else F24T, mat, **k)
    def lat(s, P, mat='Da', e=.018, **k):
        """Phiến lát: như da8 nhưng bỏ mặt đáy chìm dưới đất. P theo thứ tự goc8."""
        P = np.asarray(P, float); c = P[[2, 3, 7, 6]]; m = c.mean(0); V = np.vstack([P[[0, 1, 5, 4]], c-[0, e, 0], c+(m-c)/np.maximum(np.linalg.norm(m-c, axis=1, keepdims=True), 1e-6)*e*1.4]); F = [(8, 9, 10, 11)]+[(i+4*t, (i+1) % 4+4*t, (i+1) % 4+4*t+4, i+4*t+4) for t in (0, 1) for i in range(4)]; t = np.linalg.det(np.array([P[4]-P[0], P[2]-P[0], P[1]-P[0]])) > 0; s.them(V, F if t else [f[::-1] for f in F], mat, **k)
    def da(s, c, kt, mat='Da', R=None, xo=.12, e=.035, **k):
        """Viên đá méo tâm c, cỡ kt, xo: méo theo tỉ lệ cỡ."""
        P = goc8(-.5, .5, -.5, .5, -.5, .5)*kt; P = P+np.array([[s.u(-xo, xo) for _ in range(3)] for _ in range(8)])*kt; L_ = P.copy(); P = P@R.T if R is not None else P; s.da8(P+np.asarray(c, float), mat, e, **k)
    def hop(s, x0, x1, y0, y1, z0, z1, mat='Da', e=.03, xo=.0, **k): s.da8(goc8(x0, x1, y0, y1, z0, z1)+(np.array([[s.u(-xo, xo) for _ in range(3)] for _ in range(8)]) if xo else 0), mat, e, **k)
    def ong(s, p, q, sec, mat='GoDam', n=2, cong=0., dau=('', ''), tl=None, up=(0, 1, 0), xu=.03, chay=.3, **k):
        """Thanh có tiết diện sec (k điểm, ngược kim đồng hồ), n đoạn. dau: '' phẳng, 'chay' vuốt nhọn than, 'gay' xơ gãy. tl: tỉ lệ tiết diện theo dài."""
        p, q = np.asarray(p, float), np.asarray(q, float); dl = np.linalg.norm(q-p)
        if dl < .02: return
        a = (q-p)/dl; b = np.cross(up, a); b = dv(b) if np.linalg.norm(b) > .05 else dv(np.cross((0, 0, 1) if abs(a[2]) < .8 else (1, 0, 0), a)); c = np.cross(a, b); sec = np.asarray(sec, float); m = len(sec); t = list(np.linspace(0, 1, n+1)); w = [1.]*(n+1); co = max(np.ptp(sec, 0))
        if tl is not None: w = [float(tl(x)) for x in t]
        for i, d in ((0, dau[0]), (1, dau[1])):
            if d == 'chay':
                g = min(.3, co*1.4/dl); T_ = [g*.45, g] if i == 0 else [1-g, 1-g*.45]; t[(1 if i == 0 else -1):(1 if i == 0 else -1)] = T_
                if i == 0: w[0] *= .3; w[1:1] = [.68*w[1], w[1]]
                else: k_ = w[-2]; w[-1] *= .3; w[-1:-1] = [k_, .68*k_]
        V, L_, F = [], [], []; pha = s.r.random()*6
        for i, (x, y) in enumerate(zip(t, w)):
            o = cong*math.sin(math.pi*x)+(s.u(-xu, xu)*co*.5 if 0 < i < len(t)-1 else 0); y *= 1+s.u(-xu, xu)
            for j, (sb, sc) in enumerate(sec):
                x_ = x*dl+(s.u(-.5, .5)*co*.8 if (i == 0 and dau[0] == 'gay') or (i == len(t)-1 and dau[1] == 'gay') else 0); V.append(p+a*x_+b*sb*y+c*(sc*y)+A_(0, -abs(o) if cong else o, 0)*(1 if cong else .6)); L_.append((x_, sb, sc))
        for i in range(len(t)-1):
            for j in range(m): F.append((i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j))
        e = (len(t)-1)*m
        if 'gay' in dau or m > 8:
            for i0, x, dd, r_ in ((0, 0, dau[0], 1), (e, dl, dau[1], 0)):
                o = len(V); V.append(np.mean(V[i0:i0+m], 0)+a*(s.u(-.3, .6)*co*(-1 if r_ else 1) if dd == 'gay' else 0)); L_.append((x, 0, 0)); F += [(o, i0+(j+1) % m, i0+j) if r_ else (o, i0+j, i0+(j+1) % m) for j in range(m)]
        else: F += [tuple(range(m-1, -1, -1)), tuple(range(e, e+m))]
        s.them(V, F, mat, L_, chay=chay, tho=True, **k)
    def thanh(s, p, q, w=.18, h=.2, mat='GoDam', be=.18, **k):
        """Xà vuông vát cạnh: w ngang, h đứng."""
        x, y = w/2, h/2; e = min(w, h)*be; s.ong(p, q, [(x, -y+e), (x, y-e), (x-e, y), (-x+e, y), (-x, y-e), (-x, -y+e), (-x+e, -y), (x-e, -y)], mat, **k)
    def van(s, p, q, w=.22, t=.045, mat='VanGo', n=1, **k): s.ong(p, q, [(w/2, -t/2), (w/2, t/2), (-w/2, t/2), (-w/2, -t/2)], mat, n=n, **{'xu': .02, **k})
    def cot(s, p, q, r=.15, mat='GoDam', canh=8, **k): s.ong(p, q, [(r*math.cos(2*math.pi*i/canh), r*math.sin(2*math.pi*i/canh)) for i in range(canh)], mat, **k)
    # --- tấm phẳng/cong có lỗ
    def phien(s, vien, lo, day, f, mat, buoc=.45, xu=.018, be=.035, chay=.2, giua=1, lech=False, w0=0., vien2=True, **k):
        """Tấm dày: vien (u,v) ngược kim đồng hồ, lo: các lỗ. f: (u,v,w)->xyz thuận tay phải. Hai mặt gợn, mép vát."""
        def chia(P, ngan):
            P = np.asarray(P, float); o = []
            for a, b in zip(P, np.roll(P, -1, 0)): d = np.linalg.norm(b-a); o += [a+(b-a)*i/m for m in [max(1, math.ceil(d/ngan))] for i in range(m)] if d > 1e-4 else []
            return np.array(o)
        dt = lambda P: .5*float(np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]))
        V0 = chia(vien, buoc*.9); V0 = V0 if dt(V0) > 0 else V0[::-1]; H = []
        for q in lo: q = chia(q, buoc*.7); H.append(q if dt(q) < 0 else q[::-1])      # lỗ thuận kim: lòng tấm luôn ở bên trái
        vg = [V0]+H; A, B = np.vstack(vg), np.vstack([np.roll(v, -1, 0) for v in vg]); la = lambda P: trong(P, V0) & ~np.any([trong(P, h) for h in H] or [np.zeros(len(P), bool)], 0)
        thut = []
        for v in vg:
            d = np.roll(v, -1, 0)-np.roll(v, 1, 0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); thut.append(v+np.column_stack([-d[:, 1], d[:, 0]])*be)
        thut = np.vstack(thut)[:None if vien2 else 0]; thut = thut[la(thut) & (cach_doan(thut, A, B).min(1) > be*.7)]; lo_, hi = V0.min(0), V0.max(0)
        X, Y = np.meshgrid(np.arange(lo_[0]+buoc/2, hi[0], buoc), np.arange(lo_[1]+buoc/2, hi[1], buoc)); G = np.column_stack([X.ravel(), Y.ravel()]); G = G+np.array([[s.u(-.25, .25)*buoc, s.u(-.25, .25)*buoc] for _ in G]).reshape(-1, 2)
        if len(G): G = G[la(G)]
        if len(G): G = G[cach_doan(G, A, B).min(1) > be+buoc*.22]
        P = np.vstack([A, thut, G]) if len(G) else np.vstack([A, thut]); E, i = [], 0
        for v in vg: E += [(i+j, i+(j+1) % len(v)) for j in range(len(v))]; i += len(v)
        R = delaunay_2d_cdt([tuple(p) for p in P], E, [], 0, 1e-5, True); Q = np.array([tuple(p) for p in R[0]]); D = np.array(R[2]); 
        if not len(D): return
        D = D[la(Q[D].mean(1))]; x = Q[D]; ar = (x[:, 1, 0]-x[:, 0, 0])*(x[:, 2, 1]-x[:, 0, 1])-(x[:, 1, 1]-x[:, 0, 1])*(x[:, 2, 0]-x[:, 0, 0]); D = D[abs(ar) > 1e-7]; ar = ar[abs(ar) > 1e-7]; D[ar < 0] = D[ar < 0][:, ::-1]
        # cạnh biên lấy từ chính lưới tam giác nên không hở
        cnt = {}
        for t in D.tolist():
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): cnt[(a, b)] = 1
        bi = [(a, b) for a, b in cnt if (b, a) not in cnt]; bs = sorted({a for q in bi for a in q}); n = len(Q); on = np.zeros(n, bool); on[bs] = True; e = np.where(on, be*.8, 0)
        q3 = np.column_stack([Q, np.zeros(n)]); f1, f2 = nhieu(q3+[0, 0, s.r.random()*50], .55)*xu+nhieu(q3+3, 2.6, 2)*xu*1.2, nhieu(q3+[0, 0, 60+s.r.random()*50], .55)*xu+nhieu(q3+3, 2.6, 2)*xu*1.2
        U = [np.column_stack([Q, w0+day/2-e+f1]), np.column_stack([Q, w0-day/2+e+f2])]; F = [tuple(t) for t in D.tolist()]+[(c+n, b+n, a+n) for a, b, c in D.tolist()]; m = len(bs); vt = {b: i for i, b in enumerate(bs)}; tang = [np.array(bs)]; o = 2*n
        for g in range(giua):
            w = 1-2*(g+1)/(giua+1); U.append(np.column_stack([Q[bs]+np.array([[s.u(-.3, .3)*be, s.u(-.3, .3)*be] for _ in bs]), np.full(m, w0+w*(day/2-be))])); tang.append(np.arange(o, o+m)); o += m
        tang.append(np.array(bs)+n)
        for t0, t1 in zip(tang, tang[1:]): F += [(int(t0[vt[b]]), int(t0[vt[a]]), int(t1[vt[a]]), int(t1[vt[b]])) for a, b in bi]
        U = np.vstack(U); s.them(f(U), F, mat, U, chay=chay, lech=lech, **k)

def khung(O, e, cong=None):
    """Hàm đổi (u,v,w) sang xyz: gốc O, u theo e (nằm ngang), v lên, w = e x lên."""
    O, e = np.asarray(O, float), dv(e); n = np.cross(e, (0, 1, 0)); return lambda P: O+np.asarray(P, float)[..., 0:1]*e+np.asarray(P, float)[..., 1:2]*A_(0, 1, 0)+np.asarray(P, float)[..., 2:3]*n
def khung_tron(x, z, r, y0):
    def f(P): P = np.asarray(P, float); a = P[..., 0]/r; R = r+P[..., 2]; return np.stack([x+np.sin(a)*R, y0+P[..., 1], z+np.cos(a)*R], -1)
    return f

# ---------------------------------------------------------------- dáng lỗ cửa
def dang_lo(u0, u1, v0, v1, kieu='vuong', cao=None, N=5):
    """Đường viền lỗ từ (u0,v0) lên, vòng qua đỉnh, xuống (u1,v0). kieu: vuong, nhon (vòm nhọn), cung (vòm thấp)."""
    W = u1-u0; h = W/2; m = (u0+u1)/2
    if kieu == 'vuong': return [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
    dinh = v1+(cao if cao is not None else .3 if kieu == 'nhon' else .1); ha = min(dinh-v0-.15, max(h*1.15, min(.5, h*2)) if kieu == 'nhon' else W*.2); c = dinh-ha; P = [(u0, v0)]; N = 2 if W < .3 else N
    if kieu == 'nhon' and ha >= h*1.4: R = (h*h+ha*ha)/(2*h); a1 = math.asin(min(1, ha/R)); T_ = [(u0+R-R*math.cos(a1*i/N), c+R*math.sin(a1*i/N)) for i in range(N+1)]
    elif kieu == 'nhon': T_ = [(u0+h*x, c+ha*(.42*math.sqrt(max(0, 1-(1-x)**2))+.58*x)) for x in ((i/N)**1.6 for i in range(N+1))]
    else: T_ = [(u0+h*i/N, c+ha*(1-(1-i/N)**2)) for i in range(N+1)]
    return P+T_+[(2*m-a, b) for a, b in T_[-2::-1]]+[(u1, v0)]

# ---------------------------------------------------------------- tường
class Tuong:
    """Một bức tường của l02 sau khi đọc: khung tọa độ, chiều cao từng cột, lỗ, khoảng đổ."""
    def __init__(s, ev, b):
        p = ev['p']; s.ev, s.day, s.y0, s.h, s.do_, s.m = ev, p['day'], p['y0'], p['h'], p['do_'], p['m']; s.tron = ev['loai'] == 'tron'; s.dau = p.get('dau', 0); cot = {}; s.mat = ''
        if s.tron:
            s.x, s.z, s.r, n = p['x'], p['z'], p['r'], p['n']; s.dl = 2*math.pi*s.r; s.y0 = p['y0']; s.f = khung_tron(s.x, s.z, s.r, s.y0); s.ngoai = 1; w = s.dl/n; s.lech = w/2; s.lo, H = [], []
            song = {id(q[0]) for q in ev['song']}
            for i in range(n): lo = 2.4 if i in p['ho'] else 0; H.append(None)
            for q in ev['k']:
                c = q[0].mean(0); i = round(math.atan2(c[0]-s.x, c[2]-s.z)/(2*math.pi)*n) % n; H[i] = float(q[0][:, 1].max()-s.y0) if id(q[0]) in song else 0.
            s.cot = [(((i+.5)*w) % s.dl, H[i] if H[i] is not None else 0., i) for i in range(n)]; s.w = w
            s.lo = [((i+.5)*w-.82, (i+.5)*w+.82, -.1, 2.35) for i in p['ho'] if H[i]]; s.vo = [((i)*w, (i+1)*w, 0.) for i in range(n) if not H[i]]; f0 = s.f; s.f = lambda P: f0(np.asarray(P, float)-[w/2, 0, 0])
            s.xs, s.cs = zip(*sorted((u, h) for u, h, i in s.cot if h)); s.n = A_(0, 0, 1); s.e = A_(1, 0); s.a = A_(s.x, s.z); return
        a, c = A_(p['x0'], p['z0']), A_(p['x1'], p['z1']); s.dl = float(np.linalg.norm(c-a)); e = (c-a)/s.dl; s.a, s.e = a, e; s.O = A_(a[0], s.y0, a[1]); s.f = khung(s.O, (e[0], 0, e[1])); n = np.cross((e[0], 0, e[1]), (0, 1, 0)); s.n = n; m = (a+c)/2; ch = ev['cha']; s.mat = ''
        if ch: q = ch['p']; t = m-A_(q['x'], q['z']); s.ngoai = 1 if n[0]*t[0]+n[2]*t[1] > 0 else -1; s.mat = ('r' if t[0] > 0 else 'l') if abs(e[1]) > .5 else ('f' if t[1] > 0 else 'b'); s.ch = q
        else: t = m-A_(0, 0); s.ngoai = 1 if n[0]*t[0]+n[2]*t[1] > 0 else -1
        for q in ev['k']:
            P = q[0]; uu = (P[:, [0, 2]]-a)@e; k = (round(uu.min(), 3), round(uu.max(), 3)); cot.setdefault(k, [0, 0]); con = any(q[0] is r[0] for r in ev['song']); cot[k][0] = max(cot[k][0], float(P[:, 1].max()-s.y0)); cot[k][1] |= con
        lo = [q for q in p['lo']]; s.lo, s.vo = [], []; tl = []
        for (ua, ub), (H, con) in sorted(cot.items()):
            m_ = (ua+ub)/2; o = next((q for q in lo if q[0]-.01 <= ua and ub <= q[1]+.01), None)
            if not con: s.vo.append((ua, ub, 0.))
            elif o and H < o[3]+.02: pass
            else: tl.append((m_, min(1., H/s.prof(m_))))
        s.xs, s.cs = zip(*tl) if tl else ((0., s.dl), (1., 1.))
        for q in lo:
            tren = [H for (ua, ub), (H, con) in cot.items() if q[0]-.01 <= ua and ub <= q[1]+.01 and H > q[3]+.12]
            if tren and q[3] < 8: s.lo.append(tuple(q))
            else: s.vo.append((q[0], q[1], max(0., q[2])))
    def prof(s, u): return s.h+s.dau*(1-abs(2*np.asarray(u, float)/s.dl-1)) if s.dau else np.asarray(u, float)*0+s.h
    def dinh(s, u, vo=True):
        """Chiều cao còn lại tại u."""
        u = np.asarray(u, float)
        if s.tron: h = np.interp(u, s.xs, s.cs, period=s.dl)
        else: h = s.prof(np.clip(u, 0, s.dl))*np.interp(u, s.xs, s.cs)
        for a, b, v1, v2 in s.lo: h = np.where((u > a-.25) & (u < b+.25), np.maximum(h, v2+.42), h)
        if vo:
            for a, b, v in s.vo: h = np.where((u > a) & (u < b), v, h)
        return h if h.ndim else float(h)
    def diem(s, u, v, w=0.): return s.f(np.array([[u, v, w*s.ngoai]]))[0]

def mep_vo(g, t, u0, u1, lop=.24, rong=(.24, .55), manh=1.):
    """Mép đỉnh tường vỡ theo từng viên: các điểm từ u0 tới u1, và chỗ đặt viên đá lẻ."""
    P, vien, u, truoc = [], [], u0, None
    moc = sorted({q for a, b, _ in t.vo for q in (a, b) if u0 < q < u1})
    while u < u1-.02:
        k = next((q for q in moc if q > u+.02), u1); w = min(k-u, g.u(*rong)); w = k-u if k-u-w < .15 else w; m = u+w/2; h = float(t.dinh(m)); day = any(a <= m <= b for a, b, _ in t.vo)
        if not day: h = max(.05, round((h+g.u(-.55, .55)*lop*manh)/lop)*lop+g.u(-.03, .03)); h = min(h, float(t.prof(m))+.05) if not t.tron else h
        else: h += g.u(-.02, .05)
        if truoc is not None and abs(h-truoc) > lop*1.5:      # vách đứng: răng đá so le từng lớp, chỉ lùi vào thịt tường
            n = int(abs(h-truoc)/lop); s = 1 if h > truoc else -1
            for i in range(1, n): y = truoc+(h-truoc)*i/n; o = g.u(.0, .2)*s*(1 if i % 2 else .3); P += [(u+o, y-s*.02), (u+g.u(0, .1)*s, y+s*.03)]
        P += [(u+g.u(.0, .03), h+g.u(-.03, .03)), (u+w-g.u(.0, .03), h+g.u(-.03, .03))]
        if not day and w > .2: vien.append((m, h, w))
        truoc = h; u += w
    P[0] = (u0, P[0][1]); P[-1] = (u1, P[-1][1]); return P, vien

def tuong_xay(g, t, mat='Da', lo_kieu='vuong', goc=(1, 1), dep=1., cao=None):
    """Tường đá, gạch xây: mép vỡ theo viên, đá góc, đá viền cửa, viên lồi trên mặt, viên rời trên đỉnh."""
    D = t.day; gach = mat == 'Gach'; lop = .16 if gach else .25; keo = D/2 if not t.tron else 0; doc = not t.tron and abs(t.e[1]) > .5      # tường dọc z chui vào tường ngang x
    u0, u1 = (-keo, t.dl+keo) if not doc and goc[0] else (keo-.04 if doc else 0, t.dl-(keo-.04 if doc else 0)); lanh = t.do_ == 0 and not t.vo
    if getattr(t, 'bac', None): tren, vien = [(u0, t.bac[0][1])]+t.bac[1:-1]+[(u1, t.bac[-1][1])], []; lanh = True
    elif lanh and not t.tron: tren = [(u0, t.prof(0)), *([(t.dl/2, t.h+t.dau)] if t.dau else []), (u1, t.prof(t.dl))]; vien = []; tren = [(a, float(b)) for a, b in tren]
    else: tren, vien = mep_vo(g, t, u0, u1, lop, (.2, .4) if gach else (.26, .6))
    if t.tron: tren[-1] = (u1+.05, tren[0][1]); u1 += .05
    cua = sorted(q for q in t.lo if q[2] <= 0); so = [q for q in t.lo if q[2] > 0]; duoi = [(u1, -.06)]
    for a, b, v0, v1 in reversed(cua): duoi += [(p[0], p[1] if 0 < i < 99 else -.06) for i, p in enumerate(reversed(dang_lo(a, b, 0, v1, lo_kieu, cao)))]; duoi[-1] = (a, -.06); duoi[-len(dang_lo(a, b, 0, v1, lo_kieu, cao))] = (b, -.06)
    duoi.append((u0, -.06)); lo = [dang_lo(a, b, v0, v1, lo_kieu, cao) for a, b, v0, v1 in so]; g.phien(duoi[::-1]+tren[::-1] if False else [duoi[-1]]+duoi[-2:0:-1]+[duoi[0]]+tren[::-1], lo, D, t.f, mat, buoc=.85 if t.h > 9 else .6 if t.dl*t.h > 9 else .45, xu=.012 if gach else .02, chay=lambda L_: .12+.35*muot(.9, 0, t.dinh(L_[:, 0])-L_[:, 1]) if not lanh else .15, loai='tuong', giua=0 if g.tk or getattr(t, 'nhe', False) or (lanh and D < .45) else 1, vien2=not (g.tk or getattr(t, 'nhe', False)))
    k8 = lambda a, b, c, d, w0, w1: t.f(goc8(a, b, c, d, min(w0*t.ngoai, w1*t.ngoai), max(w0*t.ngoai, w1*t.ngoai)))
    if not lanh:
        for m, h, w in vien:      # viên lẻ nhô trên mép
            if g.co(.55*dep) and not any(a-.1 < m < b+.1 for a, b, _ in t.vo) and h < t.dinh(m)+.4: d = g.u(.45, .95)*D; g.da(t.f(np.array([[m, h+.03, g.u(-.5, .5)*(D-d)]]))[0], (min(w, .5)*g.u(.7, 1), lop*g.u(.6, .95), d) if not doc else (d, lop*g.u(.6, .95), min(w, .5)*g.u(.7, 1)), mat, R=quay(g.u(-.35, .35), g.u(-.08, .08), g.u(-.12, .12)), chay=.45, reu=.2, loai='vien')
    if not t.tron and goc[0] and not doc:      # đá góc so le
        for u, s in ((u0, 1), (u1, -1)):
            v = 0; i = 0; H = t.dinh(np.clip(u, .05, t.dl-.05))
            while v < H-.3 and not any(a-.3 < u < b+.3 for a, b, _ in t.vo):
                h = g.u(.34, .48)*(1.35 if g.tk else 1); w = .56 if i % 2 else .3; o = g.u(.008, .022); a, b = sorted((u-s*o, u+s*w)); g.da8(k8(a, b, v+.008, v+h-.008, D/2+o, -D/2+(-o if i % 2 == 0 else .0)-.0), 'Da', .022, chay=.1+.2*(v/max(H, 1)), loai='goc'); v += h; i += 1
    # viên lồi nhẹ trên mặt tường
    for _ in range(int(t.dl*t.h*(.7 if gach else 1.)*dep*(.6 if t.h > 9 else 1)*(.55 if g.tk else 1))):
        u, w, h = g.u(u0+.4, u1-.4), g.u(.25, .5)*(.6 if gach else 1), lop*g.u(.7, .95); v = (int(g.u(.3, max(.5, t.h+t.dau-.3))/lop)+.5)*lop; mat_ = 1 if g.co(.7) else -1
        if v+.35 > t.dinh(u) or v+.35 > t.dinh(u-w/2) or v+.35 > t.dinh(u+w/2) or any(a-w/2-.3 < u < b+w/2+.3 and c-.3 < v < d+.6 for a, b, c, d in t.lo): continue
        o = g.u(.012, .035)*(.6 if gach else 1); g.lat(t.f(np.array([(a, c, b*t.ngoai) for a in (u-w/2, u+w/2) for b in (mat_*(D/2-.06), mat_*(D/2+o)) for c in (v-h/2, v+h/2)])), mat, .018, chay=.15, loai='loi')
    # viền lỗ
    for a, b, v0, v1 in ([] if getattr(t, 'nhe', False) else t.lo):
        dl = dang_lo(a, b, max(v0, 0), v1, lo_kieu, cao)
        if lo_kieu != 'vuong': vien_vom(g, t, dl, .2 if gach else .24, mat, day=.12 if v0 > 0 else .14, buoc=(.52 if g.tk else .4) if v0 > 0 else .32)
        if v0 > 0: g.da8(k8(a-.14, b+.14, v0-.13, v0+.02, D/2-.22, D/2+.09), 'Da', .02, chay=.15, reu=.2, loai='bau')
def vien_vom(g, t, dl, rong=.24, mat='Da', day=.12, bo=0., ca=False, buoc=.3):
    """Vành đá xếp theo viền lỗ, nhô nhẹ khỏi mặt ngoài (ca: cả mặt trong)."""
    P = np.array(dl, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[0, np.cumsum(d)]; n = max(3, round(s[-1]/buoc)); n += 1-n % 2; k = np.linspace(0, s[-1], n+1); Q = np.column_stack([np.interp(k, s, P[:, i]) for i in (0, 1)]); D = t.day; c = P.mean(0)
    for i in range(n):
        if g.co(bo): continue
        a, b = Q[i], Q[i+1]; e = dv(b-a); nn = A_(-e[1], e[0]); nn = nn if nn@((a+b)/2-c) > 0 else -nn; ta, tb = nn, nn
        if i: q = dv(Q[i]-Q[i-1]); m = A_(-q[1], q[0]); m = m if m@nn > 0 else -m; ta = dv(m+nn)
        if i < n-1: q = dv(Q[i+2]-Q[i+1]); m = A_(-q[1], q[0]); m = m if m@nn > 0 else -m; tb = dv(m+nn)
        r_ = rong*(1.25 if (i % 2 == 0 and mat == 'Da') else 1.)
        for sg in ((1, -1) if ca else (1,)): w0, w1 = sg*t.ngoai*(D/2-day), sg*t.ngoai*(D/2+g.u(.025, .045)); h = .004; g.lat(t.f(np.array([(*q, w) for x in ((a+e*h, a+e*h+ta*r_), (b-e*h, b-e*h+tb*r_)) for w in (w0, w1) for q in x])), mat, .018, chay=.2, loai='vom')

def tuong_dat(g, t, mat='Vach'):
    """Vách đất trộn rơm: dày, tròn cạnh, đỉnh lở mềm."""
    us = np.linspace(-t.day/2, t.dl+t.day/2, 40); cua = sorted(q for q in t.lo if q[2] <= 0); doc = abs(t.e[1]) > .5; us = np.linspace(t.day/2, t.dl-t.day/2, 34) if doc else us; duoi = [(us[0], -.05)]
    for a, b, v0, v1 in cua: P = dang_lo(a, b, -.05, v1, 'cung', .05); duoi += P
    for a, b, v in t.vo: pass
    tren = [(u, float(min(t.dinh(np.clip(u, 0, t.dl)), 99))+.07*float(nhieu(A_(u, 0, t.dl), .5))) for u in us]; g.phien(duoi+[(us[-1], -.05)]+tren[::-1], [dang_lo(a, b, v0, v1, 'cung', .02) for a, b, v0, v1 in t.lo if v0 > 0], t.day+.04, t.f, mat, buoc=.3, xu=.045, be=.07, chay=.2, loai='tuong')

def tuong_khung(g, t, mat='Vach', cheo=.5, bong=.5, chay=.35, day_go=.2, chan=True, giua=1.02):
    """Tường khung gỗ: cột, giằng, thanh chéo, vữa bong lộ nan. Đầu hồi chia thêm tầng."""
    D = t.day; bien = {.0, t.dl, *[q for a, b, _, _ in t.lo for q in (a-.09, b+.09)], *[q for a, b, _ in t.vo for q in (a-.05, b+.05)]}; bien = sorted(b for b in bien if -.01 <= b <= t.dl+.01); doc = abs(t.e[1]) > .5; U = [bien[0]]
    for a, b in zip(bien, bien[1:]):
        if b-a < .22: 
            if b == t.dl: U[-1] = b
            continue
        n = max(1, round((b-a)/1.15)); m = (a+b)/2; n = 1 if any(q[0] < m < q[1] for q in t.lo+t.vo) else n; U += [a+(b-a)*i/n for i in range(1, n+1)]
    trong_vo = lambda u: any(a < u < b for a, b, _ in t.vo); trong_lo = lambda u: next(((c, d) for a, b, c, d in t.lo if a < u < b), None); tang = [0, giua, t.h]+([t.h+t.dau*.48, t.h+t.dau] if t.dau > 1.2 else [t.h+t.dau] if t.dau else []); W = lambda u, v, w=0.: t.diem(u, v, w); cao = {}
    gd = lambda x: 'GoChay' if x > .62 else 'GoDam'; F_ = khung(t.O, (t.e[0], 0, t.e[1])); go = D*.92
    for u in U:
        p = float(t.prof(u)); con = float(t.dinh(np.clip(u, .02, t.dl-.02), vo=False)); con = min(p, con+g.u(-.1, .35)); 
        if p-con < .22: con = p
        if con < .3: con = .3
        cao[u] = con; c_ = chay+.5*(con < p)+g.u(-.1, .1); x = np.clip(u, .09, t.dl-.09) if doc else u; g.thanh(W(x, -.02), W(x, con), day_go, go, gd(c_), n=2, dau=('', 'chay' if con < p else ''), up=(t.n[0], 0, t.n[2]) if False else (t.e[0]*0+t.n[0], 0, t.n[2]), chay=c_, xu=.05, loai='cot')
    for a, b in zip(U, U[1:]):
        m = (a+b)/2; lo = trong_lo(m); vo = trong_vo(m); cap = min(cao[a], cao[b]); lv = [0, *( [lo[0], lo[1]] if lo and lo[0] > 0 else [lo[1]] if lo else [giua]), t.h]+tang[3:]
        if vo: v = next(v for x, y, v in t.vo if x < m < y); lv = [0, v] if v > .3 else [0]
        for i, v in enumerate(lv):      # giằng ngang
            if v == 0 and (not chan or (lo and lo[0] <= 0) or (vo and len(lv) == 1)): continue
            if v > t.h+.05: 
                p0 = [q for q in (a, b) if t.prof(q) >= v-.02]
                if v >= t.h+t.dau-.05: continue
                if len(p0) < 2: continue
            hh = .2 if v in (0, t.h) else .15; du = v+.0
            if cap >= v-.02: g.thanh(W(a, du), W(b, du), go*(.98 if v in (0, t.h) else .85), hh, gd(chay+.1), n=1, chay=chay+g.u(-.05, .15), loai='giang')
            elif max(cao[a], cao[b]) >= v and g.co(.6): x, y = (a, b) if cao[a] > cao[b] else (b, a); g.thanh(W(x, v), W(x+(y-x)*g.u(.25, .6), v-g.u(0, .06)), go*.85, .15, 'GoChay', n=1, dau=('', 'chay'), chay=.9, loai='giang')
        for i, (v0, v1) in enumerate(zip(lv, lv[1:])):      # ô vữa
            if lo and (lo[0] <= v0+.01 < lo[1] or (lo[0] <= 0 and v0 == 0)): continue
            us = np.linspace(a+.05, b-.05, 7); tp = np.minimum(np.minimum(t.prof(us), v1), np.where(t.dinh(us, vo=False) > t.prof(us)-.12, 99, t.dinh(us, vo=False))); tp = np.minimum(tp, max(cap, v0)+.35)
            if tp.max()-v0 < .3: continue
            ro = tp < np.minimum(t.prof(us), v1)-.03; P = [(a+.03, v0), (b-.03, v0)]+[(u, max(v0+.06, float(h)+(g.u(-.13, .06) if k else 0))) for u, h, k in zip(us[::-1], tp[::-1], ro[::-1])]; H = []; w, h = b-a, tp.min()-v0; hong = g.co(bong) or ro.any()
            if hong and w > .5 and h > .55:
                r = min(w, h)*g.u(.24, .4); cu, cv = g.u(a+r+.1, b-r-.1) if w > 2*r+.25 else m, g.u(v0+r+.1, v0+h-r-.1) if h > 2*r+.25 else v0+h/2; H = [[(cu+math.cos(q)*r*k*1.05, cv+math.sin(q)*r*k*.9) for q, k in ((2*math.pi*j/13, g.u(.6, 1.08)) for j in range(13))]]
            c_ = chay*.7+.3*ro.any(); g.phien(P, H, .13, F_, mat, buoc=.95 if g.tk else .6, xu=.012, be=.02, giua=0, vien2=False, chay=lambda L_, c_=c_, t=t: c_+.45*muot(1., 0, t.dinh(np.clip(L_[:, 0], 0, t.dl), vo=False)-L_[:, 1]), loai='vua')
            if hong and not (g.tk and not H):      # nan gỗ sau vữa
                y = v0+.1
                while y < v1-.05:
                    tt = np.where((t.prof(us) > y+.05) & (tp+.18 > y))[0]
                    if len(tt) and g.co(.9): x0, x1 = a if tt[0] == 0 else us[tt[0]], b if tt[-1] == 6 else us[tt[-1]]; gay = g.co(.18); x1 = x0+(x1-x0)*g.u(.35, .7) if gay and x0 == a else x1; (x0 == a or x1 == b) and g.van(W(x0, y), W(x1, y+g.u(-.015, .015)), .045, .022, 'GoDam', up=(t.n[0], 0, t.n[2]), dau=('', 'gay' if gay else ''), chay=chay+.25, loai='nan')
                    y += .21 if g.tk else .15
            if g.co(cheo) and w > .7 and v1-v0 > .7 and not lo and tp.min() > v0+(v1-v0)*.9: s = g.co(.5); g.thanh(W(a if s else b, v0+.05), W(b if s else a, v1-.05), D*.8, .15, gd(chay), n=1, chay=chay+.1, loai='cheo')

def tuong_van(g, t, chay=.45, rong=(.17, .27), thieu=.07, dung=True, day=.045, khung_=True):
    """Tường ván đứng đóng trên khung cột, đỉnh ván cháy lởm chởm."""
    D = t.day; W = t.diem; doc = abs(t.e[1]) > .5; n = max(1, round(t.dl/1.9)); U = sorted({0., t.dl, *[t.dl*i/n for i in range(1, n)], *[q for a, b, _, _ in t.lo for q in (a-.08, b+.08)], *[q for a, b, _ in t.vo for q in (a-.06, b+.06)]}); U = [u for i, u in enumerate(U) if 0 <= u <= t.dl and (i == 0 or u-U[i-1] > .12)]; go = D*.6; cao = {}
    for u in U:
        p = float(t.prof(u)); con = min(p, float(t.dinh(np.clip(u, .02, t.dl-.02), vo=False))+g.u(-.05, .4)); cao[u] = con; x = np.clip(u, .08, t.dl-.08) if doc else u; g.thanh(W(x, -.03, -.03), W(x, con, -.03), .16, go, 'GoChay' if con < p-.1 else 'GoDam', dau=('', 'chay' if con < p-.1 else ''), up=(t.n[0], 0, t.n[2]), chay=chay+.3*(con < p-.1), loai='cot')
    lv = [.25, t.h*.55 if t.h < 3 else 1.6]+([t.h-.1]); lv += [t.h+t.dau*.45] if t.dau else []
    for a, b in zip(U, U[1:]):
        m = (a+b)/2
        if any(x < m < y for x, y, _ in t.vo): continue
        for v in lv:
            if any(x-.05 < m < y+.05 and c-.1 < v < d+.1 for x, y, c, d in t.lo) or t.prof(a) < v or t.prof(b) < v: continue
            if min(cao[a], cao[b]) >= v: g.thanh(W(a, v, -.03), W(b, v, -.03), go*.8, .12, 'GoDam', n=1, chay=chay+.1, loai='giang')
        lo = next((q for q in t.lo if q[0] < m < q[1]), None)
        if lo:
            for v in ([lo[2]] if lo[2] > 0 else [])+[lo[3]+.05]: g.thanh(W(a, v, 0), W(b, v, 0), D*.8, .13, 'GoDam', n=1, chay=chay, loai='giang')
    u = -D/2 if not doc else D/2; u1 = t.dl-u
    while u < u1-.05:
        w = min(g.u(*rong), u1-u); m = u+w/2; H = float(t.dinh(np.clip(m, .02, t.dl-.02))); p = float(t.prof(np.clip(m, 0, t.dl))); 
        if H > .25 and not g.co(thieu):
            top = p if H > p-.05 else H+g.u(-.25, .25); lo = next((q for q in t.lo if q[0]-.03 < m < q[1]+.03), None); K = [(-.04, top)] if not lo else ([(-.04, lo[2])] if lo[2] > .2 else [])+([(lo[3], top)] if top > lo[3]+.12 else []); f = g.u(-.012, .012)
            for a, b in K: g.van(W(m, a, D/2-.05+f), W(m+g.u(-.02, .02), b, D/2-.05+f+g.u(-.01, .01)), w-g.u(.006, .02), day*2 if False else day, 'VanGo', up=(t.n[0], 0, t.n[2]), dau=('', 'gay' if b < p-.05 and b == top else ''), chay=(lambda L_, H=b-a, c=chay, k=(b < p-.05): np.clip(c*.7+(.65*muot(.9, 0, H-L_[:, 0]) if k else 0), 0, 1)), loai='van')
        u += w

def tuong_go(g, t, r=.155, chay=.3):
    """Tường gỗ tròn xếp ngang, đầu gỗ thò ở góc."""
    doc = abs(t.e[1]) > .5; v = r*.85+(r*.85 if doc else 0); us = np.linspace(-.38, t.dl+.38, 90); H = t.dinh(np.clip(us, .02, t.dl-.02)); W = t.diem; P = t.prof(np.clip(us, 0, t.dl)); tren = float(P.max())
    if doc and t.y0 < .1: g.thanh(W(0, r*.4), W(t.dl, r*.4), r*1.7, r*1.2, 'GoDam', n=1, chay=chay, loai='go')
    while v < tren:
        for a, b in khoang((H >= v-.05) & (P >= v-.02) & ~np.any([(us > x-.02) & (us < y+.02) & (v > c-.05) & (v < d+.05) for x, y, c, d in t.lo] or [us*0 > 1], 0), us):
            if b-a > .3: k = r*g.u(.92, 1.06); g.cot(W(a+g.u(-.05, .05)*(a < 0), v, g.u(-.012, .012)), W(b+g.u(-.05, .05)*(b > t.dl), v+g.u(-.01, .01), g.u(-.012, .012)), k, 'GoDam', canh=8, n=3, xu=.05, dau=('' if a < .05 or v < H.min()-.2 else 'chay', '' if b > t.dl-.05 or v < H.min()-.2 else 'chay'), chay=chay+.4*(v > H.min()-.3), reu=.15, loai='go')
        v += r*1.72
    for a, b, c, d in t.lo:      # nẹp hai bên lỗ
        for u in (a+.03, b-.03): g.thanh(W(u, max(c, 0)-.04, 0), W(u, d+.04, 0), .1, r*2.2, 'GoDam', up=(t.n[0], 0, t.n[2]), n=1, chay=chay, loai='nep')
        g.thanh(W(a-.12, d+.05), W(b+.12, d+.05), r*2.2, .12, 'GoDam', n=1, chay=chay, loai='nep')

# ---------------------------------------------------------------- cửa sổ, cửa đi
def cua_so(g, t, lo, kieu='go', nguyen=.5):
    a, b, v0, v1 = lo; W = t.diem; D = t.day; up = (t.n[0], 0, t.n[2]); m = (a+b)/2; w_ = D*.1
    if kieu == 'gothic':      # song đá đứng, có cái gãy
        d = dang_lo(a, b, v0, v1, 'nhon'); dinh = max(p[1] for p in d); ch = v1-.2; gay = g.co(.4)
        g.thanh(W(m, v0-.02, w_), W(m, v0+(ch-v0)*(g.u(.35, .7) if gay else 1), w_), .1, .14, 'Da', dau=('', 'gay' if gay else ''), up=up, chay=.15, loai='song')
        if not gay:
            for s in (a-.03, b+.03): g.van(W(m, ch-.03, w_), W((m+s)/2, ch+.24, w_), .09, .12, 'Da', up=up, n=1, chay=.15, loai='song'); g.van(W((m+s)/2, ch+.24, w_), W(s+(m-s)*.25, ch-.05, w_), .09, .12, 'Da', up=up, n=1, chay=.15, loai='song')
        return
    c = .45; k = dict(up=up, n=1, chay=c)
    for u in (a+.035, b-.035): g.thanh(W(u, v0-.03, w_), W(u, v1+.03, w_), .09, .12, 'GoDam', **k, loai='khuon')
    for v in (v0+.035, v1-.035): g.thanh(W(a-.02, v, w_), W(b+.02, v, w_), .12, .09, 'GoDam', n=1, chay=c, loai='khuon')
    if g.co(nguyen): g.thanh(W(m, v0, w_), W(m, v1, w_), .05, .06, 'GoDam', **k, loai='song'); g.co(.6) and g.thanh(W(a, (v0+v1)/2+.08, w_), W(b, (v0+v1)/2+.08, w_), .05, .05, 'GoDam', n=1, chay=c, loai='song')
    for s, u in ((-1, a), (1, b)):      # cánh chớp còn treo
        if t.y0+v0 > .5 and g.co(.42): canh_cua(g, t, u, -s*(b-a)*.48, v0+.02, v1-.02, goc=g.u(2.3, 3.0) if g.co(.7) else g.u(1.3, 2.), vo=g.co(.5), day=.03)
def canh_cua(g, t, u, w, v0, v1, goc=1.6, vo=False, day=.05, mat=1, lech=0.):
    """Cánh ván treo ở cạnh u, bề rộng w (dấu = phía đóng), mở góc goc ra ngoài (mat=-1: vào trong)."""
    n = max(2, round(abs(w)/.17)); s = 1 if w > 0 else -1; D = t.day/2+.02; d = lambda x: (u+s*math.cos(goc)*x, D+math.sin(goc)*x); T_ = lambda x, v: (lambda q: t.diem(q[0], v+lech*x, mat*q[1]))(d(x)); e = dv(T_(1, 0)-T_(0, 0)); nn = np.cross(e, (0, 1, 0)); up = tuple(nn); W = abs(w)
    for v in (v0+(v1-v0)*.16, v0+(v1-v0)*.82):
        g.thanh(T_(-.02, v)+nn*day*.8, T_(W*(.97 if not vo or v < v0+.8 else .5), v)+nn*day*.8, .035, .1, 'GoDam', n=1, chay=.5, loai='canh')
        p = t.diem(u-s*.1, v, mat*(t.day/2-.05)); g.thanh(p, T_(.12, v)+nn*day*.3, .02, .05, 'Sat', n=1, chay=.3, loai='ban_le')
    for i in range(n):
        x = W*(i+.5)/n; top = v1-(g.u(.2, .8)*(v1-v0)*(i/n) if vo else 0); top = max(top, v0+(v1-v0)*.24); g.van(T_(x, v0), T_(x, top), W/n-.008, day, 'VanGo', up=up, dau=('', 'gay' if vo and i else ''), chay=.5, loai='canh')
def cua_di(g, t, lo, vao, kieu='go', vom='vuong'):
    a, b, v0, v1 = lo; W = t.diem; D = t.day; up = (t.n[0], 0, t.n[2])
    if vom == 'vuong':
        for u in (a-.03, b+.03): g.thanh(W(u, -.03, 0), W(u, v1+.05, 0), .1, D+.05, 'GoDam', up=up, n=2, chay=.45, loai='khuon')
        g.thanh(W(a-.28, v1+.1), W(b+.28, v1+.1), D+.07, .22, 'GoDam', n=2, chay=.5, loai='lanh_to')
    q = [t.diem(x+y, 0, -(t.day/2+k)) for x, y in (((a, -.1), (b, .1)) if vao else ()) for k in (.3, .9)]      # cánh mở sát tường trong; đường đi thử quá gần thì bỏ
    if vao and min(cach_duong(g, c[0], c[2], t.y0) for c in (q[:2] if vom == 'nhon' or vao else q)) < .75: return
    if vom == 'nhon': canh_cua(g, t, a+.02, (b-a)*.46, .03, v1-.55, goc=1.75, vo=True, day=.06, mat=-1)
    else: canh_cua(g, t, (a if g.co(.5) or vao else b), (b-a)*.55*(1), .03, v1-.08, goc=1.72 if vao else 1.2, vo=True, day=.05, mat=-1)

# ---------------------------------------------------------------- sàn, thang, lan can
def san(g, p, thang_, tuong_=(), rong=(.19, .27), dam_z=True, keo=(0, 0), chay=.35, kep=None):
    x0, x1, z0, z1, y, lo, day = (p[k] for k in ('x0', 'x1', 'z0', 'z1', 'y', 'lo', 'day')); go = p['m']
    sach = [q for q in lo if any(min(a[0], b[0])-.6 < (q[0]+q[1])/2 < max(a[0], b[0])+.6 and min(a[2], b[2])-1 < (q[2]+q[3])/2 < max(a[2], b[2])+1 and max(a[1], b[1]) > y-.3 for a, b in thang_)]; vo = [q for q in lo if q not in sach]; td = .045
    P = (lambda a, b, c: (a, b, c)) if dam_z else (lambda a, b, c: (c, b, a)); A0, A1, B0, B1 = (x0, x1, z0, z1) if dam_z else (z0, z1, x0, x1); doi = lambda q: q if dam_z else (q[2], q[3], q[0], q[1])      # a: chiều ván, b: chiều dầm
    n = max(2, round((A1-A0)/.62)); da = [A0+.1+(A1-A0-.2)*i/n for i in range(n+1)]; bb = np.linspace(B0-keo[0], B1+keo[1], 120)
    for a in da:
        ok = np.ones(120, bool)
        for q in lo: qa, qb, qc, qd = doi(q); s = q in sach; ok &= ~((a > qa-.08) & (a < qb+.08) & (bb > qc-(0 if s else g.u(-.4, .2))) & (bb < qd+(0 if s else g.u(-.4, .2))))
        for c, d in khoang(ok, bb): gay = [not (c < B0-keo[0]+.05 or any(abs(c-doi(q)[3]) < .1 for q in sach)), not (d > B1+keo[1]-.05 or any(abs(d-doi(q)[2]) < .1 for q in sach))]; (d-c > .9) and g.thanh(P(a, y-td-(g.dam_h/2-.012), c+.06), P(a, y-td-(g.dam_h/2-.012), d-.06), .13, g.dam_h, 'GoChay' if any(gay) else 'GoDam', n=2, dau=tuple('chay' if q else '' for q in gay), chay=chay+.45*any(gay), loai='dam')
    for q in sach:      # dầm viền ô thang
        qa, qb, qc, qd = doi(q)
        for b in (qc-.1, qd+.1):
            if B0+.1 < b < B1-.1: g.thanh(P(max(A0, qa-.62), y-td-.058, b), P(min(A1, qb+.62), y-td-.058, b), .12, .12, 'GoDam', n=2, chay=chay, loai='dam')
        for a in (qa-.09, qb+.09):
            if A0+.1 < a < A1-.1: g.thanh(P(a, y-td-.058, max(B0, qc-.12)), P(a, y-td-.058, min(B1, qd+.12)), .12, .12, 'GoDam', n=1, chay=chay, loai='dam')
    b = B0; aa = np.linspace(A0, A1, 200)
    while b < B1-.03:
        w = min(g.u(*rong), B1-b); w = B1-b if B1-b-w < .08 else w; m = b+w/2; ok = np.ones(200, bool)
        for q in lo: qa, qb, qc, qd = doi(q); s = q in sach; ok &= ~((m > qc) & (m < qd) & (aa > qa+(0 if s else g.u(-.02, .3))) & (aa < qb-(0 if s else g.u(-.02, .3))))
        for c, d in khoang(ok, aa):
            k = c; g0 = c > A0+.02 and not any(abs(c-doi(q)[1]) < .06 for q in sach); g1 = d < A1-.02 and not any(abs(d-doi(q)[0]) < .06 for q in sach)
            while k < d-.02:
                e = min(d, k+g.u(1.8, 4.2)); j = min(da, key=lambda q: abs(q-e)); e = j if e < d and j > k+.5 and j < d-.3 else d; gan = min([math.hypot(max(doi(q)[0]-e, k-doi(q)[1], 0), max(doi(q)[2]-m, m-doi(q)[3], 0)) for q in vo] or [9]); yy = y-td/2+g.u(-.006, .004)
                g.van(P(k+.004, yy, m), P(e-.004, yy+g.u(-.004, .004), m), w-g.u(.006, .016), td, 'VanGo', n=2, dau=('gay' if g0 and k == c else '', 'gay' if g1 and e == d else ''), chay=min(1, chay+.55*max(0, 1-gan/1.4)), loai='san'); k = e
        b += w
def thang(g, p, q, rong, da=False, chay=.3):
    p, q = np.asarray(p, float), np.asarray(q, float); n = max(2, round((q[1]-p[1])/.19)); d = q-p; e = dv((d[0], 0, d[2])); ngang = np.cross((0, 1, 0), e); dl = math.hypot(d[0], d[2]); b = dl/n; up = lambda i: p[1]+d[1]*(i+.6)/n
    if da:
        for i in range(n):
            c = p+e*(i+.5)*b; y = up(i); H = min(.42, y-p[1]+.05); P = np.array([c+e*x+A_(0, 0, 0)+ngang*z+A_(0, v-c[1], 0) for x in (-b/2-.03, b/2+.03) for v in (y-max(H, .16), y) for z in (-rong/2, rong/2)]); P[[2, 3]] += A_(0, g.u(-.012, .003), 0); g.da8(P, 'Da', .025, chay=.12, loai='bac')
        for s in (-1, 1): k = ngang*s*(rong/2-.09); g.thanh(p+k+A_(0, -.14, 0)+e*.12, q+k+A_(0, -.24, 0), .2, .3, 'Da', n=4, chay=.15, loai='con')
        return
    for s in (-1, 1): k = ngang*s*(rong/2-.03); g.thanh(p+k+A_(0, -.0, 0), q+k+A_(0, -.09, 0), .06, .3, 'GoDam', n=3, chay=chay, loai='con')
    for i in range(n):
        c = p+e*(i+.5)*b; y = up(i)-.022; m = 2 if b > .2 else 1
        for j in range(m): x = c+e*((j-.5)*b*.55 if m == 2 else 0); x[1] = y; g.van(x-ngang*(rong/2+.015), x+ngang*(rong/2+.015), b*(.56 if m == 2 else 1.12), .045, 'VanGo', n=2, chay=chay+g.u(-.1, .15), loai='bac')
def lan_can(g, P, cao=1., thieu=.3, chay=.35, day=False):
    for i, (p, q) in enumerate(zip(P, P[1:])):
        p, q = np.asarray(p, float), np.asarray(q, float); dl = np.linalg.norm((q-p)[[0, 2]]); n = max(1, round(dl/1.25)); up = A_(0, 1, 0)
        for j in range(n+1):
            if j == 0 and i > 0: continue
            c = p+(q-p)*j/n; g.thanh(c-up*.07, c+up*(cao+.06), .1, .1, 'GoDam', chay=chay, loai='tru')
        ng = dv(np.cross(q-p, up)); g.thanh(p+up*(cao-.03), q+up*(cao-.03), .1, .075, 'GoDam', n=max(1, n), chay=chay, loai='tay_vin'); g.thanh(p+up*.13, q+up*.13, .06, .06, 'GoDam', n=1, chay=chay, loai='giang'); m = int(dl/.19)
        for j in range(1, m):
            c = p+(q-p)*j/m
            if min(abs(j/m-k/n) for k in range(n+1))*dl < .09 or g.co(thieu): continue
            if g.co(.12): g.van(c+up*.12, c+up*g.u(.4, .7), .045, .03, 'GoDam', dau=('', 'gay'), up=ng, chay=chay+.3, loai='con_tien')
            else: g.van(c+up*.12, c+up*(cao-.05), .045, .03, 'GoDam', up=ng, chay=chay, loai='con_tien')

# ---------------------------------------------------------------- mái
CO_MAI = dict(Ngoi=(1/3, 1/3, .43, .022), NgoiDa=(4/9, .4, .52, .02), VanGo=(2/9, .4, .56, .025))      # bội của ô ngói trong texture để mạch vẽ khớp mạch thật
def mat_mai(g, A, B, C, D, kieu, giu, buoc=.75, con=.5, chay=.55, rui=(.12, .16), khung_=True, dan=True, tran=0.):
    """Một mặt mái: A-B chân, D-C đỉnh (A lên D, B lên C). giu(t mét, s mét) > 0: còn lợp. Rui cháy, mè, lớp lợp."""
    A, B, C, D = (np.asarray(v, float) for v in (A, B, C, D)); dl = np.linalg.norm(B-A); cs = np.linalg.norm((C+D)/2-(A+B)/2); n = dv(np.cross(B-A, (C+D)/2-A)); n = n if n[1] > 0 else -n; P = lambda t, s, h=0.: (A+(B-A)*t)*(1-s)+(D+(C-D)*t)*s+n*h; tren = np.linalg.norm(C-D); m = max(2, round(dl/buoc)); ss = np.linspace(0, 1, 40)
    for i in range(m+1):
        t = min(max(i/m, .06/dl), 1-.06/dl); k = np.array([giu(t*dl, s*cs) for s in ss]) > -.12; j = np.where(k)[0]; s1 = ss[j[-1]]+.06 if len(j) else 0
        if g.co(con): s1 = 1
        elif not len(j): s1 = g.u(.25, .75) if g.co(.6) else 0
        if tren < .3 and i % 2 and s1 > .7: s1 = .7
        if s1 < .12: continue
        het = s1 > .97; c = chay+(.0 if len(j) else .25); g.thanh(P(t, 0), P(t, min(s1, 1)), rui[0], rui[1], 'GoChay' if c > .6 else 'GoDam', up=tuple(n), n=3, cong=g.u(0, .012), dau=('', '' if het else 'chay'), chay=c, loai='rui')
    if not dan: return
    if kieu == 'Rom':
        r_ = .55; k = int(cs/r_)+1
        for i in range(k):
            s0, s1 = max(i*r_-.22, -.12), min((i+1)*r_+.03, cs); tb = (s0+s1)/2; w = np.linspace(-.12, dl+.12, 46); ok = [giu(t, tb) > 0 for t in w]
            for a, b in khoang(ok, w):
                if b-a < .35: continue
                co_ = lambda s: (1-s/cs)+(tren/dl)*(s/cs); F = lambda U: np.array([P(.5+(q[0]/dl-.5), q[1]/cs, q[2]) for q in U]); us = np.linspace(a, b, max(3, int((b-a)/.16))); duoi = [(u, s0+g.u(-.07, .07)) for u in us]; tr = [(u, s1+g.u(-.03, .03)) for u in us]
                g.phien(duoi+tr[::-1], [], .2, F, 'Rom', buoc=.3, xu=.035, be=.05, w0=.17+.035*(i % 2), chay=lambda L_: .15+.5*muot(.3, -.2, np.array([giu(q[0], q[1]) for q in L_])), reu=.35, giua=1, loai='lop')
                for u in np.arange(a, b, .085):      # rơm tua
                    if g.co(.75): x = u+g.u(-.03, .03); q0 = P(x/dl, (s0+.12)/cs, g.u(.08, .24)); q1 = P((x+g.u(-.05, .05))/dl, (s0-g.u(.06, .2))/cs, g.u(.03, .2)); g.ong(q0, q1, [(.03, -.01), (0, .014), (-.03, -.01)], 'Rom', n=1, tl=lambda v: 1-.75*v, chay=.25, loai='tua')
        return
    w_, bu, dai_, dy = CO_MAI[kieu]; k = int((cs-.05)/bu); hm = rui[1]/2
    for i in range(k+1):
        s = i*bu; rg = dl*(1-s/cs)+tren*s/cs; q = max(1, round(rg/w_)); 
        if rg < .15: continue
        us = np.linspace(0, dl, 60); 
        for a, b in khoang([giu(t, s) > -.1 for t in us], us): sm = min(s+dai_-.1, cs-.03); (b-a > .25) and g.van(P(a/dl, sm/cs, hm+.002), P(b/dl, sm/cs, hm+.002), .05, .032, 'GoDam', up=tuple(n), chay=chay-.1, loai='me')
        for j in range(-q//2-1, q//2+2):
            xm = (j+.5*(i % 2))*w_; t = .5+xm/rg
            if not .3/q < t < 1-.3/q: continue
            v = giu(t*dl, s)+g.u(-.12, .12)
            if v < 0 or g.co(.05): continue
            f = w_*g.u(.47, .5)/max(rg, .1)*(1 if kieu != 'VanGo' else g.u(.8, 1.02)); e0, e1 = s-.02+g.u(-.015, .015), min(s+dai_, cs+.04); h0, h1 = hm+.046, hm+.008; x = g.u(-.012, .012)/max(rg, .1)*(3 if v < .15 else 1); r_ = [(-f, 0), (f, 0)]
            if kieu == 'NgoiOng':
                V = [P(t+a+xx, ee/cs, hh+dd) for ee, hh, xx in ((e0, h0, x), (e1, h1, 0)) for a, dd in ((-f, 0), (-f*.45, .035), (f*.45, .035), (f, 0), (f*.45, .035-dy), (-f*.45, .035-dy))]; F = [(0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0), (0, 1, 5), (1, 2, 4, 5), (2, 3, 4), (6, 11, 7), (7, 11, 10, 8), (8, 10, 9)]; L_ = [(xm+w_/2+a*rg, ee, 0) for ee in (e0, e1) for a in (-f, -f*.45, f*.45, f, f*.45, -f*.45)]
            else: V = [P(t+a+xx, ee/cs, hh+dd) for a in (-f, f) for ee, hh, xx in ((e0, h0, x), (e1, h1, 0)) for dd in (0, dy)]; F = F8; L_ = [(xm+w_/2+a*rg, ee, dd) for a in (-f, f) for ee in (e0, e1) for dd in (0, dy)]
            V = np.array(V); huong(V, F) or (F := [q_[::-1] for q_ in F]); g.them(V, F, kieu, L_, chay=.15+.55*float(muot(.5, 0, v)), reu=.25, lech=False, loai='lop')
def huong(V, F):
    """Các mặt có quay ra ngoài không (thể tích dương)."""
    c = V.mean(0); return sum(float(np.dot(V[f[0]]-c, np.cross(V[f[1]]-c, V[f[2]]-c)))+(float(np.dot(V[f[0]]-c, np.cross(V[f[2]]-c, V[f[3]]-c))) if len(f) > 3 else 0) for f in F) > 0
def vung(*o, hat=0, xo=.45):
    """Hàm giữ mái: hợp các ô (t0,t1,s0,s1) mét, mép răng cưa theo nhiễu."""
    def f(t, s): d = max([min(t-a, b-t, s-c, e-s) for a, b, c, e in o] or [-9]); return min(d, .8)+xo*float(nhieu(A_(t, s, hat*7.7), .9)) if d > -1 else -1.
    return f
def mai_hoi(g, p, kieu, truoc=(), sau=(), con=(.5, .5), ov=.35, tuong_=(), hat=0, noc=.6, buoc=.75, tran=.3, xa=True, chay=.55, dam=(.17, .2)):
    """Mái hai dốc theo sự kiện keo của l02. truoc/sau: ô còn lợp ở mặt +/-, đơn vị tỉ lệ 0..1 theo dài và dốc."""
    x, z, w, d, y, rh, hu = (p[k] for k in ('x', 'z', 'w', 'd', 'y', 'rh', 'huong')); doc = hu == 'z'; dl, nua = (w, d/2) if not doc else (d, w/2); Q = (lambda o, yy, k: A_(x+o, yy, z+k)) if not doc else (lambda o, yy, k: A_(x+k, yy, z+o)); f = 1+ov/nua; a0, a1 = -dl/2-tran, dl/2+tran; cs = math.hypot(nua*f, rh*f); nh = lambda O: [((a*(a1-a0)), b*(a1-a0), c*cs-.1*(c == 0), e*cs+.4*(e >= 1)) for a, b, c, e in O]; moc = {}
    for sg, O, c_ in ((1, truoc, con[0]), (-1, sau, con[1])):
        O_ = nh(O); gi = vung(*O_, hat=hat+sg) if O else (lambda t, s: -1.); lk = [(a, b) for a, b, _, _ in O_]; full = c_ > 0 or O_
        if not full: continue
        # đòn tay chân mái: chạy hết chỗ còn rui
        pa, pb = (min([a for a, _ in lk]+([0] if c_ > .25 else [])), max([b for _, b in lk]+([a1-a0] if c_ > .25 else []))) if (lk or c_ > .25) else (0, (a1-a0)*.5); pa, pb = a0+max(pa-.2, .05), a0+min(pb+.2, a1-a0-.05); g.thanh(Q(pa, y-.12, sg*nua), Q(pb, y-.12, sg*nua), .2, .2, 'GoDam', n=4, chay=chay-.1, loai='don_tay')
        for o in np.arange(pa+.35, pb, 1.7):      # cột đỡ đòn tay nơi tường đã thấp
            q = Q(o, 0, sg*nua); h = cao_tuong(tuong_, q[0], q[2], y)
            if h is not None and h < y-.2 and h-cao_tuong(tuong_, q[0], q[2], y, day=True) > .8: g.thanh(A_(q[0], max(h-.9, h*0+cao_tuong(tuong_, q[0], q[2], y, day=True)), q[2]), A_(q[0], y-.05, q[2]), .18, .18, 'GoChay', chay=.8, loai='cot_mai')
        E0, E1, R0, R1 = Q(a0, y-rh*(f-1), sg*nua*f), Q(a1, y-rh*(f-1), sg*nua*f), Q(a0, y+rh, 0), Q(a1, y+rh, 0); mat_mai(g, E0, E1, R1, R0, kieu, (lambda t, s, gi=gi: gi(t, s)), buoc=buoc, con=c_, chay=chay); moc[sg] = (pa, pb)
    if noc: pa = a0 if min(q[0] for q in moc.values()) < 0 or True else 0; g.thanh(Q(a0+.02, y+rh-.12, 0), Q(a0+(a1-a0)*noc, y+rh-.12, 0), *dam, 'GoChay', n=5, cong=.05, dau=('', '' if noc > .98 else 'chay'), chay=.7, loai='noc')
    if xa and len(moc) == 2:
        for o in np.arange(max(moc[1][0], moc[-1][0])+.45, min(moc[1][1], moc[-1][1]), 2.6): g.thanh(Q(o, y-.12, -nua), Q(o, y-.12, nua), .17, .2, 'GoChay', n=4, cong=.05, chay=.7, loai='xa')
def them_so(t, v0, v1, rong, us=None):
    """Thêm lỗ cửa sổ chỉ có ở phần nhìn thấy (cao hơn tầm với, khối va chạm vẫn liền). us: vị trí theo tỉ lệ dài."""
    for k in us or [.5]:
        u = t.dl*k
        if t.dinh(u-rong/2) > v0+.6 and t.dinh(u+rong/2) > v0+.6 and not any(a-.3 < u+rong/2 and u-rong/2 < b+.3 and c < v1+.3 and v0 < d+.3 for a, b, c, d in t.lo): t.lo.append((u-rong/2, u+rong/2, v0, v1))
class Phang(Tuong):
    """Tường tự đặt: từ (x0,z0) tới (x1,z1), chân y0, cao h, đỉnh theo cặp (u, cao)."""
    def __init__(s, x0, z0, x1, z1, y0, h, day, m='Da', lo=(), dinh=None, do_=0., ngoai=1, dau=0):
        a, c = A_(x0, z0), A_(x1, z1); s.dl = float(np.linalg.norm(c-a)); e = (c-a)/s.dl; s.a, s.e, s.O, s.y0, s.h, s.day, s.m, s.lo, s.vo, s.do_, s.ngoai, s.dau, s.tron, s.mat = a, e, A_(x0, y0, z0), y0, h, day, m, list(lo), [], do_, ngoai, dau, False, 'f'; s.f = khung(s.O, (e[0], 0, e[1])); s.n = np.cross((e[0], 0, e[1]), (0, 1, 0)); q = dinh or [(0, h), (s.dl, h)]; s.xs, s.cs = [u for u, _ in q], [v/h for _, v in q]
def go_ngang(g, t, v, mat='Da', nho=.07, day=.15):
    """Gờ đá chạy ngang mặt ngoài tường, đứt chỗ tường đổ."""
    u = -t.day/2 if not t.tron else 0; het = t.dl-u
    while u < het-.1:
        w = min(g.u(.6, 1.1), het-u); m = u+w/2
        if t.dinh(np.clip(m, .02, t.dl-.02)) > v+.1 and not any(a-.1 < m < b+.1 and c < v < d_+.3 for a, b, c, d_ in t.lo): o = g.u(0, .012); g.lat(t.f(np.array([(a, c, b*t.ngoai) for a in (u+.004, u+w-.004) for b in (t.day/2-.1, t.day/2+nho+o) for c in (v-day/2, v+day/2)])), mat, .025, chay=.15, reu=.25, loai='gio')
        u += w
def vom_day(g, xs, zc, day, nho, y0, y1, rong, mat='Da', kieu='nhon', dinh=None, bo=()):
    """Dãy vòm đứng trên các trụ tâm xs: tấm tường có vòm nhọn, vành đá, đầu trụ, chân trụ. y0: chân vòm, dinh: đỉnh lỗ vòm, y1: đỉnh tường."""
    r = rong/2; t = Phang(xs[0]-r, zc, xs[-1]+r, zc, 0, y1, day, mat); u = lambda x: x-xs[0]+r; P = [(0, y0)]; vong = []
    for a, b in zip(xs, xs[1:]): q = dang_lo(u(a)+r, u(b)-r, y0, y1-.45 if dinh is None else dinh-.3, kieu); P += q; vong.append(q)
    P += [(t.dl, y0), (t.dl, y1), (0, y1)]; g.phien(P, [], day, t.f, mat, buoc=.4, xu=.012, chay=.15, loai='tuong')
    for q in vong: vien_vom(g, t, q, .2, mat, day=.12, ca=True)
    for x in xs: g.hop(x-r-.07, x+r+.07, y0-.16, y0+.03, zc-day/2-.07, zc+day/2+.07, mat, .03, chay=.15, loai='mu'); g.hop(x-r-.08, x+r+.08, -.03, .2, zc-day/2-.08, zc+day/2+.08, mat, .04, chay=.1, reu=.3, loai='mu')
    return t
def tuong_tron_khung(g, t, mat='Vach', tang=(0, 2., 4.), n=10):
    """Tháp tròn khung gỗ: cột đứng, vành ngang từng cạnh, vữa cong có mảng bong."""
    us = [t.dl*i/n for i in range(n+1)]; R = t.r; W = lambda u, v, w=0.: t.f(np.array([[u, v, w]]))[0]; H = [float(t.dinh(u % t.dl)) for u in us]
    for u, h in zip(us[:-1], H): c = W(u, 0); g.thanh(W(u, -.05), W(u, h+.05), .15, t.day, 'GoDam', up=tuple(dv(c-A_(t.x, c[1], t.z))), n=3, chay=.4+.3*(h < max(H)-.3), dau=('', 'chay' if h < max(H)-.4 else ''), loai='cot')
    for i in range(n):
        a, b = us[i], us[i+1]; lv = list(tang)+[max(H)-.08]; h = min(H[i], H[i+1]); lo = next((q for q in t.lo if q[0] < (a+b)/2 < q[1]), None)
        for v in lv:
            if v <= h: g.thanh(W(a, v+.08), W(b, v+.08), t.day*.9, .15, 'GoDam', n=1, chay=.4, loai='giang')
        P = [(a+.02, 0), (b-.02, 0), (b-.02, H[i+1]), ((a+b)/2, (H[i]+H[i+1])/2+g.u(-.15, .1)*(H[i] != H[i+1])), (a+.02, H[i])]; H_ = []
        if g.co(.5): k = g.u(.18, .28); cu, cv = (a+b)/2, g.u(.6, h-.7); H_ = [[(cu+math.cos(q)*k*m, cv+math.sin(q)*k*1.4*m) for q, m in ((2*math.pi*j/11, g.u(.65, 1.05)) for j in range(11))]]; [g.van(W(a, cv+y), W(b, cv+y), .045, .022, 'GoDam', up=(0, 0, 1), chay=.6, loai='nan') for y in (-.25, -.12, 0, .12, .25)]
        if t.lo and lo: H_ = [[(lo[0], lo[2]), (lo[1], lo[2]), (lo[1], lo[3]), (lo[0], lo[3])]]
        g.phien(P, H_, .13, t.f, mat, buoc=.5, xu=.01, be=.02, giua=0, vien2=False, chay=lambda L_, h=h: .3+.4*muot(1.2, 0, h-L_[:, 1]), loai='vua')
def cao_tuong(ds, x, z, y, day=False):
    """Đỉnh (hoặc chân) tường ngay dưới điểm, None nếu không có."""
    o = None
    for t in ds:
        if t.tron: continue
        q = A_(x, z)-t.a; u, k = q@t.e, abs(q@A_(-t.e[1], t.e[0]))
        if -.3 <= u <= t.dl+.3 and k < .35 and t.y0 < y-.5: h = t.y0+float(t.dinh(np.clip(u, .02, t.dl-.02))); (o is None or h > o[0]) and (o := (h, t.y0)) 
    return None if o is None else o[1 if day else 0]
def mai_chop(g, chan_, dinh, kieu, giu, con=.5, buoc=.7, chay=.55):
    """Mái nhọn nhiều mặt: chan_ là vòng chân, dinh một điểm hoặc hai đầu nóc. giu[i]: hàm giữ của mặt i."""
    n = len(chan_)
    for i in range(n):
        A, B = np.asarray(chan_[i], float), np.asarray(chan_[(i+1) % n], float); C, D = dinh(i) if callable(dinh) else (dinh, dinh); c = con[i] if isinstance(con, (list, tuple)) else con; mat_mai(g, A, B, C, D, kieu, giu[i] or (lambda t, s: -1.), buoc=buoc, con=c, chay=chay)
        g.thanh(A+A_(0, -.1, 0), B+A_(0, -.1, 0), .15, .16, 'GoDam', n=1, chay=chay, loai='don_tay')

# ---------------------------------------------------------------- trụ đá, chóp, nền, đổ nát
def tru_da(g, x0, x1, y0, y1, z0, z1, mat='Da', lop=.36, vo=0., thu=0., mu=False, dem=.012, chay=.15):
    """Trụ xếp lớp. vo: phần đỉnh vỡ lởm chởm; thu: mỗi mét cao co lại; mu: có gờ."""
    y = y0; i = 0; W, D = x1-x0, z1-z0; cx, cz = (x0+x1)/2, (z0+z1)/2
    while y < y1-.05:
        h = min(lop*g.u(.85, 1.2), y1-y); h = y1-y if y1-y-h < .12 else h; k = 1-thu*(y-y0); o = g.u(-dem, dem); a, b = W/2*k+o, D/2*k+o; gan = y > y1-vo; c = chay+.4*float(muot(1.6, 0, y1-y)) if vo else chay
        ch = [(-1, 1)] if max(W, D) < .8 else [(-1, 0+g.u(-.15, .15)), None]; ngangx = (W >= D) if max(W, D)/min(W, D) > 1.3 else i % 2 == 0
        if ch[-1] is None: ch = [(-1, ch[0][1]), (ch[0][1], 1)]
        for q0, q1 in ch:
            if gan and g.co(.35 if len(ch) > 1 else .0): continue
            hh = h*(g.u(.5, 1.05) if gan and y+h > y1-.05 else 1); g.da8(goc8(*((cx+a*q0, cx+a*q1) if ngangx else (cx-a, cx+a)), y-.004, y+hh-.004, *((cz-b, cz+b) if ngangx else (cz+b*q0, cz+b*q1)))+np.array([[g.u(-.008, .008) for _ in range(3)] for _ in range(8)]), mat, .022, chay=c, reu=.1, loai='tru')
        y += h; i += 1
    if mu: g.hop(cx-W/2-.09, cx+W/2+.09, y1-.05, y1+.12, cz-D/2-.09, cz+D/2+.09, mat, .035, chay=chay, reu=.2, loai='mu')
def chop(g, x, y, z, s=.4, h=1.4, vo=False):
    """Chóp nhỏ Gothic: đế, bốn đầu hồi nhọn, tháp nhọn, nụ."""
    g.hop(x-s/2, x+s/2, y-.04, y+s*.9, z-s/2, z+s/2, 'Da', .02, chay=.15, loai='chop'); g.hop(x-s*.62, x+s*.62, y+s*.85, y+s*1.05, z-s*.62, z+s*.62, 'Da', .025, chay=.15, loai='chop'); e = s*.55; k = [(e*math.cos(math.pi/4*i+math.pi/8), e*math.sin(math.pi/4*i+math.pi/8)) for i in range(8)]; y1 = y+s
    if vo: g.ong((x, y1-.02, z), (x+.02, y1+h*.35, z), k, 'Da', n=2, tl=lambda t: 1-.38*t, dau=('', 'gay'), chay=.25, loai='chop'); return
    g.ong((x, y1-.02, z), (x, y1+h, z), k, 'Da', n=3, tl=lambda t: 1-.86*t, chay=.15, loai='chop'); g.da((x, y1+h+.02, z), (s*.34, s*.34, s*.34), 'Da', xo=.05, chay=.15, loai='chop')
def tru_chong(g, x0, x1, z0, z1, h, huong, cao, vo=False):
    """Trụ chống giật cấp trong đúng khối va chạm rồi vươn cao: huong (dx,dz) là phía tựa vào tường."""
    W, D = x1-x0, z1-z0; dx, dz = huong; y1 = h*.62; tru_da(g, x0, x1, -.05, y1, z0, z1, chay=.12); k = .3      # bậc dưới dày, bậc trên lùi về phía tường
    a = [x0 if dx <= 0 else x0+W*k, x1 if dx >= 0 else x1-W*k]; b = [z0 if dz <= 0 else z0+D*k, z1 if dz >= 0 else z1-D*k]; P = goc8(x0-.04, x1+.04, y1-.03, y1+.09, z0-.04, z1+.04)
    if dz: j = [i for i in range(8) if (i & 2) and ((i & 1) == (1 if dz > 0 else 0))]
    else: j = [i for i in range(8) if (i & 2) and ((i >> 2) == (1 if dx > 0 else 0))]
    P[j, 1] += .34; g.da8(P, 'Da', .02, chay=.12, reu=.5, loai='tru'); s = min(W, D)*.9 if min(W, D) > .5 else min(W, D); a = [a[0]+.05*(dx == 0), a[1]-.05*(dx == 0)]; b = [b[0]+.05*(dz == 0), b[1]-.05*(dz == 0)]; tru_da(g, *a, y1+.02, h if not vo else h*.86, *b, vo=.5 if vo else 0, chay=.15)
    if not vo: tru_da(g, a[0]+.04, a[1]-.04, h-.02, cao, b[0]+.03, b[1]-.03, chay=.2); chop(g, (a[0]+a[1])/2, cao, (b[0]+b[1])/2, min(a[1]-a[0], b[1]-b[0], .46), 1.3)
def nen(g, ev, b, kieu='DaLat', vien=.65):
    """Móng: lõi, hai lớp đá viền, mặt lát; dốc vào cửa lát đá tấm. y=0 là mặt đi."""
    p = ev[0]['p']; x0, x1, z0, z1 = p['x0'], p['x1'], p['z0'], p['z1']; g.hop(x0+.12, x1-.12, p['y0'], -.035, z0+.12, z1-.12, 'BunTro', .02, chay=.3, goc=True, loai='nen')
    for y1, y0, o in ((-.0, -.32, 0), (-.32, -1.25, .06)):
        for hx, c0, c1, k0, sg in ((1, x0, x1, z0, -1), (1, x0, x1, z1, 1), (0, z0, z1, x0, -1), (0, z0, z1, x1, 1)):
            u = c0-(o if hx else -.3); het = c1+(o if hx else -.3)
            while u < het-.02:
                w = min(g.u(.5, 1.0), het-u); w = het-u if het-u-w < .25 else w; f = g.u(-.012, .018)+o; q = sorted((k0-sg*.34, k0+sg*f)); a = (u+.004, u+w-.004); g.lat(goc8(*(a if hx else q), y0+.004, y1-g.u(0, .012), *(q if hx else a)), 'Da', .025, chay=.1, reu=.35, goc=True, loai='nen'); u += w
    X0, X1, Z0, Z1 = x0+.3, x1-.3, z0+.3, z1-.3
    if kieu == 'BunTro':
        n = [int((X1-X0)/.4)+1, int((Z1-Z0)/.4)+1]; P = np.array([(x, 0, z) for x in np.linspace(X0, X1, n[0]) for z in np.linspace(Z0, Z1, n[1])]); P[:, 1] = -.012+.014*nhieu(P, .8); F = [(i*n[1]+j, i*n[1]+j+1, (i+1)*n[1]+j+1, (i+1)*n[1]+j) for i in range(n[0]-1) for j in range(n[1]-1)]; m = len(P); g.them(np.vstack([P, P-[0, .04, 0]]), F+[tuple(k+m for k in f[::-1]) for f in F], 'BunTro', chay=.45, goc=True, lech=False, loai='nen')
    else:
        z = Z0
        while z < Z1-.02:
            vien = .65*(1.25 if g.tk else 1)*max(1, math.sqrt((X1-X0)*(Z1-Z0)/95)) if z == Z0 else vien; d = min(g.u(.8, 1.15)*vien, Z1-z); d = Z1-z if Z1-z-d < .25 else d; x = X0
            while x < X1-.02: w = min(g.u(.7, 1.5)*vien, X1-x); w = X1-x if X1-x-w < .25 else w; y = g.u(-.011, .004); g.lat(goc8(x+.006, x+w-.006, -.07, y, z+.006, z+d-.006)+np.array([[0, g.u(-.004, .004), 0] for _ in range(8)]), kieu, .016, chay=.2, reu=.05, goc=True, loai='nen'); x += w
            z += d
    q = ev[1]['p']; a, c = A_(*q['p']), A_(*q['q']); dl = np.linalg.norm(c-a); n = max(2, round(dl/.55)); W = q['rong']/2      # dốc vào
    for i in range(n):
        s = a+(c-a)*i/n; e = a+(c-a)*(i+1)/n; x = -W; 
        while x < W-.02: w = min(g.u(.6, 1.1), W-x); w = W-x if W-x-w < .3 else w; o = g.u(-.012, .004); g.lat(np.array([(s[0]+xx, v[1]+hh+o, v[2]+(.006 if v is s else -.006)) for xx in (x+.006, x+w-.006) for hh in (-.28, 0) for v in (s, e)]), 'Da', .02, chay=.12, reu=.2, goc=True, loai='nen'); x += w
def dong(g, x, z, r, h=.35, mat='Da', n=26, go=3, y=0., mem=.04):
    """Đống vụn: gò tro thấp, đá nửa chìm, vài khúc gỗ than."""
    k = 14; P = [(x, y+h, z)]; F = []
    for j, (q, v) in enumerate(((.45, .72), (.8, .28), (1.05, -.05))):
        for i in range(k): a = 2*math.pi*i/k; s = r*q*(1+.18*math.sin(a*3+x)+g.u(-.06, .06)); P.append((x+math.cos(a)*s, y+h*v+(g.u(-.02, .02) if j < 2 else -.03), z+math.sin(a)*s))
    F = [(0, 1+(i+1) % k, 1+i) for i in range(k)]+[(1+j*k+i, 1+j*k+(i+1) % k, 1+(j+1)*k+(i+1) % k, 1+(j+1)*k+i) for j in range(2) for i in range(k)]+[tuple(1+2*k+i for i in range(k))]; P = np.array(P); huong(P, F) or (F := [f[::-1] for f in F]); g.them(P, F, 'BunTro', chay=.6, loai='go_tro')
    for _ in range(n):
        a, q = g.u(0, 6.283), math.sqrt(g.r.random())*.95; s = g.u(.1, .3)*(1.15-.4*q)*(.75 if mat == 'Gach' else 1); yy = y+h*(1-q**1.6)*.95; g.da((x+math.cos(a)*r*q, yy, z+math.sin(a)*r*q), (s*g.u(.9, 1.6), s*g.u(.55, .9), s*g.u(.8, 1.2)), mat, R=quay(g.u(0, 6), g.u(-.5, .5), g.u(-.4, .4)), xo=.14, e=.025, chay=.4, reu=.15, loai='vun')
    for _ in range(go): a = g.u(0, 6.283); dx, dz = math.cos(a)*r*.75, math.sin(a)*r*.75; g.thanh((x-dx, y+h*.42, z-dz), (x+dx*g.u(.3, .9), y+h*g.u(.9, 1.3), z+dz*g.u(.3, .9)), .11, .13, 'GoChay', dau=('gay', 'chay'), chay=.95, loai='go_do')
def cach_duong(g, x, z, y=0., x2=None, z2=None):
    """Khoảng cách ngang từ điểm (hoặc đoạn) tới đường đi thử cùng tầng."""
    P = np.linspace((x, z), (x2 if x2 is not None else x, z2 if z2 is not None else z), 9 if x2 is not None else 1); o = 99.
    for a, b in zip(g.duong, g.duong[1:]):
        if max(a[2], b[2]) < y-.6 or min(a[2], b[2]) > y+1.6: continue
        o = min(o, float(cach_doan(P, A_(a[0], a[1]), A_(b[0], b[1])).min()))
    return o
def do_nat(g, tuong_, n=4, mat='Da', xa=2, rong=(.45, .85), y=0., xl=None, zl=None, tranh=()):
    """Rải đống vụn sát chân tường và xà đổ tựa tường, tránh đường đi thử 0,85 m và các ô tranh (x0,x1,z0,z1)."""
    T_ = [t for t in tuong_ if not t.tron and abs(t.y0-y) < .1 and t.dl > 1.5]; ok = lambda x, z, r: not any(a-r < x < b+r and c-r < z < d+r for a, b, c, d in tranh) and (xl is None or xl[0] < x < xl[1]) and (zl is None or zl[0] < z < zl[1]); dem = 0
    for _ in range(n*40):
        if dem >= n: break
        t = g.r.choice(T_); u, r = g.u(.5, t.dl-.5), g.u(*rong); q = t.diem(u, 0, -(t.day/2+r*.75))
        if cach_duong(g, q[0], q[2], y) > r+.85 and ok(q[0], q[2], r) and not any(a-.3 < u < b+.3 and v <= 0 for a, b, v, _ in t.lo) and not any(a-.3 < u < b+.3 for a, b, _ in t.vo): dong(g, q[0], q[2], r, g.u(.22, .42), mat, n=int(10+15*r), go=g.r.randint(1, 3), y=y); dem += 1
    dem = 0
    for _ in range(xa*60):
        if dem >= xa: break
        t = g.r.choice(T_); u = g.u(.4, t.dl-.4); h = min(float(t.dinh(u))-.15, g.u(1.7, 2.7)); u2 = np.clip(u+g.u(-1.6, 1.6), .3, t.dl-.3); s = g.u(.8, 1.6); p, q = t.diem(u2, .04, -(t.day/2+s)), t.diem(u, h, -(t.day/2-.05))
        if h > 1.1 and cach_duong(g, p[0], p[2], y, q[0], q[2]) > 1. and ok(p[0], p[2], .1) and ok(q[0], q[2], 0) and not any(a-.2 < u < b+.2 for a, b, _, _ in t.lo) and all(ok(p[0]+(q[0]-p[0])*k, p[2]+(q[2]-p[2])*k, .1) for k in (.3, .6)): g.thanh(p, q, .18, .2, 'GoChay', n=3, dau=('chay', ''), chay=.95, loai='xa_do'); dem += 1
