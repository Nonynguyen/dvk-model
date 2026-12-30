"""Buoc 1 (python he thong): ban do do cao hoa van (cm) + mat na, net ve lay tu bo cua kiem.  python riu_01_hoavan.py <tam>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import riu_shape as sh, riu_hoavan_lib as lib
from riu_hoavan_lib import Map, catmull, poly_in
lib.OUT = sys.argv[1]; pi = np.pi; wx, wz = sh.wx, sh.wz
W = lambda p: np.c_[wx(np.array(p, float)[:, 0]), wz(np.array(p, float)[:, 1])]
def bead_line(d, c, w, h): return h * np.sqrt(np.clip(1 - ((d - c) / w) ** 2, 0, 1))
def aa(d, ppc): return np.clip(d * ppc + .5, 0, 1).astype(np.float32)
def fin(m, name, **e):
    e = {k: np.asarray(v, np.float32) for k, v in e.items()}; lib.save(m, name, e)


# ------------------------------------------------ LUOI: vien vang, tam men lam, hai mieng hoa van
def blade():
    m = Map(-28, -6.4, -20, 67, 50); XX, SS = np.meshgrid(m.x, m.s); XX, SS = XX.astype(np.float32), SS.astype(np.float32)
    u = np.linspace(sh.CU[sh.PT], sh.CU[sh.PB], 160); bev = W(sh.BEV(u)); inn = W(sh.INN(u)); B = np.vstack([bev, inn[::-1]]); ins = poly_in(B)
    ui = lambda y: u[np.argmin(np.abs(sh.BEV(u)[:, 1] - y))]
    a, b = ui(123.3), ui(251.0); q = np.linspace(a, b, 60); arcq = np.array([(112.5,133.3),(119,138.5),(109,150),(103,163),(99.5,177),(99.5,187),(101,198),(105,213),(112,227),(112.6,235),(112.3,253)])
    pan = np.vstack([W(sh.BEV(q)), W([(105.5,253.2)]), W(arcq[::-1]), W([(115.8,115.8), (102.5, 118.0)])]); inp = poly_in(pan)
    def field(f):                                          # khoang cach tinh o luoi thua roi noi suy
        c = f(m.cx, m.cs).astype(np.float32); i, j = np.arange(m.nx) / 6, np.arange(m.ns) / 6
        i0, j0 = np.minimum(i.astype(int), c.shape[1] - 2), np.minimum(j.astype(int), c.shape[0] - 2); fi, fj = (i - i0)[None].astype(np.float32), (j - j0)[:, None].astype(np.float32)
        r = c[j0] * (1 - fj) + c[j0 + 1] * fj; return r[:, i0] * (1 - fi) + r[:, i0 + 1] * fi
    dB, dP = field(ins), field(inp)
    # duong vat: go vang doi, nam vat qua duong vat
    lb = poly_in(np.vstack([W(sh.BEV(np.linspace(0, 1, 300))), [(60, -40), (60, 90)]])); dl = field(lb)    # >0: ben trong (phia can)
    on = (dB > -.5)
    H = np.where(on, bead_line(dl, .02, .13, .13) + bead_line(dl, .30, .07, .07), 0); g = np.where(on, aa(.40 - np.abs(dl - .13), m.ppc) * aa(dl + .14, m.ppc), 0)
    H = np.maximum(H, np.where(dB > 0, bead_line(dB, .13, .15, .12), 0)); g = np.maximum(g, np.where(dB > 0, aa(.30 - dB, m.ppc), 0))
    # khung tam men
    H = np.maximum(H, bead_line(np.abs(dP), .0, .15, .15)); g = np.maximum(g, aa(.16 - np.abs(dP), m.ppc)); g = np.where(dP > .16, aa(.05 - np.abs(dP - .42), m.ppc), g); H = np.where(dP > .16, bead_line(np.abs(dP - .42), 0, .06, .03) - .07, H)
    m.H, m.gold = H.astype(np.float32), g.astype(np.float32); m.D = np.minimum(m.D, np.maximum(-inp(m.cx, m.cs) * -1, -9) * 0 + 9)
    reg = lambda x, s: np.minimum(ins(x, s) - .42, -inp(x, s) - .24)
    X = lambda *p: [tuple(v) for v in W(p)]
    # cuon la chinh, tu goc nhon moc ra (nhu canh chan tay cua kiem)
    (x1, z1), (x2, z2), (x3, z3) = X((114.6, 108.6), (120.0, 121.2), (108.3, 113.2))
    m.volute(x1, z1, .98, 1.7, 0, 1, .19, .21, 6, tail=X((115.6, 96.5), (112.2, 102.5)), seed=3)
    m.volute(x2, z2, .92, 1.6, 0, -1, .18, .21, 5, tail=X((119.4, 106.5), (122.2, 113.5)), seed=5)
    (x1, z1), (x2, z2), (x3, z3) = X((119.4, 257.6), (118.6, 269.8), (121.7, 279.6))
    m.volute(x1, z1, 1.05, 1.7, 0, -1, .20, .21, 6, tail=X((120.6, 265.5), (121.7, 261.5)), seed=7)
    m.volute(x2, z2, .98, 1.6, 0, 1, .18, .21, 6, tail=X((113.5, 260.5), (113.8, 266)), seed=9)
    m.volute(x3, z3, .62, 1.4, 0, -1, .13, .19, 4, tail=X((122.6, 286.5), (122.9, 283.5)), seed=11)
    n = m.fill(reg, seed=11, small=.10, flow=lambda x, s: np.arctan2(1, .5)); print('blade fill', n)
    blue = aa(dP - .16, m.ppc) * (1 - m.gold); gr = np.where(on & (dP < .1), aa(dB - .28, m.ppc) * aa(dl - .38, m.ppc) * (1 - m.gold), 0)
    fin(m, 'blade', blue=blue, ground=gr)


# ------------------------------------------------ CANH BUOM: vien vang doi, cuon oc, van chim tren son den
def wing():
    m = Map(.5, 18, 9.8, 45.5, 60); u = np.linspace(0, 1, 300); a, b = W(sh.spl(u, sh.WU, sh.WG[:, :2])), W(sh.spl(u, sh.WU, sh.WG[:, 2:], (5, 8))); ins = poly_in(np.vstack([a, b[::-1]]))
    XX, SS = np.meshgrid(m.x, m.s); d = ins(XX, SS).astype(np.float32); d = np.where((XX < 2.8), np.maximum(d, 9 * (XX < 2.4)), d)
    vis = 1.0
    m.H = (bead_line(d, .27, .25, .12) + bead_line(d, .60, .06, .05)).astype(np.float32); m.gold = np.maximum(aa(.53 - d, m.ppc), aa(.06 - np.abs(d - .60), m.ppc))
    # cuon oc cham vao dinh tam thoi
    c = sh.DC
    for sg in (1, -1):
        p = lambda x, y: tuple(W([(x, c - sg * y)])[0])
        x, z = p(186.2, 24.6); m.volute(x, z, 1.72, 1.35, 0, sg, .30, .26, 0, tail=[p(181.5, 14.0), p(188.8, 17.2), p(192.3, 21.0)], seed=1)
        m.bead(*p(190.6, 18.6), .26, .24)
    keep = m.H.copy(), m.gold.copy(); D0 = m.D.copy()
    # van chim: cuon la khac nong tren nen son den (khong ma vang)
    e = Map(.5, 18, 9.8, 45.5, 60); e.D = np.maximum(D0 - .18, -1)
    for sg in (1, -1):
        p = lambda x, y: tuple(W([(x, c - sg * y)])[0])
        x, z = p(203.5, 26); e.volute(x, z, 1.55, 1.7, 0, -sg, .20, .2, 7, tail=[p(188, 53), p(193, 42), p(201.5, 34.5)], seed=13)
        x, z = p(191.5, 38.5); e.volute(x, z, 1.15, 1.6, 0, sg, .16, .2, 5, tail=[p(187.5, 55), p(186.3, 47)], seed=14)
        x, z = p(211.0, 15.5); e.volute(x, z, .85, 1.5, 0, sg, .14, .2, 5, tail=[p(210, 27), p(212.8, 21.5)], seed=15)
    e.fill(lambda x, s: np.minimum(ins(x, s) - .82, np.abs(s - wz(c)) - sh.dia_h(np.abs(x) / sh.PX) * sh.PX - .2), seed=4, big=.36, small=.13, flow=lambda x, s: np.arctan2(1, .4))
    chim = np.clip(e.H / .2, 0, 1) * (1 - m.gold) * aa(d - .74, m.ppc); m.H = m.H + .035 * chim - .05 * aa(d - .66, m.ppc) * (1 - m.gold)
    fin(m, 'wing', black=(1 - m.gold), chim=chim)


# ------------------------------------------------ TAM THOI: ba khung thoi long nhau
def dia():
    m = Map(1.2, 21.4, 21.2, 32.8, 70); XX, SS = np.meshgrid(m.x, m.s); zc = float(wz(sh.DC)); K = sh.PX
    def rh(cx, hw, hh): return poly_in([((cx + hw) * K, zc), (cx * K, zc + hh * K), ((cx - hw) * K, zc), (cx * K, zc - hh * K)])
    o = np.vstack([np.c_[sh.DM[:, 0], sh.DM[:, 1]], np.c_[sh.DM[::-1, 0], -sh.DM[::-1, 1]]]) * K + [0, zc]; d = poly_in(o)(XX, SS); d = np.where(XX < 2.0, 9, d)
    H = bead_line(d, .22, .22, .12); g = aa(.44 - d, m.ppc)
    hubr = rh(0, 27.5, 26.5)
    for cx, hw, hh, w in ((33.4, 29.0, 13.0, .21), (33.4, 13.6, 7.4, .20)):
        q = np.abs(rh(cx, hw, hh)(XX, SS)); cut = hubr(XX, SS) < .02; H = np.maximum(H, bead_line(q, 0, w, .15) * cut); g = np.maximum(g, aa(w - q, m.ppc) * cut)
    q = np.abs(hubr(XX, SS)); H = np.maximum(H, bead_line(q, 0, .21, .20)); g = np.maximum(g, aa(.21 - q, m.ppc))
    m.H, m.gold = H.astype(np.float32), g.astype(np.float32)
    for sg in (1, -1):                                   # thanh chong noi khung ngoai voi khung giua
        m.stroke([(33.4 * K, zc + sg * 18.4 * K), (33.4 * K, zc + sg * 13 * K)], .19, .19, .15)
        m.volute(15.2 * K, zc + sg * 5.4 * K, .78, 1.5, 0, -sg, .14, .18, 4, tail=[(24.5 * K, zc + sg * .5 * K), (21.5 * K, zc + sg * 3.6 * K)], seed=5)
    m.bead(24.6 * K, zc, .20, .2); m.bead(33.4 * K, zc, .42, .22)
    core = poly_in(o); m.fill(lambda x, s: np.minimum(hubr(x, s) - .24, core(x, s) - .36), seed=6, big=.34, small=.09, sg=1)
    hub_in = aa(hubr(XX, SS) - .17, m.ppc) * (1 - m.gold); blk = (1 - m.gold) * (1 - hub_in); m.H = m.H - .09 * (1 - m.gold)
    fin(m, 'dia', black=blk, ground=hub_in)


# ------------------------------------------------ KHOI GIUA: cua so nhon men lam + hoa van hai ben (theo do dai cung)
def hub():
    L = sh.HUBL[-1]; m = Map(-L - .1, L + .1, 19.6, 32.6, 80); XX, SS = np.meshgrid(m.x, m.s); zt, zb = float(wz(168.2)), float(wz(209.8)); h = 1.92
    d = poly_in([(-h, zb + 2.3), (0, zb), (h, zb + 2.3), (h, zt - 2.3), (0, zt), (-h, zt - 2.3)])(XX, SS)
    m.H = np.maximum(bead_line(np.abs(d), 0, .15, .16), bead_line(np.abs(d + .34), 0, .06, .06)).astype(np.float32); m.gold = np.maximum(aa(.15 - np.abs(d), m.ppc), aa(-d - .1, m.ppc)); blue = aa(d - .15, m.ppc)
    gx, gz = sh.gem_out(np.linspace(0, 2 * pi, 80)); gd = poly_in(np.c_[gx, gz + sh.GEMC][:-1])(XX, SS); H2 = bead_line(gd, -.10, .16, .20); m.H = np.maximum(m.H, H2.astype(np.float32)); gg = aa(gd + .26, m.ppc); m.gold = np.maximum(m.gold, gg); blue = blue * (1 - m.gold)
    m.stroke([(0, zt - .55), (0, float(wz(177.6)))], .02, .02, .08, mid=.09, vein=.4); m.stroke([(0, zb + .55), (0, float(wz(201)))], .02, .02, .08, mid=.09, vein=.4)
    for sg in (1, -1):
        for k, z in enumerate(np.linspace(21.5, 30.8, 5)): m.volute(sg * 3.55, z, .62, 1.5, 0, sg * (1 if k % 2 else -1), .13, .17, 4, tail=[(sg * 2.7, z - 1.25), (sg * 2.75, z - .4)], seed=20 + k)
    n0 = m.gold.copy(); gr = np.where(d < -.44, 1, 0) * 1.
    m2 = lambda x, s: np.minimum(np.abs(x) - 2.42, L - np.abs(x) - .1); m.D = np.minimum(m.D, 9); m.fill(m2, seed=8, big=.4, small=.12)
    g1 = np.maximum(m.gold * 0, 0)
    fin(m, 'hub', blue=blue, vine=np.clip(m.H / .1, 0, 1) * (d < -.44), sunk=blue)


# ------------------------------------------------ MUI GIAO: rang tam giac toi
def spear():
    m = Map(-5, 5, 47, 76, 70); XX, SS = np.meshgrid(m.x, m.s); t, b = float(wz(66.5)), float(wz(109.0)); P = [(0, t), (1.78, b), (-1.78, b)]; d = poly_in(P)(XX, SS)
    m.H = (bead_line(np.abs(d), 0, .15, .13) - .10 * aa(d - .1, m.ppc)).astype(np.float32); m.gold = aa(.15 - np.abs(d), m.ppc); blk = aa(d - .15, m.ppc)
    ln = bead_line(np.abs(XX), 0, .05, .06) * aa(d - .35, m.ppc); m.H += ln.astype(np.float32); m.gold = np.maximum(m.gold, aa(.05 - np.abs(XX), m.ppc) * aa(d - .35, m.ppc))
    fin(m, 'spear', black=blk * (1 - m.gold))


for f in (blade, wing, dia, hub, spear):
    if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]: f()


# ------------------------------------------------ BE MAT THEP: xuoc theo chieu mai, vet bua, me canh (thong so nhu kiem)
def steel():
    from PIL import Image, ImageDraw
    ppc, S2, x0, s0, wd, ln = 40, 2, -28, -20, 34, 97
    for name, seed in (('steelF', 21), ('steelB', 22)):
        rg = np.random.default_rng(seed); W_, H_ = wd * ppc, ln * ppc; im = Image.new('L', (W_ * S2, H_ * S2)); dr = ImageDraw.Draw(im); px = lambda x, s: ((x - x0) * ppc * S2, (s - s0) * ppc * S2)
        uu = np.linspace(0, 1, 400); E, B = W(sh.EDGE(uu)), W(sh.BEV(uu)); T = np.gradient(E, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for k in range(2300):
            if k % 6: i = rg.integers(4, 396); c = E[i] + (B[i] - E[i]) * rg.uniform(0, 1); t = T[i]
            else: c = np.array([rg.uniform(-4, 4), rg.uniform(47, 75)]); t = np.array([0, 1.])
            a = rg.normal(0, .05) if rg.random() < .9 else rg.uniform(-.9, .9); t = np.array([t[0] * np.cos(a) - t[1] * np.sin(a), t[0] * np.sin(a) + t[1] * np.cos(a)]); L = rg.exponential(2.2) + .4 if abs(a) < .3 else rg.uniform(.4, 1.6)
            dr.line([px(*c), px(*(c + t * L))], fill=int(rg.triangular(40, 70, 255)), width=int(rg.choice([1, 1, 1, 1, 2])))
        scr = np.asarray(im.resize((W_, H_), Image.BOX), np.float32) / 255
        def nz(cx, cs): g = rg.standard_normal((int(ln / cs) + 3, int(wd / cx) + 3)).astype(np.float32); return np.asarray(Image.fromarray(g).resize((W_, H_), Image.BICUBIC))
        dent = .0045 * nz(1.5, 1.9) + .0016 * nz(.6, .8); x, s = x0 + np.arange(W_) / ppc, s0 + np.arange(H_) / ppc
        for k in range(150):
            i = rg.integers(6, 394); edge = k < 95; c = E[i] if edge else E[i] + (B[i] - E[i]) * rg.uniform(.1, 1); r = rg.uniform(.07, .19) if edge else rg.uniform(.25, .6); dd = rg.uniform(.010, .028) if edge else rg.uniform(.008, .02)
            i0, i1 = np.searchsorted(x, [c[0] - r, c[0] + r]); j0, j1 = np.searchsorted(s, [c[1] - r, c[1] + r]); q = ((x[None, i0:i1] - c[0]) / r) ** 2 + ((s[j0:j1, None] - c[1]) / r) ** 2; dent[j0:j1, i0:i1] -= dd * np.clip(1 - q, 0, 1)
        np.savez(f'{lib.OUT}/orn_{name}.npz', scr=scr, dent=dent.astype(np.float32), x0=x0, s0=s0, ppc=ppc)
if len(sys.argv) < 3 or 'steel' in sys.argv[2:]: steel()
