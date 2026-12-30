"""Bo be mat lap 2K (T_Bark T_Moss T_Rock T_Mud T_GroundForest T_GroundGrass T_GroundShore) tu nguon CC0. BC.A = do cao. Chay bang venv python (numpy, opencv)."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import os, glob, sys, cv2, numpy as np
ROOT = DVK; D = os.path.join(ROOT, "models/moi-truong/nguon/Island/download"); OUT = os.path.join(ROOT, "models/moi-truong/textures/Island"); os.makedirs(OUT, exist_ok=True)
S = 2048
def rd(p, gray=False):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); im /= 65535. if im.max() > 256 else 255.
    if im.ndim == 3: im = im[..., :3][..., ::-1]
    if gray and im.ndim == 3: im = im.mean(2)
    return cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA) if im.shape[:2] != (S, S) else im
def f(n, *k):
    for x in sorted(glob.glob(os.path.join(D, n, "*"))):
        if any(q in os.path.basename(x) for q in k): return x
def load(n, crop=None):
    c = rd(f(n, "Diffuse", "_Color.")); nm = rd(f(n, "nor_dx", "NormalDX")); r = rd(f(n, "Rough"), True); a = f(n, "AO", "AmbientOcclusion"); a = rd(a, True) if a else np.ones((S, S), np.float32); h = f(n, "Displacement"); h = rd(h, True) if h else c.mean(2)
    lo, hi = np.percentile(h, [.5, 99.5]); return dict(c=c**2.2, n=nm*2-1, r=r, a=a, h=np.clip((h-lo)/(hi-lo), 0, 1))
def blur(x, s):
    if s > 60: return cv2.resize(blur(cv2.resize(x, (S//8, S//8), interpolation=cv2.INTER_AREA), s/8), (S, S), interpolation=cv2.INTER_CUBIC)
    p = int(3*s); y = cv2.copyMakeBorder(x, p, p, p, p, cv2.BORDER_WRAP); return cv2.GaussianBlur(y, (0, 0), s)[p:-p, p:-p]
def flat(c, s=260, k=.85):
    """Bo sang toi tan so thap de khong lo lap."""
    m = c.reshape(-1, c.shape[-1]).mean(0); b = blur(c, s); return c*(1-k)+k*c*(m/np.maximum(b, 1e-3))
def tone(c, mean, sat=1., con=1.):
    l = c.mean(2, keepdims=True); c = l+(c-l)*sat; m = c.reshape(-1, 3).mean(0); c = np.maximum(c, 1e-4)*np.array(mean)/m; g = np.exp(np.log(np.maximum(c, 1e-4)).reshape(-1, 3).mean(0)); return np.clip(g*(np.maximum(c, 1e-4)/g)**con, 0, 1)
def pnoise(cells, seed, octs=4):
    rng = np.random.default_rng(seed); o = np.zeros((S, S), np.float32); a = 1; t = 0
    for i in range(octs):
        n = cells*2**i; g = rng.random((n, n)).astype(np.float32); g = np.pad(g, 2, mode='wrap'); q = (np.arange(S)*n/S+2).astype(np.float32); z = cv2.remap(g, *np.meshgrid(q, q), cv2.INTER_CUBIC); o += a*z; t += a; a *= .5
    o = o/t; return (o-o.min())/(o.max()-o.min())
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(A, B, w):
    W = w[..., None]; return dict(c=A['c']*(1-W)+B['c']*W, n=A['n']*(1-W)+B['n']*W, r=A['r']*(1-w)+B['r']*w, a=A['a']*(1-w)+B['a']*w, h=A['h']*(1-w)+B['h']*w)
def nscale(n, k): n = n*[k, k, 1]; return n/np.linalg.norm(n, axis=2, keepdims=True)
def save(name, T):
    n = T['n']/np.maximum(np.linalg.norm(T['n'], axis=2, keepdims=True), 1e-6); bc = np.clip(T['c'], 0, 1)**(1/2.2)
    cv2.imwrite(os.path.join(OUT, name+"_BC.png"), (np.dstack([bc[..., ::-1], T['h']])*255+.5).astype(np.uint8)); cv2.imwrite(os.path.join(OUT, name+"_N.png"), ((n[..., ::-1]*.5+.5)*255+.5).astype(np.uint8))
    cv2.imwrite(os.path.join(OUT, name+"_ORM.png"), (np.dstack([np.zeros_like(T['r']), T['r'], T['a']]).clip(0, 1)*255+.5).astype(np.uint8)); print(name, "mean lin", T['c'].reshape(-1, 3).mean(0).round(3), "rough", T['r'].mean().round(2), flush=True)

# vo cay: ranh sau cua bark_willow_02, dia y tu jolcham
b = load("bark_willow_02"); j = load("jolcham_oak_bark_01"); b['c'] = tone(flat(b['c'], 200), (.098, .080, .060), .75, 1.2); b['c'] *= (.45+.55*ss(.05, .5, b['h']))[..., None]
li = pnoise(5, 3, 6); w = ss(.56, .70, li)*ss(.25, .6, b['h'])*.75; L = tone(flat(j['c']), (.21, .215, .17), .6, .8); b['c'] = b['c']*(1-w[..., None])+L*w[..., None]; b['n'] = nscale(b['n'], 1.35); b['r'] = np.clip(b['r']*.95, .6, 1); save("T_Bark", b)
# reu
m = load("Moss002"); m3 = load("Moss003"); w = ss(.45, .6, pnoise(6, 9, 5)); m = mix(m, m3, w*.6); m['c'] = tone(flat(m['c'], 150), (.062, .070, .020), .8, 1.25); m['c'] *= (.55+.6*pnoise(40, 5, 3))[..., None]; m['r'] = np.full((S, S), .93, np.float32); m['n'] = nscale(m['n'], 1.3); save("T_Moss", m)
# da xam co dia y
r = load("mossy_rock"); k = load("marble_cliff_05"); r['c'] = tone(flat(r['c'], 220), (.160, .153, .132), .42, 1.15); k['c'] = tone(flat(k['c'], 220), (.165, .155, .135), .6, 1.2); dk = cv2.dilate((blur(1-r['a'], 3) > .30).astype(np.float32), np.ones((61, 61))); w = np.maximum(ss(.42, .6, pnoise(7, 12, 6))*.8, blur(dk, 24)); R = mix(r, k, w); R['n'] = nscale(R['n'], 1.3); R['c'] *= (.35+.65*R['a'])[..., None]; R['r'] = np.clip(R['r'], .55, 1); save("T_Rock", R)
# bun duong mon
# (khong dung brown_mud_02/03: anh chup co dau de giay hien dai). Nen dat da nho + bun nhao dung bang nhieu: go, lom, vet keo
u = load("coast_sand_rocks_02"); v = load("grass_path_3"); u['c'] = np.repeat(u['c'].mean(2, keepdims=True), 3, 2)*np.array([1.18, 1., .84]); v['c'] = np.repeat(v['c'].mean(2, keepdims=True), 3, 2)*np.array([1.18, 1., .84]); u = mix(u, v, ss(.42, .62, pnoise(7, 21, 5))*.8)
rd_ = 1-np.abs(pnoise(9, 61, 5)*2-1); H_ = .55*pnoise(11, 62, 6)+.45*rd_**3; H_ = H_-.22*ss(.52, .72, pnoise(14, 63, 3)); gx = (np.roll(H_, -1, 1)-np.roll(H_, 1, 1))*S*.017; gy = (np.roll(H_, -1, 0)-np.roll(H_, 1, 0))*S*.017; u['n'] = np.dstack([u['n'][..., 0]*.9-gx, u['n'][..., 1]*.9-gy, u['n'][..., 2]]); u['n'] /= np.linalg.norm(u['n'], axis=2, keepdims=True); hh = (H_-H_.min())/np.ptp(H_); u['h'] = np.clip(.62*hh+.38*u['h'], 0, 1); u['a'] = u['a']*(.62+.38*ss(.25, .6, hh))
u['c'] = tone(flat(u['c'], 90, .9), (.082, .061, .044), .95, 1.2); u['c'] *= (.72+.45*hh)[..., None]; u['r'] = np.clip(.40+.36*u['r']+.16*hh, .45, .95); save("T_Mud", u)
# dat rung la muc: la nho + la do nau
a = load("forest_leaves_03"); e = load("dry_decay_leaves"); a['c'] = tone(flat(a['c']), (.055, .040, .022), .95, 1.1); e['c'] = tone(flat(e['c']), (.080, .044, .025), .9, 1.35); w = ss(.44, .62, pnoise(15, 31, 5)*.7+.3*e['h']); a = mix(a, e, w*.9); a['c'] *= (.5+.5*a['a'])[..., None]; save("T_GroundForest", a)
# nen dong co ua
g = load("forrest_ground_01"); q = load("sparse_grass"); g['c'] = tone(flat(g['c'], 120, .9), (.105, .092, .038), .8, 1.25); q['c'] = tone(flat(q['c']), (.092, .083, .034), .8, 1.2); w = ss(.4, .62, pnoise(13, 41, 5)); g = mix(g, q, w*.8); save("T_GroundGrass", g)
# bo: cat uot lan soi
s = load("coast_sand_04"); o = load("rocks_ground_02"); s['c'] = tone(flat(s['c'], 160), (.150, .130, .098), .75, 1.05); o['c'] = tone(flat(o['c'], 70, .9), (.140, .122, .094), .6, 1.05); w = ss(.5, .64, pnoise(11, 51, 5)*.75+.25*o['h'])*.85; s = mix(s, o, w); save("T_GroundShore", s)
