"""Buoc HIGH: luoi day cung ham be mat voi LOW, dinh doi theo hoa van.  blender -b Giao_Low.blend -P giao_03_high.py -- <tam>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math, time
import numpy as np
sys.path.insert(0, DVK+"/models/giao/script")
import giao_shape as sh; from giao_low import Grid, collection, edge_f
T = sys.argv[sys.argv.index("--") + 1]; pi = np.pi; t0 = time.time(); ST = .034; K = sh.PX
class Orn:
    def __init__(o, n): o.d = dict(np.load(f"{T}/orn_{n}.npz")); o.x0, o.s0, o.p = (float(o.d[k]) for k in ('x0', 's0', 'ppc'))
    def __call__(o, k, X, S):
        a = o.d[k]; u, v = np.clip((X - o.x0) * o.p, 0, a.shape[1] - 1.001), np.clip((S - o.s0) * o.p, 0, a.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j
        return (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv
HG = []; KEY = ('gold', 'ground', 'dark', 'scr')
def add(n, grp, P, ref, **m): s = np.broadcast(*P).shape; HG.append(Grid(n, grp, P, None, ref, **{k: np.broadcast_to(np.asarray(m.get(k, 0), float), s) for k in KEY}))
ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1)); ln = lambda d, w: np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)); cov = lambda d, s=60: np.clip(d * s + .5, 0, 1)
rg = np.random.default_rng(5)
def noise(sh_, k):
    g = rg.standard_normal((max(2, sh_[0] // k + 2), max(2, sh_[1] // k + 2))); a = np.linspace(0, g.shape[0] - 1.001, sh_[0]); b = np.linspace(0, g.shape[1] - 1.001, sh_[1]); i, j = a.astype(int), b.astype(int); u, v = (a - i)[:, None], (b - j)[None]; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[i][:, j] * (1 - v) + g[i][:, j + 1] * v) * (1 - u) + (g[i + 1][:, j] * (1 - v) + g[i + 1][:, j + 1] * v) * u
def rim(add_, n, grp, f, u, nq, relief=None, **m):
    """vach day hai mat, co the co ranh doc / be mat gay"""
    x, y, z, r = f(u); r = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); q = np.linspace(-1, 1, nq)[None]; D = 0 if relief is None else relief(q, (len(u), nq)) * np.clip(y[:, None] / .3, 0, 1)
    add_(n, grp, (x[:, None] + r[:, :1] * D, y[:, None] * q, z[:, None] + r[:, 2:] * D), r[:, None], **m)
C5 = lambda n: np.unique(np.r_[np.linspace(0, 1, n // 5), np.linspace(1, 3, n // 2), np.linspace(3, 4, n - n // 5 - n // 2)])

# --- luoi
ol = Orn('luoi'); R = lambda u, c: sh.blade(u, c); LA = lambda u, c: sh.blade(u, c, -1, 'A'); LB = lambda u, c: sh.blade(u, c, -1, 'B'); s17 = 1 / 17.
def dens(a, b): k = np.linspace(0, 1, 6000); L = np.r_[0, np.cumsum(np.hypot(*np.diff((sh.tab(sh.BO, k) + sh.tab(sh.BN, k)) / 2, axis=0).T))]; la, lb = np.interp([a, b], k, L); return np.r_[a, np.interp(np.linspace(la, lb, int((lb - la) * K / ST))[1:-1], L, k), b]
for sy, F in ((-1, 'F'), (1, 'B')):
    st = Orn('thepL' + F)
    for n, f, u in (('R', R, dens(0, 1)), ('A', LA, dens(0, sh.UA)), ('L', LB, dens(sh.UB, 1))):
        c = C5(250); x, y, z = f(u, c); g = ol('gold', x, z); tp = np.clip(np.abs(x[:, :1]) / .8, 0, 1) * ss(c, .0, .35)[None]; s = 1 - g; H = ol('H', x, z) * tp - .028 * np.exp(-((c[None] - 1.12) / .02) ** 2) * ss(u, .15, .25)[:, None] * ss(-u, -.72, -.68)[:, None] + s * (st('dent', x, z) - .002 * st('scr', x, z)) * tp
        add('b' + n + F, 'luoi', (x, sy * np.maximum(y + H, 0), z), (0, sy, 0), gold=g, scr=st('scr', x, z) * s)
for n, f, a, b in (('R', R, 8 * s17, 12 * s17), ('A', LA, 8 * s17, sh.UA), ('L', LB, sh.UB, 12 * s17)): rim(add, 'h' + n, 'luoi', edge_f(f, 4., 1), np.linspace(a, b, 420), 50, lambda q, s: -.05 * np.exp(-(q / .3) ** 2), gold=1)
for n, f, u0, sg in (('A', LA, sh.UA, -1), ('L', LB, sh.UB, 1)):
    def g(c, f=f, u0=u0, sg=sg): x, y, z = f(np.array([u0]), c); return x[0], y[0], z[0], np.tile([0, 0, sg], (len(c), 1)).astype(float)
    rim(add, 'n' + n, 'luoi', g, np.linspace(0, 4, 300), 60, lambda q, s: (.05 * noise(s, 22) + .025 * noise(s, 8)) * (1 - q ** 4), scr=.5)
# --- mui chan
oc = Orn('chan')
for sy, F in ((-1, 'F'), (1, 'B')):
    st = Orn('thepC' + F)
    for sd in (1, -1):
        u = np.linspace(0, 1, 850); c = C5(190); x, y, z = sh.foot(u, c, sd); g = oc('gold', x, z); w = np.clip(np.abs(x[:, :1] - x[:, -1:]) / .7, 0, 1); H = oc('H', x, z) * w * ss(c, -.05, .2)[None] + (1 - g) * (st('dent', x, z) - .002 * st('scr', x, z)) * w; add(f'f{sd}{F}', 'chan', (x, sy * (y + H), z), (0, sy, 0), gold=g, scr=st('scr', x, z) * (1 - g))
for sd in (1, -1): f = lambda u, c, sd=sd: sh.foot(u, c, sd); rim(add, f'fi{sd}', 'chan', edge_f(f, 4., 1), np.linspace(2 / 9, 8 / 9, 600), 40, gold=1); rim(add, f'fo{sd}', 'chan', edge_f(f, 0., 1), np.linspace(0, 1, 850), 14, gold=1)
# --- canh, vay
od, ov = Orn('dau'), Orn('canhchan')
for nm, T_, grp, o, nu, nc in (('w', sh.WING, 'canh', od, 430, 220), ('v', sh.FWING, 'canhchan', ov, 330, 100), ('t', sh.FIN, 'vay', None, 260, 90)):
    for sd in (1, -1):
        f = lambda u, c, T_=T_, sd=sd: sh.plate(T_, u, c, sd); u = np.linspace(0, 1, nu); c = np.linspace(0, 3, nc); x, y, z = f(u, c); w = np.clip(np.hypot(x[:, 0] - x[:, -1], z[:, 0] - z[:, -1]) / .5, 0, 1)[:, None]
        if o: g, gr = o('gold', x, z), o('ground', x, z); H = (o('H', x, z) - .07 * gr) * w
        else: g, gr = 1., 0.; H = .05 * np.cos(c[None] * 6) * w * (c > .6) * (c < 2.6)
        for sy in (-1, 1): add(f'{nm}{sd}{sy}', grp, (x, sy * (y + H), z), (0, sy, 0), gold=np.clip(g + (w < .4), 0, 1), ground=gr * (w >= .4))
        for k, q in (('u', 0.), ('d', 3.)):
            if nm != 't' or k == 'u': rim(add, f'{nm}{sd}{k}', grp, edge_f(f, q, 1), u, 46, lambda q, s: -.045 * (np.exp(-((np.abs(q) - .45) / .13) ** 2)), gold=1)
# --- khoi
for nm, T_, grp, o in (('kd', sh.BODY[1:], 'khoi', od), ('kc', sh.FBODY, 'khoichan', Orn('khoichan'))):
    full = sh.BODY if nm == 'kd' else sh.FBODY; y = np.linspace(T_[0, 0], T_[-1, 0], int((T_[-1, 0] - T_[0, 0]) * K / .03)); e = sh.ell(full, y); th = np.linspace(0, pi, 330); X, Y = e[:, :1] * K * np.cos(th), e[:, 1:] * np.sin(th); Z = np.repeat(sh.wz(y)[:, None], 330, 1); n = np.stack([np.cos(th) / np.maximum(e[:, :1] * K, .1), np.sin(th) / np.maximum(e[:, 1:], .1)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); fd = ss(np.sin(th), .12, .32)[None]
    for sy in (-1, 1): Xw = np.clip(X, -2.95, 2.95); H = o('H', Xw, Z) * fd; H = H - .06 * o('ground', Xw, Z) * fd * (nm == 'kd'); g = np.maximum(o('gold', Xw, Z), fd < .5); add(f'{nm}{sy}', grp, (X + n[..., 0] * H, sy * (Y + n[..., 1] * H), Z), np.stack([np.cos(th), sy * np.sin(th), 0 * th], -1)[None], gold=g, ground=o('ground', Xw, Z) * (fd >= .5), dark=(o('dark', Xw, Z) if 'dark' in o.d else 0) * (fd >= .5))
# --- dai vang, mo
for sy, F in ((-1, 'F'), (1, 'B')):
    for nm, T_, ft, n in (('s1', sh.ST1, 0, 850), ('s2', sh.ST2, 0, 850), ('qR', sh.FS, 1, 320), ('qL', sh.FS, 1, 320)):
        a = np.sin(np.linspace(-pi / 2, pi / 2, 90)); x, y, z = sh.strand(T_, np.linspace(0, 1, n), a, -1 if nm == 'qL' else 1, bool(ft)); w = np.clip(sh.spl(np.linspace(0, 1, n), np.linspace(0, 1, len(T_)), T_)[:, 2:3] / 7, .2, 1); H = -.055 * w * (np.exp(-((np.abs(a) - .52) / .10) ** 2))[None]; add(nm + F, nm, (x, sy * (y + H), z), (0, sy, 0), gold=1)
    for nm, T_, ft in (('mo', sh.BEAK, False), ('mc', sh.FBEAK, True)):
        v = np.linspace(-1, 1, 110); y = np.linspace(T_[0, 0], T_[-1, 0], 260); x, d, z = sh.beak(T_, y, v, ft); w = np.clip(np.abs(x[:, :1]) / .5, 0, 1); H = w * (-.05 * np.exp(-((np.abs(v) - .62) / .09) ** 2) + .04 * np.exp(-(v / .10) ** 2))[None]; add(nm + F, nm, (x, sy * (d + H), z), (0, sy, 0), gold=1)
# --- truc
NT = 420; th = np.linspace(0, 2 * pi, NT) + pi / 2; ph = (th + pi / 2 + pi) % (2 * pi) - pi; oV = Orn('vong'); saw = lambda t: (t / (2 * pi)) % 1
for n, kind, T_ in sh.LATHE:
    y0, y1 = T_[0][0], T_[-1][0]; y = np.linspace(y0, y1, int((y1 - y0) * K / ST)); r = np.mean([sh.lat_r(T_, np.clip(y + k, y0, y1)) for k in np.linspace(-1.2, 1.2, 9)], 0)[:, None] * K; r[0], r[-1] = T_[0][1] * K, T_[-1][1] * K; Y = y[:, None]; A = ph[None]; M = {'gold': 1.}; H = np.zeros((len(y), NT)); s = np.zeros_like(H)
    if kind == 'co': H = H - .05 * np.exp(-((Y - 1235.5) * K / .07) ** 2) - .04 * np.exp(-((Y - 1262) * K / .06) ** 2)
    elif kind == 'vong':
        w = 2 * pi * 48.5 * K / 4; X = ((A / (2 * pi) * 4 + .5) % 1 - .5) * w; Z = np.repeat(sh.wz(Y), NT, 1); X = np.broadcast_to(X, Z.shape); b = (Y > 1281) & (Y < 1322); e = np.minimum(np.abs(Y - 1281), np.abs(Y - 1322)) * K; H = np.where(b, oV('H', X, Z) - .05 * oV('ground', X, Z), 0); H = np.maximum(H, .11 * ln(e, .12)); g = np.where(b, np.maximum(oV('gold', X, Z), e < .12), 1); M = {'gold': g, 'ground': 1 - g}
    elif kind == 'cam':                                   # hai soi: bang vang ba go + dai da toi khau chi; buoc 84 px, xien len ben phai
        t = ((Y - 1340) / 84. + A / (2 * pi)) % 1; d = np.abs(t - .27) * 84; hw = 24.; e = (hw - d); q = np.clip(e / 3.5, 0, 1); g = cov(e * K, 60); rib = -.06 * np.exp(-((np.abs((t - .27) * 84) - 8) / 1.5) ** 2); H = (.11 + rib) * np.sqrt(q) - .05 * np.exp(-((e + 1.5) / 1.6) ** 2); lt = np.abs(t - .77) * 84; H = H + (1 - g) * (.035 * np.cos(lt / 7.5 * pi) * (lt < 15)); ends = np.maximum(cov((1339 - Y) * K), cov((Y - 1848) * K)); g = np.maximum(g, ends); M = {'gold': g, 'dark': 1 - g}
    elif kind == 'num':
        for a, b in ((1857, 1873), (1876, 1897.5), (1901, 1916)): c = (Y - (a + b) / 2) / ((b - a) / 2); H = H + .07 * np.sqrt(np.clip(1 - c ** 2, 0, 1))
        a = np.abs(((A / (2 * pi) * 26) % 1) - .5); H = H + .05 * ln(np.hypot((a - .0) * 2 * pi * 45 * K / 26, 0 * Y), .0001) - .05 * np.exp(-((Y - 1874.5) / 1.4) ** 2) - .05 * np.exp(-((Y - 1899.5) / 1.4) ** 2)
    elif kind in ('khau', 'bao'):                          # ngon lua vang om than, ranh xoan
        if kind == 'khau': f = saw(-A * 1 + 2.4); edge = (1950 + 74 * f ** 1.2 - Y) * K * .62
        else: f = saw(A * 1 + 2.6); edge = (Y - (3262 + 92 * (1 - f) ** 1.2)) * K * .62
        g = cov(edge, 60); H = .13 * np.sqrt(np.clip(edge / .16, 0, 1)) + .05 * np.exp(-((edge - .16) / .08) ** 2); sp = (Y / 46. + A / (2 * pi)) % 1; inside = ss(edge, .35, .6); H = H - .12 * np.exp(-((sp - .5) * 46 * K / .10) ** 2) * inside * (Y > (0 if kind == 'khau' else 3345)) * (Y < (1945 if kind == 'khau' else 3436)); M = {'gold': g, 'dark': 1 - g}
    else:
        a = np.abs(((A / (2 * pi) * 8) % 1) - .5) * 2; H = -.012 * np.exp(-(a / .10) ** 2) + .006 * noise((len(y), NT), 40); s = .35 * (noise((len(y), NT), 5) > 2.0); M = {'dark': 1.}
    fe = np.clip(np.minimum(Y - y0, y1 - Y) / 1.5, 0, 1) if kind in ('co', 'vong', 'num') else 1; H = H * fe; rr = r + H; add('l' + n, 'truc', (rr * np.cos(th), rr * np.sin(th), sh.wz(y)[:, None]), np.stack([np.cos(th), np.sin(th), 0 * th], -1)[None], scr=s, **M)


def curvature(P, step):
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); out = 0
    for ax in (0, 1):
        d = np.linalg.norm(np.gradient(P, axis=ax), axis=-1); k = max(1, int(round(step / max(np.median(d), 1e-6)))); n = P.shape[ax]; idx = np.arange(n); A, B = np.take(P, np.clip(idx - k, 0, None), ax), np.take(P, np.clip(idx + k, None, n - 1), ax)
        l = np.linalg.norm(A - P, axis=-1) * np.linalg.norm(B - P, axis=-1); e = np.ones(n); e[:k] = e[-k:] = 0; out = out - np.clip(np.sum((A + B - 2 * P) * N, -1) / np.maximum(l, 2e-4), -60, 60) * (e[:, None] if ax == 0 else e[None])
    return out
C = collection("GIAO_HIGH"); nv = 0
for grp in 'ABCDEFG':
    gs = [g for g in HG if sh.CUM[g.group] == grp]; V = np.concatenate([g.P.reshape(-1, 3) for g in gs]) / 100; assert np.isfinite(V).all(), grp; off = np.cumsum([0] + [g.P.shape[0] * g.P.shape[1] for g in gs]); F = np.concatenate([g.faces(o) for g, o in zip(gs, off)])
    me = bpy.data.meshes.new("HIGH_" + grp); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    def attr(n, arrs): at = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", np.concatenate([np.stack([x.reshape(-1) for x in q] + [np.ones(q[0].size)], 1) for q in arrs]).astype(np.float32).ravel())
    attr("MatA", [[g.attr[k] for k in KEY[:3]] for g in gs]); attr("Curv", [(np.clip(curvature(g.P, .04) / 24 + .5, 0, 1), np.clip(curvature(g.P, .11) / 12 + .5, 0, 1), g.attr['scr']) for g in gs]); C.objects.link(bpy.data.objects.new("HIGH_" + grp, me)); nv += len(V)
print("tong dinh", nv, "giay", round(time.time() - t0)); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=T + "/Giao_High.blend", compress=False)
