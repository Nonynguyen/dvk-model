# -*- coding: utf-8 -*-
"""L13: lưới cho Painter và lưới cuối, dựng lại từ đúng công thức l08_do.py, l07_tran.py (hình, cỡ, gốc, UCX giữ nguyên).
DVK_TAM=<thư mục tạm> blender -b --factory-startup --python-exit-code 1 -t 6 -P l13_luoi.py -- <bộ Go|KimLoaiGom|VaiDa|Thuyen> [thap] [cao]
thap: tách mảnh, trải UV theo mét, gom vào 0..1, ghi <TAM>/<bộ>_low.fbx, <bộ>.npz, fbx/VillageHero/*.fbx, blender/Hero_<bộ>.blend, painter/luoi_<bộ>.json
cao : <TAM>/<bộ>_high.fbx, mỗi mảnh là voxel 2-6 mm đã bào cạnh, thêm thớ, nứt, lõm, mẻ, đinh."""
import os, sys, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l08_lib as LB
from l08_lib import *
import l13_bo as B
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--')+1:]; BO = A[0]; VIEC = A[1:] or ['thap', 'cao']; CACH = 3.2 if BO != 'Thuyen' else 0; PX = 2048
# ------------------------------------------------------------ ghi lại từng mảnh, UV theo mét
_them, _ong = Hinh.them, Hinh.ong; MIN = {'ChumNuoc': (2, 2), 'BinhGom': (1, 2), 'NoiGang': (1, 2), 'BaoTai': (2, 1), 'GheDau': (2, 1), 'De': (2, 1), 'ThungRuou': (1, 1), 'YenNgua': (1, 1), 'KhienVo': (1, 1)}
def them(s, V, F, m, uv=None, loc=None, chay=None, reu=None):
    if not hasattr(s, 'MT'): s.MT, s.PI, s.np = [], [], 0
    k0 = len(s.F); _them(s, V, F, 'VanGo' if m[0] == '@' and uv is None else m.replace('@', 'x'), uv, loc, chay, reu); n = len(s.F)-k0; s.M[k0:] = ['x']*n; s.MT += [getattr(s, '_mt', None) or m.lstrip('@')]*n; s.PI += [s.np]*n; s.np += 1
def ong(s, P, r, n=8, m='Sat', nap=True, chay=None, lap=None): s._mt = m.lstrip('@'); _ong(s, P, r, n, 'VanGo', nap, chay, lap); s._mt = None      # bỏ gấp UV tới lui của atlas
def pchip(t, y, u):
    """nội suy Hermite đơn điệu (Fritsch-Carlson), không vọt quá điểm gốc"""
    h = np.diff(t); d = np.diff(y)/h; m = np.zeros(len(t)); k = d[:-1]*d[1:] > 0; w1, w2 = 2*h[1:]+h[:-1], h[1:]+2*h[:-1]; m[1:-1][k] = ((w1+w2)[k]/(w1[k]/d[:-1][k]+w2[k]/d[1:][k])); m[0], m[-1] = d[0], d[-1]; i = np.clip(np.searchsorted(t, u, 'right')-1, 0, len(h)-1); x = (u-t[i])/h[i]; return (1+2*x)*(1-x)**2*y[i]+x*(1-x)**2*h[i]*m[i]+x*x*(3-2*x)*y[i+1]+x*x*(x-1)*h[i]*m[i+1]
def xoe(s, prof, n=20, m='Sat', goc=TAU, meo=0., nhip=None, chay=None, nap=False, sat=0):
    """như l08_lib.xoe, thêm: chia dày hơn, UV cắt hai nửa, phần nằm ngang trải phẳng"""
    kn, kp = MIN.get(s.ten, (1, 1)); prof = [tuple(map(float, p)) for p in prof]
    if m == '@xam': kp = 1
    if kp > 1 and len(prof) > 5:
        q = np.array(prof); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.concatenate([np.linspace(a, b, kp+1)[:-1] if b-a > .03 else [a] for a, b in zip(t, t[1:])]+[[t[-1]]]); PH = .25; prof = [(max(0., float(a)), float(b)) for a, b in zip(*(PH*pchip(t, q[:, c], u)+(1-PH)*np.interp(u, t, q[:, c]) for c in (0, 1)))]      # chỉ cong nhẹ để bao lồi lệch dưới 5 mm
    n = n*kn; k = len(prof); kin = abs(goc-TAU) < 1e-6; cot = n if kin else n+1; V = []; sd = s.r.random()*9
    for j, (r, z) in enumerate(prof):
        for i in range(cot): a = goc*i/n; q = r*(1-(.6*(1-math.cos(math.pi/(n/2))) if kn == 2 and i % 2 else 0))*(1+(meo*nh(V3(math.cos(a), math.sin(a), z*3), 1.6, sd) if meo else 0))*(nhip(a, j/(k-1)) if nhip else 1); V.append((q*math.cos(a), q*math.sin(a), z))
    d = [(prof[j+1][0]-prof[j][0], prof[j+1][1]-prof[j][1]) for j in range(k-1)]; phang = [abs(b) < .6*abs(a) and abs(a) > .012 for a, b in d]; cd = np.cumsum([0]+[math.hypot(*x) for x in d]); nua = n//2 if max(p[0] for p in prof) > .07 else n; F, U = [], []; nhom = 0
    for j in range(k-1):
        if j and (phang[j] != phang[j-1] or (phang[j] and (d[j][0] > 0) != (d[j-1][0] > 0))): nhom += 1
        for i in range(n):
            i2 = (i+1) % cot; F.append((j*cot+i, j*cot+i2, (j+1)*cot+i2, (j+1)*cot+i)); h = i//nua; c = nhom*7.13+h*3.1
            if phang[j]: U.append([(V[q][0]+nhom*7.13, V[q][1]) for q in F[-1]])
            else: U.append([(goc*pr*((e-h*nua)-nua/2)/n+c, cd[w]) for e, w, pr in ((i, j, prof[j][0]), (i+1, j, prof[j][0]), (i+1, j+1, prof[j+1][0]), (i, j+1, prof[j+1][0]))])
    if nap:
        for j, dao in ((0, 1), (k-1, 0)):
            if prof[j][0] < 1e-4: continue
            f = [j*cot+i for i in range(cot)]; f = f[::-1] if dao else f; F.append(tuple(f)); U.append([(V[i][0]+50+j, V[i][1]) for i in f])
    # mặt suy biến ở trục: bỏ đỉnh trùng
    G, UU = [], []
    for f, u in zip(F, U):
        if prof and len(f) == 4:
            P = [V[i] for i in f]; giu = [i for i in range(4) if math.dist(P[i], P[i-1]) > 1e-7]
            if len(giu) < 3: continue
            f = tuple(f[i] for i in giu); u = [u[i] for i in giu]
        G.append(f); UU.append(u)
    them(s, V, G, m, uv=UU, chay=chay)
def cuc(s, c, R, nu=12, nv=7, m='@bao_bo', nhieu=.08, f=None, day=None, chay=None, hat=None):
    kn = MIN.get(s.ten, (1, 1))[0] if s.ten == 'BaoTai' else 1; nu, nv = nu*kn, nv*kn; V, F, U = [], [], []; sd = s.r.random()*20 if hat is None else hat
    for j in range(nv+1):
        t = math.pi*j/nv-math.pi/2
        for i in range(nu): a = TAU*i/nu; p = V3(math.cos(t)*math.cos(a), math.cos(t)*math.sin(a), math.sin(t)); p = p*(1+nhieu*nh(p, 1.4, sd)); p = f(p) if f else p; p = V3(p[0], p[1], max(p[2], day)) if day is not None else p; V.append(np.asarray(c)+p*np.asarray(R))
    if kn == 2:      # đỉnh thêm nằm giữa mặt phẳng cũ và mặt cong thật, để bao lồi lệch dưới 5 mm
        q = np.array(V).reshape(nv+1, nu, 3); g = q.copy(); g[:, 1::2] = (q[:, 0::2]+np.roll(q[:, 0::2], -1, 1))/2; g[1:-1:2] = (g[0:-2:2]+g[2::2])/2; V = list((g*.85+q*.15).reshape(-1, 3))
    Q = np.array(V).reshape(nv+1, nu, 3); vg = np.linalg.norm(np.roll(Q, -1, 1)-Q, axis=2).sum(1); cd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]; h2 = nu//2
    for j in range(nv):
        for i in range(nu):
            h = i//h2; w = lambda e, y: (vg[y]*((e-h*h2)-h2/2)/nu+h*5., cd[y]); a, b, c_, d = j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i
            if j == 0: F.append((a, c_, d)); U.append([w(i+.5, 0), w(i+1, 1), w(i, 1)])
            elif j == nv-1: F.append((a, b, c_)); U.append([w(i, j), w(i+1, j), w(i+.5, nv)])
            else: F.append((a, b, c_, d)); U.append([w(i, j), w(i+1, j), w(i+1, j+1), w(i, j+1)])
    them(s, V, F, m, uv=U, chay=chay)
Hinh.them, Hinh.ong, Hinh.xoe, Hinh.cuc = them, ong, xoe, cuc
import l08_do as D8
MD = json.load(open(BC8+'mau_do.json', encoding='utf-8'))
def dung(m):
    if m == 'Thuyen': import l07_tran as T7; return T7.thuyen()
    return D8.MAU[m]()
def luoi_tho(h):
    """tam giác hóa, bỏ mặt hỏng. Trả V, T (tam giác), UV góc, chất liệu, mảnh"""
    V = np.array(h.V); T, U, M, P = [], [], [], []
    if h.ten in MIN and h.ten in MD: q = np.array(MD[h.ten]['bao'])*[1, -1, 1]; a, b = V.min(0), V.max(0); V = (V-a)/(b-a)*(q.max(0)-q.min(0))+q.min(0)      # chia dày thì cung tròn phồng ra vài mm: ép về đúng hộp bao cũ
    for f, u, m, p in zip(h.F, h.U, h.MT, h.PI):
        q = V[list(f)]; k = len(f)
        if k == 4 and np.linalg.norm(q[0]-q[2]) > np.linalg.norm(q[1]-q[3]): ds = [(1, 2, 3), (1, 3, 0)]
        elif k > 8:      # nắp tròn: chia kiểu dải để tránh tam giác quạt mảnh
            ds = []; a, b = 0, k-1
            while b-a > 1: ds.append((a, a+1, b)); a += 1; (b-a > 1 and ds.append((a, b-1, b))); b -= 1
        else: ds = [(0, i, i+1) for i in range(1, k-1)]
        for t in ds:
            if np.linalg.norm(np.cross(q[t[1]]-q[t[0]], q[t[2]]-q[t[0]])) < 2e-9: continue
            T.append([f[i] for i in t]); U.append([u[i] for i in t]); M.append(m); P.append(p)
    return V, np.array(T), np.array(U, float), np.array(M), np.array(P)
def dao_uv(T, U, P, khuc=None):
    """đảo UV: hai mặt cùng mảnh chung cạnh và trùng UV ở cả hai đầu"""
    cha = np.arange(len(T)); d1, d2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; dau = np.sign(np.round(d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0], 9))      # khác chiều quay là UV gập lại, phải tách
    def g(i):
        while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
        return i
    E = {}
    for i, t in enumerate(T):
        for a in range(3):
            x, y = t[a], t[(a+1) % 3]; k = (min(x, y), max(x, y)); uv = (U[i, a], U[i, (a+1) % 3]) if x < y else (U[i, (a+1) % 3], U[i, a])
            for j, w in E.get(k, []):
                if P[j] == P[i] and dau[i] == dau[j] and (khuc is None or khuc[i] == khuc[j]) and max(np.abs(w[0]-uv[0]).max(), np.abs(w[1]-uv[1]).max()) < 1e-5: cha[g(i)] = g(j)
            E.setdefault(k, []).append((i, uv))
    r = np.array([g(i) for i in range(len(T))]); return np.unique(r, return_inverse=True)[1]
def met_uv(V, T, U, dao):
    """phóng từng đảo theo hai trục để 1 đơn vị = 1 m; mặt UV suy biến được trải phẳng thành đảo riêng"""
    U = U.copy(); dao = dao.copy(); Q = V[T]; e1, e2 = Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]; S = np.linalg.norm(np.cross(e1, e2), axis=1)/2; d1, d2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; det = d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0]; hong = np.abs(det)/2 < 1e-5*np.sqrt(S)*np.sqrt(S.max()) if 0 else np.abs(det)/2 < S*1e-3; moi = dao.max()+1
    # mặt mép của tấm mỏng: nối các tam giác hỏng chung cạnh thành tứ giác
    ds = np.flatnonzero(hong); kep = {}
    for i in ds:
        l = [np.linalg.norm(V[T[i][a]]-V[T[i][(a+1) % 3]]) for a in range(3)]; a = int(np.argmax(l)); kep.setdefault(tuple(sorted((T[i][a], T[i][(a+1) % 3]))), []).append(i)
    for nhom in kep.values():
        i = nhom[0]; o = Q[i, 0]; ax = max((Q[i, 1]-o, Q[i, 2]-o, Q[i, 2]-Q[i, 1]), key=np.linalg.norm); n = np.cross(e1[i], e2[i]); n /= np.linalg.norm(n); ax = ax/np.linalg.norm(ax); b = np.cross(n, ax)
        for j in nhom: U[j] = np.c_[(Q[j]-o)@ax, (Q[j]-o)@b]; dao[j] = moi
        moi += 1
    dao = np.unique(dao, return_inverse=True)[1]; d1, d2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; det = d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); du = (e1*d2[:, 1:2]-e2*d1[:, 1:2])/det[:, None]; dv = (-e1*d2[:, :1]+e2*d1[:, :1])/det[:, None]; w = S+1e-12; n = dao.max()+1
    su = np.bincount(dao, np.linalg.norm(du, axis=1)*w, n)/np.bincount(dao, w, n); sv = np.bincount(dao, np.linalg.norm(dv, axis=1)*w, n)/np.bincount(dao, w, n); return U*np.stack([su, sv], 1)[dao][:, None], dao, S
def uu_tien(V, T, S, dao, nn, n):
    """thuyền rất rộng: vỏ ngoài phía trên nước được nhiều điểm ảnh nhất, lòng thuyền ít hơn, đáy ít nhất"""
    tb = lambda a: np.bincount(dao, a*S, n)/np.maximum(np.bincount(dao, S, n), 1e-12); c = V[T].mean(1); x, z, nx, nz = tb(c[:, 0]), tb(c[:, 2]), tb(nn[:, 0]/(2*S+1e-12)*np.sign(c[:, 0])), tb(nn[:, 2]/(2*S+1e-12)); return np.where((nx > .25) & (z > .15), 1, np.where(nz < -.3, .45, .68))
def goc_nhin(m, V, T, treo):
    """phần tia thoát ra ngoài của từng mặt: chỗ khuất được ít điểm ảnh hơn"""
    t = BVHTree.FromPolygons(V.tolist(), T.tolist()); rg = np.random.default_rng(1); D = rg.normal(size=(40, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; r = np.zeros(len(T)); Q = V[T]; n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; c = Q.mean(1)
    for i in range(len(T)):
        k = 0; o = Vector(c[i]+n[i]*.002)
        for d in D:
            d = d if d@n[i] > 0 else -d
            if d[2] < -.3 and not treo: continue
            k += t.ray_cast(o, Vector(d))[0] is None
        r[i] = k/len(D)
    return r
def tao(ten, V, T, uv=None, vl=None, mau=None, gat=None, bo_nhom=None):
    me = bpy.data.meshes.new(ten); me.from_pydata(V.tolist(), [], T.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.reshape(-1))
    if vl: me.materials.append(bpy.data.materials.get(vl) or bpy.data.materials.new(vl))
    o = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(o); return o
def tach_canh(V, T, dao, goc=38):
    """tách đỉnh ở cạnh gắt nằm trên mép đảo UV; trong đảo để trơn, phần bo cạnh do normal bake lo"""
    Q = V[T]; n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-15; bm = bmesh.new(); vs = [bm.verts.new(p) for p in V]; il = bm.faces.layers.int.new('i'); F = []
    for i, t in enumerate(T):
        try: f = bm.faces.new([vs[a] for a in t])
        except ValueError: continue
        f[il] = i; f.smooth = True
    bm.normal_update(); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and dao[e.link_faces[0][il]] != dao[e.link_faces[1][il]] and e.calc_face_angle(0) > math.radians(goc)]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.verts.index_update()
    W = np.array([v.co for v in bm.verts]); G = np.array([[v.index for v in f.verts] for f in bm.faces]); I = np.array([f[il] for f in bm.faces]); bm.free(); return W, G, I
def chon(obs): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
def fbx(f, obs, **k): chon(obs); os.makedirs(os.path.dirname(f), exist_ok=True); bpy.ops.export_scene.fbx(filepath=f, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, **k)
def don(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]
def thap():
    don(); G = []; so = {}; t0 = time.time()
    for k, m in enumerate(B.BO[BO]):
        h = dung(m); V, T, U, M, P = luoi_tho(h); dao = dao_uv(T, U, P, np.floor((V[T].mean(1)[:, 1]+4.1)/2.05).astype(int) if m == 'Thuyen' else None); U, dao, S = met_uv(V, T, U, dao); mo = goc_nhin(m, V, T, m in ('BienHieu',)); n = dao.max()+1; md = np.bincount(dao, mo*S, n)/np.maximum(np.bincount(dao, S, n), 1e-12); Q = V[T]; nn = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); xuong = np.bincount(dao, nn[:, 2]/2, n)/np.maximum(np.bincount(dao, S, n), 1e-12) < -.75; he = np.interp(md, [0, .06, .28], [.25, .4, 1.])*np.where(xuong & (m not in ('BienHieu', 'Thuyen')), .5, 1); he = he*(uu_tien(V, T, S, dao, nn, n) if m == 'Thuyen' else 1); UM = U; U = U*he[dao][:, None, None]      # mặt úp xuống đất gần như không ai thấy
        W, T2, I = tach_canh(V, T, dao); G.append(dict(m=m, V=W, T=T2, U=U[I], UM=UM[I], M=M[I], P=P[I], D=dao[I], S=S[I], he=he[dao[I]], h=h)); print('%-10s %5d tg %4d dao %.2f m2, nhin thay %.2f m2' % (m, len(I), n, S.sum(), S[mo[:] > .04].sum()), round(time.time()-t0, 1), flush=True)
    # gom đảo vào 0..1 bằng Blender
    V = np.vstack([g['V'] for g in G]); of = np.cumsum([0]+[len(g['V']) for g in G]); T = np.vstack([g['T']+a for g, a in zip(G, of)]); U = np.vstack([g['U'] for g in G]); D = np.concatenate([g['D']+10000*i for i, g in enumerate(G)]); D = np.unique(D, return_inverse=True)[1]
    lo = np.full((D.max()+1, 2), 1e9); np.minimum.at(lo, D, U.min(1)); hi = np.full((D.max()+1, 2), -1e9); np.maximum.at(hi, D, U.max(1)); c = np.arange(D.max()+1); buoc = (hi-lo).max()+.05; ot = np.stack([c % 40*buoc, c//40*buoc], 1); U = U-lo[D][:, None]+ot[D][:, None]
    # mỗi đảo tách đỉnh riêng để phép gom không nối nhầm
    key = np.stack([D.repeat(3), T.reshape(-1)], 1); uq, inv = np.unique(key, axis=0, return_inverse=True); o = tao('goi', V[uq[:, 1]], inv.reshape(-1, 3), U); chon([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=2.5/PX, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    q = np.empty(len(T)*6); o.data.uv_layers[0].data.foreach_get('uv', q); N = q.reshape(-1, 3, 2); d1, d2 = N[:, 1]-N[:, 0], N[:, 2]-N[:, 0]; SU = np.abs(d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0])/2; bpy.data.objects.remove(o); print('goi', N.min().round(4), N.max().round(4), 'day %.3f' % SU.sum(), round(time.time()-t0, 1), flush=True)
    a = 0; low = []; du = dict(V=[], T=[], U=[], M=[], P=[], m=[], he=[], UM=[]); nv = 0
    for k, g in enumerate(G):
        b = a+len(g['T']); g['N'] = N[a:b]; g['SU'] = SU[a:b]; a = b; m = g['m']; h = g['h']; he = g['he']; md = np.sqrt(g['SU'].sum()/1)*0
        nhin = he > .99 if m != 'BienHieu' else he > .5; so[m] = dict(tam_giac=int(b-a+0-(a-a)) if 0 else len(g['T']), dien_tich=round(float(g['S'].sum()), 3), mat_do_nhin=round(float(np.sqrt(g['SU'][nhin].sum()/g['S'][nhin].sum())*PX), 1), mat_do_khuat=round(float(np.sqrt(g['SU'][~nhin].sum()/max(1e-9, g['S'][~nhin].sum()))*PX), 1), manh=int(h.np))
        for p in np.unique(g['P']): s = g['P'] == p; ix, t = np.unique(g['T'][s], return_inverse=True); low.append(tao('%s_%03d_low' % (m, p), g['V'][ix]+[0, k*CACH, 0], t.reshape(-1, 3), g['N'][s], 'LangHero'+BO))
        du['V'].append(g['V']); du['T'].append(g['T']+nv); nv += len(g['V']); du['U'].append(g['N']); du['UM'].append(g['UM']); du['M'] += g['M'].tolist(); du['P'].append(g['P']); du['m'] += [m]*len(g['T']); du['he'].append(he)
    # normal đỉnh của lưới thấp để Painter và Unreal cùng cơ sở: tính trên lưới gộp của từng món
    fbx(B.TAM+BO+'_low.fbx', low); np.savez(B.TAM+BO+'.npz', V=np.vstack(du['V']), T=np.vstack(du['T']), U=np.vstack(du['U']), UM=np.vstack(du['UM']), M=np.array(du['M']), P=np.concatenate(du['P']), m=np.array(du['m']), he=np.concatenate(du['he']))
    don(); giu = []
    for k, g in enumerate(G):
        m, h = g['m'], g['h']; t = B.ten(m); o = tao(t, g['V'], g['T'], g['N'], 'M_LangHero'+BO); o.data.materials[0].name = 'M_LangHero'+BO; rg = np.random.default_rng(len(m)*7+k); c = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); mm = rg.random(int(g['P'].max())+1)*.6+.2; col = np.zeros((len(g['T'])*3, 4)); col[:, 2] = 1; col[:, 3] = mm[g['P']].repeat(3); c.data.foreach_set('color', col.reshape(-1)); o.data.color_attributes.active_color = c; obs = [o]
        for i, Q in enumerate(h.ucx):
            b = bmesh.new(); [b.verts.new(p) for p in Q]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[x for x in r['geom_interior']+r['geom_unused'] if isinstance(x, bmesh.types.BMVert)], context='VERTS'); u = bpy.data.meshes.new('u'); b.to_mesh(u); b.free(); q = bpy.data.objects.new('UCX_%s_%03d' % (t, i), u); bpy.context.scene.collection.objects.link(q); obs.append(q)
        fbx(B.FBX+t+'.fbx', obs, colors_type='LINEAR'); giu += obs; so[m]['ucx'] = len(h.ucx)
    bpy.ops.wm.save_as_mainfile(filepath=B.MT+'blender/Hero_%s.blend' % BO, compress=True); os.makedirs(B.BC, exist_ok=True); json.dump(so, open(B.BC+'luoi_%s.json' % BO, 'w', encoding='utf-8'), indent=1); print(json.dumps(so))
# ------------------------------------------------------------ lưới nhiều tam giác
def tron_phap(N, E, k):
    for _ in range(k): S = N.copy(); [np.add.at(S, E[:, a], N[E[:, 1-a]]) for a in ()]; S += np.stack([np.bincount(E[:, 0], N[E[:, 1], c], len(N))+np.bincount(E[:, 1], N[E[:, 0], c], len(N)) for c in range(3)], 1); N = S/(1+np.bincount(E.reshape(-1), minlength=len(N)))[:, None]
    return N
def cao():
    Z = np.load(B.TAM+BO+'.npz'); don(); high = []; t0 = time.time(); tong = 0
    for k, m in enumerate(B.BO[BO]):
        c = Z['m'] == m; V, T, M, P = Z['V'], Z['T'][c], Z['M'][c], Z['P'][c]; dn = B.dinh(m); bv = BVHTree.FromPolygons(V.tolist(), T.tolist()); gan = {}
        for p, n, r in dn: i = bv.find_nearest(Vector(p))[2]; gan.setdefault(int(P[i]), []).append((p, n, r))
        for p in np.unique(P):
            s = P == p; ma = str(M[s][0]); ix, t = np.unique(T[s], return_inverse=True); t = t.reshape(-1, 3); W = V[ix]; w2, iv = np.unique(np.round(W, 6), axis=0, return_inverse=True); t = iv.reshape(-1)[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; W = w2; o = tao('%s_%03d_high' % (m, p), W, t)
            bm = bmesh.new(); bm.from_mesh(o.data); kin = all(len(e.link_faces) == 2 for e in bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if kin else None; day = 2*(bm.calc_volume() if kin else 0)/max(1e-9, sum(f.calc_area() for f in bm.faces)); dt = sum(f.calc_area() for f in bm.faces); bm.to_mesh(o.data); bm.free()
            vx = {'Thuyen': .0065}.get(m, .0035 if dt > .25 else .0025 if dt > .05 else .0018)
            if kin: vx = max(.0012, min(vx, day*.3)); vx = max(vx, math.sqrt(dt/450000)); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = vx; q.adaptivity = 0; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 3 if day < .012 else 5
            else: q = o.modifiers.new('d', 'SUBSURF'); q.subdivision_type = 'SIMPLE'; q.levels = min(6, max(1, int(math.log2(math.sqrt(dt/len(t)*2)/vx)+.5)))
            chon([o]); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]; me = o.data; n = len(me.vertices)
            if n < 8: print('  ! remesh rong', m, p, ma, vx); bpy.data.objects.remove(o); o = tao('%s_%03d_high' % (m, p), W, t); me = o.data; n = len(me.vertices)
            X = np.empty(n*3); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); N = np.empty(n*3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); E = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
            canh = np.clip(1-np.linalg.norm(tron_phap(N, E, 6 if kin else 3), axis=1), 0, .3)/.12; sd = int(p)*13+k*101+5; w0, ev = np.linalg.eigh(np.cov((W-W.mean(0)).T)); Y = (X-X.mean(0))@ev; d = np.zeros(n)      # trục 2 = chiều thớ
            if ma in ('VanGo', 'GoDam', 'GoChay', 'son_do', 'son_xanh'):
                th = Y+.012*np.stack([B.vn(X, 3, sd), B.vn(X, 4, sd+1), 0*d], 1); g = B.fb(th, (70, 70, 2.2), sd, 3); d += .0007*g; nu = B.vn(th, (38, 38, 1.1), sd+4); d -= .0035*B.ss(.0, .035, .035-np.abs(nu))*B.ss(.1, .5, B.vn(Y, (6, 6, 1.6), sd+5)); d -= .0016*B.ss(.55, .8, B.vn(X, 45, sd+6)); d -= .0045*np.clip(canh, 0, 1)*B.ss(.05, .55, B.vn(Y, (28, 28, 9), sd+7)); d += .0010*B.vn(X, 9, sd+8)
                if ma == 'GoChay': d -= .004*B.ss(.0, .16, .16-np.abs(B.vn(Y, (34, 34, 22), sd+9)))
            elif ma == 'Sat': d += .0005*B.vn(X, 45, sd)-.0007*B.ss(.35, .7, B.vn(X, 120, sd+1))+.0005*B.vn(X, 14, sd+2)-.0012*np.clip(canh, 0, 1)*B.ss(.2, .6, B.vn(X, 40, sd+3)); d *= min(1, max(.3, day/.012)) if kin else .7
            elif ma == 'Da': d += .0035*B.fb(X, 14, sd, 4)+.0012*B.vn(X, 90, sd+2)-.012*np.clip(canh, 0, 1)*B.ss(.0, .55, B.vn(X, 13, sd+3))-.004*B.ss(.45, .7, B.vn(X, 30, sd+4))
            elif ma == 'da': r1 = 1-np.abs(B.vn(X, 16, sd)); d += .0022*(r1-.5)+.0009*(1-np.abs(B.vn(X, 48, sd+1)))-.0015*np.clip(canh, 0, 1)*B.ss(.1, .5, B.vn(X, 30, sd+2))
            elif ma in ('vai_do', 'vai_tho', 'bao_bo'): d += (.005 if ma == 'bao_bo' else .0015)*B.fb(X, (9, 9, 6), sd, 3)+.0006*B.vn(X, 60, sd+1)
            elif ma.startswith('gom'): d += .0012*B.vn(X, 8, sd)+.0003*B.vn(X, 70, sd+1)-.004*np.clip(canh, 0, 1)*B.ss(.35, .7, B.vn(X, 38, sd+2))
            L = B.chi_tiet(m, X, N, np.full(n, ma), np.full(n, p)); X = X+N*(d+L['cao'])[:, None]; me.vertices.foreach_set('co', X.reshape(-1))
            if p in gan:
                bm = bmesh.new(); bm.from_mesh(me)
                for c_, n_, r in gan[p]: mt = Vector(n_).to_track_quat('Z', 'Y').to_matrix().to_4x4(); mt.translation = Vector(np.array(c_)+np.array(n_)*.0006); from_s = __import__('mathutils').Matrix.Diagonal((1, 1, .42, 1)); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r, matrix=mt@from_s)
                bm.to_mesh(me); bm.free()
            me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); o.location = (0, k*CACH, 0); high.append(o); tong += len(me.polygons)
        print('%-10s cao: %.2f tr mat %.0fs' % (m, tong/1e6, time.time()-t0), flush=True)
    bpy.context.view_layer.update(); chon(high); bpy.ops.object.transform_apply(location=True, rotation=False, scale=False); fbx(B.TAM+BO+'_high.fbx', high); print('xuat', os.path.getsize(B.TAM+BO+'_high.fbx')//2**20, 'MB', round(time.time()-t0))
if 'thap' in VIEC: thap()
if 'cao' in VIEC: cao()
