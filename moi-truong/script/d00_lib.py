# -*- coding: utf-8 -*-
"""Lâu đài: khối, va chạm, xuất FBX. Hệ (u đông, v bắc, y cao), mét, thuận tay phải, trùng pipeline/lau-dai/bo_cuc.py.
Mọi lưới của lâu đài dùng chung một gốc: đặt vào map tại bo_cuc.dao(0, 0, 0), không xoay. Blender (X, Y, Z) = (v, -u, y) nên Unreal (X, Y, Z) = (v, u, y)."""
import os, sys, math, json
import numpy as np
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
sys.dont_write_bytecode = True
for _p in (DVK+'/pipeline/lau-dai', DVK+'/models/moi-truong/script'):
    if _p not in sys.path: sys.path.insert(0, _p)
import bo_cuc as L
FBX = DVK+'/models/moi-truong/fbx/'; BT = L.BT
F6 = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
NOI = .12      # phần tường chui vào tường khác để không hở mép
def hop8(u0, u1, v0, v1, y0, y1): return np.array([(u, v, y) for u in (u0, u1) for v in (v0, v1) for y in (y0, y1)], float)
def dai8(p, q, rong, day):
    """Dải dốc: mặt trên qua p, q (u, v, y), rộng theo phương ngang, dày xuống dưới."""
    p, q = np.array(p, float), np.array(q, float); d = q-p; n = np.array([-d[1], d[0], 0]); n = n/np.linalg.norm(n)*rong/2; z = np.array([0, 0, day]); return np.array([a+b+c for a in (p, q) for b in (-n, n) for c in (-z, 0*z)])
class Luoi:
    """Túi tam giác: V đỉnh, T tam giác, UV theo góc, M vật liệu, C màu đỉnh; ucx: khối lồi va chạm."""
    def __init__(s, ten): s.ten = ten; s.V, s.T, s.UV, s.M, s.C, s.n, s.ucx, s.slot = [], [], [], [], [], 0, [], []
    def vl(s, m):
        if m not in s.slot: s.slot.append(m)
        return s.slot.index(m)
    def them(s, V, T, UV, m, C):
        T = np.asarray(T, int); s.V.append(np.asarray(V, float)); s.T.append(T+s.n); s.UV.append(np.asarray(UV, float)); s.M.append(np.full(len(T), s.vl(m)) if isinstance(m, str) else np.asarray(m)); C = np.asarray(C, float); s.C.append(np.tile(C, (len(V), 1)) if C.ndim == 1 else C); s.n += len(V)
    def khoi(s, P, m, thay=True, cham=True, mau=(.1, .1, 1, .5), o=2.):
        """khối lồi 8 đỉnh (thứ tự của hop8)"""
        P = np.asarray(P, float)
        if cham: s.ucx.append(P)
        if not thay: return
        c = P.mean(0)
        for f in F6:
            p = P[list(f)]; n = np.cross(p[1]-p[0], p[2]-p[0]); n = n if np.linalg.norm(n) > 1e-9 else np.cross(p[2]-p[0], p[3]-p[0])
            if n@(p.mean(0)-c) < 0: p = p[::-1]
            k = int(abs(n).argmax()); a, b = ((1, 2), (0, 2), (0, 1))[k]; uv = p[:, [a, b]]/o; s.them(p, [(0, 1, 2), (0, 2, 3)], [uv[[0, 1, 2]], uv[[0, 2, 3]]], m, mau)
    def hop(s, u0, u1, v0, v1, y0, y1, m='Tho_Da', **k):
        if min(u1-u0, v1-v0, y1-y0) > .01: s.khoi(hop8(u0, u1, v0, v1, y0, y1), m, **k)
    def vat(s, P, m, b=.012, cham=False, mau=(0, 0, 1, .5), o=2., uv=None, lech=None):
        """khối 8 đỉnh vát cạnh. UV lặp: 1 = o mét, V dọc cạnh dài nhất; uv=(u0, v0, u1, v1): trải ô atlas lên từng mặt lớn"""
        P = np.asarray(P, float); cham and s.ucx.append(P); c = P.mean(0); E = [(0, 4), (0, 2), (0, 1)]; dai = np.array([np.linalg.norm(P[j]-P[i]) for i, j in E]); tr = [(P[j]-P[i])/max(1e-9, d) for (i, j), d in zip(E, dai)]; b = min(b, dai.min()*.3); L_ = int(dai.argmax()); bit = np.array([(4, 2, 1)]); ddv = np.random.default_rng(abs(int((c@[131., 71., 37.])*1000)) % 2**31).uniform(0, 1, 2) if lech is None else lech; V = {}
        for i in range(8):
            for k in range(3): V[i, k] = P[i]+sum((b if not i & (4 >> q) else -b)*tr[q] for q in range(3) if q != k)
        def dan(Q, k):
            Q = np.array(Q); n = np.cross(Q[1]-Q[0], Q[2]-Q[0]); f = 1
            if n@(Q.mean(0)-c) < 0: Q = Q[::-1]
            tq = [q for q in range(3) if q != k]; v_ = L_ if L_ in tq else (2 if 2 in tq else tq[1]); u_ = [q for q in tq if q != v_][0]; X = np.stack([(Q-P[0])@tr[u_], (Q-P[0])@tr[v_]], 1)
            if uv is not None: X = np.array(uv[:2])+np.clip(X/[max(dai[u_], 1e-6), max(dai[v_], 1e-6)], 0, 1)*(np.array(uv[2:])-uv[:2])
            else: X = X/o+ddv
            t = [(0, i, i+1) for i in range(1, len(Q)-1)]; s.them(Q, t, [X[list(q)] for q in t], m, mau)
        for k in range(3):
            for g in (0, 1): q = [i for i in range(8) if bool(i & (4 >> k)) == bool(g)]; dan([V[q[0], k], V[q[1], k], V[q[3], k], V[q[2], k]], k)
        for k in range(3):      # cạnh chạy theo trục k
            t1, t2 = [q for q in range(3) if q != k]
            for i in range(8):
                if i & (4 >> k): continue
                j = i | (4 >> k); dan([V[i, t1], V[i, t2], V[j, t2], V[j, t1]], t1)
        for i in range(8): dan([V[i, 0], V[i, 1], V[i, 2]], 0)
    def thanh(s, p, q, r, d, m, **k):
        """thanh từ p tới q, tiết diện r (ngang) x d (đứng), tim ở giữa"""
        p, q = np.array(p, float), np.array(q, float); t = (q-p)/np.linalg.norm(q-p); n = np.cross(t, (0, 0, 1.)); n = n/np.linalg.norm(n) if np.linalg.norm(n) > 1e-3 else np.array([1., 0, 0]); z = np.cross(n, t); s.vat(np.array([a+b*n*r/2+c*z*d/2 for a in (p, q) for b in (-1, 1) for c in (-1, 1)]), m, **k)
    def xoay(s, c, prof, m, n=20, mau=(0, 0, 1, .5), o=2., uv=None, truc=(0, 0, 1), g0=0, g1=2*math.pi, eo=None):
        """tròn xoay quanh trục qua c: prof [(r, h)], UV lặp o mét hoặc trải ô"""
        c, w = np.array(c, float), np.array(truc, float); w /= np.linalg.norm(w); a = np.cross(w, (1., 0, 0) if abs(w[0]) < .9 else (0, 1., 0)); a /= np.linalg.norm(a); b = np.cross(w, a); A = np.linspace(g0, g1, n+1); pr = np.array(prof, float); cd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; V, U = [], []; rm = pr[:, 0].max()
        for (r, h), l in zip(pr, cd):
            for t in A: k = r*(1+(eo(t, h) if eo else 0)); V.append(c+w*h+k*(a*math.cos(t)+b*math.sin(t))); U.append(((t-g0)*rm/o, l/o) if uv is None else (uv[0]+(uv[2]-uv[0])*(t-g0)/(g1-g0), uv[1]+(uv[3]-uv[1])*l/cd[-1]))
        N = n+1; T = []
        for i in range(len(pr)-1):
            for j in range(n): p0 = i*N+j; T += [(p0, p0+1, p0+N+1), (p0, p0+N+1, p0+N)]
        T = np.array(T); V = np.array(V); D = np.linalg.norm(np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), axis=1) > 1e-9; T = T[D]; U = np.array(U); s.them(V, T, U[T], m, mau)
    def ong(s, P, r, m, n=8, mau=(0, 0, 1, .5), o=2., uv=None, det=1.):
        """ống dọc đường P, r số hoặc danh sách; det: bẹp theo phương thứ hai"""
        P = np.array(P, float); k = len(P); r = np.broadcast_to(np.asarray(r, float), k); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); a = np.cross(T_[0], (0, 0, 1.) if abs(T_[0][2]) < .9 else (1., 0, 0)); V, U = [], []; cd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for i in range(k):
            a = a-(a@T_[i])*T_[i]; a /= np.linalg.norm(a); b = np.cross(T_[i], a)
            for j in range(n+1): t = 2*math.pi*j/n; V.append(P[i]+r[i]*(a*math.cos(t)+det*b*math.sin(t))); U.append((j/n*2*math.pi*r.max()/o, cd[i]/o) if uv is None else (uv[0]+(uv[2]-uv[0])*j/n, uv[1]+(uv[3]-uv[1])*cd[i]/cd[-1]))
        N = n+1; T = np.array([t for i in range(k-1) for j in range(n) for t in ((i*N+j, i*N+j+1, i*N+N+j+1), (i*N+j, i*N+N+j+1, i*N+N+j))]); U = np.array(U); s.them(V, T, U[T], m, mau); [s.them(np.r_[[P[e]], np.array(V)[e*N if e == 0 else (k-1)*N:][:N]], [(0, i+1, i+2)[::(-1 if e == 0 else 1)] for i in range(n)], np.tile(U[0], (n, 3, 1)), m, mau) for e in (0, -1) if r[e] > .004]
    def mat(s, f, nu, nv, m, o=2., uv=None, mau=(0, 0, 1, .5), hai=False, thung=None, lat=False):
        """mặt f(u, v) -> (u, v, y); mau có thể là hàm(u, v); thung(u, v) True thì bỏ ô; hai: thêm mặt sau"""
        g = [(i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]; V = np.array([f(*q) for q in g], float); N = nu+1; T = [t for j in range(nv) for i in range(nu) if not (thung and thung((i+.5)/nu, (j+.5)/nv)) for t in ((j*N+i, j*N+i+1, j*N+N+i+1), (j*N+i, j*N+N+i+1, j*N+N+i))]
        if not T: return
        T = np.array(T); T = T[:, ::-1] if lat else T; G = np.array(g); W_ = V.reshape(nv+1, N, 3); lu, lv = np.linalg.norm(np.diff(W_, axis=1), axis=2).sum(1).max(), np.linalg.norm(np.diff(W_, axis=0), axis=2).sum(0).max(); U = G*[lu/o, lv/o] if uv is None else np.array(uv[:2])+G*(np.array(uv[2:])-uv[:2]); C = np.array([mau(*q) for q in g]) if callable(mau) else mau; s.them(V, T, U[T], m, C); hai and s.them(V, T[:, ::-1], U[T[:, ::-1]], m, C)
    def gop(s): return np.concatenate(s.V), np.concatenate(s.T), np.concatenate(s.UV), np.concatenate(s.M), np.clip(np.concatenate(s.C), 0, 1)
    def tam_giac(s): return sum(map(len, s.T))
# ---------------------------------------------------------------- va chạm
def dau_tuong(h, k, a, dau, day):
    """Đầu tường tại a: ló ra hay lùi vào để góc kín mà không trùng mặt. h chạy theo u thắng ở v = 0, 28; còn lại v thắng."""
    s = -1 if dau == 0 else 1
    if h == 'h': return a+s*(L.NG/2 if k in (0, 28) else -(L.TR/2-NOI))
    return a-s*(L.NG/2-NOI) if a in (0, 28) else a+s*day/2
def doan_tuong(t, h, k):
    """Các hộp đặc của mặt tường tầng t: (a0, a1, dày, y0, y1) đã trừ cửa và lối tường thủng."""
    ds = L.tuong().get((t, h, k), []); y0, y1 = (L.TANG[t]-L.DAY_SAN if t else -1.3), L.TANG[t]+L.H1-L.DAY_SAN; o = []
    for i, (a, b, ng) in enumerate(ds):
        day = L.NG if ng else L.TR; p = a if i and ds[i-1][1] == a else dau_tuong(h, k, a, 0, day); q = b if i+1 < len(ds) and ds[i+1][0] == b else dau_tuong(h, k, b, 1, day); lo = []
        for c in L.CUA:
            if c[0] == t and c[1] == h and (c[3] if h == 'h' else c[2]) == k: m = c[2] if h == 'h' else c[3]; lo.append((m-c[4]/2, m+c[4]/2, L.TANG[t]+c[5]))
        if t == 0 and (h, k) == L.VO_DI[:2]: lo.append((*L.VO_DI[2:], 4.5))
        x = p
        for c0, c1, cy in sorted(lo):
            if c1 < p or c0 > q: continue
            o += [(x, c0, day, y0, y1), (c0, c1, day, cy, y1)]; o += [(c0, c1, day, y0, L.TANG[t]-.02)] if t == 0 else []; x = c1
        o.append((x, q, day, y0, y1))
    return [r for r in o if r[1]-r[0] > .02 and r[4]-r[3] > .02]
def hop_tuong(h, k, r, lech=0.):
    a0, a1, d, y0, y1 = r; return hop8(a0, a1, k-d/2, k+d/2, y0, y1) if h == 'h' else hop8(k-d/2, k+d/2, a0, a1, y0, y1)
MAT = sorted({(h, k) for (t, h, k) in L.tuong()})
def san_o(t):
    """Sàn tầng t thành hộp ngang, lỗ tròn cắt theo dải 0,4 m."""
    lo = [(u, v, r) for tt, u, v, r in L.LO_SAN if tt == t]; o = []
    r_ = L.RIENG
    for u0, v0, u1, v1, m in L.san(t):
        cat = [(r_['u1'], r_['v0']-.1, r_['u0']+.1, r_['v1']+.05)] if t == r_['tang']+1 and m == 'giap' else []
        cat += [(u-math.sqrt(max(0, r*r-(y+.2-v)**2)), y, u+math.sqrt(max(0, r*r-(y+.2-v)**2)), y+.4) for u, v, r in lo for y in np.arange(v-r, v+r-.01, .4) if u0 < u < u1 and v0 < v < v1]
        X = sorted({v0, v1, *[q for c in cat for q in (c[1], c[3]) if v0 < q < v1]})
        for a, b in zip(X, X[1:]):
            x = u0
            for c in sorted(c for c in cat if c[1] < (a+b)/2 < c[3]): o.append((x, c[0], a, b)); x = c[2]
            o.append((x, u1, a, b))
    gon = []
    for q in o:
        if q[1]-q[0] < .03 or q[3]-q[2] < .005: continue
        if gon and gon[-1][0] == q[0] and gon[-1][1] == q[1] and abs(gon[-1][3]-q[2]) < 1e-6: gon[-1] = (*gon[-1][:3], q[3])
        else: gon.append(q)
    return gon
MAI = [('SW', -22, -12, 0, 8, 9.6, 14., 'v'), ('SE', 12, 22, 0, 8, 9.6, 14., 'v'), ('W', -22, -8, 8, 18, 14.4, 20.4, 'u'), ('E', 8, 22, 8, 28, 14.4, 20.4, 'v')]
def mai_doc(m, ov=.55, day=.25):
    """Hai mặt dốc của mái: [(4 góc mặt trên), ...]; ov: chìa mép."""
    _, u0, u1, v0, v1, y0, y1, h = m; a0, a1, b0, b1 = (u0, u1, v0, v1) if h == 'v' else (v0, v1, u0, u1); c = (a0+a1)/2; doc = (y1-y0)/((a1-a0)/2); o = []
    for s in (-1, 1): mep = c+s*((a1-a0)/2+ov); y = y0-ov*doc; P = [(mep, b0, y), (mep, b1, y), (c, b1, y1), (c, b0, y1)]; o.append(np.array([(p, q, r) if h == 'v' else (q, p, r) for p, q, r in P], float))
    return o
def tam8(P, day):
    """Tấm nghiêng từ 4 góc mặt trên -> khối 8 đỉnh (dày xuống)."""
    A = np.asarray(P, float); return np.array([A[0]-[0, 0, day], A[0], A[1]-[0, 0, day], A[1], A[3]-[0, 0, day], A[3], A[2]-[0, 0, day], A[2]])
def thap_cao(u, v):
    """Đỉnh tháp tây bắc sau khi gãy."""
    a, b = (u+22)/14, (v-18)/10; return (20.5*(1-a)+25.*a)*(1-b)+(34.*(1-a)+30.*a)*b
# ---------------------------------------------------------------- xuất
def xuat(m, thu_muc='LauDai', blend=None):
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
    ra = lambda P: np.column_stack([P[:, 1], -P[:, 0], P[:, 2]]); V, T, UV, M, C = m.gop(); dg, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); V, C = V[dg], C[dg]; W = ra(V); me = bpy.data.meshes.new(m.ten); me.vertices.add(len(W)); me.vertices.foreach_set('co', W.astype('f').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32))
    for n in m.slot: me.materials.append(bpy.data.materials.get('M_'+n) or bpy.data.materials.new('M_'+n))
    me.polygons.foreach_set('material_index', M.astype(np.int32)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV.astype('f').ravel()); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', C[T.ravel()].astype('f').ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    me.update(calc_edges=True); me.validate(clean_customdata=False); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(getattr(m, 'goc_sac', 40))); ob = bpy.data.objects.new(m.ten, me); bpy.context.scene.collection.objects.link(ob); ds = [ob]
    import bmesh
    for i, P in enumerate(m.ucx):
        b = bmesh.new(); [b.verts.new(p) for p in ra(np.asarray(P))]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[g for g in set(r['geom_interior']+r['geom_unused']) if isinstance(g, bmesh.types.BMVert)], context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces); u = bpy.data.meshes.new('UCX_%s_%03d' % (m.ten, i)); b.to_mesh(u); b.free(); o = bpy.data.objects.new(u.name, u); bpy.context.scene.collection.objects.link(o); ds.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ds]; bpy.context.view_layer.objects.active = ob; d = FBX+thu_muc; os.makedirs(d, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=d+'/'+m.ten+'.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False)
    if blend: os.makedirs(os.path.dirname(blend), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    return dict(tam_giac=len(T), ucx=len(m.ucx), slot=m.slot, hop=[[round(float(x), 2) for x in V.min(0)], [round(float(x), 2) for x in V.max(0)]])
def dat(ten, u=0., v=0., y=0., yaw=0., pitch=0., roll=0., s=1., nhom='', cham=True):
    x, y_, z = L.dao(u, v, y); return dict(asset=ten, x=round(x*100, 1), y=round(y_*100, 1), z=round(z*100, 1), yaw=round(yaw % 360, 2), pitch=round(pitch, 2), roll=round(roll, 2), scale=s, group=nhom, collide=cham)
