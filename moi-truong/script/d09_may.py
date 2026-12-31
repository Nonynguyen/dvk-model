# -*- coding: utf-8 -*-
"""D09: máy công thành, ngựa chết, thang. blender -b --factory-startup --python-exit-code 1 -P d09_may.py [-- tên...] -> fbx/LauDaiDo/SM_LauDai_*.fbx
Gốc ở mặt đất giữa vật, hướng bắn về +v."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from d00_lib import *
R = np.random.default_rng(1013); G, V_, S_, D_ = 'LangGoDam', 'LangVanGo', 'LangSat', 'LdBao'; go = lambda c=.05, r=.15: (r, c, 1, float(R.uniform()))
def banh(m, c, r=.45, truc=(1, 0, 0), c_=.1, nan=8):
    """bánh xe nan gỗ, trục theo truc"""
    c, w = np.array(c, float), np.array(truc, float); w /= np.linalg.norm(w); a = np.cross(w, (0, 0, 1.)); a = a/np.linalg.norm(a) if np.linalg.norm(a) > .1 else np.array([0, 1., 0]); b = np.cross(w, a); m.xoay(c-w*.05, [(r-.08, 0), (r, 0), (r, .10), (r-.08, .10), (r-.08, 0)], G, 22, truc=w, mau=go(c_)); m.xoay(c-w*.055, [(r+.002, .01), (r+.012, .01), (r+.012, .10), (r+.002, .10)], S_, 22, truc=w, mau=(0, .4, 1, .5)); m.xoay(c-w*.14, [(.001, 0), (.07, .0), (.09, .08), (.09, .2), (.07, .28), (.001, .28)], G, 12, truc=w, mau=go(c_)); [m.thanh(c+(a*math.cos(t)+b*math.sin(t))*.07, c+(a*math.cos(t)+b*math.sin(t))*(r-.06), .045, .05, G, b=.008, mau=go(c_)) for t in np.linspace(0, 2*math.pi, nan+1)[:-1]]
def day(m, p, q, r=.014, vong=.0, n=7): p, q = np.array(p, float), np.array(q, float); m.ong([p+(q-p)*t-[0, 0, vong*4*t*(1-t)] for t in np.linspace(0, 1, n)], r, D_, 6)
T = lambda m, p, q, w=.2, d=.22, c=.05: m.thanh(p, q, w, d, G, b=.02, mau=go(c))
def may_da(m, gay=False):
    """máy bắn đá kéo tay (thế kỷ 11): khung chữ A, cần dài, dây kéo, túi da"""
    for s in (-1, 1):
        T(m, (s*1.0, -1.9, .14), (s*1.0, 1.9, .14), .24, .26); T(m, (s*1.0, -1.5, .2), (s*.62, 0, 3.6)); T(m, (s*1.0, 1.5, .2), (s*.62, 0, 3.6)); T(m, (s*.93, -.85, 1.45), (s*.93, .85, 1.45), .13, .15); T(m, (s*1.0, 0, .2), (s*1.75, 0, .14), .2, .2); T(m, (s*1.7, 0, .16), (s*.72, 0, 2.6), .14, .15); m.xoay((s*.72, 0, 3.5), [(.001, -.05), (.15, -.05), (.15, .05), (.001, .05)], S_, 14, truc=(1, 0, 0), mau=(0, .4, 1, .5))
    [T(m, (-1.2, y, .32), (1.2, y, .32), .2, .2) for y in (-1.6, 0, 1.6)]; m.ong([(-.85, 0, 3.52), (.85, 0, 3.52)], .085, G, 12, mau=go()); a = -.62 if not gay else -.95
    u = np.array([0, math.cos(a), math.sin(a)]); p, q, k = np.array([0, 0, 3.55])-u*4.4, np.array([0, 0, 3.55])+u*0, np.array([0, 0, 3.55])+u*1.5; u = -u
    A, B = np.array([0, 0, 3.6]), np.array([0, 0, 3.6]); dau, duoi = A+np.array([0, -math.cos(.66), -math.sin(.66)])*4.6, A+np.array([0, math.cos(.66), math.sin(.66)])*1.45
    if gay: g = A+(dau-A)*.45; m.ong([duoi, A, g, g+(dau-A)*.03+[.04, 0, .06]], [.12, .11, .095, .03], G, 10, mau=go(.1)); m.ong([(.5, -4.6, .1), (.25, -2.4, .12), (.1, -1.9, .3)], [.05, .085, .03], G, 10, mau=go(.1))
    else:
        m.ong([duoi, A, dau], [.12, .11, .055], G, 10, mau=go()); [m.xoay(A+(dau-A)*t, [(.12-.055*t, -.05), (.12-.055*t, .05)], D_, 10, truc=dau-A) for t in (.1, .3, .5, .7)]; day(m, dau, (.1, -4.1, .12), .012, .1); day(m, dau, (-.12, -4.0, .12), .012, .1); m.mat(lambda i, j: (.28*(i-.5), -4.1+.34*(j-.5), .06+.25*((i-.5)**2+(j-.5)**2)), 6, 6, 'LdDaThuoc', hai=True); m.xoay((0, -4.08, .27), [(.001, -.17), (.1, -.13), (.17, 0), (.1, .13), (.001, .17)], 'Rock', 12, eo=lambda t, z: .06*math.sin(3*t+z*9))
    T(m, duoi+[-.7, 0, 0], duoi+[.7, 0, 0], .12, .14); [day(m, duoi+[x, 0, 0], (x*1.7+R.normal(0, .1), 1.4+R.uniform(.4, 1.5), .03), .012, .15) for x in (-.6, -.36, -.12, .12, .36, .6)]
    [m.xoay((R.uniform(-1.6, 1.6), -2.7-R.uniform(0, 1.), .15), [(.001, -.17), (.1, -.13), (.17, 0), (.1, .13), (.001, .17)], 'Rock', 12, eo=lambda t, z, k=i: .07*math.sin(3*t+z*9+k)) for i in range(7)]
    m.ucx += [hop8(-1.15, 1.15, -1.95, 1.95, 0, .45), np.array([(s, y, z) for s in (-.8, .8) for y, z in ((-1.4, .4), (1.4, .4), (-.15, 3.7), (.15, 3.7))])]
def no_lon(m):
    """nỏ lớn trên bệ hai bánh"""
    T(m, (0, -1.7, .95), (0, 1.5, 1.25), .22, .24); T(m, (0, .55, 1.1), (-.55, .2, .1), .14, .16); T(m, (0, .55, 1.1), (.55, .2, .1), .14, .16); T(m, (0, -.9, 1.), (0, -2., .08), .14, .16); T(m, (-.75, .15, .45), (.75, .15, .45), .13, .13); [banh(m, (s*.82, .15, .46), .46) for s in (-1, 1)]; T(m, (0, .15, .45), (0, .3, 1.1), .16, .16)
    c = np.array([0, 1.35, 1.36]); P = [c+[1.35*math.sin(t), -.55*(1-math.cos(t*1.0))*1.6, 0] for t in np.linspace(-1.35, 1.35, 15)]; m.ong(P, [.03+.045*math.cos(t) for t in np.linspace(-1.35, 1.35, 15)], G, 9, mau=go()); k = np.array([0, -.55, 1.17]); day(m, P[0], k, .012); day(m, P[-1], k, .012); [m.vat(hop8(s*.1-.02, s*.1+.02, -1.5, 1.4, 1.17, 1.3) if False else np.array([(s*.075+a, y, .16+1.095+(y+.1)*.094+b) for a in (-.02, .02) for y in (-1.4, 1.35) for b in (-.03, .03)]), G, b=.006, mau=go()) for s in (-1, 1)]
    m.ong([(0, -.5, 1.24), (0, 1.75, 1.46)], .022, G, 8, mau=go()); m.ong([(0, 1.7, 1.455), (0, 1.8, 1.465), (0, 2.0, 1.485)], [.024, .045, .002], S_, 8, det=.4); m.ong([(-.35, -1.35, 1.0), (.35, -1.35, 1.0)], .05, G, 10, mau=go()); [m.thanh((s*.33, -1.35-.22, 1.0-.22), (s*.33, -1.35+.22, 1.22), .035, .035, G, b=.005, mau=go()) for s in (-1, 1)]; m.ucx += [hop8(-.95, .95, -.35, .65, 0, .95), dai8((0, -1.9, 1.05), (0, 1.6, 1.42), .4, .5)]
def xe_huc(m):
    """xe húc: khung mái da, khúc gỗ đầu bịt sắt treo dây"""
    for s in (-1, 1):
        T(m, (s*.95, -2.3, .62), (s*.95, 2.3, .62), .18, .22, .15); [banh(m, (s*1.12, y, .45), .45, c_=.2) for y in (-1.6, 1.6)]
        for y in (-2.1, -.7, .7, 2.1): T(m, (s*.95, y, .6), (s*.95, y, 2.0), .14, .14, .2); T(m, (s*1.12, y, 1.92), (0, y, 2.75), .13, .15, .3)
        T(m, (s*.98, -2.3, 2.0), (s*.98, 2.3, 2.0), .14, .16, .2); L_ = [(s*(1.2-1.2*k/6), 1.86+.94*k/6) for k in range(7)]
        for k in range(6):
            for j in range(5):
                y0, y1 = -2.4+j*.96, -1.44+j*.96
                if R.random() < .23: continue
                (x0, z0), (x1, z1) = L_[k], L_[k+1]; m.vat(np.array([(x, y, z+d) for x, z in ((x0, z0), (x1, z1)) for y in (y0+.01, y1-.01) for d in (.07, .10)]), V_, b=.005, mau=go(float(R.uniform(.2, .9))))
        m.mat(lambda i, j, s=s: (s*(1.26-1.2*i), -.9+2.6*j+.05*math.sin(i*9), 1.98+.94*i+.03*math.sin(j*11+i*5)), 8, 12, 'LdDaThuoc', hai=True, mau=(0, .4, 1, .5), thung=lambda i, j: math.hypot(i-.6, j-.7) < .22+.05*math.sin(9*j))
    [T(m, (-1.05, y, .62), (1.05, y, .62), .16, .16, .15) for y in (-2.1, 0, 2.1)]; T(m, (0, -2.4, 2.72), (0, 2.4, 2.72), .15, .17, .3); m.ong([(0, -2.6, 1.15), (0, 3.0, 1.15)], .21, G, 14, mau=go(.1)); m.xoay((0, 2.85, 1.15), [(.215, 0), (.24, .02), (.24, .30), (.2, .42), (.10, .58), (.001, .62)], S_, 14, truc=(0, 1, 0), mau=(0, .35, 1, .5)); [m.xoay((0, y, 1.15), [(.215, -.05), (.225, -.05), (.225, .05), (.215, .05)], S_, 14, truc=(0, 1, 0)) for y in (-1.9, -.6, .7, 2.)]; [day(m, (s*.2, y, 1.15), (s*.12, y, 2.68), .018) for s in (-1, 1) for y in (-1.5, 1.5)]; m.ucx += [hop8(-1.25, 1.25, -2.4, 2.4, 0, 2.0), np.array([(x, y, z) for y in (-2.4, 2.4) for x, z in ((-1.2, 1.9), (1.2, 1.9), (0, 2.85), (0, 2.0))]), hop8(-.24, .24, 2.4, 3.45, .9, 1.4)]
def xe_chay(m):
    """xe kéo cháy, một bánh gãy, nghiêng"""
    q = lambda x, y, z: (x, y, .42+z+.24*x-.06*y); P = lambda x0, x1, y0, y1, z0, z1: np.array([q(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    [m.vat(P(-.62+i*.21, -.62+i*.21+.2, -1.3+R.uniform(0, .35), 1.3-R.uniform(0, .5)*(i > 3), 0, .04), V_, b=.005, mau=go(.95)) for i in range(6)]; [m.vat(P(s*.62-.05, s*.62+.05, -1.4, 1.35, -.14, .0), G, b=.012, mau=go(.9)) for s in (-1, 1)]
    for s in (-1, 1): [m.vat(P(s*.66-.02, s*.66+.02, -1.3, 1.2-R.uniform(0, .9), .08+i*.2, .25+i*.2), V_, b=.005, mau=go(1)) for i in range(2)]; [m.thanh(q(s*.66, y, 0), q(s*.7, y, .55-R.uniform(0, .25)), .06, .06, G, b=.01, mau=go(1)) for y in (-1.2, 0, 1.2)]
    banh(m, (.80, -.2, .50), .5, (1, 0, .24), .8); m.vat(P(-.9, .9, -.26, -.14, -.22, -.10), G, b=.012, mau=go(.9)); banh(m, (-1.5, .7, .07), .5, (.06, 0, 1), .7, 6); [m.thanh(q(s*.45, 1.3, -.06), (s*.5+R.normal(0, .1), 3.1, .07), .08, .08, G, b=.012, mau=go(.6)) for s in (-1, 1)]; [m.vat(hop8(*(lambda x, y, a: (x-a, x+a, y-a*.6, y+a*.6))(R.uniform(-.9, .9), R.uniform(-1.4, 1.3), R.uniform(.05, .16)), 0, R.uniform(.03, .09)), G, b=.01, mau=go(1)) for _ in range(16)]; m.ucx.append(P(-.68, .68, -1.4, 1.3, -.3, .35))
def thang_(m, dai=6.4): [m.ong([(s*.24, -dai/2, .05), (s*.22, dai/2, .05)], .036, G, 8, mau=go()) for s in (-1, 1)]; [m.ong([(-.3, y, .055+.01*math.sin(i*5)), (.3, y, .055)], .02, G, 7, mau=go()) for i, y in enumerate(np.arange(-dai/2+.3, dai/2-.2, .36)) if i not in (5, 11)]
def thang_gay(m): thang_(m, 3.2); [m.ong([(s*.24, 1.6, .05), (s*.25+.02, 1.85, .09)], [.036, .006], G, 7, mau=go()) for s in (-1, 1)]
def khien_da(m):
    """tấm chắn tên di động: ván dựng trên hai bánh, cắm tên"""
    n = np.array([0, -.42, 1.]); n /= np.linalg.norm(n); [m.vat(np.array([(x+a, .35+z*-.42*.42+d, z) for a in (0, .24) for z in (.12, 1.95-R.uniform(0, .14)) for d in (0, .05)]), V_, b=.008, mau=go(.25)) for x in np.arange(-.98, .9, .25)]; [T(m, (-1., .32-.176*z, z), (1., .32-.176*z, z), .07, .12, .2) for z in (.45, 1.5)]; [T(m, (s*.8, .2, 1.45), (s*.8, -1.05, .1), .09, .1, .2) or banh(m, (s*1.12, .1, .3), .3) for s in (-1, 1)]; T(m, (-1.1, .1, .3), (1.1, .1, .3), .08, .08)
    for _ in range(9): p = np.array([R.uniform(-.8, .8), 0, R.uniform(.5, 1.8)]); p[1] = .4-.176*p[2]; d = np.array([R.normal(0, .15), 1., R.uniform(.15, .5)]); m.ong([p-d*.02, p+d*.6], .0045, G, 5, mau=go()); [m.mat(lambda i, j, a=a, p=p, d=d: p+d*(.48+.11*j)+np.array([math.cos(a), 0, math.sin(a)])*.022*i, 1, 1, 'LdVai', hai=False) for a in (.5, 2.6, 4.7)]
    m.ucx.append(np.array([(x, y, z) for x in (-1.05, 1.05) for y, z in ((.38, .05), (.0, 1.95), (-1.05, .05), (.45, .05))]))
def ngua(m, seed=0):
    """ngựa chết nằm nghiêng: lưới, UV và texture chung từ d14_goc.py (bộ Ngua); seed 0, 1 là hai dáng"""
    Z = np.load(DVK+'/models/moi-truong/nguon/LauDai/LdHero_Ngua.npz'); r = np.random.default_rng(seed); ch = 'AB'[seed]; than = next(Z['V%d' % i] for i, t in enumerate(Z['ten']) if str(t) == ch+'_than'); vet = than[np.argmin(np.linalg.norm(than-np.array([[.30, .28, .56], [.42, .62, .52]][seed]), axis=1))]
    for i, (t, sl) in enumerate(zip(Z['ten'], Z['slot'])):
        if str(t)[0] != ch: continue
        V, sl = Z['V%d' % i], str(sl); C = np.tile((0, 0, 1, .5), (len(V), 1)).astype(float); d = V-vet; chay = np.linalg.norm(d*[1, 1.5, .55], axis=1)*(d[:, 2] < 0)+np.linalg.norm(d, axis=1)*(d[:, 2] >= 0); C[:, 0] = np.clip(1.2-chay/.15, 0, .95); C[:, 3] = .35+.3*seed
        if t[2:] in ('bom', 'duoi'): k = 21 if t[2:] == 'duoi' else 18; C[:, 3] = np.repeat(r.random(len(V)//k+1), k)[:len(V)]
        m.them(V, Z['T%d' % i], Z['U%d' % i], sl.replace('_Vai', '_'+('Nau', 'Do')[seed]), C)
    m.goc_sac = 180; m.ucx.append(hop8(-.45, .7, -1.2, .9, 0, .5))
VE = dict(MayDa=may_da, MayDaGay=lambda m: may_da(m, True), NoLon=no_lon, XeHuc=xe_huc, XeChay=xe_chay, Thang=thang_, ThangGay=thang_gay, KhienDa=khien_da, NguaA=lambda m: ngua(m, 0), NguaB=lambda m: ngua(m, 1))
if __name__ == '__main__':
    import d00_lib; d00_lib.FBX = os.environ.get('DVK_FBX', d00_lib.FBX)      # DVK_FBX: xuất thử ra chỗ khác
    chon = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for n, f in VE.items():
        if chon and n not in chon: continue
        m = Luoi('SM_LauDai_'+n); f(m); q = xuat(m, 'LauDaiDo'); print('MAY', n, q['tam_giac'], q['ucx'], q['hop'], flush=True)
