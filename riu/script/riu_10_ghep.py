"""Ghep nen + den chop + tia + quang sang. python riu_10_ghep.py <khung,khung|all>"""
import sys, math, numpy as np
from PIL import Image
from multiprocessing import Pool
def G(a, s):                                            # gauss tach truc bang numpy
    r = int(3 * s + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2).astype('float32'); k /= k.sum()
    for ax in (0, 1):
        b = np.pad(a, [(r, r) if i == ax else (0, 0) for i in (0, 1)]); n = a.shape[ax]; o = np.zeros_like(a)
        for i, w in enumerate(k): o += w * (b[i:i + n] if ax == 0 else b[:, i:i + n])
        a = o
    return a
O = 'models/riu/tmp/aura/'; NF = 96; f32 = np.float32; rd = lambda p: np.asarray(Image.open(O + p).convert('RGB')).astype(f32) / 255; lin = lambda x: x ** 2.2
muc = lambda f: .22 + .78 * (.5 - .5 * math.cos(2 * math.pi * f / NF)) ** 1.6
def blur(a, s):                                          # lam mo o co nho cho nhanh
    k = 4 if s >= 12 else 1; h, w = a.shape; b = np.asarray(Image.fromarray(a).resize((w // k, h // k), Image.BOX)); b = G(b, s / k); return np.asarray(Image.fromarray(b).resize((w, h), Image.BICUBIC))
def lam(f):
    e = muc(f); base = lin(rd('nen.png')); den = [lin(rd(f'den{i}.png')) for i in range(4)]; fx = rd(f'fx_{f:03d}.png'); t = lin(fx[..., 0]); g = lin(fx[..., 1]); H, W = t.shape
    q = [t[:H // 2, :W // 2], t[H // 2:, :W // 2], t[:H // 2, W // 2:], t[H // 2:, W // 2:]]; c = base * (1 - .25 * e)
    for d, a in zip(den, q): c = c + d * min(a.mean() * 60, 1.6)                                    # den manh theo so tia o goc do
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None]; song = .45 + .55 * np.sin(2 * np.pi * (y * 1.6 + x * .5 + 2 * f / NF)) ** 2   # song nang luong chay doc than
    g = (g * song * (.12 + .75 * e)).astype(f32); cam = np.array([.16, .42, 1.], f32); loi = np.array([.80, .92, 1.], f32)
    hao = blur(t, 3) * 1.5 + blur(t, 11) * 1.9 + blur(t, 42) * 2.6 + blur(g, 5) * .35 + blur(g, 26) * .45
    c = c + cam * (hao + g * .9)[..., None] + loi * (t * 1.5)[..., None]; c = np.where(c > .6, .6 + .4 * (1 - np.exp(-(c - .6) / .4)), c)
    Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype('uint8')).save(O + f'ra_{f:03d}.png')
def lan(f):                                               # ban set lan tu vien da
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); base = lin(rd('nen.png')); den = [lin(rd(f'den{i}.png')) for i in range(4)]; fx = rd(f'lan_{f:03d}.png'); t = lin(fx[..., 0]); g = lin(fx[..., 1]); d = lin(fx[..., 2]) * .8; H, W = t.shape
    R_ = .62 * np.clip((f - 14) / 68, 0, 1) ** 1.15; tat = ss(100, 124, f); duoi = .62 * tat; vung = (1 - ss(R_ - .05, R_ + .01, d)) * ss(duoi - .06, duoi + .02, d + .02) * (1 - ss(118, 131, f)); song = np.exp(-((d - R_) / .035) ** 2) * (0 < R_ < .61)
    da = np.exp(-(d / .05) ** 2) * (.35 + .65 * ss(0, 12, f) * (1 - tat)) * (.85 + .15 * np.sin(f * 2 * np.pi / 12))
    q = [t[:H // 2, :W // 2], t[H // 2:, :W // 2], t[:H // 2, W // 2:], t[H // 2:, W // 2:]]; c = base * .85
    for a, b in zip(den, q): c = c + a * min(b.mean() * 90, 1.1)
    gg = (g * (vung * .55 + song * 1.1 + da * 1.6)).astype(f32); cam = np.array([.16, .42, 1.], f32); loi = np.array([.80, .92, 1.], f32)
    hao = blur(t, 2) * 1.2 + blur(t, 8) * 1.9 + blur(t, 36) * 3.0 + blur(gg, 5) * .4 + blur(gg, 26) * .6
    c = c + cam * (hao + gg)[..., None] + loi * (t * 1.7)[..., None]; c = np.where(c > .6, .6 + .4 * (1 - np.exp(-(c - .6) / .4)), c)
    Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype('uint8')).save(O + f'ral_{f:03d}.png')
if __name__ == '__main__':
    if sys.argv[1] == 'lan':
        fs = range(132) if len(sys.argv) < 3 else [int(x) for x in sys.argv[2].split(',')]
        with Pool(min(8, len(fs))) as p: p.map(lan, fs)
        sys.exit()
    fs = range(NF) if sys.argv[1] == 'all' else [int(x) for x in sys.argv[1].split(',')]
    with Pool(min(8, len(fs))) as p: p.map(lam, fs)
