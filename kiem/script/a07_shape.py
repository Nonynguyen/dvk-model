"""A07 - hinh dang chung cua kiem (chi numpy, don vi cm). LOW va HIGH cung lay mau tu day nen luon trung be mat.
s = khoang cach tu goc luoi ve mui; z = s + S0 (goc toa do = diem nam). Dang va kich thuoc khoa theo v2."""
import numpy as np
S0, TIP, END = 14.4, 113.0, -28.6
GRIP_R, PITCH = 1.80, 16.0
I = np.interp


def K(pts):
    a = np.array(pts, float)
    return a[:, 0], a[:, 1]


W = K([(-2, 2.5), (0, 2.6), (1.2, 2.85), (2.6, 3.65), (4.75, 5.55), (5.15, 5.55), (8.0, 3.75), (9.6, 3.25), (16, 3.02), (30, 2.72),
       (43, 2.48), (57, 2.26), (77, 1.88), (91, 1.64), (103, 1.34), (109, .78), (TIP, 0)])
Gk = K([(-2, 1.5), (0, 1.55), (1.2, 1.7), (2.6, 2.2), (4.75, 3.05), (5.15, 3.05), (8.0, 2.2), (9.6, 1.72), (16, 1.45), (30, 1.14),
        (43, 1.02), (77, .82), (103, .55), (109, .25), (TIP, .04)])
Tk = K([(-2, .62), (5, .62), (9.6, .55), (43, .46), (103, .30), (109, .2), (TIP, .05)])
Dk = K([(-2, .20), (30, .18), (43, .13), (103, .08), (109, 0), (TIP, 0)])


def f(k, s):
    """Noi suy tron tung doan; giu goc nhon that o ngac luoi (s = 4.75 va 5.15). Dk, Tk noi suy tuyen tinh."""
    s = np.asarray(s, float)
    if k is Dk or k is Tk or not any(k is q for q in (W, Gk)):
        return np.interp(s, *k)
    x, y = k                                           # duong vien v2, chi bo tron nhe cac goc (+-0,6 cm) ngoai hai goc ngac
    r = np.minimum(.6, np.minimum(np.abs(s - 4.75), np.abs(s - 5.15))) * ((s < 4.75) | (s > 5.15)) * np.clip((105 - s) / 4, 0, 1)
    out = sum(np.interp(s + r * t, x, y) for t in np.linspace(-1, 1, 9)) / 9
    return out



def blade_knots(s):
    """5 diem nua tiet dien tu giua ra canh: x, y (theo hang s)."""
    s = np.atleast_1d(np.asarray(s, float))
    w, g, T, d = f(W, s), f(Gk, s), f(Tk, s), f(Dk, s)
    return (np.stack([0 * w, g * .8, g, (w + g) / 2, w], 1), np.stack([T - d, T - d, T, T * .56, 0 * w], 1))


def blade_y(x, s):
    """Cao do be mat luoi, x mang (n,m) theo tung hang s (n)."""
    kx, ky = blade_knots(s)
    return np.stack([np.interp(np.abs(x[i]), kx[i], ky[i]) for i in range(len(kx))])


def cub(xs, ys, x):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    m = np.gradient(ys, xs)
    x = np.asarray(x, float)
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    h = xs[i + 1] - xs[i]
    t = np.clip((x - xs[i]) / h, 0, 1)
    return (2 * t**3 - 3 * t**2 + 1) * ys[i] + (t**3 - 2 * t**2 + t) * h * m[i] + (-2 * t**3 + 3 * t**2) * ys[i + 1] + (t**3 - t**2) * h * m[i + 1]


A = np.array([  # x mep tren, s mep tren, s mep duoi, nua day, do xien, do lom
    (1.6, -6.45, -1.9, 1.15, 0, .0), (3.0, -6.45, -1.95, 1.1, 0, .2), (4.4, -6.4, -2.15, 1.0, 0, .22), (5.8, -6.38, -2.2, .95, 0, .22),
    (7.2, -6.32, -2.0, .95, .15, .22), (8.6, -6.25, -1.55, .97, .5, .22), (10.2, -6.14, -.75, 1.0, 1.1, .22),
    (11.8, -6.02, .25, 1.04, 1.8, .22), (13.0, -5.92, 1.0, 1.06, 2.3, .22), (13.55, -5.87, 1.2, 1.06, 2.5, .22),
    (13.68, -5.86, 1.24, 1.06, 2.55, 0), (14.15, -5.8, 1.32, .88, 2.7, 0)])
ARM_ROWS = [1.6, 3.0, 4.4, 5.8, 7.2, 8.2, 9.1, 10.0, 10.9, 11.8, 12.5, 13.1, 13.55, 13.68, 14.15]
RIM = (.22, .68, .80)


def arm(xr, c):
    """xr: (n,) toa do mep tren; c: (m,) tham so ngang 0..7 (8 not bien dang). Tra X, s, y kich thuoc (n,m)."""
    xr, c = np.asarray(xr, float), np.asarray(c, float)
    zt, zb, sh = (cub(A[:, 0], A[:, i], xr) for i in (1, 2, 4))
    h, d = np.where(xr < 13, cub(A[:-3, 0], A[:-3, 3], np.minimum(xr, 13)), I(xr, A[:, 0], A[:, 3])), I(xr, A[:, 0], A[:, 5])
    sh = np.maximum(sh, 0) * (xr > 5.8)
    H = zb - zt
    a, b, e = RIM
    zk = np.stack([0 * H, 0 * H + a, 0 * H + b, 0 * H + e, H - e, H - b, H - a, H], 1)
    yk = np.stack([h * .6, h, h, h - d, h - d, h, h, h * .6], 1)
    j = np.clip(c.astype(int), 0, 6)
    t = c - j
    dz, y = zk[:, j] * (1 - t) + zk[:, j + 1] * t, yk[:, j] * (1 - t) + yk[:, j + 1] * t
    return xr[:, None] - sh[:, None] * np.clip(dz / H[:, None], 0, 1) ** 1.2, zt[:, None] + dz, y


BX = K([(-7.6, 1.95), (-6.5, 2.6), (-4.8, 3.0), (-3, 2.85), (-1.4, 2.4), (-.2, 1.72), (.9, .42)])
BY = K([(-7.6, 1.95), (-6.5, 2.1), (-4.8, 2.0), (-3, 1.65), (-1.4, 1.25), (-.2, .92), (.9, .58)])
HOLE = (1.20, -1.12)     # hai hoc tron, nam ngay duoi mep canh chan tay
bump = lambda q: np.clip(1 - q, 0, 1) ** 2 * (1 + 2 * np.clip(q, 0, 1))     # 1 o tam -> 0 o q=1, tron


def boss_macro(x, s):
    """Khoi lon cua khoi giua: hai hoc tron, song giua, hai canh la vat cheo."""
    ax = np.abs(x)
    q = np.hypot(ax - HOLE[0], s - HOLE[1])
    m = -.40 * bump(q / .74) + .16 * np.exp(-((q - .80) / .17) ** 2)
    stem = np.exp(-(ax / .38) ** 2) * np.clip((s + 5.2) / 1.2, 0, 1) * np.clip((1.2 - s) / .8, 0, 1)
    m = m + .30 * stem
    m = m + .22 * np.exp(-((ax - 1.75 * np.clip((-3.9 - s) / 3.4, 0, 1)) / .36) ** 2) * np.clip((s + 7.6) / .8, 0, 1) * np.clip((-3.4 - s) / .8, 0, 1)
    return m


def boss(th, s):
    """th (m,) goc 0..2pi, s (n,). Tra X, Y, s (n,m)."""
    bx, by = cub(*BX, s), cub(*BY, s)
    X, Y = bx[:, None] * np.cos(th)[None], by[:, None] * np.sin(th)[None]
    S_ = np.repeat(np.asarray(s, float)[:, None], len(th), 1)
    k = np.clip(np.abs(np.sin(th)) * 1.6, 0, 1)[None]
    fade = np.clip((.9 - S_) / .5, 0, 1) * np.clip((S_ + 7.6) / .4, 0, 1)
    return X, Y + np.sign(np.sin(th))[None] * boss_macro(X, S_) * k * fade, S_


def env(z):
    return I(z, [-24.3, -14, -6.5, 4.5, 9], [1.95, 2.04, GRIP_R, GRIP_R, 1.88])


def strand(loc):
    """Ban kinh tuong doi theo goc trong mot soi (-60..60 do)."""
    a = np.radians(loc)
    return .51 * np.cos(a) + np.sqrt(np.maximum(.49 ** 2 - (.51 * np.sin(a)) ** 2, 0))


GRIP_Z = (END + 4.3, S0 - 6.6)
PC, PRX, PRZ = END + 2.4, 3.05, 2.4


def pommel_lobe(a, b):
    """goc a, vi do b -> (ban kinh tuong doi, toa do trong mui -1..1)."""
    ph = 5 * a + .35 * np.sin(2 * b)
    lob = np.abs(np.cos(ph)) ** .7
    q = (ph / np.pi + .5) % 1 - .5                    # 0 = dinh mui (|cos|=1)
    return .78 + .22 * lob * np.minimum(1, 1.6 * np.cos(b)), q * 2


def pommel(a, b):
    r, q = pommel_lobe(a, b)
    R = PRX * r * np.maximum(np.cos(b), 0) ** .85
    return R * np.cos(a), R * np.sin(a), PC + PRZ * np.sin(b), q


COLLAR = [(-24.6, 1.95), (-24.3, 2.25), (-23.95, 2.25), (-23.7, 2.07), (-23.4, 2.15), (-23.1, 1.85)]
HORN = [(-5.6, 4.6, 1.0, 62), (-6.35, 4.0, .95, 60), (-7.0, 3.05, .88, 55), (-8.0, 2.45, .72, 46), (-9.2, 2.08, .5, 33), (-10.1, 1.92, .28, 18), (-10.7, 1.94, .01, 1)]


def horn(row, c):
    """Sung om can phia +X. row 0..6, c 0..6 (7 diem tiet dien)."""
    T = np.array(HORN)
    n = np.arange(len(T))
    row, c = np.asarray(row, float), np.asarray(c, float)
    s, xo, yh, a = (np.interp(row, n, T[:, i]) for i in range(4))
    rg = env(S0 + s)
    xo = np.maximum(xo, rg + .06 + .1 * np.clip(6 - row, 0, 1))
    ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a))
    e = np.clip(row - 5, 0, 1)                         # mui sung chum ve mot diem
    ri, ro, xo = rg * .78 * (1 - e) + (rg + .06) * e, (rg + .1) * (1 - e) + (rg + .06) * e, xo * (1 - e) + (rg + .06) * e
    px = np.stack([ri * ca, ro * ca, xo * (.94 + .06 * e), xo, xo * (.94 + .06 * e), ro * ca, ri * ca], 1)
    py = np.stack([-ri * sa, -ro * sa, -yh * .7, 0 * yh, yh * .7, ro * sa, ri * sa], 1)
    j = np.clip(c.astype(int), 0, 5)
    t = c - j
    return px[:, j] * (1 - t) + px[:, j + 1] * t, py[:, j] * (1 - t) + py[:, j + 1] * t, np.repeat(s[:, None], len(c), 1)


LEAF = [(-5.5, 5, -.1), (-6.5, 40, .42), (-7.2, 30, .34), (-8.0, 17, .25), (-8.9, .5, .08)]


def leaf(row, c):
    """La ngan mat truoc (+Y). c 0..4."""
    T = np.array(LEAF)
    n = np.arange(len(T))
    s, a, e = (np.interp(row, n, T[:, i]) for i in range(3))
    rg, a = env(S0 + s), np.radians(a)
    r = np.stack([rg * .7, rg + e * .6, rg + e, rg + e * .6, rg * .7], 1)
    q = np.array([-1, -1, 0, 1, 1.])
    px, py = r * np.sin(a[:, None] * q), r * np.cos(a[:, None] * q)
    c = np.asarray(c, float)
    j = np.clip(c.astype(int), 0, 3)
    t = c - j
    return px[:, j] * (1 - t) + px[:, j + 1] * t, py[:, j] * (1 - t) + py[:, j + 1] * t, np.repeat(s[:, None], len(c), 1)
