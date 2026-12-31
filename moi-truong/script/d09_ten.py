# -*- coding: utf-8 -*-
"""D09: cụm tên cắm đất, cờ gãy, mũi thuyền rồng gãy. blender -b --factory-startup --python-exit-code 1 -P d09_ten.py [-- ra=<thư mục fbx khác>] [tên...]
Tên bay theo +v (UE +X): đuôi nghiêng về -v. TenCam_A,B 10 mũi bán kính 0,9 m; TenCam_C,D 20 mũi bán kính 1,4 m."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, d00_lib
from d00_lib import *
R = np.random.default_rng(1017); G = 'LangGoDam'; go = lambda c=.05: (.1, c, 1, float(R.uniform()))
def ten_cam(n, r0):
    def f(m):
        da = []
        while len(da) < n:
            a, r = R.uniform(0, 2*math.pi), r0*math.sqrt(R.random()); p = np.array([r*math.cos(a), r*math.sin(a), 0.])
            if any(np.linalg.norm(p-q) < .16 for q in da): continue
            da.append(p); g, h = R.normal(0, .22), R.uniform(.62, 1.15) if R.random() < .85 else R.uniform(.25, .4); d = np.array([math.sin(g)*math.cos(h), -math.cos(g)*math.cos(h), math.sin(h)])      # d: từ đất lên đuôi
            L_ = .74; sau = R.uniform(.10, .2); gay = R.random() < .15; a0, a1 = p-d*sau, p+d*(L_-sau)*(R.uniform(.4, .7) if gay else 1.); m.ong([a0, a1], .0052, G, 5, mau=go())
            if gay: continue
            n1 = np.cross(d, (0, 0, 1.)); n1 /= np.linalg.norm(n1); n2 = np.cross(d, n1)
            for t in (.5, 2.6, 4.7): c = n1*math.cos(t)+n2*math.sin(t); m.mat(lambda i, j, c=c, d=d, a1=a1: a1-d*(.015+.13*j)+c*(.004+.024*i*(1-.55*j)), 1, 1, 'LdVai', hai=True, mau=(0, .1, 1, float(R.uniform())))
    return f
def co_gay(vai, s):
    """cờ gãy: cán cắm nghiêng còn nửa dưới, nửa trên rơi nằm đất kéo theo vải rách"""
    def f(m):
        g = np.array([0, 0, -.25]); d = np.array([.16*s, -.22, 1.]); d /= np.linalg.norm(d); k = g+d*1.75; m.ong([g, g+d*.9, k], .024, G, 8, mau=go()); [m.ong([k-d*.02+[.01*math.cos(a), .01*math.sin(a), 0], k+d*R.uniform(.06, .17)+[.015*math.cos(a), .015*math.sin(a), 0]], [.009, .002], G, 5, mau=go()) for a in (0, 2, 4)]
        b0, b1 = np.array([.35*s, .25, .035]), np.array([1.05*s, 1.95, .035]); m.ong([b0, (b0+b1)/2+[0, 0, .004], b1], [.022, .02, .017], G, 8, mau=go()); m.ong([b1, b1+(b1-b0)*.07], [.03, .004], 'LangSat', 8, det=.4)
        t = (b1-b0)/np.linalg.norm(b1-b0); n = np.array([t[1], -t[0], 0])*(s if s else 1)
        def vai_(i, j): p = b0+(b1-b0)*(.22+.72*j)+n*(1.25*i*(1-.12*math.sin(7*j))); return (p[0], p[1], .03+.05*abs(math.sin(5.3*i+2.1*j))*i+.035*abs(math.sin(9*j+3*i))*(1-.3*i))
        m.mat(vai_, 22, 16, vai, hai=True, mau=lambda i, j: (max(0, .7-3*math.hypot(i-.6, j-.4)), .15+.6*max(0, i-.75)*2, 1, .5), thung=lambda i, j: i > .78+.16*math.sin(17*j)+.06*math.sin(41*j) or math.hypot(i-.45, (j-.65)*1.3) < .10 or (abs(j-.3-.1*i) < .035 and i > .4))
        m.mat(lambda i, j: k-d*(.08+.34*j)+np.array([.30*i*s, .03*math.sin(6*i), -.10*i-.02*math.sin(9*i+j*4)]), 7, 5, vai, hai=True, thung=lambda i, j: i > .55+.4*math.sin(9*j+1))
    return f
def mui_thuyen(m):
    """mũi thuyền rồng gãy rời: sống mũi cong, đầu rồng tự vẽ, vài tấm ván sườn còn dính"""
    P = np.array([(0, -2.2, .10), (0, -1.3, .16), (0, -.4, .42), (0, .35, .95), (0, .78, 1.65), (0, .88, 2.3), (0, .98, 2.72), (0, 1.22, 2.96), (0, 1.5, 2.95)]); m.ong(P, [.15, .15, .145, .135, .12, .11, .12, .15, .11], G, 12, mau=go(.15), det=.75)
    m.ong([(0, 1.36, 2.98), (0, 1.66, 2.98), (0, 1.9, 2.88), (0, 1.95, 2.95)], [.13, .095, .065, .02], G, 10, mau=go()); m.ong([(0, 1.36, 2.86), (0, 1.62, 2.74), (0, 1.8, 2.66)], [.08, .055, .015], G, 9, mau=go())
    for s in (-1, 1):
        m.ong([(s*.10, 1.3, 3.05), (s*.14, 1.12, 3.2), (s*.13, .95, 3.26)], [.04, .03, .004], G, 7, mau=go()); m.xoay((s*.11, 1.47, 3.02), [(.001, -.02), (.03, -.01), (.03, .01), (.001, .02)], 'LdVang', 10, truc=(1, 0, 0)); [m.ong([(s*.045, y, 2.90-.24*(y-1.6)), (s*.045, y+.01, 2.82-.24*(y-1.6))], [.012, .001], 'LdVai', 5) for y in (1.62, 1.7, 1.78)]
        for i in range(5):
            y1, l = -1.75+i*.42, R.uniform(.9, 2.0); a, b = np.array([s*.10, y1+.75, .24+i*.20]), np.array([s*(.45+.16*i), y1+.6-l, .10+i*.13]); q = np.array([0, .05, .2]); m.vat(np.array([p+q*z+np.array([s*.03*w, 0, 0]) for p in (a, b) for z in (0, 1) for w in (0, 1)]), 'LangVanGo', b=.006, mau=go(float(R.uniform(.1, .5)))); [m.xoay(a+(b-a)*t+[s*.035, .02, .1], [(.001, -.008), (.016, -.004), (.001, .008)], 'LangSat', 7, truc=(1, 0, 0)) for t in (.15, .5, .85)]
    for i in range(7): p = np.array([R.uniform(-1.3, 1.3), R.uniform(-2.8, -1.4), .02]); a = R.uniform(0, 3.1); d = np.array([math.cos(a), math.sin(a), 0])*R.uniform(.2, .6); m.thanh(p-d, p+d, .15, .03, 'LangVanGo', b=.005, mau=go(.4))
    m.ucx += [hop8(-.3, .3, -2.2, .1, 0, .6), np.array([(x, y, z) for x in (-.15, .15) for y, z in ((-.3, .1), (.3, .4), (.75, 2.9), (1.1, 2.7), (.2, 1.))])]
VE = dict(TenCam_A=ten_cam(10, .9), TenCam_B=ten_cam(10, .9), TenCam_C=ten_cam(20, 1.4), TenCam_D=ten_cam(20, 1.4), CoGay_A=co_gay('LdVaiDo', 1), CoGay_B=co_gay('LdVaiXanh', -1), MuiThuyen=mui_thuyen)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for q in a:
        if q.startswith('ra='): d00_lib.FBX = q[3:].rstrip('/')+'/'
    chon = [q for q in a if '=' not in q]
    for n, f in VE.items():
        if chon and n not in chon: continue
        m = Luoi('SM_LauDai_'+n); f(m); q = xuat(m, 'LauDaiDo'); print('TEN', n, q['tam_giac'], q['ucx'], q['slot'], q['hop'], flush=True)
