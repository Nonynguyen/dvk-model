# -*- coding: utf-8 -*-
"""D14: nền và mặt nạ cho Painter. DVK_TAM=<tạm> python d14_mat_na.py <bộ> [sau]
nen_BC|N|R|M: chất nền vẽ bằng công thức theo mét thật (sợi dệt, mắt xích, lỗ chân lông, thêu chỉ vàng) và ảnh da MakeHuman CC0; m_<tên>: mặt nạ vùng.
sau: sau khi Painter xuất, ghi độ cao vào kênh A của BC và thay normal, AO nhiễu ở tóc, lông."""
import os, sys, time, math; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
import d14_bo as B, d14_hoa_van as HV
from d14_bo import vn, fb, ss
BO = sys.argv[1]; S = 2048; KE = B.TAM+'kenh/'; os.makedirs(KE, exist_ok=True); t0 = time.time()
if 'sau' in sys.argv:
    # RA: chỗ Painter xuất; DVK_TEX: chỗ ghi (mặc định textures/LauDai)
    A = os.environ.get('RA', ''); A = A.rstrip('/')+'/T_LdHero' if A else B.TEX; R_ = os.environ.get('DVK_TEX', ''); R_ = R_.rstrip('/')+'/T_LdHero' if R_ else B.TEX
    bc_, n_, o_ = (Image.open(A+BO+'_'+k+'.png').convert('RGB') for k in ('BC', 'N', 'ORM')); h = Image.open(KE+BO+'_cao.png').convert('L').resize(bc_.size, Image.LANCZOS); bc_.putalpha(h)
    if os.path.exists(KE+BO+'_m_ban.png'):
        # tóc và lông: sợi bản cao mảnh hơn một điểm ảnh, normal nướng thành nhiễu; giữ sợi vẽ (cùng chuẩn DirectX), chỉ lấy khối lớn đã làm mịn của bản nướng
        w = 1-np.asarray(Image.open(KE+BO+'_m_ban.png').convert('L'), np.float32)[..., None]/255.
        if w.max() > .5:
            g = lambda x, s_: cv2.GaussianBlur(x*w, (0, 0), s_)/np.maximum(cv2.GaussianBlur(w[..., 0], (0, 0), s_), 1e-3)[..., None]
            n = np.asarray(n_, np.float32)/127.5-1; v = np.asarray(Image.open(KE+BO+'_nen_N.png').convert('RGB'), np.float32)/127.5-1; t = np.dstack([v[..., :2]+.25*g(n, 5.)[..., :2], np.maximum(v[..., 2:], .3)]); q = n*(1-w)+t*w; q /= np.linalg.norm(q, axis=-1, keepdims=True)+1e-9; n_ = Image.fromarray(np.clip((q*.5+.5)*255+.5, 0, 255).astype(np.uint8))
            o = np.asarray(o_, np.float32); m_ = g(o, 6.); t = o.copy(); t[..., 0] = 255*.35+.65*m_[..., 0]; t[..., 1] = .5*o[..., 1]+.5*m_[..., 1]; o_ = Image.fromarray(np.clip(o*(1-w)+t*w+.5, 0, 255).astype(np.uint8))
    for k, a in (('BC', bc_), ('N', n_), ('ORM', o_)): a.save(R_+BO+'_'+k+'.png')
    print('ghi', R_+BO, bc_.mode); sys.exit()
Z = np.load(B.TAM+BO+'.npz'); V, T, U, UM, MH, NG, PI, DD = (Z[k] for k in ('V', 'T', 'U', 'UM', 'mh', 'nghi', 'P', 'D')); TEN, VL = [str(x) for x in Z['ten']], [str(x) for x in Z['vl']]
# ---- quét tam giác
tri = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 2), np.float32); chong = 0; Q = U.copy(); Q[..., 0] *= S; Q[..., 1] = (1-Q[..., 1])*S; dien = np.abs((Q[:, 1]-Q[:, 0])[:, 0]*(Q[:, 2]-Q[:, 0])[:, 1]-(Q[:, 1]-Q[:, 0])[:, 1]*(Q[:, 2]-Q[:, 0])[:, 0])
for i, (a, b, c) in enumerate(Q):
    if dien[i] < 1e-7: continue
    x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)-1).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)+1).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, S), min(y1, S); X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); u = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; v = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; k = (u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6); o = tri[y0:y1, x0:x1]; trong = (u > .02) & (v > .02) & (u+v < .98); chong += int((trong & (o >= 0) & (DD[np.maximum(o, 0)] != DD[i])).sum()); o[k] = i; bc[y0:y1, x0:x1][k] = np.stack([u, v], -1)[k]
co = tri >= 0; tr = tri[co]; w = bc[co]; W = np.c_[1-w.sum(1), w]; I3 = lambda A: (A[tr]*W[..., None]).sum(1); P = I3(V[T]); G = I3(NG[T]); um = I3(UM); mh = I3(MH); pi = PI[tr]; vl = np.array(VL)[pi]; ten = np.array(TEN)[pi]; E1, E2 = V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]; NF = np.cross(E1, E2); a3 = np.linalg.norm(NF, axis=1); NF /= a3[:, None]+1e-15; NV = np.zeros_like(V); [np.add.at(NV, T[:, a], NF*a3[:, None]) for a in range(3)]; NV /= np.linalg.norm(NV, axis=1)[:, None]+1e-15; N = I3(NV[T]); dens = np.sqrt(dien/np.maximum(a3, 1e-14))[tr]; m = len(P)
print(BO, 'phu %.3f' % co.mean(), 'diem chong giua cac dao', chong, 'mat do trung vi px/m', {t: int(np.median(dens[ten == t])) for t in dict.fromkeys(TEN) if (ten == t).any()}, round(time.time()-t0, 1), flush=True)
ix = distance_transform_edt(~co, return_distances=False, return_indices=True)
def day(a): o = np.zeros((S, S)+a.shape[1:], np.float32); o[co] = a; return o[ix[0], ix[1]]
def ghi(t, a, mem=0): o = day(np.asarray(a, np.float32)); o = gaussian_filter(o, mem) if mem else o; Image.fromarray(np.clip(o*255+.5, 0, 255).astype('u1')).save(KE+BO+'_'+t+'.png')
D_ = np.array([np.nan]*m); BC, R, M, H = np.zeros((m, 3)), np.full(m, .8), np.zeros(m), np.zeros(m); K = {}
def mat_na(t, k, a): K.setdefault(t, np.zeros(m))[k] = np.maximum(K[t][k], np.clip(a, 0, 1)) if t in K else 0; K[t][k] = np.maximum(K[t][k], np.clip(a, 0, 1))
def cach_mep(i, k, loai='mep'): q = Z['%s_%d' % (loai, i)]; return cKDTree(q).query(P[k])[0] if len(q) else np.full(k.sum(), 1.)
def lay(A, u, v):
    """đọc ảnh lặp, song tuyến; v từ dưới lên"""
    h, w_ = A.shape[:2]; n = len(u); c = -(-n//4096); f = lambda a: np.pad(np.asarray(a, np.float32), (0, c*4096-n)).reshape(c, 4096)
    o = cv2.remap(np.asarray(A, np.float32), f(np.mod(u, 1)*w_), f(np.mod(1-np.broadcast_to(v, (n,)), 1)*h), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); return o.reshape((-1,)+A.shape[2:])[:n]
srgb = lambda *c: np.array(c, float)/255
def soi(u, buoc): return .5+.5*np.sin(u*2*math.pi/buoc)
def det(k, buoc, cheo=True):
    """vải dệt: sợi ngang dọc, chéo go"""
    x, y = um[k].T; x = x+.0004*vn(np.c_[um[k]*90, 0*x], 1, 3); y = y+.0004*vn(np.c_[um[k]*90, 0*x], 1, 4); i, j = np.floor(x/buoc), np.floor(y/buoc); f, g = x/buoc-i-.5, y/buoc-j-.5; tren = np.mod(i+j, 3 if cheo else 2) < 1.01-.01*(not cheo) if not cheo else np.mod(i+j, 3) < 1.5; a = np.cos(f*math.pi)*(.6+.4*np.cos(g*math.pi)); b = np.cos(g*math.pi)*(.6+.4*np.cos(f*math.pi)); so = vn(np.c_[np.where(tren, i, 0), np.where(tren, 0, j), 0*i]+.5, .731, 9); return np.where(tren, a, b), so
def xich(k, p=.0088):
    """giáp xích bốn vào một: vòng nghiêng xen kẽ, hàng so le"""
    x, y = um[k].T; best = np.full(k.sum(), -1.); r0, r = p*.62, p*.150
    for dj in (-1, 0, 1):
        j = np.floor(y/(p*.80))+dj; o = np.mod(j, 2)*.5
        for di in (-1, 0, 1): i = np.floor(x/p-o)+di; cx, cy = (i+o+.5)*p, (j+.5)*p*.80; q, s = x-cx, y-cy; d = np.abs(np.hypot(q, s*1.06)-r0); h = np.sqrt(np.clip(1-(d/r)**2, 0, 1)); best = np.maximum(best, np.where(h > 0, h*.55+.45+q/r0*(.42*np.where(np.mod(j, 2) < 1, 1, -1)), -1))
    return np.clip(best*.7, 0, 1)
# ---- hoa văn thêu
_hv = {}
def hv(t, m_=.10):
    """ảnh thêu thu về cỡ sát mật độ texture (m_: bề ngang thật, mét) để mép không răng cưa"""
    if t not in _hv: _hv[t] = np.asarray(HV.ve(t), np.float32)
    k = (t, round(m_, 3))
    if k not in _hv: A = _hv[t]; w_ = min(A.shape[1], int(m_*560*1.5)); _hv[k] = cv2.resize(A, (w_, max(8, round(A.shape[0]*w_/A.shape[1]))), interpolation=cv2.INTER_AREA); _hv[k] = cv2.GaussianBlur(np.pad(_hv[k], 8, mode='wrap'), (0, 0), 1.3)[8:-8, 8:-8]      # mép thoải hơn một điểm ảnh texture
    return _hv[k]
def dai_theu(k, u, v, t, rong, lap, vien=True):
    """dải thêu: v 0..rong (m) từ mép vào, u dọc dải (m), lap: chiều dài một ô; trả (độ cao thêu, vùng nền dải)"""
    a = lay(hv(t, lap), u/lap, np.clip((v-.10*rong)/(.80*rong), 0, .999))*((v > .10*rong) & (v < .90*rong)); 
    if vien: a = np.maximum(a, np.maximum(np.exp(-((v-.045*rong)/(.028*rong+.0011))**4), np.exp(-((v-.95*rong)/(.028*rong+.0011))**4)))
    return a, ss(rong*1.0, rong*.985, v)
CHAN = {}
def nen_vua():
    """long bào: nhung đỏ thắm, thêu rồng chỉ vàng; áo choàng nhung mận viền vàng"""
    for i, t in enumerate(TEN):
        k = pi == i
        if VL[i] not in ('ao', 'choang') or not k.any(): continue
        g, p = G[k], P[k]; a = cach_mep(i, k); E = np.zeros(k.sum()); nd = E.copy(); goc = np.arctan2(g[:, 0], -(g[:, 1]+.02))
        def them(e, n, c=1.): nonlocal E, nd; e = np.where(c, e, 0); n = np.where(c, n, 0); E = np.where(n > .5, e, np.maximum(E, e)); nd = np.maximum(nd, n)
        if t == 'vay':
            z = g[:, 2]-g[:, 2].min(); r_ = lay(hv('dia'), goc/(2*math.pi)*22+.5*np.mod(np.floor(z/.11), 2), z/.11)*.0; them(r_, 0*r_); d = goc*.30; tr = np.abs(g[:, 0]); truoc = g[:, 1] < -.02; them(*dai_theu(k, z, tr, 'tet', .046, .085)); E = np.where(~truoc & (tr < .06), 0, E); nd = np.where(~truoc & (tr < .06), 0, nd); e, n = dai_theu(k, z*1., np.abs(tr), 'tet', .10, .1); them(*dai_theu(k, goc*.32, z, 'gau', .20, 2*math.pi*.32/11)); e, n = dai_theu(k, goc*.32, z-.205, 'tet', .042, 2*math.pi*.32/22); them(e*(z > .205), n*(z > .205)); s_ = lay(hv('dia'), goc*.32/.105+.5*np.mod(np.floor(z/.105), 2), z/.105); them(s_*(nd < .5)*(np.abs(tr) > .055)*(z > .26), 0*s_)
        elif t == 'than_ao':
            tay = np.abs(g[:, 0]) > .215+.10*(1.42-g[:, 2]); s_ = lay(hv('dia'), g[:, 0]/.105+.5*np.mod(np.floor(g[:, 2]/.105), 2), g[:, 2]/.105); s_ = np.where(tay, lay(hv('dia'), um[k][:, 0]/.105, um[k][:, 1]/.105), s_); them(s_, 0*s_)
            x, z = g[:, 0]/.34+.5, (g[:, 2]-1.115)/.17; tr = (g[:, 1] < -.02) & (x > -.12) & (x < 1.12) & (z > -.08) & (z < 1.08) & ~tay; e = lay(hv('rong', .34), np.clip(x, 0, .999), np.clip(z, 0, .999))*((x > 0) & (x < 1) & (z > 0) & (z < 1)); them(np.where(tr, e, 0), np.where(tr, 1., 0), tr); b_ = np.minimum(np.minimum(x+.10, 1.10-x)*.34, np.minimum(z+.06, 1.06-z)*.17); them(np.where(tr, np.exp(-((b_-.004)/.0028)**4), 0), 0*e)
            co_ = (np.hypot(g[:, 0], g[:, 1]+.02) < .16) & (g[:, 2] > 1.36); e, n = dai_theu(k, goc*.10, a, 'tet', .044, .0628); them(e, n, co_)
            for s in (-1, 1):
                c = tay & (g[:, 0]*s > .30); q = g[c]; o = q.mean(0); ax = np.linalg.svd(q[::37]-o, full_matrices=False)[2][0]; b1 = np.cross(ax, [0, 1., 0]); b1 /= np.linalg.norm(b1); b2 = np.cross(ax, b1); an = np.arctan2((g-o)@b2, (g-o)@b1); e, n = dai_theu(k, an*.085, a, 'gau', .105, 2*math.pi*.085/6); them(e, n, c)
                c = tay & (g[:, 0]*s > .15); q = (g-[0, 0, 0])@(ax*np.sign(ax[0]*s)); z0 = np.percentile(q[c], 34); e, n = dai_theu(k, an*.085, q-z0, 'tet', .036, 2*math.pi*.085/8); them(e*(q > z0), n*(q > z0), c)
        else:      # áo choàng: nghi = (dọc cổ, 0, -dài)
            L_, D__ = 1.8, .95; d = np.minimum(np.minimum(g[:, 0], L_-g[:, 0]), g[:, 2]+D__); d2 = g[:, 2]+D__ < np.minimum(g[:, 0], L_-g[:, 0]); them(*dai_theu(k, np.where(d2, g[:, 0], g[:, 2]), d, 'gau', .11, .11)); s_ = lay(hv('dia', .15), g[:, 0]/.15+.5*np.mod(np.floor(g[:, 2]/.15), 2), g[:, 2]/.15); them(s_*(nd < .5), 0*s_)
        ch = t == 'choang'; n1, n2 = fb(p, 7, 3), fb(p, 45, 5); nh = .5+.5*fb(np.c_[um[k]*[260, 60], 0*n1], 1, 7, 2); goc_m = srgb(74, 12, 40) if ch else srgb(158, 16, 38); toi = srgb(52, 8, 30) if ch else srgb(104, 8, 28)
        b = goc_m*(.86+.16*n1+.10*n2+.10*nh)[:, None]; b = b*(1-nd[:, None])+toi*(.9+.2*n2)[:, None]*nd[:, None]; vang = srgb(196, 150, 66)*(.78+.30*E+.14*n2)[:, None]; e = ss(.08, .62, E); chi = .5+.5*np.sin((um[k][:, 0]+um[k][:, 1])*2*math.pi/.0068)      # mũi chỉ rộng bốn điểm ảnh, mảnh hơn thì răng cưa
        vang = vang*(.86+.14*chi)[:, None]; BC[k] = b*(1-e[:, None])+vang*e[:, None]; R[k] = (.84+.06*n2)*(1-e)+(.40+.10*n2)*e; M[k] = .85*e; H[k] = .00012*nh+.0016*np.sqrt(np.clip(E, 0, 1))*e+.00012*chi*e+.0006*nd; mat_na('theu', k, e); mat_na('nhung', k, 1-e); CHAN[t] = e
def nen_da():
    im = np.asarray(Image.open(B.DA(BO)), np.float32)/255; g = im@np.array([.3, .59, .11], np.float32); hp = g-cv2.GaussianBlur(g, (0, 0), 5); hp2 = cv2.GaussianBlur(g, (0, 0), 1.2)-cv2.GaussianBlur(g, (0, 0), 14)
    for i, t in enumerate(TEN):
        k = pi == i
        if VL[i] != 'da' or not k.any(): continue
        q, u, p = G[k], mh[k], P[k]; c = lay(im, u[:, 0], u[:, 1]); f, f2 = lay(hp, u[:, 0], u[:, 1]), lay(hp2, u[:, 0], u[:, 1]); x, y = u[:, 0]*1000, (1-u[:, 1])*1000; dau = t == 'dau'; scalp = (y > 180) & (y < 850) & (x > 630) & (((x < 765) & (np.abs(y-516) < 95)) | ((x < 797) & (np.abs(y-516) >= 95)) | ((np.abs(y-516) > 185) & (x < 842))) if dau else np.zeros(len(x), bool)
        xam = c@np.array([.3, .59, .11]); n1, n2, n3 = fb(q, 14, 3), fb(q, 60, 7), vn(q, 700, 9); gia = BO == 'NhaVua'; tai = srgb(206, 190, 170) if gia else srgb(196, 172, 150); b = (c*.80+xam[:, None]*.20)*.62+tai*(xam/.72)[:, None]*.38; b = b*(1+.08*n1+.05*n2)[:, None]; b *= np.array([.90, .93, .92])*(.86 if gia else .84)
        moi = ss(884, 893, x)*ss(926, 917, x)*ss(27, 20, np.abs(y-516))*dau; b = b*(1-.28*moi[:, None])+srgb(112, 90, 94)*.28*moi[:, None]
        h = .00055*f+.0009*f2+.00005*n3+.00006*vn(q, 380, 11)
        gn = np.exp(-(vn(q+.012*np.stack([vn(q, 22, 5), vn(q, 22, 6), vn(q, 22, 7)], 1), (34, 34, 20), 21)/.055)**2)*ss(.0, .5, vn(q, 9, 22)); 
        if t == 'tay': h += .0007*gn*ss(.1, .3, .4-np.abs(f*4)); mat_na('gan', k, .8*gn)
        else: mat_na('gan', k, .55*gn*np.maximum(ss(.05, .075, np.abs(q[:, 0])), ss(1.60, 1.55, q[:, 2]) if 0 else 0)*(~scalp))
        if dau and scalp.any():
            s_ = .5+.5*fb(np.c_[np.arctan2(q[:, 0], -(q[:, 1]+.02))*70, q[:, 2]*6, q[:, 1]*70], 1, 31, 2); mt = srgb(176, 172, 164) if gia else srgb(56, 38, 26); w_ = ss(-.15, .25, fb(q, 120, 15, 2)+.85)[:, None]*scalp[:, None]; w_ = gaussian_mem(k, w_[:, 0], 3)[:, None]; b = b*(1-w_)+mt*(.45+.75*s_)[:, None]*w_; h = h*(1-w_[:, 0])+w_[:, 0]*.0006*s_
        BC[k] = b; R[k] = np.clip(.56+.10*n2-.5*f-.10*moi, .3, .9); H[k] = h; mat_na('da', k, 1-scalp); mat_na('tim', k, ss(.05, .75, n1+.6*fb(q, 6, 13)-.1)*(~scalp)*.8); mat_na('ban_da', k, ss(-.1, .8, fb(q, 18, 17)+.35*n2)*(~scalp)); mat_na('hoc_mat', k, dau*np.exp(-(((x-846)/17)**2+((np.abs(y-516)-37)/24)**2)))
        if not gia: mat_na('rau_on', k, dau*ss(866, 885, x)*ss(985, 950, x)*ss(130, 90, np.abs(y-516))*(1-moi)*(.55+.45*ss(-.2, .5, n3)))
def gaussian_mem(k, a, s): o = np.zeros((S, S), np.float32); c = np.zeros((S, S), np.float32); q = np.zeros(m); q[k] = a; o[co] = q; q[:] = 0; q[k] = 1; c[co] = q; return (gaussian_filter(o, s)/np.maximum(gaussian_filter(c, s), 1e-6))[co][k]
def nen_khac():
    for i, t in enumerate(TEN):
        k = pi == i; v = VL[i]
        if not k.any() or v in ('da', 'choang') or (v == 'ao' and BO == 'NhaVua'): continue
        q, p = G[k], P[k]; n1, n2, n3 = fb(q, 9, i+3), fb(q, 55, i+5), fb(q, 300, i+9, 2); a = cach_mep(i, k); d = cach_mep(i, k, 'duong'); sd = i*17+5
        if v == 'mat':
            c = V[T[PI == i]].reshape(-1, 3); g = NG[T[PI == i]].reshape(-1, 3); o = (g.min(0)+g.max(0))/2; r = np.ptp(g[:, 0])/2; o[1] = g[:, 1].min()+r; e = (q-o)/r; g_ = np.arccos(np.clip(-e[:, 1]/np.linalg.norm(e, axis=1), -1, 1)); an = np.arctan2(e[:, 0], e[:, 2]); ir = ss(.52, .48, g_); dt = ss(.21, .18, g_); b = srgb(188, 176, 162)*(1-.10*ss(.3, .7, fb(np.c_[an*4, g_*3, 0*an], 3, 5)))[:, None]; ti = srgb(112, 124, 128)*(.75+.35*vn(np.c_[an*14, g_*2, 0*an], 1, 3))[:, None]; b = b*(1-ir[:, None])+ti*ir[:, None]; b = b*(1-.75*dt[:, None]); b = b*.72+srgb(150, 152, 150)*.28; BC[k] = b; R[k] = .28; H[k] = 0; continue
        if v in ('ao', 'vai', 'bao'):
            bu = {'ao': .0032, 'vai': .0030, 'bao': .0058}[v]; h, so = det(k, bu, v != 'bao'); b0 = {'ao': srgb(214, 208, 196), 'vai': srgb(74, 62, 50) if BO.startswith('Linh') else srgb(60, 44, 40) if BO == 'NhaVua' else srgb(206, 200, 188), 'bao': srgb(158, 134, 96)}[v]; b = b0*(.74+.22*h+.10*so+.10*n1+.05*n2)[:, None]; H[k] = (.0004 if v != 'bao' else .0011)*h*(.8+.3*so)+.00025*n3; R[k] = .90+.05*n2; vi = ss(.0215, .0195, a); chi = np.exp(-((a-.0165)/.0011)**2)*(np.mod(um[k].sum(1)/.0085, 1) < .62); chi = np.maximum(chi, np.exp(-((d-.0052)/.0011)**2)*(np.mod(um[k][:, 1]/.0085, 1) < .62)); b = b*(1-.10*vi[:, None])+(b0*1.12-b)*.75*chi[:, None]; H[k] += .0005*chi; BC[k] = b; mat_na('vai', k, np.ones(k.sum())); mat_na('gau_xo', k, ss(.012, .001, a+.006*n2))
            z = q[:, 2]; mat_na('bun', k, (ss(.78, .46, z)*1. if t == 'vay' else ss(.52, .30, z) if t == 'quan' else .55*ss(1.2, 1.0, z) if t == 'than_ao' else .4)*ss(-.55, .35, n1+.4*n2)); mat_na('mo_hoi', k, (np.exp(-((np.abs(q[:, 0])-.20)/.05)**2-((z-1.30)/.07)**2)+.6*np.exp(-(q[:, 0]/.10)**2-((z-1.42)/.05)**2))*(t == 'than_ao')*(.7+.4*n1))
            if t in ('vay', 'than_ao', 'quan'):      # vá, rách
                for j, (x0, y0, z0, r_) in enumerate(((.12, -1, .70, .040), (-.09, 1, .78, .034), (.13, 1, 1.22, .032), (.11, -1, .44, .03))):
                    c = np.sign(q[:, 1]) == y0; e = np.maximum(np.abs(q[:, 0]-x0), np.abs(z-z0)*.85)-r_*(1+.08*n2); va = c*ss(.0012, -.0012, e); mat_na('va', k, va*(.6+.4*h)); H[k] += .0011*va; kh = c*np.exp(-((e+.004)/.0011)**2)*(np.mod((q[:, 0]+z)/.009, 1) < .55); mat_na('chi_va', k, kh); H[k] += .0006*kh
                for x0, y0, z0, g_, l in ((-.10, -1, .62, .5, .055), (.05, 1, .60, 1.2, .07), (-.12, -1, 1.18, .2, .045), (.10, -1, 1.10, -.6, .04)): c = np.sign(q[:, 1]) == y0; x_, y_ = (q[:, 0]-x0)*math.cos(g_)+(z-z0)*math.sin(g_), -(q[:, 0]-x0)*math.sin(g_)+(z-z0)*math.cos(g_); w_ = .0045*np.sqrt(np.clip(1-(x_/l)**2, 0, 1)); ra = c*(np.abs(x_) < l)*ss(w_+.0012, w_-.0006, np.abs(y_+.002*vn(q, 120, 8))); mat_na('rach', k, ra); H[k] -= .0015*ra
        elif v == 'ngua':      # lông ngắn bết, chân mõm sẫm, móng sừng, sẹo mồ hôi yên
            x, y, z = q.T; s1 = vn(np.c_[um[k]*[1500, 170], 0*x], 1, 3); s2 = vn(np.c_[(um[k]+.004*np.stack([n2, n1], 1))*[520, 60], 0*x], 1, 5); bet = ss(.05, .5, fb(q, 26, 7, 3)); nen = srgb(112, 66, 38); toi = srgb(38, 26, 20); mom = ss(1.60, 1.70, y)*(z > 1.2); ch = np.maximum(ss(.72, .42, z), mom); song = .5*np.exp(-(x/.06)**2)*(z > 1.1); t_ = np.clip(np.maximum(ch, song), 0, 1); b = nen*(1-t_[:, None])+toi*t_[:, None]; b = b*(.86+.16*s1+.13*s2+.12*n1)[:, None]; bung = ss(.86, .76, z)*(np.abs(y) < .5); b = b*(1+.25*bung[:, None]); b = b*(1-.13*bet)[:, None]
            sao = ss(.030, .018, np.hypot(x*1.3, (y-1.31)*.75-(z-1.79)*.66)+.006*n2)*(z > 1.70)*(np.abs(x) < .05); b = b*(1-sao[:, None])+srgb(196, 184, 164)*(.85+.15*s1)[:, None]*sao[:, None]; mg = ss(.098, .092, z); van = .5+.5*np.sin((z+.002*n2)*2*math.pi/.011); b = b*(1-mg[:, None])+srgb(74, 62, 50)*(.75+.20*van+.12*vn(np.c_[um[k]*[600, 20], 0*x], 1, 9))[:, None]*mg[:, None]; mat = ss(.019, .014, np.hypot(y-1.335, z-1.742))*(np.abs(x) > .05); b = b*(1-.6*mat[:, None])
            BC[k] = b; R[k] = (.74+.08*s1-.16*bet)*(1-mg)+.6*mg-.25*mat; H[k] = (.00035*s1+.0006*s2-.0004*bet)*(1-mg)+.0003*van*mg; mat_na('ngua', k, 1-mg); mat_na('bet', k, bet*(1-mg)); mat_na('mong', k, mg); mat_na('bun', k, np.maximum(ss(.60, .10, z)*.9, ss(.05, -.16, x)*.55+ss(.5, .75, n1)*.5)*ss(-.6, .3, n1+.4*n2)); mat_na('bot_mo_hoi', k, ss(.05, .5, n2+.5*n1)*np.maximum(np.exp(-((y-.34)/.05)**2), .6*np.exp(-((z-.86)/.08)**2)*(y < .5)*(y > -.3)))
        elif v == 'bom':
            dm = -q[:, 2].min(); w_ = np.ptp(V[np.unique(T[PI == i])][:, 0]); s1 = vn(np.c_[q[:, 0]*2100, q[:, 2]/dm*4+i*7, 0*q[:, 0]], 1, sd); s2 = vn(np.c_[q[:, 0]*700, q[:, 2]/dm*2+i*3, 0*q[:, 0]], 1, sd+1); q_ = np.clip(.45+.35*s1+.3*s2, 0, 1)[:, None]; BC[k] = srgb(20, 15, 12)*(1-q_)+srgb(66, 48, 34)*q_; R[k] = .52+.1*s1; H[k] = .00018*s1; mat_na('toc', k, np.ones(k.sum())); mat_na('ngon', k, ss(.5, 1., -q[:, 2]/dm))
        elif v == 'xich': h = xich(k); BC[k] = srgb(126, 128, 130)*(.16+.92*h)[:, None]*(1+.10*n1)[:, None]; R[k] = .52-.18*h+.06*n2; M[k] = .55+.40*h; H[k] = .0021*h; mat_na('xich', k, np.ones(k.sum())); mat_na('gi', k, ss(-.05, .55, n1+.35*n2+.5*ss(.8, .5, q[:, 2])*(t == 'vay'))); mat_na('bun', k, .7*ss(.70, .46, q[:, 2])*(t == 'vay')*ss(-.5, .4, n1+.4*n2))
        elif v == 'da_thuoc':
            r1 = 1-np.abs(vn(q, 170, sd)); r2 = 1-np.abs(vn(q, 420, sd+1)); nut = np.exp(-(vn(q+.004*np.stack([n2, n1, n2], 1), 95, sd+2)/.05)**2)*ss(-.1, .5, n1); b0 = srgb(92, 58, 36) if t not in ('dai', 'duoi_dai', 'can_kiem') else srgb(70, 40, 26); b0 = srgb(66, 30, 24) if BO in ('NhaVua', 'VuongMien') else b0; BC[k] = b0*(.80+.18*r1+.12*n1+.06*n3)[:, None]*(1-.35*nut)[:, None]; R[k] = .66+.10*n2-.08*r1; H[k] = .00035*r1+.00018*r2-.0006*nut; mat_na('da_thuoc', k, np.ones(k.sum())); mat_na('nut', k, nut); z = q[:, 2]
            if t == 'ung': mat_na('bun', k, ss(.30, .02, z+.10*n1)*(.75+.4*n2)+.0); de = ss(.0235, .0205, z); BC[k] *= (1-.45*de)[:, None]; ch = np.exp(-((d-.0055)/.0011)**2)*(np.mod(um[k][:, 1]/.008, 1) < .6); H[k] += .0005*ch; mat_na('chi_va', k, ch*.7)
            if t in ('dai', 'duoi_dai'): e = np.abs(um[k][:, 1] if t == 'dai' else um[k][:, 0]); w_ = .021 if t == 'dai' else .0135; g_ = np.exp(-((e-w_)/.0013)**2); H[k] -= .0008*g_; BC[k] *= (1-.35*g_)[:, None]
            if t == 'can_kiem': x_ = P[k][:, 0]*0+um[k][:, 0]; H[k] += .0010*np.abs(np.sin((um[k][:, 1]+um[k][:, 0]*.4)*math.pi/.0062))
        elif v in ('sat', 'dong', 'vang', 'kiem'):
            bua = np.abs(vn(q, 120 if BO == 'VuongMien' else 60, sd)); b0 = dict(sat=srgb(132, 132, 134), dong=srgb(156, 116, 58), vang=srgb(214, 160, 66), kiem=srgb(168, 170, 174))[v]; BC[k] = b0*(.88+.12*n1+.10*(bua-.4))[:, None]; M[k] = .96; R[k] = dict(sat=.46, dong=.44, vang=.33, kiem=.30)[v]+.08*n2+.05*n3; H[k] = (.00022 if v != 'kiem' else .00003)*bua+.00002*n3; mat_na(v, k, np.ones(k.sum()))
            if v == 'kiem': H[k] += .00006*np.sin(um[k][:, 0]*2*math.pi/.0021+3*n1); d_ = np.array([1, .05, -.11]); d_ /= np.linalg.norm(d_); s_ = (p-[25.4, -.06, 2.25+B.KIEM])@d_; mat_na('mau', k, ss(.40, .52, s_+.05*n1)*ss(-.6, .1, n2+.6*ss(.45, .56, s_))+.8*ss(.30, .42, s_)*ss(.25, .4, n1*.6+.5*vn(np.c_[s_*6, p[:, 2]*160, 0*s_], 1, 5)))
            if v == 'sat': mat_na('gi', k, ss(.0, .6, n1+.35*n2))
            if t in ('ray', 'vanh'):
                L_ = np.ptp(V[np.unique(T[PI == i])][:, 0]); h_ = q[:, 2].max(); n_ = 7 if t == 'ray' else 16; j = np.floor((q[:, 0]/L_+.5)*n_); xh = L_*((j+.5)/n_-.5)+.0002*np.sin(j*7.1); e = np.hypot(q[:, 0]-xh, q[:, 2]-h_/2-.0001*np.sin(j*5.3))/(h_*.5-.0013); tr = ss(1.04, .92, e)*(N[k][:, 1] < -.3); BC[k] = BC[k]*(1-tr[:, None])+srgb(228, 218, 200)*tr[:, None]; M[k] *= 1-tr; R[k] = R[k]*(1-tr)+.22*tr; K['vang'][k] *= 1-tr; mat_na('trai', k, tr); H[k] *= 1-tr
        elif v.startswith('ngoc_'): c = dict(do=srgb(128, 6, 18), lam=srgb(16, 40, 138), tim=srgb(84, 26, 122), luc=srgb(14, 98, 50))[v[5:]]; r_ = np.hypot(q[:, 0], q[:, 2]); r_ /= max(r_.max(), 1e-6); van = ss(.2, .8, fb(q, 240, sd, 3)); BC[k] = c*(.72+.55*r_**3+.14*van)[:, None]; R[k] = .075+.03*van; H[k] = 0; mat_na('ngoc', k, np.ones(k.sum()))
        elif v == 'trai': BC[k] = srgb(226, 216, 200)*(.94+.06*n2)[:, None]; R[k] = .24; mat_na('trai', k, np.ones(k.sum()))
        elif v in ('toc', 'toc_bac', 'long', 'duoi'):
            x, z = q[:, 0], q[:, 2]; x = x-np.round((x)/(1.6*{'toc': .030, 'toc_bac': .030, 'long': .016, 'duoi': .013}[v]))*(1.6*{'toc': .030, 'toc_bac': .030, 'long': .016, 'duoi': .013}[v]); dm = {'toc': .24, 'toc_bac': .30, 'long': .040, 'duoi': .062}[v]; t_ = np.clip(-z/dm, 0, 1); s1 = vn(np.c_[x*2600, t_*3+i*7, 0*x], 1, sd); s2 = vn(np.c_[x*900, t_*2+i*3, 0*x], 1, sd+1); c0, c1 = dict(toc=(srgb(48, 31, 20), srgb(104, 74, 48)), toc_bac=(srgb(98, 95, 89), srgb(228, 224, 214)), long=(srgb(122, 112, 93), srgb(232, 222, 199)), duoi=(srgb(18, 14, 12), srgb(44, 34, 28)))[v]; q_ = np.clip(.5+.35*s1+.3*s2, 0, 1); b = c0*(1-q_[:, None])+c1*q_[:, None]; goc_ = ss(.35, .0, t_); b *= (1-(.55 if v == 'long' else .38)*goc_)[:, None]; b = b*(1-(ss(.45, 1., t_) if v == 'toc_bac' else 0*t_)[:, None]*np.array([.02, .07, .19])); BC[k] = b; R[k] = (.82 if v in ('toc_bac', 'long') else .55)+.10*s1; H[k] = .00012*s1; mat_na('toc', k, np.ones(k.sum())); mat_na('ngon', k, ss(.6, 1., t_))
        if v == 'long' and t == 'co_long': s1 = fb(np.c_[um[k]*[900, 90], 0*n1], 1, sd, 2); BC[k] = srgb(112, 103, 86)*(.90+.12*s1+.08*n1)[:, None]; H[k] = .0007*s1; R[k] = .9
def dau_vua():
    """máu quanh vết đâm, bụi gấu áo, bụi trần rơi: tọa độ thật của vua đã ngồi"""
    v_, y_ = 26., 2.25; p0 = np.array([v_-.60, -.06, y_+B.KIEM]); d = np.array([1, .05, -.11]); d /= np.linalg.norm(d); r_ = P-p0; s = r_@d; k = np.linalg.norm(r_-s[:, None]*d, axis=1); la = np.isin(vl, ['ao', 'choang', 'long', 'da_thuoc', 'vang', 'dong']) & np.isin(ten, ['than_ao', 'vay', 'choang', 'co_long', 'dai']); tr = la & (N[:, 0] < .35)
    n1, n2 = fb(P, 22, 3), fb(P, 90, 5); c = P[tr & (ten == 'than_ao') & (k < .03)]; c = c[c[:, 0].argmin()] if len(c) else p0+d*.5; print('vet dam', c); dy, dz = P[:, 1]-c[1], c[2]-P[:, 2]; loang = ss(.105, .030, np.hypot(dy*1.1, dz*np.where(dz > 0, .62, 1.3))+.028*n1+.010*n2); dong = np.zeros(m)
    for yy, L_, w_ in ((0, .42, .012), (.018, .26, .008), (-.02, .33, .009), (-.045, .16, .006), (.04, .20, .006)): u = dy-yy-.012*vn(np.c_[0*dz, dz*9, 0*dz+yy*90], 1, 7); dong = np.maximum(dong, np.exp(-(u/(w_*(1+.4*n1)))**2)*ss(L_, L_*.75, dz)*ss(-.02, .01, dz))
    giot = ss(.62, .72, vn(P, 95, 31)*.5+.5)*ss(.45, .15, np.abs(dy))*ss(-.1, .2, dz)*ss(.60, .25, dz)*.8; mau = np.where(tr, np.clip(np.maximum(np.maximum(loang, dong), giot), 0, 1), 0); K['mau'] = mau; K['mau_day'] = np.where(tr, ss(.5, .95, loang*.9+.25*n2), 0); K['bui_gau'] = np.where(np.isin(ten, ['vay', 'choang']), ss(2.45+.30, 2.45+.02, P[:, 2]+.08*n1), 0); K['bui_tran'] = np.where(np.isin(ten, ['vay', 'choang', 'than_ao', 'co_long']), np.clip(N[:, 2], 0, 1)*ss(-.5, .4, n1+.3*n2), 0)
K['ban'] = 1.-np.isin(vl, ['toc', 'toc_bac', 'long', 'duoi', 'bom'])      # bẩn khe: chừa tóc và lông
nen_da(); nen_khac()
if BO == 'NhaVua': nen_vua(); dau_vua()
# ---- độ cao -> normal không gian tiếp tuyến (DirectX), theo mật độ thật
h = day(H); dn = day(dens); gy, gx = np.gradient(gaussian_filter(h, .45)); gx, gy = np.clip(gx*dn, -2.2, 2.2), np.clip(gy*dn, -2.2, 2.2); bien = gaussian_filter((~co).astype('f'), 1.) > .15; id_ = np.where(co, 0, 0); id_[co] = DD[tr]; e = (np.abs(np.diff(id_, axis=0, prepend=id_[:1])) > 0) | (np.abs(np.diff(id_, axis=1, prepend=id_[:, :1])) > 0); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(np.clip((n*.5+.5)*255+.5, 0, 255).astype('u1')).save(KE+BO+'_nen_N.png')
ghi('nen_BC', np.clip(BC, 0, 1)); ghi('nen_R', np.clip(R, .04, 1)); ghi('nen_M', M); hh = h-gaussian_filter(h, 12); Image.fromarray(np.clip(127.5+hh/(3*hh[co].std()+1e-9)*127.5, 0, 255).astype('u1')).save(KE+BO+'_cao.png')
for t in list(K):
    if K[t].max() < .05: print('trong', t); continue
    ghi('m_'+t, K[t], .5)
Image.fromarray((co*255).astype('u1')).save(KE+BO+'_phu.png'); print('mat na', sorted(K), round(time.time()-t0, 1))
