"""a09_vay_sua.py -- chinh khoa xuong vay de che hong / dui (A09 lan 3). Mo Knight_Rig.blend (khong luu).
-- toi <clip.pkl> <khoa.pkl> <buoc> <f0> <f1> : tim huong hai doan tren cua 7 day vay tai cac khung khoa (tim ngau nhien CMA), ghi them vao khoa.pkl
-- ghep <clip.pkl> <khoa.pkl> <ra.pkl> [ra.fbx] : noi muot cac khoa, giu nguyen 2 khung dau va 2 khung cuoi, ghi clip"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os, pickle, math, time, numpy as np
_a = sys.argv; av = _a[_a.index('--') + 1:]; sys.argv = _a[:1]
exec(open(DVK+'/models/nhan-vat/script/a09_vay_do.py', encoding='utf8').read().split("if __name__ ==")[0]); sys.argv = _a
sk = S.Cloth(rig, S.SKIRT, 5, ['dress', 'armor_dress'], (9, 6.5, 5.5, 5, 5), .55, (.6, 1.8, 2.6, 3, 3), (.75, .30, .1, 0, 0), (.62, 1.22), 'pelvis')
D0, P0 = load(av[1]); N = len(D0); pel = BI['pelvis']; Ys = np.array([S.yaw_of(D0[i, pel]) for i in range(N)])
JX = np.array([sk.joints(D0[i], P0[i]) for i in range(N)]); e_ = max(np.degrees(np.arccos(np.clip((np.einsum('ckij,ckij->ck', sk.rot(JX[i], Ys[i]), D0[i][sk.b]) - 1) / 2, -1, 1))).max() for i in range(2, N - 2)); print('dung lai goc xuong vay tu khop, lech max do %.2f' % e_)
dirs = S.nrm(np.diff(JX, axis=2)); DL = np.einsum('fckj,fji->fcki', dirs, Ys)                                          # huong tung doan trong he hong (theo yaw)
def gs(x, s):
    h = int(3 * s); w = np.exp(-.5 * (np.arange(-h, h + 1) / s) ** 2); w /= w.sum(); return np.array([sum(g * x[min(N - 1, max(0, i + k - h))] for k, g in enumerate(w)) for i in range(N)])
WS = np.array([1, 1, .5])[None, :, None]; REF = gs(DL, 2.0); REF[..., 2] = np.minimum(REF[..., 2], [-.35, -.3, -.3, -.2, -.2]); _w = [int(x) for x in os.environ.get('CUA_SO', '0,9999').split(',')]; EDG = 1 - S.ss(2, 12 if _w[0] == 0 else 7, np.minimum(np.arange(N) - _w[0], min(_w[1], N - 1) - np.arange(N))); REF = S.nrm(REF * (1 - EDG)[:, None, None, None] + DL * EDG[:, None, None, None]); LOW = S.nrm(gs(DL, .8))
def build(i, d2):                                                        # d2 (7,2,3) huong trong he hong -> X
    A = rig.fk(D0[i], P0[i]); d = LOW[i].copy(); m = S.ss(.1, .7, np.linalg.norm(d2[:, 2] - d[:, 2], axis=1)); d[:, :3] = d2; X = np.empty_like(sk.X0); X[:, 0] = sk.root(A); sk.oy = sk.OJ @ Ys[i].T
    for k in range(5):
        if k > 2:                                                        # doan duoi: giu huong cu khi doan tren khong doi, con khong thi theo da doan tren va ru xuong
            w = (m * (.55 if k == 3 else .35))[:, None]; d[:, k] = S.nrm(d[:, k] * (1 - w) + d[:, k - 1] * w); g = X[:, k, 2] > .25; d[g, k, 2] = np.minimum(d[g, k, 2], -.25); d[:, k] = S.nrm(d[:, k])
        X[:, k + 1] = sk.lay(X[:, k], X[:, k] + (d[:, k] @ Ys[i].T) * sk.Ln[:, k][:, None], k)
    return X
def put(i, X):
    D, P = D0[i].copy(), P0[i].copy(); sk.apply(X, Ys[i], D, P); return D, P
du, dF = rig.sub(['dress']); ed = np.array(sorted({tuple(sorted((a, b))) for f in dF for a, b in zip(f, f[1:] + f[:1])})); L0 = np.linalg.norm(c0[du][ed[:, 0]] - c0[du][ed[:, 1]], axis=1); ed, L0 = ed[L0 > .02], L0[L0 > .02]; dmap = np.searchsorted(cu, du); clF = rig.sub(['dress', 'armor_dragon']); cm = np.searchsorted(cu, clF[0]); au, aF = rig.sub(['armor_dragon']); am = np.searchsorted(cu, au); t2_ = lambda z: BVHTree.FromPolygons(z[dmap].tolist(), dF)
vf = np.zeros(len(c0), bool); vf[(c0[:, 2] < 1.0)] = True; lu, lF = rig.sub(S.BOOT + S.FOOT + ['body_low1'], vf)
def setup(i):
    q, r = rays(D0[i], P0[i]); r = [x for x in r if SET[x[0]]]; return q, r, BVHTree.FromPolygons(q[lu].tolist(), lF)
def trong(i, X):                                                         # vay ben trai / phai phai o phia NGOAI chan cung ben, khong chui vao giua hai chan
    e = 0.
    for s_, ch, g in (('_r', (5, 6), -1), ('_l', (0, 1), 1)):
        a = np.array([P0[i, BI[n + s_]] for n in ('thigh', 'calf', 'foot')]); o = Ys[i][:, 0] * g; Q = X[list(ch), 2:5].reshape(-1, 3); b = np.array([[(lambda t: a[j] + t * (a[j + 1] - a[j]))(np.clip((q - a[j]) @ (a[j + 1] - a[j]) / ((a[j + 1] - a[j]) @ (a[j + 1] - a[j])), 0, 1)) for j in (0, 1)] for q in Q]); k = np.linalg.norm(b - Q[:, None], axis=2).argmin(1); d = (Q - b[np.arange(len(Q)), k]) @ o; e += float((np.maximum(0, .04 - d) ** 2).sum())
    return e
WIN = [int(x) for x in os.environ.get('CUA_SO', '1,9999').split(',')]; WIN[1] = min(WIN[1], N - 2)                 # ngoai cua so nay giu nguyen khoa cu
def cost(i, d2, st, prev, full=False):
    q, r, tl = st; X = build(i, d2); D, P = put(i, X); z = rig.skin(rig.fk(D, P), cu); t = BVHTree.FromPolygons(z.tolist(), cF); v = np.zeros(len(ids))
    for a, k, o, d in r: v[a] += t.ray_cast(o, d, 3)[0] is None
    ov = len(BVHTree.FromPolygons(z[cm].tolist(), clF[1]).overlap(tl)); zd = z[dmap]; s = np.linalg.norm(zd[ed[:, 0]] - zd[ed[:, 1]], axis=1) / L0; sr = float((np.maximum(0, s - 1.35) ** 2).sum()); fl = float(np.maximum(0, -.003 - z[:, 2]).sum()); dv = float(((d2 - REF[i][:, :3]) ** 2 * WS).sum()); pr = float(((d2 - prev) ** 2 * WS).sum()) if prev is not None else 0.
    dw = d2 @ Ys[i].T; up = float((np.maximum(0, dw[[1, 5], 0, 2] + .45) ** 2).sum() + .4 * (np.maximum(0, dw[:, 1:, 2] + .25) ** 2).sum()); tv = len(t2_(z).overlap(BVHTree.FromPolygons(z[am].tolist(), aF)))
    tg = trong(i, X); c = tg * 60 + v.sum() / 24 * 2.0 + (v >= 3).sum() * .35 + ov * .13 + sr * .06 + fl * 20 + dv * (float(os.environ.get('LECH', .7)) + 5 * EDG[i]) + pr * 2.2 + up * 6 + tv * .04
    return (c, dict(ho=int((v >= 3).sum()), nhin=round(v.sum() / 24, 1), cat=ov, gian=round(sr, 1), san=round(fl, 3), lech=round(dv, 2), nhay=round(pr, 2), vay_venh=round(up, 2), cat_vay=tv, trong=round(tg, 3))) if full else c
def par(d): return d.reshape(-1, 3)
def tan(d): d = par(d); a = np.where(np.abs(d[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); u = S.nrm(np.cross(d, a)); return u, np.cross(d, u)
def solve(i, x0, prev, it=70, pop=16, seed=0):
    rs = np.random.default_rng(seed + i); st = setup(i); b = x0.copy(); u, w = tan(b); f = lambda y: S.nrm(par(b) + y[:42].reshape(21, 2)[:, :1] * u + y[:42].reshape(21, 2)[:, 1:] * w).reshape(7, 3, 3)
    n = 42; m = np.zeros(n); sg = .22; C = np.eye(n); mu = pop // 2; W = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); W /= W.sum(); me = 1 / (W ** 2).sum(); cs = (me + 2) / (n + me + 5); ds = 1 + cs; cc = 4 / (n + 4); c1 = 2 / ((n + 1.3) ** 2 + me); cw = min(1 - c1, 2 * (me - 2 + 1 / me) / ((n + 2) ** 2 + me)) ; ps = np.zeros(n); pc = np.zeros(n); ch = math.sqrt(n) * (1 - 1 / (4 * n)); best = (cost(i, f(m), st, prev), m.copy())
    for g in range(it):
        E, B = np.linalg.eigh(C); E = np.sqrt(np.maximum(E, 1e-10)); Z = rs.normal(size=(pop, n)); Yy = Z * E @ B.T; T = m + sg * Yy; c = [cost(i, f(y), st, prev) for y in T]; o = np.argsort(c)
        if c[o[0]] < best[0]: best = (c[o[0]], T[o[0]].copy())
        yw = W @ Yy[o[:mu]]; m = m + sg * yw; ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * me) * (B @ ((B.T @ yw) / E)); h = np.linalg.norm(ps) < 1.6 * ch; pc = (1 - cc) * pc + h * math.sqrt(cc * (2 - cc) * me) * yw; C = (1 - c1 - cw) * C + c1 * np.outer(pc, pc) + cw * (Yy[o[:mu]].T * W) @ Yy[o[:mu]]; sg *= math.exp(cs / ds * (np.linalg.norm(ps) / ch - 1))
    z = min([(cost(i, f(m), st, prev), m), best], key=lambda t: t[0])[1]; return f(z), st
if av[0] == 'toi':
    K = pickle.load(open(av[2], 'rb')) if os.path.exists(av[2]) else {}; stp, f0, f1 = map(int, av[3:6])
    for i in range(f0, f1 + 1, stp):
        t0 = time.time(); pv = [k for k in K if k < i]; prev = K[max(pv)] if pv else DL[WIN[0]][:, :3]; x0 = S.nrm(prev * .6 + REF[i][:, :3] * .4)
        dn = np.tile(np.array([0, 0, -1.]), (7, 3, 1)) @ Ys[i]; dn = S.nrm(dn + .25 * S.nrm(REF[i][:, :3] * [1, 1, 0])); st = setup(i); x0 = min([x0, prev, REF[i][:, :3]] + ([S.nrm(x0 + dn), dn] if 'CUA_SO' not in os.environ else []), key=lambda x: cost(i, x, st, prev)); d, st = solve(i, x0, prev); K[i] = d; pickle.dump(K, open(av[2], 'wb')); c0_, a = cost(i, DL[i][:, :3], st, prev, True); c1_, b = cost(i, d, st, prev, True); print('K', i, '%.1f -> %.1f' % (c0_, c1_), a, b, '%.0fs' % (time.time() - t0), flush=True)
else:
    K = pickle.load(open(av[2], 'rb'))
    if os.environ.get('GIU'):                                            # GIU=20,28: doan da kin san, dung lai huong vay cu
        a_, b_ = map(int, os.environ['GIU'].split(',')); K = {k: x for k, x in K.items() if k < a_ - 1 or k > b_ + 1}; K.update({f: DL[f][:, :3] for f in range(a_, b_ + 1)})
    ks_ = sorted(K); T = DL[:, :, :3].copy()
    xs = [WIN[0] - 1, WIN[0]] + ks_ + [WIN[1], WIN[1] + 1]; V_ = np.array([DL[x][:, :3] if x not in K else K[x] for x in xs]); 
    for f in range(WIN[0] + 1, WIN[1]):                                            # Catmull-Rom theo buoc khong deu
        j = max(0, np.searchsorted(xs, f, 'right') - 1); j = min(j, len(xs) - 2); a, b = xs[j], xs[j + 1]; m0 = (V_[j + 1] - V_[max(0, j - 1)]) / (xs[j + 1] - xs[max(0, j - 1)]); m1 = (V_[min(len(xs) - 1, j + 2)] - V_[j]) / (xs[min(len(xs) - 1, j + 2)] - xs[j]); h = b - a; t = (f - a) / h; T[f] = (2 * t ** 3 - 3 * t * t + 1) * V_[j] + (t ** 3 - 2 * t * t + t) * h * m0 + (-2 * t ** 3 + 3 * t * t) * V_[j + 1] + (t ** 3 - t * t) * h * m1
    T2 = T.copy()
    for _ in range(3):
        Tc = T2.copy()
        for f in range(WIN[0] + 1, WIN[1]): T2[f] = .25 * Tc[f - 1] + .5 * Tc[f] + .25 * Tc[f + 1]
    T2 = S.nrm(T2); X = np.array([JX[i] if i <= WIN[0] or i >= WIN[1] else build(i, T2[i]) for i in range(N)]); Xs = X.copy()
    As = [rig.fk(D0[i], P0[i]) for i in range(N)]
    def fix(f, x): sk.oy = sk.OJ @ Ys[f].T; x[:, 0] = sk.root(As[f]); x = sk.length(x); return sk.collide(x, Ys[f], As[f], [], None, True, .008, 8)[0]
    for rd in range(20):                                                 # loc theo thoi gian: 2 luot nhe cho doan duoi, sau do chi loc quanh khung con giat; san giu lai sau moi luot
        acc = np.zeros((N, 7, 6)); acc[1:-1] = np.linalg.norm(Xs[2:] - 2 * Xs[1:-1] + Xs[:-2], axis=3); wt = np.zeros((N, 7, 6))
        if rd < 2: wt[:, :, 3:] = .8
        wt = np.maximum(wt, S.ss(.03, .06, acc)); wt = np.array([np.max([wt[min(N - 1, max(0, f + k))] * (1 - abs(k) / 4) for k in range(-3, 4)], 0) for f in range(N)]); wt[:WIN[0] + 1] = 0; wt[WIN[1]:] = 0; acc[:WIN[0] - 1] = 0; print('  loc', rd, 'giat max cm %.1f' % (acc.max() * 100), 'khung', int(acc.max((1, 2)).argmax()))
        a_ = float(acc.max()); bx = (a_, Xs.copy()) if rd == 2 or (rd > 2 and a_ < bx[0]) else (bx if rd > 2 else None); Xn = Xs.copy()
        for f in range(WIN[0] + 1, WIN[1]): Xn[f] = fix(f, Xs[f] + wt[f][..., None] * (.25 * Xs[f - 1] + .5 * Xs[f] + .25 * Xs[f + 1] - Xs[f]))
        Xs = Xn
    Xs = bx[1]; print('  chon luot giat %.1f' % (bx[0] * 100))
    sk.mesh_init(['dress', 'armor_dress']); gi, gF = rig.sub(S.BOOT + S.FOOT); lc = {}
    def giay(f):
        if f not in lc: q = rig.skin(As[f], gi); lc[f] = (q, gF, BVHTree.FromPolygons(q.tolist(), gF))
        return lc[f]
    for rd in range(8):                                                  # khung giua hai khoa: go vai con cat giay, rai phan day ra khung ke
        dl = np.zeros_like(Xs); c0_ = 0
        for f in range(WIN[0] + 1, WIN[1]): u, n_ = sk.uncross(Xs[f], Ys[f], As[f], giay(f), .004, 10); dl[f] = u - Xs[f]; c0_ += n_
        print('  go giay', rd, 'tong cap cat', c0_, 'day max cm %.1f' % (np.linalg.norm(dl, axis=3).max() * 100))
        g_ = float(np.linalg.norm(Xs[2:] - 2 * Xs[1:-1] + Xs[:-2], axis=3).max()); sc_ = c0_ + 1500 * max(0., g_ - .09); bg = (sc_, Xs.copy(), c0_, g_) if rd == 0 or sc_ < bg[0] else bg
        if not c0_ or rd == 7: break
        dl *= np.minimum(1, .06 / np.maximum(np.linalg.norm(dl, axis=3, keepdims=True), 1e-9))
        for f in range(WIN[0] + 1, WIN[1]):
            l = [(np.linalg.norm(dl[j], axis=1 + 1), dl[j] * math.exp(-.5 * ((f - j) / 2.) ** 2)) for j in range(max(0, f - 5), min(N, f + 6))]; q = np.array([x[1] for x in l]); m = np.linalg.norm(q, axis=3); ix = m.argmax(0); dv_ = np.take_along_axis(q, ix[None, ..., None], 0)[0]; e_f = float(S.ss(0, 3, min(f - WIN[0], WIN[1] - f))); sk.oy = sk.OJ @ Ys[f].T; Xs[f] = sk.length(Xs[f] + dv_ * e_f)
    Xs = bg[1]; print('  chon: cap cat', bg[2], 'giat cm %.1f' % (bg[3] * 100))
    D, P = D0.copy(), P0.copy()
    for f in range(WIN[0] + 1, WIN[1]): D[f], P[f] = put(f, Xs[f])
    # xoay quanh truc doc cua tung doan: chuyen doan song song voi vai ben canh thi goc lat dot ngot; rai cu lat ra nhieu khung, huong doan giu nguyen
    RL = np.zeros((N, 7, 5))
    for c in range(7):
        for k in range(5):
            b = sk.b[c, k]; e0 = S.nrm(sk.d0[c, k]); dr = np.array([D[f, b] @ e0 for f in range(N)]); th = np.zeros(N)
            for f in range(1, N):
                T_ = np.array(V(dr[f - 1]).rotation_difference(V(dr[f])).to_matrix()) @ D[f - 1, b]; r_ = T_.T @ D[f, b]; h = np.cross(e0, [1., 0, 0] if abs(e0[0]) < .8 else [0, 1., 0]); h = S.nrm(h); g = r_ @ h; th[f] = th[f - 1] + math.atan2(np.cross(h, g) @ e0, h @ g)
            j = np.abs(np.diff(th, prepend=th[0])); wt = S.ss(.17, .5, np.array([j[max(0, f - 4):f + 5].max() for f in range(N)])); ts = th.copy()
            for _ in range(12):
                u = ts.copy(); u[1:-1] = .25 * ts[:-2] + .5 * ts[1:-1] + .25 * ts[2:]; ts = ts + (u - ts) * wt; ts[:WIN[0] + 1] = th[:WIN[0] + 1]; ts[WIN[1]:] = th[WIN[1]:]
            for f in range(WIN[0] + 1, WIN[1]): D[f, b] = np.array(Matrix.Rotation(ts[f] - th[f], 3, V(dr[f]))) @ D[f, b]
            RL[:, c, k] = ts - th
    dz0 = np.array([min(0., float(rig.skin(rig.fk(D0[f], P0[f]), cu)[:, 2].min())) for f in range(N)]); wb = np.zeros((len(cu), len(rig.BN))); [np.add.at(wb, (np.arange(len(cu)), rig.wi[cu][:, k]), rig.wv[cu][:, k]) for k in range(4)]; wb = wb[:, sk.b.ravel()].reshape(-1, 7, 5)
    for rd in range(16):                                                 # san: nang doan duoi noi vai con chim hon ban cu, rai sang khung ke
        up_ = np.zeros((N, 7, 6)); xau = 0.
        for f in range(WIN[0] + 1, WIN[1]):
            z = rig.skin(rig.fk(D[f], P[f]), cu)[:, 2]; g = np.where(z < min(dz0[f], -.0005))[0]; xau = min(xau, float(z.min()))
            for v in g:
                for c, k in np.argwhere(wb[v] > .3): h_ = -z[v] + .001; up_[f, c, k] = max(up_[f, c, k], h_ * (k > 1)); up_[f, c, k + 1] = max(up_[f, c, k + 1], h_)
        print('  san', rd, 'thap nhat cm %.2f' % (xau * 100))
        if not up_.any(): break
        u2 = np.array([np.max([up_[min(N - 1, max(0, f + k))] * (1 - abs(k) / 4) for k in range(-3, 4)], 0) for f in range(N)])
        for f in range(WIN[0] + 1, WIN[1]):
            if not u2[f].any(): continue
            Xs[f][:, :, 2] += u2[f]; sk.oy = sk.OJ @ Ys[f].T; Xs[f][:, 0] = sk.root(As[f]); Xs[f] = sk.length(Xs[f]); D[f], P[f] = put(f, Xs[f])
            for c in range(7):
                for k in range(5): b = sk.b[c, k]; D[f, b] = np.array(Matrix.Rotation(RL[f, c, k], 3, V(D[f, b] @ S.nrm(sk.d0[c, k])))) @ D[f, b]
    pickle.dump((rig.BN, D, P, False), open(av[3], 'wb'))
    if len(av) > 4: nm = os.path.basename(av[4])[:-4]; a, big = S.bake(rig, nm + '_x', D, P, False); S.export(rig, a, av[4]); print('vi tri le', big[:6])
    print('GHEP xong', N)
