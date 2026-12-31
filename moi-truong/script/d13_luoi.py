# -*- coding: utf-8 -*-
"""D13: từ FBX đang dùng của lâu đài -> lưới thấp UV riêng 0..1, lưới nhiều tam giác cho bake, FBX thay thế (hình, tên, UCX, màu đỉnh giữ nguyên).
DVK_TAM=<tạm> blender -b --factory-startup --python-exit-code 1 -t 6 -P d13_luoi.py -- <bộ> [thap] [cao]
thap: <TAM>/<bộ>_low.fbx, <bộ>.npz, fbx/LauDaiHero/*.fbx, painter/laudai/luoi_<bộ>.json; cao: <TAM>/<bộ>_high.fbx"""
import os, sys, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[sys.argv.index('--')+1:]; sys.argv[sys.argv.index('--')+1:] = ['Go', 'khong']      # l13_luoi đọc đối số ngay khi import
import l13_luoi as X, d13_bo as B, numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
PX = 2048
def nap(f):
    """đọc FBX: V thế giới, T, UV, slot từng tam giác, màu góc, và các UCX"""
    X.don(); [bpy.data.materials.remove(q) for q in list(bpy.data.materials)]; bpy.ops.import_scene.fbx(filepath=f, colors_type='LINEAR'); r = dict(ucx=[])
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        me = o.data; M = np.array(o.matrix_world); V = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
        if o.name.startswith('UCX'): r['ucx'].append((o.name, V, [tuple(p.vertices) for p in me.polygons])); continue
        me.calc_loop_triangles(); n = len(me.loop_triangles); T = np.empty(n*3, int); me.loop_triangles.foreach_get('vertices', T); K = np.empty(n*3, int); me.loop_triangles.foreach_get('loops', K); I = np.empty(n, int); me.loop_triangles.foreach_get('material_index', I)
        U = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', U); C = np.empty(len(me.loops)*4); me.color_attributes[0].data.foreach_get('color', C); sl = np.array([(q.name.split('.')[0])[2:] for q in me.materials])
        r.update(ten=o.name, V=V, T=T.reshape(-1, 3), U=U.reshape(-1, 2)[K].reshape(-1, 3, 2), C=C.reshape(-1, 4)[K].reshape(-1, 3, 4), S=sl[I], slot=list(sl))
    return r
def lien(n, E):
    """thành phần liên thông (hợp nhất nhãn nhỏ nhất, vector)"""
    p = np.arange(n)
    while True:
        q = p.copy(); np.minimum.at(q, E[:, 0], p[E[:, 1]]); np.minimum.at(q, E[:, 1], p[E[:, 0]]); q = q[q]
        if (q == p).all(): return p
        p = q
def manh(V, T, S):
    """hàn đỉnh trùng, chia mảnh; tấm hai mặt trùng đỉnh thì mặt sau là mảnh riêng"""
    W, iv = np.unique(np.round(V, 5), axis=0, return_inverse=True); T = iv.reshape(-1)[T]; tot = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]) & (np.linalg.norm(np.cross(W[T[:, 1]]-W[T[:, 0]], W[T[:, 2]]-W[T[:, 0]]), axis=1) > 1e-10)
    k = np.sort(T, 1); _, dau, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); hai = np.zeros(len(T), bool); hai[np.arange(len(T)) != dau[inv.reshape(-1)]] = 1; T = T+hai[:, None]*len(W); W = np.vstack([W, W]); us, si = np.unique(S, return_inverse=True); T = T+si[:, None]*len(W); W = np.vstack([W]*len(us))      # khác chất là khác mảnh
    E = np.vstack([T[:, :2], T[:, 1:]]); p = lien(len(W), E)[T[:, 0]]; dg, T = np.unique(T, return_inverse=True); return W[dg], T.reshape(-1, 3), np.unique(p, return_inverse=True)[1], tot
def trai(V, T, goc=52.):
    """trải phẳng một mảnh: cụm đồng phẳng lớn làm gốc, kéo theo mép vát nhỏ kề nó, lật qua cạnh chung. Trả UV mét, đảo"""
    Q = V[T]; n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); S = np.linalg.norm(n, axis=1)/2; n /= 2*S[:, None]+1e-15; E = {}
    for i, t in enumerate(T):
        for a in range(3): E.setdefault((min(t[a], t[(a+1) % 3]), max(t[a], t[(a+1) % 3])), []).append(i)
    ke = [[] for _ in T]; [(ke[f[0]].append((f[1], e)), ke[f[1]].append((f[0], e))) for e, f in E.items() if len(f) == 2]
    cum = np.full(len(T), -1); k = 0
    for i in np.argsort(-S):
        if cum[i] >= 0: continue
        cum[i] = k; q = [i]
        while q:
            a = q.pop()
            for b, _ in ke[a]:
                if cum[b] < 0 and n[b]@n[i] > .9986: cum[b] = k; q.append(b)
        k += 1
    dt = np.bincount(cum, S); cn = np.array([n[cum == c][0] for c in range(k)]); dao = np.full(k, -1); kc = [set() for _ in range(k)]; [kc[cum[a]].add(cum[b]) for a in range(len(T)) for b, _ in ke[a] if cum[a] != cum[b]]; r = math.cos(math.radians(goc)); r2 = math.cos(math.radians(68)); so = 0
    for c in np.argsort(-dt):
        if dao[c] >= 0: continue
        dao[c] = so; v1 = [d for d in kc[c] if dao[d] < 0 and dt[d] < .30*dt[c] and cn[d]@cn[c] > r]
        for d in v1: dao[d] = so
        for d in v1:
            for e in kc[d]:
                if dao[e] < 0 and dt[e] < .05*dt[c] and cn[e]@cn[c] > r2 and len(kc[e]) <= 3 and dt[e] < dt[d]: dao[e] = so
        so += 1
    D = dao[cum]; U = np.zeros((len(T), 3, 2)); xong = np.zeros(len(T), bool)
    for d in range(so):
        ds = np.flatnonzero(D == d); g = ds[np.argmax(S[ds])]; o = Q[g, 0]; c = Q[g]; l = [np.linalg.norm(c[(a+1) % 3]-c[a]) for a in range(3)]; a = int(np.argmax(l)); ax = (c[(a+1) % 3]-c[a])/l[a]; bx = np.cross(n[g], ax); U[g] = np.c_[(c-o)@ax, (c-o)@bx]; xong[g] = 1; q = [g]
        # ưu tiên lan trong cụm gốc trước để mép vát luôn gắn vào mặt lớn
        while q:
            q.sort(key=lambda i: S[i]); i = q.pop()
            for j, e in ke[i]:
                if xong[j] or D[j] != d: continue
                i0, i1 = [int(np.flatnonzero(T[i] == w)[0]) for w in e]; j0, j1 = [int(np.flatnonzero(T[j] == w)[0]) for w in e]; j2 = 3-j0-j1; p0, p1 = U[i, i0], U[i, i1]; w = V[e[1]]-V[e[0]]; lw = np.linalg.norm(w); w = w/lw; h = V[T[j][j2]]-V[e[0]]; s = h@w; t = np.linalg.norm(h-s*w); f = (p1-p0)/lw; g_ = np.array([-f[1], f[0]]); ph = U[i, 3-i0-i1]-p0; g_ = -g_ if g_@ph > 0 else g_
                U[j, j0], U[j, j1], U[j, j2] = p0, p1, p0+f*s+g_*t; xong[j] = 1; q.append(j)
    return U, D
def meo(V, T, U):
    """tỉ số giãn lớn nhất / nhỏ nhất của từng tam giác"""
    Q = V[T]; e1, e2 = Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]; x = np.linalg.norm(e1, axis=1); a = (e1*e2).sum(1)/x; b = np.linalg.norm(np.cross(e1, e2), axis=1)/x; d1, d2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; J = np.empty((len(T), 2, 2)); J[:, :, 0] = d1/x[:, None]; J[:, :, 1] = (d2-d1*(a/x)[:, None])/b[:, None]; s = np.linalg.svd(J, compute_uv=False); return s[:, 0]/np.maximum(s[:, 1], 1e-9)
def sua_cham(U0, Um, D, S, slot):      # S: diện tích, để mép vát có hướng UV khác không làm lệch
    """dải tết của LdGoCham bị kéo dài hay ép ngắn trên trụ, chân tiện: chỉnh v để hoa văn đều hai chiều"""
    U0 = U0.copy()
    for d in np.unique(D[slot == 'LdGoCham']):
        k = D == d; a = U0[k].reshape(-1, 2); lo, hi = a.min(0), a.max(0)
        if lo[0] < .5 or hi[0] > .7501 or hi[0]-lo[0] < .1: continue
        # hệ số mét trên một đơn vị u, v lấy bằng bình phương tối thiểu trên cả đảo
        d0 = np.concatenate([U0[k][:, 1]-U0[k][:, 0], U0[k][:, 2]-U0[k][:, 0]]); dm = np.concatenate([Um[k][:, 1]-Um[k][:, 0], Um[k][:, 2]-Um[k][:, 0]]); w = np.tile(S[k], 2)[:, None]; q = np.linalg.lstsq(d0*w, dm*w, rcond=None)[0]; mu, mv = np.linalg.norm(q[0]), np.linalg.norm(q[1])
        if mu > 1e-6: f = mv/mu; U0[k] = np.stack([U0[k][..., 0], (U0[k][..., 1]-lo[1])*f+lo[1]], -1)
    return U0
def sua_quat(U0, V, T, D, slot):
    """nắp thùng, mặt tròn phẳng bị trải thớ gỗ kiểu nan quạt: trải lại thành ván thẳng, 1 UV = 2 m"""
    U0 = U0.copy(); Q = V[T]; e1, e2 = Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]; n = np.cross(e1, e2); dt = np.linalg.norm(n, axis=1); n /= dt[:, None]+1e-15; d1, d2 = U0[:, 1]-U0[:, 0], U0[:, 2]-U0[:, 0]; dv = -e1*d2[:, :1]+e2*d1[:, :1]; dv *= np.sign(d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0])[:, None]; dv /= np.linalg.norm(dv, axis=1)[:, None]+1e-15; so = 0
    for d in np.unique(D[np.isin(slot, ('LangVanGo', 'LangGoDam'))]):
        k = np.flatnonzero(D == d)
        if len(k) < 5 or dt[k].sum() < .004: continue
        w = dt[k]/dt[k].sum(); m = (n[k]*w[:, None]).sum(0)
        if np.linalg.norm(m) < .995 or np.linalg.norm((dv[k]*w[:, None]).sum(0)) > .75: continue
        m /= np.linalg.norm(m); b = np.array([0, 0, 1.]) if abs(m[2]) < .8 else np.array([0, 1., 0]); b = b-(b@m)*m; b /= np.linalg.norm(b); a = np.cross(b, m); lech = np.modf(np.abs(Q[k].mean((0, 1)))*7.31)[0][:2]; U0[k] = np.stack([Q[k]@a, Q[k]@b], -1)/2+lech; so += 1
    return U0, so
def thap(BO):
    X.don(); G = []; so = {}; t0 = time.time(); du = {k: [] for k in ('V', 'T', 'U', 'UM', 'C', 'S', 'P', 'm', 'N', 'D')}
    for m in B.BO[BO]:
        r = nap(B.nguon(m)); giu = np.isin(r['S'], B.GIU.get(m, ())); k = ~giu; V, T, P, tot = manh(r['V'], r['T'][k], r['S'][k]); U0, C, S = r['U'][k], r['C'][k], r['S'][k]; T, P, U0, C, S = T[tot], P[tot], U0[tot], C[tot], S[tot]; P = np.unique(P, return_inverse=True)[1]; pq = B.PHAN.get((BO, m)); ngoai = np.zeros((0, 3, 3))
        if pq:      # chỉ lấy các mảnh của bộ này, phần còn lại vẫn che tia
            np_ = P.max()+1; tm = np.stack([np.bincount(P, V[T].mean(1)[:, a], np_)/np.bincount(P, minlength=np_) for a in range(3)], 1); q = pq(tm)[P]; ngoai = V[T[~q]]; T, U0, C, S, P = T[q], U0[q], C[q], S[q], np.unique(P[q], return_inverse=True)[1]; dg, T = np.unique(T, return_inverse=True); V, T = V[dg], T.reshape(-1, 3)
        U = np.zeros_like(U0); D = np.zeros(len(T), int); nd = 0; tk = [0, 0, 0]; thu = np.argsort(P, kind='stable'); bien = np.r_[0, np.flatnonzero(np.diff(P[thu]))+1, len(P)]
        for a, b in zip(bien, bien[1:]):
            s = thu[a:b]; ix, t = np.unique(T[s], return_inverse=True); t = t.reshape(-1, 3); e = np.sort(np.vstack([t[:, :2], t[:, 1:], t[:, ::2]]), 1); kin = (np.unique(e, axis=0, return_counts=True)[1] == 2).all()
            if len(s) <= 48 and kin: u, d = trai(V[ix], t); tk[0] += 1
            else:
                d = X.dao_uv(t, U0[s], np.zeros(len(t), int)); u, d, dt = X.met_uv(V[ix], t, U0[s], d); q = meo(V[ix], t, u); tb = np.bincount(d, np.log(np.maximum(q, 1))*dt)/np.maximum(np.bincount(d, dt), 1e-15); xau = tb[d] > math.log(1.9); tk[1] += 1
                if xau.any(): u2, d2 = trai(V[ix], t[xau], 40.); u[xau] = u2; d[xau] = d2+d.max()+1; d = np.unique(d, return_inverse=True)[1]; tk[2] += int(xau.sum())
            U[s] = u; D[s] = d+nd; nd += d.max()+1
        U0 = sua_cham(U0, U, D, np.linalg.norm(np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), axis=1), S); U0, quat = sua_quat(U0, V, T, D, S); Q = V[T]; nn = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); dt = np.linalg.norm(nn, axis=1)/2; nn /= 2*dt[:, None]+1e-15; tc = np.vstack([Q.reshape(-1, 3), r['V'][r['T'][giu]].reshape(-1, 3), ngoai.reshape(-1, 3)]); mo = X.goc_nhin(m, tc, np.arange(len(tc)).reshape(-1, 3), False)[:len(T)] if 1 else 0
        w = np.maximum(np.bincount(D, dt, nd), 1e-12); tb = lambda a: np.bincount(D, a*dt, nd)/w; he = np.interp(tb(mo), [0, .03, .22], [.18, .4, 1.])*np.where(tb(nn[:, 2]) < -.75, .6, 1)*tb(B.uu(m, Q.mean(1), nn))*B.HE.get(m, 1.); q = meo(V, T, U); print('%-24s %5d tg %4d manh %4d dao, hop %d khac %d, trai lai %d tg, dt %.1f m2, giu %d tg, meo>2 %.1f%% dt, nan quat %d' % (m, len(T), P.max()+1, nd, *tk, dt.sum(), giu.sum(), 100*dt[q > 2].sum()/dt.sum(), quat), round(time.time()-t0, 1), flush=True)
        G.append(dict(m=m, V=V, T=T, U=U*he[D][:, None, None], U0=U0, C=C, S=S, P=P, D=D, dt=dt, he=he[D], r=r, giu=giu))
    # gom đảo: đặt từng đảo một chỗ, mỗi đảo đỉnh riêng, để Blender gói vào 0..1
    D = np.concatenate([g['D']+100000*i for i, g in enumerate(G)]); D = np.unique(D, return_inverse=True)[1]; U = np.vstack([g['U'] for g in G]); n = D.max()+1; lo = np.full((n, 2), 1e9); np.minimum.at(lo, D, U.min(1)); hi = np.full((n, 2), -1e9); np.maximum.at(hi, D, U.max(1)); bu = (hi-lo).max()+.05; c = np.arange(n); U = U-lo[D][:, None]+np.stack([c % 60*bu, c//60*bu], 1)[D][:, None]
    of = np.cumsum([0]+[len(g['V']) for g in G]); T = np.vstack([g['T']+a for g, a in zip(G, of)]); V = np.vstack([g['V'] for g in G]); uq, inv = np.unique(np.stack([D.repeat(3), T.reshape(-1)], 1), axis=0, return_inverse=True); X.don(); o = X.tao('goi', V[uq[:, 1]], inv.reshape(-1, 3), U); X.chon([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=2.2/PX, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    q = np.empty(len(T)*6); o.data.uv_layers[0].data.foreach_get('uv', q); N = q.reshape(-1, 3, 2); dien = lambda u: np.abs((u[:, 1, 0]-u[:, 0, 0])*(u[:, 2, 1]-u[:, 0, 1])-(u[:, 1, 1]-u[:, 0, 1])*(u[:, 2, 0]-u[:, 0, 0]))/2; SU = dien(N); bpy.data.objects.remove(o); print('goi', N.min().round(4), N.max().round(4), 'day %.3f' % SU.sum(), n, 'dao', round(time.time()-t0, 1), flush=True); assert len(N) == len(T)
    a = 0; low = []; nv = 0; cach = 0.; giu_ = []; os.makedirs(B.BC, exist_ok=True)
    for g in G:
        m, b = g['m'], a+len(g['T']); g['N'] = N[a:b]; su = SU[a:b]; a = b; nhin = g['he'] > .6*B.HE.get(m, 1.); md = lambda k: round(float(np.sqrt(su[k].sum()/max(1e-9, g['dt'][k].sum()))*PX), 1); W, T2, I = X.tach_canh(g['V'], g['T'], g['D'], 62); assert len(I) == len(g['T'])
        for k in ('U', 'U0', 'C', 'S', 'P', 'D', 'N', 'he', 'dt'): g[k] = g[k][I]
        # pháp tuyến đỉnh theo trọng số diện tích: mặt lớn phẳng, mép vát chuyển mềm; Painter và Unreal cùng đọc từ FBX
        Q = W[T2]; f = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); nv_ = np.zeros_like(W); [np.add.at(nv_, T2[:, c], f*np.sqrt(np.linalg.norm(f, axis=1))[:, None]) for c in range(3)]; nv_ /= np.linalg.norm(nv_, axis=1)[:, None]+1e-20; dai = np.ptp(W[:, 1]); cach += dai/2+.3 if G[0] is not g else 0; g['dich'] = cach-(W[:, 1].max()+W[:, 1].min())/2 if G[0] is not g else 0.; cach = cach+dai/2 if G[0] is not g else W[:, 1].max()
        so[m] = dict(tam_giac=len(g['T']), giu=int(g['giu'].sum()), dien_tich=round(float(g['dt'].sum()), 2), mat_do_nhin=md(nhin), mat_do_khuat=md(~nhin) if (~nhin).any() else None, dt_nhin=round(float(g['dt'][nhin].sum()), 2), manh=int(g['P'].max()+1), ucx=len(g['r']['ucx']))
        for p in range(g['P'].max()+1): s = g['P'] == p; ix, t = np.unique(T2[s], return_inverse=True); q = X.tao('%s_%04d_low' % (m, p), W[ix]+[0, g['dich'], 0], t.reshape(-1, 3), g['N'][s], B.TS(BO)); q.data.normals_split_custom_set_from_vertices(nv_[ix].tolist()); low.append(q)
        for k, z in dict(V=W, T=T2+nv, U=g['N'], UM=g['U0'], C=g['C'], S=g['S'], P=g['P'], m=np.array([m]*len(T2)), N=nv_, D=g['D']).items(): du[k].append(z)
        nv += len(W); g.update(V=W, T=T2, nv=nv_)
    X.fbx(B.TAM+BO+'_low.fbx', low); np.savez(B.TAM+BO+'.npz', dich=np.array([g['dich'] for g in G]), **{k: np.concatenate(z) for k, z in du.items()}); X.don()
    json.dump(so, open(B.BC+'luoi_%s.json' % BO, 'w', encoding='utf-8'), indent=1); [print(k, v) for k, v in so.items()]; [ghep(g['m'], g['r']) for g in G]
def ghep(m, r):
    """FBX cuối: mọi bộ có lưới này (đọc npz) cộng phần giữ vật liệu cũ nguyên đỉnh, UV"""
    bs = [b for b in B.BO if m in B.BO[b]]
    if any(not os.path.exists(B.TAM+b+'.npz') for b in bs): print('chua du bo cho', m); return
    V, T, U, C, nn, mi_, sl = [], [], [], [], [], [], []; nv = 0
    for b in bs: Z = np.load(B.TAM+b+'.npz'); k = Z['m'] == m; ix, t = np.unique(Z['T'][k], return_inverse=True); V.append(Z['V'][ix]); T.append(t.reshape(-1, 3)+nv); nv += len(ix); U.append(Z['U'][k]); C.append(Z['C'][k]); nn.append(Z['N'][ix]); mi_.append(np.full(k.sum(), len(sl))); sl.append('M_'+B.TS(b))
    gi = np.isin(r['S'], B.GIU.get(m, ()))
    if gi.any(): ix, t = np.unique(r['T'][gi], return_inverse=True); t = t.reshape(-1, 3); V2 = r['V'][ix]; us = sorted(set(r['S'][gi])); V.append(V2); T.append(t+nv); U.append(r['U'][gi]); C.append(r['C'][gi]); nn.append(phap(V2, t)); mi_.append(len(sl)+np.searchsorted(us, r['S'][gi])); sl += ['M_'+s for s in us]
    V, T, U, C, nn, mi_ = (np.concatenate(q) for q in (V, T, U, C, nn, mi_)); X.don(); os.makedirs(B.FBX, exist_ok=True); o = X.tao(m, V, T, U); [o.data.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s)) for s in sl]; o.data.polygons.foreach_set('material_index', mi_.astype(np.int32)); c = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', C.reshape(-1).astype('f')); o.data.color_attributes.active_color = c; o.data.color_attributes.render_color_index = 0; o.data.normals_split_custom_set_from_vertices(nn.tolist()); obs = [o]
    for t, Q, F in r['ucx']: u = bpy.data.meshes.new(t); u.from_pydata(Q.tolist(), [], F); q = bpy.data.objects.new(t, u); bpy.context.scene.collection.objects.link(q); obs.append(q)
    X.fbx(B.FBX+m+'.fbx', obs, colors_type='LINEAR'); print('ghi', m, len(T), 'tg', sl); X.don()
# ------------------------------------------------------------ lưới nhiều tam giác
def chia(V, T, K, L):
    """chẻ mọi cạnh dài hơn L tới khi hết, luôn khớp nhau. K: thuộc tính theo góc (n, 3, k)"""
    for _ in range(14):
        e = np.stack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1); d = np.linalg.norm(V[e[..., 0]]-V[e[..., 1]], axis=-1); c = d > L
        # tam giác dẹt: chỉ chẻ cạnh gần bằng cạnh dài nhất, cạnh khác đợi lượt sau
        c &= d > .55*d.max(1)[:, None]; k = np.sort(e.reshape(-1, 2), 1); uq, iv = np.unique(k[:, 0]*len(V)+k[:, 1], return_inverse=True); iv = iv.reshape(-1); che = np.zeros(len(uq), bool); che[iv[c.reshape(-1)]] = 1
        if not che.any(): break
        dau = np.zeros(len(uq), int); dau[iv] = np.arange(len(iv)); so = np.cumsum(che)-1+len(V); moi = k[dau[che]]; V = np.vstack([V, V[moi].mean(1)]); c = che[iv].reshape(-1, 3); g = np.where(c, so[iv].reshape(-1, 3), -1); n = c.sum(1); R, Q = [T[n == 0]], [K[n == 0]]; giua = lambda k_, a: (k_[:, a]+k_[:, (a+1) % 3])/2
        for a in range(3):      # một cạnh chẻ
            s = (n == 1) & c[:, a]; t, k_, m = T[s], K[s], g[s, a]; b, z = (a+1) % 3, (a+2) % 3; u = giua(k_, a); R += [np.c_[t[:, a], m, t[:, z]], np.c_[m, t[:, b], t[:, z]]]; Q += [np.stack([k_[:, a], u, k_[:, z]], 1), np.stack([u, k_[:, b], k_[:, z]], 1)]
            s = (n == 2) & ~c[:, a]; t, k_ = T[s], K[s]; m1, m2 = g[s, b], g[s, z]; u1, u2 = giua(k_, b), giua(k_, z)      # cạnh a nguyên; b = (b,z), z = (z,a)
            R += [np.c_[t[:, z], m2, m1], np.c_[t[:, a], t[:, b], m1], np.c_[t[:, a], m1, m2]]; Q += [np.stack([k_[:, z], u2, u1], 1), np.stack([k_[:, a], k_[:, b], u1], 1), np.stack([k_[:, a], u1, u2], 1)]
        s = n == 3; t, k_, m = T[s], K[s], g[s]; u = [giua(k_, a) for a in range(3)]; R += [np.c_[t[:, 0], m[:, 0], m[:, 2]], np.c_[m[:, 0], t[:, 1], m[:, 1]], np.c_[m[:, 2], m[:, 1], t[:, 2]], m]; Q += [np.stack([k_[:, 0], u[0], u[2]], 1), np.stack([u[0], k_[:, 1], u[1]], 1), np.stack([u[2], u[1], k_[:, 2]], 1), np.stack(u, 1)]; T, K = np.vstack(R), np.concatenate(Q)
    return V, T, K
def mem(X_, E, k, f=.5):
    n = len(X_); d = np.maximum(np.bincount(E.reshape(-1), minlength=n), 1)[:, None]
    for _ in range(k): S = np.stack([np.bincount(E[:, 0], X_[E[:, 1], c], n)+np.bincount(E[:, 1], X_[E[:, 0], c], n) for c in range(X_.shape[1])], 1); X_ = X_*(1-f)+f*S/d
    return X_
def phap(V, T): Q = V[T]; f = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); n = np.stack([sum(np.bincount(T[:, c], f[:, a], len(V)) for c in range(3)) for a in range(3)], 1); return n/(np.linalg.norm(n, axis=1)[:, None]+1e-20)
_anh = {}
def do_cao(slot, uv):
    if slot not in B.CAO_TEX: return np.full(len(uv), .5)
    if slot not in _anh: i = bpy.data.images.load(B.MT+'textures/'+B.CAO_TEX[slot]+'_BC.png'); i.alpha_mode = 'CHANNEL_PACKED'; w, h = i.size; q = np.empty(w*h*4, 'f'); i.pixels.foreach_get(q); _anh[slot] = q.reshape(h, w, 4)[..., 3]; bpy.data.images.remove(i)
    a = _anh[slot]; h, w = a.shape; x, y = uv[:, 0] % 1*w-.5, uv[:, 1] % 1*h-.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x-x0, y-y0; p = lambda j, i: a[j % h, i % w]; return (p(y0, x0)*(1-f)+p(y0, x0+1)*f)*(1-g)+(p(y0+1, x0)*(1-f)+p(y0+1, x0+1)*f)*g
def nhap_nho(ma, X_, N, Y, canh, day, sd):
    """thớ, nứt, mẻ, búa gõ theo chất, mét dọc pháp tuyến. Y: tọa độ theo trục chính, trục 2 = chiều dài"""
    v, fb, ss = B.vn, B.fb, B.ss; d = np.zeros(len(X_)); c = np.clip(canh, 0, 1)
    if ma in ('go', 'go_cham', 'go_chay'):
        k = .45 if ma == 'go_cham' else 1.; th = Y+.012*np.stack([v(X_, 3, sd), v(X_, 4, sd+1), 0*d], 1); d += .0007*k*fb(th, (70, 70, 2.2), sd, 3); d -= .0032*k*ss(0, .035, .035-np.abs(v(th, (38, 38, 1.1), sd+4)))*ss(.15, .5, v(Y, (6, 6, 1.6), sd+5)); d -= .0014*k*ss(.55, .8, v(X_, 45, sd+6)); d -= .0045*c*ss(.05, .55, v(Y, (28, 28, 9), sd+7)); d += .0010*v(X_, 9, sd+8)
        if ma == 'go_chay': d -= .004*ss(0, .16, .16-np.abs(v(Y, (34, 34, 22), sd+9)))
    elif ma == 'sat': d += .0005*v(X_, 45, sd)-.0007*ss(.35, .7, v(X_, 120, sd+1))+.0005*v(X_, 14, sd+2)-.0012*c*ss(.2, .6, v(X_, 40, sd+3)); d *= min(1, max(.3, day/.012))
    elif ma == 'vang': d += .0006*v(X_, 38, sd)+.0004*v(X_, 85, sd+1)-.0012*ss(.45, .8, v(X_, 24, sd+2)); d *= min(1, max(.25, day/.015))
    elif ma == 'da': d += .0035*fb(X_, 14, sd, 4)+.0012*v(X_, 90, sd+2)-.012*c*ss(0, .55, v(X_, 13, sd+3))-.004*ss(.45, .7, v(X_, 30, sd+4))
    elif ma in ('da_do', 'da_thuoc'): r1 = 1-np.abs(v(X_, 15, sd)); d += .0016*(r1-.5)+.0007*(1-np.abs(v(X_, 52, sd+1)))-.0012*c*ss(.1, .5, v(X_, 30, sd+2)); d *= min(1, max(.3, day/.02)) if ma == 'da_thuoc' else 1
    elif ma in ('vai', 'bao', 'long'): d += .0022*fb(X_, (9, 9, 6), sd, 3)+.0006*v(X_, 60, sd+1); d *= min(1, max(.25, day/.03))
    elif ma == 'giap': d += .0006*v(X_, 30, sd)
    return d
def cao(BO, he=2.1):
    """he: cạnh dài nhất của lưới nhiều tam giác, tính bằng điểm ảnh của ảnh 2048 (cạnh trung bình khoảng 0,6 số này)"""
    B.CHI_CAO = True
    Z = np.load(B.TAM+BO+'.npz'); X.don(); high = []; t0 = time.time(); tong = 0; A_ = {k: Z[k] for k in Z.files}; px = lambda u: np.abs((u[:, 1, 0]-u[:, 0, 0])*(u[:, 2, 1]-u[:, 0, 1])-(u[:, 1, 1]-u[:, 0, 1])*(u[:, 2, 0]-u[:, 0, 0]))/2
    for k, m in enumerate(B.BO[BO]):
        c = A_['m'] == m; V, T, S, P, U, UM, C = A_['V'], *(A_[q][c] for q in ('T', 'S', 'P', 'U', 'UM', 'C')); gan = {}; lac = []; bv = BVHTree.FromPolygons(V.tolist(), T.tolist()); t1 = tong
        B.chem.hop = (V[T].reshape(-1, 3).min(0), V[T].reshape(-1, 3).max(0))
        for p, n, r in B.dinh(m):
            q = bv.find_nearest(Vector(p)); (gan.setdefault(int(P[q[2]]), []).append((np.array(q[0]), n, r)) if q[3] < .02 else lac.append(p))
        thu = np.argsort(P, kind='stable'); bien = np.r_[0, np.flatnonzero(np.diff(P[thu]))+1, len(P)]
        for a, b in zip(bien, bien[1:]):
            s = thu[a:b]; p = int(P[s[0]]); sl = str(S[s[0]]); ma = B.lop_slot(sl); ix, t = np.unique(T[s], return_inverse=True); w2, iv = np.unique(np.round(V[ix], 6), axis=0, return_inverse=True); t = iv.reshape(-1)[t].reshape(-1, 3); ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); t, s = t[ok], s[ok]; Q = w2[t]; dt = np.linalg.norm(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]), axis=1).sum()/2; L_ = float(np.clip(he/max(1., math.sqrt(px(U[s]).sum()/max(dt, 1e-12))*PX), .0012, .012))
            e = np.unique(np.sort(np.vstack([t[:, :2], t[:, 1:], t[:, ::2]]), 1), axis=0, return_counts=True)[1]; kin = (e == 2).all(); day = abs(np.einsum('ij,ij->i', Q[:, 0], np.cross(Q[:, 1], Q[:, 2])).sum()/6)*2/max(dt, 1e-12) if kin else .03
            K = np.concatenate([UM[s], C[s]], -1); W, t, K = chia(w2, t, K, L_); E = np.vstack([t[:, :2], t[:, 1:], t[:, ::2]]); E.sort(1); E = np.unique(E[:, 0]*len(W)+E[:, 1]); E = np.stack([E//len(W), E % len(W)], 1); bw = None
            if not kin: d_ = np.sort(np.vstack([t[:, :2], t[:, 1:], t[:, ::2]]), 1); uq, ct = np.unique(d_[:, 0]*len(W)+d_[:, 1], return_counts=True); bw = np.unique(np.r_[uq[ct == 1]//len(W), uq[ct == 1] % len(W)]); W0 = W[bw].copy()
            Xs = mem(W, E, 2 if day < .008 else 3 if ma in ('vang', 'sat') else 5)
            if bw is not None and len(bw): Xs[bw] = W0      # mép tấm hở đứng yên
            N = phap(Xs, t); canh = np.clip(1-np.linalg.norm(mem(N, E, 4), axis=1), 0, .3)/.12; n = len(Xs); sd = p % 997*13+k*101+5; ev = np.linalg.eigh(np.cov((w2-w2.mean(0)).T))[1]; Y = (Xs-Xs.mean(0))@ev
            v3 = t.reshape(-1); ct = np.maximum(np.bincount(v3, minlength=n), 1); h = np.bincount(v3, do_cao(sl, K[..., :2].reshape(-1, 2)), n)/ct; Cv = np.stack([np.bincount(v3, K[..., 2+q].reshape(-1), n)/ct for q in range(4)], 1); d = nhap_nho(ma, Xs, N, Y, canh, day, sd); ch = B.CHAM.get(sl, 0)*min(1., max(.12, day/.05)); d += ch*(h-(.62 if sl == 'LdGoCham' else .5)); d += B.chi_tiet(m, Xs, N, np.full(n, ma), np.full(n, p), h, Cv)['cao']
            if day < .012: d = np.clip(d, -day*.25, day*.4)
            Xs = Xs+N*d[:, None]+[0, float(A_['dich'][k]), 0]; o = X.tao('%s_%04d_high' % (m, p), np.zeros((3, 3)), np.array([[0, 1, 2]])); me = bpy.data.meshes.new(o.name); me.vertices.add(n); me.vertices.foreach_set('co', Xs.astype('f').ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel().astype(np.int32)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); me.update(calc_edges=True); cu = o.data; o.data = me; bpy.data.meshes.remove(cu)
            if p in gan:
                bm = bmesh.new(); bm.from_mesh(me)
                for c_, n_, r in gan[p]: mt = Vector(n_).to_track_quat('Z', 'Y').to_matrix().to_4x4(); mt.translation = Vector(np.array(c_)+np.array(n_)*.0008+np.array([0, A_['dich'][k], 0])); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=r, matrix=mt@Matrix.Diagonal((1, 1, .5, 1)))
                [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me); bm.free()
            high.append(o); tong += len(me.polygons)
        print('%-24s dinh %d, ngoai bo %d; cao: %.2f tr mat, tong %.2f, %.0fs' % (m, sum(map(len, gan.values())), len(lac), (tong-t1)/1e6, tong/1e6, time.time()-t0), flush=True)
    bpy.context.view_layer.update(); X.fbx(B.TAM+BO+'_high.fbx', high); print('xuat', os.path.getsize(B.TAM+BO+'_high.fbx')//2**20, 'MB', round(time.time()-t0))
if __name__ == '__main__':
    for v in A[1:] or ['thap', 'cao']: dict(thap=thap, cao=cao)[v](A[0])
