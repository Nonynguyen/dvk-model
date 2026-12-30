# -*- coding: utf-8 -*-
"""L13: ảnh đưa vào Painter. DVK_TAM=<tạm> python l13_mat_na.py <bộ>   -> <TAM>/kenh/<bộ>_*.png
nen_BC|N|R|M|AO: chất nền lấy từ texture CC0 đang dùng của làng, trải theo mét, mỗi mảnh một chỗ khác nhau.
m_<tên>: mặt nạ vùng (chất liệu và dấu vết đặt tay theo tọa độ thật). Mòn cạnh, bụi, bẩn khe, gỉ loang, sơn bong do generator trong Painter lo."""
import os, sys, time; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import l13_bo as B
from l08_tex import O as ATLAS
BO = sys.argv[1]; S = int(os.environ.get('CO', 2048)); KE = B.TAM+'kenh/'; os.makedirs(KE, exist_ok=True); TX = B.MT+'textures/'; t0 = time.time()
Z = np.load(B.TAM+BO+'.npz'); V, T, U, UM, M, PI, MM = (Z[k] for k in ('V', 'T', 'U', 'UM', 'M', 'P', 'm'))
# ---- quét tam giác: mỗi điểm ảnh biết nằm ở tam giác nào, trọng tâm bao nhiêu
tri = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 2), np.float32); chong = 0; Q = U.copy(); Q[..., 0] *= S; Q[..., 1] = (1-Q[..., 1])*S
for i, (a, b, c) in enumerate(Q):
    x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)-1).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)+1).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, S), min(y1, S); X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(d) < 1e-9: continue
    u = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; v = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; k = (u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6); o = tri[y0:y1, x0:x1]; trong = (u > 1e-3) & (v > 1e-3) & (u+v < 1-1e-3); chong += int((trong & (o >= 0) & (bc[y0:y1, x0:x1].min(-1) > 1e-3)).sum()); o[k] = i; bc[y0:y1, x0:x1][k] = np.stack([u, v], -1)[k]
co = tri >= 0; tr = tri[co]; w = bc[co]; W = np.c_[1-w.sum(1), w]; print(BO, 'phu %.3f' % co.mean(), 'diem chong', chong, round(time.time()-t0, 1), flush=True)
P = (V[T[tr]]*W[..., None]).sum(1); E1, E2 = V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]; NF = np.cross(E1, E2); NF /= np.linalg.norm(NF, axis=1)[:, None]+1e-15; NV = np.zeros_like(V); [np.add.at(NV, T[:, a], NF) for a in range(3)]; NV /= np.linalg.norm(NV, axis=1)[:, None]+1e-15; N = (NV[T[tr]]*W[..., None]).sum(1); mat = M[tr]; pid = PI[tr]; mon = MM[tr]; um = (UM[tr]*W[..., None]).sum(1)
ix = distance_transform_edt(~co, return_distances=False, return_indices=True)
def day(a): o = np.zeros((S, S)+a.shape[1:], np.float32); o[co] = a; return o[ix[0], ix[1]]
def ghi(t, a, che=None): Image.fromarray(np.clip(day(np.asarray(a))*255+.5, 0, 255).astype('u1')).save(KE+BO+'_'+t+'.png')
# ---- chất nền
def doc(t, co_=None): return np.asarray(Image.open(TX+t).convert('RGB').resize((co_, co_), Image.LANCZOS) if co_ else Image.open(TX+t).convert('RGB'), np.float32)/255
_c = {}
def o_atlas(m, h):
    cx, cy, k = ATLAS[m]; a = doc('Village/T_LangDo_%s.png' % h)[cy*256+6:(cy+k)*256-6, cx*256+6:(cx+k)*256-6]; return a
def mau(a, uv, guong=0):
    n = a.shape[0]; q = uv % 1 if not guong else 1-np.abs(uv % 2-1); x, y = q[:, 0]*(n-(1 if guong else 0)), (1-q[:, 1])*(n-1 if guong else n); x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x-x0)[:, None], (y-y0)[:, None]; w_ = (lambda v: np.clip(v, 0, n-1)) if guong else (lambda v: v % n); return (a[w_(y0), w_(x0)]*(1-f)+a[w_(y0), w_(x0+1)]*f)*(1-g)+(a[w_(y0+1), w_(x0)]*(1-f)+a[w_(y0+1), w_(x0+1)]*f)*g
Bc, Nn, Rr, Me, Ao = np.zeros((len(P), 3)), np.zeros((len(P), 3)), np.zeros(len(P)), np.zeros(len(P)), np.ones(len(P)); khoa = np.unique(np.char.add(np.char.add(mon, ':'), pid.astype(str)), return_inverse=True)[1]; rg = np.random.default_rng(12); LE = rg.random((khoa.max()+1, 4)); le = LE[khoa]
# quay normal theo hướng đảo UV trong atlas
D1, D2, G1, G2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0], UM[:, 1]-UM[:, 0], UM[:, 2]-UM[:, 0]; dt = G1[:, 0]*G2[:, 1]-G1[:, 1]*G2[:, 0]; dt = np.where(np.abs(dt) < 1e-14, 1e-14, dt); JX = (D1*G2[:, 1:]-D2*G1[:, 1:])/dt[:, None]; JY = (-D1*G2[:, :1]+D2*G1[:, :1])/dt[:, None]; JX /= np.linalg.norm(JX, axis=1)[:, None]+1e-12; JY /= np.linalg.norm(JY, axis=1)[:, None]+1e-12
for m in np.unique(mat):
    k = mat == m; go = m in ('VanGo', 'GoDam', 'son_do', 'son_xanh')
    if go: f, tl, c = 'Village/T_LangGoDam', 1.45, 1024
    elif m == 'Da': f, tl, c = 'Island/T_Rock', 1.6, 1024
    elif m in ('GoChay', 'Sat'): f, tl, c = 'Village/T_Lang'+m, 1.3 if m == 'Sat' else 1.2, 1024
    else: f = None
    if f: uv = um[k]/tl+le[k, :2]; ds = [mau(doc(f+'_%s.png' % h, c), uv) for h in ('BC', 'N', 'ORM')]
    else: uv = um[k]/(.55 if m != 'day' else .12)+le[k, :2]*2; ds = [mau(o_atlas(m, h), uv, 1) for h in ('BC', 'N', 'ORM')]
    b, n, r = ds
    if go:
        g = b.mean(1, keepdims=True); b = g*np.array([1.06, .99, .90])*1.35*(.80+.42*le[k, 2:3])*np.where(le[k, 3:4] > .86, [1.05, 1.01, .94], [1, 1, 1]) if m != 'GoDam' else g*np.array([1.08, .98, .88])*1.25*(.85+.3*le[k, 2:3])
    elif m == 'Da': g = b.mean(1, keepdims=True); b = (.55*b+.45*g)*np.array([1.02, 1., .95])*(.88+.24*le[k, 2:3]); b = b*(.46/max(.05, b.mean()))
    elif m == 'Sat': g = b.mean(1, keepdims=True); b = .55*b+.45*g*np.array([1.03, 1, .97])
    elif m == 'vai_do': g = b.mean(1, keepdims=True); b = .62*b+.38*g*np.array([1.05, 1, .93]); b *= .9
    elif m.startswith('gom'): g = b.mean(1, keepdims=True); b = .60*b+.40*g; b *= .88 if m == 'gom_nau' else .95
    elif m == 'xam': b = b*.35
    v = n*2-1; v[:, 1] *= -1; t = tr[k]; q = v[:, :1]*JX[t]+v[:, 1:2]*JY[t]; q *= {'Sat': .8}.get(m, 1.); v = np.c_[q[:, 0], -q[:, 1], v[:, 2]]; v /= np.linalg.norm(v, axis=1)[:, None]+1e-9
    Bc[k] = b; Nn[k] = v*.5+.5; Rr[k] = np.clip(r[:, 1]*(1. if m != 'gom_xanh' else 1.1), .3, 1); Me[k] = r[:, 2]*(m == 'Sat'); Ao[k] = r[:, 0]
ghi('nen_BC', Bc); ghi('nen_N', Nn); ghi('nen_R', Rr); ghi('nen_M', Me); ghi('nen_AO', Ao); print('nen', round(time.time()-t0, 1), flush=True)
# than: lớp ván cháy nứt, dùng làm lớp riêng
if (B.TAM and BO != 'KimLoaiGom'):
    uv = um/1.1+le[:, 2:]; b, n, r = (mau(doc('Village/T_LangGoChay_%s.png' % h, 1024), uv) for h in ('BC', 'N', 'ORM')); v = n*2-1; v[:, 1] *= -1; q = v[:, :1]*JX[tr]+v[:, 1:2]*JY[tr]; v = np.c_[q[:, 0], -q[:, 1], v[:, 2]]; v /= np.linalg.norm(v, axis=1)[:, None]+1e-9; ghi('than_BC', b*.8); ghi('than_N', v*.5+.5); ghi('than_R', r[:, 1])
# ---- mặt nạ
G = {}
for m in B.BO[BO]:
    k = mon == m
    for t, a in B.chi_tiet(m, P[k], N[k], mat[k], pid[k]).items():
        if t == 'cao': continue
        G.setdefault(t, np.zeros(len(P)))[k] = a
for t, a in G.items():
    if a.max() < .02: print('trong', t); continue
    o = day(a)
    if t in ('go', 'sat', 'da', 'vai', 'bao', 'gom', 'men', 'xam', 'son2', 'vien', 'soc', 'mat', 'chi', 'khac', 'sap', 'chi_va'): o = gaussian_filter(o, .55)
    Image.fromarray(np.clip(o*255+.5, 0, 255).astype('u1')).save(KE+BO+'_m_'+t+'.png')
Image.fromarray((co*255).astype('u1')).save(KE+BO+'_phu.png'); print('mat na', sorted(G), round(time.time()-t0, 1))
