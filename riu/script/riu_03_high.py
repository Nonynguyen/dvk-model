"""Buoc 3: HIGH - luoi day cung ham be mat voi LOW, dinh doi theo hoa van.  blender -b Riu_Low.blend -P riu_03_high.py -- <tam>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math, time
import numpy as np
sys.path.insert(0, DVK+"/models/riu/script")
import riu_shape as sh; from riu_low import Grid, rev, lath_r, collection
T = sys.argv[sys.argv.index("--") + 1]; pi = np.pi; t0 = time.time(); ST = .036
class Orn:
    def __init__(o, n): o.d = dict(np.load(f"{T}/orn_{n}.npz")); o.x0, o.s0, o.p = (float(o.d[k]) for k in ('x0', 's0', 'ppc'))
    def __call__(o, k, X, S):
        a = o.d[k]; u, v = np.clip((X - o.x0) * o.p, 0, a.shape[1] - 1.001), np.clip((S - o.s0) * o.p, 0, a.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j
        return (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv
HG = []; KEY = ('gold', 'ground', 'blue', 'black', 'teal', 'pearl', 'scr')
def add(n, grp, P, ref, **m):
    s = np.broadcast(*P).shape; HG.append(Grid(n, grp, P, None, ref, **{k: np.broadcast_to(np.asarray(m.get(k, 0), float), s) for k in KEY}))
ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
ln = lambda d, w: np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)); cov = lambda d, s=60: np.clip(d * s + .5, 0, 1)

# --- luoi
ob, st = Orn('blade'), (Orn('steelF'), Orn('steelB')); CU = sh.CU
u = np.linspace(0, 1, 2350); ub = u[(u >= CU[sh.PT]) & (u <= CU[sh.PB])]; ub = np.r_[CU[sh.PT], ub, CU[sh.PB]]
for k, sy in enumerate((-1, 1)):
    for nm, f, uu, vv in (('a', sh.blade_a, u, np.linspace(0, 1, 190)), ('b', sh.blade_b, ub, np.linspace(0, 1, 230))):
        x, y, z = f(uu, vv); g, gr, bl = ob('gold', x, z), ob('ground', x, z), ob('blue', x, z); tp = sh.taper(uu)[:, None]; H = ob('H', x, z); e = st[k]
        if nm == 'a':
            near = ss(vv, .80, .93)[None]; g, gr, H = g * near, gr * 0, H * near; w = np.hypot(*(sh.BEV(uu) - sh.EDGE(uu)).T)[:, None] * sh.PX; d = (1 - vv[None]) * w      # chi khac doc song song duong vat, nhu ranh luoi kiem
            fd = ss(uu, .10, .2)[:, None] * ss(-uu, -.9, -.8)[:, None]; H = H - .035 * (np.exp(-((d - .85) / .05) ** 2) + np.exp(-((d - 1.08) / .035) ** 2)) * fd; bl = bl * 0
        s = np.clip(1 - g - gr - bl, 0, 1); H = H * tp + s * (e('dent', x, z) - .006 * e('scr', x, z))
        add(nm + str(k), 'blade', (x, sy * np.maximum(y + H, 0), z), (0, sy, 0), gold=g, ground=gr, blue=bl, scr=e('scr', x, z) * s)
x, t, z = sh.blade_inner(u); q = np.linspace(-1, 1, 44)[None]; add('bw', 'blade', (x[:, None] - .05 * np.exp(-(q / .25) ** 2) * (t[:, None] > .4), t[:, None] * q, z[:, None]), (1, 0, 0), gold=1)
# --- canh buom
ow = Orn('wing'); u = np.linspace(0, 1, 1150); v = np.linspace(0, 1, 330); x, y, z = sh.wing(u, v); H = ow('H', x, z); g = ow('gold', x, z); bk = ow('black', x, z); ch = ow('chim', x, z); tp = np.clip(sh.wing_w(u) / 1.2, 0, 1)[:, None]
for sx in (1, -1):
    for sy in (-1, 1): add(f'w{sx}{sy}', 'wing', (sx * x, sy * (y + H * tp), z), (0, sy, 0), gold=g, black=bk, scr=ch * .4)
    for c in (0, -1):
        nr = np.stack([np.gradient(z[:, c]), 0 * u, -np.gradient(x[:, c])], -1); nr *= np.sign(nr[len(u) // 2, 0]) * (1 if c == 0 else -1); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9); q = np.linspace(-1, 1, 40)[None]
        D = -.05 * np.exp(-(q / .28) ** 2) * tp; R = nr.copy(); R[:, 0] *= sx
        add(f'ww{sx}{c}', 'wing', (sx * (x[:, c, None] + nr[:, :1] * D), y[:, c, None] * q, z[:, c, None] + nr[:, 2:] * D), R[:, None], gold=1)
# --- tam thoi
od = Orn('dia'); dx = np.linspace(75.2, 5.5, 560); v = np.linspace(-1, 1, 310); x, y, z = sh.dia(dx, v); H, g, bk, gr = (od(k, x, z) for k in ('H', 'gold', 'black', 'ground')); tp = np.clip(sh.dia_h(dx) * sh.PX / .6, 0, 1)[:, None]
for sx in (1, -1):
    for sy in (-1, 1): add(f'd{sx}{sy}', 'dia', (sx * x, sy * (y + H * tp), z), (0, sy, 0), gold=g, black=bk, ground=gr)
    for c in (0, -1): q = np.linspace(-1, 1, 70)[None]; add(f'dw{sx}{c}', 'dia', (sx * x[:, c, None], y[:, c, None] * q, z[:, c, None] - (1 if c == 0 else -1) * .05 * (np.exp(-((np.abs(q) - .55) / .1) ** 2)) * tp), (0, 0, 1 if c == 0 else -1), gold=1)
# --- khoi giua
oh = Orn('hub'); zz = np.linspace(sh.wz(sh.HUBZ[0]), sh.wz(sh.HUBZ[1]), 400); a = np.linspace(sh.HUBL[0], sh.HUBL[-1], 400); w = np.linspace(-1, 1, 21) * .22
px, py = (np.mean([sh.hub(np.clip(a + k, sh.HUBL[0], sh.HUBL[-1]))[i] for k in w], 0) for i in (0, 1)); n = np.stack([np.gradient(py), -np.gradient(px)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign(np.sum(n * np.stack([px, py], 1), 1, keepdims=True))
A, Z = np.meshgrid(a, zz); H, g, bl, vn = (oh(k, A, Z) for k in ('H', 'gold', 'blue', 'vine')); H = H - .10 * bl
for sy in (-1, 1): add(f'h{sy}', 'hub', (px[None] + n[None, :, 0] * H, sy * (py[None] + n[None, :, 1] * H), Z), np.stack([px, sy * py, 0 * px], -1)[None], gold=np.clip(g + (1 - g - bl) * .45, 0, 1), blue=bl, ground=np.clip((1 - g - bl) * .55, 0, 1))
# --- da quy: mat cat phang
t, rr = np.meshgrid(np.linspace(0, 2 * pi, 360), np.linspace(0, 1, 160)); gx, gz = sh.gem_out(t); pol = lambda n, o: rr * np.cos(pi / n) / np.cos((t + o) % (2 * pi / n) - pi / n)
h = np.minimum.reduce([np.full(rr.shape, .92), .92 - (pol(8, 0) - .40) * .80, 1.22 - pol(8, pi / 8) * 1.02, 1.75 - pol(8, 0) * 1.72]); h = np.clip(h, 0, 1)
for sy in (-1, 1): add(f'g{sy}', 'gem', (rr * gx, sy * (sh.GEMY - .1 + h * sh.GEMD), sh.GEMC + rr * gz), (0, sy, 0))
# --- mui giao
os_ = Orn('spear'); yy = np.linspace(10.5, 110.8, 800); v = np.linspace(-1, 1, 300); x, y, z = sh.spear(yy, v); w = np.clip(np.interp(yy, *sh.SP.T) * sh.PX / 1.2, 0, 1)[:, None]
for k, sy in enumerate((-1, 1)):
    e = st[k]; g, bk = os_('gold', x, z), os_('black', x, z); s = np.clip(1 - g - bk, 0, 1); base = cov(z[:, :1] * 0 + yy[:, None] - 108.6, .8)
    H = os_('H', x, z) + s * (e('dent', x, z) - .006 * e('scr', x, z)) - .03 * np.exp(-((np.abs(v)[None] - .80) / .02) ** 2) * ss(yy, 45, 55)[:, None] * ss(-yy, -104, -98)[:, None]
    add(f's{k}', 'spear', (x, sy * np.maximum(y + H * w, 0), z), (0, sy, 0), gold=np.maximum(g, base * (1 - bk)), black=bk, scr=e('scr', x, z) * s)
q = np.linspace(-1, 1, 60)[:, None]; add('scap', 'spear', (np.repeat(x[-1:], 60, 0), q * y[-1:], z[-1:]), (0, 0, -1), gold=1)

# --- truc tron xoay
NT = 400; th = np.linspace(0, 2 * pi, NT) + pi / 2; ph = (th + pi / 2 + pi) % (2 * pi) - pi       # ph = 0 o mat truoc
def rep(n, off=0): return ((ph / (2 * pi) * n + off + .5) % 1 - .5) * 2            # -1..1 trong mot o, tam o mat truoc
for S in dict.fromkeys(s[0] for s in sh.SEG):
    SS = [s for s in sh.SEG if s[0] == S]; Y0, Y1 = SS[0][2], SS[-1][3]; y = np.linspace(Y0, Y1, max(30, int((Y1 - Y0) * sh.PX / ST))); r = lath_r(SS, y)[:, None]
    H = np.zeros((len(y), NT)); M = {k: np.zeros((len(y), NT)) for k in KEY}
    for s in SS:
        m = (y >= s[2]) & (y <= s[3]); _, k, y0, y1, r0, r1, rt, mt = s; yy = y[m][:, None]; t = (yy - y0) / (y1 - y0); c = 2 * t - 1; hg = (y1 - y0) * sh.PX; R = r[m]; h = np.zeros((m.sum(), NT)); d = {}
        if mt in ('gold', 'rope', 'beadg'):
            d['gold'] = 1.
            if mt == 'rope': h = .055 * np.cos(ph * 34 + c * 2.2)[...] * (1 - c ** 2)
            elif mt == 'beadg': b = ln(np.hypot(rep(22)[None] * pi * R / 22, c * hg / 2), .27) * 1.; h = b * .16 - .10 * (np.abs(c) < .5); gb = (b > 0) | (np.abs(c) > .5); d = {'gold': gb * 1., 'ground': 1. - gb}
            else: h = -.03 * np.exp(-((np.abs(c) - .62) * hg / 2 / .045) ** 2) * (hg > 1.0)
        elif mt == 'bead':
            n = 14; b = ln(np.hypot(rep(n)[None] * pi * R / n, c * hg / 2), min(.30, hg / 2 * .8)); h = b * .24; g = b > 0; d = {'gold': g * 1., 'ground': 1. - g}
        elif mt == 'flute':
            f = np.abs(rep(20))[None]; b = (np.abs(c) < .72); h = -.09 * ln(f, .62) * b; d = {'gold': 1. - .8 * (f < .5) * b, 'ground': .8 * (f < .5) * b}
        elif mt == 'orn':
            a_ = rep(8, .5)[None]; q = np.hypot(a_ * .9, c * .9); f = np.abs(np.abs(a_) - (1 - np.abs(c) ** 1.6) * .62); b = ln(f, .20); h = b * .10; b2 = np.abs(c) > .86; d['gold'] = np.maximum(b > 0, b2) * 1.; d['ground'] = 1 - d['gold']; h = np.maximum(h, b2 * .06)
        elif mt == 'waist':
            a_ = rep(4)[None]; l = np.abs(a_) / .82 + np.abs(c) / .92; w_ = .06; e1, e2 = np.abs(l - .46), np.abs(l - 1.0); l2 = np.abs(rep(4, .5)[None]) / .50 + np.abs(c) / .92; e3 = np.abs(l2 - 1)
            g = np.maximum(np.maximum(ln(e1, w_), ln(e2, w_ * .9)), .0); g3 = ln(e3, .045) * (l > 1.05); h = .10 * g + .06 * g3 + .05 * np.clip(1 - l / .46, 0, 1); p = cov(.41 - l, 25); gg = np.maximum(cov(.055 - e1, 40), np.maximum(cov(.05 - e2, 40), cov(.035 - e3, 40) * (l > 1.05)))
            edge = np.abs(c) > .955; gg = np.maximum(gg, edge); d = {'gold': gg, 'pearl': p * (1 - gg), 'black': ((l > .5) & (l < .95)) * .55 * (1 - gg)}; d['blue'] = 1 - gg - d['pearl'] - d['black']
        elif mt == 'teal':
            f = np.abs(np.abs(c) - .42); h = -.05 * np.exp(-(c / .09) ** 2) + .05 * ln(np.abs(np.abs(c) - .46), .34); g = cov(.05 - np.abs(np.abs(c) - .93), 40); k_ = cov(.09 - np.abs(c), 30); d = {'teal': 1 - np.maximum(g, k_), 'gold': g, 'black': k_ * (1 - g)}
        elif mt == 'blue':
            h = .03 * np.cos(rep(12)[None] * pi) * (1 - c ** 2); g = cov(.045 - np.abs(np.abs(rep(12))[None] - 1), 30); d = {'gold': g * .8, 'blue': 1 - g * .8}
        elif mt == 'grip':
            nx, ny = 4, 4; a_ = rep(nx)[None]; b_ = ((t * ny) % 1 - .5) * 2; l = np.abs(a_) / .66 + np.abs(b_) / .74; e = np.abs(np.abs(a_) + np.abs(b_) - 1.28); s1 = ln(e, .085); z1 = np.abs(((np.abs(a_) + np.abs(b_)) * 7) % 1 - .5)
            bl = cov(1 - l, 12); h = .07 * ln(np.clip(l, 0, 1), 1.0) * (l < 1) + .055 * s1 * (l > 1) - .012 * (l > 1) * (s1 <= 0) * (z1 < .12); e4 = np.abs(l - 1.06); h = h - .04 * np.exp(-(e4 / .05) ** 2)
            edge = np.abs(c) > .985; d = {'blue': bl * .85, 'pearl': bl * .15, 'black': 1 - bl}
        elif mt == 'shaft':
            d['black'] = np.ones(h.shape); d['blue'] = np.zeros(h.shape); d['gold'] = np.zeros(h.shape)
            for ys in (325, 571.6, 628.2):
                e = np.abs(yy - ys) * sh.PX; b = np.broadcast_to(cov(.24 - e), h.shape); g = np.broadcast_to(cov(.045 - np.abs(e - .29)), h.shape); d['blue'] = np.maximum(d['blue'], b); d['gold'] = np.maximum(d['gold'], g); h = h + .03 * ln(np.abs(e - .29), .06)
            d['black'] = np.clip(1 - d['blue'] - d['gold'], 0, 1)
        elif mt == 'mosaic':
            a_ = rep(3)[None]; c_ = np.broadcast_to(c, h.shape); a_ = np.broadcast_to(a_, h.shape); q = (np.abs(a_ / .80) ** 2.6 + np.abs(c_ / .93) ** 2.6) ** (1 / 2.6); fr = ln(np.abs(q - .97), .06); ins_ = q < .92
            f = np.cos(a_ * 4.2) + np.cos(c_ * 7.2); p = np.maximum(cov(.40 - np.abs(f), 5), f > 1.66) * ins_; dot = (f > 1.66) & ins_; g = cov(.055 - np.abs(q - .97), 30); out = q > 1.02
            a2 = np.abs(np.broadcast_to(np.abs(rep(3, .5))[None], h.shape)); g2 = ln(np.abs(a2 / .16 + np.abs(c_) / .75 - 1), .30) * out; g = np.maximum(g, g2 > .25); h = .10 * fr + .045 * p - .03 * ins_ + .07 * dot + .07 * g2; d = {'gold': g, 'pearl': p * (1 - g)}; d['ground'] = out * (1 - g); d['blue'] = np.clip(1 - g - d['pearl'] - d['ground'], 0, 1)
        elif mt == 'ferrule':
            f = np.abs(rep(12))[None]; b = ss(t, .16, .26) * ss(-t, -.93, -.84); h = .07 * (1 - f ** 2) * b - .05 * np.exp(-((t - .09) / .02) ** 2); d['gold'] = 1.
        elif mt == 'cone':
            f = np.abs(rep(8))[None]; b = ss(t, .05, .14) * (1 - t); h = -.10 * ln(1 - f, .22) * b - .06 * np.exp(-((t - .045) / .012) ** 2) ; h = h * np.clip((1 - t) * 8, 0, 1); d['gold'] = 1.
        H[m] = np.broadcast_to(h, (m.sum(), NT))
        for q_, w_ in d.items(): M[q_][m] = np.broadcast_to(w_, (m.sum(), NT))
    H = np.concatenate([H]); rr = np.maximum(r + H, 0); add('l' + S, 'lathe', (rr * np.cos(th), rr * np.sin(th), sh.wz(y)[:, None]), np.stack([np.cos(th), np.sin(th), 0 * th], -1)[None], **M)
# --- phim, nut, thanh
for n, o, ax, prof in sh.REV:
    P, _, rf = rev(n, o, ax, prof, 90, dense=520 if n in ('rod', 'wire') else 130); P = np.stack(P, -1); k = 4
    for _ in range(k): P[1:-1] = .25 * P[:-2] + .25 * P[2:] + .5 * P[1:-1]
    if n[0] in 'kb' and n not in ('rod', 'wire'):
        axv = np.array(ax, float); d = (P - np.array(o)) @ axv; rad = np.linalg.norm(P - np.array(o) - d[..., None] * axv, axis=-1); mx = rad.max(); top = d > d.max() * .8; P = P - axv * (.045 * np.exp(-((rad - mx * .52) / .06) ** 2) * top)[..., None]
    add('r' + n, 'keys', tuple(P[..., i] for i in range(3)), rf, gold=1)
a, t = np.meshgrid(np.linspace(-1, 1, 200), np.linspace(-1, 1, 380)); x, y, z = sh.lip(a, t); q = np.hypot(a / .42, t / .15); H = -.20 * ss(-q, -1.05, -.8) + .06 * np.exp(-((q - 1.25) / .16) ** 2) - .04 * np.exp(-((np.maximum(np.abs(a), np.abs(t)) - .80) / .035) ** 2); r = np.hypot(x, y); hole = ss(-q, -1.0, -.85)
add('lip', 'lip', (x * (1 + H / r), y * (1 + H / r), z), (1, 0, 0), gold=1 - hole, ground=hole)


def curvature(P, step):
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); out = 0
    for ax in (0, 1):
        d = np.linalg.norm(np.gradient(P, axis=ax), axis=-1); k = max(1, int(round(step / max(np.median(d), 1e-6)))); n = P.shape[ax]; idx = np.arange(n); A, B = np.take(P, np.clip(idx - k, 0, None), ax), np.take(P, np.clip(idx + k, None, n - 1), ax)
        l = np.linalg.norm(A - P, axis=-1) * np.linalg.norm(B - P, axis=-1); e = np.ones(n); e[:k] = e[-k:] = 0; out = out - np.clip(np.sum((A + B - 2 * P) * N, -1) / np.maximum(l, 2e-4), -60, 60) * (e[:, None] if ax == 0 else e[None])
    return out
C = collection("RIU_HIGH"); nv = 0
for grp in dict.fromkeys(g.group for g in HG):
    gs = [g for g in HG if g.group == grp]; V = np.concatenate([g.P.reshape(-1, 3) for g in gs]) / 100; off = np.cumsum([0] + [g.P.shape[0] * g.P.shape[1] for g in gs]); F = np.concatenate([g.faces(o) for g, o in zip(gs, off)])
    me = bpy.data.meshes.new("HIGH_" + grp); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    def attr(n, arrs): at = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", np.concatenate([np.stack([x.reshape(-1) for x in q] + [np.ones(q[0].size)], 1) for q in arrs]).astype(np.float32).ravel())
    attr("MatA", [[g.attr[k] for k in KEY[:3]] for g in gs]); attr("MatB", [[g.attr[k] for k in KEY[3:6]] for g in gs])
    attr("Curv", [(np.clip(curvature(g.P, .04) / 24 + .5, 0, 1), np.clip(curvature(g.P, .11) / 12 + .5, 0, 1), g.attr['scr']) for g in gs])
    if grp == 'gem': me.polygons.foreach_set("use_smooth", np.zeros(len(F), bool))
    C.objects.link(bpy.data.objects.new("HIGH_" + grp, me)); nv += len(V); print("HIGH", grp, len(V), flush=True)
print("tong dinh", nv, "giay", round(time.time() - t0))
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=T + "/Riu_High.blend", compress=False)
