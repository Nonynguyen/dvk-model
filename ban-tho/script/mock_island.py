# -*- coding: utf-8 -*-
"""Dao Vong Kiem - MOCK track DAO VA RUNG. Chay nen:
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P mock_island.py [-- --noexport]
Toa do bo cuc (X,Y) tinh bang met theo truc UE: X bac, Y dong. Blender: bx=X, by=-Y."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, csv, json, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix

ROOT = DVK
OUT = os.path.join(ROOT, "models/ban-tho/xuat"); ISL = os.path.join(OUT, "Island")
REP = os.path.join(ROOT, "kit", "reports", "MOCK", "island")
BLEND = os.path.join(ROOT, "models/ban-tho/blender/Island_mock.blend")
NOEXPORT = "--noexport" in sys.argv
SEED = 20261
T0 = time.time()
def log(*a): print("[%6.1fs]" % (time.time()-T0), *a, flush=True)
os.makedirs(REP, exist_ok=True); os.makedirs(ISL, exist_ok=True)

for c in (bpy.data.objects, bpy.data.meshes, bpy.data.collections, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for x in list(c): c.remove(x)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# ------------------------------------------------------------------ route
with open(os.path.join(ROOT, "kit", "reference", "route.csv"), encoding="utf-8-sig") as f:
    ROUTE = [(r["id"], float(r["ue_x_cm"])/100, float(r["ue_y_cm"])/100, float(r["ground_z_cm"])/100) for r in csv.DictReader(f)]
RP = np.array([r[1:] for r in ROUTE])

def catmull(P, step=0.2):
    """Centripetal Catmull-Rom cho XY, PCHIP don dieu cho Z (khong vuot da)."""
    Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    t = np.concatenate([[0], np.cumsum(np.sqrt(np.linalg.norm(np.diff(Q[:, :2], axis=0), axis=1)))])
    XY, seg = [], []
    for i in range(1, len(Q)-2):
        n = max(4, int(np.linalg.norm(Q[i+1, :2]-Q[i, :2])/step))
        u = np.linspace(t[i], t[i+1], n, endpoint=False)[:, None]
        p0, p1, p2, p3 = Q[i-1, :2], Q[i, :2], Q[i+1, :2], Q[i+2, :2]
        t0, t1, t2, t3 = t[i-1:i+3]
        A1 = (t1-u)/(t1-t0)*p0+(u-t0)/(t1-t0)*p1; A2 = (t2-u)/(t2-t1)*p1+(u-t1)/(t2-t1)*p2
        A3 = (t3-u)/(t3-t2)*p2+(u-t2)/(t3-t2)*p3
        B1 = (t2-u)/(t2-t0)*A1+(u-t0)/(t2-t0)*A2; B2 = (t3-u)/(t3-t1)*A2+(u-t1)/(t3-t1)*A3
        XY.append((t2-u)/(t2-t1)*B1+(u-t1)/(t2-t1)*B2); seg += [i-1]*n
    XY = np.vstack(XY+[Q[-2:-1, :2]]); seg.append(len(P)-2); seg = np.array(seg)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(XY, axis=0), axis=1))])
    knots = np.array([s[np.argmax(seg == i)] for i in range(len(P)-1)]+[s[-1]])
    h = np.diff(knots); dl = np.diff(P[:, 2])/h; m = np.zeros(len(P))
    for i in range(1, len(P)-1):
        if dl[i-1]*dl[i] > 0:
            w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/dl[i-1]+w2/dl[i])
    m[0], m[-1] = dl[0], dl[-1]
    k = np.clip(np.searchsorted(knots, s, side='right')-1, 0, len(h)-1); u = (s-knots[k])/h[k]
    z = ((1+2*u)*(1-u)**2)*P[k, 2]+u*(1-u)**2*h[k]*m[k]+u*u*(3-2*u)*P[k+1, 2]+u*u*(u-1)*h[k]*m[k+1]
    return np.column_stack([XY, z]), s, knots
PATH, PS, KN = catmull(RP)
# duong gay khuc thang noi 18 diem, dung them khi do khoang cach tranh duong
POLY = np.vstack([np.linspace(RP[i, :2], RP[i+1, :2], int(np.linalg.norm(RP[i+1, :2]-RP[i, :2])/0.25), endpoint=False) for i in range(17)]+[RP[-1:, :2]])
BOTH = np.vstack([PATH[:, :2], POLY])

def nearest(P, S, chunk=20000):
    P = np.asarray(P, np.float32); S = np.asarray(S, np.float32); out = np.empty(len(P), np.float32); idx = np.empty(len(P), np.int32)
    ss = (S**2).sum(1)
    for i in range(0, len(P), chunk):
        q = P[i:i+chunk]; d = (q**2).sum(1)[:, None]+ss-2*q@S.T
        j = d.argmin(1); idx[i:i+chunk] = j; out[i:i+chunk] = np.linalg.norm(q-S[j], axis=1)
    return out, idx

# ------------------------------------------------------------------ coast + glade outline from map.png (2 px/m)
img = bpy.data.images.load(os.path.join(ROOT, "kit", "reference", "images", "map.png"))
W, H = img.size; px = np.empty(W*H*4, np.float32); img.pixels.foreach_get(px)
px = (px.reshape(H, W, 4)[::-1, :, :3]*255); bpy.data.images.remove(img)
ANG = np.radians(np.arange(0, 360, 1.0))
def scan(rs, test, mk):
    out = np.full(360, np.nan)
    for i, a in enumerate(ANG):
        X, Y = rs*math.cos(a), rs*math.sin(a)
        c = px[np.clip(np.round(607-2*X).astype(int), 0, H-1), np.clip(np.round(589+2*Y).astype(int), 0, W-1)]
        # bo tia di qua cac dau tron danh so (ban kinh 17 m)
        hit = np.where(test(c))[0]
        if len(hit):
            p = np.array([X[hit[0]], Y[hit[0]]])
            u = np.array([math.cos(a), math.sin(a)]); near = [abs(u[0]*RP[k, 1]-u[1]*RP[k, 0]) for k in mk if u@RP[k, :2] > 0]
            if min(near+[99]) > 18.5: out[i] = rs[hit[0]]
    ok = ~np.isnan(out); out = np.interp(np.arange(360), np.where(ok)[0], out[ok], period=360)
    k = np.exp(-0.5*(np.arange(-4, 5)/1.6)**2); k /= k.sum()
    return np.convolve(np.r_[out[-4:], out, out[:4]], k, 'valid'), int((~ok).sum())
RC, bad1 = scan(np.arange(300, 150, -0.25), lambda c: (c[:, 0] > 150) & (c[:, 1] > 135) & (c[:, 0]-c[:, 2] > 35), (0,))
RG, bad2 = scan(np.arange(125, 78, -0.25), lambda c: (np.abs(c-np.array([174, 171, 113])).max(1) < 16), (9, 13))
RG = np.clip(RG, 92, 112)
def rad(tab, th): return np.interp(np.degrees(th) % 360, np.arange(361), np.r_[tab, tab[0]])
fa = np.radians(np.arange(0, 360, 0.2)); COAST = np.column_stack([rad(RC, fa)*np.cos(fa), rad(RC, fa)*np.sin(fa)])
log("coast r min/max", RC.min(), RC.max(), "NS", np.ptp(COAST[:, 0]), "EW", np.ptp(COAST[:, 1]), "interp", bad1, bad2)

# ------------------------------------------------------------------ height function
_tab = np.random.default_rng(SEED).random((256, 256)).astype(np.float32)*2-1
def noise(X, Y, wl, o=0):
    x = X/wl+37.3*o+500; y = Y/wl+91.7*o+500; i = np.floor(x).astype(int); j = np.floor(y).astype(int)
    u = x-i; v = y-j; u = u*u*u*(u*(6*u-15)+10); v = v*v*v*(v*(6*v-15)+10); a = i & 255; b = j & 255; a1 = (i+1) & 255; b1 = (j+1) & 255
    return (_tab[a, b]*(1-u)+_tab[a1, b]*u)*(1-v)+(_tab[a, b1]*(1-u)+_tab[a1, b1]*u)*v
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
PSUB = PATH[::2].astype(np.float32)
def path_z(P, chunk=20000):
    P = np.asarray(P, np.float32); o = np.empty(len(P))
    for i in range(0, len(P), chunk):
        q = P[i:i+chunk]; d = (q**2).sum(1)[:, None]+(PSUB[:, :2]**2).sum(1)-2*q@PSUB[:, :2].T
        w = 1/(np.maximum(d, 0)+0.12)**3; o[i:i+chunk] = (w@PSUB[:, 2])/w.sum(1)
    return o
def fields(P):
    P = np.asarray(P, float); X, Y = P[:, 0], P[:, 1]; r = np.hypot(X, Y); th = np.arctan2(Y, X)
    dc, _ = nearest(P, COAST); c = np.where(r < rad(RC, th), dc, -dc); d, _ = nearest(P, PATH[:, :2])
    return X, Y, r, c, d, rad(RG, th)
SEA = ((RP[9], -18., 60), (RP[13], 75., 60))  # (goc nhin, huong do tu bac, bat dau)
def frm(X, Y, ox, oy, deg):  # toa do doc/ngang so voi mot tia nhin
    a = math.radians(deg); dx, dy = X-ox, Y-oy; return dx*math.cos(a)+dy*math.sin(a), -dx*math.sin(a)+dy*math.cos(a)
def sea_w(X, Y):
    w = np.zeros(np.shape(X))
    for o, deg, f0 in SEA: f, q = frm(X, Y, o[0], o[1], deg); h = 7+.045*f; w = np.maximum(w, (f > f0)*(1-ss(h, h+12, np.abs(q))))
    return w
def height(P, F=None):
    X, Y, r, c, d, g = F or fields(P)
    hg = 12-2.65*ss(48, 63, r)-0.45*ss(63, 92, r)+0.16*noise(X, Y, 13, 1)*ss(50, 58, r)+0.05*noise(X, Y, 4, 2)*ss(50, 58, r)
    u = np.clip(c/np.maximum(c+np.maximum(r-g, 0), 1e-3), 0, 1); ci = np.maximum(c, 0)
    A = ss(8, 34, c)*ss(0, 22, r-g)
    sw = sea_w(X, Y)*ss(0, 18, r-g); A = A*(1-sw)
    beach = 7+3*noise(X, Y, 45, 6)
    hf = 1.6*(1-np.exp(-ci/beach))+7.3*(0.55*u+0.45*u*u*(3-2*u))+A*(1.15*noise(X, Y, 31, 3)+0.55*noise(X, Y, 12, 4)+0.2*noise(X, Y, 5, 5))
    hf = hf-sw*1.8*ss(15, 45, c)
    t = np.clip(-c/32, 0, 1); hs = -6*(1-(1-t)**2)
    w = ss(-6, 4, g-r)
    h = np.where(c < 0, hs, hf*(1-w)+hg*w)
    P14 = RP[13]; w14 = 1-ss(8, 22, np.hypot(X-P14[0], Y-P14[1])); h = h+w14*(P14[2]-h)
    outer = 5+9*ss(50, 60, r)
    wp = 1-ss(2.6, outer, d); h = h+wp*(path_z(P)-h)
    return h
def hz(x, y): return float(height(np.array([[x, y]]))[0])

# ------------------------------------------------------------------ materials (mau xem thu)
MATS = {"M_Stone": (.23, .225, .21), "M_Moss": (.075, .105, .03), "M_Bark": (.085, .065, .048), "M_Leaf": (.17, .115, .032),
        "M_Grass": (.13, .15, .045), "M_DryGrass": (.20, .17, .065), "M_Dirt": (.125, .088, .06), "M_Ground": (.085, .078, .04), "M_Sand": (.33, .28, .195)}
def mat(n):
    m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); c = MATS[n]; m.use_nodes = True
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .9; m.diffuse_color = (*c, 1)
    return m

def mk_mesh(name, V, T, uvv, mats, mi, N=None, wind=None):
    """V nx3 (Blender), T mx3, uvv uv theo dinh, mi vat lieu theo tam giac, N phap tuyen theo dinh."""
    V = np.asarray(V, np.float32); T = np.asarray(T, np.int32); me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(T.size); me.loops.foreach_set("vertex_index", T.ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.arange(0, T.size, 3, dtype=np.int32))
    me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    for m in mats: me.materials.append(mat(m))
    me.update(calc_edges=True)
    uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.asarray(uvv, np.float32)[T.ravel()].ravel())
    if wind is not None:
        ca = me.color_attributes.new("Wind", 'BYTE_COLOR', 'CORNER'); w = np.zeros((T.size, 4), np.float32); w[:, 0] = np.asarray(wind)[T.ravel()]; w[:, 3] = 1
        ca.data.foreach_set("color", w.ravel())
    if N is not None: me.normals_split_custom_set_from_vertices(np.asarray(N, float).tolist())
    if me.validate(): log("WARN validate sua", name)
    return me
COLS = {}
def col(n):
    if n not in COLS: COLS[n] = bpy.data.collections.new(n); scene.collection.children.link(COLS[n])
    return COLS[n]
def add(name, me, c): o = bpy.data.objects.new(name, me); col(c).objects.link(o); return o
def norm(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)

# ------------------------------------------------------------------ terrain : quadtree can bang tren luoi 0,5 m
def split_iso(A, T, f):
    """Cat tam giac theo duong f=0, noi suy moi mang dinh trong A. Mep dung chung nen luoi van khop."""
    f = np.where(np.abs(f) < 1e-6, 1e-6, f); n = len(f); pos = f > 0; q = pos[T].sum(1); cut = (q == 1) | (q == 2); K, C = T[~cut], T[cut]
    if not len(C): return A, T
    sg = pos[C]; odd = np.where(sg.sum(1) == 1, sg.argmax(1), (~sg).argmax(1)); i = np.arange(len(C)); a, b, c = C[i, odd], C[i, (odd+1) % 3], C[i, (odd+2) % 3]
    e = np.vstack([np.column_stack([a, b]), np.column_stack([a, c])]); e.sort(1); key, inv = np.unique(e[:, 0].astype(np.int64)*n+e[:, 1], return_inverse=True); u, v = key//n, key % n
    t = np.clip(f[u]/(f[u]-f[v]), .04, .96); B = [np.concatenate([x, x[u]*(1-t).reshape(-1, *[1]*(x.ndim-1))+x[v]*t.reshape(-1, *[1]*(x.ndim-1))]) for x in A]
    ab, ac = n+inv[:len(C)], n+inv[len(C):]
    return B, np.vstack([K, np.column_stack([a, ab, ac]), np.column_stack([ab, b, c]), np.column_stack([ab, c, ac])])
L0 = -304.0; NL = int(608/0.5)+1
def build_terrain():
    rc = np.arange(0, NL-1, 8); I, J = [a.ravel() for a in np.meshgrid(rc, rc, indexing='ij')]
    ctr = lambda I, J, s: np.column_stack([L0+(I+s/2)*.5, L0+(J+s/2)*.5])
    F = fields(ctr(I, J, 8)); k = F[3] > -36; I, J = I[k], J[k]; leaves = []
    for s in (8, 4, 2, 1):
        X, Y, r, c, d, g = fields(ctr(I, J, s))
        if s == 8: sp = (c > -9) | (d < 18)
        elif s == 4: sp = (d < 9.5) | (np.abs(r-g) < 3.2) | (np.abs(c-12.5) < 3.2) | (np.abs(c) < 2.2)
        elif s == 2: sp = d < 3.9
        else: sp = np.zeros(len(I), bool)
        leaves.append((s, I[~sp], J[~sp])); I, J = I[sp], J[sp]; q = s//2
        I = np.concatenate([I, I+q, I, I+q]); J = np.concatenate([J, J, J+q, J+q])
    occ = np.zeros((NL, NL), bool)
    for s, I, J in leaves:
        for a, b in ((0, 0), (s, 0), (0, s), (s, s)): occ[I+a, J+b] = True
    T, bad = [], 0; vid = lambda a, b: a*NL+b
    for s, I, J in leaves:
        if s == 1:
            T += [np.column_stack([vid(I, J), vid(I+1, J), vid(I+1, J+1)]), np.column_stack([vid(I, J), vid(I+1, J+1), vid(I, J+1)])]; continue
        q = s//2; m = [occ[I+q, J], occ[I+s, J+q], occ[I+q, J+s], occ[I, J+q]]
        if s >= 4:
            e = s//4; bad += int((occ[I+e, J] | occ[I+s, J+e] | occ[I+e, J+s] | occ[I, J+e]).sum())
        anym = m[0] | m[1] | m[2] | m[3]; a, b = I[~anym], J[~anym]
        T += [np.column_stack([vid(a, b), vid(a+s, b), vid(a+s, b+s)]), np.column_stack([vid(a, b), vid(a+s, b+s), vid(a, b+s)])]
        C = [(0, 0), (s, 0), (s, s), (0, s)]; M = [(q, 0), (s, q), (q, s), (0, q)]
        for e in range(4):
            c0, c1, mm = C[e], C[(e+1) % 4], M[e]; z = anym & ~m[e]; a, b = I[z], J[z]
            T.append(np.column_stack([vid(a+c0[0], b+c0[1]), vid(a+c1[0], b+c1[1]), vid(a+q, b+q)]))
            z = anym & m[e]; a, b = I[z], J[z]
            T.append(np.column_stack([vid(a+c0[0], b+c0[1]), vid(a+mm[0], b+mm[1]), vid(a+q, b+q)]))
            T.append(np.column_stack([vid(a+mm[0], b+mm[1]), vid(a+c1[0], b+c1[1]), vid(a+q, b+q)]))
    T = np.vstack(T); ids, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3)
    P = np.column_stack([L0+(ids//NL)*.5, L0+(ids % NL)*.5]); z = height(P); V = np.column_stack([P[:, 0], -P[:, 1], z])
    X, Y, r, c, d, g = fields(P); nn = noise(X, Y, 5, 8); n2 = noise(X, Y, 2.2, 9); m0 = len(T)
    phi = np.column_stack([d-(1.95+.28*nn+.2*n2), c-(12.5+2.4*nn+13*(1-ss(10, 30, np.hypot(X-RP[0, 0], Y-RP[0, 1])))), r-(g+1.6*nn)])  # duong, cat, trang: cat luoi dung theo bien
    for k in range(3): (P, phi), T = split_iso([P, phi], T, phi[:, k])
    z = height(P); V = np.column_stack([P[:, 0], -P[:, 1], z]); log("cat bien vat lieu them", len(T)-m0, "tam giac")
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); fl = n[:, 2] < 0; T[fl] = T[fl][:, ::-1]; n[fl] *= -1
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, T[:, k], n)
    N = norm(N); C = P[T].mean(1); f = phi[T].mean(1)
    mi = np.zeros(len(T), int); mi[f[:, 2] < 0] = 1; mi[f[:, 1] < 0] = 3; mi[f[:, 0] < 0] = 2
    uv = P/4.0; tl = (np.clip(((C-(-304))/(608/3)).astype(int), 0, 2)); tid = tl[:, 0]*3+tl[:, 1]; objs = []
    for t in range(9):
        q = tid == t; u, iv = np.unique(T[q], return_inverse=True); nm = "SM_IslandTerrain_%02d" % t
        me = mk_mesh(nm, V[u], iv.reshape(-1, 3), uv[u], ["M_Ground", "M_DryGrass", "M_Dirt", "M_Sand"], mi[q], N[u]); objs.append(add(nm, me, "Terrain"))
    log("terrain verts", len(V), "tris", len(T), "2:1 loi", bad, "z", z.min(), z.max(), "canh ria z max", z[c_edge(T, len(V))].max())
    return objs, len(T)
def c_edge(T, n):
    e = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); k = e[:, 0].astype(np.int64)*n+e[:, 1]; u, ct = np.unique(k, return_counts=True); u = u[ct == 1]
    return np.unique(np.r_[u//n, u % n])

# ------------------------------------------------------------------ mesh builder
class MB:
    def __init__(s): s.V, s.T, s.U, s.N, s.M, s.W, s.n = [], [], [], [], [], [], 0
    def push(s, V, T, U, N, M, Wd):
        s.V.append(V); s.T.append(np.asarray(T)+s.n); s.U.append(U); s.N.append(N); s.M.append(np.broadcast_to(M, len(T))); s.W.append(np.broadcast_to(Wd, len(V))); s.n += len(V)
    def tube(s, pts, R, sides, m, moss=None, ridge=.08, flare=None, wind=(0, 0), rng=None):
        """R theo vong; flare(z, goc)->he so. moss: chi so vat lieu reu cho mat huong len."""
        pts = np.asarray(pts, float); n = len(pts); t = norm(np.gradient(pts, axis=0)); up = np.array([1., 0, 0]) if abs(t[0, 0]) < .8 else np.array([0, 1., 0])
        f = norm(np.cross(t[0], up)); th = np.arange(sides)/sides*2*np.pi; P = np.empty((n, sides, 3)); ph = rng.uniform(0, 6.28, 3); tw = 0
        for i in range(n):
            f = norm(f-t[i]*f.dot(t[i])); b = np.cross(t[i], f); k = 1+ridge*(np.sin(3*th+ph[0]+tw)+.6*np.sin(5*th+ph[1]-tw))+rng.uniform(-ridge, ridge, sides)*.5
            if flare: k = k*flare(pts[i, 2], th)
            tw += .35; P[i] = pts[i]+(R[i]*k)[:, None]*(np.cos(th)[:, None]*f+np.sin(th)[:, None]*b)
        dth = np.roll(P, -1, 1)-np.roll(P, 1, 1); dz = np.gradient(P, axis=0); Nn = norm(np.cross(dth, dz))
        out = P-pts[:, None]; flip = (Nn*out).sum(-1).mean() < 0; Nn = -Nn if flip else Nn
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; ur = max(1, round(2*np.pi*R[0]/1.0))
        P = np.concatenate([P, P[:, :1]], 1); Nn = np.concatenate([Nn, Nn[:, :1]], 1); w = sides+1
        U = np.stack(np.broadcast_arrays(np.arange(w)/sides*ur, (L/1.0)[:, None]), -1)
        i, j = [a.ravel() for a in np.meshgrid(np.arange(n-1), np.arange(sides), indexing='ij')]; a = i*w+j
        T = np.vstack([np.column_stack([a, a+1, a+w+1]), np.column_stack([a, a+w+1, a+w])]); T = T[:, ::-1] if flip else T
        V = P.reshape(-1, 3); Nv = Nn.reshape(-1, 3); M = np.full(len(T), m)
        if moss is not None:
            k = noise(V[:, 0]*2.2+V[:, 2], V[:, 1]*2.2-V[:, 2]*.6, 1.1, 11); f = np.maximum(Nv[:, 2]+.45*k-.62, .55*k+.35*Nv[:, 0]+.25-V[:, 2]*.33)
            wd = np.repeat(np.linspace(wind[0], wind[1], n), w); (V, Uu, Nv, wd, f), T = split_iso([V, U.reshape(-1, 2), Nv, wd, f], T, f); M = np.where(f[T].mean(1) > 0, moss, m); s.push(V, T, Uu, norm(Nv), M, wd); return
        s.push(V, T, U.reshape(-1, 2), Nv, M, np.repeat(np.linspace(wind[0], wind[1], n), w))
    def done(s, name, mats):
        V, T = np.vstack(s.V), np.vstack(s.T); return mk_mesh(name, V, T, np.vstack(s.U), mats, np.concatenate(s.M), np.vstack(s.N), np.clip(np.concatenate(s.W), 0, 1)), V, T

def walk(rng, p, d, L, n, gnarl, up=0., droop=0.):
    pts = [np.array(p, float)]; d = norm(np.array(d, float)); s = L/n; bend = rng.normal(0, 1, 3)
    for i in range(n):
        bend = .55*bend+rng.normal(0, 1, 3); d = norm(d+gnarl*bend+np.array([0, 0, up-droop*i/n])); pts.append(pts[-1]+d*s)
    return np.array(pts)
def at(pts, t):
    x = t*(len(pts)-1); i = min(int(x), len(pts)-2); return pts[i]+(pts[i+1]-pts[i])*(x-i), norm(pts[i+1]-pts[i])
def side(rng, d, ang, az=None):
    a = norm(np.cross(d, [0.13, .21, .97] if abs(d[2]) < .9 else [1, 0, 0])); b = np.cross(d, a); az = rng.uniform(0, 6.283) if az is None else az
    return norm(d*math.cos(ang)+(a*math.cos(az)+b*math.sin(az))*math.sin(ang))
# la soi: 6 dinh cat bien that, gap theo gan giua, 4 tam giac
LEAF = np.array([[0, 0, 0], [.42, .24, .05], [.78, .33, .07], [1, 0, -.04], [.78, -.33, .07], [.42, -.24, .05]]); LT = np.array([[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 5, 4]])
def leaves(mb, rng, p, d, cen, k, size, m):
    for i in range(k):
        x = side(rng, d, rng.uniform(.35, 1.45), i*2.4+rng.uniform(-.4, .4)); x = norm(x+[0, 0, rng.uniform(-.35, .15)]); y = norm(np.cross(x, rng.normal(0, .45, 3)+[0, 0, -1.])); z = np.cross(x, y); s = size*rng.uniform(.75, 1.25)
        V = p-d*rng.uniform(-.1, .85)+rng.normal(0, .16, 3)+s*(LEAF[:, :1]*x+LEAF[:, 1:2]*y+LEAF[:, 2:]*z); fn = z if z[2] > 0 else -z
        N = norm(np.tile(.55*norm(p-cen)+.55*fn+[0, 0, .35], (6, 1))); mb.push(V, LT, LEAF[:, :2]*[1, 1]+[0, .5], N, m, .8+.2*LEAF[:, 0])

def make_tree(kind, seed):
    rng = np.random.default_rng(seed); mb = MB(); BK, MS, LF = 0, 1, 2; prim = []; tips = []
    def flare(nl, ph): return lambda z, th: 1+math.exp(-max(z, 0)/.55)*(.30+.75*np.clip(np.cos(nl*(th-ph)), 0, 1)**1.5)
    def trunk(pts, r0, r1, sides, fl=True, pw=1.0):
        t = np.linspace(0, 1, len(pts)); R = r0*(1-t**pw)+r1*t**pw; mb.tube(pts, R, sides, BK, MS, .07, flare(5, seed % 6) if fl else None, (0, .15), rng); return R
    def zcurve(H, xy): z = np.r_[-.5, 0, .3, .7, 1.3, 2.2, np.linspace(3.4, H, 9)]; return np.column_stack([*xy(z), z])
    if kind == "A":
        H = 15.5; pts = zcurve(H, lambda z: (.35*np.sin(z*.42)*(z > 0), .28*np.sin(z*.31+1)-.235)); R = trunk(pts, .56, .04, 14); base = (0, 0); stems = [(pts, R, .30, .97, 9)]
    elif kind == "B":
        H = 13.0; f = lambda z: np.maximum(z, 0); pts = zcurve(H, lambda z: (.30*f(z)+.020*f(z)**2-.0008*f(z)**3+.2*np.sin(z*.6)*(z > 0), .3*np.sin(z*.38)*(z > 0))); R = trunk(pts, .66, .05, 14); stems = [(pts, R, .34, .97, 9)]
    else:
        pts = np.column_stack([np.zeros(9), np.zeros(9), [-.5, 0, .3, .7, 1.3, 1.85, 2.2, 2.45, 2.58]]); mb.tube(pts, np.array([.80, .78, .76, .73, .70, .68, .60, .38, .04]), 15, BK, MS, .07, flare(5, seed % 6), (0, .1), rng); stems = []
        for sg, L, r0 in ((1, 13.5, .47), (-1, 11.5, .42)):
            q = walk(rng, (sg*.16, 0, 1.75), (sg*.52, sg*.10, 1), L, 11, .065, .035); r = r0*(1-np.linspace(0, 1, 12))+.04; mb.tube(q, r, 11, BK, MS, .07, None, (0, .2), rng); stems.append((q, r, .30, .96, 6))
    # canh lon truoc, canh nho sau
    for pts, R, t0, t1, n in stems:
        az0 = rng.uniform(0, 6.28)
        for i in range(n):
            t = t0+(t1-t0)*(i/(n-1))**.9; p, d = at(pts, t); r = np.interp(t*(len(R)-1), range(len(R)), R); low = 1-i/(n-1)
            L = (4.0+3.6*low)*rng.uniform(.85, 1.15); dr = side(rng, d, rng.uniform(.85, 1.2) if i < n-2 else .5, az0+i*2.4); dr[2] = max(dr[2], .12); r1 = min(r*.62, .10+.16*low)
            q = walk(rng, p, dr, L, 8, .15, .06, .05); mb.tube(q, r1*(1-np.linspace(0, 1, 9)**.8)+.025, 7, BK, MS, .09, None, (.1, .5), rng); prim.append((q, r1, L))
        tips.append(at(pts, 1))
    cen = np.vstack([p[0] for p in prim]).mean(0)
    sec = []
    for q, r1, L in prim:
        for t in np.linspace(.38, 1, 5):
            p, d = at(q, min(t, .999)); dr = side(rng, d, rng.uniform(.5, 1.05) if t < 1 else .25); l = L*rng.uniform(.26, .42); w = walk(rng, p, dr, l, 4, .2, .05, .12); sec.append((w, max(.02, r1*.36*(1.25-t)), l))
    for w, r, l in sec:
        mb.tube(w, r*(1-np.linspace(0, 1, 5))+.012, 4, BK, None, .05, None, (.4, .75), rng)
        for t in (.45, .72, 1.):
            p, d = at(w, min(t, .999)); e = p+side(rng, d, .75 if t < 1 else .2)*l*.32
            if t < 1: mb.tube([p, (p+e)/2+rng.normal(0, .05, 3), e], [.016, .012, .006], 3, BK, None, 0, None, (.7, .85), rng)
            tips.append((e, norm(e-p)))
    for p, d in tips: leaves(mb, rng, p, d, cen, 15 if kind != 'C' else 10, .40 if kind != 'C' else .44, LF)
    for i in range(6):  # re noi quanh goc
        a = i*1.047+rng.uniform(-.25, .25); u = np.array([math.cos(a), math.sin(a), 0]); L = rng.uniform(1.6, 2.6); s = np.linspace(0, 1, 6); wob = np.cumsum(rng.normal(0, .10, 6)); base = .35 if kind != "C" else .5
        q = u*(base+L*s)[:, None]+np.array([-u[1], u[0], 0])*wob[:, None]; q[:, 2] = [.42, .24, .12, .05, -.05, -.28]; mb.tube(q, [.24, .19, .15, .11, .08, .04], 6, BK, MS, .08, None, (0, 0), rng)
    me, V, T = mb.done("SM_Tree_"+kind, ["M_Bark", "M_Moss", "M_Leaf"]); ob = [add("SM_Tree_"+kind, me, "Kit")]
    if kind == "A": U = [(np.array([[0, 0, -.3], [.1, 0, 4.5]]), .60, .48)]
    elif kind == "B": U = [(np.array([[0, 0, -.3], [pt_x(pts, 2.4), .12, 2.4]]), .70, .60), (np.array([[pt_x(pts, 2.2), .12, 2.2], [pt_x(pts, 5), .2, 5]]), .60, .5)]
    else: U = [(np.array([[0, 0, -.3], [0, 0, 2.5]]), .85, .75)]+[(np.array([at(s[0], .06)[0], at(s[0], .3)[0]]), .46, .38) for s in stems]
    for i, (ax, ra, rb) in enumerate(U): ob.append(ucx_cyl("UCX_SM_Tree_%s_%02d" % (kind, i), ax, ra, rb))
    log("SM_Tree_"+kind, "tris", len(T), "cao %.1f m" % V[:, 2].max(), "tan", np.ptp(V[:, 0]).round(1), np.ptp(V[:, 1]).round(1)); return ob
def pt_x(p, z): return float(np.interp(z, p[:, 2], p[:, 0]))
def hull(name, V):
    import bmesh
    bm = bmesh.new(); [bm.verts.new(v) for v in np.asarray(V, float).tolist()]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"]+r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(name, me, "Kit")
def ucx_cyl(name, ax, ra, rb):
    th = np.arange(8)/8*6.28318; c = np.column_stack([np.cos(th), np.sin(th), 0*th]); return hull(name, np.vstack([ax[0]+c*ra, ax[1]+c*rb]))

def make_root(name, seed, n, L):
    rng = np.random.default_rng(seed); mb = MB(); c0 = np.array([0, 0, 0.])
    for i in range(n):
        a = i*2*math.pi/n+rng.uniform(-.35, .35); u = np.array([math.cos(a), math.sin(a), 0]); m = 9; s = np.linspace(-.06, 1, m); l = L*rng.uniform(.65, 1); wob = np.cumsum(rng.normal(0, .075, m))*l/1.2
        q = u*(s*l)[:, None]+np.array([-u[1], u[0], 0])*wob[:, None]; q[:, 2] = .07+.05*np.sin(s*9+rng.uniform(0, 6))-.30*np.clip(s-.55, 0, 1); r = .115*(1-s*.75)*rng.uniform(.7, 1.1); mb.tube(q, r, 6, 0, 1, .1, None, (0, 0), rng)
        p, d = at(q, .5); w = walk(rng, p, side(rng, d, .7), l*.45, 4, .1, 0, 0); w[:, 2] = np.linspace(p[2], -.12, 5); mb.tube(w, np.linspace(.05, .015, 5), 5, 0, None, .08, None, (0, 0), rng)
    me, V, T = mb.done(name, ["M_Bark", "M_Moss"]); log(name, "tris", len(T), "kich thuoc", np.ptp(V, 0).round(2), "zmax %.2f" % V[:, 2].max()); return [add(name, me, "Kit")]

def make_rock(name, seed, dim, cuts):
    import bmesh
    rng = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); bm.verts.ensure_lookup_table()
    V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    for i in range(cuts):  # vat phang ngau nhien cho giong da nut
        n = norm(rng.normal(0, 1, 3)); k = rng.uniform(.52, .86); e = V@n-k; V = V-np.where(e > 0, e*.98, 0)[:, None]*n
    q = V*1.0; nz = noise(q[:, 0]+q[:, 2]*.7, q[:, 1]-q[:, 2]*.6, .55, seed)+.5*noise(q[:, 0]-q[:, 2], q[:, 1]+q[:, 2], .24, seed+1); V = V*(1+.03*nz)[:, None]
    V = V*np.array(dim)/2; V[:, 2] += dim[2]*.5*.28; N = np.zeros_like(V); fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    keep = V[T][:, :, 2].max(1) > -.45*dim[2]*.5; T = T[keep]; fn = fn[keep]
    for k in range(3): np.add.at(N, T[:, k], fn)
    u, iv = np.unique(T, return_inverse=True); T = iv.reshape(-1, 3); V = V[u]; N = norm(N[u]); f = N[:, 2]+.6*noise(V[:, 0], V[:, 1], .5, 21)-.95
    (V, f), T = split_iso([V, f], T, f); mi = (f[T].mean(1) > 0).astype(int)
    me = mk_mesh(name, V, T, V[:, :2]*.5+V[:, 2:]*[.0, .5], ["M_Stone", "M_Moss"], mi); me.set_sharp_from_angle(angle=math.radians(24)); o = [add(name, me, "Kit")]
    dirs = np.array([[math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)] for b in (-.5, 0, .5, 1.05) for a in np.arange(7)/7*6.283]+[[0, 0, 1]]); o.append(hull("UCX_%s_00" % name, V[np.unique((V@dirs.T).argmax(0))]))
    log(name, "tris", len(T), "kich thuoc", np.ptp(V, 0).round(2)); return o

def make_grass(name, seed, blades, segs, hgt, rad_, width, lean, curve, mats, pmix, wind_dir=None):
    rng = np.random.default_rng(seed); mb = MB()
    for i in range(blades):
        a = rng.uniform(0, 6.283); rr = rad_*math.sqrt(rng.random()); p = np.array([rr*math.cos(a), rr*math.sin(a), -.04]); h = hgt*rng.uniform(.6, 1.15)
        da = a+rng.normal(0, .9) if wind_dir is None else wind_dir+rng.normal(0, .45); u = np.array([math.cos(da), math.sin(da), 0]); sd = norm(np.array([-u[1], u[0], 0])+rng.normal(0, .5, 3)*[1, 1, 0]); ln = lean*rng.uniform(.5, 1.4); V = []; N = []; q = p.copy()
        for k in range(segs):
            s = k/segs; w = width*(1-.55*s)*rng.uniform(.9, 1.1); V += [q-sd*w/2, q+sd*w/2]; g = min(ln+curve*s*1.6, 1.62); q = q+(u*math.sin(g)+np.array([0, 0, math.cos(g)]))*h/segs
        V.append(q); V = np.array(V); T = []
        for k in range(segs-1): T += [[2*k, 2*k+1, 2*k+3], [2*k, 2*k+3, 2*k+2]]
        T.append([2*segs-2, 2*segs-1, 2*segs]); f = np.cross(sd, u*.3+[0, 0, 1]); N = norm(np.tile(np.array([0, 0, 1.])+.35*f, (len(V), 1))); t = np.r_[np.repeat(np.arange(segs)/segs, 2), 1]
        mb.push(V, np.array(T), np.column_stack([np.r_[np.tile([0., 1.], segs), .5], t]), N, int(rng.random() < pmix), t**1.5)
    me, V, T = mb.done(name, mats); log(name, "tris", len(T), "kich thuoc", np.ptp(V, 0).round(2)); assert len(T) < 200; return [add(name, me, "Kit")]

# ------------------------------------------------------------------ build kit
TERR, TERR_TRIS = build_terrain()
KIT = {}
for k, sd in (("A", 11), ("B", 27), ("C", 35)): KIT["SM_Tree_"+k] = make_tree(k, sd)
KIT["SM_Root_A"] = make_root("SM_Root_A", 5, 6, 1.35); KIT["SM_Root_B"] = make_root("SM_Root_B", 6, 4, 1.7)
KIT["SM_Rock_A"] = make_rock("SM_Rock_A", 3, (1.9, 1.5, 1.7), 16); KIT["SM_Rock_B"] = make_rock("SM_Rock_B", 8, (3.8, 2.6, 2.9), 18); KIT["SM_Rock_C"] = make_rock("SM_Rock_C", 14, (1.0, .85, .75), 13)
KIT["SM_Grass_A"] = make_grass("SM_Grass_A", 1, 62, 2, .27, .62, .030, .35, .5, ["M_Grass", "M_DryGrass"], .35)
KIT["SM_Grass_B"] = make_grass("SM_Grass_B", 2, 39, 3, .95, .50, .026, .16, .75, ["M_DryGrass", "M_Grass"], .18)
KIT["SM_Grass_C"] = make_grass("SM_Grass_C", 4, 39, 3, .80, .60, .028, .75, .8, ["M_DryGrass", "M_Grass"], .12, 0.0)

# ------------------------------------------------------------------ heightfield.json
g = np.arange(-300, 301, 2.0); GX, GY = np.meshgrid(g, g); hf = height(np.column_stack([GX.ravel(), GY.ravel()]))
json.dump({"units": "cm", "axes": "UE: X bac, Y dong", "origin_x": -30000, "origin_y": -30000, "step": 200, "nx": len(g), "ny": len(g),
           "order": "z[iy*nx+ix], x=origin_x+ix*step, y=origin_y+iy*step, noi suy song tuyen tinh", "z": [round(v*100, 1) for v in hf.tolist()]},
          open(os.path.join(OUT, "heightfield.json"), "w"))
log("heightfield", len(g), "x", len(g))

# ------------------------------------------------------------------ placements
rng = np.random.default_rng(SEED); PL, GR = [], []; KEEP = {"x": [], "y": [], "r": []}
HGT = {"SM_Tree_A": 19.4, "SM_Tree_B": 17.4, "SM_Tree_C": 17.0}
P01, P04, P10, P14 = RP[0], RP[3], RP[9], RP[13]
TWR = (-28., -32.)  # thap phia tay nam cua thanh, nhin duoc tu bo P01
def slit(X, Y):
    m = np.zeros(np.shape(X), bool)
    f, s = frm(X, Y, P01[0], P01[1], math.degrees(math.atan2(TWR[1]-P01[1], TWR[0]-P01[0]))); m |= (f > -4) & (np.abs(s) < 8.5)
    for o, deg, f0 in SEA: f, s = frm(X, Y, o[0], o[1], deg); m |= (f > f0) & (np.abs(s) < 7+.045*f)
    f, s = frm(X, Y, P04[0], P04[1], 226.); m |= (f > 0) & (np.abs(s) < 7.5)
    return m
def ground(x, y, r=.5, sink=.05):
    q = np.array([[x, y], [x+r, y], [x-r, y], [x, y+r], [x, y-r]]); return float(height(q).min())-sink
def put(asset, x, y, yaw, sc, group, collide, sink=.05, r=.5, lst=PL):
    lst.append({"asset": asset, "x": round(x*100, 1), "y": round(y*100, 1), "z": round(ground(x, y, r, sink)*100, 1), "yaw": round(float(yaw) % 360, 1), "pitch": 0, "roll": 0, "scale": round(float(sc), 3), "group": group, "collide": collide})
TX, TY = [], []
def tree(x, y, yaw, sc, grp, asset=None):
    asset = asset or ("SM_Tree_A", "SM_Tree_B", "SM_Tree_C")[int(rng.choice(3, p=[.45, .27, .28]))]; sc = min(sc, 21.8/HGT[asset]); put(asset, x, y, yaw, sc, grp, True); TX.append(x); TY.append(y)
def free(x, y, r): return not TX or (np.hypot(np.array(TX)-x, np.array(TY)-y)).min() > r
# hai cay khung bia rung P10 (dat tay). Trai: goc lon; phai: than nghieng vuon canh qua duong
FRAME = [("SM_Tree_C", -75.6, -61.0, 350, 1.15), ("SM_Tree_B", -84.3, -46.6, -35, 1.12)]
for a, x, y, w, s in FRAME: tree(x, y, w, s, "frame", a)
def scatter(n, rmin, pred, grp, tries=26000, dmin=4.2, smin=.85, smax=1.2):
    P = rng.uniform(-262, 262, (tries, 2)); X, Y, r, c, _, g = F = fields(P); d, _ = nearest(P, BOTH); ok = (r > np.maximum(95.6, g+1.5)) & (c > 14) & (d > dmin) & ~slit(X, Y) & pred(X, Y, r, c, d, g)
    # chua tam nhin tu doan cuoi duong mon ve thanh
    ok &= ~reveal(X, Y); k = 0
    for x, y in P[ok]:
        if k >= n: break
        if free(x, y, rmin*rng.uniform(.9, 1.25)): tree(x, y, rng.uniform(0, 360), rng.uniform(smin, smax), grp); k += 1
    return k
def reveal(X, Y):
    m = np.zeros(np.shape(X), bool)
    for ox, oy in ((-84.5, -59.5), (-82, -55.5), (P10[0], P10[1])):
        for deg in np.arange(6, 65, 3.): f, s = frm(X, Y, ox, oy, deg); m |= (f > -1) & (f < 40) & (np.abs(s) < 2.6)
    for deg in np.arange(12, 70, 4.): f, s = frm(X, Y, -87.6, -64.2, deg); m |= (f > 0) & (f < 16) & (np.abs(s) < 3.0)
    return m
iP10 = int(np.argmin(np.hypot(*(PATH[:, :2]-P10[:2]).T))); FP = PATH[:iP10, :2]
band = lambda X, Y, r, c, d, g: nearest(np.column_stack([X, Y]), FP)[0] < 26
n1 = scatter(170, 5.6, band, "forest_path"); n2 = scatter(135, 6.0, lambda X, Y, r, c, d, g: r-g < 20, "forest_edge"); n3 = scatter(170, 13, lambda X, Y, r, c, d, g: r > 0, "forest", 60000, smin=.9, smax=1.3)
log("trees path/edge/deep", n1, n2, n3)

LINK = {}
def spawn(e, c):
    o = bpy.data.objects.new("i_"+e["asset"], bpy.data.meshes[e["asset"]]); o.location = (e["x"]/100, -e["y"]/100, e["z"]/100); o.rotation_euler = (0, 0, -math.radians(e["yaw"])); o.scale = (e["scale"],)*3; col(c).objects.link(o); return o
for e in PL: spawn(e, "Placed")
def setkit(v):
    lc = bpy.context.view_layer.layer_collection.children.get("Kit"); lc.exclude = v
setkit(True)
# khoi thanh tam chi de kiem tam nhin: tuong 72x64x8 va hai thap gia dinh
def box(n, x0, x1, y0, y1, z0, z1):
    V = np.array([[x, -y, z] for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); Q = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], Q); me.materials.append(mat("M_Stone")); return add(n, me, "PREVIEW_Castle")
box("PREVIEW_wall", -32, 32, -36, 36, 11.5, 20); box("PREVIEW_towerSW", -32, -24, -36, -28, 11.5, 30); box("PREVIEW_towerSE", -32, -23, 26, 35, 11.5, 36)
dg = bpy.context.evaluated_depsgraph_get
CP = np.array([[-32, y, z] for y in range(-34, 35, 6) for z in (14, 17, 19.6)]+[[-32, y, z] for y in (-34, -30, 28, 33) for z in (22, 25, 28.5)]+[[-32, y, z] for y in (28, 33) for z in (31, 34.5)]+[[x, -36, z] for x in range(-28, 32, 8) for z in (15, 19)], float)
def visible(ex, ey, ez):
    o = Vector((ex, -ey, ez)); v = []
    for p in CP:
        t = Vector((p[0], -p[1], p[2])); d = t-o; L = d.length; hit, loc, *_ = scene.ray_cast(deps, o, d/L, distance=L-.4); v.append(not hit)
    return np.array(v)
def clear_path():
    """Bo cay co canh/la thap hon 2,7 m trong khoang 1,5 m moi ben tim duong (tru hai cay khung)."""
    bpy.context.view_layer.update(); dp = dg(); kill = set(); tn = norm(np.gradient(PATH[:, :2], axis=0)); low = []
    for i in range(0, len(PATH), 2):
        for q in (-1.5, -.75, 0, .75, 1.5):
            x, y = PATH[i, :2]+np.array([-tn[i, 1], tn[i, 0]])*q; h, loc, _, _, ob, _ = scene.ray_cast(dp, Vector((x, -y, PATH[i, 2]+.35)), Vector((0, 0, 1)), distance=2.35)
            if h and ob.name.startswith("i_SM_Tree"): kill.add(ob.name); low.append(loc.z-PATH[i, 2])
    n = 0
    for nm in kill:
        ob = bpy.data.objects[nm]; k = min(range(len(TX)), key=lambda j: math.hypot(TX[j]-ob.location.x, TY[j]+ob.location.y)); e = min((e for e in PL if "Tree" in e["asset"]), key=lambda e: math.hypot(e["x"]/100-ob.location.x, e["y"]/100+ob.location.y))
        if e["group"] == "frame": log("canh cay khung thap tren duong", min(low)); continue
        PL.remove(e); TX.pop(k); TY.pop(k); bpy.data.objects.remove(ob); n += 1
    return n
log("bo cay sa xuong duong", clear_path())
st = [i for i in range(int(np.searchsorted(PS, 58)), iP10-1) if True]; sam = [st[0]]
for i in st:
    if PS[i]-PS[sam[-1]] > 4: sam.append(i)
sam = [i for i in sam if PS[iP10]-PS[i] > 12]; added = 0
for it in range(5):
    bpy.context.view_layer.update(); deps = dg(); vis = {}; todo = []
    for i in sam:
        v = visible(PATH[i, 0], PATH[i, 1], PATH[i, 2]+1.9); vis[i] = v.mean()
        if v.mean() > .06: todo.append((i, CP[v]))
    log("che thanh vong", it, "diem con thay >6%:", len(todo), "lon nhat %.2f" % max(vis.values()))
    if it == 4: break
    if it == 3: log("bo cay sa xuong duong", clear_path()); continue
    for i, pts in todo:
        for tgt in (pts[0], pts[len(pts)//2], pts[-1]):
            yg = added % 3 != 0 or PS[iP10]-PS[i] < 50; o = PATH[i, :2]; u = norm(tgt[:2]-o); cand = [o+u*f+np.array([-u[1], u[0]])*s for f in np.arange(5, 60, 1.5) for s in (0, .8, -.8, 1.6, -1.6)]
            C = np.array(cand); X, Y, r, c, _, g = fields(C); d, _ = nearest(C, BOTH); ok = (r > np.maximum(95.6, g+1)) & (c > 14) & (d > (5.0 if yg else 4.2)) & ~slit(X, Y) & ~reveal(X, Y)
            for x, y in C[ok]:
                if free(x, y, 2.7 if yg else 3.6): n0 = len(PL); tree(x, y, rng.uniform(0, 360), rng.uniform(.42, .6) if yg else rng.uniform(.8, 1.0), "forest_screen", "SM_Tree_A" if yg else None); spawn(PL[n0], "Placed"); added += 1; break
log("cay che them", added)

# da
RKR = {"SM_Rock_A": 1.0, "SM_Rock_B": 2.0, "SM_Rock_C": .55}; RX = []
def rocks(n, pred, grp, p, smin, smax, gap=2.5, tries=30000, box_=None):
    b = box_ or (-262, 262, -262, 262); P = np.column_stack([rng.uniform(b[0], b[1], tries), rng.uniform(b[2], b[3], tries)]); X, Y, r, c, _, g = fields(P); d, _ = nearest(P, BOTH); d14 = np.hypot(X-P14[0], Y-P14[1]); ok = pred(X, Y, r, c, d, g) & (d14 > 9) & (r > 50.5) & (d > 3.3); k = 0
    for (x, y), dd in zip(P[ok], d[ok]):
        if k >= n: break
        a = str(rng.choice(list(RKR), p=p)); s = rng.uniform(smin, smax); R = RKR[a]*s
        if dd < 3.05+R or any(math.hypot(x-q[0], y-q[1]) < gap*.4+.75*(R+q[2]) for q in RX) or not free(x, y, 1.0+R): continue
        put(a, x, y, rng.uniform(0, 360), s, grp, True, sink=.17*R, r=.6*R); RX.append((x, y, R)); k += 1
    return k
q1 = rocks(20, lambda X, Y, r, c, d, g: (np.hypot(X-P01[0], Y-P01[1]) < 27) & (c > -7) & (c < 13), "shore_start", [.4, .4, .2], .8, 1.5, box_=(-192, -132, -198, -138))
q1 += rocks(16, lambda X, Y, r, c, d, g: (np.hypot(X-P01[0], Y-P01[1]) < 24) & (c > 8), "shore_start", [.45, .3, .25], .7, 1.3, box_=(-175, -138, -192, -145))
q2 = rocks(40, lambda X, Y, r, c, d, g: (c > -5) & (c < 7), "shore", [.35, .45, .2], .8, 1.7)
q3 = rocks(26, lambda X, Y, r, c, d, g: (d < 8) & (c > 12) & (r > 92), "wayside", [.45, .1, .45], .6, 1.1)
q4 = rocks(14, lambda X, Y, r, c, d, g: (r > 51) & (r < 90) & (d > 5), "glade", [.4, .15, .45], .6, 1.1)
log("rocks", q1, q2, q3, q4)
# re: cum re quanh goc cay gan duong va ven duong (khong va cham)
rk = 0
for i in np.argsort(nearest(np.column_stack([TX, TY]), BOTH)[0])[:90]:
    x, y = TX[i], TY[i]; dd, jj = nearest(np.array([[x, y]]), BOTH); u = norm(BOTH[jj[0]]-np.array([x, y])); s = rng.uniform(.8, 1.15); f = min(rng.uniform(1.0, 1.9), dd[0]-2.15-1.6*s)
    if f < .2 or rk >= 46: continue
    a = rng.uniform(-.7, .7); q = np.array([x, y])+f*np.array([u[0]*math.cos(a)-u[1]*math.sin(a), u[0]*math.sin(a)+u[1]*math.cos(a)])
    if nearest(q[None], BOTH)[0][0] < 2.05+1.45*s or math.hypot(*q) < 95: continue
    put(("SM_Root_A", "SM_Root_B")[rk % 2], q[0], q[1], rng.uniform(0, 360), s, "roots", False, sink=.03, r=.7); rk += 1
for e in PL:
    if "Tree" not in e["asset"]: spawn(e, "Placed")
log("roots", rk)

# co
P = np.column_stack([rng.uniform(-112, 112, 140000), rng.uniform(-112, 112, 140000)]); X, Y, r, c, _, g = fields(P); d, _ = nearest(P, BOTH); d14 = np.hypot(X-P14[0], Y-P14[1])
w = .055+.95*np.exp(-np.maximum(d-2, 0)/6.5)+.75*np.exp(-np.maximum(d14-6, 0)/7)+.30*np.exp(-np.hypot(X-P10[0], Y-P10[1])/11); patch = .8+.5*(noise(X, Y, 7, 12)*.5+.5); ok = (r > 49.5) & (r < g+2) & (d > 2.15) & (d14 > 6.6) & (rng.random(len(P)) < w*patch*1.15)
def cell_thin(P, idx, s):  # bo cum chong nhau
    k = np.floor(P[idx]/s).astype(int); _, u = np.unique(k[:, 0]*10007+k[:, 1], return_index=True); return idx[np.sort(u)]
idx = cell_thin(P, np.where(ok)[0], .55); idx = rng.permutation(idx)[:8300]
F1 = rng.uniform(-240, 240, (240000, 2)); fd, _ = nearest(F1, FP); fb, _ = nearest(F1, BOTH); _, _, fr, fc, _, fg = fields(F1); fi = np.where((fd < 9) & (fb > 2.2) & (fr > fg+1) & (fc > 13) & (rng.random(len(F1)) < .75*np.exp(-(fd-2.2)/4)))[0]; fi = cell_thin(F1, fi, .6)[:1300]
A14 = rng.uniform(0, 6.283, 16); R14 = 6*np.sqrt(rng.uniform(.18, .95, 16)); I14 = np.column_stack([P14[0]+R14*np.cos(A14), P14[1]+R14*np.sin(A14)]); I14 = I14[nearest(I14, BOTH)[0] > 2.1]
def grass(Q, probs, smin, smax, grp, far=None):
    z = height(Q)
    for (x, y), zz, i in zip(Q, z, range(len(Q))):
        a = int(rng.choice(3, p=probs)); s = rng.uniform(smin, smax)*(1 if far is None else far[i]); yaw = rng.uniform(0, 360) if a != 2 else 25+rng.normal(0, 22)
        GR.append({"asset": "SM_Grass_"+"ABC"[a], "x": round(x*100, 1), "y": round(y*100, 1), "z": round(zz*100-1, 1), "yaw": round(yaw % 360, 1), "pitch": 0, "roll": 0, "scale": round(s, 3), "group": grp, "collide": False})
grass(P[idx], [.24, .44, .32], .8, 1.25, "glade", 1+.45*ss(8, 26, np.minimum(d[idx], d14[idx]))); grass(F1[fi], [.66, .16, .18], .7, 1.1, "forest_path"); grass(I14, [1, 0, 0], .55, .8, "p14_ring")
for e in GR: spawn(e, "Grass")
json.dump(PL, open(os.path.join(OUT, "placements_island.json"), "w"), indent=0); json.dump(GR, open(os.path.join(OUT, "placements_grass.json"), "w"), indent=0)
log("placements", len(PL), "grass", len(GR), len(idx), len(fi), len(I14))

# ------------------------------------------------------------------ kiem bang so, tren LUOI that (ray cast) va tren JSON
bpy.context.view_layer.update(); rep = {}
from mathutils.bvhtree import BVHTree
VV, TT, off = [], [], 0
for o in TERR:
    me = o.data; v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", v); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", t); VV.append(v.reshape(-1, 3)); TT.append(t.reshape(-1, 3)+off); off += len(me.vertices)
bvh = BVHTree.FromPolygons(np.vstack(VV).tolist(), np.vstack(TT).tolist(), all_triangles=True)
def mz(x, y): return bvh.ray_cast(Vector((x, -y, 60)), Vector((0, 0, -1)))[0].z
rep["route"] = [{"id": r[0], "csv_cm": r[3]*100, "mesh_cm": round(mz(r[1], r[2])*100, 1)} for r in ROUTE]
rep["route_max_err_cm"] = max(abs(a["csv_cm"]-a["mesh_cm"]) for a in rep["route"])
tan = norm(np.gradient(PATH[:, :2], axis=0)); lat = 0; slopes = []; HF = hf.reshape(len(g_ := np.arange(-300, 301, 2.0)), -1); hfe = 0
for i in range(0, len(PATH), 3):
    n = np.array([-tan[i, 1], tan[i, 0]])
    for s in (-2, -1, 0, 1, 2):
        q = PATH[i, :2]+n*s; z = mz(*q); lat = max(lat, abs(z-PATH[i, 2]))
        fx, fy = (q+300)/2; a, b = int(fx), int(fy); u, v = fx-a, fy-b; hfe = max(hfe, abs((HF[b, a]*(1-u)+HF[b, a+1]*u)*(1-v)+(HF[b+1, a]*(1-u)+HF[b+1, a+1]*u)*v-z))
    if i+5 < len(PATH):
        for s in (-1.5, 0, 1.5): slopes.append((math.degrees(math.atan(abs(mz(*(PATH[i+5, :2]+n*s))-mz(*(PATH[i, :2]+n*s)))/max(.3, np.linalg.norm(PATH[i+5, :2]-PATH[i, :2])))), PS[i]))
rep["lateral_2m_max_err_cm"] = round(lat*100, 1); rep["max_slope_along_deg"] = round(max(slopes)[0], 1); rep["max_slope_at_m"] = round(max(slopes)[1], 1); rep["heightfield_vs_mesh_on_path_cm"] = round(hfe*100, 1)
th = np.radians(np.arange(0, 360, 3)); pl = [(abs(mz(R*math.cos(a), R*math.sin(a))-12), R*math.cos(a), R*math.sin(a)) for a in th for R in (5, 15, 25, 35, 42, 47.5)]
rep["platform_offenders_gt1cm"] = [[round(x, 2) for x in p] for p in pl if p[0] > .01]
T = np.array([[e["x"], e["y"]] for e in PL if "Tree" in e["asset"]])/100; R_ = [e for e in PL if "Rock" in e["asset"]]; RT = [e for e in PL if "Root" in e["asset"]]
rep["counts"] = {k: sum(e["asset"] == k for e in PL+GR) for k in KIT}; rep["trees"] = len(T); rep["rocks"] = len(R_); rep["roots"] = len(RT); rep["grass"] = len(GR)
rep["tree_path_min_cm"] = round(float(nearest(T, BOTH)[0].min())*100, 1); rep["tree_min_radius_cm"] = round(float(np.hypot(*T.T).min())*100, 1)
rq = np.array([[e["x"], e["y"]] for e in R_])/100; rep["rock_path_min_center_cm"] = round(float(nearest(rq, BOTH)[0].min())*100, 1)
rq = np.array([[e["x"], e["y"]] for e in RT])/100; rep["root_path_min_center_cm"] = round(float(nearest(rq, BOTH)[0].min())*100, 1)
gq = np.array([[e["x"], e["y"]] for e in GR])/100; rep["grass_path_min_cm"] = round(float(nearest(gq, BOTH)[0].min())*100, 1); rep["grass_in_p14_ring"] = [e["asset"] for e in GR if math.hypot(e["x"]/100-P14[0], e["y"]/100-P14[1]) < 6]
rep["z_check_max_float_cm"] = round(max(e["z"]-mz(e["x"]/100, e["y"]/100)*100 for e in PL), 1)
deps = dg(); cv = {}
for i in sam+[iP10]: cv["%.0f m" % PS[i]] = round(float(visible(PATH[i, 0], PATH[i, 1], PATH[i, 2]+1.7).mean()), 3)
rep["castle_visible_fraction_by_path_m"] = cv; rep["P10_at_m"] = round(float(PS[iP10]), 1)
def twr(ex, ey, t, zs):
    o = Vector((ex, -ey, hz(ex, ey)+1.7)); k = 0
    for z in zs:
        for dy in (-3, 0, 3): q = Vector((t[0]-4, -(t[1]+dy), z)); d_ = q-o; k += not scene.ray_cast(deps, o, d_/d_.length, distance=d_.length-.5)[0]
    return k/(3*len(zs))
rep["P01_tower_SW_visible"] = twr(P01[0], P01[1], TWR, (15, 18, 21, 24, 27, 29.5)); rep["P01_tower_SE_visible"] = twr(P01[0], P01[1], (-28, 30.5), (22, 26, 30, 35))
def sea(ex, ey, degs):
    e = hz(ex, ey)+1.7; o = Vector((ex, -ey, e)); out = []
    for a in degs:
        n = 0
        for dist in (300, 400, 600, 1000, 2000):
            q = Vector((ex+dist*math.cos(math.radians(a)), -(ey+dist*math.sin(math.radians(a))), 0)); d_ = q-o; n += not scene.ray_cast(deps, o, d_/d_.length, distance=d_.length)[0]
        if n: out.append([round(float(a), 1), n])
    return out
rep["sea_seen_from_P10_deg_n5"] = sea(P10[0], P10[1], np.arange(-30, 20, 1.)); rep["sea_seen_from_P14_deg_n5"] = sea(P14[0], P14[1], np.arange(50, 100, 1.)); rep["sea_seen_from_P04"] = sea(P04[0], P04[1], np.arange(200, 251, 2.))
def group_vis(ex, ey, h):
    o = Vector((ex, -ey, hz(ex, ey)+h)); G = {"gate": [(-32, y, z) for y in (-2, 0, 2) for z in (12.8, 15, 18)], "towerSW": [(-32, y, z) for y in (-34.5, -32, -29.5) for z in (16, 20, 24, 28.5)], "towerSE": [(-32, y, z) for y in (27, 30, 33.5) for z in (16, 21, 27, 34)]}; out = {}
    for k, pts in G.items():
        n = 0
        for q in pts: d_ = Vector((q[0], -q[1], q[2]))-o; n += not scene.ray_cast(deps, o, d_/d_.length, distance=d_.length-.4)[0]
        out[k] = round(n/len(pts), 2)
    return out
rep["reveal_parts_visible"] = {"P10_eye1.7": group_vis(P10[0], P10[1], 1.7), "P10_cam_3m_back": group_vis(-81.6, -54.6, 2.2), "approach_(-87.6,-64.2)": group_vis(-87.6, -64.2, 2.0)}; rep["low_branch_trees_over_path_final"] = clear_path()
rep["terrain_tris"] = TERR_TRIS; rep["coast_extent_m"] = [round(float(np.ptp(COAST[:, 0])), 1), round(float(np.ptp(COAST[:, 1])), 1)]; rep["frame_trees"] = [e for e in PL if e["group"] == "frame"]
json.dump(rep, open(os.path.join(REP, "check_build.json"), "w"), indent=1); print(json.dumps({k: v for k, v in rep.items() if k != "route"})); print([(a["id"], a["mesh_cm"]) for a in rep["route"]])

# ------------------------------------------------------------------ export
setkit(False)
for c in ("Placed", "Grass"): bpy.context.view_layer.layer_collection.children[c].exclude = True
def export(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(ISL, name+".fbx"), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, colors_type='LINEAR')
if not NOEXPORT:
    import contextlib, io
    for n, o in KIT.items():
        with contextlib.redirect_stdout(io.StringIO()): export(o, n)
    for o in TERR:
        with contextlib.redirect_stdout(io.StringIO()): export([o], o.name)
    log("export xong")
bpy.ops.object.select_all(action='DESELECT'); setkit(True); [setattr(bpy.context.view_layer.layer_collection.children[c], 'exclude', False) for c in ('Placed', 'Grass')]; col("PREVIEW_Castle").hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); log("saved")
