# -*- coding: utf-8 -*-
"""D13: ảnh đưa vào Painter. DVK_TAM=<tạm> python d13_mat_na.py <bộ>   -> <TAM>/kenh/<bộ>_nen_*.png, <bộ>_m_*.png, <bộ>_phu.png
Chất nền lấy đúng texture, UV, tint món đang dùng trong game (d13_bo.vat_lieu), chuyển sang UV mới; mặt nạ theo d13_bo.chi_tiet."""
import os, sys, time; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, d13_bo as B
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
BO = sys.argv[1]; S = int(os.environ.get('CO', 2048)); KE = B.TAM+'kenh/'; os.makedirs(KE, exist_ok=True); t0 = time.time()
[os.remove(KE+f) for f in os.listdir(KE) if f.startswith(BO+'_')]
Z = np.load(B.TAM+BO+'.npz'); V, T, U, UM, SL, PI, MM, C, NV, D_ = (Z[k] for k in ('V', 'T', 'U', 'UM', 'S', 'P', 'm', 'C', 'N', 'D')); D_ = np.unique(D_+100000*np.unique(MM, return_inverse=True)[1], return_inverse=True)[1]
tri = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 2), np.float32); chong = 0; Q = U.astype(float).copy(); Q[..., 0] *= S; Q[..., 1] = (1-Q[..., 1])*S
for i, (a, b, c) in enumerate(Q):
    x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)-1).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)+1).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, S), min(y1, S); X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(d) < 1e-9: continue
    u = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; v = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; k = (u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6); o = tri[y0:y1, x0:x1]; g = bc[y0:y1, x0:x1]; trong = (u > 1e-3) & (v > 1e-3) & (u+v < 1-1e-3); chong += int((trong & (o >= 0) & (g.min(-1) > 1e-3) & (g.sum(-1) < 1-1e-3)).sum()); o[k] = i; g[k] = np.stack([u, v], -1)[k]
co = tri >= 0; tr = tri[co]; w = bc[co]; W = np.c_[1-w.sum(1), w]; print(BO, 'phu %.3f' % co.mean(), 'diem chong', chong, round(time.time()-t0, 1), flush=True)
g_ = lambda A: (A[tr]*W[..., None]).sum(1); P, N, Cv, um = g_(V[T]), g_(NV[T]), g_(C), g_(UM); N /= np.linalg.norm(N, axis=1)[:, None]+1e-12; ix = distance_transform_edt(~co, return_distances=False, return_indices=True)
def day(a): o = np.zeros((S, S)+a.shape[1:], np.float32); o[co] = a; return o[ix[0], ix[1]]
def ghi(t, a): Image.fromarray(np.clip(day(np.asarray(a))*255+.5, 0, 255).astype('u1')).save(KE+BO+'_'+t+'.png')
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 0, None)**(1/2.4)-.055)
def mau(a, uv):
    h, w = a.shape[:2]; x, y = uv[:, 0]*w-.5, (1-uv[:, 1])*h-.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x-x0)[:, None], (y-y0)[:, None]; return (a[y0 % h, x0 % w]*(1-f)+a[y0 % h, (x0+1) % w]*f)*(1-g)+(a[(y0+1) % h, x0 % w]*(1-f)+a[(y0+1) % h, (x0+1) % w]*f)*g
cr = lambda a, b: a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]; D1, D2, G1, G2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0], UM[:, 1]-UM[:, 0], UM[:, 2]-UM[:, 0]; dt = cr(G1, G2); dt = np.where(np.abs(dt) < 1e-14, 1e-14, dt); JX = (D1*G2[:, 1:]-D2*G1[:, 1:])/dt[:, None]; JY = (-D1*G2[:, :1]+D2*G1[:, :1])/dt[:, None]; JX /= np.linalg.norm(JX, axis=1)[:, None]+1e-12; JY /= np.linalg.norm(JY, axis=1)[:, None]+1e-12; dm = np.maximum(np.abs(cr(D1, D2)), 1e-14); ti = np.sqrt(np.abs(dt)/dm)/S      # đơn vị UV gốc trên một điểm ảnh mới
n_ = len(P); Bc, Nn, Rr, Me, Ao, H = np.zeros((n_, 3), 'f'), np.zeros((n_, 3), 'f'), np.zeros(n_, 'f'), np.zeros(n_, 'f'), np.ones(n_, 'f'), np.full(n_, .5, 'f'); sl = SL[tr]
for s in np.unique(SL):
    f, tint, lap = B.vat_lieu(str(s)); a = [np.asarray(Image.open(f+'_%s.png' % h), np.float32)/255 for h in ('BC', 'N', 'ORM')]; a[0] = np.dstack([lin(a[0][..., :3]), a[0][..., 3:] if a[0].shape[2] > 3 else np.full(a[0].shape[:2]+(1,), .5, 'f')]); co_ = a[0].shape[0]
    # mức thu nhỏ theo từng đảo để không răng cưa hay nhòe
    k = sl == s; m_ = np.bincount(D_, np.log2(np.maximum(ti*lap*co_, 1e-3))*dm)/np.bincount(D_, dm); muc = np.clip(np.floor(m_+.35), 0, 5).astype(int)[D_[tr]]; mm = {}
    for c in np.unique(muc[k]):
        q = k & (muc == c); r = [cv2.resize(z, None, fx=.5**c, fy=.5**c, interpolation=cv2.INTER_AREA) if c else z for z in a]; b, n, o = (mau(z, um[q]*lap) for z in r); Bc[q] = b[:, :3]*tint; H[q] = b[:, 3]; Rr[q] = o[:, 1]; Me[q] = o[:, 2]; Ao[q] = o[:, 0]; v = n[:, :3]*2-1; v[:, 1] *= -1; t = tr[q]; z = (v[:, :1]*JX[t]+v[:, 1:2]*JY[t])*B.N_NEN.get(str(s), 1); v = np.c_[z[:, 0], -z[:, 1], v[:, 2]]; Nn[q] = v/(np.linalg.norm(v, axis=1)[:, None]+1e-9)*.5+.5; mm[int(c)] = int(q.sum())
    print('  %-12s %-20s muc %s' % (s, os.path.basename(f), mm), flush=True)
for m in np.unique(MM):      # đinh tán: nền kim loại
    if B.dinh(str(m)): k = np.flatnonzero(MM[tr] == m); g = B.L._dinh_mask(str(m), P[k], N[k])[0][:, None]; c, r, e = ((.075, .055, .042), .62, .75) if str(m) in B.DINH_SAT else ((.47, .215, .032), .40, .92); Bc[k] = Bc[k]*(1-g)+g*np.array(c); Rr[k] = Rr[k]*(1-g[:, 0])+g[:, 0]*r; Me[k] = Me[k]*(1-g[:, 0])+g[:, 0]*e; Nn[k] = Nn[k]*(1-g)+g*np.array([.5, .5, 1])
# gỗ cháy của món dùng M_Lang: than hiện ở chỗ màu đỉnh G cao, như vật liệu gốc
lang = np.char.startswith(sl.astype(str), 'Lang') & np.isin(np.array([B.lop_slot(str(s)) for s in SL])[tr], ('go',)); tq = np.where(lang, B.ss(.42, .72, Cv[:, 1]+.45*B.fb(P, 9, 21, 4)), 0)*(Cv[:, 1] > .25)
if tq.max() > .05: k = np.flatnonzero(tq > 0); g = tq[k, None]; a = [cv2.resize(np.asarray(Image.open(B.MT+'textures/Village/T_LangGoChay_%s.png' % h).convert('RGB'), np.float32)/255, (1024, 1024), interpolation=cv2.INTER_AREA) for h in ('BC', 'N', 'ORM')]; b, n, o = (mau(z, um[k]) for z in a); v = n*2-1; v[:, 1] *= -1; t = tr[k]; z = v[:, :1]*JX[t]+v[:, 1:2]*JY[t]; v = np.c_[z[:, 0], -z[:, 1], v[:, 2]]*.5+.5; Bc[k] = Bc[k]*(1-g)+g*lin(b); Nn[k] = Nn[k]*(1-g)+g*v; Rr[k] = Rr[k]*(1-g[:, 0])+g[:, 0]*o[:, 1]; Me[k] *= 1-g[:, 0]; print('  than %.3f' % (tq > .5).mean())
ghi('nen_BC', srgb(np.clip(Bc, 0, 1))); ghi('nen_N', Nn); ghi('nen_R', Rr); ghi('nen_M', Me); ghi('nen_AO', Ao); print('nen', round(time.time()-t0, 1), flush=True)
G = {}; lop = np.array([B.lop_slot(str(s)) for s in SL])[tr]; mon = MM[tr]; pid = PI[tr]
for m in np.unique(MM):
    k = mon == m; q = V[T[MM == m]].reshape(-1, 3); B.chem.hop = (q.min(0), q.max(0))
    for t, a in B.chi_tiet(str(m), P[k], N[k], lop[k], pid[k], H[k], Cv[k]).items():
        if t != 'cao': G.setdefault(t, np.zeros(n_, 'f'))[k] = a
for t, a in sorted(G.items()):
    if a.max() < .02 or (a > .1).sum() < 12: print('trong', t); continue
    o = gaussian_filter(day(a), .55); Image.fromarray(np.clip(o*255+.5, 0, 255).astype('u1')).save(KE+BO+'_m_'+t+'.png')
Image.fromarray((co*255).astype('u1')).save(KE+BO+'_phu.png'); print('mat na', sorted(G), round(time.time()-t0, 1))
