"""A07 buoc 4 (python he thong): ghep bake thanh T_Sword_BC / _N / _ORM 2048 va mat na ID, curvature.
python a07_04_texture.py <thu muc tam>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a07_shape as sh
T = sys.argv[1]
OUT = DVK+"/models/kiem/textures/Sword/"
b = np.load(T + "/bake.npz")
mask4 = b["mask"]
R4 = mask4.shape[0]; k = R4 // 2048
ok = (mask4 > 0) & (b["POS"].sum(-1) > 1e-4)          # bo pixel tia bake truot (POS = 0); mau tran tu lan can vao
_p = (b['POS'] - np.array([.5, .5, .25])) / np.array([1, 1, .5]) * 100; _s = _p[..., 2] - sh.S0
ok &= ~((b['ID'].astype(np.float32).sum(-1) < .1) & (_s > -2) & (sh.f(sh.W, np.clip(_s, -2, sh.TIP)) - np.abs(_p[..., 0]) < .06) & (b['NORMAL'][..., 2].astype(np.float32) * 2 - 1 < .5))   # canh chem: tia vong sang mat sau
del _p, _s
print('pixel truot trong dao: %.3f%%' % (100 * ((mask4 > 0) & ~ok).sum() / (mask4 > 0).sum()))
def down(a, w=ok):
    """thu nho co trong so mat na (khong keo nen vao mep dao)"""
    a = a.astype(np.float32); a = a[..., None] if a.ndim == 2 else a
    q = lambda x: x.reshape(2048, k, 2048, k, -1).sum((1, 3))
    s = q(w[..., None].astype(np.float32)); return np.squeeze(q(a * w[..., None]) / np.maximum(s, 1), -1) if a.shape[-1] == 1 else q(a * w[..., None]) / np.maximum(s, 1)
cov = ok.reshape(2048, k, 2048, k).any((1, 3))
ID, CV, AO = down(b["ID"]), down(b["CURV"]), down(b["AO"])[..., 0]
AO = np.where((np.hypot(np.abs((down(b['POS'])[..., 0] - .5) * 100) - sh.HOLE[0], (down(b['POS'])[..., 2] - .25) * 200 - sh.S0 - sh.HOLE[1]) < .66) & (ID[..., 1] > .5), np.maximum(AO, .55), AO)     # hoc tron: bo vet AO den
N = down(b["NORMAL"].astype(np.float32) * 2 - 1); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
P = down((b["POS"] - np.array([.5, .5, .25])) / np.array([1, 1, .5])) * 100       # cm
x, y, z = P[..., 0], P[..., 1], P[..., 2]; s = z - sh.S0
gold, silver, ground = (np.clip(ID[..., i], 0, 1) for i in range(3))
steel = np.clip(1 - gold - silver - ground, 0, 1)
convex, concave = np.clip(CV[..., 0] - .5, 0, .5) * 2, np.clip(.5 - CV[..., 0], 0, .5) * 2
convL, concL = np.clip(CV[..., 1] - .5, 0, .5) * 2, np.clip(.5 - CV[..., 1], 0, .5) * 2
scr = CV[..., 2]


def noise3(p, seed):
    """value noise 3D lien tuc qua duong noi UV (theo toa do vat the)"""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); h = (i + o) @ np.array([73856093, 19349663, 83492791]) + seed * 9781
        h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff; h = (h ^ (h >> 16)) & 0xffff
        out = out + h / 65535. * np.prod(np.where(o, f, 1 - f), -1)
    return out
def fbm(sc, seed, n=4, st=(1, 1, 1)):
    q = P * np.array(st) * sc; return sum(noise3(q * 2**i, seed + i) * .5**i for i in range(n)) / sum(.5**i for i in range(n))
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
C = lambda h: lin(hexc(h))
mix = lambda a, c, t: a * (1 - t[..., None]) + c * t[..., None]
ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))

n1, n2, n3 = fbm(.55, 1), fbm(2.4, 7), fbm(9, 13, 3)
streak = fbm(3.0, 21, 3, (3.2, 3.2, .06))                 # van keo doc luoi
crev = np.clip(1 - AO, 0, 1)
# --- thep luoi: toi, canh sang
w = sh.f(sh.W, np.clip(s, -2, sh.TIP)); edge = np.clip(w - np.abs(x), 0, 9)
blade = steel > .02
E = ss(-edge, -.42, -.05) * (s > -1)                      # dai mai sat canh chem
wear = np.clip(ss(convex, .10, .45) * .7 + E * .9, 0, 1)
bc_s = C("#6C6F7F") * (.72 + .36 * n1 + .22 * (streak - .5))[..., None]
bc_s = mix(bc_s, C("#A9AEBB"), np.clip(wear * (.75 + .4 * (n3 - .5)), 0, 1))
bc_s = mix(bc_s, C("#B9BDC8"), np.clip(scr * .55, 0, 1))
ro_s = .34 + .10 * (n2 - .5) + .10 * (streak - .5) - .08 * wear + .10 * scr
# --- vang co: go sang, ranh toi
cav = np.clip(ss(crev, .12, .72) * .85 + ss(concave, .04, .35) * .55 - ss(convex, .05, .4) * .55, 0, 1)
bc_g = mix(C("#C7AF81") * (.88 + .24 * n2)[..., None], C("#523F27"), cav)
bc_g = mix(bc_g, C("#E0CDA4"), np.clip(ss(convex, .18, .7) * .6 * (1 - cav), 0, 1))
bc_g = mix(bc_g, C("#9A7440"), ss(n1, .58, .75) * .35)
glyph = (s > 10.8) * (s < 39.5) * ss(np.interp(s, *sh.K([(9.6, float(sh.f(sh.Gk, 9.6))), (30, float(sh.f(sh.Gk, 30))), (34, .88), (37.5, .52), (40.6, 0)])) + .1 - np.interp(s, [10, 30, 38], [.42, .33, .3]) - np.abs(x), .08, .14) * (np.abs(z) > 24)
bc_g = mix(bc_g, C("#D8D3C4") * (1 - .5 * cav)[..., None], glyph * .8)      # ky tu sang bac nhu anh
ro_g = .33 + .30 * cav + .10 * (n2 - .5) - .06 * ss(convex, .2, .7)
# --- bac lam (can, o bac)
cavs = np.clip(ss(crev, .15, .75) * .9 + ss(concave, .05, .4) * .4 - ss(convex, .1, .5) * .3, 0, 1)
bc_v = mix(C("#A2AAC2") * (.86 + .28 * n1)[..., None], C("#2E3448"), cavs)
bc_v = mix(bc_v, C("#C9CFDD"), np.clip(ss(convex, .12, .5) * .55 * (1 - cavs), 0, 1))
panel = (np.abs(x) > 3) * (s < 1)                          # o bac tren canh chan tay: anh tim xam, toi hon
bc_v = mix(bc_v, C("#8D88A2") * (.7 + .6 * n2)[..., None], panel * .75 * (1 - cavs))
ro_v = .28 + .28 * cavs + .12 * (n2 - .5) + .05 * (n3 - .5)
# --- nen toi giua hoa van
gk = ss(-s, -1.5, -.5); rk = (1 - gk) * ss(-s, -11.5, -9.5)      # concept: nen chan tay vang nau, goc luoi nau, dai ky tu toi
bc_k = (C("#2E231A") * (1 - gk - rk)[..., None] + C("#8A6B40") * gk[..., None] + C("#5E4427") * rk[..., None]) * (.7 + .6 * n2)[..., None]; ro_k = .62 + .15 * (n3 - .5)
W4 = np.stack([steel, gold, silver, ground], -1); W4 /= np.maximum(W4.sum(-1, keepdims=True), 1e-6)
bc = sum(W4[..., i:i + 1] * q for i, q in enumerate((bc_s, bc_g, bc_v, bc_k)))
ro = sum(W4[..., i] * q for i, q in enumerate((ro_s, ro_g, ro_v, ro_k)))
me = W4 @ np.array([1., 1., 1., .85])
# --- ban o ranh va gi nhe: tren thep sat khung vang, gan khoi giua, vet lom
near = ss(crev, .10, .55)
rust = ss(n2 * .55 + n3 * .30 + near * .55 + ss(-s, -7, 1) * .10, .66, .86) * W4[..., 0] * (1 - E * .7)
spots = ss(fbm(7, 33, 3), .70, .80) * W4[..., 0] * .4 * np.clip(near + ss(-s, -9, 0), 0, 1)
rust = np.clip(rust * .75 + spots, 0, .85)
bc = mix(bc, mix(np.broadcast_to(C("#4A2E1B"), bc.shape), C("#7A4A28"), ss(n3, .4, .7)), rust); ro = ro * (1 - rust) + .78 * rust; me = me * (1 - .75 * rust)
dirt = np.clip(ss(crev, .35, .9) * (.35 + .8 * n2), 0, 1) * (.55 - .25 * gk)
bc = mix(bc, C("#1C1712"), dirt); ro = ro * (1 - dirt) + .75 * dirt; me = me * (1 - .35 * dirt)
ao = np.clip(AO, 0, 1) ** .9


def dilate(a, m, n=24):
    """Tran mau ra ngoai mep dao >= 16 px"""
    a = a.copy(); m = m.copy()
    for _ in range(n):
        S = np.zeros_like(a); c = np.zeros(m.shape, np.float32)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            r = np.roll(a * m[..., None], (dy, dx), (0, 1)); q = np.roll(m, (dy, dx), (0, 1)); S += r; c += q
        new = (~m) & (c > 0); a[new] = S[new] / c[new][:, None]; m |= new
    return a, m
def out(name, a, fill, folder=OUT):
    a, m = dilate(a.astype(np.float32), cov); a[~m] = fill
    if name.endswith("_N"):
        v = a * 2 - 1; a = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6) * .5 + .5
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(folder + name + ".png")   # Blender: hang 0 o duoi
os.makedirs(OUT, exist_ok=True)
out("T_Sword_BC", srgb(np.clip(bc, 0, 1)), srgb(C("#6C6F7F")))
out("T_Sword_N", N * .5 + .5, np.array([.5, .5, 1]))
out("T_Sword_ORM", np.stack([ao, np.clip(ro, .16, .95), np.clip(me, 0, 1)], -1), np.array([1, .5, 1]))
col = np.array([[108, 111, 127], [199, 175, 81], [120, 160, 255], [40, 25, 15]]) / 255.
out("sword_mask_ID", W4 @ col, 0, T + "/"); out("sword_mask_Curv", np.repeat(CV[..., :1], 3, -1), .5, T + "/")
# khoang cach nho nhat giua hai dao (px o 2K)
lab = mask4[::k, ::k]; g = lab.copy(); gap = None
for i in range(1, 40):
    h = g.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        r = np.roll(g, (dy, dx), (0, 1)); q = (h == 0) & (r > 0); h[q] = r[q]
        if gap is None and ((g > 0) & (r > 0) & (g != r)).any(): gap = 2 * (i - 1)
    g = h
    if gap is not None: break
print(f"phu UV {cov.mean()*100:.1f}% ; khoang cach dao nho nhat ~{gap} px (do kieu Manhattan)")
# tu kiem kenh xanh
print("N trung binh", N[cov].mean(0).round(3), " metal TB", me[cov].mean().round(2), " rough TB", ro[cov].mean().round(2), " gi+ban %", (rust[cov] > .3).mean().round(3))
