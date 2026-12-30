"""LUU Y: models/giao/textures nay xuat tu models/giao/painter/Giao.spp; chay tep nay se GHI DE ban do. Buoc mau (python he thong): bake -> T_Giao_BC / N / ORM 4096. Cong thuc va bang mau vang, thep, ranh, ban lay tu a07_04_texture cua kiem.  python giao_05_mau.py <tam>"""
import sys, os, glob
import numpy as np
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import giao_shape as sh
T = sys.argv[1] if len(sys.argv) > 1 else 'tmp'; R = 4096; f32 = np.float32; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../../../models/giao/textures/'
ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1)); hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], f32) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(f32); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); C = lambda h: lin(hexc(h)); mix = lambda a, c, t: a * (1 - t[..., None]) + c * t[..., None]
def noise3(p, seed):
    i = np.floor(p).astype(np.int32); f = (p - i).astype(f32); f = f * f * (3 - 2 * f); out = 0
    for c in range(8):
        o = (c & 1, c >> 1 & 1, c >> 2 & 1); h = ((i[:, 0] + o[0]).astype(np.int64) * 73856093 + (i[:, 1] + o[1]).astype(np.int64) * 19349663 + (i[:, 2] + o[2]).astype(np.int64) * 83492791 + seed * 9781); h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff; h = (h ^ (h >> 16)) & 0xffff; w = 1
        for k in range(3): w = w * (f[:, k] if o[k] else 1 - f[:, k])
        out = out + h.astype(f32) / 65535 * w
    return out
def work(g):
    d = next(np.load(f) for f in glob.glob(f'{T}/bake_*.npz') if g + '_idx' in np.load(f)); G = lambda k: d[f'{g}_{k}'].astype(f32); hit = d[g + '_hit'].copy(); P = (G('POS') - np.array([.5, .5, .6], f32)) / np.array([1, 1, .3], f32) * 100
    y = sh.CY - P[:, 2] / sh.PX; xo = np.interp(y, sh.BO[:14, 1], sh.BO[:14, 0]) * sh.PX; blade = (y < 960) & (g == 'A'); hit &= ~(blade & (y < 893) & (xo - np.abs(P[:, 0]) < .05) & (G('AO')[:, 0] < .6))
    idx = d[g + '_idx'][hit]; P = P[hit]; y = y[hit]; xo = xo[hit]; blade = blade[hit]; A, CV, N, AO = (G(k)[hit] for k in ('MatA', 'Curv', 'NORMAL', 'AO')); AO = AO[:, 0]
    fbm = lambda sc, seed, n=3, st=(1, 1, 1): sum(noise3(P * np.array(st, f32) * sc * 2 ** i, seed + i) * .5 ** i for i in range(n)) / sum(.5 ** i for i in range(n))
    gold, gr, dk = np.clip(A.T, 0, 1); steel = np.clip(1 - gold - gr - dk, 0, 1); W = np.stack([steel, gold, dk, gr], -1); W /= np.maximum(W.sum(-1, keepdims=True), 1e-6)
    cx, cc = np.clip(CV[:, 0] - .5, 0, .5) * 2, np.clip(.5 - CV[:, 0], 0, .5) * 2; scr = CV[:, 2]; crev = np.clip(1 - AO, 0, 1); n1, n2, n3 = fbm(.55, 1), fbm(2.4, 7), fbm(9, 13, 2); st = fbm(3, 21, 3, (3.2, 3.2, .06))
    # thep: cung cong thuc kiem, nen sam hon theo concept giao
    E = ss(-(xo - np.abs(P[:, 0])), -.55, -.06) * blade * (y < 893); wear = np.clip(ss(cx, .10, .45) * .7 + E * .9, 0, 1); s_ = C("#53555F") * (.80 + .30 * n1 + .07 * (st - .5))[:, None]; s_ = mix(s_, C("#33343C"), ss(fbm(.22, 41, 2), .45, .85) * .35); s_ = mix(s_, C("#A9AEBB"), np.clip(wear * (.75 + .4 * (n3 - .5)), 0, 1)); s_ = mix(s_, C("#B9BDC8"), np.clip(ss(scr, .35, 1.0) * .22, 0, 1)); rs = .36 + .10 * (n2 - .5) + .03 * (st - .5) - .08 * wear + .05 * scr
    # vang co: nguyen van kiem
    cav = np.clip(ss(crev, .12, .72) * .85 + ss(cc, .04, .35) * .55 - ss(cx, .05, .4) * .55, 0, 1); g_ = mix(C("#C7AF81") * (.88 + .24 * n2)[:, None], C("#523F27"), cav); g_ = mix(g_, C("#E0CDA4"), np.clip(ss(cx, .18, .7) * .6 * (1 - cav), 0, 1)); g_ = mix(g_, C("#9A7440"), ss(n1, .58, .75) * .35); rg = .33 + .30 * cav + .10 * (n2 - .5) - .06 * ss(cx, .2, .7)
    # than thep den, dai da o tay cam
    lea = ((y > 1335) & (y < 1852)).astype(f32); d_ = C("#38332F") * (.62 + .5 * n1 + .5 * (st - .5))[:, None]; d_ = mix(d_, C("#7A6F62"), np.clip(ss(cx, .10, .5) * .6 + scr * .8 + ss(n3 * .5 + st * .5, .62, .75) * .25, 0, 1)); l_ = mix(C("#2B2322") * (.7 + .6 * n2)[:, None], C("#6A5A50"), ss(cx, .10, .5) * .45); d_ = mix(d_, l_, lea); rd = (.46 + .16 * (st - .5) + .1 * (n2 - .5)) * (1 - lea) + (.66 + .12 * (n3 - .5)) * lea; md = .75 * (1 - lea) + .05 * lea
    k_ = C("#654A2B") * (.7 + .6 * n2)[:, None]; rk = .62 + .15 * (n3 - .5)
    bc = W[:, :1] * s_ + W[:, 1:2] * g_ + W[:, 2:3] * d_ + W[:, 3:] * k_; ro = W[:, 0] * rs + W[:, 1] * rg + W[:, 2] * rd + W[:, 3] * rk; me = W[:, 0] + W[:, 1] + W[:, 2] * md + W[:, 3] * .85
    near = ss(crev, .10, .55); rust = np.clip(ss(n2 * .55 + n3 * .30 + near * .55, .70, .90) * W[:, 0] * (1 - E * .7) * .6, 0, .8); bc = mix(bc, mix(np.broadcast_to(C("#4A2E1B"), bc.shape), C("#7A4A28"), ss(n3, .4, .7)), rust); ro = ro * (1 - rust) + .78 * rust; me = me * (1 - .75 * rust)
    dirt = np.clip(ss(crev, .35, .9) * (.35 + .8 * n2), 0, 1) * .5; bc = mix(bc, C("#1C1712"), dirt); ro = ro * (1 - dirt) + .75 * dirt; me = me * (1 - .35 * dirt); u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    return g, idx, u8(srgb(np.clip(bc, 0, 1))), u8(N * .5 + .5), u8(np.stack([np.clip(AO, 0, 1) ** .9, np.clip(ro, .16, .95), me], 1)), u8(W @ np.array([[.42, .44, .5], [.78, .69, .32], [.35, .2, .15], [.15, .1, .4]], f32)), float((~hit).mean())
if __name__ == '__main__':
    with Pool(4) as p: res = p.map(work, list('CABFDEG'), chunksize=1)
    print({r[0]: f'{len(r[1])} px, bo {r[6] * 100:.2f}%' for r in res}); idx = np.concatenate([r[1] for r in res]); assert len(np.unique(idx)) == len(idx), 'UV chong'; print('pixel UV chong nhau: 0, phu %.1f%%' % (len(idx) / R / R * 100)); m = np.full(R * R, -1, np.int32); m[idx] = np.arange(len(idx), dtype=np.int32); m = m.reshape(R, R)
    for _ in range(10):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1), (1, -1), (0, -1), (1, 1), (0, 1)): r = np.roll(m, s, ax); m = np.where(m < 0, r, m)
    m = m[::-1]; ok = m >= 0; mi = np.where(ok, m, 0); os.makedirs(OUT, exist_ok=True)
    def put(k, name, fill): v = np.concatenate([r[k] for r in res])[mi]; v[~ok] = fill; Image.fromarray(v).save(name, compress_level=4); return name
    with ThreadPoolExecutor(4) as ex: print([j.result() for j in [ex.submit(put, 2, OUT + 'T_Giao_BC.png', (83, 85, 95)), ex.submit(put, 3, OUT + 'T_Giao_N.png', (128, 128, 255)), ex.submit(put, 4, OUT + 'T_Giao_ORM.png', (255, 128, 255)), ex.submit(put, 5, T + '/id.png', (30, 30, 30))]])
