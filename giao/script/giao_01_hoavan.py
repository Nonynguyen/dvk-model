"""Buoc hoa van (python he thong): do cao (cm) + mat na, net ve lay tu bo cua kiem.  python giao_01_hoavan.py <tam> [ten..]"""
import sys, os
import numpy as np
from multiprocessing import Process
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giao_shape as sh, giao_hoavan_lib as lib
from giao_hoavan_lib import Map, catmull, poly_in
pi = np.pi; K = sh.PX; wz = lambda y: float(sh.wz(y))
W = lambda p: np.c_[np.array(p, float)[:, 0] * K, sh.wz(np.array(p, float)[:, 1])]
bl = lambda d, c, w, h: h * np.sqrt(np.clip(1 - ((d - c) / w) ** 2, 0, 1))
aa = lambda d, ppc: np.clip(d * ppc + .5, 0, 1).astype(np.float32)
def fin(m, name, **e): lib.save(m, name, {k: np.asarray(v, np.float32) for k, v in e.items()}); print(name, m.H.shape, 'vang %.0f%%' % (100 * m.gold.mean()), flush=True)
def field(m, f):
    c = f(m.cx, m.cs).astype(np.float32); i, j = np.arange(m.nx) / 6, np.arange(m.ns) / 6; i0, j0 = np.minimum(i.astype(int), c.shape[1] - 2), np.minimum(j.astype(int), c.shape[0] - 2); fi, fj = (i - i0)[None].astype(np.float32), (j - j0)[:, None].astype(np.float32)
    r = c[j0] * (1 - fj) + c[j0 + 1] * fj; return r[:, i0] * (1 - fi) + r[:, i0 + 1] * fi
def ground(m, k=1.): return k * (1 - np.clip(m.gold, 0, 1))
def vol(m, sg, c, r, tail, turn=1, leaves=5, seed=0, w=None, h=.17):
    (x, z), = W([(sg * c[0], c[1])]); m.volute(x, z, r, 1.6, 0, sg * turn, w or r * .20, h, leaves, tail=[tuple(q) for q in W([(sg * a, b) for a, b in tail])], seed=seed)


def luoi():
    m = Map(-10.6, 10.6, wz(978), wz(18), 45); XX, SS = np.meshgrid(m.x, m.s); Y = sh.CY - SS / K; x = np.abs(XX); m.D[:] = 9
    on = (Y > 40) & (Y < 582); e = np.clip((Y - 40) / 40, .35, 1)                         # gan vang doi, ranh giua nhu anh
    m.H = (np.maximum(bl(x, .20, .17, .16), bl(x, .42, .07, .06)) * e * on).astype(np.float32); m.gold = aa(.47 * e - x, m.ppc) * on
    FR = [(3, 566), (9, 605), (16, 650), (23, 700), (28, 742), (32, 772), (33, 798), (31, 822), (32, 840)]
    for sg in (1, -1):
        m.stroke(catmull(W([(sg * a, b) for a, b in FR]), 8), .26, .20, .20, vein=.35, mid=.36)
        m.stroke(catmull(W([(sg * a, b) for a, b in [(30, 896), (41, 918), (38, 944), (33, 975)]]), 7), .06, .22, .16, mid=.26, vein=.35)
        m.stroke(catmull(W([(sg * a, b) for a, b in [(47, 905), (50, 925), (44, 948), (37, 975)]]), 7), .03, .10, .12, mid=.13)
    fin(m, 'luoi')


def dau():
    m = Map(-11, 11, wz(1234), wz(934), 60); XX, SS = np.meshgrid(m.x, m.s); Y = sh.CY - SS / K; x = np.abs(XX) / K; m.D[:] = 9; wing = x > 47
    d = np.maximum(*(field(m, poly_in(W(np.array(sh.outline(sh.WING)) * [sg, 1]))) for sg in (1, -1))); dw = np.where(wing, d, -9)
    H = np.maximum(bl(dw, .14, .15, .10), bl(dw, .36, .07, .08)); g = aa(.30 - dw, m.ppc) + aa(.07 - np.abs(dw - .36), m.ppc)
    # vay hong: vang tron co chi noi
    m.H, m.gold = H.astype(np.float32), (np.clip(g, 0, 1) * wing).astype(np.float32)
    for sg in (1, -1):
        P = lambda q: catmull(W([(sg * a, b) for a, b in q]), 8)
        vol(m, sg, (73, 1080), 1.02, [(52, 1046), (66, 1050), (80, 1056)], 1, 5, 3); vol(m, sg, (55, 1096), .42, [(51, 1060), (52, 1078)], 1, 2, 4)
        # la lon o dau canh, gan chay ve mui
        leaf = [(94, 1092), (104, 1078), (122, 1082), (141, 1105), (156, 1128)], [(94, 1092), (106, 1108), (124, 1116), (142, 1123), (156, 1128)]
        for q in leaf: m.stroke(P(q), .06, .04, .16, mid=.11, vein=.3)
        m.stroke(P([(97, 1092), (115, 1097), (135, 1112), (152, 1126)]), .10, .03, .16, mid=.10, vein=.3)
        for k in range(4): a = 103 + 10 * k; m.stroke(P([(a, 1093 + 4.2 * k), (a + 6, 1088 + 6.0 * k), (a + 12, 1088 + 7.2 * k)]), .07, .02, .12); m.stroke(P([(a, 1095 + 4.2 * k), (a + 8, 1103 + 4 * k), (a + 14, 1107 + 4 * k)]), .07, .02, .12)
    wf = [poly_in(W(np.array(sh.outline(sh.WING)) * [sg, 1])) for sg in (1, -1)]
    # khoi giua: mu tran vang tron, duoi la cuon la tren nen toi
    for sg in (1, -1):
        for k, (y, t) in enumerate(((1100, 1), (1141, -1), (1180, 1))): vol(m, sg, (27, y), .70, [(12, y - 24), (14, y - 6)] if t > 0 else [(40, y - 24), (41, y - 8)], -t, 4, 20 + k)
    low = (x < 45) & (Y > 1088); lowd = lambda X, S: np.where(np.abs(X) < 46.5 * K, np.minimum(np.minimum(np.abs(X) - 11 * K, 43 * K - np.abs(X)), np.minimum(wz(1084) - S, S - wz(1206))), np.maximum(wf[0](X, S), wf[1](X, S)) - .44)
    n = m.fill(lowd, seed=11, small=.10, big=.36, h=.13, flow=lambda a, s: np.arctan2(1, .6 * np.sign(a)))
    body = body0 = ~wing; hood = body & (Y <= 1088); slot = body & (x < 7.5) & (Y > 1146) & (Y < 1207); gr = ground(m); gr[~wing & ~low] = 0; sk = body0 & (x < 11) & (Y > 1088); gr[sk] = 0; m.gold[sk] = 1; m.gold[body0 & (Y > 1206)] = 1
    m.gold[hood] = 1; m.H[hood] = 0; e = np.abs(x - 9.5) * K; b = low & (Y > 1140) & (Y < 1207); m.H = np.where(b, np.maximum(m.H, bl(e, 0, .11, .12)), m.H); m.gold = np.where(b, np.maximum(m.gold, aa(.11 - e, m.ppc)), m.gold)
    for y0 in (1090, 1208): e = np.abs(Y - y0) * K; q = body & (e < .14); m.H[q] = bl(e, 0, .14, .12)[q]; m.gold[q] = 1
    # cua so giot nuoc (thep), hai mat, vom
    cl = lambda q: catmull(np.vstack([W(q), W(q)[:1]]), 8)[:-1]; tear = poly_in(cl([(0, 951), (6, 966), (12, 984), (13, 996), (8, 1007), (0, 1011), (-8, 1007), (-13, 996), (-12, 984), (-6, 966)]))(XX, SS); eye = np.maximum(*(poly_in(catmull(W([(sg * a, b_) for a, b_ in [(6, 1041), (12, 1040), (21, 1031), (26, 1022), (25, 1036), (17, 1046), (9, 1047), (6, 1041)]]), 6)[:-1])(XX, SS) for sg in (1, -1)))
    H = m.H; H = np.where(hood, np.maximum(bl(tear, -.14, .15, .13), bl(eye, -.10, .12, .09)), H); H = np.where(hood & (tear > 0), -.14 * np.clip(tear / .06, 0, 1), H); H = np.where(hood & (eye > 0), -.26 * np.clip(eye / .10, 0, 1), H)
    arch = np.abs(np.hypot(x / 25, (Y - 1084) / 27) - 1) * 25 * K; q = hood & (Y < 1086); H = np.where(q, np.maximum(H, bl(arch, 0, .16, .16)), H); H = np.where(q & (np.hypot(x / 25, (Y - 1084) / 27) < .93), -.12, H)
    H = np.where(slot, -.16, H); m.H = H.astype(np.float32); m.gold[hood & (tear > .0)] = 0; m.gold[hood & (eye > .02)] = 0; m.gold[slot] = 0
    under = q & (np.hypot(x / 25, (Y - 1084) / 27) < .93); m.gold[under] = 0; gr[hood & (eye > .02)] = 1; gr[under] = 1; gr[slot] = 0; dark = (slot * 1.)
    gr = np.clip(gr * (1 - m.gold), 0, 1) * (1 - dark); fin(m, 'dau', ground=gr, dark=dark); print('lap', n)


def chan():
    m = Map(-5.4, 5.4, wz(3892), wz(3530), 70); XX, SS = np.meshgrid(m.x, m.s); o = np.vstack([sh.FO, sh.FO[::-1] * [-1, 1]]); d = field(m, poly_in(W(o))); m.D[:] = 9
    y = sh.CY - SS / K; xi = np.interp(y, sh.FN[2:, 1], sh.FN[2:, 0]); ds = np.where((y > 3582) & (y < 3868), (np.abs(XX) / K - xi) * K, 9)
    m.H = np.maximum(np.maximum(bl(d, .15, .15, .14), bl(ds, .13, .13, .13)), np.maximum(bl(d, .36, .05, .04), bl(ds, .31, .05, .04))).astype(np.float32); m.gold = np.maximum(aa(.31 - d, m.ppc), aa(.27 - ds, m.ppc))
    for sg in (1, -1):
        for q in ([(50, 3738), (38, 3752), (26, 3768)], [(47, 3752), (36, 3762), (27, 3782)]): m.stroke(catmull(W([(sg * a, b) for a, b in q]), 7), .06, .03, .12, mid=.10, vein=.3)
        m.stroke(catmull(W([(sg * a, b) for a, b in [(26, 3640), (31, 3670), (27, 3705)]]), 7), .02, .02, .09, mid=.09, vein=.4)
    fin(m, 'chan')


def khoichan():
    m = Map(-3.2, 3.2, wz(3600), wz(3436), 80); XX, SS = np.meshgrid(m.x, m.s); Y = sh.CY - SS / K; x = np.abs(XX) / K; m.D[:] = 9
    gem = 1 - np.hypot(x / 13, (Y - 3554) / 15); gd = gem * 13 * K; eye = np.zeros(XX.shape) - 9
    for pts in ([(9, 3488), (15, 3480), (20, 3488), (18, 3502), (11, 3503)], [(12, 3518), (18, 3512), (25, 3518), (23, 3530), (14, 3527)]):
        for sg in (1, -1): q = W([(sg * a, b) for a, b in pts]); eye = np.maximum(eye, poly_in(catmull(np.vstack([q, q[:1]]), 7)[:-1])(XX, SS))
    H = np.maximum(bl(gd, -.12, .13, .13), bl(eye, -.09, .10, .08))
    for sg in (1, -1): m.stroke(catmull(W([(sg * a, b) for a, b in [(40, 3512), (31, 3545), (16, 3574), (0, 3590)]]), 7), .10, .10, .16, mid=.15, vein=.35)
    e = np.abs(Y - 3509) * K; H = np.maximum(H, bl(e, 0, .13, .12) * (x < 30)); H = np.maximum(H, m.H); H = np.where(gd > 0, -.10 + .10 * np.sqrt(np.clip(1 - (1 - gem) ** 2, 0, 1)), H); H = np.where(eye > 0, -.22 * np.clip(eye / .08, 0, 1), H)
    m.H = H.astype(np.float32); m.gold[:] = 1; m.gold[gd > .01] = 0; m.gold[eye > .02] = 0; fin(m, 'khoichan', ground=(eye > .02) * 1.)


def canhchan():
    m = Map(-7.4, 7.4, wz(3582), wz(3482), 80); XX, SS = np.meshgrid(m.x, m.s); m.D[:] = 9
    d = np.maximum(*(field(m, poly_in(W(sh.outline(sh.FWING) * [sg, 1]))) for sg in (1, -1))); m.H = bl(d, .11, .12, .10).astype(np.float32); m.gold = aa(.22 - d, m.ppc)
    for sg in (1, -1):
        P = lambda q: catmull(W([(sg * a, b) for a, b in q]), 8); m.stroke(P([(36, 3562), (42, 3538), (54, 3516), (74, 3502), (100, 3492)]), .10, .03, .16, mid=.12, vein=.35)
        for a, b in ((41, 3544), (49, 3524), (60, 3511), (74, 3503)): m.stroke(P([(a, b), (a + 4, b - 9), (a + 11, b - 13)]), .08, .02, .12); m.stroke(P([(a + 1, b + 2), (a + 9, b + 1), (a + 15, b - 3)]), .08, .02, .12)
    fin(m, 'canhchan', ground=ground(m))


def vong():
    """vong chan duoi dau giao: 4 o cuon la lap quanh; X = goc x R"""
    C = 2 * pi * 48.5 * K; w = C / 4; m = Map(-w * .75, w * .75, wz(1322), wz(1281), 80); XX, SS = np.meshgrid(m.x, m.s); m.D[:] = 9; zc = wz(1301.5); hh = 20.5 * K
    for o in (-w, 0, w):
        for sg in (1, -1): m.volute(o + sg * .92, zc + .10, .80, 1.6, 0, sg, .16, .17, 5, tail=[(o, zc - .95), (o + sg * .35, zc - .85)], seed=31); m.volute(o + sg * 1.98, zc - .45, .42, 1.4, 0, -sg, .11, .15, 3, tail=[(o + sg * 1.72, zc + .75), (o + sg * 2.2, zc + .4)], seed=32)
        m.bead(o, zc + .62, .16, .17, .3); m.bead(o + w / 2, zc + .2, .13, .17, .5)
    n = m.fill(lambda a, s: hh - .12 - np.abs(s - zc), seed=5, small=.10, big=.4, h=.13); a = np.abs(XX) < w / 2 + .02; fin(m, 'vong', ground=ground(m))


def thep():
    """xuoc theo chieu mai, vet bua, me canh (thong so nhu kiem)"""
    from PIL import Image, ImageDraw
    ppc, S2 = 40, 2
    for nm, x0, s0, wd, ln, (E, N), num in (('L', -10.6, wz(978), 21.2, 62, (sh.BO, sh.BN), 1500), ('C', -5.4, wz(3892), 10.8, 24, (sh.FO, sh.FN), 420)):
        for f, seed in (('F', 21), ('B', 22)):
            rg = np.random.default_rng(seed + len(nm) * 7 + (nm == 'C')); W_, H_ = int(wd * ppc), int(ln * ppc); im = Image.new('L', (W_ * S2, H_ * S2)); dr = ImageDraw.Draw(im); px = lambda x, s: ((x - x0) * ppc * S2, (s - s0) * ppc * S2); u = np.linspace(0, len(E) - 1, 400); k0 = np.arange(len(E))
            e = W(np.stack([np.interp(u, k0, E[:, i]) for i in (0, 1)], 1)); n = W(np.stack([np.interp(u, k0, N[:, i]) for i in (0, 1)], 1)); ln_ = np.hypot(*(e - n).T); pr = ln_ / ln_.sum()
            for k in range(num):
                i = rg.choice(400, p=pr); c = e[i] + (n[i] - e[i]) * rg.uniform(0, 1); c = c * [rg.choice([-1, 1]), 1]; a = pi / 2 + (rg.normal(0, .07) if rg.random() < .88 else rg.uniform(-1.1, 1.1)); L = rg.exponential(1.8) + .3
                dr.line([px(*c), px(c[0] + np.cos(a) * L, c[1] + np.sin(a) * L)], fill=int(rg.triangular(40, 70, 255)), width=int(rg.choice([1, 1, 1, 1, 2])))
            scr = np.asarray(im.resize((W_, H_), Image.BOX), np.float32) / 255; nz = lambda c: np.asarray(Image.fromarray(rg.standard_normal((int(ln / c) + 3, int(wd / c) + 3)).astype(np.float32)).resize((W_, H_), Image.BICUBIC))
            dent = .005 * nz(1.6) + .002 * nz(.6); x, s = x0 + np.arange(W_) / ppc, s0 + np.arange(H_) / ppc
            for k in range(num // 12):
                i = rg.integers(6, 394); edge = k % 3; c = (e[i] if edge else e[i] + (n[i] - e[i]) * rg.uniform(.1, 1)) * [rg.choice([-1, 1]), 1]; r = rg.uniform(.07, .20) if edge else rg.uniform(.25, .6); dd = rg.uniform(.012, .035) if edge else rg.uniform(.008, .02)
                i0, i1 = np.searchsorted(x, [c[0] - r, c[0] + r]); j0, j1 = np.searchsorted(s, [c[1] - r, c[1] + r]); q = ((x[None, i0:i1] - c[0]) / r) ** 2 + ((s[j0:j1, None] - c[1]) / r) ** 2; dent[j0:j1, i0:i1] -= dd * np.clip(1 - q, 0, 1)
            np.savez(f'{lib.OUT}/orn_thep{nm}{f}.npz', scr=scr, dent=dent.astype(np.float32), x0=x0, s0=s0, ppc=ppc)
    print('thep')
def go(n): lib.OUT = sys.argv[1]; globals()[n]()
if __name__ == '__main__':
    J = [Process(target=go, args=(n,)) for n in (sys.argv[2:] or ('luoi', 'dau', 'chan', 'khoichan', 'canhchan', 'vong', 'thep'))]; [j.start() for j in J]; [j.join() for j in J]; print([j.exitcode for j in J])
