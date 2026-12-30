"""a09_secondary.py -- chuyen dong phu (vay, khan, xich, toc, giap vai, xuong xoan) cho clip bat ky tren bo xuong Knight.
blender -b --factory-startup --disable-autoexec Knight_Rig.blend --python-exit-code 1 -P a09_secondary.py -- <clip.fbx | ten action> <ra.fbx> [--loop 0|1] [--speed cm_s | 'bieu thuc theo t (giay)'] [--rate play_rate] [--noi_dau <pkl>@khung] [--noi_cuoi <pkl>@khung] [--pkl <ra>]
Khong luu blend. Vat ly: moi khop la mot hat co quan tinh, bi keo ve dang ru cua luoi (trong luc), can gio, ma sat san,
va cham voi luoi chan / giay / than / kiem that (da skin theo khung). Clip lap chay nhieu vong toi khi on dinh roi khep kin."""
import bpy, sys, math, json, os
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
DT = 1 / 30
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def fr3(d, h): d = nrm(d); h = nrm(h - d * (h * d).sum(-1, keepdims=True)); return np.stack([d, h, np.cross(d, h)], -1)   # cot = truc
def yaw_of(R): x = R[..., :, 1].copy(); x[..., 2] = 0; y = nrm(x); r = np.zeros(R.shape); r[..., 0, 0] = y[..., 1]; r[..., 1, 0] = -y[..., 0]; r[..., :, 1] = y; r[..., 2, 2] = 1; return r
def slerp(A, B, t): return np.array(Matrix(A).to_quaternion().slerp(Matrix(B).to_quaternion(), t).to_matrix())
class Rig:
    def __init__(s, arm, sk):
        s.arm, s.sk = arm, sk; bs = arm.data.bones; s.BN = [b.name for b in bs]; s.BI = {n: i for i, n in enumerate(s.BN)}; s.par = [s.BI[b.parent.name] if b.parent else -1 for b in bs]
        s.M = np.array([b.matrix_local for b in bs]); s.R = s.M[:, :3, :3]; s.H = np.array([b.head_local for b in bs]); s.T = np.array([b.tail_local for b in bs]); me = sk.data; n = len(me.vertices)
        s.co = np.empty(n * 3); me.vertices.foreach_get('co', s.co); s.co = s.co.reshape(-1, 3); gi = {g.index: s.BI[g.name] for g in sk.vertex_groups}; s.wi = np.zeros((n, 4), int); s.wv = np.zeros((n, 4))
        for v in me.vertices:
            for k, g in enumerate(sorted(v.groups, key=lambda g: -g.weight)[:4]): s.wi[v.index, k] = gi[g.group]; s.wv[v.index, k] = g.weight
        pa = me.attributes.get('part'); s.part = np.zeros(n, int)
        if pa: pa.data.foreach_get('value', s.part)
        s.PN = list(bpy.context.scene.get('part_names', [])); s.F = [tuple(p.vertices) for p in me.polygons]; s.Fp = np.array([s.part[f[0]] for f in s.F])
    def ids(s, names): k = [s.PN.index(n) for n in names]; return np.where(np.isin(s.part, k))[0]
    def sub(s, names, vf=None):                                          # luoi con: (chi so dinh, mat danh lai so)
        k = [s.PN.index(n) for n in names]; F = [f for f, p in zip(s.F, s.Fp) if p in k and (vf is None or all(vf[v] for v in f))]; u = sorted({v for f in F for v in f}); r = {v: i for i, v in enumerate(u)}; return np.array(u), [tuple(r[v] for v in f) for f in F]
    def skin(s, A, ids):                                                 # A: (nb,3,4) ma tran skin
        c = s.co[ids]; h = np.c_[c, np.ones(len(c))]; return np.einsum('vk,vkij,vj->vi', s.wv[ids], A[s.wi[ids]], h)
    def fk(s, D, P):                                                     # D (nb,3,3) quay tuyet doi so voi nghi, P (nb,3) goc -> ma tran skin
        A = np.empty((len(D), 3, 4)); A[:, :, :3] = D; A[:, :, 3] = P - np.einsum('bij,bj->bi', D, s.H); return A
def read_action(rig, act, frames=None):                                 # -> D (F,nb,3,3), P (F,nb,3)
    arm = rig.arm; sc = bpy.context.scene; arm.animation_data_create(); arm.animation_data.action = act; f0, f1 = [int(round(x)) for x in act.frame_range]; D, P = [], []
    for f in frames or range(f0, f1 + 1):
        sc.frame_set(f); m = np.array([pb.matrix for pb in arm.pose.bones]); D.append(m[:, :3, :3] @ rig.R.transpose(0, 2, 1)); P.append(m[:, :3, 3])
    arm.animation_data.action = None; return np.array(D), np.array(P)
def read_fbx(rig, path):
    sc = bpy.context.scene; o0 = set(bpy.data.objects); fp = sc.render.fps; bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False, ignore_leaf_bones=False); new = [o for o in bpy.data.objects if o not in o0]; a = next(o for o in new if o.type == 'ARMATURE'); act = a.animation_data.action
    f0, f1 = [int(round(x)) for x in act.frame_range]; Wm = np.array(a.matrix_world); S = np.linalg.norm(Wm[:3, 0]); bi = {b.name: i for i, b in enumerate(a.data.bones)}; have = [n for n in rig.BN if n in bi]; D, P = [], []; nb = len(rig.BN)
    # FBX chi co clip khong mang tu the nghi: doc ma tran tuyet doi, truc xuong theo quy uoc xuat (Y chinh, X phu), kiem bang do lech khop so voi bo xuong
    for f in range(f0, f1 + 1):
        sc.frame_set(f); m = np.array([Wm @ np.array(pb.matrix) for pb in a.pose.bones]); d = np.empty((nb, 3, 3)); p = np.empty((nb, 3))
        for i, n in enumerate(rig.BN):
            if n in bi: d[i] = m[bi[n], :3, :3] / S @ rig.R[i].T; p[i] = m[bi[n], :3, 3]
            else: j = rig.par[i]; d[i] = d[j]; p[i] = p[j] + d[j] @ (rig.H[i] - rig.H[j])
        D.append(d); P.append(p)
    D, P = np.array(D), np.array(P); e = {n: float(np.abs(P[:, i] - P[:, rig.par[i]] - np.einsum('fij,j->fi', D[:, rig.par[i]], rig.H[i] - rig.H[rig.par[i]])).max()) for i, n in enumerate(rig.BN) if n in bi and n not in ('root', 'pelvis', 'Sword_R') and not n.startswith('chain_back')}
    w = max(e, key=e.get); print('FBX', os.path.basename(path), 'xuong khop', len(have), '/', nb, 'lech khop max mm %.2f (%s)' % (e[w] * 1000, w), 'khung', f0, f1, 'fps', sc.render.fps); assert e[w] < .004, 'clip khong cung bo xuong / tu the nghi'
    for o in new: bpy.data.objects.remove(o)
    sc.render.fps = fp if fp else 30; return D, P, os.path.basename(path)
# ================= ong va cham: truc gap khuc + luoi that =================
class Tube:
    def __init__(s, rig, names, axis, L, vf=None): s.rig, s.axis, s.L = rig, axis, L; s.ids, s.F = rig.sub(names, vf)
    def at(s, A):
        q = s.rig.skin(A, s.ids); s.lo, s.hi = q.min(0), q.max(0); s.t = BVHTree.FromPolygons(q.tolist(), s.F); s.ax = np.array([A[b][:, :3] @ p + A[b][:, 3] for b, p in s.axis]); return s
    def push(s, Q, mg, rmax=None):                                       # -> do sau (n,), huong (n,3)
        a, b = s.ax[:-1], s.ax[1:]; d = b - a; t = np.clip(np.einsum('nsi,si->ns', Q[:, None] - a[None], d) / (d * d).sum(1), 0, 1); c = a[None] + t[..., None] * d[None]; r = np.linalg.norm(Q[:, None] - c, axis=2); k = r.argmin(1); n = np.arange(len(Q)); c, r = c[n, k], r[n, k]
        u = (Q - c) / np.maximum(r, 1e-6)[:, None]; dep = np.zeros(len(Q))
        for i in np.where(r < (rmax or s.L * .8))[0]:
            h = s.t.ray_cast(V(c[i] + u[i] * s.L), V(-u[i]), s.L)
            if h[0] is not None: dep[i] = max(0, s.L - h[3] + mg - r[i])
        return dep, u
def tube_gap(t, Q):                                                       # khoang ho cua diem toi mat ngoai ong (am = lun), huong ra ngoai
    d, u = t.push(Q, 1.0, 9); return np.where(d > 0, 1.0 - d, 9.0), u
def push_out(t, Q, O, mg, L):                                            # vai phai o PHIA NGOAI vat can: tia tu ngoai vao doc huong ra ngoai O
    dep = np.zeros(len(Q)); lo = np.array(t.lo) - .02; hi = np.array(t.hi) + .02; E = Q + O * L; m = np.all(np.maximum(Q, E) > lo, 1) & np.all(np.minimum(Q, E) < hi, 1)
    for i in np.where(m)[0]:
        h = t.t.ray_cast(V(E[i]), V(-O[i]), L + mg)
        if h[0] is not None and h[1].dot(V(O[i])) > 0: dep[i] = max(0, L + mg - h[3])
    return dep
SKIRT = ['skirt_fl', 'skirt_l', 'skirt_bl', 'skirt_b', 'skirt_br', 'skirt_r', 'skirt_fr']; CAPE = ['cape_f', 'cape', 'cape_b']
BOOT = ['giap_chan', 'giap_bap_chan', 'phan_V', 'giap_co_chan', 'giap_canh_chim_ngoai', 'giap_canh_chim__trong']; FOOT = ['than_cao_got', 'ornament_got_chan_01', 'giap_mui_chan1', 'orrnament_mui_chan', 'orrnament_mui_chan_L_mirror']
def leg_tubes(rig):
    r = []; X = rig.co[:, 0]; Zc = rig.co[:, 2]
    for s, g in (('_l', 1), ('_r', -1)):
        b = lambda n: rig.BI[n + s]; H = rig.H; side = X * g > .004
        r.append(Tube(rig, BOOT + ['body_low1'], [(b('thigh'), H[b('thigh')]), (b('thigh'), H[b('calf')]), (b('calf'), H[b('foot')])], .34, side & (Zc < 1.02) & (np.abs(X) < .3)))
        q = lambda x, y, z: np.array([x * g, y, z]); r.append(Tube(rig, FOOT + ['giap_chan'], [(b('foot'), q(.165, .07, .10)), (b('foot'), q(.170, .070, .02)), (b('foot'), q(.182, -.02, .03)), (b('ball'), q(.195, -.09, .02))], .26, side & (Zc < .17)))
    return r
def samples(rig, names, bones):                                         # dinh + tam mat + giua canh dai, kem trong so
    ids = rig.ids(names); k = [rig.PN.index(n) for n in names]; F = [f for f, p in zip(rig.F, rig.Fp) if p in k]; B = [[v] for v in ids] + [list(f) for f in F]; ed = {tuple(sorted((a, b))) for f in F for a, b in zip(f, f[1:] + f[:1])}; B += [list(e) for e in ed if np.linalg.norm(rig.co[e[0]] - rig.co[e[1]]) > .035]
    if len(F) < 3000:                                                    # luoi thua: them 4 diem phan tu moi mat, than khong loi giua hai mau
        B += [[a, a, a, b, c, c, d, d] if len(f) == 4 else [a, a, b, c] for f in F for k in range(len(f)) for a, b, c, d in [(f[k], f[(k + 1) % len(f)], f[(k + 2) % len(f)], f[k - 1])]]
    if len(B) > 9000 or len(F) >= 3000:                                                    # luoi day (khan v2): mot diem moi o 22 mm, dinh duoc uu tien
        g = {}; [g.setdefault(tuple(np.floor(rig.co[b].mean(0) / .022).astype(int)), b) for b in B]; B = list(g.values())
    n = len(B); C = np.array([rig.co[b].mean(0) for b in B]); Wm = np.zeros((n, len(rig.BN)))
    for i, b in enumerate(B): [np.add.at(Wm[i], rig.wi[v], rig.wv[v] / len(b)) for v in b]
    m = Wm[:, bones].sum(1) > .25; return C[m], Wm[m], len(ids)
class Cloth:
    """Nhom chuoi nm (moi chuoi m xuong) lien ket ngang; sp = diem mau tren luoi, trong so W."""
    def __init__(s, rig, chains, m, meshes, om, zeta, drag, mix, lat, ref, tan=.5):
        s.puff = 4.; s.rig, s.ch, s.m, s.om, s.z, s.drag, s.mix, s.lat, s.ref, s.tan = rig, chains, m, np.array(om), zeta, np.array(drag), np.array(mix), lat, rig.BI[ref], tan; BI = rig.BI; s.b = np.array([[BI['%s_0%d' % (c, k + 1)] for k in range(m)] for c in chains]); nc = len(chains)
        s.X0 = np.array([[rig.H[b] for b in r] + [rig.T[r[-1]]] for r in s.b]); s.Ln = np.linalg.norm(np.diff(s.X0, axis=1), axis=2); s.pb = [rig.par[r[0]] for r in s.b]; s.Lt = np.linalg.norm(np.diff(s.X0, axis=0), axis=2)
        s.d0 = np.diff(s.X0, axis=1); s.t0 = s.tang(s.X0); s.F0 = fr3(s.d0, s.t0)
        s.C, W, _ = samples(rig, meshes, s.b.ravel()) if meshes else (np.zeros((0, 3)), np.zeros((0, len(rig.BN))), 0); s.Wc = W[:, s.b.ravel()]; oth = W.copy(); oth[:, s.b.ravel()] = 0; s.oi = np.argsort(-oth, 1)[:, :3]; s.ow = np.take_along_axis(oth, s.oi, 1)
        A = np.zeros((len(s.C), nc * (m + 1)))
        for c in range(nc):
            for k in range(m): d = s.d0[c, k]; t = np.clip((s.C - s.X0[c, k]) @ d / (d @ d), 0, 1.2); w = s.Wc[:, c * m + k]; A[:, c * (m + 1) + k] += w * (1 - np.minimum(t, 1)); A[:, c * (m + 1) + k + 1] += w * t
        A[:, [c * (m + 1) for c in range(nc)]] = 0; s.A = A; o = s.C - np.array([0, .02, 0]); o[:, 2] = 0; s.O1 = nrm(o); fi = np.degrees(np.arctan2(np.abs(o[:, 0]), -o[:, 1])); f2 = fi + (95 - fi) * (1 - ss(60, 95, fi)); f2 = np.radians(np.where(fi < 95, f2, fi)); s.O = np.c_[np.sin(f2) * np.where(o[:, 0] < 0, -1, 1), -np.cos(f2), 0 * f2]; o = s.X0 - np.array([0, .02, 0]); o[..., 2] = 0; s.OJ = nrm(o)
    def joints(s, D, P): return np.array([[P[b] for b in r] + [P[r[-1]] + D[r[-1]] @ (s.rig.T[r[-1]] - s.rig.H[r[-1]])] for r in s.b])
    def tang(s, X):
        if len(X) == 1: return np.tile(np.array([1., 0, 0]), (1, s.m, 1))
        M = (X[:, :-1] + X[:, 1:]) / 2; t = np.empty_like(M); t[1:-1] = M[2:] - M[:-2]; t[0] = M[1] - M[0]; t[-1] = M[-1] - M[-2]; return t
    def rot(s, X, Y):                                                    # quay tuyet doi cua tung xuong chuoi
        t = nrm(s.tang(X)) * s.tan + nrm(s.t0 @ Y.T) * (1 - s.tan) if len(X) > 1 else s.t0 @ Y.T; return fr3(np.diff(X, axis=1), t) @ s.F0.transpose(0, 1, 3, 2)
    def pts(s, X, Y, A):                                                 # vi tri diem mau
        R = s.rot(X, Y).reshape(-1, 3, 3); X0 = s.X0[:, :-1].reshape(-1, 3); T = X[:, :-1].reshape(-1, 3) - np.einsum('bij,bj->bi', R, X0); q = np.einsum('nb,bij,nj->ni', s.Wc, R, s.C) + s.Wc @ T
        O = A[s.oi]; return q + np.einsum('nk,nkij,nj->ni', s.ow, O[..., :3], s.C) + np.einsum('nk,nki->ni', s.ow, O[..., 3])
    def root(s, A): return np.array([A[p][:, :3] @ s.X0[c, 0] + A[p][:, 3] for c, p in enumerate(s.pb)])
    def goal(s, A, Y, wind):
        s.oy = s.OJ @ Y.T                                                # dang ru: hinh nghi quay theo yaw, vai dot dau theo ca khung hong
        Rf = A[s.ref][:, :3]; X = np.empty_like(s.X0); X[:, 0] = s.root(A)
        for k in range(s.m): R = slerp(Y, Rf, float(s.mix[k])); X[:, k + 1] = s.lay(X[:, k], X[:, k] + s.d0[:, k] @ R.T, k, s.OJ[:, k + 1] @ Y.T)
        return X
    def lay(s, a, b, k, o=None):                                         # dau duoi doan k: dung chieu dai; cham san thi trai dai theo phuong ngang, khong don cuc
        L = s.Ln[:, k]; d = nrm(b - a) * L[:, None]; e = a + d; m = e[:, 2] < .006
        if m.any():
            dz = np.clip(.006 - a[:, 2], -L, L); h = d.copy(); h[:, 2] = 0; n = np.linalg.norm(h, axis=1)
            o = o if o is not None else s.oy[:, k + 1]; c = np.minimum(0, (h * o).sum(1)); h = h - o * c[:, None] * 1.0 + o * .08; n = np.linalg.norm(h, axis=1)   # duoi vai luon trai RA NGOAI, khong lat vao trong
            u = h / np.maximum(n, 1e-6)[:, None]; r = np.sqrt(np.maximum(L * L - dz * dz, 0)); f = a + u * r[:, None]; f[:, 2] = a[:, 2] + dz; e[m] = f[m]
        return e
    def length(s, X):
        for k in range(s.m): X[:, k + 1] = s.lay(X[:, k], X[:, k + 1], k)
        return X
    def smooth(s, E, lam):                                               # lam muot do lech doc chuoi va sang chuoi ben
        a = E.copy(); a[:, 1:-1] += lam * ((E[:, :-2] + E[:, 2:]) / 2 - E[:, 1:-1]); a[:, -1] += lam * (E[:, -2] - E[:, -1]) * .5
        if len(E) > 2: b = a.copy(); b[1:-1] += lam * ((a[:-2] + a[2:]) / 2 - a[1:-1]); a = b
        a[:, 0] = E[:, 0]; return a
    def lateral(s, X):
        if len(X) < 2 or not s.lat: return X
        d = X[1:, 1:] - X[:-1, 1:]; L = np.linalg.norm(d, axis=2); L0 = s.Lt[:, 1:]; e = np.where(L > L0 * s.lat[1], L - L0 * s.lat[1], np.where(L < L0 * s.lat[0], L - L0 * s.lat[0], 0)) * .5; c = d / np.maximum(L, 1e-6)[..., None] * (e * .7)[..., None]; X[:-1, 1:] += c; X[1:, 1:] -= c; return X
    def collide(s, X, Y, A, tubes, sword, floor, mg, it):
        nj = s.m + 1; deep = 0; s.oy = s.OJ @ Y.T
        for _ in range(it):
            Q = s.pts(X, Y, A); dl = np.zeros_like(Q); act = np.zeros(len(Q))
            O1, O2 = s.O1 @ Y.T, s.O @ Y.T; fr_ = s.O[:, 0] * s.O1[:, 0] + s.O[:, 1] * s.O1[:, 1] < .995
            for t in tubes:                                              # huong ra ngoai; ta truoc bi dui nang qua thi thoat sang ben neu ngan hon
                dep = push_out(t, Q, O1, mg, .55); u = O1.copy(); m = np.where((dep > .05) & fr_)[0]
                if len(m): d2 = push_out(t, Q[m], O2[m], mg, .55); k = (d2 < .6 * dep[m]) & (d2 > 0); u[m[k]] = O2[m[k]]; dep[m[k]] = d2[k]
                if getattr(t, 'up', 0):                                  # quy / ngoi sau, dui gan nam ngang: vai vat QUA MAT TREN dui neu duong do ngan hon, khong bi day doc dui ra khoi goi
                    dep = dep * ss(.45, .85, s.A.sum(1)); d = nrm(t.ax[1] - t.ax[0]); m = np.where(dep > .03)[0]      # diem sat cap vay (gan nhu khong cu dong duoc) khong duoc keo ca chuoi di mai
                    if d[2] > -.75 and len(m):          # hai duong thoat khac: ngang sang MAT NGOAI dui (vay ho phia truoc nen chan tho ra ngoai, vai truot ra sau goi), hoac len mat tren dui
                        dh = nrm(np.array([d[0], d[1], 0])); sg = 1 if (t.ax[0] - A[s.rig.BI['pelvis']][:, :3] @ s.rig.H[s.rig.BI['pelvis']] - A[s.rig.BI['pelvis']][:, 3]) @ Y[:, 0] > 0 else -1; o4 = np.array([-dh[1], dh[0], 0]) * sg; o4 = o4 if o4 @ (Y[:, 0] * sg) > 0 else -o4
                        u4 = np.tile(o4, (len(m), 1)); d4 = push_out(t, Q[m], u4, mg, .4); u3 = np.array([0, 0, 1.]) - d * d[2]; u3 = nrm(nrm(u3)[None] + .5 * u4); d3 = push_out(t, Q[m], u3, mg, .4); d4 = np.where(d4 > 0, d4, 9); f3 = np.where(s.A[m].argmax(1) % nj <= 1, .55, 1.4); d3 = np.where(d3 > 0, d3 * f3, 9)                    # doan dau (sat hong) vat len mat tren dui, doan duoi truot ra mat ngoai
                        k = (d4 <= d3) & (d4 < dep[m]); u[m[k]] = u4[k]; dep[m[k]] = d4[k]; k = (d3 < d4) & (d3 < dep[m]); u[m[k]] = u3[k]; dep[m[k]] = d3[k] / f3[k]
                b = dep > act; dl[b] = u[b] * dep[b][:, None]; act = np.maximum(act, dep)
            if sword is not None:
                a, b = sword; d = b - a; k = np.clip((Q - a) @ d / (d @ d), 0, 1); r = Q - a - k[:, None] * d; L = np.linalg.norm(r, axis=1); e = np.maximum(0, .035 - L); dl += r / np.maximum(L, 1e-6)[:, None] * e[:, None]; act = np.maximum(act, e)
            if floor: e = np.maximum(0, .002 - Q[:, 2]); dl[:, 2] += e; act = np.maximum(act, e)
            deep = act.max() if len(act) else 0
            m = act > 2e-4
            if not m.any(): break
            Am = s.A[m]; a2 = (Am ** 2).sum(1, keepdims=True); g = Am / np.maximum(a2, .15); w = Am * act[m][:, None]; den = np.maximum((Am * (act[m][:, None] > 0) * act[m][:, None]).sum(0), 1e-9); dX = np.einsum('nj,ni->ji', g * w, dl[m]) / den[:, None]; dX = dX.reshape(len(X), nj, 3); nb = s.smooth(dX, .5); X += np.where(np.linalg.norm(nb, axis=2, keepdims=True) > np.linalg.norm(dX, axis=2, keepdims=True), nb, dX); X[:, 0] = s.root(A)
            if floor: X[:, 1:, 2] = np.maximum(X[:, 1:, 2], .006)
            X = s.length(X)
        return X, deep
    def mesh_init(s, names):                                             # luoi that cua vai, de go tung cap mat con cat giay
        s.mi, s.mF = s.rig.sub(names); n = len(s.mi); W = np.zeros((n, len(s.rig.BN))); [np.add.at(W, (np.arange(n), s.rig.wi[s.mi][:, k]), s.rig.wv[s.mi][:, k]) for k in range(4)]; C = s.rig.co[s.mi]; b = s.b.ravel(); nc = len(s.b); Wc = W[:, b]; oth = W.copy(); oth[:, b] = 0; oi = np.argsort(-oth, 1)[:, :3]; A = np.zeros((n, nc * (s.m + 1)))
        for c in range(nc):
            for k in range(s.m): d = s.d0[c, k]; t = np.clip((C - s.X0[c, k]) @ d / (d @ d), 0, 1.2); w = Wc[:, c * s.m + k]; A[:, c * (s.m + 1) + k] += w * (1 - np.minimum(t, 1)); A[:, c * (s.m + 1) + k + 1] += w * t
        A[:, [c * (s.m + 1) for c in range(nc)]] = 0; o = C - np.array([0, .02, 0]); o[:, 2] = 0; s.mesh = dict(C=C, Wc=Wc, oi=oi, ow=np.take_along_axis(oth, oi, 1), A=A, O=nrm(o))
    def mpts(s, X, Y, A): keep = s.C, s.Wc, s.oi, s.ow; m = s.mesh; s.C, s.Wc, s.oi, s.ow = m['C'], m['Wc'], m['oi'], m['ow']; q = s.pts(X, Y, A); s.C, s.Wc, s.oi, s.ow = keep; return q
    def uncross(s, X, Y, A, leg, mg, it):                                # leg = (dinh da skin, mat, BVH); day mat vai theo phap tuyen huong ra ngoai toi khi het cat
        P, F, tL = leg; nj = s.m + 1; X = X.copy(); s.oy = s.OJ @ Y.T; O = s.mesh['O'] @ Y.T; Am0 = s.mesh['A']; n0 = 0; best = (1 << 30, X)
        for k in range(it + 1):
            Q = s.mpts(X, Y, A); ov = BVHTree.FromPolygons(Q.tolist(), s.mF).overlap(tL); n0 = n0 or len(ov)
            if len(ov) < best[0]: best = (len(ov), X.copy())              # tu the quy: go co the lam nang them, nen giu lan it cat nhat
            if not ov or k == it: break
            act = np.zeros(len(Q)); dl = np.zeros_like(Q)
            for i, j in ov:
                f = list(s.mF[i]); q = Q[f]; n = nrm(np.cross(q[2] - q[0], q[-1] - q[1] if len(f) > 3 else q[1] - q[0])); o = nrm(O[f].mean(0)); n = n if n @ o > 0 else -n; e = min(max(float(((P[list(F[j])] - q.mean(0)) @ n).max()), 0) , .03) + mg; u = nrm(n + .5 * o)
                for v in f:
                    if e > act[v]: act[v] = e; dl[v] = u * e
            m = act > 0; Am = Am0[m]; a2 = (Am ** 2).sum(1, keepdims=True); w = Am * act[m][:, None]; dX = np.einsum('nj,ni->ji', Am / np.maximum(a2, .15) * w, dl[m]) / np.maximum(w.sum(0), 1e-9)[:, None]; dX = dX.reshape(len(X), nj, 3); nb = s.smooth(dX, .5); X += np.where(np.linalg.norm(nb, axis=2, keepdims=True) > np.linalg.norm(dX, axis=2, keepdims=True), nb, dX); X[:, 0] = s.root(A); X[:, 1:, 2] = np.maximum(X[:, 1:, 2], .006); X = s.length(X)
        return best[1], n0
    def run(s, As, Ys, loop, vel, tubes, swords, floor=True, mg=.008, sub=3, itc=2, log='', start=None, end=None, legf=None, fall=None, low=None, pin=None):
        N = len(As); still = loop and float(np.max(vel)) == 0; X = s.goal(As[0], Ys[0], None); X = s.length(X); Vl = np.zeros_like(X); h = DT / sub; 
        if start is not None and not loop:                               # bat dau tu dung dang vai cua clip truoc
            X = s.joints(*start)
        seq = ([0] * 40 if not loop and start is None else []) + list(range(N)) * (1 if not loop else 6); rec = np.empty((N,) + X.shape); prev = None; cyc = 0; tb = lambda i: [t(i) for t in tubes]
        off = None
        if low is not None and low.max() > 0:                            # nguoi ha thap / quy: dang ru xuyen qua dui, nen lay dang ru DA go va cham lam dich, vai khong bi day bong len dan
            off = np.zeros((N,) + X.shape)
            for i in np.where(low > 0)[0]: s.oy = s.OJ @ Ys[i].T; g_ = s.length(s.goal(As[i], Ys[i], None)); off[i] = (s.collide(g_.copy(), Ys[i], As[i], tb(i), None, floor, mg, 14)[0] - g_) * low[i]
            kf = np.exp(-.5 * (np.arange(-5, 6) / 2.) ** 2); kf /= kf.sum(); off = np.array([sum(g * off[i + k - 5 if 0 <= i + k - 5 < N else i] for k, g in enumerate(kf)) for i in range(N)])
        for n, i in enumerate(seq):
            vw = np.array([0, vel[i], 0.]); pre = not loop and start is None and n < 40; A, Y = As[i], Ys[i]; G = s.goal(A, Y, None) + (off[i] if off is not None else 0); T = tb(i); sw = swords[i] if swords is not None else None; R0 = X[:, 0].copy(); R1 = s.root(A)
            for q in range(sub):
                Xo = X.copy(); X[:, 0] = R0 + (R1 - R0) * (q + 1) / sub; w = s.om[None, :, None]; acc = w * w * (G[:, 1:] - X[:, 1:]) - 2 * s.z * w * Vl[:, 1:] + s.drag[None, :, None] * (vw - Vl[:, 1:]) + (0 if fall is None or fall[i] <= 0 else (s.OJ @ Y.T)[:, 1:] * (s.puff * fall[i] * np.linspace(.4, 1.6, s.m))[None, :, None]); Vl[:, 1:] += acc * h; X[:, 1:] += Vl[:, 1:] * h; X = G + s.smooth(X - G, .12); X[:, 0] = R0 + (R1 - R0) * (q + 1) / sub; X = s.lateral(X); X = s.length(X)
                if floor: X[:, 1:, 2] = np.maximum(X[:, 1:, 2], .006); X = s.length(X)
                if q == sub - 1: X, _ = s.collide(X, Y, A, T, sw, floor, mg, itc)
                Vl = np.clip((X - Xo) / h, -9, 9)
                if floor: c = X[:, :, 2] < .02; Vl[c] = Vl[c] * .75 + vw * .25
            if not pre: rec[i] = X
            if loop and i == N - 1:
                cyc += 1; e = np.abs(rec - prev).max() if prev is not None else 9; prev = rec.copy()
                if e < .004 and cyc > 2: break
        s.cyc = cyc
        sg = 3.0 if loop and still else 1.1; hw = int(3 * sg); kn = np.exp(-.5 * (np.arange(-hw, hw + 1) / sg) ** 2); kn /= kn.sum(); ix = lambda i: i % N if loop else min(N - 1, max(0, i))   # clip dung yen loc rong hon
        sm = np.array([sum(g * rec[ix(i + k - hw)] for k, g in enumerate(kn)) for i in range(N)])
        if not loop:                                                     # keo hai dau ve dang vai cua clip ke, TRUOC buoc va cham
            for ref, idx, n_ in ((start, range(N), 7), (end, range(N - 1, -1, -1), 10)):
                if ref is not None: d0 = s.joints(*ref) - sm[idx[0]]; [sm.__setitem__(i, sm[i] + d0 * (1 - float(ss(0, 1, k / n_)))) for k, i in enumerate(idx) if k < n_]
        out = np.empty_like(sm); dm = []
        for i in range(N): s.oy = s.OJ @ Ys[i].T; sm[i][:, 0] = s.root(As[i]); X = s.length(sm[i].copy()); out[i], d = s.collide(X, Ys[i], As[i], tb(i), swords[i] if swords is not None else None, floor, mg * .7, 14); dm.append(d)
        dl = out - np.array([s.length(sm[i].copy()) for i in range(N)]); o2 = np.empty_like(out)     # rai phan day ra khung ke ben cho khoi giat
        for i in range(N):
            av = sum(g * dl[ix(i + k - hw)] for k, g in enumerate(kn)); X = s.length(sm[i] + av); o2[i], dm[i] = s.collide(X, Ys[i], As[i], tb(i), swords[i] if swords is not None else None, floor, mg * .8, 12)
        if (loop and still) or s.ch[0].startswith('cape'):            # clip dung yen va khan: loc lan cuoi, khong day nua (lech con lai chi vai mm)
            fl = np.array([sum(g * o2[ix(i + k - hw)] for k, g in enumerate(kn)) for i in range(N)])
            for i in range(N): s.oy = s.OJ @ Ys[i].T; fl[i][:, 0] = s.root(As[i]); fl[i] = s.length(fl[i])
            o2 = fl
        if legf is not None and not still:                              # chan dap lam vay khung: loc them 2 luot, moi luot day lai nhe va rai phan day
            k3 = np.array([.06, .24, .40, .24, .06])
            for rd in range(12):                                         # tu luot 3: chi loc quanh khung con giat (gia toc > 8 cm/khung^2)
                wt = np.ones(N)
                if rd > 1:
                    a = np.array([np.linalg.norm(o2[ix(i + 1)] - 2 * o2[i] + o2[ix(i - 1)], axis=2).max() for i in range(N)]); a = a if loop else np.r_[0, a[1:-1], 0]
                    if a.max() < .08: break
                    wt = ss(.045, .08, a); wt = np.array([max(wt[ix(i + k)] * (1 - abs(k) / 5) for k in range(-4, 5)) for i in range(N)])
                fl = np.array([sum(g * o2[ix(i + k - 2)] for k, g in enumerate(k3)) for i in range(N)]); fl = o2 + (fl - o2) * wt[:, None, None, None]
                if not loop: fl[0], fl[-1] = o2[0], o2[-1]
                q = np.empty_like(fl)
                for i in range(N): s.oy = s.OJ @ Ys[i].T; fl[i][:, 0] = s.root(As[i]); fl[i] = s.length(fl[i]); q[i], _ = s.collide(fl[i].copy(), Ys[i], As[i], tb(i), swords[i] if swords is not None else None, floor, mg * .5, 8)
                dl = q - fl
                for i in range(N): s.oy = s.OJ @ Ys[i].T; o2[i] = s.length(fl[i] + (sum(g * dl[ix(i + k - 2)] for k, g in enumerate((.35, .75, 1., .75, .35))) / 1.6 if wt[i] > 0 else 0))
        if pin is not None:                                              # noi don: khung K phai dung dang vai clip truoc; phan lech giua no va mo phong tat dan theo he the gioi, vai di sau than
            K, ref, n_ = pin; d0 = s.joints(*ref) - o2[K]; print('  %-8s lech tai cho noi cm %.1f, tat dan %d khung' % (log, np.linalg.norm(d0, axis=2).max() * 100, n_)); f0 = o2.copy()
            for i in range(K, min(N, K + n_)):
                w = 1 - float(ss(0, 1, (i - K) / n_)); s.oy = s.OJ @ Ys[i].T; x = o2[i] + d0 * w; x[:, 0] = s.root(As[i]); f0[i] = s.length(x)
            q = f0.copy()
            for i in range(K + 1, min(N, K + n_)): s.oy = s.OJ @ Ys[i].T; q[i], _ = s.collide(f0[i].copy(), Ys[i], As[i], tb(i), None, floor, mg * .5, 8)
            dl = q - f0
            for i in range(K + 1, min(N, K + n_)): s.oy = s.OJ @ Ys[i].T; o2[i] = s.length(f0[i] + sum(g * dl[min(N - 1, i + k - 2)] for k, g in enumerate((.1, .25, .3, .25, .1))))
            o2[K] = f0[K]
        if legf is not None:                                             # go cat nhau, rai phan day ra cac khung ke (dinh giu nguyen) roi go lan cuoi
            kn2 = np.exp(-.5 * (np.arange(-4, 5) / 1.8) ** 2)
            for rd in range(4):
                U = [s.uncross(o2[i], Ys[i], As[i], legf(i), .003, 10) for i in range(N)]; dl = np.array([u[0] for u in U]) - o2; c0 = sum(u[1] > 0 for u in U)
                print('  go cat vong', rd, 'khung con cat', c0, 'day max mm %.1f' % (np.linalg.norm(dl, axis=3).max() * 1000))
                if not c0: break
                av = np.zeros_like(dl); mxn = np.zeros(dl.shape[:3])
                for k, g in enumerate(kn2):
                    for i in range(N):
                        j = i + k - 4
                        if not loop and not 0 <= j < N: continue
                        q = dl[j % N] * g; l = np.linalg.norm(q, axis=2); b = l > mxn[i]; mxn[i][b] = l[b]; av[i][b] = q[b]
                for i in range(N): s.oy = s.OJ @ Ys[i].T; o2[i] = s.length(o2[i] + av[i])
            for i in range(N):                                           # lan cuoi: go duoc ma phai day ca mang vai trong dung 1 khung thi thoi, giat kho chiu hon vai mat cat
                u, _ = s.uncross(o2[i], Ys[i], As[i], legf(i), .0015, 16)
                if np.linalg.norm(u - o2[i], axis=2).max() < .05: o2[i] = u
        s.deep = float(max(dm)); s.X = o2; print('  %-8s vong %d, lun con lai toi da %.1f mm' % (log, cyc, s.deep * 1000)); return o2
    def apply(s, X, Y, D, P):
        R = s.rot(X, Y)
        for c in range(len(s.b)):
            for k in range(s.m): D[s.b[c, k]] = R[c, k]; P[s.b[c, k]] = X[c, k]
def axis_twist(D, ax):                                                  # phan xoan cua D quanh ax (toa do nghi)
    q = Matrix(D).to_quaternion(); v = V((q.x, q.y, q.z)).dot(V(ax)); return np.array(Quaternion((q.w, *(V(ax) * v))).normalized().to_matrix()) if abs(q.w) + abs(v) > 1e-6 else np.eye(3)
def helpers(rig, D, P):                                                 # xoan + giap vai, chay truoc vat ly
    BI, H, par = rig.BI, rig.H, rig.par
    for f in range(len(D)):
        d, p = D[f], P[f]
        def put(n, R): i = BI[n]; j = par[i]; d[i] = R; p[i] = p[j] + d[j] @ (H[i] - H[j])
        for s in ('_l', '_r'):
            for b, t, c in (('upperarm', 'upperarm_twist_01', 'lowerarm'), ('thigh', 'thigh_twist_01', 'calf')):
                i = BI[b + s]; j = par[i]; ax = nrm(H[BI[c + s]] - H[i]); loc = d[j].T @ d[i]; tw = axis_twist(loc, ax); put(t + s, d[i] @ tw.T)
            for h_, up, lo in (('lowerarm_half', 'upperarm' + s, 'lowerarm' + s), ('calf_half', 'thigh' + s, 'calf' + s), ('thigh_half', 'pelvis', 'thigh_twist_01' + s)): put(h_ + s, d[BI[up]] @ slerp(np.eye(3), d[BI[up]].T @ d[BI[lo]], .5))
            i, h = BI['lowerarm' + s], BI['hand' + s]; ax = nrm(H[h] - H[i]); tw = axis_twist(d[i].T @ d[h], ax); put('lowerarm_twist_01' + s, d[i] @ tw)
        c, u = BI['clavicle_r'], BI['upperarm_r']; put('pauldron_r', d[c] @ slerp(np.eye(3), d[c].T @ d[u], .38))
def ground_speed(rig, P):                                               # toc do san troi ra sau suy tu chan tru (clip tai cho)
    v = []
    for s in ('_l', '_r'):
        q = P[:, rig.BI['ball' + s]]; z = q[:, 2]; k = (z[:-1] < z.min() + .012) & (z[1:] < z.min() + .012); v += list((np.diff(q[:, 1]) / DT)[k])
    v = float(np.median(v)) if len(v) > 3 else 0.; return v if v > .4 else 0.
def simulate(rig, D, P, loop, speed=None, verbose=True, start=None, end=None, pin=None):
    """D, P cua 74 xuong goc (xuong khac bi ghi de). loop: khung cuoi trung khung dau. Tra ve D, P moi va thong ke."""
    D, P = D.copy(), P.copy(); N = len(D) - 1 if loop else len(D); D, P = D[:N], P[:N]; helpers(rig, D, P); vel = np.broadcast_to(ground_speed(rig, P) if speed is None else np.asarray(speed, float), (N,)) if np.ndim(speed) == 0 else np.asarray(speed, float)[:N]; BI = rig.BI; pel = BI['pelvis']; Y = np.array([yaw_of(D[i, pel]) for i in range(N)]); As = np.array([rig.fk(D[i], P[i]) for i in range(N)]); st = {'toc_do_m_s': [round(float(vel[0]), 2), round(float(vel[-1]), 2)]}
    if verbose: print('MO PHONG', N, 'khung, lap', loop, 'gio/san %.2f..%.2f m/s' % (vel[0], vel[-1]))
    zt = np.array([0, 0, 1.]); swb = BI['Sword_R']; sw = np.array([[A[swb][:, :3] @ (rig.H[swb] + rig.R[swb][:, 2] * t) + A[swb][:, 3] for t in (.02, 1.274)] for A in As])
    cache = {}
    def lazy(k, mk):                                                     # BVH theo khung, dung lai giua cac vong
        def f(i):
            if (k, i) not in cache: import copy; t = copy.copy(mk); cache[k, i] = t.at(As[i])
            return cache[k, i]
        f.mk = mk; return f
    legs = leg_tubes(rig); LT = [lazy('leg%d' % j, t) for j, t in enumerate(legs)]
    sk = Cloth(rig, SKIRT, 5, ['dress', 'armor_dress'], (9, 6.5, 5.5, 5, 5), .55, (.6, 1.8, 2.6, 3, 3), (.75, .30, .1, 0, 0), (.62, 1.22), 'pelvis'); sk.mesh_init(['dress', 'armor_dress']); LM = rig.sub(BOOT + FOOT); lc = {}
    def legf(i):
        if i not in lc: q = rig.skin(As0[i], LM[0]); lc[i] = (q, LM[1], BVHTree.FromPolygons(q.tolist(), LM[1]))
        return lc[i]
    # pha bay: hai ban chan deu roi san -> khi roi, khong khi don duoi vai day ra ngoai (phong), ti le voi toc do roi
    ft = [BI[n + s_] for n in ('foot', 'ball') for s_ in ('_l', '_r')]; hf = np.min([P[:, b, 2] - rig.H[b, 2] for b in ft], 0); vz = np.gradient(P[:, pel, 2]) / DT; fall = ss(.02, .06, hf) * np.maximum(0, -vz); low = ss(.15, .32, rig.H[pel, 2] - P[:, pel, 2] + np.minimum(hf, .3)); st['ha_hong_max_cm'] = round(float((rig.H[pel, 2] - P[:, pel, 2] + np.minimum(hf, .3)).max()) * 100); st['roi_max_m_s'] = round(float(fall.max()), 2)
    def lt(f):
        def g(i): t = f(i); t.up = low.max() > 0 and len(t.ax) == 3; return t
        return g
    LT = [lt(f) for f in LT]
    As0 = As.copy(); X = sk.run(As, Y, loop, vel, LT, sw, log='vay', start=start, end=end, legf=legf, fall=fall, low=low, pin=pin); st['vay_mm'] = round(sk.deep * 1000, 1)
    for i in range(N): sk.apply(X[i], Y[i], D[i], P[i]); As[i] = rig.fk(D[i], P[i])
    Zc = rig.co[:, 2]; Xc = rig.co[:, 0]; ar = [(pel, np.array([0, .02, .02])), (pel, np.array([0, .02, .6])), (pel, np.array([0, .015, 1.05]))]
    class Up(Tube):                                                      # truc dung tu hong xuong san (vay ngoai, cho khan va xich)
        def at(s, A): q = s.rig.skin(A, s.ids); s.lo, s.hi = q.min(0), q.max(0); s.t = BVHTree.FromPolygons(q.tolist(), s.F); h = A[pel][:, :3] @ np.array([0, .015, 1.10]) + A[pel][:, 3]; s.ax = np.array([[h[0], h[1], .0], h]); return s
    torso = torso_tube(rig)
    outer = Up(rig, ['dress', 'armor_dress', 'armor_dragon'], [], .75); TT, UT = lazy('torso', torso), lazy('outer', outer)
    cp = Cloth(rig, CAPE, 5, ['khan'], (6, 4.8, 4.2, 4, 4), .5, (.9, 2, 2.8, 3.2, 3.2), (.35, .1, 0, 0, 0), (.6, 1.25), 'clavicle_r'); X = cp.run(As, Y, loop, vel, [UT, TT], sw, log='khan', start=start, end=end, fall=fall, pin=pin)
    cp.mesh_init(['khan']); lc.clear()                                   # khan chi va cham voi vay va than; chan da hat ra sau thi co the xuyen khan: dem that, co cat moi chay lai voi ong chan
    def ncut(X): return [len(BVHTree.FromPolygons(cp.mpts(X[i], Y[i], As[i]).tolist(), cp.mF).overlap(legf(i)[2])) for i in range(N)]
    c_ = ncut(X)
    if sum(c_):
        print('  khan cat chan', {i: c for i, c in enumerate(c_) if c}, '-> chay lai voi ong chan'); X2 = cp.run(As, Y, loop, vel, [UT, TT] + LT, sw, log='khan2', start=start, end=end, fall=fall, legf=legf, pin=pin); c2 = ncut(X2); print('  khan sau khi chay lai', {i: c for i, c in enumerate(c2) if c})
        if sum(c2) < sum(c_): X = X2
        else: c2 = c_
        st['khan_cat_chan'] = [max(c_), max(c2)]
    st['khan_mm'] = round(cp.deep * 1000, 1)
    for i in range(N): cp.apply(X[i], Y[i], D[i], P[i]); As[i] = rig.fk(D[i], P[i])
    cache.clear()
    ropes(rig, D, P, As, Y, loop, vel, TT, UT, st, start, end)
    if loop: D, P = np.concatenate([D, D[:1]]), np.concatenate([P, P[:1]])
    return D, P, st
def period(run, N, loop, x0):                                           # chay hat nho: vong lap toi on dinh
    rec = np.empty((N,) + x0.shape); seq = list(range(N)) * 5 if loop else [0] * 30 + list(range(N)); st = {'x': x0.copy(), 'v': np.zeros_like(x0)}
    for n, i in enumerate(seq): rec[i] = run(i, st)
    g = np.array([.25, .5, .25]); return np.array([sum(g[k + 1] * rec[(i + k) % N if loop else min(N - 1, max(0, i + k))] for k in (-1, 0, 1)) for i in range(N)])
def torso_tube(rig):
    Zc = rig.co[:, 2]; Xc = rig.co[:, 0]; return Tube(rig, ['body_low1', 'giap_body', 'armor_dress'], [(rig.BI['pelvis'], np.array([0, .02, .98])), (rig.BI['pelvis'], np.array([0, .01, 1.12])), (rig.BI['spine_01'], np.array([0, 0, 1.235])), (rig.BI['spine_02'], np.array([0, 0, 1.36])), (rig.BI['chest'], np.array([0, .02, 1.60]))], .36, (Zc > .93) & (Zc < 1.68) & (np.abs(Xc) < .17))
def copy_at(rig, TT):                                                   # ong than o tu the nghi
    import copy; return copy.copy(TT.mk).at(rig.fk(np.tile(np.eye(3), (len(rig.BN), 1, 1)), rig.H))
def ropes(rig, D, P, As, Y, loop, vel, TT, UT, st, start=None, end=None):
    BI, H, T = rig.BI, rig.H, rig.T; N = len(As); wind = [np.array([0, v, 0.]) for v in vel]; ch = BI['chest']; pel = BI['pelvis']; tf = lambda A, b, p: A[b][:, :3] @ p + A[b][:, 3]
    # --- vong xich lung: 11 hat, hai dau ghim vao nguc, tua vao lung
    Lb = [BI['chain_back_l_0%d' % (k + 1)] for k in range(5)]; Rb = [BI['chain_back_r_0%d' % (k + 1)] for k in range(5)]; J = np.array([H[b] for b in Lb] + [T[Lb[-1]]] + [H[b] for b in Rb[::-1]]); L0 = np.linalg.norm(np.diff(J, axis=0), axis=1); g = 5; frac = ss(1.30, 1.10, J[:, 2]) if False else 1 - ss(1.12, 1.40, J[:, 2]); om = 7.0
    rest = copy_at(rig, TT); gm = np.clip(tube_gap(rest, J)[0], .004, .05); gm = np.clip(gm, .012, .022)            # khoang ho toi da moi hat = dung nhu luc nghi va <= 22 mm: xich khong bao gio roi lung
    def goal(i): a = np.array([tf(As[i], ch, p) for p in J]); m = J[[0, -1]].mean(0); am = tf(As[i], ch, m); Rh = slerp(As[i][ch][:, :3], yaw_of(As[i][ch][:, :3]), .85); b = am + (J - m) @ Rh.T; return a * (1 - frac[:, None]) + b * frac[:, None]
    # diem giua cac dot: can duoi khoang ho lay tu mat xich that gan do luc nghi, de doan giua khong chim vao lung / mong
    Bm = np.array([[(1 - t) * (q == k) + t * (q == k + 1) for q in range(11)] for k in range(10) for t in (0, .25, .5, .75)]); mc = rig.co[rig.ids(['chains_4_low'])][::5]; mg_ = tube_gap(rest, mc)[0]; q0 = Bm @ J; pg = tube_gap(rest, q0)[0]
    slk = np.array([max(0., min(.03, float(mg_[np.linalg.norm(mc - p, axis=1) < .035].min(initial=.03)) - .002)) for p in q0]); blo = np.where(pg < 1, pg - slk, -9); a2_ = (Bm ** 2).sum(1)
    def ho(x, T_, n=3):                                                  # day xich ra khoi than theo diem giua
        for _ in range(n):
            g, u = tube_gap(T_, Bm @ x); e = np.where(g > 8, 0, np.maximum(0, blo - g)); 
            if e.max() < 3e-4: break
            w = Bm * e[:, None]; dx = np.einsum('nj,ni->ji', w / a2_[:, None], u * e[:, None]) / np.maximum(w.sum(0), 1e-9)[:, None]; dx[0] = dx[-1] = 0; x = x + dx
        return x
    bend = np.array([float(ss(30, 60, math.degrees(Matrix(As[i][pel][:, :3].T @ As[i][ch][:, :3]).to_quaternion().angle))) for i in range(N)])      # lung gap manh: cho day xich ha theo that lung
    def back(i, s):
        x, v = s['x'], s['v']; G = goal(i); T_ = TT(i)
        for q in range(3):
            xo = x.copy(); v += (om * om * (G - x) - 2 * .85 * om * v + .10 * (wind[i] - v)) * DT / 3; x = x + v * DT / 3
            for _ in range(8):
                x[0], x[-1] = G[0], G[-1]; d = np.diff(x, axis=0); L = np.linalg.norm(d, axis=1); c = d * ((L - L0) / np.maximum(L, 1e-6) * .5)[:, None]; x[:-1] += c; x[1:] -= c
            for _ in range(3):
                g, u = tube_gap(T_, x); e = np.where(g > 8, 0, np.where(g < .004, g - .004, np.maximum(0, g - gm))); x = x - u * e[:, None]; x[0], x[-1] = G[0], G[-1]; d = np.diff(x, axis=0); L = np.linalg.norm(d, axis=1); c = d * ((L - L0) / np.maximum(L, 1e-6) * .5)[:, None]; x[:-1] += c; x[1:] -= c
            g, u = tube_gap(T_, x); e = np.where(g > 8, 0, np.where(g < .004, g - .004, np.maximum(0, g - gm))); x = ho(x - u * e[:, None], T_)
            e = x - G; m = np.linalg.norm(e, axis=1); x = G + e * np.minimum(1, (.012 + (.043 + .03 * bend[i]) * frac) / np.maximum(m, 1e-6))[:, None]      # khi roi xich khong duoc don cuc len gay
            C = As[i][ch]; lc = (x - C[:, 3]) @ C[:, :3]; lc[:, 1] = np.maximum(lc[:, 1], J[:, 1] - .012 * (1 + frac) - .04 * bend[i] * frac); lc[:, 0] = np.clip(lc[:, 0], J[:, 0] - .06, J[:, 0] + .06); x = lc @ C[:, :3].T + C[:, 3]      # theo he nguc: luon o phia lung, khong truot qua vai
            x[0], x[-1] = G[0], G[-1]; v = np.clip((x - xo) / (DT / 3), -6, 6)
        s['x'], s['v'] = x, v; return x
    X = period(back, N, loop, goal(0)); still = loop and float(np.max(vel)) == 0
    loc = lambda X: np.array([(X[i] - As[i][ch][:, 3]) @ As[i][ch][:, :3] for i in range(N)]); glo = lambda X: np.array([X[i] @ As[i][ch][:, :3].T + As[i][ch][:, 3] for i in range(N)])      # loc theo he nguc de xich khong rung
    def rop(D_, P_): x = np.array([P_[b] for b in Lb] + [P_[Lb[-1]] + D_[Lb[-1]] @ (T[Lb[-1]] - H[Lb[-1]])] + [P_[b] for b in Rb[::-1]]); c = BI['chest']; return (x - P_[c]) @ D_[c] + H[c]
    if not loop:                                                         # keo hai dau ve dang xich cua clip ke TRUOC khi nhac khoi than
        xl = loc(X)
        for ref, idx in ((start, range(N)), (end, range(N - 1, -1, -1))):
            if ref is not None:
                d0 = rop(*ref) - xl[idx[0]]
                for k, i in enumerate(idx):
                    if k < 9: xl[i] = xl[i] + d0 * (1 - float(ss(0, 1, k / 9)))
        X = glo(xl)
    sg = 4. if still else 1.; hw = int(3 * sg); kn = np.exp(-.5 * (np.arange(-hw, hw + 1) / sg) ** 2); kn /= kn.sum()
    for rd in range(3):
        xl = loc(np.array([ho(x, TT(i), 6) for i, x in enumerate(X)])); X = glo(np.array([sum(g * xl[(i + k - hw) % N if loop else min(N - 1, max(0, i + k - hw))] for k, g in enumerate(kn)) for i in range(N)]))
        X[:, 0] = [tf(As[i], ch, J[0]) for i in range(N)]; X[:, -1] = [tf(As[i], ch, J[-1]) for i in range(N)]
    if not still: X = np.array([ho(x, TT(i), 5) for i, x in enumerate(X)])
    for i in range(N):
        for bs, x in ((Lb, X[i][:6]), (Rb, X[i][::-1][:6])):
            Rf = As[i][ch][:, :3]
            for k, b in enumerate(bs):
                d0 = (H[bs[k + 1]] if k < 4 else T[b]) - H[b]; h0 = np.array([0, 1., 0]); R = fr3(x[k + 1] - x[k], Rf @ h0) @ fr3(d0, h0).T; D[i, b] = R; P[i, b] = x[k] if k == 0 else P[i, bs[k - 1]] + D[i, bs[k - 1]] @ (H[b] - H[bs[k - 1]])
    # --- con lac mot dot: (xuong, tan so, can, khung bam 0=roi thang 1=theo cha, gio, chan ngoai, gioi han do)
    yp = [yaw_of(As[i][pel][:, :3]) for i in range(N)]; yc = [yaw_of(As[i][ch][:, :3]) for i in range(N)]
    def pend(b, om, z, mix, dr, tube, lim, mg=.004, ref=None, gmax=None, mesh=None):       # ref: khung yaw; gioi han lim do tinh so voi PHUONG RU trong khung do; gmax: ho toi da so voi mat than
        i_ = BI[b]; p = rig.par[i_]; d0 = T[i_] - H[i_]; L = np.linalg.norm(d0)
        if mesh:                                                         # mat xich that cua con lac: khong mat nao duoc chim vao than / giap
            mi = rig.ids([mesh]); mi = mi[((rig.wi[mi] == i_) * rig.wv[mi]).sum(1) > .15][::6]; mw = ((rig.wi[mi] == i_) * rig.wv[mi]).sum(1); mr = rig.co[mi] - H[i_]; mo = rig.wv[mi] * (rig.wi[mi] != i_); mq0 = tube_gap(rest, rig.co[mi])[0]; mlo = np.minimum(.003, mq0 - .001)
            A_ = lambda i: As[i][rig.wi[mi]]; mfix = [np.einsum('nk,nkij,nj->ni', mo, A_(i)[..., :3], rig.co[mi]) + np.einsum('nk,nki->ni', mo, A_(i)[..., 3]) for i in range(N)]
            def lift(i, o, Dp, e):                                       # e = huong don vi; tra ve huong da nhac cho het chim
                for _ in range(6):
                    q = np.array(V(nrm(Dp @ d0)).rotation_difference(V(e)).to_matrix()) @ Dp; x = mfix[i] + mw[:, None] * (o + mr @ q.T); g, u = tube_gap(tube(i), x); dp = np.where(g > 8, 0, mlo - g); k = int(np.argmax(dp))
                    if dp[k] < 3e-4: break
                    lv = max(.05, float((mr[k] @ q.T) @ e)) * mw[k]; e = nrm(e * L + u[k] * dp[k] * L / lv * .9)
                return e
        def f(i, s):
            Dp = D[i, p]; o = P[i, p] + Dp @ (H[i_] - H[p]); Yr = ref[i] if ref else yaw_of(Dp); G = slerp(Yr, As[i][pel if ref is yp else ch][:, :3] if ref else Dp, mix) @ d0; x, v = s['x'], s['v']
            for q in range(3):
                xo = x.copy(); v += (om * om * (o + G - x) - 2 * z * om * v + dr * (wind[i] - v)) * DT / 3; x = x + v * DT / 3; e = x - o; x = o + e / np.linalg.norm(e) * L
                if q == 2:
                    if tube is not None: dep, u = tube(i).push(x[None], mg); x = x + u[0] * dep[0]
                    
                    if gmax is not None:
                        g, u = tube_gap(tube(i), x[None])
                        if gmax < g[0] < 8: x = x - u[0] * (g[0] - gmax)
                    e = nrm(x - o); r = nrm((Yr if ref else Dp) @ d0); c = float(np.clip(e @ r, -1, 1)); a = math.degrees(math.acos(c))
                    if a > lim: e = nrm(r * math.cos(math.radians(lim)) + nrm(e - r * c) * math.sin(math.radians(lim)))
                    x = o + e * L
                    if mesh: x = o + lift(i, o, Dp, e) * L
                v = np.clip((x - xo) / (DT / 3), -6, 6)
            s['x'], s['v'] = x, v; return x - o
        G0 = P[0, p] + D[0, p] @ (H[i_] - H[p]) + D[0, p] @ d0; E = period(f, N, loop, G0)
        if mesh: E = np.array([lift(i, P[i, p] + D[i, p] @ (H[i_] - H[p]), D[i, p], nrm(E[i])) for i in range(N)])
        for i in range(N): Dp = D[i, p]; q = V(nrm(Dp @ d0)).rotation_difference(V(nrm(E[i]))); D[i, i_] = np.array(q.to_matrix()) @ Dp; P[i, i_] = P[i, p] + Dp @ (H[i_] - H[p])
    gt = lambda n: float(np.clip(tube_gap(rest, rig.T[BI[n]][None])[0][0], .004, .018))
    pend('chain_back_m_01', 9, .9, .9, .05, TT, 6, gmax=gt('chain_back_m_01'), mesh='chains_5_low'); pend('chain_cross_01', 9, .7, .25, .15, UT, 25, ref=yc)
    for b in ('chain_front_c_01', 'chain_front_l_01', 'chain_front_r_01', 'chain_front_r2_01'): pend(b, 10, .7, .35, .2, UT, 30, ref=yp)
    for k in (1, 2, 3): pend('chain_side_l_0%d' % k, 9 - k, .8, .3, .2, UT, (24, 30, 35)[k - 1], ref=yp)
    for b in ('star_c_01', 'star_l_01', 'star_r_01'): pend(b, 13, .6, .2, .2, UT, 35, ref=yp)
    for b in ('hair_lock_l', 'hair_lock_r'):
        if b in BI: pend(b, 9, .4, .55, .9, None, 32)
    if 'hair_bun' in BI: pend('hair_bun', 26, .5, 1, 0, None, 5)
# ================= lon toc hai ben mat: va cham voi co, co ao, vai giap, xich =================
HAIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../blender/Knight_Hair.blend'); HAIR_SHIFT = np.array((-5.4277e-05, .306203, -.0027221))
def hair_points():                                                        # {xuong: (diem m, trong so)}: dinh + tam mat cua lon toc, toa do khung rig
    with bpy.data.libraries.load(HAIR) as (f, t): t.objects = ['hair_mesh']
    o = t.objects[0]; me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) + HAIR_SHIFT; r = {}
    for b in ('hair_lock_l', 'hair_lock_r'):
        g = o.vertex_groups[b].index; w = np.array([sum(x.weight for x in v.groups if x.group == g) for v in me.vertices]); F = [list(q.vertices) for q in me.polygons if max(w[i] for i in q.vertices) > .02]; I = [[i] for i in np.where(w > .02)[0]] + F; r[b] = np.array([co[i].mean(0) for i in I]), np.array([w[i].mean() for i in I])
    bpy.data.objects.remove(o); return r
def hair(rig, D, P, loop, pin0=False, pin1=False, st=None):
    """Chay SAU CUNG (sau khi noi clip). Moi khung lap truong do lun quanh lon toc trong he head, roi tim duong goc quay (ra ngoai, ra truoc) gan dao dong goc nhat ma khong lun, tron theo thoi gian."""
    BI, H, T = rig.BI, rig.H, rig.T; N = len(D) - 1 if loop else len(D); hd = BI['head']; pts = hair_points(); hs = .004; co = rig.co; dom = rig.wi[np.arange(len(co)), rig.wv.argmax(1)]; isH = dom == hd; near = (co[:, 2] > 1.42) & (co[:, 2] < 1.88) & (np.abs(co[:, 0]) < .30)
    grp = [(['vong_co.001', 'body_low1'], near & ~isH & (np.abs(co[:, 0]) < .10) & (co[:, 2] > 1.60)), (['giap_ba_vai', 'giap_body', 'giap_xich', 'body_low1', 'giap_canh_chim_01', 'giap_canh_chim_03'], near & ~isH), (['chains_4_low', 'chains_5_low', 'chains_6_low'], near)]; grp = [(rig.sub(n, vf)) for n, vf in grp]; face = rig.sub(['body_low1'], near & isH)
    ax0 = [(BI['chest'], np.array([0, .02, 1.50])), (BI['neck'], H[BI['neck']]), (hd, H[hd]), (hd, H[hd] + [0, -.01, .12])]
    def depth(A, q, fc=False):                                            # q diem the gioi -> do lun = min(sau theo phuong ngang tu truc co, sau theo phuong dung)
        ax = np.array([A[b][:, :3] @ p + A[b][:, 3] for b, p in ax0]); a, b = ax[:-1], ax[1:]; d = b - a; t = np.clip(np.einsum('nsi,si->ns', q[:, None] - a[None], d) / (d * d).sum(1), 0, 1); c = a[None] + t[..., None] * d[None]; r = np.linalg.norm(q[:, None] - c, axis=2); k = r.argmin(1); n = np.arange(len(q)); r = r[n, k]; u = (q - c[n, k]) / np.maximum(r, 1e-6)[:, None]; out = np.zeros(len(q)); dn = V((0, 0, -1)); LV, LR = .10, .12
        for gi, (ids, F) in enumerate(grp if not fc else [face]):         # nhom 0 (co ao, co) la ong HO miong: chi do ngang
            x = rig.skin(A, ids); t_ = BVHTree.FromPolygons(x.tolist(), F); lo, hi = x.min(0), x.max(0)
            for i in np.where((q[:, 2] < hi[2]) & (q[:, 2] > lo[2] - .01) & (np.abs(q - (lo + hi) / 2) < (hi - lo) / 2 + .01).all(1))[0]:
                dv = LV
                if gi:
                    h = t_.ray_cast(V(q[i]) - dn * LV, dn, LV)
                    if h[0] is None: continue
                    dv = LV - h[3]
                h = t_.ray_cast(V(q[i] + u[i] * LR), V(-u[i]), LR)
                if h[0] is not None: out[i] = max(out[i], min(dv, LR - h[3]))
        return out
    A0 = rig.fk(np.tile(np.eye(3), (len(rig.BN), 1, 1)), H); As = [rig.fk(D[i], P[i]) for i in range(N)]; still = loop and N > 100; kf = list(range(0, N, 3)) if still else list(range(N)); info = {}
    for b in ('hair_lock_l', 'hair_lock_r'):
        i_ = BI[b]; C, w = pts[b]; sg = 1 if b.endswith('_l') else -1; d0 = nrm(T[i_] - H[i_]); uo = np.array([sg, 0, 0.]); uo = nrm(uo - d0 * (uo @ d0)); uf = np.array([0, -1., 0]); uf = nrm(uf - d0 * (uf @ d0) - uo * (uf @ uo))
        def R_of(a, f): m = math.hypot(a, f); return np.eye(3) if m < 1e-9 else np.array(Matrix.Rotation(math.radians(m), 3, V(np.cross(d0, (uo * a + uf * f) / m))))
        def ang(R): e = nrm(R @ d0); m = math.degrees(math.acos(np.clip(e @ d0, -1, 1))); t = np.array([e @ uo, e @ uf]); return t / max(np.linalg.norm(t), 1e-9) * m
        ga, gf = np.arange(-25, 50.1, 2.5), np.arange(-40, 50.1, 2.5); Q = np.array([[C + w[:, None] * ((C - H[i_]) @ (R_of(a, f) - np.eye(3)).T) for f in gf] for a in ga])            # (a, f, n, 3) trong he head luc nghi
        lo = Q.min((0, 1, 2)) - hs; sh = np.ceil((Q.max((0, 1, 2)) + hs - lo) / hs).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[k] + hs * np.arange(sh[k]) for k in range(3)], indexing='ij'), -1).reshape(-1, 3); fx = (Q - lo) / hs; ix = fx.astype(int); fx = fx - ix; used = np.zeros(sh, bool); cor = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
        for c in cor: used[ix[..., 0] + c[0], ix[..., 1] + c[1], ix[..., 2] + c[2]] = True
        us = np.where(used.ravel())[0]; fw = [np.prod([fx[..., k] if c[k] else 1 - fx[..., k] for k in range(3)], 0) for c in cor]; fi = [np.ravel_multi_index((ix[..., 0] + c[0], ix[..., 1] + c[1], ix[..., 2] + c[2]), sh) for c in cor]
        vf = np.zeros(len(G)); vf[us] = depth(A0, G[us], True); smp = lambda v: sum(a * v[i] for a, i in zip(fw, fi)); base = depth(A0, C) + .0005; bf = depth(A0, C, True) + .001; Ef = np.maximum(0, smp(vf) - bf).max(2); E = []
        for i in kf: v = np.zeros(len(G)); A = As[i][hd]; v[us] = depth(As[i], G[us] @ A[:, :3].T + A[:, 3]); E.append(np.maximum(np.maximum(0, smp(v) - base).max(2), Ef))
        E = np.array(E) * 1000
        if still: k = np.arange(N) / 3; k0 = np.minimum(k.astype(int), len(kf) - 1); k1 = (k0 + 1) % len(kf); t = (k - k0)[:, None, None]; E = E[k0] * (1 - t) + E[k1] * t; E = np.max([np.roll(E, k, 0) for k in range(-12, 13)], 0)        # dung yen: ne truoc va giu lau, toc khong lay phay
        t0 = np.array([ang(D[i, hd].T @ D[i, i_]) for i in range(N)]); na, nf = len(ga), len(gf); S = np.stack(np.meshgrid(ga, gf, indexing='ij'), -1).reshape(-1, 2); Z = E.reshape(N, -1); un = lambda i: .02 * ((S - t0[i]) ** 2).sum(1) + 6 * np.minimum(Z[i], 30) ** 2 + .004 * (S ** 2).sum(1); tr = (4 if still else .12) * ((S[:, None] - S[None]) ** 2).sum(2)
        # duong tot nhat tren luoi goc (quy hoach dong); vong lap: chay ba vong lay vong giua
        seq = list(range(N)) * 3 if loop else list(range(N)); c = un(0) + (1e6 * ((S - t0[0]) ** 2).sum(1) if pin0 else 0); bk = []
        for i in seq[1:]: m = c[:, None] + tr; j = m.argmin(0); bk.append(j); c = m[j, np.arange(len(S))] + un(i)
        k = int(np.argmin(c + (1e6 * ((S - t0[-1]) ** 2).sum(1) if pin1 else 0))); pth = [k]
        for j in bk[::-1]: k = int(j[k]); pth.append(k)
        pth = np.array(pth[::-1]); x = S[pth[N:2 * N] if loop else pth].astype(float)
        def val(x):                                                      # noi suy song tuyen do lun va dao ham theo goc
            a = np.clip((x[:, 0] - ga[0]) / 2.5, 0, na - 1.001); f = np.clip((x[:, 1] - gf[0]) / 2.5, 0, nf - 1.001); ia, jf = a.astype(int), f.astype(int); a, f = a - ia, f - jf; n = np.arange(N); e00, e10, e01, e11 = E[n, ia, jf], E[n, ia + 1, jf], E[n, ia, jf + 1], E[n, ia + 1, jf + 1]
            return e00 * (1 - a) * (1 - f) + e10 * a * (1 - f) + e01 * (1 - a) * f + e11 * a * f, np.c_[(e10 - e00) * (1 - f) + (e11 - e01) * f, (e01 - e00) * (1 - a) + (e11 - e10) * a] / 2.5
        # tinh lien tuc: gan dao dong goc, gia toc nho, het lun
        I = np.eye(N); d2 = np.roll(I, 1, 0) + np.roll(I, -1, 0) - 2 * I; d1 = np.roll(I, -1, 0) - I
        if not loop: d2[0] = d2[-1] = 0; d1[-1] = 0
        K = .02 * I + (3 if still else .05) * d1.T @ d1 + (20 if still else .25) * d2.T @ d2; fr = np.ones(N, bool); fr[0] &= not pin0; fr[-1] &= not pin1; x[~fr] = t0[~fr]; mu = 2.; Ki = np.linalg.inv(K[np.ix_(fr, fr)] + mu * np.eye(fr.sum())); y = x.copy()
        for it in range(400):                                             # tach: x tron (giai tuyen tinh), y khong lun (day theo dao ham)
            r = (.02 * t0 + mu * y)[fr] - K[np.ix_(fr, ~fr)] @ x[~fr]; x[fr] = Ki @ r; y = x.copy()
            for _ in range(6): e, g = val(y); y = y - g * (np.maximum(0, e) / np.maximum((g * g).sum(1), .02) * .7)[:, None]
        if still: kn = np.exp(-.5 * (np.arange(-12, 13) / 5.) ** 2); kn /= kn.sum(); x = sum(g * np.roll(x, k - 12, 0) for k, g in enumerate(kn))
        e = val(x)[0]; info[b] = dict(lun_mm=round(float(e.max()), 1), khung=int(e.argmax()), lun_truoc_mm=round(float(val(t0)[0].max()), 1), goc_max=round(float(np.linalg.norm(x, axis=1).max()), 1), buoc_do=round(float(np.linalg.norm(np.diff(np.r_[x, x[:1]] if loop else x, axis=0), axis=1).max()), 1))
        for i in range(N): D[i, i_] = D[i, hd] @ R_of(*x[i]); P[i, i_] = P[i, hd] + D[i, hd] @ (H[i_] - H[hd])
        if loop: D[N, i_], P[N, i_] = D[0, i_], P[0, i_]
    if st is not None: st['toc'] = info
    return D, P
def basis(rig, D, P):                                                   # -> quat (F,nb,4), loc (F,nb,3) theo truc xuong
    F, nb = D.shape[:2]; q = np.empty((F, nb, 4)); l = np.zeros((F, nb, 3))
    for b in range(nb):
        p = rig.par[b]; Rr = rig.R[b]
        for f in range(F):
            Dp, Pp = (D[f, p], P[f, p]) if p >= 0 else (np.eye(3), np.zeros(3)); hp = rig.H[p] if p >= 0 else np.zeros(3); m = Rr.T @ Dp.T @ D[f, b] @ Rr; x = Matrix(m).to_quaternion()
            if f and x.dot(Quaternion(q[f - 1, b])) < 0: x.negate()
            q[f, b] = x[:]; l[f, b] = Rr.T @ (Dp.T @ (P[f, b] - Pp) - (rig.H[b] - hp))
    return q, l
def bake(rig, name, D, P, loop):                                        # ghi action; vi tri chi ghi khi lech that
    arm = rig.arm; q, l = basis(rig, D, P); a = bpy.data.actions.new(name); a.use_fake_user = True; arm.animation_data_create(); arm.animation_data.action = a; big = []
    for b, n in enumerate(rig.BN):
        pb = arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q[0, b]; pb.keyframe_insert('rotation_quaternion', frame=0, group=n); mv = np.abs(l[:, b]).max() > 2e-5 or n in ('root', 'pelvis', 'Sword_R')
        if np.abs(l[:, b]).max() > 2e-5 and n not in ('root', 'pelvis', 'Sword_R'): big.append((n, round(float(np.abs(l[:, b]).max() * 1000), 2)))
        if mv: pb.location = l[0, b]; pb.keyframe_insert('location', frame=0, group=n)
    F = len(D); fc = {(c.data_path, c.array_index): c for L in a.layers for s in L.strips for cb in s.channelbags for c in cb.fcurves}
    for (dp, ix), c in fc.items():
        n = dp.split('"')[1]; b = rig.BI[n]; y = (q if dp.endswith('quaternion') else l)[:, b, ix]; c.keyframe_points.clear(); c.keyframe_points.add(F); c.keyframe_points.foreach_set('co', np.c_[np.arange(F), y].ravel()); [setattr(k, 'interpolation', 'LINEAR') for k in c.keyframe_points]; c.update()
    a.use_frame_range = True; a.frame_start = 0; a.frame_end = F - 1; a.use_cyclic = bool(loop); return a, big
def export(rig, act, path):                                             # nhu hop dong: cm that, moi node scale 1
    arm, sc = rig.arm, bpy.context.scene; S = Matrix.Scale(100, 4); ad0 = arm.data; ad = ad0.copy(); o = arm.copy(); o.data = ad; sc.collection.objects.link(o); nm = arm.name; arm.name = nm + '_src'; o.name = nm; ad.transform(S); a = act.copy(); o.animation_data_create(); o.animation_data.action = a
    for L in a.layers:
        for s in L.strips:
            for cb in s.channelbags:
                for c in cb.fcurves:
                    if c.data_path.endswith('location'): y = np.empty(len(c.keyframe_points) * 2); c.keyframe_points.foreach_get('co', y); y[1::2] *= 100; c.keyframe_points.foreach_set('co', y); c.update()
    sl = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; sc.frame_start, sc.frame_end = 0, int(a.frame_end); sc.frame_set(0)
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, object_types={'ARMATURE'}, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_use_all_bones=True, bake_anim_force_startend_keying=True, bake_anim_step=1, bake_anim_simplify_factor=0, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, armature_nodetype='NULL')
    bpy.data.objects.remove(o); arm.name = nm; sc.unit_settings.scale_length = sl; bpy.data.actions.remove(a)
def join(rig, D, P, ref, f, head, n, nx=0):                                    # khop dang vai voi khung f cua clip ke: tron goc quay cuc bo cua xuong phu trong n khung dau / cuoi
    bn, Dr, Pr, _ = __import__('pickle').load(open(ref, 'rb')); assert bn == rig.BN; phy = [i for i, b in enumerate(rig.BN) if b.startswith(('skirt', 'cape', 'chain', 'star', 'hair'))]; lg = {i: rig.BN[i].startswith(('chain', 'star', 'hair')) and not rig.BN[i].startswith(('chain_back_l', 'chain_back_r')) for i in phy}; F = len(D); L = {}; e0 = {}
    for i in phy: p = rig.par[i]; L[i] = (Dr[f, p].T @ Dr[f, i], Dr[f, p].T @ (Pr[f, i] - Pr[f, p]))
    for k in range(min(n, F)):
        g = k if head else F - 1 - k; w_ = {True: 1 - float(ss(0, 1, k / n)), False: 1. if k == 0 else 0.}; d0, p0 = D[g].copy(), P[g].copy()
        for i in phy:                                                    # thu tu xuong: cha truoc con
            w = w_[lg[i]]; p = rig.par[i]; l, o = d0[p].T @ d0[i], d0[p].T @ (p0[i] - p0[p])
            if nx and not rig.BN[i].startswith(('skirt', 'cape')):                                             # noi don: chi cong phan lech cua khung 0 roi tat dan, xich van giu da
                if k == 0: e0[i] = L[i][0] @ l.T, L[i][1] - o
                w = 1 - float(ss(0, 1, k / n)); D[g, i] = D[g, p] @ slerp(np.eye(3), e0[i][0], w) @ l; P[g, i] = P[g, p] + D[g, p] @ (o + e0[i][1] * w); continue
            D[g, i] = D[g, p] @ slerp(l, L[i][0], w); P[g, i] = P[g, p] + D[g, p] @ (o * (1 - w) + L[i][1] * w)
    return D, P
def chain_in(rig, D, P, ref, f, K, sp, sp0=None):                         # noi don: gan K khung truoc khung f cua clip truoc vao dau, de vai vao khung 0 voi dung da dang bay
    bn, Dr, Pr, _ = __import__('pickle').load(open(ref, 'rb')); assert bn == rig.BN; K = min(K, f); old = [i for i, b in enumerate(rig.BN) if b in set(bpy.context.scene['old_bones'])]; core = [i for i in old if not rig.BN[i].startswith(('skirt', 'cape', 'chain', 'pauldron', 'hair'))]
    dg = max(math.degrees(Matrix(D[0, i] @ Dr[f, i].T).to_quaternion().angle) for i in core); mm = float(np.linalg.norm(P[0, core] - Pr[f, core], axis=1).max()) * 1000
    Dn, Pn = Dr[f - K:f].copy(), Pr[f - K:f].copy()
    for j in range(K):                                                   # than hai clip lech nhau thi dua dan ve tu the khung 0
        w = float(ss(0, 1, (j + 1) / (K + 1)))
        for i in range(len(rig.BN)): Dn[j, i] = slerp(np.eye(3), D[0, i] @ Dr[f, i].T, w) @ Dn[j, i]; Pn[j, i] = Pn[j, i] + w * (P[0, i] - Pr[f, i])
    v = None if sp is None else np.concatenate([np.full(K, sp[0]) if sp0 is None else np.asarray(sp0, float)[f - K:f], sp]); return np.concatenate([Dn, D]), np.concatenate([Pn, P]), v, K, (Dr[f - K], Pr[f - K]), {'lech_than_do': round(dg, 1), 'lech_than_mm': round(mm, 1)}
def is_loop(D, P): return len(D) > 8 and max(np.abs(P[0] - P[-1]).max(), np.abs(D[0] - D[-1]).max() * .3) < .012
if __name__ == '__main__' and '--' in sys.argv:
    av = sys.argv[sys.argv.index('--') + 1:]; src, out = av[:2]; opt = lambda k: av[av.index(k) + 1] if k in av else None
    rig = Rig(bpy.data.objects['Armature'], bpy.data.objects['SK_NuHiepSi'])
    if src.lower().endswith('.fbx'): D, P, nm = read_fbx(rig, src); nm = os.path.splitext(os.path.basename(src))[0]
    else: D, P = read_action(rig, bpy.data.actions[src]); nm = src
    lp = is_loop(D, P) if opt('--loop') is None else opt('--loop') == '1'; sp = opt('--speed')
    lp = bool(lp)
    if lp and 'slash' in nm.lower() and opt('--loop') is None: lp = False
    rt = float(opt('--rate') or 1); T30 = DT; DT = DT / rt                 # phat nhanh rt lan trong game: buoc thoi gian that ngan lai, gio va san nhanh len
    if sp: t_ = np.arange(len(D)) * T30; sp = np.broadcast_to(eval(sp, {'t': t_, 'np': np}), t_.shape) / 100 * rt
    se = {}
    for k_ in ('--noi_dau', '--noi_cuoi'):
        if opt(k_): r_, f_ = opt(k_).rsplit('@', 1); q_ = __import__('pickle').load(open(r_, 'rb')); assert q_[0] == rig.BN; se[k_] = (q_[1][int(f_)], q_[2][int(f_)])
    K = 0; cs = {}; pin = None
    if opt('--dem') and opt('--noi_dau') and not lp:
        r_, f_ = opt('--noi_dau').rsplit('@', 1); s0 = opt('--speed_truoc')
        if s0: t_ = np.arange(400) * T30; s0 = np.broadcast_to(eval(s0, {'t': t_, 'np': np}), t_.shape) / 100 * rt if '[' not in s0 else np.array(eval(s0), float) / 100 * rt
        D, P, sp, K, se['--noi_dau'], cs = chain_in(rig, D, P, r_, int(f_), int(opt('--dem')), sp, s0); q_ = __import__('pickle').load(open(r_, 'rb')); pin = (K, (q_[1][int(f_)], q_[2][int(f_)]), int(opt('--tat') or 12))
    D, P, st = simulate(rig, D, P, lp, sp, start=se.get('--noi_dau'), end=se.get('--noi_cuoi'), pin=pin); D, P = D[K:], P[K:]; st.update(cs)
    for k_, h_ in (('--noi_dau', True), ('--noi_cuoi', False)):
        if opt(k_): r_, f_ = opt(k_).rsplit('@', 1); D, P = join(rig, D, P, r_, int(f_), h_, 8, 5 if K and h_ else 0)
    if 'hair_lock_l' in rig.BI: D, P = hair(rig, D, P, lp, bool(opt('--noi_dau')), bool(opt('--noi_cuoi')), st)
    pk = opt('--pkl'); pk and __import__('pickle').dump((rig.BN, D, P, bool(lp)), open(pk, 'wb')); a, big = bake(rig, nm + '_x', D, P, lp); export(rig, a, out); st.update(clip=nm, khung=len(D) - 1, lap=lp, xuong_co_vi_tri=big[:8]); print('XONG', json.dumps(st, ensure_ascii=False))
