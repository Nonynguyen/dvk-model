"""A07 buoc 1 (python he thong + PIL): ve ban do do cao hoa van (cm) va mat na vat lieu cho HIGH.
python a07_01_ornament.py <thu muc tam>   -> orn_arm.npz, orn_boss.npz, orn_blade.npz + anh xem truoc"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a07_shape as sh
OUT = sys.argv[1]
pi = np.pi


def catmull(p, n=8):
    p = np.asarray(p, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    o = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = q[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(o + [p[-1:]])


class Map:
    """Luoi (hang = s, cot = x). H: do cao them; gold/ground/silver: mat na 0..1; D: khoang cach toi hoa van (luoi tho)."""
    def __init__(m, x0, x1, s0, s1, ppc):
        m.x0, m.s0, m.ppc = x0, s0, ppc
        m.nx, m.ns = int((x1 - x0) * ppc) + 1, int((s1 - s0) * ppc) + 1
        m.x = x0 + np.arange(m.nx) / ppc
        m.s = s0 + np.arange(m.ns) / ppc
        m.H = np.zeros((m.ns, m.nx), np.float32)
        m.gold, m.silver = np.zeros_like(m.H), np.zeros_like(m.H)
        m.cx, m.cs = np.meshgrid(m.x[::6], m.s[::6])
        m.D = np.full(m.cx.shape, 9., np.float32)

    def stroke(m, pts, w0, w1=None, h=.16, vein=0, silver=False, mid=None, cap=1.0):
        """Net tron noi: be rong thon tu w0 -> (mid) -> w1; vein: ranh gan giua."""
        p = np.asarray(pts, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        t = L / max(L[-1], 1e-6)
        w1 = w0 if w1 is None else w1
        w = np.interp(t, [0, 1], [w0, w1]) if mid is None else np.interp(t, [0, .45, 1], [w0, mid, w1])
        pad = w.max() + 2 / m.ppc
        i0, i1 = np.searchsorted(m.x, [p[:, 0].min() - pad, p[:, 0].max() + pad])
        j0, j1 = np.searchsorted(m.s, [p[:, 1].min() - pad, p[:, 1].max() + pad])
        def dist(X, S):
            best = np.full(X.shape, 1e3, np.float32)
            real = np.full(X.shape, 1e3, np.float32)
            for k in range(len(p) - 1):
                a, d = p[k], p[k + 1] - p[k]
                u = np.clip(((X - a[0]) * d[0] + (S - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
                r = np.hypot(X - a[0] - u * d[0], S - a[1] - u * d[1])
                ww = w[k] + (w[k + 1] - w[k]) * u
                best = np.minimum(best, r / np.maximum(ww, 1e-3))
                real = np.minimum(real, r - ww)
            return best, real
        if i1 > i0 and j1 > j0:
            X, S = np.meshgrid(m.x[i0:i1], m.s[j0:j1])
            q, real = dist(X, S)
            prof = np.sqrt(np.clip(1 - q**2, 0, 1)) ** cap
            if vein:
                prof = prof * (1 - vein * np.exp(-(q / .16) ** 2))
            m.H[j0:j1, i0:i1] = np.maximum(m.H[j0:j1, i0:i1], h * prof)
            cov = np.clip(.5 - real * m.ppc, 0, 1)
            tgt = m.silver if silver else m.gold
            tgt[j0:j1, i0:i1] = np.maximum(tgt[j0:j1, i0:i1], cov)
        m.D = np.minimum(m.D, dist(m.cx, m.cs)[1])

    def bead(m, x, s, r, h=.2, rs=None, silver=False):
        rs = rs or r
        X, S = np.meshgrid(m.x, m.s) if False else (m.x[None], m.s[:, None])
        q = np.sqrt(((X - x) / r) ** 2 + ((S - s) / rs) ** 2)
        m.H = np.maximum(m.H, (h * np.sqrt(np.clip(1 - q**2, 0, 1))).astype(np.float32))
        cov = np.clip((1 - q) * min(r, rs) * m.ppc + .5, 0, 1).astype(np.float32)
        if silver:
            m.silver = np.maximum(m.silver, cov); m.gold = np.minimum(m.gold, 1 - cov)
        else:
            m.gold = np.maximum(m.gold, cov)
        m.D = np.minimum(m.D, np.hypot(m.cx - x, m.cs - s) - (r + rs) / 2)

    def volute(m, x, s, r, turns, a0, sgn, w, h=.19, leaves=5, tail=None, seed=0):
        """Cuon xoan oc thon dan vao mat, hat tron o tam, la cong moc ra phia ngoai."""
        rg = np.random.default_rng(seed)
        if tail is not None:                           # day leo tiep tuyen voi vong ngoai
            q = np.asarray(tail[-1], float) - [x, s]; D = np.hypot(*q)
            a0 = np.arctan2(q[1], q[0]) + sgn * np.arccos(min(1, r / D))
        n = int(26 * turns) + 6
        t = np.linspace(0, 1, n)
        R = r * (1 - t) ** .85 * .84 + r * .16
        a = a0 + sgn * 2 * pi * turns * t
        P = np.stack([x + R * np.cos(a), s + R * np.sin(a)], 1)
        if tail is not None:
            T = catmull(np.vstack([np.asarray(tail, float), P[0], P[3]]), 8)[:-8]
            P = np.vstack([T, P])
        m.stroke(P, w * .75, w * .45, h, vein=.32, mid=w)
        m.bead(x, s, r * .20 + .03, h * 1.25)
        for k in range(leaves):
            b = a0 + sgn * 2 * pi * (.05 + .85 * k / max(leaves, 1))
            tt = (.05 + .85 * k / max(leaves, 1)) / turns
            rr = r * (1 - tt) ** .85 * .84 + r * .16
            o = np.array([x + rr * np.cos(b), s + rr * np.sin(b)])
            nrm, tan = np.array([np.cos(b), np.sin(b)]), sgn * np.array([-np.sin(b), np.cos(b)])
            ln = r * rg.uniform(.42, .58)
            m.stroke(catmull([o, o + nrm * ln * .45 - tan * ln * .25, o + nrm * ln * .95 - tan * ln * .75, o + nrm * ln * .85 - tan * ln * 1.15], 5), w * .75, w * .22, h * .82, vein=.3, mid=w * .8)

    def fill(m, region, big=.34, small=.095, seed=1, h=.15, limit=400, flow=None, sg=None):
        """Lap kin: diem trong rong nhat -> cuon nho; hep hon -> la hoac hat. region: ham (x,s)->khoang cach vao trong bien (cm)."""
        rg = np.random.default_rng(seed)
        inside = region(m.cx, m.cs)
        for it in range(limit):
            C = np.minimum(m.D, inside)
            j = np.unravel_index(np.argmax(C), C.shape)
            c = C[j]
            if c < small:
                break
            x, s = m.cx[j], m.cs[j]
            if c > big:
                r = min(c * .80, .62)
                a0 = rg.uniform(0, 2 * pi)
                m.volute(x, s, r, 1.35, a0, sg or rg.choice([-1, 1]), r * .24 + .02, h, leaves=0, seed=it)
            elif c > .17:                              # la doi cong
                a = rg.uniform(0, 2 * pi) if flow is None else flow(x, s) + rg.uniform(-.45, .45); d = np.array([np.cos(a), np.sin(a)]); e = np.array([-d[1], d[0]])
                o = np.array([x, s])
                m.stroke(catmull([o - d * c * 1.0, o + e * c * .25, o + d * c * .95 - e * c * .25], 6), .03, .02, h * .85, vein=.35, mid=c * .5)
            else:
                m.bead(x, s, c * .62, h * .75)
        return it


def mirror(m):
    for k in ("H", "gold", "silver"):
        a = getattr(m, k); a = np.where(m.x[None] >= 0, a, 0)
        setattr(m, k, np.maximum(a, a[:, ::-1]))


def poly_in(poly):
    """ham khoang cach co dau (duong o trong) toi da giac."""
    P = np.asarray(poly, float); Q = np.roll(P, -1, 0)
    def g(X, S):
        d = np.full(X.shape, 1e3); ins = np.zeros(X.shape, bool)
        for a, b in zip(P, Q):
            e = b - a
            u = np.clip(((X - a[0]) * e[0] + (S - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
            d = np.minimum(d, np.hypot(X - a[0] - u * e[0], S - a[1] - u * e[1]))
            c = (a[1] > S) != (b[1] > S)
            with np.errstate(divide='ignore', invalid='ignore'):
                ins ^= c & (X < (b[0] - a[0]) * (S - a[1]) / (b[1] - a[1]) + a[0])
        return np.where(ins, d, -d)
    return g


def save(m, name, extra=None):
    d = dict(H=m.H, gold=m.gold, silver=m.silver, x0=m.x0, s0=m.s0, ppc=m.ppc)
    d.update(extra or {})
    np.savez(f"{OUT}/orn_{name}.npz", **d)
    gy, gx = np.gradient(m.H, 1 / m.ppc)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.clip(n @ (np.array([-.5, -.6, .62])), 0, 1)[..., None]
    c = np.where(m.gold[..., None] > .5, [235, 208, 150], [60, 46, 36]); c = np.where(m.silver[..., None] > .5, [190, 196, 220], c)
    Image.fromarray(np.clip(c * (.25 + 1.0 * l), 0, 255).astype(np.uint8)).save(f"{OUT}/orn_{name}.png")


# ================================================================ CANH CHAN TAY
def make_arm():
    m = Map(0, 15, -7, 2, 80)
    xr = np.linspace(2.2, 13.6, 90)
    X, S, _ = sh.arm(xr, np.array([3., 4.]))
    rec = np.vstack([np.c_[X[:, 0], S[:, 0]], np.c_[X[::-1, 1], S[::-1, 1]]])
    inside = poly_in(rec)
    XX, SS = np.meshgrid(m.x, m.s)
    ins = inside(XX, SS)
    # chi noi thu hai chay sat vien
    q = np.abs(ins - .13) / .065
    m.H = np.maximum(m.H, (.15 * np.sqrt(np.clip(1 - q**2, 0, 1))).astype(np.float32)); m.gold = np.maximum(m.gold, (np.clip((1 - q) * 4 + .5, 0, 1)).astype(np.float32))
    reg = lambda x, s: inside(x, s) - .21
    # o bac: vien kep uon luon
    ob = np.array([(4.75, -4.1), (5.25, -4.75), (6.0, -4.9), (6.6, -5.1), (7.6, -4.95), (8.8, -4.75), (8.45, -4.1), (8.75, -3.35), (7.9, -3.1), (7.0, -3.35), (6.0, -3.4), (5.2, -3.5)])
    obs = catmull(np.vstack([ob, ob[:1]]), 8)
    dp = poly_in(obs)(XX, SS)
    m.silver = (np.clip(dp * m.ppc + .5, 0, 1)).astype(np.float32)
    m.H = np.maximum(m.H, np.where(dp > 0, .05 + .015 * np.sin(XX * 9 + 2 * np.sin(SS * 5)) * 0, 0).astype(np.float32))
    for q in ([(5.3, -4.2), (6.0, -4.55), (6.7, -4.1), (7.4, -3.75), (8.2, -4.0)], [(6.9, -4.6), (7.5, -4.25), (8.3, -4.45)], [(5.15, -3.85), (5.75, -3.72), (6.35, -3.95)]):
        m.stroke(catmull(q, 7), .03, .02, .10, mid=.09, vein=.3, silver=True)     # cham nhe trong o bac
    m.stroke(obs, .12, .12, .22)
    big = m.D.copy(); big[poly_in(obs)(m.cx, m.cs) > -.1] = -1; m.D = big
    # day leo chinh tu goc trong ra hai mau canh, roi cac cuon lon (vi tri doc tu anh 205900/205958)
    m.stroke(catmull([(2.6, -5.55), (3.8, -5.75), (5.2, -5.55), (6.6, -5.62), (8.3, -5.42), (9.6, -5.55), (11.2, -5.62), (12.9, -5.35)], 8), .07, .06, .16, mid=.12, vein=.25)
    m.stroke(catmull([(2.7, -2.75), (4.2, -2.85), (5.8, -2.82), (7.2, -2.68), (8.4, -2.25), (9.2, -1.6)], 8), .08, .06, .16, mid=.12, vein=.25)
    m.volute(11.35, -4.35, .98, 1.75, np.radians(200), 1, .20, .21, 6, tail=[(8.95, -3.55), (9.6, -3.15), (10.6, -3.12)], seed=3)
    m.volute(9.72, -4.72, .52, 1.4, np.radians(30), -1, .14, .19, 4, tail=[(10.35, -3.6), (10.42, -4.2)], seed=4)
    m.volute(10.2, -1.95, 1.0, 1.75, np.radians(80), -1, .20, .21, 6, tail=[(12.35, -3.1), (12.1, -2.0), (11.45, -.95)], seed=5)
    m.volute(3.7, -4.35, .74, 1.6, np.radians(300), 1, .17, .21, 5, tail=[(4.5, -3.05), (3.6, -3.1), (2.75, -3.6)], seed=7)
    m.stroke(catmull([(11.9, -1.5), (11.75, -.6), (11.2, .2), (10.95, .5)], 6), .05, .04, .19, mid=.19, vein=.35)
    n = m.fill(reg, seed=11, small=.105, flow=lambda x, s: np.arctan2(.35 * (s + 3.6), 1) + (0 if x < 6 else .5 * np.sin(x * 1.7)))
    keep = np.clip((ins + .06) * m.ppc + .5, 0, 1); m.H *= keep; m.gold *= keep
    # nen dot tron nho (punch) giua hoa van
    r2 = np.random.default_rng(2)
    m.H[(m.gold < .3) & (m.silver < .3)] *= .0
    pit = np.zeros_like(m.H); gx, gs = np.meshgrid(np.arange(0, m.nx, 9), np.arange(0, m.ns, 9)); gx = gx + (gs // 9 % 2) * 4
    for dx in range(-3, 4):
        for ds in range(-3, 4):
            v = max(0, 1 - np.hypot(dx, ds) / 3.4)
            a, b = np.clip(gs + ds, 0, m.ns - 1), np.clip(gx + dx, 0, m.nx - 1)
            pit[a, b] = np.maximum(pit[a, b], v)
    m.H -= (.022 * pit * (1 - np.clip(m.gold + m.silver, 0, 1)) * (ins > 0)).astype(np.float32)
    ground = np.clip(ins * m.ppc + .5, 0, 1) * (1 - np.clip(m.gold + m.silver, 0, 1))
    # ngoai long lom: vien lon -> vang; ranh chi giua vien
    rim = ins < 0
    m.gold[rim] = 1
    q = np.abs(ins + .36) / .045
    m.H -= (.05 * np.clip(1 - q**2, 0, 1)).astype(np.float32)
    save(m, "arm", dict(ground=ground.astype(np.float32)))
    print("arm fill", n)


# ================================================================ KHOI GIUA
def make_boss():
    m = Map(-3.4, 3.4, -8, 1.2, 80)
    XX, SS = np.meshgrid(m.x, m.s)
    bx = sh.cub(*sh.BX, m.s)[:, None]
    for sg in (1, -1):
        M = lambda p: [(sg * a, b) for a, b in p]
        # dai cheo tu hai vai chum xuong song giua, vien doi
        m.stroke(catmull(M([(1.95, -7.5), (1.45, -6.4), (.8, -5.1), (.22, -3.9), (.10, -2.4), (.12, -.6), (.02, .7)]), 8), .12, .07, .17, mid=.2, vein=.4)
        m.stroke(catmull(M([(.95, -7.5), (.75, -6.7), (.35, -5.9), (0, -5.35)]), 8), .07, .05, .13, mid=.12, vein=.3)
        # vien cuon om hoc tron
        m.volute(sg * sh.HOLE[0], sh.HOLE[1], .80, .92, np.radians(125 if sg > 0 else 55), sg, .15, .17, 0)
        # hai cuon lon doi xung chong nhau, day leo moc tu song giua (khong xep la ngang: trong nhu dot bung con trung)
        m.volute(sg * 1.36, -3.72, .74, 1.6, 0, sg, .17, .19, 5, tail=[(sg * .22, -2.1), (sg * .50, -2.75)], seed=21)
        m.volute(sg * 1.78, -5.45, .50, 1.5, 0, -sg, .14, .17, 4, tail=[(sg * 2.35, -3.9), (sg * 2.42, -4.6)], seed=22)
    m.bead(0, .72, .3, .2)
    for b in (-4.75, -4.35): m.bead(0, b, .11, .13)
    # hai hoc: khong lap hoa van, hat bac nho o day
    hole = np.hypot(np.abs(XX) - sh.HOLE[0], (SS - sh.HOLE[1])) < .62
    m.H[hole] = 0; m.gold[hole] = 0
    m.silver[hole] = 1                                    # long hoc bac toi, khong co hat (tranh giong con mat)
    ch = np.hypot(np.abs(m.cx) - sh.HOLE[0], m.cs - sh.HOLE[1]) - .82
    bxc = np.interp(m.cs[:, 0], m.s, bx[:, 0])[:, None]
    m.fill(lambda x, s: np.minimum(np.minimum(np.minimum(bxc * .97 - np.abs(x), ch), np.minimum(s + 7.4, .5 - s)), x), big=.36, small=.12, seed=5, h=.12, sg=-1, flow=lambda x, s: np.arctan2(-.5, .9) if s < -3 else np.arctan2(.6, .7))
    mirror(m)
    ground = 1 - np.clip(m.gold + m.silver, 0, 1)
    save(m, "boss", dict(ground=ground))


# ================================================================ GOC LUOI, KHUNG MUI MAC, KY TU
GLYPH = [  # x -1..1, y 0..1 (doc luoi). Chu sang tac: anh concept khong doc duoc ky tu that
    [[(.75, -.08), (.2, .12), (-.55, .45), (-.35, .8), (.35, .72), (.6, .42), (.1, .3)], [(-.75, .95), (.0, 1.0), (.8, .82)]],
    [[(-.8, .0), (.1, .1), (.65, .4), (.2, .7), (-.6, .62)], [(.8, .62), (.45, .9), (-.5, 1.06)]],
    [[(.85, .02), (-.1, .2), (-.7, .62), (-.1, .98), (.7, .8)], [(-.85, .1), (-.25, .3)], [(.15, .48), (.8, .42)]],
    [[(-.8, .05), (-.2, .4), (.75, .5), (.35, .15), (-.3, .45), (-.6, .85), (.1, 1.05), (.8, .92)]],
    [[(.8, .0), (.35, .4), (-.75, .55)], [(.75, .5), (.1, .72), (-.7, 1.05)], [(-.7, .1), (-.35, .25)]],
    [[(-.75, .0), (.55, .22), (.6, .55), (-.4, .6), (-.7, .85), (.0, 1.04), (.8, .95)]],
    [[(.8, .1), (.0, .0), (-.7, .25), (-.2, .55), (.6, .5)], [(-.8, .72), (.0, .78), (.75, 1.05)]],
]


def make_blade():
    m = Map(-6, 6, -2.2, 44, 60)
    XX, SS = np.abs(m.x)[None], m.s[:, None]
    Lk = sh.K([(-2.2, 1.45), (.5, 1.5)] + [(s, float(sh.f(sh.Gk, s))) for s in (1.2, 2.6, 4.75, 5.15, 8, 9.6, 16, 23, 30)] + [(34, .88), (37.5, .52), (40.6, .0)])
    Bk = sh.K([(-2.2, .4), (2.6, .42), (5, .55), (8, .48), (10, .42), (30, .33), (38, .3), (41, .3)])
    L, B = sh.f(Lk, m.s)[:, None], sh.f(Bk, m.s)[:, None]
    d = (L + .10) - XX                                    # khoang cach vao trong tu mep ngoai khung
    top = SS - .75
    slope = np.sqrt(1 + np.gradient(L[:, 0], m.s) ** 2)[:, None]
    dn = np.where(SS < 40.6, d / slope, -1)
    inn = np.clip(dn, -9, None)
    band = (inn > 0) & (inn < B + .1)
    prof = lambda c, w, h: h * np.sqrt(np.clip(1 - ((inn - c) / w) ** 2, 0, 1))
    H = np.maximum(np.maximum(prof(.12, .13, .15), prof(B - .02, .10, .13)), np.where(band, .055, 0))
    m.H = H.astype(np.float32)
    m.gold = (np.clip(inn * m.ppc + .5, 0, 1) * np.clip((B + .09 - inn) * m.ppc + .5, 0, 1)).astype(np.float32)
    inner = lambda x, s: (np.interp(s, *Lk) + .1 - np.abs(x)) / np.interp(s[:, 0], m.s, slope[:, 0])[:, None] - np.interp(s, *Bk) - .12
    m.D = np.minimum(m.D, 9)
    # nut hoa tren dinh khien, bup sen long nhau
    def pod(c, hw, hl, n=26, k=1.7):
        t = np.linspace(-1, 1, n)
        return np.c_[hw * (1 - np.abs(t) ** k) * (1 - .16 * t), c + hl * t]
    for hw, hl, w, h in ((1.18, 2.5, .15, .2), (.72, 1.75, .11, .17)):
        p = pod(3.95, hw, hl)
        for sg in (1, -1): m.stroke(p * [sg, 1], w * .8, w * .8, h, vein=.25, mid=w)
    m.stroke([(0, 2.7), (0, 5.0)], .05, .04, .2, mid=.22, vein=.5)
    for sg in (1, -1):
        m.stroke(catmull([(0, 1.6), (sg * .3, 2.3), (sg * .42, 3.1), (sg * .2, 4.2)], 6), .06, .03, .15, mid=.1)
        m.stroke(catmull([(sg * .1, .95), (sg * .7, 1.15), (sg * 1.15, 1.7), (sg * 1.4, 2.6)], 6), .1, .04, .17, mid=.15, vein=.3)
        m.volute(sg * 1.92, 4.75, .40, 1.4, np.radians(90 if sg > 0 else 90), -sg, .11, .16, 3, tail=[(sg * 1.35, 2.9)], seed=8)
        m.volute(sg * 1.30, 6.85, .34, 1.3, np.radians(250 if sg > 0 else 290), sg, .10, .15, 2, seed=9)
        m.bead(sg * .5, 8.25, .13, .15)
        m.bead(sg * .45, 6.75, .11, .14)
    for s, r, q in ((.95, .26, .22), (7.3, .19, .42), (9.15, .18, .40), (10.5, .11, .14)): m.bead(0, s, r, .2, q)
    pp = poly_in(np.vstack([pod(3.95, 1.18, 2.5), pod(3.95, 1.18, 2.5)[::-1] * [-1, 1]]))
    n = m.fill(lambda x, s: np.minimum(np.minimum(inner(x, s), 10.2 - s), np.minimum(-pp(x, s) - .13, x)), big=.27, small=.1, seed=3, h=.13, sg=1, flow=lambda x, s: np.arctan2(1, .35 if s < 4.8 else -.35))
    mirror(m)
    # chuoi ky tu
    s, i = 11.1, 0
    order = [0, 3, 1, 5, 2, 7, 4, 6, 0, 5, 3, 2, 1, 7, 6, 4, 0, 5]
    while s < 36.2:
        hw = max(.2, float(np.interp(s + .7, *Lk) + .1 - np.interp(s + .7, *Bk) - .26))
        ln = 1.18 + .35 * hw
        for st in GLYPH[order[i % len(order)] % len(GLYPH)]:
            p = catmull(np.array(st) * [hw, ln] + [0, s], 9)
            m.stroke(p, .055, .04, .15, mid=.115 + .10 * hw, cap=.7)
            m.bead(p[0, 0], p[0, 1], .035 + .05 * hw, .13)
        s += ln + .3; i += 1
        if s < 36.2: m.bead(0, s - .15, .07, .1, .1)
    m.stroke([(0, 36.7), (0, 39.3)], .05, .02, .12, mid=.10)
    # ranh chi doc song luoi noi tiep khung
    for sg in (1, -1):
        pass
    cut = np.clip((SS + .3) * 6, 0, 1)                    # phan nam trong khoi giua: de tron
    m.H *= cut; m.gold *= cut; m.silver *= cut
    ground = np.clip((inn - B) * m.ppc, 0, 1) * (SS > .55) * (1 - np.clip(m.gold + m.silver, 0, 1))
    save(m, "blade", dict(ground=ground.astype(np.float32)))
    print("blade fill", n, "ky tu", i)


make_arm(); make_boss(); make_blade()


# ================================================================ BE MAT THEP: xuoc doc luoi, vet bua, me canh
def make_steel():
    ppc, SS_ = 40, 2
    x0, s0, wd, ln = -6, -2.2, 12, 116
    for name, seed in (("steelF", 21), ("steelB", 22)):
        rg = np.random.default_rng(seed)
        W_, H_ = int(wd * ppc), int(ln * ppc)
        im = Image.new('L', (W_ * SS_, H_ * SS_), 0); dr = ImageDraw.Draw(im)
        P = lambda x, s: ((x - x0) * ppc * SS_, (s - s0) * ppc * SS_)
        for k in range(1300):                          # xuoc manh doc luoi, vai vet cheo
            s = rg.uniform(-1, 112); w = float(sh.f(sh.W, s)); x = rg.uniform(-w, w)
            a = rg.normal(0, .045) if rg.random() < .9 else rg.uniform(-.9, .9)
            L = rg.exponential(2.6) + .5 if abs(a) < .3 else rg.uniform(.4, 1.8)
            dr.line([P(x, s), P(x + np.sin(a) * L * .5 + rg.normal(0, .01), s + np.cos(a) * L * .5), P(x + np.sin(a) * L, s + np.cos(a) * L)],
                    fill=int(rg.triangular(40, 70, 255)), width=int(rg.choice([1, 1, 1, 1, 2])))
        scr = np.asarray(im.resize((W_, H_), Image.BOX), np.float32) / 255
        def noise(cell_x, cell_s):
            g = rg.standard_normal((int(ln / cell_s) + 3, int(wd / cell_x) + 3)).astype(np.float32)
            return np.asarray(Image.fromarray(g).resize((W_, H_), Image.BICUBIC))
        dent = .0045 * noise(1.3, 1.9) + .0016 * noise(.5, .8)
        x, s = x0 + np.arange(W_) / ppc, s0 + np.arange(H_) / ppc
        def pit(cx, cs, rx, rs, d):
            i0, i1 = np.searchsorted(x, [cx - rx, cx + rx]); j0, j1 = np.searchsorted(s, [cs - rs, cs + rs])
            q = ((x[None, i0:i1] - cx) / rx) ** 2 + ((s[j0:j1, None] - cs) / rs) ** 2
            dent[j0:j1, i0:i1] -= d * np.clip(1 - q, 0, 1)
        for k in range(46):                            # vet bua nong tren mat vat
            cs = rg.uniform(10, 108); w = float(sh.f(sh.W, cs)); pit(rg.uniform(-w, w), cs, rg.uniform(.2, .5), rg.uniform(.25, .7), rg.uniform(.008, .02))
        for k in range(70):                            # me nho sat canh chem
            cs = rg.uniform(4, 111); w = float(sh.f(sh.W, cs)); pit(rg.choice([-1, 1]) * w, cs, rg.uniform(.08, .2), rg.uniform(.05, .16), rg.uniform(.010, .028))
        np.savez(f"{OUT}/orn_{name}.npz", scr=scr, dent=dent.astype(np.float32), x0=x0, s0=s0, ppc=ppc)


make_steel()
