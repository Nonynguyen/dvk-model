"""Buoc 5 (python he thong): ghep bake thanh mesh map + mask cho tung lop Painter. Cong thuc mon, ranh, ban theo a07_04_texture cua kiem.  python riu_05_mask.py <tam>"""
import sys, os, numpy as np
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import riu_shape as sh
T = sys.argv[1] if len(sys.argv) > 1 else 'tmp'; R = 4096; O = os.path.dirname(os.path.abspath(__file__)) + '/../painter/'
FI = {}.fromkeys(('lathe', 'spear', 'gem', 'lip', 'blade', 'dia', 'hub', 'keys', 'wing'), 'a')
f32 = np.float32; ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
def noise3(p, seed):
    i = np.floor(p).astype(np.int32); f = (p - i).astype(f32); f = f * f * (3 - 2 * f); out = 0
    for c in range(8):
        o = (c & 1, c >> 1 & 1, c >> 2 & 1); h = ((i[:, 0] + o[0]).astype(np.int64) * 73856093 + (i[:, 1] + o[1]).astype(np.int64) * 19349663 + (i[:, 2] + o[2]).astype(np.int64) * 83492791 + seed * 9781)
        h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff; h = (h ^ (h >> 16)) & 0xffff; w = 1
        for k in range(3): w = w * (f[:, k] if o[k] else 1 - f[:, k])
        out = out + h.astype(f32) / 65535 * w
    return out
def work(g):
    d = np.load(f'{T}/bake_{FI[g]}.npz'); G = lambda k: d[f'{g}_{k}'].astype(f32); hit = d[g + '_hit'].copy(); import glob; NN = d[g + '_NORMAL'].astype(f32)
    for f in sorted(glob.glob(f'{T}/bake_n*.npz'), key=os.path.getmtime):
        e = np.load(f)
        if g + '_NORMAL' in e: assert (e[g + '_idx'] == d[g + '_idx']).all(); NN = e[g + '_NORMAL'].astype(f32)
    if g in ('blade', 'spear'):             # canh chem: tia vong sang mat sau -> bo, lay tu lan can
        p = (d[g + '_POS'] - np.array([.5, .5, .6], f32)) / np.array([1, 1, .35], f32) * 100; hit &= ~((np.abs(p[:, 1]) < .09) & (d[g + '_AO'][:, 0] < .6))
    idx = d[g + '_idx'][hit]
    P = ((G('POS') - np.array([.5, .5, .6], f32)) / np.array([1, 1, .35], f32) * 100)[hit]; A, B, C, N, AO = (G(k)[hit] for k in ('MatA', 'MatB', 'Curv', 'NORMAL', 'AO')); N = NN[hit]; AO = AO[:, 0]; x, y, z = P.T
    fbm = lambda sc, seed, n=3, st=(1, 1, 1): sum(noise3(P * np.array(st, f32) * sc * 2 ** i, seed + i) * .5 ** i for i in range(n)) / sum(.5 ** i for i in range(n))
    gold, gr, bl, bk, te, pe = (np.clip(v, 0, 1) for v in (*A.T, *B.T)); scr = C[:, 2]; rest = np.clip(1 - gold - gr - bl - bk - te - pe, 0, 1); gem = rest * (g == 'gem'); steel = rest * (g != 'gem'); gold = gold + (steel if g in ('lathe', 'keys', 'lip', 'hub', 'dia', 'wing') else 0); steel = steel * (g in ('blade', 'spear'))
    cx, cc = np.clip(C[:, 0] - .5, 0, .5) * 2, np.clip(.5 - C[:, 0], 0, .5) * 2; crev = np.clip(1 - AO, 0, 1)
    n1, n2, n3 = fbm(.55, 1), fbm(2.4, 7), fbm(9, 13, 2); E = np.zeros(len(x), f32)
    if g == 'blade':
        q = sh.EDGE(np.linspace(0, 1, 260)); q = np.c_[sh.wx(q[:, 0]), sh.wz(q[:, 1])].astype(f32); dm = np.full(len(x), 9, f32)
        for a in q: dm = np.minimum(dm, (x - a[0]) ** 2 + (z - a[1]) ** 2)
        E = ss(-np.sqrt(dm), -.75, -.12)
    if g == 'spear': w = np.interp(-z, -sh.wz(sh.SP[:, 0]), sh.SP[:, 1]) * sh.PX; E = ss(-(w - np.abs(x)), -.42, -.06)
    mv = {'blade': (1.3, 1.3, .25), 'spear': (3, 3, .08)}.get(g, (1, 1, 1)); streak = fbm(2.2, 21, 2, mv) if g in ('blade', 'spear') else n2; M = {}
    M['thep_toi'] = steel * np.clip(ss(fbm(.16, 41, 2), .35, .75) * .42 + ss(streak, .45, .8) * .16 + ss(crev, .1, .5) * .5, 0, 1); M['thep_lanh'] = steel * np.clip(ss(-streak, -.55, -.25) * .30, 0, 1)
    M['canh_sang'] = steel * np.clip(ss(cx, .10, .45) * .6 + E * .9, 0, 1) * (.72 + .5 * (n3 - .5)); M['xuoc'] = steel * np.clip(scr * .6, 0, 1)
    cav = np.clip(ss(crev, .14, .74) * .85 + ss(cc, .04, .35) * .5 - ss(cx, .05, .4) * .55, 0, 1); M['vang'] = gold; M['vang_loang'] = gold * ss(n1, .56, .76) * .38; M['vang_ranh'] = gold * cav; M['vang_go'] = gold * np.clip(ss(cx, .16, .65) * .7 * (1 - cav) + ss(n2, .55, .8) * .12, 0, 1); M['nen'] = gr
    glow = np.exp(-((z - 27) / 14) ** 2) if g == 'blade' else .35; M['lam'] = bl; M['lam_sang'] = bl * np.clip(glow * .42 * (.7 + .6 * streak) + ss(cx, .15, .5) * .4, 0, 1); M['lam_toi'] = bl * np.clip(ss(crev, .12, .6) * .8 + ss(n1, .5, .8) * .25 + (ss(np.abs(z - 27), 18, 38) * .45 if g == 'blade' else 0), 0, 1)
    grip = ((z < sh.wz(258.8)) & (z > sh.wz(306.6)) & (g == 'lathe')).astype(f32); M['den'] = bk; M['da_can'] = bk * grip; M['den_mon'] = bk * np.clip(ss(cx, .12, .5) * .65 + ss(n3, .68, .8) * .10, 0, 1) * (1 - .4 * grip); M['van_chim'] = bk * np.clip(scr * 2.2, 0, 1) * (g == 'wing')
    M['ngoc'] = te; M['ngoc_toi'] = te * np.clip(ss(crev, .1, .6) * .8 + ss(n1, .5, .8) * .3, 0, 1); M['kham_bac'] = pe; M['kham_toi'] = pe * np.clip(ss(crev, .15, .7) + ss(n2, .55, .8) * .3, 0, 1)
    M['da_quy'] = gem; M['da_quy_sang'] = gem * np.clip(.95 * ss(N[:, 0] * .55 - N[:, 1] * .75, .10, .55) + .5 * ss(cx, .15, .5), 0, 1)
    near = ss(crev, .10, .55); M['gi'] = np.clip(ss(n2 * .55 + n3 * .30 + near * .5, .76, .95) * .5, 0, .6) * steel * (1 - E * .7) + ss(n2 * .5 + near * .6, .8, 1.05) * gold * .25; M['ban'] = np.clip(ss(crev, .38, .92) * (.35 + .8 * n2), 0, 1) * .6 * (1 - gem)
    return g, idx, {k: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8) for k, v in M.items()}, dict(N=N, AO=AO, CV=C[:, 0], POS=np.clip(P / np.array([60, 60, 210], f32) + np.array([.5, .5, .62], f32), 0, 1), ID=np.stack([gold + pe * .6 + steel * .5, te + pe * .8 + steel * .5 + gold * .8, bl + pe + steel * .55 + gem], 1))
if __name__ == '__main__':
    with Pool(6) as p: res = p.map(work, ['lathe', 'blade', 'wing', 'dia', 'hub', 'spear', 'keys', 'gem', 'lip'], chunksize=1)
    idx = np.concatenate([r[1] for r in res]); src = np.full(R * R, -1, np.int32); src[idx] = np.arange(len(idx), dtype=np.int32); assert len(np.unique(idx)) == len(idx); m = src.reshape(R, R)
    for _ in range(12):                       # loang mep dao 24 px bang mot ban do chi so dung chung
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(m, s, ax); m = np.where(m < 0, r, m)
        for ax, s in ((1, -1), (0, -1), (1, 1), (0, 1)): r = np.roll(m, s, ax); m = np.where(m < 0, r, m)
    np.savez('models/riu/tmp/chiso.npz', m=m[::-1]); m = m[::-1]; ok = m >= 0; mi = np.where(ok, m, 0)
    def put(a, name, fill, d): v = a[mi]; v[~ok] = fill; Image.fromarray(v).save(O + d + '/' + name + '.png', compress_level=1); return name
    u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); cat = lambda k: np.concatenate([r[3][k] for r in res])
    with ThreadPoolExecutor(6) as ex:
        J = [ex.submit(put, np.concatenate([r[2][k] for r in res]), 'm_' + k, 0, 'mask') for k in res[0][2]]
        J += [ex.submit(put, u8(cat('N') * .5 + .5), 'Riu_N', (128, 128, 255), 'mesh'), ex.submit(put, u8(cat('AO') ** .9), 'Riu_AO', 255, 'mesh'), ex.submit(put, u8(cat('CV')), 'Riu_Curv', 128, 'mesh'), ex.submit(put, u8(cat('POS')), 'Riu_Pos', 0, 'mesh'), ex.submit(put, u8(cat('ID')), 'Riu_ID', 0, 'mesh')]
        print([j.result() for j in J])
