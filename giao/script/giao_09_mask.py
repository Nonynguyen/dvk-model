"""Tach mau cua giao_05_mau thanh lop: mesh map + mask cho Painter. Cung cong thuc, cung nhieu.  python giao_09_mask.py tmp"""
import sys, os, glob, numpy as np
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import giao_shape as sh; from giao_05_mau import noise3, ss, f32, T, R
O = os.path.dirname(os.path.abspath(__file__)) + '/../painter/'
KH = dict(thep=(.76, 1.14), den=(.50, 1.25), da=(.75, 1.25), nen=(.75, 1.25), vang=(.90, 1.10))     # khoang sang toi cua nen tung chat; lop nen = muc sang, lop "toi" = muc toi
def work(g):
    d = next(np.load(f) for f in glob.glob(f'{T}/bake_*.npz') if g + '_idx' in np.load(f)); G = lambda k: d[f'{g}_{k}'].astype(f32); hit = d[g + '_hit'].copy(); P = (G('POS') - np.array([.5, .5, .6], f32)) / np.array([1, 1, .3], f32) * 100
    y = sh.CY - P[:, 2] / sh.PX; xo = np.interp(y, sh.BO[:14, 1], sh.BO[:14, 0]) * sh.PX; blade = (y < 960) & (g == 'A'); hit &= ~(blade & (y < 893) & (xo - np.abs(P[:, 0]) < .05) & (G('AO')[:, 0] < .6))
    idx = d[g + '_idx'][hit]; P = P[hit]; y = y[hit]; xo = xo[hit]; blade = blade[hit]; A, CV, N, AO = (G(k)[hit] for k in ('MatA', 'Curv', 'NORMAL', 'AO')); AO = AO[:, 0]
    fbm = lambda sc, seed, n=3, st=(1, 1, 1): sum(noise3(P * np.array(st, f32) * sc * 2 ** i, seed + i) * .5 ** i for i in range(n)) / sum(.5 ** i for i in range(n))
    gold, gr, dk = np.clip(A.T, 0, 1); steel = np.clip(1 - gold - gr - dk, 0, 1); W = np.stack([steel, gold, dk, gr], -1); W /= np.maximum(W.sum(-1, keepdims=True), 1e-6); ws, wg, wd, wr = W.T
    cx, cc = np.clip(CV[:, 0] - .5, 0, .5) * 2, np.clip(.5 - CV[:, 0], 0, .5) * 2; scr = CV[:, 2]; crev = np.clip(1 - AO, 0, 1); n1, n2, n3 = fbm(.55, 1), fbm(2.4, 7), fbm(9, 13, 2); st = fbm(3, 21, 3, (3.2, 3.2, .06))
    # moi chat: lop nen + cac lop con tron lan luot (dung thu tu giao_05_mau) -> trong so cuoi -> mask tinh tu lop tren xuong, nen xep chong ra dung ca o mep mem
    lea = ((y > 1335) & (y < 1852)).astype(f32); toi = lambda k, f: np.clip((KH[k][1] - f) / (KH[k][1] - KH[k][0]), 0, 1); c1 = lambda a: np.clip(a, 0, 1)
    E = ss(-(xo - np.abs(P[:, 0])), -.55, -.06) * blade * (y < 893); wear = c1(ss(cx, .10, .45) * .7 + E * .9); cav = c1(ss(crev, .12, .72) * .85 + ss(cc, .04, .35) * .55 - ss(cx, .05, .4) * .55)
    CHAT = [(ws, 'thep', [('thep_toi', toi('thep', .80 + .30 * n1 + .07 * (st - .5))), ('thep_lanh', ss(fbm(.22, 41, 2), .45, .85) * .35), ('thep_canh', c1(wear * (.75 + .4 * (n3 - .5)))), ('thep_xuoc', c1(ss(scr, .35, 1.0) * .22))]),
     (wd * (1 - lea), 'den', [('den_toi', toi('den', .62 + .5 * n1 + .5 * (st - .5))), ('den_mon', c1(ss(cx, .10, .5) * .6 + scr * .8 + ss(n3 * .5 + st * .5, .62, .75) * .25))]),
     (wd * lea, 'da', [('da_toi', toi('da', .7 + .6 * n2)), ('da_mon', ss(cx, .10, .5) * .45)]), (wr, 'nen', [('nen_toi', toi('nen', .7 + .6 * n2))]),
     (wg, 'vang', [('vang_toi', toi('vang', .88 + .24 * n2)), ('vang_ranh', cav), ('vang_go', c1(ss(cx, .18, .7) * .6 * (1 - cav))), ('vang_loang', ss(n1, .58, .75) * .35)])]
    near = ss(crev, .10, .55); gi = np.clip(ss(n2 * .55 + n3 * .30 + near * .55, .70, .90) * ws * (1 - E * .7) * .6, 0, .8); gs = ss(n3, .4, .7); ban = c1(ss(crev, .35, .9) * (.35 + .8 * n2)) * .5; V = []
    for w, k, con in CHAT:
        nh = [(k, w)]
        for q, a in con: nh = [(u, v * (1 - a)) for u, v in nh] + [(q, w * a)]
        V += nh
    V = [(u, v * (1 - gi) * (1 - ban)) for u, v in V] + [('gi', gi * (1 - gs) * (1 - ban)), ('gi_sang', gi * gs * (1 - ban)), ('ban', ban)]; M = {}; con_lai = np.ones(len(y), f32)
    for u, v in V[::-1]: M[u] = np.where(con_lai > 1e-3, v / np.maximum(con_lai, 1e-3), 0); con_lai = np.clip(con_lai - v, 0, 1)
    M.pop('thep'); M = dict(list(M.items())[::-1])
    return g, idx, {k: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8) for k, v in M.items()}, dict(N=N, AO=AO, CV=CV[:, 0], POS=np.clip(P / np.array([60, 60, 260], f32) + np.array([.5, .5, .6], f32), 0, 1), ID=np.stack([ws * .4 + wg, wg * .8 + ws * .5 + wr * .2, ws * .6 + wr], 1))
if __name__ == '__main__':
    with Pool(4) as p: res = p.map(work, list('CABFDEG'), chunksize=1)
    idx = np.concatenate([r[1] for r in res]); m = np.full(R * R, -1, np.int32); m[idx] = np.arange(len(idx), dtype=np.int32); m = m.reshape(R, R); np.save(T + '/trong.npy', (m >= 0)[::-1])
    for _ in range(10):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1), (1, -1), (0, -1), (1, 1), (0, 1)): r = np.roll(m, s, ax); m = np.where(m < 0, r, m)
    m = m[::-1]; ok = m >= 0; mi = np.where(ok, m, 0); u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); cat = lambda k: np.concatenate([r[3][k] for r in res])
    def put(a, name, fill, d): v = a[mi]; v[~ok] = fill; Image.fromarray(v).save(O + d + '/' + name + '.png', compress_level=1); return name
    with ThreadPoolExecutor(4) as ex:
        J = [ex.submit(put, np.concatenate([r[2][k] for r in res]), 'm_' + k, 0, 'mask') for k in res[0][2]]
        J += [ex.submit(put, u8(cat('N') * .5 + .5), 'Giao_N', (128, 128, 255), 'mesh'), ex.submit(put, u8(cat('AO') ** .9), 'Giao_AO', 255, 'mesh')] + [ex.submit(put, u8(cat(a)), 'Giao_' + b, f, 'mesh') for a, b, f in (('CV', 'Curv', 128), ('POS', 'Pos', 0), ('ID', 'ID', 0))]; print([j.result() for j in J])
