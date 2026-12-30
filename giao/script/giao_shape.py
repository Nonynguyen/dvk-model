"""GIAO - hinh dang chung (numpy, cm). LOW va HIGH cung lay mau tu day (cung cach lam voi kiem a07 va riu).
Toa do do tren models/giao/ref/thang.png (concept xoay thang, phong 3x): x tinh tu truc, y doc truc tu mui xuong. Goc = giua tay cam quan, +Z ve mui, mat truoc -Y."""
import numpy as np
PX, CY = .064, 1595.0                    # tay cam 50 px = 3,2 cm; toan dai ~247 cm
pi = np.pi; I = np.interp
wz = lambda y: (CY - np.asarray(y, float)) * PX
A = lambda *p: np.array(p, float)

# ---------------------------------------------------------------- LUOI: hang noi mep ngoai O voi truc/khe ho N
BO = A((0,30),(7,48),(12.5,75),(18,105),(33,200),(47,300),(60,400),(73,500),(85,600),(94,670),(97,700),(104,760),(114,830),(125,893),(88,891),(64,918),(49,942),(31,990))
BN = A((0,30),(0,48),(0,75),(0,105),(0,200),(0,300),(0,400),(0,500),(0,583),(9,645),(17,700),(22,742),(0,758),(0,820),(0,862),(0,900),(0,935),(0,990))
BU = np.arange(len(BO)) / (len(BO) - 1.)
CRA = A((-92,667),(-62,675),(-45,684),(-40,695),(-16.6,697)); CRB = A((-94,678),(-63,687),(-47,696),(-45,716),(-19.5,721))   # hai mep vet nut
UA, UB = 9 / 17., 10 / 17.                                    # hang ket thuc manh tren / bat dau manh duoi (nua trai)
def tab(T, u): return np.stack([I(u, BU, T[:, i]) for i in (0, 1)], -1)
def knots(w, bev=1.05, rib=.52):
    """w: be rong hang (cm) -> 5 nut ngang: canh, het vat, giua, chan gan, truc"""
    w = np.maximum(w, 1e-6); b = np.minimum(bev / w, .42); r = np.maximum(1 - rib / w, .62); return np.stack([0 * b, b, (b + r) / 2, r, 0 * b + 1], -1)
def at(K, c):
    """K (n,5), c (m,) 0..4 -> (n,m)"""
    c = np.asarray(c, float); j = np.clip(c.astype(int), 0, K.shape[-1] - 2); t = c - j; return K[..., j] * (1 - t) + K[..., j + 1] * t
def blade(u, c, side=1, piece=None):
    """side +1 phai, -1 trai; piece 'A'/'B' cua nua trai bi nut. Tra x, y(+), z cm (n,m)"""
    u = np.asarray(u, float); O, N = tab(BO, u), tab(BN, u); w = np.hypot(*(O - N).T) * PX; V = at(knots(w), c)
    X, Y = (O[:, None, i] * (1 - V) + N[:, None, i] * V for i in (0, 1))
    if piece:
        cr, uc = (CRA, UA) if piece == 'A' else (CRB, UB); ru = tab(BO, [uc])[0, 1]; q = np.asarray(c, float); tgt = I(q, range(5), cr[:, 1]) - Y[np.argmin(abs(u - uc))]
        s = 1 / 17.; f = np.clip(1 - np.abs(u - uc) / (1.0 * s), 0, 1)[:, None]; Y = Y + tgt[None] * f; O2, N2 = I(Y, BO[:14, 1], BO[:14, 0]), I(Y, BN[:, 1], BN[:, 0]); kk = np.clip(f * 5, 0, 1); X = X * (1 - kk) + (O2 * (1 - V) + N2 * V) * kk
        X = X + (I(q, range(5), -cr[:, 0])[None] - X) * np.clip(1 - np.abs(u - uc) / (.35 * s), 0, 1)[:, None]
    e = np.clip(w / 2.2, 0, 1); T = np.stack([0 * w, .34 * e, .44 * e, .52 * e, I(u, [0, 11 / 17., 12 / 17., 1], [.66, .66, .56, .56]) * e], -1)
    return side * X * PX, at(T, c), wz(Y)

# ---------------------------------------------------------------- MUI CHAN (che doi)
FO = A((30,3535),(40,3556),(56,3572),(75,3604),(62,3660),(49,3720),(35,3795),(21,3872),(12,3883),(0,3888))
FN = A((0,3535),(0,3556),(0,3580),(13,3600),(9,3640),(8,3720),(7.5,3795),(7,3858),(0,3868),(0,3888))
FU = np.arange(len(FO)) / (len(FO) - 1.)
def foot(u, c, side=1):
    u = np.asarray(u, float); O, N = (np.stack([I(u, FU, T[:, i]) for i in (0, 1)], -1) for T in (FO, FN)); w = np.hypot(*(O - N).T) * PX; V = at(knots(w, .42, .34), c)
    X, Y = (O[:, None, i] * (1 - V) + N[:, None, i] * V for i in (0, 1)); e = np.clip(w / .9, .0, 1); T = np.stack([.10 * e, .42 * e, .40 * e, .42 * e, .48 * e], -1); return side * X * PX, at(T, c), wz(Y)

# ---------------------------------------------------------------- TAM CO VIEN: canh dau, canh chan, vay hong. cap mep tren | mep duoi, nua day
WING = A((32,1028,32,1116,.95),(57,1034,50,1111,.92),(75,1041,68,1113,.85),(92,1050,84,1123,.78),(100,1055,91,1105,.74),(110,1063,101,1113,.70),(121,1056,113,1121,.62),(127,1078,126,1124,.52),(147,1104,146,1128,.36),(163,1131,163,1131,.16))
FWING = A((24,3556,44,3576,.70),(30,3532,50,3551,.66),(43,3510,60,3527,.60),(64,3490,76,3514,.50),(80,3494,89,3509,.40),(95,3488,101,3501,.28),(110,3489,110,3489,.12))
FIN = A((40,1084,28,1084,.42),(51,1100,28,1100,.40),(47,1122,28,1122,.38),(46,1145,28,1145,.38),(53,1174,28,1174,.34),(37,1190,28,1190,.32))
def plate(T, u, c, side=1, rim=.26):
    """c 0..3: mep tren, het vat, het vat, mep duoi"""
    k = np.arange(len(T)) / (len(T) - 1.); P = np.stack([I(u, k, T[:, i]) for i in range(5)], -1); w = np.hypot(P[:, 0] - P[:, 2], P[:, 1] - P[:, 3]) * PX; r = np.minimum(rim / np.maximum(w, 1e-6), .36)
    V = at(np.stack([0 * r, r, 1 - r, 0 * r + 1], -1), c); X, Y = (P[:, None, i] * (1 - V) + P[:, None, i + 2] * V for i in (0, 1)); h = P[:, 4]; k = 1 - .28 * (w < 1e-3); return side * X * PX, at(np.stack([h * .72, h * k, h * k, h * .72], -1), c), wz(Y)
def outline(T): return np.vstack([T[:, :2], T[::-1, 2:4]])

# ---------------------------------------------------------------- KHOI DAU, KHOI CHAN: tiet dien elip. y, rx px, ry cm
BODY = A((938,8,.25),(950,20,.72),(968,32,1.12),(1000,42,1.52),(1040,46,1.76),(1080,46,1.84),(1120,42.5,1.80),(1165,40,1.74),(1204,38.5,1.72),(1214,35,1.70),(1218,27,1.66))
FBODY = A((3440,27,1.72),(3452,31,1.75),(3475,40,1.80),(3505,42.5,1.74),(3535,40,1.55),(3562,33,1.24),(3582,23,.86),(3594,10,.35))
def ell(T, y):
    y = np.asarray(y, float); return spl(y, T[:, 0], T[:, 1:])
def spl(u, U, P):
    U, P, u = np.asarray(U, float), np.asarray(P, float), np.asarray(u, float); m = np.gradient(P, U, axis=0); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); h = (U[i + 1] - U[i])[..., None]; t = np.clip((u[..., None] - U[i][..., None]) / h, 0, 1)
    return (2*t**3-3*t**2+1)*P[i] + (t**3-2*t**2+t)*h*m[i] + (-2*t**3+3*t**2)*P[i+1] + (t**3-t**2)*h*m[i+1]
def surf(x, y, foot=False):
    """do nho cua be mat (cm) tai x px, y px: luoi hoac khoi"""
    T = FBODY if foot else BODY; e = ell(T, np.clip(y, T[0, 0], T[-1, 0])); inn = (y > T[0, 0]) & (y < T[-1, 0]); d = e[..., 1] * np.sqrt(1 - np.minimum(np.abs(x) / np.maximum(e[..., 0], 1e-6), .93) ** 2) * inn; return np.maximum(d, .44 if foot else .50)

# ---------------------------------------------------------------- DAI VANG BAT CHEO: x, y, nua rong px, do nang cm
ST1 = A((1,783,1.5,.05),(-9,798,5,.08),(-22,822,7,.10),(-32,850,7.5,.10),(-33,877,7.5,.14),(-18,908,8,.28),(3,935,8.5,.34),(24,963,9,.22),(38,997,10,.16),(45,1032,10,.14),(43,1064,7.5,.12),(33,1086,1.5,.04))
ST2 = A((8,803,2,.04),(20,824,6,.08),(31,850,7.5,.10),(33,877,7.5,.10),(23,905,7.5,.06),(4,930,7.5,.02),(-15,953,8,.06),(-31,981,9,.12),(-42,1012,10,.14),(-46,1038,10,.14),(-43,1064,7.5,.12),(-33,1086,1.5,.04))
FS = A((27,3548,3,.04),(35,3572,6,.10),(37,3600,7,.12),(29,3624,7,.12),(15,3636,5,.10),(9,3650,1.5,.04))                       # quai om lo tron o chan
def strand(T, t, a, side=1, ft=False, hi=0):
    """t 0..1 doc dai, a -1..1 ngang. Tra x, y(+), z"""
    k = np.r_[0, np.cumsum(np.hypot(*np.diff(T[:, :2], axis=0).T))]; k /= k[-1]; P = spl(np.asarray(t, float), k, T); d = np.gradient(P[:, :2], axis=0) if len(t) > 3 else np.gradient(P[:, :2], axis=0); f = lambda q: spl(np.clip(q, 0, 1), k, T)[:, :2]; d = f(np.asarray(t) + .004) - f(np.asarray(t) - .004)
    d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1); a = np.asarray(a, float); X = P[:, 0, None] + n[:, :1] * P[:, 2, None] * a; Y = P[:, 1, None] + n[:, 1:] * P[:, 2, None] * a
    c = surf(P[:, 0], P[:, 1], ft)[:, None]; s = surf(X, Y, ft); prof = np.sqrt(np.clip(1 - a ** 2, 0, 1)); base = .5 * c + .5 * s; return side * X * PX, base + P[:, 3, None] - .16 + prof * (.18 + P[:, 2, None] * PX * .42), wz(Y)

# ---------------------------------------------------------------- MO NHON: y, nua rong px, nang cm
BEAK = A((1056,9,.14),(1070,17,.34),(1086,20,.44),(1112,14,.40),(1150,1.2,.14)); FBEAK = A((3428,1,.10),(3452,7,.28),(3474,11,.36),(3490,11,.30),(3503,7,.12))
def beak(T, y, v, ft=False):
    P = spl(y, T[:, 0], T[:, 1:]); v = np.asarray(v, float); X = np.maximum(P[:, :1], 0) * v; s = np.maximum(surf(0 * y, y, ft), 1.66)[:, None]; return X * PX, s - .15 - .10 * np.abs(v) + (P[:, 1:] + .12) * (1 - np.abs(v)) , np.repeat(wz(y)[:, None], len(v), 1)

# ---------------------------------------------------------------- TRUC TRON XOAY: dao UV, kieu, cac nut (y, r px)
LATHE = [
 ('co', 'co', [(1214,26),(1222,27),(1231,23.5),(1240,23.5),(1246,26),(1253,26),(1259,23.5),(1268,24)]),
 ('vong', 'vong', [(1268,24),(1271,40),(1277,46),(1290,48.5),(1313,48.5),(1326,46),(1332,40),(1335,25)]),
 ('cam', 'cam', [(1335,25),(1420,25),(1505,25),(1595,25),(1685,25),(1770,25),(1852,25)]),
 ('num', 'num', [(1852,25),(1855,42),(1862,47),(1871,47),(1876,52),(1897,52),(1902,46),(1911,45),(1918,36),(1921,29)]),
 ('khau', 'khau', [(1921,29),(1955,27.5),(1990,26.5),(2030,24)]),
 ('than1', 'than', [(2030,24),(2435,24),(2840,23.5)]), ('than2', 'than', [(2840,23.5),(3045,23.2),(3250,23)]),
 ('bao', 'bao', [(3250,23),(3290,25),(3340,26.5),(3395,27),(3432,27.5),(3446,28)])]
def lat_r(T, y):
    T = np.array(T, float); return I(y, T[:, 0], T[:, 1])

# ---------------------------------------------------------------- cum bake: gop cac bo phan nam xa nhau de do so lan bake; KE = cum lien ke cho AO
CUM = {'luoi': 'A', 'canhchan': 'A', 'chan': 'B', 'khoi': 'B', 'truc': 'C', 's1': 'D', 'khoichan': 'D', 's2': 'E', 'mc': 'E', 'canh': 'F', 'qR': 'F', 'qL': 'F', 'vay': 'G', 'mo': 'G'}
KE = {'A': 'BDE', 'B': 'ADEFG', 'C': '', 'D': 'ABEF', 'E': 'ABDF', 'F': 'BDE', 'G': 'BF'}
