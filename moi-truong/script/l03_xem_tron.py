# -*- coding: utf-8 -*-
"""L03: xem công thức LANG của M_Lang bằng numpy (CPU): trong mỗi ô 2 m, G cháy tăng từ trái sang phải 0..1, R rêu tăng từ trên xuống 0..0,9. -> kit/reports/LANG/L03/tron_chay_reu.jpg"""
import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from l03_texture import DVK, ss, nhieu, S
Q = 680; e = lambda a: a[..., None]; lp = lambda a, b, w: a*(1-w)+b*w
def doc(p, uv=1.):
    r = []
    for k in ('BC', 'N', 'ORM'):
        a = cv2.imread('%s/models/moi-truong/textures/%s_%s.png' % (DVK, p, k), -1).astype(np.float32)/255; a = cv2.resize(a, (Q, Q), interpolation=3) if uv == 1 else cv2.resize(a[:int(S*uv), :int(S*uv)], (Q, Q), interpolation=3); r.append(a)
    return r[0][..., 2::-1]**2.2, r[0][..., 3], r[1][..., ::-1]*2-1, r[2][..., ::-1]
TH = dict(Da=(0, .95), Gach=(0, .95), Vach=(0, 1), GoDam=(1, .85), VanGo=(1, .85), Ngoi=(0, .8), Rom=(.85, .85), Sat=(0, .55)); CC, HC, NC, OC = doc('Village/T_LangGoChay'); MC, HM, NM, OM = doc('Island/T_Moss', .7); A = []
n1 = cv2.resize(nhieu(3, 901, 3), (Q, Q))-.5; n2 = cv2.resize(nhieu(2, 902, 2), (Q, Q))*.6+.2-.5; G = np.tile(np.linspace(0, 1, Q), (Q, 1)); R = np.tile(np.linspace(0, .9, Q)[:, None], (1, Q)); up = .3
for n, (than_, soot_) in TH.items():
    C, HB, NB, O = doc('Village/T_Lang'+n); kb = np.clip(G*5, 0, 1)*np.clip((1-G)*6, 0, 1); b = np.clip(G+(.55*n1+.35*n2+.20*(.5-HB))*kb, 0, 1); than = ss(.36, .60, b+.30*(.5-HC)*kb)*than_; soot = ss(.04, .80, b)*soot_; kr = np.clip(R*5, 0, 1); m = ss(.32, .68, R*(.5+.5*(.55+.9*up))+(.6*n1+.5*n2+.35*(HM-HB))*kr)*kr*(1-.45*than); wet = .35*np.clip(.35+.65*up+.8*n2, 0, 1)*(1-.5*m)
    k = C*e(1+.22*n2); g = e(k@np.array([.3, .59, .11]))*np.array([1.03, 1, .96]); k = lp(k, g, e(.55*soot)); k = lp(k, k*.11+np.array([.0075, .0072, .0070]), e(.92*soot)); k = lp(k, CC*e(1+.5*n1), e(than)); k = lp(k, MC*e(1-.4*soot), e(.94*m))*e(lp(1, .62, wet)); N = lp(lp(NB, NC, e(than)), NM, e(.8*m)); N /= np.linalg.norm(N, axis=-1, keepdims=True); ao = lp(lp(O[..., 0], OC[..., 0], than), OM[..., 0], m)
    L = np.array([-.45, -.62, .64]); L /= np.linalg.norm(L); x = k*e(2.6*np.clip(N@L, 0, 1)+.9*ao)*1.4; i = (np.clip(x/(1+.35*x), 0, 1)**(1/2.2)*255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(i, n+'  chay ->  reu xuong', (8, Q-10), 0, .7, (0, 0, 0), 4, 16); cv2.putText(i, n+'  chay ->  reu xuong', (8, Q-10), 0, .7, (240, 240, 240), 1, 16); A.append(i[::1])
cv2.imwrite(DVK+'/kit/reports/LANG/L03/tron_chay_reu.jpg', cv2.resize(np.vstack([np.hstack(A[:4]), np.hstack(A[4:])]), None, fx=.75, fy=.75, interpolation=3), [1, 92])
