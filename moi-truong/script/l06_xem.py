# -*- coding: utf-8 -*-
"""L06: xem mặt phố bằng numpy trên CPU (dùng khi card đồ họa đang bận đo). Công thức như PHO trong l03_vat_lieu_ue.py, đất ngoài đường vẽ tạm bằng T_GroundGrass, chưa có cỏ, nhà.
venv/python l06_xem.py -> kit/reports/LANG/L06/mat_bang.jpg; thêm tham số goc thì vẽ cả bốn góc nhìn numpy_*.jpg (chậm)"""
import os, sys, cv2, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import l06_pho as S
L, ss = S.L, S.ss; TX = S.MT+'/textures/'
def bo(n): return {k: cv2.imread(TX+n+'_'+k+'.png', -1).astype(np.float32)[::-1]/255 for k in ('BC', 'N', 'ORM')}      # hàng 0 = v 0
def thap(T): 
    o = {}
    for k, a in T.items(): o[k] = [a]; [o[k].append(cv2.resize(o[k][-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)) for _ in range(8)]
    return o
def lay(T, u, v, cap):
    r = {}
    for k, m in T.items():
        o = 0; c = np.clip(cap, 0, 7.99); lo = np.floor(c).astype(int)
        for i in range(9):
            w = np.where(lo == i, 1-(c-lo), 0)+np.where(lo+1 == i, c-lo, 0)
            if w.max() <= 0: continue
            n = m[i].shape[0]; p = np.pad(m[i], ((1, 1), (1, 1), (0, 0)), mode='wrap'); o = o+w[..., None]*cv2.remap(p, ((u % 1)*n+.5).astype(np.float32), ((v % 1)*n+.5).astype(np.float32), cv2.INTER_LINEAR)
        r[k] = o
    b = r['BC']; h = b[..., 3]; return b[..., 2::-1]**2.2, h, r['N'][..., 2::-1]*2-1, r['ORM'][..., 2::-1]
def main():
    os.makedirs(S.RP, exist_ok=True); T = {k: thap(bo(k)) for k in ('Village/T_LangDaLat', 'Village/T_LangBunTro', 'Island/T_Moss', 'Island/T_GroundGrass')}; ra = S.dung(lambda P: np.zeros(len(P))); W = 1601; G = np.zeros((W, W, 4), np.float32); G[..., 2] = 1
    for P, Q, C, z in ra.values(): i = np.round(P/S.O).astype(int)+800; G[i[:, 1], i[:, 0]] = C
    def mau(x, y, px, nhin):
        """x, y mét; px: mét trên một điểm ảnh."""
        f = lambda s: np.log2(np.maximum(px*s*2048, 1e-3)); VC = cv2.remap(G, (x/S.O+800).astype(np.float32), (y/S.O+800).astype(np.float32), cv2.INTER_LINEAR); u, v = y/2, x/2; CD, HD, ND, OD = lay(T['Village/T_LangDaLat'], u, v, f(.5)); CB, HB, NB, OB = lay(T['Village/T_LangBunTro'], u, v, f(.5)); CM, HM, NM, OM = lay(T['Island/T_Moss'], u*.7, v*.7, f(.35)); CG, HG, NG, OG = lay(T['Island/T_GroundGrass'], u*.625, v*.625, f(.31)); e = lambda a: a[..., None]
        n2 = S.nhieu(x, y, 4.2, 91)*.6+S.nhieu(x, y, 2.1, 92)*.4-.5; w = VC[..., 1]+.25*n2; k = ss(.34, .66, w+(HB-HD)*.9*np.clip(4*w*(1-w), 0, 1)); h = HD*(1-k)+HB*k; m = ss(.36, .64, VC[..., 0]+(.5*(HM-h)+.5*n2)*np.clip(VC[..., 0]*5, 0, 1)); am = .6*np.clip(.55+1.2*(1-VC[..., 2])+.6*n2, 0, 1); vu = .6*ss(.62, .80, (1-VC[..., 2])*1.5+.5*n2+.75*(.55-h))*(1-m)
        c = (CD*(1-e(k))+CB*e(k))*(1+.3*e(n2))*e(.7+.3*VC[..., 2]); c = (c*(1-.9*e(m))+CM*.9*e(m))*e((1-.38*am)*(1-.3*vu)); N = (ND*(1-e(k))+NB*e(k))*(1-.8*e(m))+NM*.8*e(m); N = N*(1-.92*e(vu))+np.array([0, 0, 1.])*.92*e(vu); r = (OD[..., 1]*(1-k)+OB[..., 1]*k)*(1-.38*am)*(1-m)+.93*m; r = r*(1-vu)+.08*vu; A = VC[..., 3]; q = ss(.46, .54, A+.9*(h-.5)*np.clip(4*A*(1-A), 0, 1)) if nhin is not None else ss(.4, .6, A+.9*(h-.5)*np.clip(4*A*(1-A), 0, 1))
        c = CG*(1-e(q))+c*e(q); N = NG*(1-e(q))+N*e(q); r = OG[..., 1]*(1-q)+r*q; N = N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-4); N = np.dstack([-N[..., 1], N[..., 0], N[..., 2]])         # u = đông, v = bắc; DirectX nên bắc = -G
        Ld = np.array([-.45, .35, .62]); Ld = Ld/np.linalg.norm(Ld); dif = np.clip(N@Ld, 0, 1)*1.5+.95*(.6+.4*N[..., 2]); o = c*e(dif)
        if nhin is not None: R = nhin-2*e((nhin*N).sum(-1))*N; fr = .04+.96*(1-np.clip(-(nhin*N).sum(-1), 0, 1))**5*(1-r)**1.5; o = o+e(fr*(1-r)**2*1.6*ss(-.05, .3, R[..., 2]))*np.array([.62, .66, .72])
        return o
    den = lambda a: (np.clip(a*1.5/(1+.5*a), 0, 1)**(1/2.2)*255+.5).astype(np.uint8)[..., ::-1].copy()
    # mặt bằng: bắc lên trên, đông sang phải
    b = .11; Y, X = np.meshgrid(np.arange(-5, 112, b), np.arange(100, -82, -b)); i = den(mau(X, Y, b, None)); nx = lambda p: (int((p[1]+5)/b), int((100-p[0])/b))
    for n in L.NHA: q = L.nha(n[0]); k = [nx(q['tam']+q['t']*a*q['w']/2+q['f']*c*q['d']/2) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; cv2.polylines(i, [np.array(k)], True, (60, 200, 255), 2, 16); cv2.putText(i, n[0], (nx(q['tam'])[0]-25, nx(q['tam'])[1]+4), 0, .42, (255, 255, 255), 1, 16)
    for p in json.load(open(S.MT+'/bo-tri/de-xuat/placements_grass.json', encoding='utf-8')):
        if p['group'].startswith('lang_'): cv2.circle(i, nx((p['x']/100, p['y']/100)), 1, (90, 220, 120), -1)
    cv2.imwrite(S.RP+'/mat_bang.jpg', i, [1, 92])
    if 'goc' not in sys.argv: return
    for ten, mat, toi in (('pho_cho', (-57, 55.5), (-42, 69)), ('pho_dong', (2, 80), (24, 76)), ('ben', (-52.5, 93), (-45, 121)), ('hoi', (66, 5), (80, 20))):
        w, hh = 1280, 640; e = np.array([*mat, float(L.cao(*mat))+1.7]); t = np.array([*toi, float(L.cao(*toi))+.2]); d = t-e; d /= np.linalg.norm(d); ph = np.cross([0, 0, 1.], d)*1.; ph /= np.linalg.norm(ph); up = np.cross(d, ph); xx, yy = np.meshgrid((np.arange(w)+.5-w/2)/(w/2)*np.tan(np.radians(37.5)), (hh/2-np.arange(hh)-.5)/(w/2)*np.tan(np.radians(37.5))); D = d+xx[..., None]*ph+yy[..., None]*up; D /= np.linalg.norm(D, axis=-1, keepdims=True); s = np.zeros((hh, w)); trung = np.zeros((hh, w), bool)
        for buoc in np.r_[np.arange(.5, 40, .25), np.arange(40, 130, 1.)]:
            p = e+D*buoc; duoi = (p[..., 2] < L.cao(np.clip(p[..., 0], -290, 290), np.clip(p[..., 1], -290, 290))) & ~trung; s[duoi] = buoc; trung |= duoi
        lo, hi = np.maximum(s-1, .1), s
        for _ in range(12): g = (lo+hi)/2; p = e+D*g[..., None]; q = p[..., 2] < L.cao(np.clip(p[..., 0], -290, 290), np.clip(p[..., 1], -290, 290)); hi = np.where(q, g, hi); lo = np.where(q, lo, g)
        p = e+D*hi[..., None]; o = mau(p[..., 0], p[..., 1], np.maximum(hi, .5)*np.tan(np.radians(37.5))/(w/2)*1.6, D); sg = np.array([.42, .45, .49]); a = np.exp(-hi/70)[..., None]; o = np.where(trung[..., None], o*a+sg*(1-a)*.8, sg*.8); cv2.imwrite('%s/numpy_%s.jpg' % (S.RP, ten), den(o), [1, 92]); print(ten, flush=True)
if __name__ == '__main__': main()
