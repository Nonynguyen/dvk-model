# -*- coding: utf-8 -*-
"""L03: kiểm 12 bộ (cỡ, mối lặp, dải màu, hướng normal, kênh kim loại) và dựng bảng xem bằng numpy trên CPU, không dùng card đồ họa.
venv/python l03_kiem.py -> kit/reports/LANG/L03/{kiem_texture.json, bang_12_bo.jpg, lap_3x3.jpg}"""
import os, sys, json, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from l03_texture import DVK, OUT, BO, S, ss, mo
R = DVK+'/kit/reports/LANG/L03'; os.makedirs(R, exist_ok=True)
def doc(n): a = {k: cv2.imread('%s/T_Lang%s_%s.png' % (OUT, n, k), -1) for k in ('BC', 'N', 'ORM')}; return a
L = np.array([-.45, .62, .64]); L = L/np.linalg.norm(L)                    # x phải, y lên, z về mắt
def to(c, N, o, V=np.array([0, 0, 1.])):
    """GGX gần đúng: một đèn nắng xám và ánh trời."""
    r, m = o[..., 1:2], o[..., 2:3]; H = (L+V)/np.linalg.norm(L+V); nl = np.clip((N*L).sum(-1, keepdims=True), 0, 1); nh = np.clip((N*H).sum(-1, keepdims=True), 0, 1); a = r**4; D = a/np.maximum((nh*nh*(a-1)+1)**2, 1e-4)/3.1416; F = .04*(1-m)+c*m; tr = .55+.45*N[..., 1:2]
    x = c*(1-m)*(2.4*nl*np.array([1, .97, .9])+.95*tr*o[..., :1]*np.array([.9, .97, 1.08]))+F*(D*nl*.9+.5*tr*o[..., :1]); return x
def ra(x): x = x*1.35; return (np.clip(x/(1+.35*x), 0, 1)**(1/2.2)*255+.5).astype(np.uint8)[..., ::-1].copy()
def tam(T, u, v, N, U, W):
    f = lambda a: cv2.remap(a, ((u % 1)*(a.shape[1]-1)).astype(np.float32), ((1-v % 1)*(a.shape[0]-1)).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32)/255; c = f(T['BC'])[..., 2::-1]**2.2; n = f(T['N'])[..., ::-1]*2-1; o = f(T['ORM'])[..., ::-1]
    n = U*n[..., :1]-W*n[..., 1:2]+N*n[..., 2:3]; return to(c, n/np.linalg.norm(n, axis=-1, keepdims=True), o)          # DirectX: G hướng xuống
def cau(T, q=340):
    y, x = np.mgrid[0:q, 0:q]; x = (x+.5)/q*2.1-1.05; y = 1.05-(y+.5)/q*2.1; r2 = x*x+y*y; z = np.sqrt(np.clip(1-r2, 0, 1)); N = np.dstack([x, y, z]); p = np.arctan2(x, z); th = np.arcsin(np.clip(y, -1, 1)); U = np.dstack([np.cos(p), 0*p, -np.sin(p)]); W = np.cross(N, U); i = tam({k: nho(a, 1024) for k, a in T.items()}, p/3.1416*1.57/1, th/3.1416*1.57, N, U, W); return np.where(ex_(r2 < 1), i, .045)     # cầu đường kính 2 m
def ex_(a): return a[..., None]
def nho(a, k): return cv2.resize(a, (k, k), interpolation=cv2.INTER_AREA)
def phang_(T, q, lap=1):
    v, u = np.mgrid[0:q, 0:q]; u, v = (u+.5)/q*lap, 1-(v+.5)/q*lap; o = np.zeros((q, q, 3)); return tam({k: nho(a, q//lap) for k, a in T.items()}, u, v, o+[0, 0, 1.], o+[1., 0, 0], o+[0, 1., 0])
def can(T, n):
    c = {k: a[300:914, 700:1314] for k, a in T.items()}; q = 512; o = np.zeros((q, q, 3)); v, u = np.mgrid[0:q, 0:q]; i = ra(tam(c, (u+.5)/q, 1-(v+.5)/q, o+[0, 0, 1.], o+[1., 0, 0], o+[0, 1., 0])); cv2.putText(i, n, (8, 500), 0, .6, (0, 0, 0), 4, 16); cv2.putText(i, n, (8, 500), 0, .6, (235, 240, 240), 1, 16); return i
kq, A, B, C = {}, [], [], []; TEN = dict(Da='da xay', Gach='gach', Vach='vua tren khung go', GoDam='go dam', VanGo='van go', GoChay='go chay', Ngoi='ngoi', NgoiDa='ngoi da phien', Rom='rom', Sat='sat gi', DaLat='da lat duong', BunTro='bun lan tro')
for n in BO:
    T = doc(n); h = T['BC'][..., 3].astype(np.float32)/255; c = (T['BC'][..., 2::-1]/255.)**2.2; N = T['N'][..., ::-1]/127.5-1; noi = {}
    for k, a in T.items():
        a = a.astype(np.float32); trong = [np.abs(np.diff(a, axis=q)).mean(axis=(1-q, 2)) for q in (0, 1)]; mep = [np.abs(a.take(0, q)-a.take(-1, q)).mean() for q in (0, 1)]; noi[k] = [round(float(m/np.percentile(t, 99)), 2) for m, t in zip(mep, trong)]     # <= ~1: mép không khác hàng trong
    hh = mo(h, 2); gx = np.roll(hh, -1, 1)-np.roll(hh, 1, 1); gy = np.roll(hh, -1, 0)-np.roll(hh, 1, 0); kq[n] = dict(co=[list(a.shape) for a in T.values()], mau_tb=c.mean((0, 1)).round(3).tolist(), mau_p1_p99=np.percentile(c.mean(2), [1, 99]).round(3).tolist(), nham=round(float(T['ORM'][..., 1].mean()/255), 2), kim_loai=round(float(T['ORM'][..., 0].mean()/255), 2),
        do_lech_do=round(float((c[..., 0]/np.maximum(c.mean(2), 1e-3)).mean()), 2), mep_tren_p99=noi, normal_dx=[round(float(np.corrcoef(-gx.ravel(), N[..., 0].ravel())[0, 1]), 2), round(float(np.corrcoef(-gy.ravel(), N[..., 1].ravel())[0, 1]), 2)], normal_dai=[round(float(np.linalg.norm(N, axis=2).min()), 2), round(float(np.linalg.norm(N, axis=2).max()), 2)])
    a = ra(np.hstack([cau(T), phang_(T, 340)])); cv2.putText(a, 'T_Lang%s  %s' % (n, TEN[n]), (6, 332), 0, .55, (0, 0, 0), 4, 16); cv2.putText(a, 'T_Lang%s  %s' % (n, TEN[n]), (6, 332), 0, .55, (235, 240, 240), 1, 16); A.append(a); B.append(ra(phang_(T, 510, 3))); C.append(can(T, n)); print(n, kq[n], flush=True)
luoi = lambda D, k: np.vstack([np.hstack(D[i:i+k]) for i in range(0, 12, k)])
cv2.imwrite(R+'/bang_12_bo.jpg', luoi(A, 3), [1, 92]); cv2.imwrite(R+'/lap_3x3.jpg', luoi(B, 4), [1, 90]); cv2.imwrite(R+'/can_60cm.jpg', luoi(C, 4), [1, 90]); json.dump(kq, open(R+'/kiem_texture.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
