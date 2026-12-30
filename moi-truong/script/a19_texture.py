"""A19 buoc 2 (python he thong): texture atlas T_FieldWeapons BC/N/ORM 2048, tinh thang tu mat tham so + ban do do cao (khong can tia bake).
python a19_texture.py <thu muc tam co ao.npy>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a19_shape as sh
from a19_shape import noise3, fbm, ss
T = sys.argv[1]; RES, PAD = 2048, 8
OUT = DVK+"/models/moi-truong/textures/Weapons/T_FieldWeapons_"
AS, extra = sh.assets(); at, k, own = sh.atlas(AS, extra)
aol = []; AO = np.maximum(np.load(T + "/ao.npy"), .18) if os.path.exists(T + "/ao.npy") else np.ones((RES, RES), np.float32)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
C = lambda h: lin(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.)
mix = lambda a, c, t: a * (1 - t[..., None]) + c * t[..., None]


def blur(a, r, wrap):
    """trung binh truot 2 chieu (2 lan)"""
    for _ in range(2):
        for ax in (0, 1):
            n = min(r, a.shape[ax] // 2)
            if n < 1: continue
            p = [(0, 0), (0, 0)]; p[ax] = (n + 1, n); b = np.pad(a, p, mode='wrap' if ax == 1 and wrap else 'edge'); c = np.cumsum(b, ax, dtype=np.float64)
            a = (np.take(c, range(2 * n + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * n - 1), ax)) / (2 * n + 1)
    return a


def steel(P, U, V, g, sd):
    big, mid, fine, tiny = fbm(P, .16, sd, 2), fbm(P, .75, sd + 20, 3), fbm(P, 2.6, sd + 40, 2), noise3(P * 6.5, sd + 60)
    low = np.clip((10 - P[..., 2]) / 24, 0, 1)
    blade = g.tag == "blade"
    if blade: edge = 1 - np.abs(1 - 2 * U)                       # 0 o canh, 1 o giua
    else: edge = np.full(U.shape, .5)
    f = (.46 * mid + .24 * fine + .20 * big + .10 * tiny) if blade else (.29 * mid + .36 * fine + .15 * big + .20 * tiny)      # luoi: mang loang lon, it dom li ti
    bias = .11 * low + (0 if blade else .055)
    if blade:                                               # gi don o ranh giua, sat chan tay va quanh vet me; hieu chinh de thep con lo ~60%
        x_ = 1 - 2 * U; side_ = 1 if g.name.endswith("F") else -1
        bias = bias + .040 * np.exp(-(x_ / .20) ** 2) * ss(V, .25, .4) + .035 * (big - .5) * 4
        if hasattr(g, "top"):
            bias = bias + .11 * ss(P[..., 2], g.top - 13, g.top - 1)
            for zc, s_, dp, h_ in g.chips: bias = bias + .10 * np.exp(-((P[..., 2] - zc) / (h_ * .8 + .5)) ** 2) * ss(x_ * side_ * s_, .25, .95)
        else: bias = bias + .08 * ss(-V, -.18, 0)
        vis = P[..., 2] > 2; bias = bias + .51 - np.quantile((f + bias)[vis], .595)
    rust = ss(f + bias, .480, .555)                       # dom gi
    core = ss(f + bias, .54, .64)                         # tam dom: gi day, sam
    pits = ss(.5 - noise3(P * 3.4, sd + 80), .10, .30) * (.35 + .65 * rust)
    pits2 = ss(.5 - noise3(P * 7.5, sd + 90), .12, .35) * (.3 + .7 * rust)
    H = .035 * rust * (.4 + fine) + .025 * core * (tiny - .3) - .060 * pits - .022 * pits2 + .012 * mid
    streak = noise3(P * [5, 5, .35], sd + 9)
    if blade: H -= .012 * ss(noise3(P * [9, 9, .25], sd + 11), .74, .82) * (1 - rust)       # xuoc doc
    st = (C("#C6C4BE") if blade else C("#A9A6A0")) * (.74 + .46 * streak * mid * 2)[..., None]
    st = mix(st, C("#5C5650"), ss(big * .5 + fbm(P, .4, sd + 5, 2) * .5, .48, .68) * (.34 if blade else .55))    # vet xin sam
    if blade: st = mix(st, C("#DEDCD6"), np.clip(1 - edge / .10, 0, 1) * .55 * (1 - rust))
    ru = mix(np.broadcast_to(C("#7A4429"), st.shape), C("#A8623A"), ss(fine * .6 + tiny * .4, .50, .72))
    ru = mix(ru, C("#4A2A1C"), np.clip(core * .65 + pits * .55, 0, 1)); ru = ru * (.75 + .5 * mid)[..., None]
    halo = np.clip(ss(f + bias, .43, .485) - rust, 0, 1)
    bc = mix(mix(st, C("#6B4E3C"), halo * .45), ru, rust * .94)
    me = np.clip(1 - rust * 1.02 - halo * .12, 0, 1); ro = (.36 if blade else .44) + .16 * (mid - .5) + .10 * halo + rust * .40 + pits * .06
    if blade: print('thep lo tren luoi', g.name, '%.0f%%' % (100 * (rust < .5)[P[..., 2] > 2].mean()))
    return bc, H, ro, me


def wood(P, U, V, g, sd):
    ang = 2 * np.pi * U; r = np.hypot(P[..., 0] - P[..., 0].mean(1, keepdims=True), P[..., 1] - P[..., 1].mean(1, keepdims=True)) if g.closed else 0
    big_ = g.name.startswith("ST"); R0 = 7.5 if big_ else 1.75
    broken = g.tag == "broken"
    L = V * g.Lv
    q = np.stack([np.cos(ang) * R0 * (1 - V * .8 if broken else 1), np.sin(ang) * R0 * (1 - V * .8 if broken else 1), L if not broken else V * 1.2 + 9 * U], -1)
    warp = (fbm(q, [.25, .25, .05], sd + 3, 2) - .5)[..., None] * [1.4, 1.4, 0]
    q = q + warp
    s = 1.0 if big_ else 1.7
    g1 = noise3(q * [1.5 * s, 1.5 * s, .035], sd); g2 = noise3(q * [3.6 * s, 3.6 * s, .10], sd + 1); g3 = noise3(q * [6.5, 6.5, .30], sd + 2)
    cr = np.exp(-((noise3(q * [.75 * s, .75 * s, .018], sd + 4) - .5) / .016) ** 2) * ss(noise3(q * [.5, .5, .04], sd + 5), .42, .56)       # nut doc dai
    cr2 = np.exp(-((noise3(q * [1.9 * s, 1.9 * s, .05], sd + 6) - .5) / .030) ** 2) * ss(noise3(q * [.9, .9, .09], sd + 7), .45, .6)
    H = (.11 if big_ else .055) * (g1 - .5) + (.075 if big_ else .035) * (g2 - .5) + .022 * (g3 - .5) - (.30 if big_ else .11) * cr - (.12 if big_ else .05) * cr2
    if broken: H *= 1.4; cr = cr * 0; cr2 = cr2 * 0
    tone = np.clip(.45 * g1 + .35 * g2 + .2 * g3, 0, 1)
    bc = mix(np.broadcast_to(C("#40342A"), P.shape), C("#9A8871"), ss(tone, .30, .70))
    bc = mix(bc, C("#6F6A60"), ss(fbm(q, [.3, .3, .03], sd + 8, 2), .42, .66) * .55)          # bac xam
    if broken or g.name in ("SB_up",) : bc = mix(bc, C("#94744E"), (.55 if broken else .15) * (.5 + g2))
    top = ss(P[..., 2], 92, 125) * (.45 if big_ else 0); bc = mix(bc, C("#8C7657"), top * g1)
    bc = mix(bc, C("#1A1410"), np.clip(cr * .92 + cr2 * .7, 0, 1))
    z = P[..., 2]; damp = ss(-z, -34, 2); bc = bc * (1 - .5 * damp)[..., None]
    mos = ss(fbm(P, .33, sd + 12, 3) + .30 * ss(-z, -60, 5) - .10, .52, .74) * ss(-z, -62, -4) * (.62 if big_ else .4)
    bc = mix(bc, C("#3F4427") * (.55 + .8 * g3)[..., None], mos); H = H + .05 * mos * (g3 + .2)
    ro = .82 + .10 * (g2 - .5) - .14 * damp + .08 * mos
    return bc, H, ro, 0 * ro


def leather(P, U, V, g, sd):
    f1, f2, f3 = fbm(P, .8, sd, 2), fbm(P, 2.6, sd + 4, 2), noise3(P * 7, sd + 8)
    crk = np.exp(-((noise3(P * 2.4, sd + 13) - .5) / .035) ** 2)
    H = .018 * (f2 - .5) + .014 * (f3 - .5) - .035 * crk; gap = 0 * U
    if "grip" in g.name:
        z = P[..., 2]; G = 62 if g.name[0] == "A" else 57; n = 0 if g.name[0] == "A" else .3
        p = ((z / 2.3 - U + n) % 1); gap = np.exp(-((((p - .91 + .5) % 1) - .5) / .055) ** 2); st = np.exp(-((p - .10) / .03) ** 2) * (np.sin((U + z / 40) * 2 * np.pi * 26) > .2)
        H = H - .11 * gap + .03 * np.sin(np.pi * np.clip(p / .82, 0, 1)) - .02 * st
    elif "band" in g.name:
        p = (V * 3.3 + U * 1.0) % 1; gap = np.exp(-((p - .5) / .07) ** 2); H = H - .08 * gap
    bc = mix(np.broadcast_to(C("#2B1812"), P.shape), C("#61382A"), ss(f1 * .6 + f2 * .4, .36, .66))
    bc = mix(bc, C("#8A5F4A"), ss(f2, .60, .78) * .5); bc = mix(bc, C("#120B08"), np.clip(crk * .6 + gap * .8, 0, 1))
    return bc, H, .68 + .16 * (f2 - .5) + .12 * crk, 0 * U


def cloth(P, U, V, g, sd):
    x, y = V * 78, U * 30; q = np.stack([x, y, 0 * x], -1)
    f1, f2, f3 = fbm(q, .09, sd, 3), fbm(q, .5, sd + 5, 3), fbm(q, 2.5, sd + 9, 2)
    n = 11 * k                                             # px/cm: soi det ~ 4 px
    wv = .5 + .25 * np.sin(2 * np.pi * x * n / 4.4) * np.sign(np.sin(np.pi * y * n / 4.4)) + .25 * np.sin(2 * np.pi * y * n / 4.4)
    fold = np.sin(y * .75 + 2.5 * f1 + x * .05) * np.exp(-V * 2.2)
    H = .012 * wv + .16 * (f2 - .5) + .10 * fold + .02 * (f3 - .5)
    bc = mix(np.broadcast_to(C("#43201D"), P.shape), C("#64332E"), ss(f1 * .7 + f2 * .3, .34, .66))
    bc = mix(bc, C("#7E625A"), ss(f2 * .7 + V * .22, .50, .76) * .55); bc = mix(bc, C("#2A0F0E"), ss(f1 * .4 + f3 * .6, .55, .80) * .55 + .0 * V)
    bc = mix(bc, C("#3A2018"), ss(V + .25 * (f2 - .5), .62, 1.05) * .55); bc = bc * (.86 + .28 * wv * .6)[..., None]
    return bc, H, .90 + .06 * (f2 - .5), 0 * U


MAT = dict(steel=steel, wood=wood, leather=leather, cloth=cloth)
bcA = np.zeros((RES, RES, 3), np.float32); nA = np.zeros_like(bcA); oA = np.zeros_like(bcA); cov = np.zeros((RES, RES), bool); chk = []
bcA[:] = C("#5A4636"); nA[:] = (0, 0, 1); oA[:] = (1, .8, 0)
for i, (name, (x, y, w, h)) in enumerate(at.items()):
    g = own[name]; u, v = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h; U, V = np.meshgrid(u, v)
    fn = extra.get(name) or g.fn; P = fn(U, V); wrap = g.closed and name not in extra
    bc, H, ro, me = MAT[g.mat](P, U, V, g, (i * 13) % 97)
    Q = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if wrap else np.pad(P, ((0, 0), (1, 1), (0, 0)), 'reflect', reflect_type='odd')
    Hh = np.pad(H, ((0, 0), (1, 1)), 'wrap' if wrap else 'edge')
    lu = np.linalg.norm(Q[:, 2:] - Q[:, :-2], axis=-1); lv = np.linalg.norm(np.gradient(P, axis=0), axis=-1) * 2
    px = g.Lu / w, g.Lv / h; lu, lv = np.maximum(lu, px[0] * .9), np.maximum(lv, px[1] * .9)          # chan duoi: gan cuc, cho bi don
    nx, ny = -(Hh[:, 2:] - Hh[:, :-2]) / lu, -np.gradient(H, axis=0) * 2 / lv
    n = np.stack([nx, ny, np.ones_like(nx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    if g.flip: pass
    ref = blur(H, max(2, int(.35 / px[0])), wrap); cav = np.clip((ref - H) / (.05 if g.mat != "wood" else .12), 0, 1)
    assert w * h < 30000 or AO[y:y + h, x:x + w].mean() > .4, ('AO hong', g.name, float(AO[y:y + h, x:x + w].mean()))
    if w * h > 60000: aol.append((g.name, AO[y:y + h, x:x + w].mean()))
    a_ = AO[y:y + h, x:x + w]
    if g.mat == "cloth": a_ = .68 + .32 * a_                  # hai lop vai sat nhau tu che nhau khi bake: nang len
    ao = a_ * (1 - .55 * cav); bc = bc * (1 - .38 * cav)[..., None] * (.80 + .20 * a_)[..., None] * (1.0 if g.name.startswith("ST_") or g.mat == "cloth" else .60 if g.tag == "blade" else .62)
    orm = np.stack([ao, np.clip(ro, .25, .98), np.clip(me, 0, 1)], -1)
    for A, a in ((bcA, bc), (nA, n), (oA, orm)):
        a = np.pad(a, ((0, 0), (PAD, PAD), (0, 0)), 'wrap' if wrap else 'edge'); A[y - PAD:y + h + PAD, x - PAD:x + w + PAD] = np.pad(a, ((PAD, PAD), (0, 0), (0, 0)), 'edge')
    assert not cov[y - PAD:y + h + PAD, x - PAD:x + w + PAD].any(); cov[y - PAD:y + h + PAD, x - PAD:x + w + PAD] = True
    chk.append((name, g.mat, round(w / g.Lu, 1), round(h / g.Lv, 1), round(float(me.mean()), 2)))
nA[..., 1] *= -1                                            # DirectX
sv = lambda n, a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(OUT + n + ".png")
os.makedirs(os.path.dirname(OUT), exist_ok=True); sv("BC", srgb(bcA)); sv("N", nA * .5 + .5); sv("ORM", oA)
[print('AO', g_, round(float(v_), 2)) for g_, v_ in aol]; print("px/cm (ngang, doc), ti le kim loai:", *chk, sep="\n  "); print("dao", len(at), "phu ca dem", round(cov.mean(), 3), "- khong chong (assert)")
