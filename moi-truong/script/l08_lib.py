# -*- coding: utf-8 -*-
"""L07, L08: bộ dựng hình dùng chung. Trục Blender: mét, X trước mặt, Z lên, gốc ở mặt sàn (Y Blender = -Y Unreal).
Hinh: túi mảnh. Mỗi mảnh một vật liệu: 'VanGo' (texture lặp, 1 UV = 2 m, thớ dọc chiều V) hoặc '@gom_nau' (ô trong atlas M_LangDo).
Màu đỉnh tuyến tính: R rêu, G cháy, B che khuất (1 sáng), A ngẫu nhiên theo mảnh."""
import os, sys, math, random, json
import numpy as np
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
sys.dont_write_bytecode = True
for _p in (DVK+'/pipeline/lang', DVK+'/models/moi-truong/script'):
    if _p not in sys.path: sys.path.insert(0, _p)
from l08_tex import O as ATLAS
RA = DVK+'/models/moi-truong/fbx/VillageProps/'; BC8 = DVK+'/kit/reports/LANG/L08/'; BC7 = DVK+'/kit/reports/LANG/L07/'; DX = DVK+'/models/moi-truong/bo-tri/de-xuat/'
TAU = 2*math.pi
V3 = lambda *a: np.array(a, float)
def chuan(v): return v/max(1e-9, np.linalg.norm(v))
def nh(P, f=3., s=0.):
    """nhiễu mượt -1..1"""
    P = np.asarray(P, float)*f; x, y, z = P[..., 0]+s*1.7, P[..., 1]-s*2.3, P[..., 2]+s*.9
    return (np.sin(x*1.7+1.3*np.sin(y*1.1+s))+np.sin(y*2.1+1.2*np.sin(z*1.3-s))+np.sin(z*1.9+1.1*np.sin(x*1.5+2*s))+.6*np.sin(x*4.1+y*3.3)+.6*np.sin(y*4.7-z*3.9))/3.4
def xoay(rx=0, ry=0, rz=0):
    a, b, c = (math.radians(v) for v in (rx, ry, rz)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])@np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])@np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
# ---- phép quay của Unreal (FRotationMatrix); cột = trục X, Y, Z của vật trong hệ thế giới UE
def ue_mt(pitch, yaw, roll):
    p, y, r = (math.radians(v) for v in (pitch, yaw, roll)); sp, cp, sy, cy, sr, cr = math.sin(p), math.cos(p), math.sin(y), math.cos(y), math.sin(r), math.cos(r)
    return np.array([[cp*cy, cp*sy, sp], [sr*sp*cy-cr*sy, sr*sp*sy+cr*cy, -sr*cp], [-(cr*sp*cy+sr*sy), cy*sr-cr*sp*sy, cr*cp]]).T
def ue_goc(M):
    X, Y, Z = M[:, 0], M[:, 1], M[:, 2]; return [round(math.degrees(v), 2) for v in (math.asin(max(-1, min(1, X[2]))), math.atan2(X[1], X[0]), math.atan2(-Y[2], Z[2]))]
def ue_theo(n, yaw):
    """quay sao cho trục Z theo pháp tuyến n, trục X gần hướng yaw nhất"""
    n = chuan(np.asarray(n, float)); a = math.radians(yaw); x = V3(math.cos(a), math.sin(a), 0); x = chuan(x-n*(x@n)); return np.column_stack([x, np.cross(n, x), n])

class Hinh:
    def __init__(s, ten, hat=1, chay=.08, reu=.35): s.ten, s.chay, s.reu = ten, chay, reu; s.r = random.Random(hat); s.V, s.C, s.F, s.U, s.M, s.ucx = [], [], [], [], [], []; s.T = np.eye(4); s._k = []
    # --- biến đổi lồng nhau: with h.o(x, y, z, rx, ry, rz):
    def o(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, k=1, mt=None):
        A = np.eye(4); A[:3, :3] = (xoay(rx, ry, rz) if mt is None else mt)*k; A[:3, 3] = x, y, z; s._k.append(A); return s
    def __enter__(s): A = s._k.pop(); s._k.append(s.T); s.T = s.T@A; return s
    def __exit__(s, *a): s.T = s._k.pop()
    def mau(s, c): return s.r.uniform(-c, c)
    def them(s, V, F, m, uv=None, loc=None, chay=None, reu=None):
        """V: đỉnh; F: mặt; uv: theo từng góc mặt; loc: tọa độ riêng của mảnh (trục 0 = chiều thớ) để tự trải UV."""
        V = np.asarray(V, float).reshape(-1, 3); W = V@s.T[:3, :3].T+s.T[:3, 3]; n0 = len(s.V); a = s.r.random(); lat = np.linalg.det(s.T[:3, :3]) < 0
        if uv is None:
            L = V if loc is None else np.asarray(loc, float); uv = []; ng = (s.r.random()*3, s.r.random()*3)
            for f in F:
                p = L[list(f)]; n = abs(sum((np.cross(p[i]-p[0], p[i+1]-p[0]) for i in range(1, len(p)-1)), np.zeros(3))); k = int(n.argmax()); a_, b_ = ((1, 2), (2, 0), (1, 0))[k]; uv.append([(q[a_], q[b_]) for q in p])
            if m[0] == '@':
                A = np.vstack([np.array(q) for q in uv]); lo = A.min(0); d = max(.12, (A.max(0)-lo).max()); uv = [[((x-lo[0])/d, (y-lo[1])/d) for x, y in q] for q in uv]
            else: uv = [[(x/2+ng[0], y/2+ng[1]) for x, y in q] for q in uv]
        if m[0] == '@':
            cx, cy, k = ATLAS[m[1:]]; e = .02; uv = [[((cx+k*(e+(1-2*e)*min(1, max(0, x))))/8, 1-(cy+k*(1-e-(1-2*e)*min(1, max(0, y))))/8) for x, y in q] for q in uv]; m = 'Do'
        g = np.full(len(W), s.chay if chay is None else 0.) if not callable(s.chay) or chay is not None else np.array([s.chay(p) for p in W], float)
        if chay is not None: g = g+np.asarray(chay)
        g = np.clip(g*(1+.55*nh(W, 5, 1))+.05*nh(W, 14, 3), 0, 1); s.C += [(s.reu if reu is None else reu, float(b), 1., a) for b in g]; s.V += W.tolist()
        for f, u in zip(F, uv): s.F.append(tuple(n0+i for i in (f[::-1] if lat else f))); s.U.append(u[::-1] if lat else u); s.M.append(m)
    # --- khối cơ bản
    def go(s, p, q, w, t, m='VanGo', up=(0, 0, 1), n=2, vat=.006, cong=0., lech=.003, gay=(0, 0), chay=None, thon=(1, 1), cong_n=0.):
        """Thanh gỗ từ p tới q, rộng w (ngang), dày t (theo up), cạnh vát. gay: độ dài đầu tước ở hai đầu; cong: võng theo up; cong_n: cong ngang."""
        p, q = np.asarray(p, float), np.asarray(q, float); d = q-p; dl = np.linalg.norm(d); d = d/dl; u = np.asarray(up, float); u = u-d*(u@d)
        u = chuan(u) if np.linalg.norm(u) > 1e-3 else chuan(np.cross(d, V3(1, .2, .1))); b = np.cross(u, d); v = min(vat, w*.3, t*.3); K = [(-w/2+v, -t/2), (w/2-v, -t/2), (w/2, -t/2+v), (w/2, t/2-v), (w/2-v, t/2), (-w/2+v, t/2), (-w/2, t/2-v), (-w/2, -t/2+v)]
        vong = [i/n for i in range(n+1)]
        if gay[0]: vong = [0]+[max(x, gay[0]/dl*1.1) if x == 0 else x for x in vong]
        if gay[1]: vong = [min(x, 1-gay[1]/dl*1.1) if x == 1 else x for x in vong]+[1]
        vong = sorted(set(vong)); V, L = [], []; ph = s.r.random()*9
        for j, x in enumerate(vong):
            k = thon[0]+(thon[1]-thon[0])*x; dx, dy = lech*math.sin(ph+x*5), lech*math.cos(ph*2+x*4)
            for i, (e, g) in enumerate(K):
                da = 0
                if (gay[0] and j == 0) or (gay[1] and j == len(vong)-1): gy = gay[0] if j == 0 else gay[1]; da = (gy*s.r.random()*.95)*(1 if j == 0 else -1); e, g = e*.9, g*.75
                V.append(p+d*(x*dl+da)+b*(e*k+dx+cong_n*4*x*(1-x))+u*(g*k+dy+cong*4*x*(1-x))); L.append((x*dl+da, e, g))
        F = [(j*8+i, j*8+(i+1) % 8, (j+1)*8+(i+1) % 8, (j+1)*8+i) for j in range(len(vong)-1) for i in range(8)]; e = len(vong)*8-8; F += [tuple(range(7, -1, -1)), tuple(range(e, e+8))]
        gc = None if chay is None else [chay[0]+(chay[1]-chay[0])*l[0]/dl for l in L]; s.them(V, F, m, loc=L, chay=gc)
    def hop(s, c, kt, m='VanGo', vat=.006, tho=None, **k):
        """Hộp vát cạnh. tho: trục dọc thớ (mặc định trục dài nhất)."""
        c = np.asarray(c, float); a = int(np.argmax(kt)) if tho is None else tho; d = np.zeros(3); d[a] = kt[a]/2; up = V3(0, 0, 1) if a != 2 else V3(1, 0, 0); w, t = (kt[1], kt[2]) if a == 0 else (kt[0], kt[2]) if a == 1 else (kt[1], kt[0]); k.setdefault('n', 1); k.setdefault('lech', 0); s.go(c-d, c+d, w, t, m, up=up, vat=vat, **k)
    def xoe(s, prof, n=20, m='Sat', goc=TAU, meo=0., nhip=None, chay=None, nap=False, sat=0):
        """Tiện quanh trục Z. prof: [(r, z)] từ dưới lên ở mặt ngoài. nhip(a, t) -> hệ số bán kính. nap: bịt đáy và đỉnh."""
        k = len(prof); kin = abs(goc-TAU) < 1e-6; cot = n if kin else n+1; V = []; cd = np.cumsum([0]+[math.hypot(prof[i+1][0]-prof[i][0], prof[i+1][1]-prof[i][1]) for i in range(k-1)]); rm = max(p[0] for p in prof); sd = s.r.random()*9
        for j, (r, z) in enumerate(prof):
            for i in range(cot): a = goc*i/n; q = r*(1+(meo*nh(V3(math.cos(a), math.sin(a), z*3), 1.6, sd) if meo else 0))*(nhip(a, j/(k-1)) if nhip else 1); V.append((q*math.cos(a), q*math.sin(a), z))
        F, U = [], []; ao = m[0] == '@'; dl = max(cd[-1], 1e-6); cu, cv = (1, 1/dl) if ao else (max(1, round(TAU*rm/2*4))/4, .5)
        for j in range(k-1):
            for i in range(n): i2 = (i+1) % cot; F.append((j*cot+i, j*cot+i2, (j+1)*cot+i2, (j+1)*cot+i)); u0, u1 = i/n*cu, (i+1)/n*cu; v0, v1 = cd[j]*cv, cd[j+1]*cv; U.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if nap:
            for j, dao in ((0, 1), (k-1, 0)):
                if prof[j][0] < 1e-4: continue
                f = [j*cot+i for i in range(cot)]; f = f[::-1] if dao else f; r = prof[j][0]; F.append(tuple(f)); U.append([((V[i][0]/r*.5+.5), (V[i][1]/r*.5+.5)) if ao else (V[i][0]/2, V[i][1]/2) for i in f])
        s.them(V, F, m, uv=U, chay=chay)
    def ong(s, P, r, n=8, m='Sat', nap=True, chay=None, lap=None):
        """Ống theo đường gấp khúc P; r số hoặc danh sách. Atlas: v lặp lại tới lui để giữ mật độ."""
        P = np.asarray(P, float); k = len(P); r = np.broadcast_to(r, (k,)) if np.ndim(r) else np.full(k, float(r)); T = np.gradient(P, axis=0); T = np.array([chuan(t) for t in T]); u = chuan(np.cross(T[0], V3(.13, .31, .95) if abs(T[0][2]) < .9 else V3(1, .1, 0))); V = []
        for j in range(k):
            u = chuan(u-T[j]*(u@T[j])); b = np.cross(T[j], u)
            for i in range(n): a = TAU*i/n; V.append(P[j]+r[j]*(math.cos(a)*u+math.sin(a)*b))
        cd = np.cumsum([0]+[np.linalg.norm(P[i+1]-P[i]) for i in range(k-1)]); ao = m[0] == '@'; F, U = [], []; lp = lap or max(.12, TAU*r.max())
        def cv(x): return x/2 if not ao else (lambda t: t if t <= 1 else 2-t)((x/lp) % 2)
        for j in range(k-1):
            for i in range(n): F.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)); u0, u1 = (i/n, (i+1)/n) if ao else (i/n*.25, (i+1)/n*.25); U.append([(u0, cv(cd[j])), (u1, cv(cd[j])), (u1, cv(cd[j+1])), (u0, cv(cd[j+1]))])
        if nap: F += [tuple(range(n-1, -1, -1)), tuple(range((k-1)*n, k*n))]; q = [(.5+.4*math.cos(TAU*i/n), .5+.4*math.sin(TAU*i/n)) for i in range(n)]; q = q if ao else [(x*.1, y*.1) for x, y in q]; U += [q[::-1], q]
        s.them(V, F, m, uv=U, chay=chay)
    def vai(s, f, nu, nv, m, day=.006, thung=None, chay=None, co=1.):
        """Tấm mỏng hai mặt. f(u, v) -> điểm; thung(u, v) True = thủng (theo ô)."""
        P = np.array([[f(i/nu, j/nv) for i in range(nu+1)] for j in range(nv+1)], float); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); w = nu+1; A, B = (P+N*day/2).reshape(-1, 3), (P-N*day/2).reshape(-1, 3); k = len(A); giu = {(i, j) for j in range(nv) for i in range(nu) if not (thung and thung((i+.5)/nu, (j+.5)/nv))}; F, U = [], []; ao = m[0] == '@'
        q = lambda i, j: (i/nu*co, j/nv*co) if ao else (i/nu*np.linalg.norm(P[0, -1]-P[0, 0])/2, j/nv*np.linalg.norm(P[-1, 0]-P[0, 0])/2)
        for i, j in sorted(giu):
            c = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; ids = [b*w+a for a, b in c]; uv = [q(*x) for x in c]; F.append(tuple(ids)); U.append(uv); F.append(tuple(k+x for x in ids[::-1])); U.append(uv[::-1])
            for e, kb in enumerate(((i, j-1), (i+1, j), (i, j+1), (i-1, j))):
                if kb not in giu: a, b = ids[e], ids[(e+1) % 4]; F.append((b, a, k+a, k+b)); U.append([uv[(e+1) % 4], uv[e], uv[e], uv[(e+1) % 4]])
        s.them(np.vstack([A, B]), F, m, uv=U, chay=None if chay is None else [chay(i/nu, j/nv) for _ in 'ab' for j in range(nv+1) for i in range(nu+1)])
    def cuc(s, c, R, nu=12, nv=7, m='@bao_bo', nhieu=.08, f=None, day=None, chay=None, hat=None):
        """Khối tròn méo. day: cắt phẳng dưới (tỉ lệ -1..0). f(P đơn vị) -> P."""
        V, F, U = [], [], []; sd = s.r.random()*20 if hat is None else hat
        for j in range(nv+1):
            t = math.pi*j/nv-math.pi/2
            for i in range(nu): a = TAU*i/nu; p = V3(math.cos(t)*math.cos(a), math.cos(t)*math.sin(a), math.sin(t)); p = p*(1+nhieu*nh(p, 1.4, sd)); p = f(p) if f else p; p = V3(p[0], p[1], max(p[2], day)) if day is not None else p; V.append(np.asarray(c)+p*np.asarray(R))
        ao = m[0] == '@'; k = 1 if ao else max(R)*1.5
        for j in range(nv):
            for i in range(nu):
                a, b, c_, d = j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i; q = [(i/nu*k, j/nv*k), ((i+1)/nu*k, j/nv*k), ((i+1)/nu*k, (j+1)/nv*k), (i/nu*k, (j+1)/nv*k)]
                if j == 0: F.append((a, c_, d)); U.append([q[0], q[2], q[3]])
                elif j == nv-1: F.append((a, b, c_)); U.append(q[:3])
                else: F.append((a, b, c_, d)); U.append(q)
        s.them(V, F, m, uv=U, chay=chay)
    def da_manh(s, c, kt, m='Da', **k):
        """Tảng đá, cục than: khối 8 đỉnh xô lệch."""
        with s.o(*c, s.mau(20), s.mau(20), s.mau(180)): s.cuc((0, 0, 0), [x*.58 for x in kt], 7, 4, m, .22, **k)
    # --- va chạm
    def va(s, x0, x1, y0, y1, z0, z1): s.va8([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    def va8(s, P): s.ucx.append(np.asarray(P, float)@s.T[:3, :3].T+s.T[:3, 3])
    def thung(s, r=.35, h=.9, phinh=1.18, n=14, dai=(.06, .26, .74, .94), nap=(1, 1), bo=(), gay=(), ho=0., m='VanGo', day=.022, lo=None):
        """Thùng đóng bằng ván cong, gốc ở đáy. bo: số ván thiếu; gay: {ván: cao còn lại}; ho: ván xòe ra ở đỉnh."""
        rz = lambda t: r*(1+(phinh-1)*(1-(2*t-1)**2)); gay = dict(gay)
        for i in range(n):
            if i in bo: continue
            a0, a1 = TAU*(i+.02)/n, TAU*(i+.98)/n; cao = gay.get(i, 1.); k = 6; V, L = [], []; am = (a0+a1)/2; xo = ho*(.4+s.r.random())
            for j in range(k+1):
                t = cao*j/k; R0 = rz(t); ro = V3(math.cos(am), math.sin(am), 0)*xo*t*t
                for a, d in ((a0, 0), (am, .003), (a1, 0), (a1, -day), (a0, -day)): z = h*t-(s.r.random()*.09*h if j == k and cao < 1 else 0); V.append(V3(math.cos(a)*(R0+d), math.sin(a)*(R0+d), z)+ro); L.append((h*t, a*r, d))
            F = [(j*5+e, j*5+(e+1) % 5, (j+1)*5+(e+1) % 5, (j+1)*5+e) for j in range(k) for e in range(5)]+[(4, 3, 2, 1, 0), tuple(range(k*5, k*5+5))]; s.them(V, F, m, loc=L)
        for t in dai: R0, w = rz(t)+.004, .02; z = h*t; s.xoe([(R0-.004, z-w), (R0+.003, z-w), (rz(t+.02)+.007, z+w), (rz(t+.02), z+w)], n*2, 'Sat')
        for z, c in ((.035, nap[0]), (h-.035, nap[1])):
            if c:
                R0 = rz(z/h)-day*.6
                for i in range(4):
                    y0, y1 = -R0+R0*2*i/4+.002, -R0+R0*2*(i+1)/4-.002; P = []
                    for y in np.linspace(y0, y1, 4): P.append((math.sqrt(max(0, R0*R0-y*y)), y))
                    P += [(-x, y) for x, y in P[::-1]]; V = [(x, y, z-.01) for x, y in P]+[(x, y, z+.01) for x, y in P]; e = len(P); s.them(V, [tuple(range(e-1, -1, -1)), tuple(range(e, 2*e))]+[(j, (j+1) % e, e+(j+1) % e, e+j) for j in range(e)], m, loc=V)
    def va_tron(s, r, h, z=0., n=8): s.va8([(r*math.cos(TAU*i/n), r*math.sin(TAU*i/n), z+k) for k in (0, h) for i in range(n)])

# ---------------------------------------------------------------- phần cần Blender
def tam_giac(h): return sum(len(f)-2 for f in h.F)
def bao_loi(P, n=60):
    """đỉnh bao lồi, hệ UE (đổi dấu Y), để đặt đồ và kiểm"""
    from mathutils import Vector
    import bpy
    P = np.unique(np.round(np.asarray(P)*[1, -1, 1], 4), axis=0); d = np.array([(math.cos(a)*math.cos(t), math.sin(a)*math.cos(t), math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, 13) for a in np.arange(24)*TAU/24]); return P[sorted(set((P@d.T).argmax(0).tolist()))]
def xuat(h, thu_muc=RA, tien='SM_LangDo_', goc=True, che=.45):
    """Gộp, tách cạnh gắt, tính che khuất, rêu theo hướng mặt, xuất FBX kèm UCX. Trả về số liệu."""
    import bpy, bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ten = tien+h.ten; V = np.array(h.V); slot = sorted(set(h.M)); me = bpy.data.meshes.new(ten); bm = bmesh.new(); vs = [bm.verts.new(p) for p in V]; uvl = bm.loops.layers.uv.new('UVMap'); lc = bm.loops.layers.float_color.new('Col')
    bvh = BVHTree.FromPolygons(V.tolist(), h.F); rg = np.random.default_rng(3); q = rg.normal(size=(20, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; bo = 0
    for f, u, m in zip(h.F, h.U, h.M):
        try: fc = bm.faces.new([vs[i] for i in f])
        except ValueError: bo += 1; continue
        fc.material_index = slot.index(m); fc.smooth = True
        for l, i, t in zip(fc.loops, f, u): l[uvl].uv = t; l[lc] = h.C[i]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context='FACES'); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update()
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(38)]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update(); nho = float(V[:, 2].min())
    for v in bm.verts:
        n = v.normal; p = v.co+n*.004; k = 0
        for d in q:
            d = Vector(d); d = d if d@n > 0 else -d; hit = bvh.ray_cast(p, d, che)
            if hit[0] is not None: k += max(0., 1-hit[3]/che)
            elif d.z < -.05 and (p.z-nho)/-d.z < che: k += .6*(1-(p.z-nho)/-d.z/che)
        b = max(0., 1-1.35*k/len(q)); w = np.array(v.co); r = float(np.clip((.25+.75*max(0, n.z))*(.55+.75*float(nh(w, 6, 5)))+.35*max(0, .25-(w[2]-nho))/.25, 0, 1))
        for l in v.link_loops: c = l[lc]; l[lc] = (min(1, c[0]*r*1.5), c[1], b, c[3])
    bm.to_mesh(me); bm.free(); me.color_attributes.active_color = me.color_attributes['Col']
    for m in slot: me.materials.append(bpy.data.materials.get('M_Lang'+m) or bpy.data.materials.new('M_Lang'+m))
    ob = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(ob); obs = [ob]
    for i, P in enumerate(h.ucx):
        b = bmesh.new(); [b.verts.new(p) for p in P]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[g for g in r['geom_interior']+r['geom_unused'] if isinstance(g, bmesh.types.BMVert)], context='VERTS'); u = bpy.data.meshes.new('u'); b.to_mesh(u); b.free(); o = bpy.data.objects.new('UCX_%s_%03d' % (ten, i), u); bpy.context.scene.collection.objects.link(o); obs.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = ob; os.makedirs(thu_muc, exist_ok=True)
    # đúng tham số của l02_khoi_tho.py
    bpy.ops.export_scene.fbx(filepath=thu_muc+ten+'.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False)
    for o in obs: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    B = bao_loi(V); return dict(ten=ten, tam_giac=tam_giac(h), ucx=len(h.ucx), slot=['M_Lang'+m for m in slot], cao=round(float(V[:, 2].max()), 3), thap=round(float(V[:, 2].min()), 3), bao=[[round(float(x), 4) for x in p] for p in B])
