"""Trich nguyen van bo ve hoa van cua KIEM (a07_01_ornament.py) de riu dung chung net khac."""
import numpy as np
from PIL import Image
pi = np.pi
OUT = "."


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


