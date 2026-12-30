"""RIU - hinh dang chung (numpy, cm). LOW va HIGH cung lay mau tu day nen be mat luon trung nhau (nhu a07_shape cua kiem).
Toa do do tren anh concept (px anh goc 297x800). Goc = diem nam, +Z ve mui giao, luoi chem ve -X, mat truoc -Y."""
import numpy as np
PX, CX, CY = .277, 155.8, 283.0          # 0,277 cm/px: tay cam dk 13 px = 3,6 cm, bang can kiem
pi = np.pi
wx = lambda px: (np.asarray(px, float) - CX) * PX
wz = lambda py: (CY - np.asarray(py, float)) * PX


def spl(u, U, P, corners=()):
    """Hermite qua cac diem, giu goc nhon tai chi so trong corners."""
    U, P, u = np.asarray(U, float), np.asarray(P, float), np.asarray(u, float)
    out = np.zeros((len(u), P.shape[1])); br = [0, *corners, len(U) - 1]
    for a, b in zip(br[:-1], br[1:]):
        m = (u >= U[a] - 1e-9) & (u <= U[b] + 1e-9)
        if not m.any(): continue
        x, y, q = U[a:b + 1], P[a:b + 1], u[m]
        if len(x) == 2: out[m] = y[0] + (y[1] - y[0]) * ((q - x[0]) / (x[1] - x[0]))[:, None]; continue
        T = np.gradient(y, x, axis=0); i = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; t = np.clip((q - x[i]) / h, 0, 1)
        h, t = h[:, None], t[:, None]
        out[m] = (2*t**3-3*t**2+1)*y[i] + (t**3-2*t**2+t)*h*T[i] + (-2*t**3+3*t**2)*y[i+1] + (t**3-t**2)*h*T[i+1]
    return out


# ---------------------------------------------------------------- LUOI LIEM: canh chem | duong vat (hoac mep trong)
CR = np.array([  # canh ngoai x,y | duong vat x,y
 (109.2,44.5,109.2,44.5),(100,64.5,112.4,62),(91,84,115.8,87),(83,98,106.5,102),(75,114,97,117.2),(69.5,125,90,123.3),(62.5,141,83.7,138.3),
 (58.4,159,79.2,158.3),(57,180,77,180),(58.6,197.5,78.6,196),(63.8,217.5,83.3,215),(72,236,89.8,232.5),(83.3,256,99.2,250),
 (95.4,278,111.7,271.7),(105.7,302.5,125.8,294),(113,321,126.8,318),(120.3,339.5,127,338),(126.3,352,126.3,352)])
CU = np.r_[0, np.cumsum(np.hypot(*np.diff((CR[:, :2] + CR[:, 2:]) / 2, axis=0).T))]; CU /= CU[-1]
PT, PB = 2, 14                            # hang noi duong vat vao mep trong (tren, duoi)
Q = np.array([(115.8,87),(119.5,97),(124.5,108.5),(129.3,121.3),(120,137),(105,158),(99.5,181),(100,197),(105,214),(114.5,232),(124.8,247.5),(123.4,268),(125.8,294)])
QC = (3, 10)                              # goc nhon cua hai mieng hoa van
BEV = lambda u: spl(u, CU, CR[:, 2:], (PT, PB))
EDGE = lambda u: spl(u, CU, CR[:, :2])
INN = lambda u: spl(u, CU[PT:PB + 1], Q, QC)
TB = .66
taper = lambda u: np.interp(u, [0, CU[PT], CU[PB], 1], [0, 1, 1, 0])


def blade_a(u, v):
    a, b = EDGE(u), BEV(u); v = np.asarray(v, float)
    P = a[:, None] * (1 - v[None, :, None]) + b[:, None] * v[None, :, None]
    y = np.interp(v, [0, .38, 1], [0, .40, TB])[None] * taper(u)[:, None]
    return wx(P[..., 0]), y, wz(P[..., 1])


def blade_b(u, v):
    a, b = BEV(u), INN(u); v = np.asarray(v, float)
    P = a[:, None] * (1 - v[None, :, None]) + b[:, None] * v[None, :, None]
    return wx(P[..., 0]), np.full(P.shape[:2], TB), wz(P[..., 1])


def blade_inner(u):
    """mep trong nhin thay + phan khuat duoi canh buom, chay tu mui tren xuong mui duoi"""
    u = np.asarray(u, float); m = (u >= CU[PT]) & (u <= CU[PB]); P = BEV(u); P[m] = INN(u[m]); return wx(P[:, 0]), TB * taper(u), wz(P[:, 1])


# ---------------------------------------------------------------- CANH BUOM DEN (ben phai; ben trai doi xung)
WG = np.array([(182.3,121,182.3,121),(190,126,184,130),(198,134,183,139),(206.3,146,179.3,150),(212.5,157,171.5,160.5),(216.7,171,161,167.5),(218,183,159,183),(217.5,193,159,196),(216,202.5,160,208.3),(213.6,210.7,166,211.2),(209.5,219.6,176,214.4),(202.5,230.8,184.2,223),(195.7,239.4,188.2,232.5),(190.3,244.8,190.3,244.8)])
WU = np.r_[0, np.cumsum(np.hypot(*np.diff(WG[:, :2], axis=0).T))]; WU /= WU[-1]
WRIM, WY0, WY1 = .36, .55, .95


def wing(u, v=None, d=None):
    """v: tham so ngang 0..1 (mep ngoai -> trong)"""
    a, b = spl(u, WU, WG[:, :2]), spl(u, WU, WG[:, 2:], (5, 8)); w = np.hypot(*(b - a).T) * PX
    v = np.broadcast_to(np.asarray(v, float), (len(w), np.shape(v)[-1]))
    P = a[:, None] * (1 - v[..., None]) + b[:, None] * v[..., None]
    dd = np.minimum(v, 1 - v) * w[:, None]
    return wx(P[..., 0]), WY0 + (WY1 - WY0) * np.minimum(dd / WRIM, 1), wz(P[..., 1])


def wing_w(u): return np.hypot(*(spl(u, WU, WG[:, :2]) - spl(u, WU, WG[:, 2:], (5, 8))).T) * PX


# ---------------------------------------------------------------- TAM THOI (phai): hang dx (px) -> nua cao (px)
DC = 185.5
DM = np.array([(75.2,0),(54,9.5),(33.4,18.8),(24.5,14.8),(15.7,10.7),(9.5,15.6),(5.5,18.8)])
DRIM, DY0, DY1 = .24, 1.02, 1.24


def dia_h(dx): return np.interp(-np.asarray(dx, float), -DM[:, 0], DM[:, 1])


def dia(dx, v):
    """dx (n,) px, v (m,) -1..1"""
    h = dia_h(dx)[:, None]; v = np.broadcast_to(np.asarray(v, float), (len(h), np.shape(v)[-1])); dd = (1 - np.abs(v)) * h * PX * .91
    return np.repeat(np.asarray(dx, float)[:, None] * PX, v.shape[1], 1), DY0 + (DY1 - DY0) * np.minimum(dd / DRIM, 1), wz(DC) - v * h * PX


# ---------------------------------------------------------------- KHOI TRUC GIUA (bat giac)
HUBZ = (166.0, 211.5)
HUBP = np.array([(10.1, 0), (10.1, 5.6), (7.6, 9.6), (0, 9.9), (-7.6, 9.6), (-10.1, 5.6), (-10.1, 0)]) * PX * 1.0      # nua truoc
HUBL = np.r_[0, np.cumsum(np.hypot(*np.diff(HUBP, axis=0).T))]; HUBL -= HUBL[-1] / 2
def hub(a): return np.interp(a, HUBL, HUBP[:, 0]), np.interp(a, HUBL, HUBP[:, 1])


# ---------------------------------------------------------------- MUI GIAO
SP = np.array([(10.5,0),(14,1.9),(20,3.3),(26,4.6),(32,5.9),(38,7),(44,7.9),(50,8.6),(56,9.1),(62,9.6),(68,10.1),(74,10.5),(80,10.9),(86,11.3),(92,12),(98,12.8),(104,14.3),(108,16),(110.8,17.2)])
def spear(y, v):
    y = np.asarray(y, float); w = np.interp(y, *SP.T) if len(y) < 60 else spl(y, SP[:, 0], SP[:, 1:])[:, 0]
    w = np.maximum(w, 0)[:, None] * PX; v = np.asarray(v, float)[None]; T = w * np.interp(y, [10, 60, 100, 110.8], [.42, .46, .46, .43])[:, None]
    return w * v, T * np.interp(np.abs(v), [0, .5, 1], [1, .46, 0]), np.repeat(wz(y)[:, None], v.shape[1], 1)


# ---------------------------------------------------------------- TRUC TRON XOAY: (dao UV, loai, y0, y1, r0, r1, r dinh)
R_, T_ = 'ring', 'tube'
SEG = [
 ('A', T_, 110.8,114.6, 12.5,12.5, 0,'bead'), ('A', R_, 114.6,119.8, 12.5,11.6, 16.0,'gold'),
 ('B', T_, 119.8,148.6, 11.6,9.0, 0,'waist'),
 ('C', R_, 148.6,151, 9.0,10.0, 10.8,'gold'), ('C', R_, 151,156.6, 10.0,11.5, 12.9,'gold'), ('C', R_, 156.6,160.8, 11.5,12.4, 15.7,'rope'), ('C', T_, 160.8,166.4, 12.4,11.8, 0,'flute'),
 ('D', T_, 209.5,213.6, 12.4,12.4, 0,'gold'), ('D', R_, 213.6,219.8, 12.4,11.2, 14.2,'beadg'), ('D', R_, 219.8,224.8, 11.2,9.0, 12.4,'gold'), ('D', R_, 224.8,228, 9.0,7.0, 9.9,'gold'),
 ('D', T_, 228,232.6, 7.0,7.0, 0,'bead'), ('D', R_, 232.6,235.6, 7.0,6.3, 8.4,'gold'), ('E', T_, 235.6,246, 6.3,6.3, 0,'orn'), ('E', R_, 246,248.8, 6.3,6.7, 8.1,'gold'),
 ('E', T_, 248.8,255.6, 6.7,6.7, 0,'teal'), ('E', R_, 255.6,258.8, 6.7,6.4, 7.9,'gold'),
 ('G', T_, 258.8,306.6, 6.4,6.4, 0,'grip'),
 ('H', R_, 306.6,309.8, 6.4,6.7, 8.0,'gold'), ('H', T_, 309.8,315.2, 6.7,6.7, 0,'teal'), ('H', R_, 315.2,318.8, 6.7,5.15, 7.8,'gold'),
 ('I', T_, 318.8,383, 5.15,5.15, 0,'shaft'), ('I', R_, 383,387, 5.15,5.15, 7.0,'gold'),
 ('J', T_, 387,526.4, 5.15,5.4, 0,'shaft'),
 ('K', R_, 526.4,530.2, 5.4,5.9, 7.2,'gold'), ('K', T_, 530.2,534.3, 5.9,5.9, 0,'blue'), ('K', R_, 534.3,537.8, 5.9,6.1, 7.2,'gold'),
 ('L', T_, 537.8,555.4, 6.1,6.1, 0,'mosaic'),
 ('M', R_, 555.4,558.8, 6.1,5.9, 7.5,'gold'), ('M', T_, 558.8,562.8, 5.9,5.9, 0,'blue'), ('M', R_, 562.8,566.4, 5.9,5.9, 7.2,'gold'),
 ('N', T_, 566.4,631.4, 5.9,5.9, 0,'shaft'),
 ('O', R_, 631.4,635.2, 5.9,5.9, 7.2,'gold'), ('O', T_, 635.2,639, 5.9,5.9, 0,'blue'), ('O', R_, 639,642.8, 5.9,6.0, 7.2,'gold'),
 ('P', T_, 642.8,660.4, 6.0,6.0, 0,'mosaic'),
 ('Q', R_, 660.4,663.8, 6.0,5.9, 7.0,'gold'), ('Q', T_, 663.8,666.4, 5.9,5.9, 0,'blue'), ('Q', R_, 666.4,669.6, 5.9,6.6, 7.7,'gold'),
 ('S', T_, 669.6,682.6, 6.6,7.4, 0,'ferrule'), ('S', R_, 682.6,687.4, 7.4,9.6, 10.6,'gold'), ('S', R_, 687.4,692.6, 9.6,8.4, 10.7,'gold'),
 ('T', T_, 692.6,742, 8.4,0, 0,'cone')]
CONE = np.array([(692.6,8.4),(696,8.0),(700,7.2),(708,6.0),(716,4.8),(724,3.6),(732,2.3),(739,1.0),(742,0)])


def seg_r(s, y):
    """ban kinh (px) muot cua doan s tai y (HIGH)"""
    _, k, y0, y1, r0, r1, rt, m = s; t = np.clip((y - y0) / (y1 - y0), 0, 1)
    if m == 'cone': return np.interp(y, *CONE.T)
    if m == 'waist': return np.interp(t, [0, .25, .5, .7, 1], [r0, 10.0, 8.7, 8.55, r1])
    b = r0 + (r1 - r0) * t
    if m == 'ferrule': return r0 + (r1 - r0) * t ** 1.6
    return b if k == T_ else b + (rt - b) * np.clip(1 - np.abs(2 * t - 1) ** 2.6, 0, 1) ** .6


def seg_rows(s, lod):
    """hang LOW: (y, r)"""
    _, k, y0, y1, r0, r1, rt, m = s
    if m == 'cone': return [tuple(q) for q in (CONE if lod == 0 else CONE[[0, 2, 5, 8]] if lod == 1 else CONE[[0, 8]])]
    if m == 'waist': return [(y0 + (y1 - y0) * t, float(seg_r(s, y0 + (y1 - y0) * t))) for t in ([0, .25, .5, .75, 1] if lod == 0 else [0, .5, 1])]
    if k == R_:
        if lod == 0: return [(y0 + (y1 - y0) * t, float(seg_r(s, y0 + (y1 - y0) * t))) for t in (0, .14, .5, .86, 1)]
        return [(y0, r0), ((y0 + y1) / 2, rt * .98), (y1, r1)]
    n = {'shaft': 2, 'grip': 2, 'ferrule': 2}.get(m, 1) if lod == 0 else 1
    return [(y0 + (y1 - y0) * t, float(seg_r(s, y0 + (y1 - y0) * t))) for t in np.linspace(0, 1, n + 1)]


# ---------------------------------------------------------------- CHI TIET XOAY PHU: ten, goc (cm), truc, bien dang (cao h, ban kinh r)
CUP = [(0, .40), (.26, .40), (.34, .80), (.48, .98), (.78, .96), (.98, .74), (1.10, .40), (1.13, 0)]
CUPS = [(h * .8, r * .72) for h, r in CUP]
BALL = [(0, .62), (.18, .92), (.42, 1.0), (.72, .86), (.95, .52), (1.04, 0)]
ROD = [(0, .0), (0, .30), (.35, .52), (.8, .40), (1.1, .34), (4.6, .34), (4.9, .5), (5.2, .5), (5.5, .34), (8.6, .34), (8.9, .52), (9.35, .52), (9.7, .28), (9.8, 0)]
WIRE = [(0, 0), (0, .15), (39.2, .15), (39.2, 0)]
REV = []; KR = (.835, -.55, 0)          # phim quay 33 do ve phia truoc nhu concept
for i, y in enumerate((392.5, 405, 418, 431, 444, 455.5, 467.5, 479, 490.5)): REV.append((f'keyR{i}', (1.36 * KR[0], 1.36 * KR[1], float(wz(y))), KR, CUP))
for i, y in enumerate((501, 508.5, 516, 522.5)): REV.append((f'keyS{i}', (1.40 * KR[0], 1.40 * KR[1], float(wz(y))), KR, CUPS))
for i, y in enumerate((444, 508.5, 518)): REV.append((f'keyL{i}', (-1.36 * KR[0], 1.36 * KR[1], float(wz(y))), (-KR[0], KR[1], 0), [(h * .9, r * .86) for h, r in CUP]))
REV += [('ballF', (0, -1.30, float(wz(375))), (0, -1, 0), BALL), ('ballB', (0, 1.30, float(wz(375))), (0, 1, 0), BALL)]
for n, a in (('F', (0, -1, 0)), ('B', (0, 1, 0)), ('R', (1, 0, 0)), ('L', (-1, 0, 0))): REV.append(('knob' + n, tuple(1.36 * c for c in a[:2]) + (float(wz(240.8)),), a, [(h * .86, r * 1.12) for h, r in BALL]))
REV += [('rod', (1.78, -.35, float(wz(382.2))), (0, 0, 1), [(h, r * 1.3) for h, r in ROD]), ('wire', (1.66, -.10, float(wz(526.2))), (0, 0, 1), [(h * .98, r) for h, r in WIRE])]


# ---------------------------------------------------------------- MIENG THOI (lip plate) om than, phia +X
LIP = (590.0, 618.0)
def lip(a, t):
    """a -1..1 quanh than, t -1..1 doc than (hinh bau duc)"""
    a, t = np.broadcast_arrays(a, t); q = np.sqrt(np.clip(1 - t ** 2, 0, 1)); th = np.radians(62) * a * (.25 + .75 * q)
    r = 5.9 * PX - .05 + .40 * np.clip(1 - np.maximum(np.abs(a), np.abs(t)) ** 3, 0, 1)
    z = wz((LIP[0] + LIP[1]) / 2) - t * (LIP[1] - LIP[0]) / 2 * PX
    return r * np.cos(th), r * np.sin(th), z


# ---------------------------------------------------------------- DA QUY hinh hat thoi
GEMC, GEMW, GEMH, GEMY, GEMD = float(wz(189.3)), 1.42, 3.15, 9.7 * PX, .80
def gem_out(t):
    """bien hat thoi, t 0..2pi -> x, z (nua cung tron moi ben)"""
    c, s = np.cos(t), np.sin(t); return GEMW * np.sign(c) * np.abs(c) ** 1.0 * (1 - .18 * np.abs(s) ** 2), GEMH * np.sign(s) * np.abs(s) ** 1.0 * (1 - .0 * c ** 2)
