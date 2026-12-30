"""A19: hinh khoi vu khi bo hoang bang mat tham so (numpy). Dung chung cho luoi LOD, UV atlas va texture.
Don vi cm, +Z len, z = 0 la mat dat (goc nhu ban mock). Moi Grid: P = fn(U, V), U ngang dao UV, V doc dao UV,
phap tuyen ngoai = dP/dU x dP/dV."""
import numpy as np
pi = np.pi
I = np.interp
ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
_LAT = np.random.default_rng(1914).random((64, 64, 64), dtype=np.float32)


_a, _b = .61, 1.07                                      # xoay luoi noise de khong lo van ngang doc
_ROT = (np.array([[np.cos(_a), -np.sin(_a), 0], [np.sin(_a), np.cos(_a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, np.cos(_b), -np.sin(_b)], [0, np.sin(_b), np.cos(_b)]])).astype(np.float32)


def noise3(p, seed=0):
    p = np.asarray(p, np.float32) @ _ROT + np.float32(seed * 7.37 + 100)
    i = np.floor(p).astype(np.int32); f = p - i; f = f * f * (3 - 2 * f)
    i0, i1 = i & 63, (i + 1) & 63
    x0, y0, z0, x1, y1, z1 = i0[..., 0], i0[..., 1], i0[..., 2], i1[..., 0], i1[..., 1], i1[..., 2]
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    L = lambda a, b, t: a + (b - a) * t
    return L(L(L(_LAT[x0, y0, z0], _LAT[x1, y0, z0], fx), L(_LAT[x0, y1, z0], _LAT[x1, y1, z0], fx), fy),
             L(L(_LAT[x0, y0, z1], _LAT[x1, y0, z1], fx), L(_LAT[x0, y1, z1], _LAT[x1, y1, z1], fx), fy), fz)


def fbm(p, scale, seed=0, n=3):
    p = np.asarray(p, np.float32) * np.asarray(scale, np.float32)
    return sum(noise3(p * 2**k, seed + k * 3) * .5**k for k in range(n)) / sum(.5**k for k in range(n))


class Grid:
    """u, v: mau LOD0; ku, kv: chi so bat buoc giu o moi LOD; lodmax: LOD cuoi cung con dung bo phan nay."""
    def __init__(g, name, mat, fn, u, v, Lu, Lv, dens=10, closed=True, ku=(), kv=(), lodmax=2, rect=None, uv=None, wind=None, drop=None, flip=False, tag=None):
        g.name, g.mat, g.fn, g.u, g.v, g.Lu, g.Lv, g.dens = name, mat, fn, np.asarray(u, float), np.asarray(v, float), Lu, Lv, dens
        g.closed, g.ku, g.kv, g.lodmax, g.rect, g.uv, g.wind, g.drop, g.flip, g.tag = closed, set(ku), set(kv), lodmax, rect or name, uv, wind, drop or (), flip, tag

    def samples(g, lod, fu, fv):
        def pick(a, keep, f, mn):
            if lod == 0: return a
            n = len(a); k = max(mn, int(round((n - 1) * f)) + 1)
            idx = set(np.round(np.linspace(0, n - 1, min(k, n))).astype(int).tolist())
            if lod == 1:
                for q in keep:                             # dua mau gan nhat ve dung dinh can giu
                    inner = [i for i in idx if 0 < i < n - 1]
                    if q in idx or not inner: continue
                    idx.discard(min(inner, key=lambda i: abs(i - q))); idx.add(q)
            return a[sorted(idx)]
        return pick(g.u, g.ku, fu, 6 if g.closed else 3), pick(g.v, g.kv, fv, 2)


# ------------------------------------------------------------------ khoi co ban
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def tube(path, rad, ref=(1, 0, 0), sq=1.0, vs=None):
    """Ong theo duong path. rad(th, v) -> ban kinh. v 0..1 theo diem path (hoac vs)."""
    path = np.asarray(path, float); vs = np.linspace(0, 1, len(path)) if vs is None else np.asarray(vs, float)
    ref = np.asarray(ref, float)
    C = lambda v: np.stack([I(v, vs, path[:, k]) for k in range(3)], -1)
    def fn(U, V):
        c = C(V); d = nrm(C(np.clip(V + .03, 0, 1)) - C(np.clip(V - .03, 0, 1)))
        e1 = nrm(ref - d * (d @ ref)[..., None]); e2 = np.cross(d, e1)
        th = 2 * pi * U; r = rad(th, V)
        return c + e1 * (r * np.cos(th))[..., None] + e2 * (r * sq * np.sin(th))[..., None]
    return fn


def revolve(c, axis, ref, prof):
    """Tron xoay: prof = [(doc truc, ban kinh)]."""
    p = np.asarray(prof, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t /= t[-1]
    c, d, e1 = (np.asarray(q, float) for q in (c, axis, ref)); e2 = np.cross(d, e1)
    def fn(U, V):
        a, r = I(V, t, p[:, 0]), I(V, t, p[:, 1]); th = 2 * pi * U
        return c + d * a[..., None] + e1 * (r * np.cos(th))[..., None] + e2 * (r * np.sin(th))[..., None]
    return fn, t


def leaf(B, xh, yh, d, L, wl, wr, thick, side, seed, bend=None, pit=.10):
    """Mot mat cua luoi: rong wl(s)/wr(s) hai ben, day thick(a, s), a = |x|/w. pit: khoi gi ro that (cm)."""
    B, xh, yh, d = (np.asarray(q, float) for q in (B, xh, yh, d))
    def fn(U, V):
        q = side * (1 - 2 * U)
        w = np.where(q >= 0, wr(V), wl(V)); a = np.abs(q)
        y = thick(a, V)
        P = B + d * (L * V)[..., None] + xh * (q * w)[..., None]
        if bend: P = P + xh * bend(L * V)[..., None]
        m = (1 - a**4) * ss(V, 0, .06)
        n = fbm(P, .55, seed + (side > 0), 2) - .5
        n2 = np.clip(.42 - fbm(P + 31, .9, seed + 5 + (side > 0), 2), 0, 1)
        y = np.maximum(y + m * (pit * 1.6 * n - pit * 9 * n2 * (y > .1)), .03 * m)
        return P + yh * (side * y)[..., None]
    return fn


knots = lambda c: (c[0] - c[2] * (1 - (c[3] if len(c) > 3 else .15)), c[0], c[0] + c[2] * (c[3] if len(c) > 3 else .7))      # canh duoi, day, canh tren


def chipw(w, chips, z0, L, seed, nib=.05):
    """Be rong mot ben luoi: gam nho lien tuc + vet me hinh chu V lech."""
    rg = np.random.default_rng(seed); k = np.linspace(0, 1, 60); n = 1 - nib * rg.random(60) ** 2
    def f(s):
        z = z0 + L * s; r = w(s) * I(s, k, n)
        for c in chips:
            r = r - c[1] * np.interp(z, knots(c), [0, 1, 0]) * np.clip(r / 1.2, 0, 1)
        return np.maximum(r, .05)
    return f


def rows(n, z0, L, chips=(), lo=0., hi=1.):
    a = list(np.linspace(lo, hi, n)); key = []
    for c in chips:
        for q in knots(c):
            s = (q - z0) / L
            if lo < s < hi: a.append(s); key.append(s)
    a = np.unique(np.round(a, 5)); out = [a[0]]
    for q in a[1:]:
        if q - out[-1] > .15 / L: out.append(q)
    a = np.array(out); return a, {int(np.argmin(np.abs(a - k))) for k in key[1::3]}


# ------------------------------------------------------------------ KIEM
UB = [0, .10, .27, .40, .5, .60, .73, .90, 1]


def sword(tag, tip, top, w0, T, cl, cr, seed, bend=0., full=True):
    L = top - tip; G = top; out = []
    w = lambda s: w0 * I(s, [0, .02, .06, .13, .22, 1], [.03, .22, .50, .70, .80, 1])
    wl, wr = chipw(w, cl, tip, L, seed), chipw(w, cr, tip, L, seed + 1)
    def th(a, s):
        t = T * (.55 + .45 * s) * I(a, [0, .70, .97, 1], [1, .80, .12, 0]) * ss(s, -.01, .08)
        return t - .16 * ss(s, .28, .40) * np.clip(1 - (a / .24) ** 2, 0, 1) ** .6           # ranh giua (fuller)
    bf = (lambda z: bend * np.maximum(0, z + tip) ** 2 / 1000)
    v, kv = rows(38, tip, L, list(cl) + list(cr))
    for sd in (1, -1):
        out.append(Grid(f"{tag}_blade{'F' if sd > 0 else 'B'}", "steel", leaf((0, 0, tip), (1, 0, 0), (0, 1, 0), (0, 0, 1), L, wl, wr, th, sd, seed, bf),
                        UB, v, 2 * w0 * 1.05, L, 19, closed=False, ku=(0, 4, 8), kv=kv, tag="blade")); out[-1].chips = [(c[0], -1, c[1], c[2]) for c in cl] + [(c[0], 1, c[1], c[2]) for c in cr]; out[-1].top = top
    dx = float(bf(L)); c = lambda x, y, z: (x + dx, y, z)
    rj = lambda sc, sd: (lambda P: 1)
    # chan tay
    X = np.array([-11.2, -11.1, -8, -5, -2.4, -1.9, 0, 1.9, 2.4, 5, 8, 11.1, 11.2]); R = np.array([0, .74, .80, .84, .95, 1.30, 1.38, 1.30, .95, .84, .80, .74, 0]); Z = -.9 * (np.abs(X) / 11) ** 2
    if not full:                                          # B: tay phai gay cut, tay trai cong len
        X = np.array([-10.6, -10.5, -8, -5, -2.4, -1.9, 0, 1.9, 2.4, 3.3, 4.0, 4.7, 4.75]); R = np.array([0, .62, .78, .84, .95, 1.30, 1.38, 1.30, .95, .86, .84, .5, 0]); Z = np.array([3.1, 3.1, 1.3, .3, 0, 0, 0, 0, 0, .1, .1, .5, .5])
    vs = np.r_[0, np.cumsum(np.maximum(np.hypot(np.diff(X), np.diff(R)), .1))]; vs /= vs[-1]
    path = np.stack([X + dx, 0 * X, G + .6 + Z], 1)
    def rg_(th_, v):
        sq = (np.abs(np.cos(th_)) ** 3.2 + np.abs(np.sin(th_)) ** 3.2) ** (-1 / 3.2)
        k = np.stack([np.cos(th_), np.sin(th_), v * 24], -1)
        return I(v, vs, R) * sq * (1 + .16 * (noise3(k * [1.1, 1.1, 1.4], seed) - .5) + (0 if full else .5 * (noise3(k * [2.2, 2.2, 1], 9) - .5) * (v > .93)))
    vg = np.unique(np.r_[vs, np.linspace(.03, .97, 9)]); vg = vg[np.r_[True, np.diff(vg) > .012]]; vg[-1] = 1
    out.append(Grid(f"{tag}_guard", "steel", tube(path, rg_, (0, 1, 0), 1, vs), np.linspace(0, 1, 13), vg, 6.4, 24 if full else 17, 17))
    if full:
        for sx in (1, -1):
            f, t = revolve((sx * 11.3, 0, G - .35), (1, 0, 0), (0, 1, 0), [(-1.5, 0), (-1.3, .75), (-.6, 1.4), (.3, 1.5), (1.05, 1.0), (1.4, 0)])
            out.append(Grid(f"{tag}_ball{'R' if sx > 0 else 'L'}", "steel", f, np.linspace(0, 1, 11), t, 8, 4.6, 15, lodmax=1))
    # chuoi quan da
    def ridge(th_, z, n):                                 # vong da xoan gop mep
        p = (z / 2.3 - th_ / (2 * pi) + n) % 1
        return .17 * np.where(p < .82, .45 + .55 * p / .82, 1 - (p - .82) / .18 * .9)
    if full:
        z0, h = G + 1, 16.4
        def rr(th_, v):
            z = z0 + h * v
            return I(v, [0, .1, .45, .85, 1], [1.38, 1.45, 1.62, 1.38, 1.42]) + ridge(th_, z, 0) + .10 * (noise3(np.stack([np.cos(th_), np.sin(th_), z * .5], -1), seed + 3) - .5)
        out.append(Grid(f"{tag}_grip", "leather", tube([(dx, 0, z0), (dx, 0, z0 + h)], rr, (1, 0, 0), .84), np.linspace(0, 1, 14), np.linspace(0, 1, 27), 9.4, h, 19))
        prof = [(-1.9, 0), (-1.95, .45), (-1.62, .72), (-1.66, 1.25), (-1.35, 2.2), (-.62, 2.88), (0, 3.0), (.62, 2.88), (1.35, 2.2), (1.66, 1.25), (1.62, .72), (1.95, .45), (1.9, 0)]
        f0, t = revolve((dx, 0, G + 20), (0, 1, 0), (0, 0, 1), prof)
        f = lambda U, V: (lambda P: P + nrm(P - [dx, 0, G + 20]) * (.22 * (fbm(P, .7, seed + 8, 2)[..., None] - .5)))(f0(U, V))
        out.append(Grid(f"{tag}_pommel", "steel", f, np.linspace(0, 1, 19), t, 15, 9.4, 15, kv=(1, 4, 6, 8, 11)))
        strips = [([(dx + 1.55, .3, G + 3.2), (dx + 2.3, .5, G + 2.6), (dx + 2.9, .8, G + .4), (dx + 2.7, 1.5, G - 3.2), (dx + 3.1, 1.6, G - 6.5)], .55)]
    else:
        tg = [(dx, 0, G + 1), (dx + .1, 0, G + 8), (dx + .25, 0, G + 13), (dx + .5, 0, G + 17.3), (dx + .75, 0, G + 18.4)]
        rt = lambda th_, v: I(v, [0, .5, .8, .93, 1], [1.05, .85, .72, .6, 0]) * (np.abs(np.cos(th_)) ** 4 + np.abs(np.sin(th_)) ** 4) ** -.25 * (1 + .25 * (noise3(np.stack([np.cos(th_), np.sin(th_), v * 9], -1), 6) - .5))
        out.append(Grid(f"{tag}_tang", "steel", tube(tg, rt, (1, 0, 0), .42, [0, .4, .69, .94, 1]), np.linspace(0, 1, 9), [0, .2, .4, .55, .69, .82, .94, 1], 5, 18, 15))
        z0, h = G + 1, 8.6
        def rr(th_, v):
            z = z0 + h * v * (1 - .22 * ss(v, .7, 1) * (.5 + .5 * np.sin(th_ * 2 + 1)))
            return I(v, [0, .5, .93, 1], [1.45, 1.6, 1.42, .8]) + ridge(th_, z, .3) + .12 * (noise3(np.stack([np.cos(th_), np.sin(th_), z * .5], -1), seed + 3) - .5)
        out.append(Grid(f"{tag}_grip", "leather", tube([(dx, 0, z0), (dx + .1, 0, z0 + h)], rr, (1, 0, 0), .84), np.linspace(0, 1, 14), np.linspace(0, 1, 16), 9.4, h, 17))
        strips = [([(dx + 1.4, 0, G + 9.2), (dx + 2.6, .4, G + 8.8), (dx + 3.4, .9, G + 6), (dx + 3.0, 1.3, G + 2), (dx + 3.6, 1.5, G - 2.5), (dx + 3.3, 1.8, G - 7)], .7),
                  ([(dx - 1.35, -.2, G + 5), (dx - 2.3, -.6, G + 4), (dx - 2.5, -1.2, G + .5), (dx - 2.2, -1.5, G - 3.5)], .5)]
    for i, (p, wd) in enumerate(strips):
        r = lambda th_, v, wd=wd: wd * np.sqrt(np.cos(th_) ** 2 + .035) * I(v, [0, .1, .8, .97, 1], [.8, 1, .85, .45, 0])
        out.append(Grid(f"{tag}_strip{i}", "leather", tube(p, r, (0, 1, 0), .30), np.linspace(0, 1, 7), np.linspace(0, 1, 9), 3, 13, 11, lodmax=1, wind=lambda U, V: .25 * V**2))
    return out


# ------------------------------------------------------------------ GO
def shards(peaks, base, seed, pw=1.25):
    """Do cao mieng gay theo goc: cac dam go nhon."""
    def h(th):
        t = (th / (2 * pi)) % 1; r = np.full(np.shape(t), base, float)
        for c, wl, wr, top in peaks:
            d = (t - c + .5) % 1 - .5
            r = np.maximum(r, base + (top - base) * np.clip(np.where(d < 0, 1 + d / wl, 1 - d / wr), 0, 1) ** pw)
        k = np.stack([np.cos(th) * 3.1, np.sin(th) * 3.1, 0 * th], -1)
        return r + (top - base) * .22 * (noise3(k, seed) - .5)
    return h


def splint(tag, axis_path, vs, rad, K0, h, z0, ucols, vrows, Lu, Lv, dens, ku=(), ref=(1, 0, 0), mat="wood", core=4., inner_rows=7, flip=1):
    """Than go gay: mat ngoai z0 -> h(th), va long gay tut xuong loi. Truc gan thang dung."""
    ax = np.asarray(axis_path, float); C = lambda z: np.stack([I(z, ax[:, 2], ax[:, 0]), I(z, ax[:, 2], ax[:, 1]), z], -1)
    def outer(U, V):
        th = 2 * pi * U; z = np.where(V < .72, z0 + (K0 - z0) * V / .72, K0 + (h(th) - K0) * (V - .72) / .28)
        r = rad(th, z)
        return C(z) + np.stack([r * np.cos(th), r * np.sin(th), 0 * z], -1)
    def inner(U, V):
        th = 2 * pi * U; ht = h(th); r = rad(th, ht) * (1 - V)
        k = np.stack([np.cos(th) * (1 - V), np.sin(th) * (1 - V), 0 * V], -1)
        z = ht + (K0 - core - ht) * ss(V, -.12, .62) + core * 1.6 * (noise3(k * 3.3, 41) - .5) * np.sin(pi * np.clip(V, 0, 1))
        return C(z) + np.stack([r * np.cos(th), r * np.sin(th), 0 * z], -1)
    return [Grid(f"{tag}_out", mat, outer, ucols, vrows, Lu, Lv, dens, ku=ku, tag="log"),
            Grid(f"{tag}_in", mat, inner, ucols, np.linspace(0, 1, inner_rows) ** 1.3, Lu * .8, max(8, Lu * .45), dens, ku=ku, tag="broken")]


def shaft_r(seed, r0=1.75):
    def f(th, z):
        k = np.stack([np.cos(th), np.sin(th), z * .06], -1)
        kn = sum(.28 * np.exp(-((z - zk) / 1.6) ** 2) * np.clip(np.cos(th - a), 0, 1) ** 2 for zk, a in ((38 + seed * 5, 1.), (92 + seed * 3, 3.6), (131, 5.2)))      # mat go
        return r0 * (1 - .0009 * np.maximum(z, 0)) * (1 + .15 * (noise3(k * 1.3, seed) - .5) + .10 * (noise3(k * [2.4, 2.4, .6], seed + 2) - .5)) + kn
    return f


def spear_head(tag, B, d, xh, seed, L=27., w0=2.7, chips=((9., .7, 1.6),)):
    B, d, xh = np.asarray(B, float), nrm(np.asarray(d, float)), np.asarray(xh, float); xh = nrm(xh - d * (xh @ d)); yh = np.cross(d, xh)
    w = lambda s: w0 * I(s, [0, .06, .16, .27, .40, .62, .82, .95, 1], [.28, .34, .80, 1, .93, .66, .36, .13, .02])
    wl, wr = chipw(w, (), 0, L, seed, .08), chipw(w, chips, 0, L, seed + 1, .08)
    th = lambda a, s: I(s, [0, .1, .3, .8, 1], [1.0, .85, .62, .32, .03]) * I(a, [0, .12, .35, .93, 1], [1, .72, .45, .10, 0])
    v, kv = rows(15, 0, L, chips)
    out = [Grid(f"{tag}_head{'F' if sd > 0 else 'B'}", "steel", leaf(B, xh, yh, d, L, wl, wr, th, sd, seed, None, .05), [0, .12, .32, .44, .5, .56, .68, .88, 1], v, 2 * w0, L, 17, closed=False, ku=(0, 4, 8), kv=kv | {3}, tag="blade") for sd in (1, -1)]
    r = lambda t, v: I(v, [0, .02, .10, .14, .55, 1], [1.9, 2.15, 2.15, 1.95, 1.5, .85]) * (1 + .10 * (noise3(np.stack([np.cos(t), np.sin(t), v * 7], -1), seed) - .5))
    out.append(Grid(f"{tag}_socket", "steel", tube([B - d * 9.5, B + d * 3.5], r, xh), np.linspace(0, 1, 11), [0, .02, .10, .14, .35, .6, .8, 1], 11, 13, 14))
    return out


def band(tag, c, r, h, seed, mat="leather", lodmax=2):
    f = lambda th, v: (r + .32 * np.sin(pi * np.clip(v, 0, 1)) ** .4 + .12 * np.sin(v * 21 + th)) * (1 + .1 * (noise3(np.stack([np.cos(th), np.sin(th), v * 3], -1), seed) - .5)) - .35 * (np.abs(v - .5) > .499)
    c = np.asarray(c, float)
    return Grid(tag, mat, tube([c - [0, 0, h / 2], c + [0, 0, h / 2]], f), np.linspace(0, 1, 11), np.linspace(0, 1, 7), 13, h * 1.3, 11, lodmax=lodmax)


def cloth_surf(ztop, H, L):
    """a: doc theo gio 0 (buoc) .. 1; b: ngang 0 (mep tren) .. 1. Gio thoi ve +X cuc bo; nep gap ru va cuon."""
    def f(a, b):
        g = np.exp(-a * 3.2)                                # gan cho buoc: vai don nep
        x = 1.5 + L * (a * .93 - .07 * a * a) - 3.2 * np.sin(6.0 * a + 2.6 * b) ** 2 * a
        z = ztop - b * H * (1 - .42 * a + .10 * np.sin(5 * a)) - L * (.05 * a + .11 * a * a) - 4.5 * np.sin(pi * np.clip(a * 1.15, 0, 1)) * b + 2.8 * np.sin(8.2 * a + 2.9 * b) * a ** .8 + 1.3 * np.sin(19 * a - 4 * b) * a
        y = 6.8 * np.sin(5.6 * a + 2.7 * b + .4) * a ** .8 + 3.1 * np.sin(12.5 * a - 5.5 * b) * np.minimum(1, a * 3) + 1.9 * np.sin(15 * b + 1) * g * np.minimum(1, a * 14) + 1.2 * np.sin(24 * a + 8 * b) * a
        return np.stack([x, y, z], -1)
    return f


def cloth(tag, ztop, H, L):
    """5 dai rong hep khac nhau, xe tu nhung cho khac nhau; mep tua va lo rach sinh tu nhieu, khong lap hinh."""
    S = cloth_surf(ztop, H, L); B_ = [0, .13, .37, .52, .80, 1]; n = 5
    ends, cuts = [.80, 1.0, .58, .90, .70], [1.0, .30, .64, .40, .52, 1.0]; tipw = [.02, .16, .30, .05, .22]; bow = [.03, -.05, .02, .06, -.03]
    # lo rach doc duong noi: (duong noi, tu a, den a, do ho trai, do ho phai, hat)
    TEAR = [(1, .13, .25, .006, .036, 3), (2, .36, .43, .034, .010, 5), (2, .50, .60, .010, .030, 6), (3, .20, .235, .016, .022, 8), (4, .27, .47, .050, .012, 11)]
    rg = np.random.default_rng(77); X = np.linspace(0, 1, 61); J = rg.normal(0, 1, (n, 2, 61)); K_ = np.random.default_rng(12).random((16, 61)); out = []
    def tear(q, a, side):
        r = 0 * a
        for i, (kk, a0, a1, wl, wr, sd) in enumerate(TEAR):
            if kk != q: continue
            t = (a - a0) / (a1 - a0); env = np.clip(np.minimum(t * 5, (1 - t) * 2.2), 0, 1) * ((t > 0) & (t < 1))
            r = r + (wl if side else wr) * env * (.45 + 1.1 * I(a, X, K_[sd + (2 if side else 0)]))
        return r
    for k in range(n):
        e, c0, c1 = ends[k], B_[k], B_[k + 1]; cc = (c0 + c1) / 2 + bow[k]; hw = (c1 - c0) / 2 * tipw[k]
        cl, cr = min(cuts[k] if k else .50, e * .82), min(cuts[k + 1] if k < n - 1 else .38, e * .82)
        def ab(U, V, k=k, e=e, c0=c0, c1=c1, cc=cc, cl=cl, cr=cr, hw=hw):
            a = V * e
            def ed(cut, edge, i, s_):
                t = np.clip((a - cut) / (e - cut), 0, 1); w = abs(edge - cc)
                j = I(a, X, J[k, i]) * .026 * ss(a, cut, cut + .05) * np.clip(w * 5, .3, 1)
                return edge + (cc + s_ * hw - edge) * (t ** 1.25 * .85 + .15 * ss(t, .2, .5)) + j * (1 - .6 * t)
            l, r = ed(cl, c0, 0, -1), ed(cr, c1, 1, 1)
            l, r = l + tear(k, a, 0) * (a < cl), r - tear(k + 1, a, 1) * (a < cr); m = (l + r) / 2; l, r = np.minimum(l, m), np.maximum(r, m)
            jag = .035 * (I(U, np.linspace(0, 1, 5), K_[k + 6][:5]) - .5) * ss(V, .86, 1)          # dau dai dut lom chom
            return a + jag, l + (r - l) * U
        for sd in (1, -1):
            def fn(U, V, ab=ab, sd=sd, k=k, c0=min(cl, cr), e=e):
                a, b = ab(U, V); P = S(a, b); q = np.clip((a - c0) / (1 - c0), 0, 1)
                fl = np.stack([-2 * q, 6.0 * q * np.sin(9 * q + k * 2.1), 5.0 * q * np.sin(7 * q + k * 1.7 + .6) - 3 * q * (k % 2)], -1)      # tung dai phan phat rieng
                curl = (U - .5) * 5 * q; return P + fl + np.stack([0 * q, curl * np.sin(6 * q + k), 0 * q], -1) + np.array([0, .10 * sd, 0])
            m = [25, 32, 19, 29, 23][k]
            out.append(Grid(f"{tag}_cloth{k}{'F' if sd > 0 else 'B'}", "cloth", fn, [0, .5, 1] if k == 0 else np.linspace(0, 1, 4), np.linspace(0, 1, m), H, L, 11, closed=False, rect=f"{tag}_cloth",
                            uv=lambda U, V, ab=ab: (lambda q: (np.clip(q[1], 0, 1), np.clip(q[0], 0, 1)))(ab(U, V)), wind=lambda U, V, ab=ab: ss(ab(U, V)[0], .02, 1.05), flip=sd < 0, tag="cloth"))
    # soi chi tua o dau dai va mep lo
    F_ = [g for g in out if g.name.endswith('F')]
    for i, (k, u_, v_, ln, dz) in enumerate(((1, .5, .97, 13, -3), (2, .1, .95, 9, -6), (3, .9, .97, 12, -2), (4, .5, .96, 10, -7))):
        a = float(v_ * ends[k]); p0 = F_[k].fn(np.array([[u_]]), np.array([[v_]])).reshape(3); pts = [p0, p0 + [ln * .4, 1.5, dz * .2], p0 + [ln * .75, -1, dz * .7], p0 + [ln, 1, dz * 1.3]]
        w0 = float(ss(np.array(a), .02, 1.05)); out.append(Grid(f"{tag}_thr{i}", "leather", tube(pts, lambda th, v: .16 * (1 - .7 * v), (0, 1, 0)), np.linspace(0, 1, 4), np.linspace(0, 1, 4), 1, 12, 8, lodmax=0, wind=lambda U, V, w0=w0: w0 + 0 * U))
    return out, (lambda U, V: S(V, U))


def cord(tag, p, wd, w=.35):
    r = lambda th, v: wd * I(v, [0, .9, 1], [1, .8, 0])
    return Grid(tag, "leather", tube(p, r, (0, 1, 0)), np.linspace(0, 1, 5), np.linspace(0, 1, 9), 1.4, 28, 11, lodmax=0, wind=lambda U, V: w * V**1.5)


def spear_a():
    TOP = 184; R = shaft_r(1)
    ax = [(0, 0, -20), (0, 0, 0), (.6, .2, 35), (1.1, .1, 75), (.7, -.4, 115), (.1, -.2, 150), (0, 0, TOP)]
    zc = np.array([p[2] for p in ax], float)
    f = tube(ax, lambda th, v: R(th, I(v, np.linspace(0, 1, 7), zc)) * I(v, [0, .03, .08], [.35, .9, 1]))
    vv = lambda z: I(z, zc, np.linspace(0, 1, 7))
    # duong tham so theo chieu dai that de texture khong gian
    fn = lambda U, V: f(U, vv(-20 + 204 * V))
    out = [Grid("SA_shaft", "wood", fn, np.linspace(0, 1, 13), np.linspace(0, 1, 27), 11.4, 204, 9.6, tag="shaft")]
    out += spear_head("SA", (0, 0, TOP), (0, 0, 1), (1, 0, 0), 31)
    out += [band("SA_band0", (.02, -.05, 171), 1.62, 6.5, 3), band("SA_band1", (.1, -.2, 146), 1.7, 5, 4, lodmax=1)]
    c, tex = cloth("SA", 173, 31, 112); out += c
    out += [cord("SA_cord0", [(1.6, .6, 146), (2.6, 1.0, 141), (3.4, .6, 132), (3.0, 1.2, 122), (4.6, 1.0, 113)], .22), cord("SA_cord1", [(-1.4, -.8, 169), (-2.0, -1.4, 162), (-1.5, -2.0, 151), (-.6, -2.4, 143)], .2)]
    return out, {"SA_cloth": tex}


def spear_b():
    """Can gay: goc con cam dat; nua tren con dinh vai tho go va guc sat than ve phia +X. Goc gay cao (62% can) nen khong thanh hinh chu N."""
    K = 124; R = shaft_r(2)
    ax = [(0, 0, -20), (0, 0, 0), (-.6, .2, 40), (-.2, .3, 90), (.4, 0, K), (.6, 0, K + 14)]
    h = shards([(.04, .13, .10, K + 5), (.33, .10, .12, K + 13), (.62, .12, .10, K + 9), (.83, .07, .08, K + 3)], K - 4, 5)
    u = np.unique(np.r_[np.linspace(0, 1, 13), .04, .33, .62, .83]); u = u[np.r_[True, np.diff(u) > .02]]
    ku = [int(np.argmin(np.abs(u - q))) for q in (.04, .33, .62)]
    out = splint("SB_low", ax, None, R, K - 4, h, -20, u, np.r_[np.linspace(0, .72, 15), .86, 1], 11.4, 150, 10, ku=ku, core=3, inner_rows=5)
    out[0].tag = "shaft"
    # nua tren: tu mieng gay toi hong mui giao
    A = np.array([2.6, .4, K + 2.0]); T_ = np.array([14.5, 5., K - 60.]); d = nrm(T_ - A); Lt = np.linalg.norm(T_ - A); Ls = Lt - 27
    Bh = A + d * Ls; R2 = shaft_r(4)
    pk = shards([(.10, .10, .12, 1.), (.45, .12, .10, .75), (.75, .09, .1, .9)], .1, 8)
    e1 = nrm(np.array([0, 1., 0]) - d * d[1]); e2 = np.cross(d, e1)
    def up(U, V):
        th = 2 * pi * U; s0 = -9 * pk(th); s = s0 + (Ls - s0) * V
        sag = .9 * np.sin(pi * np.clip(V, 0, 1)); r = R2(th, 40 + s) * .97
        return A + d * s[..., None] + e1 * (r * np.cos(th))[..., None] + e2 * (r * np.sin(th))[..., None] + np.array([0, 0, 1.]) * (-sag)[..., None]
    out.append(Grid("SB_up", "wood", up, np.linspace(0, 1, 13), np.r_[0, .08, np.linspace(.18, 1, 8)], 11.2, Ls + 5, 10, tag="shaft"))
    cap = lambda U, V: (lambda th, s0: A + d * (s0 + (3 - s0) * ss(V, -.1, .7))[..., None] + (e1 * (np.cos(th))[..., None] + e2 * (np.sin(th))[..., None]) * (R2(th, 40 + s0) * .97 * V)[..., None])(2 * pi * U, -9 * pk(2 * pi * U) * V)
    # long gay cua nua tren: tu loi (V=0) ra mep (V=1) de phap tuyen huong nguoc truc
    cap2 = lambda U, V: (lambda th: A + d * (3 + (-9 * pk(th) - 3) * ss(V, .3, 1.1) / ss(1., .3, 1.1))[..., None] + (e1 * np.cos(th)[..., None] + e2 * np.sin(th)[..., None]) * (R2(th, 40 - 9 * pk(th)) * .97 * V)[..., None])(2 * pi * U)
    out.append(Grid("SB_upcap", "wood", cap2, np.linspace(0, 1, 13), [0, .35, .7, 1], 9, 6, 10, tag="broken", lodmax=1))
    out += spear_head("SB", Bh, d, (0, 1, 0), 47, chips=((14., 1.0, 2.0), (6., .5, 1.2)))
    for i, (p, wd) in enumerate((([(1.2, 1.1, K - 8), (2.2, 1.4, K - 1), (3.8, 1.6, K - 2), (5.6, 1.7, K - 11)], .34), ([(1.6, -.6, K - 12), (2.9, -.7, K - 3), (4.2, -.4, K - 5), (6.4, -.2, K - 15)], .42), ([(.6, -1.4, K - 6), (.9, -2.4, K + 3), (1.0, -3.6, K + 9)], .3))):
        r = lambda th, v, wd=wd: wd * I(v, [0, .15, .85, 1], [.5, 1, .8, .1])
        out.append(Grid(f"SB_fiber{i}", "wood", tube(p, r, (0, 1, 0), .6), np.linspace(0, 1, 6), np.linspace(0, 1, 7), 2.2, 16, 10, lodmax=1, tag="shaft"))
    b = A + d * (Ls - 15); f = lambda th, v: 1.95 + .3 * np.sin(pi * np.clip(v, 0, 1)) ** .4 + .1 * np.sin(v * 21 + th) - .35 * (np.abs(v - .5) > .499)
    out.append(Grid("SB_band", "leather", tube([b - d * 2.6, b + d * 2.6], f, (0, 1, 0)), np.linspace(0, 1, 11), np.linspace(0, 1, 7), 13, 6.5, 11, lodmax=1))
    return out, {}


def stake_a():
    """Coc go gay: than nut doc sau, dinh toac thanh hai dam cao va vai dam thap."""
    K = 88
    ax = [(0, 0, -35), (0, 0, 0), (.8, .3, 40), (1.6, .2, 80), (2.6, 0, 110), (3.8, -.2, 146)]
    CR = [(.17, .30, .016, -30, 96), (.44, .22, .013, 5, 110), (.71, .34, .018, -30, 78), (.90, .18, .012, 30, 120)]     # goc, sau, rong, tu z, toi z
    def rad(th, z):
        t = (th / (2 * pi)) % 1; k = np.stack([np.cos(th), np.sin(th), z * .02], -1)
        r = I(z, [-35, 0, 40, 90, 140], [8.4, 8.0, 7.2, 6.7, 5.6]) * (1 + .16 * (noise3(k * 1.5, 12) - .5) + .10 * (noise3(k * [3.2, 3.2, 1.2], 15) - .5))
        for c, dep, w, a, b in CR:
            d = (t - c - .012 * np.sin(z * .06 + c * 9) + .5) % 1 - .5
            r = r * (1 - dep * np.exp(-(d / w) ** 2) * ss(z, a - 12, a + 12) * ss(-z, -b - 12, -b + 12))
        return r * (1 - .13 * np.sin(th) ** 2)
    h = shards([(.06, .15, .13, 134), (.16, .06, .05, 121), (.30, .07, .06, 104), (.43, .05, .06, 113), (.55, .13, .14, 122), (.68, .04, .05, 108), (.80, .08, .06, 117)], K, 21, .85)
    base = np.linspace(0, 1, 31); extra = [q for c, _, w, _, _ in CR for q in (c - w * 1.5, c, c + w * 1.5)] + [.06, .115, .16, .23, .30, .365, .43, .55, .64, .68, .74, .80, .86]
    u = list(extra) + [0, 1]
    for q in base:
        if min(abs(q - e) for e in u) > .013: u.append(q)
    u = np.unique(u); ku = [int(np.argmin(np.abs(u - q))) for q in (.06, .30, .55, .80, .17, .44, .71)]
    out = splint("ST", ax, None, rad, K, h, -35, u, np.r_[np.linspace(0, .72, 19), .79, .86, .93, 1], 50, 172, 8.2, ku=ku, core=9, inner_rows=9)
    return out, {}


def assets():
    A = sword("A", -22, 62, 2.95, .42, [(45, .55, 1.4), (12, .5, 1.6)], [(31, .75, 1.7), (52, .4, 1.0), (22, .35, 1.0)], 3)
    B = sword("B", -16, 57, 3.2, .42, [(20.5, .45, 1.1, .3), (43, .95, 2.6, .8), (44.9, .5, .8, .5)], [(6.5, .35, .9, .6), (30.5, 1.35, 3.4, .25), (32.6, 2.2, 3.6, .75), (51, .5, 1.3, .2)], 8, bend=.75, full=False)
    (SA, x), (SB, _), (ST, _) = spear_a(), spear_b(), stake_a()
    return {"SM_FieldSword_A": A, "SM_FieldSword_B": B, "SM_FieldSpear_A": SA, "SM_FieldSpear_B": SB, "SM_FieldStake_A": ST}, x


# ------------------------------------------------------------------ xep atlas
def atlas(AS, extra, res=2048, pad=8):
    """Moi rect: (x, y, w, h) px phan trong; quanh no co vien pad px. Xep kieu skyline, tu tim ti le lon nhat."""
    R = {}
    for gs in AS.values():
        for g in gs:
            R.setdefault(g.rect, (g.Lu * g.dens, g.Lv * g.dens, g))
    def pack(k):
        sky = [(0, 0, res)]; out = {}
        for n, (w, h, g) in sorted(R.items(), key=lambda q: (-q[1][1], -q[1][0])):
            iw, ih = max(6, int(w * k)), max(6, int(h * min(k, (res - 2 * pad) / h))); W, H = iw + 2 * pad, ih + 2 * pad; best = None
            for i, (x, y, _) in enumerate(sky):
                if x + W > res: continue
                yy = max(q[1] for q in sky if q[0] < x + W and q[0] + q[2] > x)
                if yy + H <= res and (best is None or (yy + H, x) < best[:2]): best = (yy + H, x, yy)
            if best is None: return None
            t, x, y = best; out[n] = (x + pad, y + pad, iw, ih); new = []
            for a, b, c in sky:
                if a < x: new.append((a, b, min(c, x - a)))
                if a + c > x + W: s = max(a, x + W); new.append((s, b, a + c - s))
            sky = sorted(new + [(x, t, W)])
        return out
    lo, hi = .3, 2.
    for _ in range(18):
        m = (lo + hi) / 2
        if pack(m): lo = m
        else: hi = m
    return pack(lo), lo, {n: v[2] for n, v in R.items()}


if __name__ == "__main__":
    AS, x = assets(); at, k, _ = atlas(AS, x)
    print("ti le", round(k, 3), "phu", round(sum(r[2] * r[3] for r in at.values()) / 2048**2, 3), "so dao", len(at))
    for n, gs in AS.items():
        print(n, sum(2 * (len(g.u) - 1) * (len(g.v) - 1) for g in gs), {g.name: 2 * (len(g.u) - 1) * (len(g.v) - 1) for g in gs})
