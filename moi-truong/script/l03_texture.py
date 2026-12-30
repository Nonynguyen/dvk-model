# -*- coding: utf-8 -*-
"""L03: 12 bộ T_Lang<Bộ>_BC/_N/_ORM, 2048, lặp liền mạch, 1 ô = 2 x 2 m. Chạy bằng venv có numpy, opencv: python l03_texture.py [Bộ ...]
Nguồn CC0 ở nguon/Village/NGUON.md. BC.A = độ cao 0..1 (để trộn rêu, than theo độ cao). Normal DirectX: G = -dh/d(hàng ảnh).
Chiều của ảnh: thớ gỗ, ván, rơm chạy dọc theo V; hàng gạch, đá, ngói nằm ngang theo U, đỉnh ảnh (V lớn) là phía trên mái."""
import os, sys, glob, cv2, numpy as np
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
MT = DVK+'/models/moi-truong'; OUT = MT+'/textures/Village'; NG = [MT+'/nguon/Village/download/', MT+'/nguon/Castle/download/']; S = 2048; PX = S/2.     # px trên mét
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ex(w): return w[..., None]
def rd(p, xam=False, lap=1):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); im /= 65535. if im.max() > 256 else 255.
    if im.ndim == 3: im = im[..., :3][..., ::-1]
    if xam and im.ndim == 3: im = im.mean(2)
    im = cv2.resize(im, (S//lap,)*2, interpolation=cv2.INTER_AREA); return np.tile(im, (lap, lap)+(1,)*(im.ndim-2)) if lap > 1 else im
def nap(n, lap=1):
    fs = [f for d in NG for f in sorted(glob.glob(d+n+'/*'))]
    def f(*k): return next((x for x in fs if any(q in os.path.basename(x) for q in k)), None)
    c = rd(f('_diff', '_Color.'), lap=lap)**2.2; h = rd(f('_disp', '_Displacement'), True, lap); lo, hi = np.percentile(h, [.5, 99.5]); q = f('nor_dx', 'NormalDX'); a = f('_ao', 'AmbientOcc'); r = f('_rough', '_Roughness')
    return dict(c=c, h=np.clip((h-lo)/(hi-lo), 0, 1), n=rd(q, lap=lap)*2-1 if q else tu_cao(h, .02), a=rd(a, True, lap) if a else np.ones((S, S), np.float32), r=rd(r, True, lap))
def mo(x, s):
    if s > 40: return cv2.resize(cv2.copyMakeBorder(mo(cv2.resize(x, (S//8, S//8), interpolation=cv2.INTER_AREA), s/8), 2, 2, 2, 2, cv2.BORDER_WRAP), None, fx=8, fy=8, interpolation=cv2.INTER_LINEAR)[16:-16, 16:-16]
    p = int(3*s)+1; return cv2.GaussianBlur(cv2.copyMakeBorder(x.astype(np.float32), p, p, p, p, cv2.BORDER_WRAP), (0, 0), s)[p:-p, p:-p]
def phang(c, s=220, k=.85):
    """Bỏ sáng tối tần số thấp để không lộ nhịp lặp."""
    return c*(1-k)+k*c*(c.reshape(-1, 3).mean(0)/np.maximum(mo(c, s), 1e-3))
def tong(c, dich, bh=1., tp=1.):
    """Kéo về màu trung bình đích (tuyến tính). bh: bão hòa, tp: tương phản."""
    l = c.mean(2, keepdims=True); c = np.maximum(l+(c-l)*bh, 1e-4); g = np.exp(np.log(c).reshape(-1, 3).mean(0)); c = g*(c/g)**tp; return np.clip(c*np.array(dich)/c.reshape(-1, 3).mean(0), 0, 1)
def nen_sang(c, lim, k=.75):
    """Ghìm đốm sáng nổi bật (mắt gỗ, vết trầy) để không lộ nhịp lặp."""
    l = c.mean(2, keepdims=True); f = np.where(l > lim, (lim/np.maximum(l, 1e-4))**k, 1); x = c*f; lx = x.mean(2, keepdims=True); return np.where(l > lim, lx+(x-lx)*.5, x)
def nhieu(o, hat, bac=4, oy=None):
    """Nhiễu lặp được 0..1; o, oy: số ô ngang và dọc."""
    rng = np.random.default_rng(hat); z = 0; a = 1.; oy = oy or o
    for i in range(bac):
        nx, ny = min(o*2**i, S//2), min(oy*2**i, S//2); g = np.pad(rng.random((ny, nx)).astype(np.float32), 2, mode='wrap'); X, Y = np.meshgrid(((np.arange(S)+.5)*nx/S+1.5).astype(np.float32), ((np.arange(S)+.5)*ny/S+1.5).astype(np.float32)); z = z+a*cv2.remap(g, X, Y, cv2.INTER_CUBIC); a *= .5
    lo, hi = np.percentile(z, [.2, 99.8]); return np.clip((z-lo)/(hi-lo), 0, 1)
def o_nut(nx, ny, hat, lech=.8, meo=0., mhat=0):
    """Worley lặp được, ô nx x ny: (khoảng cách tới mép ô tính bằng mét, mã ô)."""
    rng = np.random.default_rng(hat); jx, jy, ma = rng.random((ny, nx)), rng.random((ny, nx)), rng.permutation(nx*ny).reshape(ny, nx); X, Y = np.meshgrid((np.arange(S)+.5)*nx/S, (np.arange(S)+.5)*ny/S)
    if meo: X = X+(nhieu(9, mhat+1, 7)-.5)*meo; Y = Y+(nhieu(9, mhat+2, 7)-.5)*meo
    sx, sy = 2./nx, 2./ny; F = np.full((S, S), 9., np.float32); px, py = F*0, F*0; M = np.zeros((S, S), np.int32); cx, cy = np.floor(X).astype(int), np.floor(Y).astype(int); ds = []
    for a in range(-2, 3):
        for b in range(-2, 3):
            i, j = cx+a, cy+b; dx = (i+.5+(jx[j % ny, i % nx]-.5)*lech-X)*sx; dy = (j+.5+(jy[j % ny, i % nx]-.5)*lech-Y)*sy; ds.append((dx.astype(np.float32), dy.astype(np.float32))); d = np.hypot(dx, dy); w = d < F; F = np.where(w, d, F); px = np.where(w, dx, px); py = np.where(w, dy, py); M = np.where(w, ma[j % ny, i % nx], M)
    E = np.full((S, S), 9., np.float32)
    for dx, dy in ds:
        ex_, ey_ = dx-px, dy-py; l = np.hypot(ex_, ey_); E = np.minimum(E, np.where(l > 1e-5, ((dx+px)*ex_+(dy+py)*ey_)/2/np.maximum(l, 1e-5), 9))
    return E, M
def tu_cao(h, m):
    """Pháp tuyến DirectX từ độ cao h (0..1) nhân m mét."""
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*.5*m*PX; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*.5*m*PX; return chuan(np.dstack([-gx, -gy, np.ones_like(gx)]))
def chuan(n): return n/np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
def manh(n, k): return chuan(n*np.array([k, k, 1]))
def chong(a, b): return chuan(np.dstack([a[..., :2]+b[..., :2], a[..., 2]*b[..., 2]]))
def che(h, m, bk=((.006, 26), (.018, 16), (.05, 7))):
    """AO gần đúng: chỗ thấp hơn xung quanh thì tối."""
    a = np.ones_like(h)
    for r, k in bk: a = a*(1-np.clip((mo(h, r*PX)-h)*m*k, 0, .6))
    return np.clip(a, .08, 1)
def tron(A, B, w): return {k: A[k]*(1-(ex(w) if A[k].ndim == 3 else w))+B[k]*(ex(w) if A[k].ndim == 3 else w) for k in A}
def luu(ten, T, kl=None):
    os.makedirs(OUT, exist_ok=True); n = chuan(T['n']); bc = np.clip(T['c'], 0, 1)**(1/2.2); g = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8); kl = np.zeros((S, S)) if kl is None else kl
    cv2.imwrite('%s/T_Lang%s_BC.png' % (OUT, ten), g(np.dstack([bc[..., ::-1], T['h']]))); cv2.imwrite('%s/T_Lang%s_N.png' % (OUT, ten), g(n[..., ::-1]*.5+.5)); cv2.imwrite('%s/T_Lang%s_ORM.png' % (OUT, ten), g(np.dstack([kl, T['r'], T['a']])))
    print('%-7s màu tb %s nhám %.2f kim loại %.2f' % (ten, T['c'].reshape(-1, 3).mean(0).round(3), T['r'].mean(), kl.mean()), flush=True)

def da():
    t = nap('rustic_stone_wall'); t['c'] = tong(phang(t['c'], 200, .7), (.200, .186, .156), .38, 1.12); v = nhieu(5, 11, 5); t['c'] = t['c']*ex(.86+.28*v)*ex(.45+.55*t['a']); d = ss(.62, .8, nhieu(12, 12, 5))*ss(.3, .7, t['h'])*.4
    t['c'] = t['c']*(1-ex(d))+np.array([.30, .30, .25])*ex(d*(.7+.6*nhieu(60, 13, 3))); t['n'] = manh(t['n'], 1.15); t['r'] = np.clip(.72+.22*t['r']-.1*v, .6, .97); luu('Da', t)      # địa y xám nhạt lấm tấm
def gach():
    t = nap('medieval_red_brick'); t['c'] = tong(phang(t['c'], 180, .8), (.150, .098, .076), .62, 1.15); v = nhieu(6, 21, 5); m = ss(.45, .75, v)*.45; t['c'] = t['c']*(1-ex(m))+ex(t['c'].mean(2)*m)*np.array([.95, .93, .86]); t['c'] = t['c']*ex(.45+.55*t['a'])*ex(.85+.3*nhieu(9, 22, 4)); t['n'] = manh(t['n'], 1.2); t['r'] = np.clip(.70+.25*t['r'], .6, .97); luu('Gach', t)
def vach():
    """Vữa vôi xám trên đất trát lẫn rơm; vữa nứt chân chim, tróc từng mảng lộ lớp đất."""
    t = nap('clay_plaster'); b = nap('brown_mud_dry'); r = nap('ThatchedRoof001A'); v = nhieu(4, 31, 6); E, M = o_nut(9, 9, 32, .9, 1.1, 33); E2, M2 = o_nut(30, 30, 34, .9, 1.2, 35)
    nut = 1-ss(.0004, .0017, E+.0016*ss(.35, .75, nhieu(7, 36, 3))); nut2 = (1-ss(.0004, .0018, E2))*ss(.58, .72, nhieu(6, 37, 4))
    troc = ss(.665, .69, .5*nhieu(9, 38, 5)+.5*nhieu(26, 39, 3)+.05*nut); mep = np.clip(mo(troc, 5)-troc, 0, 1)*2
    L = tong(phang(t['c'], 150), (.232, .219, .186), .35, 1.); L = L*ex(.72+.5*v)*ex(.93+.14*nhieu(120, 40, 3)); ve = ss(.5, .9, nhieu(26, 41, 5, 3))*.22; L = L*(1-ex(ve)*np.array([.75, .85, 1.]))                 # vệt nước chảy dọc
    D = tong(phang(b['c'], 120), (.142, .118, .088), .6, .8); rm = ss(.55, .8, r['h'])*ss(.5, .7, nhieu(20, 42, 4))*.5; D = D*(1-ex(rm))+np.array([.26, .22, .15])*ex(rm)
    h = (1-troc)*(.72+.12*t['h']+.10*v)+troc*(.16+.26*b['h'])-.18*nut*(1-troc)-.08*nut2*(1-troc); k = np.clip(np.maximum(nut, nut2*.7)*(1-troc), 0, 1); c = L*(1-ex(troc))+D*ex(troc); a = che(h, .016)*(1-.45*k); c = c*(1-ex(k)*.72)*ex(.55+.45*a)
    n = chong(manh(t['n'], 1.2*1), tu_cao(h, .012)); n = np.where(ex(troc) > .5, chong(manh(b['n'], .8), tu_cao(h, .009)), n); luu('Vach', dict(c=c, n=n, r=np.clip(.86+.08*troc-.12*ve-.05*v, .6, .97), a=a, h=np.clip(h, 0, 1)))
def go_tho(hat, dich, bh, tp):
    t = nap('rough_wood'); t['c'] = nen_sang(tong(phang(t['c'], 90, .85), dich, bh, tp), sum(dich)/3*1.7); v = nhieu(14, hat, 5, 3); t['c'] = t['c']*ex(.78+.42*v)*ex(.4+.6*t['a']); return t, v
def godam():
    t, v = go_tho(51, (.108, .092, .072), .62, 1.3); bac = ss(.5, .85, nhieu(20, 52, 5, 4))*.4; t['c'] = t['c']*(1-ex(bac))+ex(t['c'].mean(2)*bac*1.25)*np.array([1.0, .99, .94]); t['n'] = manh(t['n'], 1.35); t['r'] = np.clip(.74+.2*t['r'], .6, .96); luu('GoDam', t)
def vango():
    t = nap('weathered_planks'); t['c'] = nen_sang(tong(phang(t['c'], 200, .8), (.098, .085, .069), .5, 1.3), .125, 1.); x = np.floor((np.arange(S)+.5)/S*9).astype(int); v = nhieu(18, 61, 5, 3); bac = ss(.42, .85, nhieu(16, 62, 5, 4))*.5
    t['c'] = t['c']*ex(.78+.42*v); t['c'] = t['c']*(1-ex(bac))+ex(t['c'].mean(2)*bac*1.3)*np.array([1.0, .99, .94]); t['c'] = t['c']*ex(.35+.65*t['a']); t['n'] = manh(t['n'], 1.35); t['r'] = np.clip(.70+.24*t['r'], .55, .96); luu('VanGo', t)
def gochay():
    """Than nứt vảy cá sấu: nứt dọc theo thớ chia thành dải, nứt ngang chia dải thành khối; mặt khối đen bạc còn vân thớ, tro xám bám khe. Không có màu đỏ."""
    t = nap('rough_wood'); rng = np.random.default_rng(76); lum = t['c'].mean(2); lum = np.clip(lum/np.maximum(mo(lum, 14), 1e-3), .4, 2.); g = t['h']-mo(t['h'], 16); g = g/g.std(); y0, x0 = np.meshgrid((np.arange(S)+.5)/PX, (np.arange(S)+.5)/PX, indexing='ij')
    X = (x0+.050*(nhieu(5, 71, 3, 2)-.5)+.012*(nhieu(40, 72, 5, 20)-.5)) % 2; Y0 = y0+.030*(nhieu(14, 73, 3)-.5)+.012*(nhieu(60, 74, 4)-.5); w = rng.choice([.026, .038, .052, .070, .095], 60, p=[.2, .28, .26, .17, .09])*rng.uniform(.85, 1.15, 60); w = w[:int(np.searchsorted(np.cumsum(w), 2))]; w = w*2/w.sum(); m = np.r_[0, np.cumsum(w)]; m[-1] = 2.0001
    c = np.clip(np.searchsorted(m, X, side='right')-1, 0, len(w)-1); dx = np.minimum(X-m[c], m[c+1]-X); dy = np.zeros_like(dx); k = np.zeros_like(dx)
    for i in range(len(w)):
        q = c == i; h = max(w[i], .034)*rng.uniform(.65, 2.1, 200); h = h[:int(np.searchsorted(np.cumsum(h), 2))]; h = h*2/h.sum(); b = np.r_[0, np.cumsum(h)]; b[-1] = 2.0001; y = (Y0[q]+rng.random()*2+(X[q]-m[i])*rng.normal(0, .25)) % 2; e = np.clip(np.searchsorted(b, y, side='right')-1, 0, len(h)-1); dy[q] = np.minimum(y-b[e], b[e+1]-y); k[q] = rng.random(len(h))[e]
    r1, r2, r3 = nhieu(9, 77, 5), nhieu(110, 78, 4), nhieu(7, 79, 4, 3); rx, ry = .0006+.0036*r1**1.5, .0003+.0030*nhieu(12, 80, 5)**1.6; d = np.minimum(dx-rx, dy-ry)+.0016*(r2-.5); bo = np.where(dx < dy, 1, .8)
    u = np.clip(d/(.010+.006*k), 0, 1); than = np.sqrt(np.clip(1-(1-u)**2, 0, 1)); khe = 1-ss(-.0005, .0009, d); h = than*(.50+.30*k)+.045*g*(.3+.7*u)+.05*(r2-.5)+.12*(nhieu(4, 81, 4)-.5); nho = 1-ss(.02, .06, abs(nhieu(70, 82, 4, 9)-.5)); h = h-.07*nho*(1-khe)      # nứt tơ dọc thớ
    h = np.clip((h-h.min())/(np.percentile(h, 99.7)-h.min()), 0, 1); a = che(h, .017); tro = np.clip(ss(.35, .85, r3)*(.55*ss(.75, .1, u)*(1-khe)+.18*ss(.45, .8, r2)), 0, .55); bac = u*(.35+.65*k)
    c_ = np.array([.0165, .0163, .0162])*ex((.70+.75*bac)*lum**1.1*(.8+.4*r2)); c_ = c_*(1-ex(tro))+np.array([.082, .081, .077])*ex(tro*(.55+.9*r2)); c_ = c_*(1-.85*ex(khe))*ex(.3+.7*a)
    luu('GoChay', dict(c=c_, n=chong(tu_cao(h, .012), manh(t['n'], .9*1)), r=np.clip(.64-.20*bac+.30*tro+.14*(1-a)+.10*(r2-.5), .38, .97), a=a, h=h))
def lop_mai(ten, hang, cot, bien, bang, day, bo_tron, hat, nguon, tho):
    """Mái lợp bằng viên phẳng xếp so le, 2 lớp. day: độ dày viên (m); mép dưới viên nổi trên hàng dưới."""
    rng = np.random.default_rng(hat); src = nap(nguon); lum = src['c'].mean(2); lum = np.clip(lum/np.maximum(mo(lum, 90), .01), .5, 1.7); hd = src['h']-mo(src['h'], 60); m0 = .034                      # độ cao toàn dải, mét
    H = np.zeros((S, S), np.float32); C = np.zeros((S, S, 3), np.float32); K = np.zeros((S, S), np.float32); hh = 2./hang; e = nhieu(34, hat+1, 4)-.5; e2 = nhieu(80, hat+2, 3)-.5
    for r in list(range(hang))+[0]:                                     # từ trên xuống: hàng trên phủ lên hàng dưới nên vẽ ngược, hàng 0 vẽ lại phần nối
        pass
    for r in range(hang-1, -2, -1):
        w = rng.uniform(1-bien, 1+bien, cot) if r >= 0 else w0; lech = rng.random()*2/cot if r >= 0 else l0
        if r == hang-1: w0, l0, seed0 = w, lech, rng.integers(1 << 30)
        rr = np.random.default_rng(seed0 if r in (hang-1, -1) else rng.integers(1 << 30)); x = lech+np.r_[0, np.cumsum(w)]*2/w.sum()
        for i in range(cot):
            x0, x1 = x[i], x[i+1]; y1 = (r+1)*hh+rr.normal(0, .004); dl = hh*1.35; ngh = rr.normal(0, .010); ix = np.arange(int((x0-.01)*PX), int((x1+.01)*PX)+1); iy = np.arange(int((y1-dl)*PX), int((y1+.012)*PX)+1); I = np.ix_(iy % S, ix % S); X = ((ix+.5)/PX)[None]; Y = ((iy+.5)/PX)[:, None]
            mat = rr.random() < .035; y1 = y1-(rr.uniform(.03, .09) if mat else 0); khe = rr.uniform(.0015, .0035); xc = (x0+x1)/2; yb = y1+ngh*(X-xc)*4
            qx = abs(X-xc)-(x1-x0)/2+khe+bo_tron; qy = (Y-yb)+bo_tron; d = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-bo_tron); d = d-np.maximum(e[I], 0)*tho*.9-np.maximum(e2[I], 0)*tho*.5
            if rr.random() < .22: gx = x0 if rr.random() < .5 else x1; d = np.minimum(d, np.hypot(X-gx, Y-yb)-rr.uniform(.012, .04)+e[I]*.01)      # góc mẻ
            s = (Y-(y1-dl))/dl; z = day*(.55+1.75*s)+rr.normal(0, .0016)+(X-xc)*rr.normal(0, .012)+hd[np.ix_((iy+rr.integers(S)) % S, (ix+rr.integers(S)) % S)]*tho*.55; oy, ox = rr.integers(S, size=2); L = lum[np.ix_((iy+oy) % S, (ix+ox) % S)]; p = np.clip(d/.003, 0, 1); z = z-(1-np.sqrt(1-(1-p)**2))*.0028
            mau = np.array(bang[rr.integers(len(bang))])*rr.normal(1, .11); w_ = d > 0; H[I] = np.where(w_, z, H[I]); C[I] = np.where(ex(w_), mau*ex(L**(.4 if ten == 'NgoiDa' else 1)), C[I]); K[I] = np.where(w_, np.clip(1-d/.006, 0, 1), K[I])
    lo, hi = H.min(), np.percentile(H, 99.8); h = np.clip((H-lo)/(hi-lo), 0, 1); m = float(hi-lo); a = che(h, m, ((.004, 40), (.012, 26), (.03, 10))); v = nhieu(5, hat+3, 5); c = C*ex(.8+.4*v)*ex(.35+.65*a)*(1+.12*ex(K)); bui = ss(.55, .8, nhieu(9, hat+4, 5))*.35
    c = c*(1-ex(bui))+np.array([.145, .142, .122])*ex(bui*(.6+.8*nhieu(50, hat+5, 3))*(.4+.6*a)); luu(ten, dict(c=c, n=tu_cao(h, m), r=np.clip(.80+.10*v-.10*(1-bui)*(ten == 'NgoiDa'), .55, .96), a=a, h=h))
def ngoi(): lop_mai('Ngoi', 12, 12, .06, [(.112, .072, .054), (.100, .067, .053), (.090, .066, .055), (.122, .082, .062), (.078, .064, .056)], .011, .022, 81, 'worn_rock_natural_01', .006)
def ngoida(): lop_mai('NgoiDa', 10, 9, .28, [(.088, .092, .094), (.074, .078, .082), (.104, .104, .100), (.090, .088, .084), (.066, .071, .077)], .008, .008, 91, 'seaside_rock', .009)
def rom():
    t = nap('ThatchedRoof001A'); b = nap('thatch_roof_angled', 2); w = ss(.40, .62, nhieu(7, 101, 5))*.85; t['c'] = tong(phang(t['c'], 120, .9), (.122, .106, .080), .7, 1.3); b['c'] = tong(phang(b['c'], 120, .9), (.100, .092, .074), .7, 1.15); t['n'] = manh(t['n'], 1.2); t = tron(t, b, w)
    lop = nhieu(5, 102, 5, 7); t['h'] = np.clip(t['h']*.7+.3*lop, 0, 1); t['n'] = chong(t['n'], tu_cao(lop, .03)); m = ss(.55, .8, nhieu(6, 103, 6))*.5; t['c'] = t['c']*(1-ex(m)*np.array([.62, .55, .52]))*ex(.75+.45*lop)*ex(.4+.6*t['a']); t['r'] = np.clip(.84+.12*t['r'], .7, .98); luu('Rom', t)
def sat():
    t = nap('rusty_metal_04'); g = nap('rust_coarse_01'); goc = t['c'].copy(); son = mo(ss(.16, .34, goc[..., 2]/np.maximum(goc.sum(2), 1e-3)-.02)*ss(.05, .16, goc.mean(2)), 1.2)          # mảng sơn trong ảnh gốc -> vảy sắt đen còn lại
    R = tong(phang(g['c'], 90, .95), (.074, .046, .032), .65, 1.35); ro = nhieu(60, 111, 5); R = R*ex(.55+.9*ro)*ex(.7+.6*nhieu(7, 112, 5)); I = np.array([.050, .048, .046])*ex(.8+.5*nhieu(40, 113, 4)); son = son*.8; c = R*(1-ex(son))+I*ex(son); h = np.clip(.35+.35*son+.30*ro, 0, 1)
    a = che(h, .004); luu('Sat', dict(c=c*ex(.5+.5*a), n=chong(manh(t['n'], 1.1), tu_cao(h, .0035)), r=np.clip(.86-.30*son+.06*ro, .4, .96), a=a, h=h), np.clip(.08+.72*son, 0, 1))
def dalat():
    """Đá cuội lát, bùn lẫn tro lấp khe và lấp trùng lên viên thấp."""
    t = nap('cobblestone_floor_08'); b = nap('brown_mud_dry'); hs = t['h']; v = nhieu(5, 121, 5); muc = .24+.30*v; w = ss(-.06, .07, muc+.12*(b['h']-.5)-hs); t['c'] = tong(phang(t['c'], 160, .8), (.135, .129, .113), .42, 1.2)*ex(.5+.5*t['a']); t['n'] = manh(t['n'], 1.15)
    b['c'] = tong(phang(b['c'], 120), (.072, .061, .048), .6, 1.15)*ex(.55+.45*b['a']); b['n'] = manh(b['n'], .9); b['h'] = np.clip(muc+.2*(b['h']-.5), 0, 1); r = tron(t, b, w); ban = ss(.45, .8, nhieu(8, 122, 6))*.45*(1-w); r['c'] = r['c']*(1-ex(ban)*np.array([.45, .52, .6]))
    r['r'] = np.clip((.62+.2*t['r'])*(1-w)+w*(.72+.2*b['r'])-.12*ss(.5, .8, nhieu(4, 123, 4)), .42, .95); luu('DaLat', r)
def buntro():
    """Bùn sẫm, tro xám đọng thành mảng, vụn than."""
    b = nap('brown_mud_dry'); g = nap('burned_ground_01', 2); b['c'] = tong(phang(b['c'], 90, .9), (.066, .056, .045), .6, 1.15); g['c'] = tong(phang(g['c'], 70, .95), (.060, .057, .052), .28, .75); T = tron(b, g, ss(.35, .70, nhieu(8, 131, 5))*.75); tro = ss(.35, .85, nhieu(9, 132, 6)*.55+.2*nhieu(40, 139, 3)+.25*(1-T['h']))*.62
    A = np.array([.128, .126, .119])*ex(.75+.5*nhieu(40, 133, 4)); T['c'] = T['c']*(1-ex(tro))+A*ex(tro)*ex(.7+.3*T['a']); E, M = o_nut(60, 60, 134, .95, .8, 135); rng = np.random.default_rng(136); co = (rng.random(3600) < .11)[M]*ss(.0015, .0045, E-.004)*ss(.45, .6, nhieu(7, 137, 4))
    T['h'] = np.clip(T['h']*(1-.35*tro)+.2*tro+.28*co*ss(0, .012, E), 0, 1); T['c'] = (T['c']*(1-ex(co))+np.array([.017, .0165, .016])*ex(co))*ex(.45+.55*T['a']); T['n'] = chong(manh(T['n'], 1-.0*0), tu_cao(co*ss(0, .012, E), .006)); T['r'] = np.clip(.80+.14*tro-.12*(1-tro)*ss(.45, .8, nhieu(5, 138, 4))-.15*co, .45, .97); luu('BunTro', T)
BO = dict(Da=da, Gach=gach, Vach=vach, GoDam=godam, VanGo=vango, GoChay=gochay, Ngoi=ngoi, NgoiDa=ngoida, Rom=rom, Sat=sat, DaLat=dalat, BunTro=buntro)
if __name__ == '__main__':
    for n in sys.argv[1:] or BO: BO[n]()
