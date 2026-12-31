# -*- coding: utf-8 -*-
"""D05: đồ riêng của lâu đài (Anh, Viking, 1016-1042). blender -b --factory-startup --python-exit-code 1 -P d05_do.py [-- tên... ra=<thư mục>] -> fbx/LauDaiDo/SM_LauDai_*.fbx
Mặt trước quay về +v (+X trong Unreal), lưng ở v = 0, gốc ở sàn giữa bề ngang. Vòng nến treo: gốc ở sàn, xích chạm trần 4,5 m."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, d00_lib
from d00_lib import *
R = np.random.default_rng(1035); G, VAN, SAT, CH, VG, DAY = 'LangGoDam', 'LangVanGo', 'LangSat', 'LdGoCham', 'LdVang', 'LdBao'
TAM, TET, TRON = (.005, .005, .485, .495), (.525, 0, .725, 1), (.76, .02, .99, .5)
go = lambda c=.05, r=.1: (r*0, c, 1, float(R.uniform())); s_ = math.sin; c_ = math.cos; pi = math.pi
def H(m, u0, u1, v0, v1, y0, y1, vl=G, b=.01, uv=None, mau=None, **k): m.vat(hop8(u0, u1, v0, v1, y0, y1), vl, b=b, uv=TRON if vl == CH and uv is None else uv, mau=mau or go(), **k)
def T(m, p, q, w=.08, d=.08, vl=G, b=.008, uv=None, mau=None): m.thanh(p, q, w, d, vl, b=b, uv=uv, mau=mau or go())
def tron(m, c, prof, vl, n=16, mau=(0, .05, 1, .5), **k): m.xoay(c, prof, vl, n, mau=mau, **k)
def day(m, p, q, r=.008, vong=0., n=7, vl=DAY): p, q = np.array(p, float), np.array(q, float); m.ong([p+(q-p)*t-[0, 0, vong*4*t*(1-t)] for t in np.linspace(0, 1, n)], r, vl, 5)
def xich(m, p, q, r=.022):
    """xích sắt: mắt dẹt xoay so le"""
    p, q = np.array(p, float), np.array(q, float); L_ = np.linalg.norm(q-p); n = max(1, int(L_/(r*3))); w = (q-p)/L_; a = np.cross(w, (0, 0, 1.) if abs(w[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(w, a)
    for i in range(n): c = p+(q-p)*(i+.5)/n; e = a if i % 2 else b; m.ong([c+w*r*2*c_(t)+e*r*s_(t) for t in np.linspace(0, 2*pi, 9)], r*.28, SAT, 4)
def nem(m, c, dai, rong, day_, vl, mau=(.0, .1, 1, .5), n=10, xep=.02):
    """nệm, gối: khối phồng mép tròn"""
    u, v, y = c; f = lambda p, q: (abs(1-abs(2*p-1)**6)*abs(1-abs(2*q-1)**6))**.5
    for s in (1, -1): m.mat(lambda p, q: (u+rong*(p-.5), v+dai*(q-.5), y+day_/2+s*day_/2*f(p, q)+(xep*s_(p*11+q*7)*f(p, q) if s > 0 else 0)), n, n, vl, mau=mau, lat=s < 0)
def nen(m, c, h=.16, r=.02, chay=True): u, v, y = c; m.xoay((u, v, y), [(.001, h), (r*.7, h-.004), (r, h*.92), (r*1.02, .02), (r*1.5, .0)], 'LdVai', 10, mau=(0, 0, .95, .8)); chay and m.ong([(u, v, y+h), (u+.003, v, y+h+.014)], .0025, 'LdVaiDen', 4)
def chan_nen(m, c, truc=(0, 0, 1), h=.42, vl=VG): m.xoay(c, [(.001, 0), (.11, .0), (.105, .02), (.045, .045), (.022, .07), (.02, .16), (.04, .19), (.02, .22), (.019, h-.08), (.055, h-.03), (.06, h), (.03, h-.005), (.001, h-.01)], vl, 16, truc=truc, mau=(0, .1, 1, .5))
def xu(m, P, r=.0125, vl=VG):
    """đồng tiền: đĩa 7 cạnh, một lưới; P: [(vị trí, pháp tuyến)]"""
    V, F, U = [], [], []; k = 7
    for c, n in P:
        n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross(n, (1., .2, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); o = len(V); c = np.array(c, float)
        for z in (0, .0022): V += [c+n*z+r*(a*c_(t)+b*s_(t)) for t in np.linspace(0, 2*pi, k+1)[:-1]]
        F += [(o+k, o+k+i, o+k+i+1) for i in range(1, k-1)]+[x for i in range(k) for x in ((o+i, o+(i+1) % k, o+k+(i+1) % k), (o+i, o+k+(i+1) % k, o+k+i))]
    V, F = np.array(V), np.array(F); m.them(V, F, (V[:, :2]*3)[F], vl, (0, .1, 1, .6))
def rai_xu(m, n, f, r0=.0, nghieng=.35): xu(m, [(p, (R.normal(0, nghieng), R.normal(0, nghieng), 1)) for p in (f() for _ in range(n))])
def dau_thu(m, p, s=1., huong=1):
    """đầu thú chạm trên trụ (kiểu trụ giường Bắc Âu, hình tự vẽ): cổ cong, mõm, tai"""
    p = np.array(p, float); P = [p, p+[0, .01*s, .10*s], p+[0, .05*s*huong, .19*s], p+[0, .12*s*huong, .235*s], p+[0, .20*s*huong, .215*s], p+[0, .245*s*huong, .185*s]]; m.ong(P, [.042*s, .040*s, .046*s, .050*s, .034*s, .018*s], CH, 10, uv=TRON, mau=go(.1)); [m.ong([p+[e*.03*s, .08*s*huong, .265*s], p+[e*.045*s, .05*s*huong, .33*s]], [.018*s, .003*s], CH, 6, uv=TRON, mau=go(.1)) for e in (-1, 1)]; [tron(m, p+[e*.042*s, .135*s*huong, .25*s], [(.001, .010*s), (.010*s, .004*s), (.010*s, -.004*s)], VG, 8, truc=(e, 0, .3)) for e in (-1, 1)]
def rem(m, p, q, y1, y0, vl, rach=.0, k=9, bien=0.):
    """rèm xếp nếp giữa hai cột, mép dưới rách"""
    p, q = np.array(p, float), np.array(q, float); L_ = np.linalg.norm(q-p); w = (q-p)/L_; n = np.array([-w[1], w[0]]); a = R.uniform(0, 6, 4)
    mep = lambda t: 1-rach*(.55+.45*s_(t*9+a[0])*s_(t*4+a[1]))
    f = lambda t, h: (*(p+w*L_*t+n*(.045*s_(t*k*2*pi+a[2])*(.4+.6*h)+.02*s_(h*5+a[3]))), y1-(y1-y0)*h)
    m.mat(f, max(12, int(k*7)), 26, vl, hai=False, thung=lambda t, h: h > mep(t)+.03*s_(t*70) or math.hypot((t-.6)*L_, (h-.45)*(y1-y0)) < .12*(rach > .1)*(1+.4*s_(9*math.atan2(h-.45, t-.6))), mau=lambda t, h: (0, float(np.clip((h-mep(t)+.25)*2*(rach > 0), 0, .7)), .75+.25*s_(t*k*2*pi+a[2]), .5))
# ------------------------------------------------------------ phòng ngủ
def giuong(m, rong, dai, cao_tru, vl_chan, thu=False):
    for u in (-rong/2, rong/2):
        for v, h in ((.07, cao_tru), (dai-.07, cao_tru if not thu else .62)):
            H(m, u-.055, u+.055, v-.055, v+.055, 0, h, CH, .012, TET)
            if thu: dau_thu(m, (u, v, h-.02), 1.15, 1 if v > 1 else -1)
        H(m, u-.03, u+.03, .1, dai-.1, .26, .50, CH, .01, TET)
    H(m, -rong/2, rong/2, .03, .09, .30, 1.15, CH, .012, None); [H(m, -rong/2+.08+i*(rong-.16)/3, -rong/2+.08+(i+1)*(rong-.16)/3-.02, .088, .108, .55, 1.10, CH, .008, TAM) for i in range(3)]; H(m, -rong/2, rong/2, dai-.09, dai-.03, .26, .72, CH, .012, None); H(m, -rong/2+.08, rong/2-.08, dai-.032, dai-.016, .32, .66, CH, .006, TET)
    [H(m, -rong/2+.03, rong/2-.03, v-.05, v+.05, .30, .34, VAN) for v in np.arange(.25, dai-.15, .28)]
    nem(m, (0, dai/2, .34), dai-.2, rong-.08, .20, 'LdVai', n=14); [nem(m, (s*rong*.24, .34, .52), .42, rong*.44, .14, 'LdVai', n=9) for s in (-1, 1)]
    w = R.uniform(0, 6, 3); f = lambda p, q: (lambda x: (x*(rong/2+.05), .75+q*(dai-.95), .575-.30*max(0, abs(x)-.93)/.07*.9*(1 if abs(x) > .93 else 0)+.022*s_(p*13+w[0])*s_(q*9+w[1])+.03*max(0, s_(q*5+p*3+w[2]))**3))(2*p-1)
    m.mat(f, 34, 26, vl_chan, mau=lambda p, q: (float(np.clip(.9-3.2*math.hypot(p-.6, q-.35), 0, 1)), 0, 1, .5)); m.ucx.append(hop8(-rong/2-.05, rong/2+.05, 0, dai, 0, .62)); m.ucx.append(hop8(-rong/2, rong/2, 0, .12, .6, 1.15))
def giuong_vua(m):
    b, d = 1.9, 2.25; giuong(m, b, d, 2.45, 'LdLong'); h = 2.45; [m.ucx.append(hop8(u-.06, u+.06, v-.06, v+.06, 0, h)) for u in (-b/2, b/2) for v in (.07, d-.07)]
    for v in (.07, d-.07): H(m, -b/2-.08, b/2+.08, v-.05, v+.05, h, h+.14, CH, .012, None)
    for u in (-b/2, b/2): H(m, u-.05, u+.05, 0, d, h, h+.14, CH, .012, TET); tron(m, (u, d-.07, h+.14), [(.05, 0), (.06, .03), (.03, .06), (.045, .10), (.03, .14), (.001, .16)], VG, 12)
    m.mat(lambda p, q: ((p-.5)*b, .06+q*(d-.12), h+.08-.16*s_(p*pi)*s_(q*pi)), 14, 14, 'LdVaiDo', thung=lambda p, q: math.hypot(p-.7, q-.65) < .17+.05*s_(7*math.atan2(q-.65, p-.7)))
    rem(m, (-b/2-.02, .12), (-b/2-.02, .95), h+.02, .12, 'LdVaiDo', .0, 7); rem(m, (b/2+.02, .12), (b/2+.02, 1.25), h+.02, .15, 'LdVaiDo', .38, 9); rem(m, (-b/2+.05, d-.02), (-b/2+.5, d-.02), h+.02, .1, 'LdVaiDo', .12, 4); rem(m, (.25, d-.02), (b/2-.06, d-.02), h+.02, .4, 'LdVaiDo', .55, 6)
def giuong_ba(m): giuong(m, 1.45, 2.1, 1.35, 'LdVaiXanh', True)
def noi_em(m):
    for v in (.12, .82): P = [(.40*s_(t), v, .43-.40*c_(t)) for t in np.linspace(-.75, .75, 9)]; [m.thanh(P[i], P[i+1], .035, .05, CH, b=.006, uv=TRON, mau=go()) for i in range(8)]
    for s in (-1, 1): m.vat(np.array([(s*(.20+.09*a+c*.022), v, .10+.34*a) for a in (0, 1) for v in (.06, .88) for c in (0, 1)]), CH, b=.006, uv=TET, mau=go())
    for v, h in ((.05, .62), (.87, .48)): m.vat(np.array([(s*(.20+.09*a*(h/.44)), v+c*.024, .10+a*(h-.10)) for s in (-1, 1) for a in (0, 1) for c in (0, 1)]), CH, b=.006, uv=TAM, mau=go())
    H(m, -.20, .20, .06, .88, .09, .115, VAN); nem(m, (0, .47, .115), .74, .40, .13, 'LdVai', n=9); nem(m, (0, .19, .22), .2, .3, .09, 'LdVai', n=7); m.mat(lambda p, q: ((p-.5)*.47, .36+q*.48, .30+.02*s_(p*9)*s_(q*8)-.10*abs(2*p-1)**6), 14, 12, 'LdVaiVang'); m.ucx.append(hop8(-.3, .3, .05, .9, 0, .5))
def ban_guong(m):
    """bàn nhỏ của hoàng hậu: lược, hộp ngà, gương đồng, chuỗi hạt"""
    [H(m, u-.03, u+.03, v-.03, v+.03, 0, .72, CH, .006, TET) for u in (-.45, .45) for v in (.05, .45)]; H(m, -.52, .52, 0, .50, .72, .755, CH, .008, None); H(m, -.45, .45, .06, .08, .58, .72, CH, .006, None); H(m, -.36, -.12, .16, .32, .756, .84, CH, .006, TAM); H(m, -.37, -.11, .15, .33, .84, .862, VG, .005)
    tron(m, (.22, .16, .80), [(.001, 0), (.10, 0), (.108, .006), (.10, .012), (.001, .012)], VG, 22, truc=(0, .35, .94)); m.ong([(.22, .27, .765), (.22, .40, .765)], .009, VG, 7); H(m, -.02, .09, .30, .35, .756, .764, 'LdBao', .002); [H(m, -.018+i*.009, -.0135+i*.009, .35, .385, .757, .762, 'LdBao', .0008) for i in range(12)]
    P = [(.34+.09*c_(t)*(1+.2*s_(3*t)), .34+.06*s_(t), .762) for t in np.linspace(0, 5.6, 26)]; [tron(m, p, [(.001, -.007), (.0065, -.003), (.0065, .003), (.001, .007)], (VG, 'LdVaiDo', 'LdVaiXanh')[i % 3], 6) for i, p in enumerate(P)]; m.ucx.append(hop8(-.52, .52, 0, .5, 0, .76))
# ------------------------------------------------------------ dệt, tắm, bếp
def khung_det(m):
    """khung cửi đứng căng bằng quả nặng đất nung, vải dệt dở"""
    b = .95; N = lambda y: .10+.20*y      # khung ngả lưng vào tường
    lung = lambda y: .46-.17*y
    for s in (-1, 1): T(m, (s*b, lung(0), 0), (s*b, lung(2.15), 2.15), .09, .08, CH, uv=TET); T(m, (s*b, lung(.95)-.02, .95), (s*b, lung(.95)+.24, .97), .05, .05); H(m, s*b-.05, s*b+.05, lung(0)-.12, lung(0)+.30, 0, .07)
    m.ong([(-b-.18, lung(2.08)+.03, 2.08), (b+.18, lung(2.08)+.03, 2.08)], .05, G, 12, mau=go()); m.ong([(-b-.05, lung(.95)+.17, 1.0), (b+.05, lung(.95)+.17, 1.0)], .021, G, 8, mau=go()); m.ong([(-b, lung(.45)+.03, .45), (b, lung(.45)+.03, .45)], .028, G, 8, mau=go())
    f = lambda y: lung(y)+.085; mau = lambda p, q: (0, .05, 1, .5); W = 1.5; muc = 1.22
    BANG = [('LdVaiDo', 2.05, 1.93), ('LdVaiVang', 1.93, 1.88), ('LdVaiXanh', 1.88, 1.70), ('LdVaiVang', 1.70, 1.65), ('LdVaiDo', 1.65, 1.45), ('LdVaiLuc', 1.45, 1.38), ('LdVaiDo', 1.38, muc)]
    for vl, a, c in BANG: m.mat(lambda p, q, a=a, c=c: (W*(p-.5), f(a+(c-a)*q)+.004*s_(p*40), a+(c-a)*q-(.03*s_(p*17)*(p > .5)*q if c == muc else 0)), 26, 3, vl)
    n = 64
    for i in range(n):
        u = W*(i/(n-1)-.5); tr = i % 2; k = u*.985
        if i in (41, 42, 43, 50): m.ong([(u, f(muc), muc), (u+.03, f(1.0)+.03, 1.0), (u+.05, f(.8)+.06, .78)], .0022, DAY, 3); continue
        m.ong([(u, f(muc), muc), (u, f(1.)+(.10 if tr else 0), 1.0), (k, f(.2)+(.13 if tr else -.02), .26)], .0022, DAY, 3)
    for h in (0, 1): [tron(m, (W*((i+.5)/11-.5), f(.2)+(.13 if h else -.02)-.018, .19), [(.018, 0), (.05, .0), (.055, .018), (.05, .036), (.018, .036), (.018, 0)], 'LangDa', 12, truc=(0, 1, 0), o=1.) for i in range(11)]
    m.ong([(.5, .85, .03), (.95, .80, .03)], .014, G, 7, mau=go()); [tron(m, p, [(.001, -.05), (.04, -.035), (.055, 0), (.04, .035), (.001, .05)], vl, 12) for p, vl in (((.80, .55, .05), 'LdVaiDo'), ((-.65, .62, .05), 'LdVaiXanh'), ((-.52, .70, .05), 'LdVaiVang'))]; m.ucx += [hop8(-1.05, 1.05, .1, .62, 0, 1.2), hop8(-1.05, 1.05, .08, .40, 1.2, 2.15)]
def bon_tam(m):
    """bồn tắm ghép thanh gỗ, đai sắt, lót vải lanh, nước đục, gáo"""
    c = np.array([0, .62, 0]); a, b = .95, .58; n = 34
    for i in range(n): t = 2*pi*(i+.5)/n; h = .66+.06*(i in (0, 16, 17, 33))+.008*s_(i*5); w = 2*pi/n*.49; P = np.array([(c[0]+(a*(.88+.12*z)-r)*c_(q), c[1]+(b*(.88+.12*z)-r)*s_(q), z*h) for q in (t-w, t+w) for r in (0, .035) for z in (0, 1)]); m.vat(P, VAN, b=.005, mau=go(.12))
    for y, k in ((.12, .905), (.52, .975)): m.ong([(c[0]+(a*k+.008)*c_(t), c[1]+(b*k+.008)*s_(t), y) for t in np.linspace(0, 2*pi, 41)], .013, SAT, 5, det=.5)
    H(m, -.8, .8, .2, 1.05, .05, .08, VAN); m.mat(lambda p, q: (p*.86*c_(2*pi*q), c[1]+p*.50*s_(2*pi*q), .36+.003*s_(p*30)), 6, 30, 'LdVaiNau', mau=(.35, .45, .8, .2))
    w0 = R.uniform(0, 6); m.mat(lambda p, q: (lambda t, e: (e*c_(t)*a, c[1]+e*s_(t)*b, .70-.34*q**1.2*(1 if q > .2 else .2)+.02*s_(t*14+w0)) if q < .5 else (e*c_(t)*a, c[1]+e*s_(t)*b, .70+.03-.62*(q-.5)*(.7+.3*s_(t*5+w0))+.0))(.35+2.1*p, (.86+.10*q/.5) if q < .5 else 1.0+.05+.02*s_(p*40)), 44, 16, 'LdVai', mau=(0, .12, 1, .6))
    m.ong([(.5, .9, .74), (.72, 1.0, .75), (1.02, 1.12, .73)], .012, G, 7, mau=go()); tron(m, (.44, .87, .70), [(.001, 0), (.06, .005), (.075, .05), (.07, .05), (.055, .012), (.001, .01)], G, 12); nem(m, (-1.12, .9, 0), .35, .28, .10, 'LdVai', n=7); m.ucx.append(np.array([(a*c_(t), c[1]+b*s_(t), y) for t in np.linspace(0, 2*pi, 13)[:-1] for y in (0, .68)]))
def lo_suoi(m):
    """bếp lửa đá xây thấp sát tường, giá gỗ treo vạc bằng xích"""
    for i in range(3):
        for j, (p, q) in enumerate((((-1., 0), (-1., 1.1)), ((-1., 1.1), (1., 1.1)), ((1., 1.1), (1., 0)))):
            p, q = np.array(p), np.array(q); L_ = np.linalg.norm(q-p); x = .0 if i % 2 else -.12
            while x < L_-.02: d = R.uniform(.26, .42); x0, x1 = max(0, x), min(L_, x+d); w = (q-p)/L_; k = np.array([-w[1], w[0]]); x1-x0 > .05 and m.vat(np.array([(*(p+w*s+k*(e-.12)), y) for s in (x0+.006, x1-.006) for e in (0, .24+R.uniform(0, .02)) for y in (i*.155, i*.155+.148)]), 'Rock', b=.02, mau=(0, .55, float(R.uniform(.3, .7)), 0), o=1.2); x += d
    m.mat(lambda p, q: (-.9+1.8*p, .02+.98*q, .30+.03*s_(p*17)*s_(q*13)), 16, 10, 'LdVaiDen', mau=(0, 1, .8, .2))
    for i in range(9): t = R.uniform(0, pi); u, v = R.uniform(-.35, .35), R.uniform(.35, .7); d = np.array([c_(t), s_(t)*.7, R.uniform(-.05, .12)])*R.uniform(.2, .36); m.ong([np.array([u, v, .40+.02*i])-d, np.array([u, v, .40+.02*i]), np.array([u, v, .40+.02*i])+d], [.045, .05, .04], G, 8, mau=(0, 1, 1, .3))
    for s in (-1, 1): T(m, (s*.86, .10, 0), (s*.86, .10, 1.9), .12, .12, G, .015, mau=go(.35)); T(m, (s*.86, .12, 1.35), (s*.86, .62, 1.82), .08, .08, G, mau=go(.4))
    [T(m, (s*.86, .04, 1.86), (s*.86, .82, 1.86), .10, .10, G, mau=go(.4)) for s in (-1, 1)]; m.ong([(-1.05, .55, 1.95), (1.05, .55, 1.95)], .045, G, 10, mau=go(.5)); xich(m, (0, .55, 1.92), (0, .55, 1.02)); m.ong([(.24*c_(t), .55, .78+.24*s_(t)) for t in np.linspace(.12, pi-.12, 13)], .009, SAT, 5)
    tron(m, (0, .55, .50), [(.001, 0), (.12, .01), (.22, .07), (.265, .17), (.25, .27), (.27, .30), (.255, .30), (.235, .27), (.245, .17), (.2, .09), (.001, .06)], SAT, 22, mau=(0, .7, 1, .3)); m.mat(lambda p, q: (.24*p*c_(2*pi*q), .55+.24*p*s_(2*pi*q), .70), 3, 18, 'LdVaiNau', mau=(.2, .5, 1, .5)); m.ong([(.10, .5, .66), (.30, .62, 1.04)], .010, G, 6, mau=go(.3)); m.ucx += [hop8(-1.15, 1.15, 0, 1.25, 0, .5), hop8(-.95, -.77, .02, .2, .4, 1.95), hop8(.77, .95, .02, .2, .4, 1.95), hop8(-.28, .28, .27, .83, .5, 1.0)]
def xien_quay(m):
    for s in (-1, 1): T(m, (s*.85, .05, 0), (s*.85, .42, .92), .06, .06, SAT, .006); T(m, (s*.85, .72, 0), (s*.85, .35, .92), .06, .06, SAT, .006); m.ong([(s*.85, .30, .99), (s*.85, .385, .90), (s*.85, .47, .99)], .014, SAT, 6)
    m.ong([(-1.12, .385, .93), (1.0, .385, .93)], .013, SAT, 8); m.ong([(1.0, .385, .93), (1.03, .385, .80), (1.16, .385, .80)], .012, SAT, 6); eo = lambda t, h: .10*s_(2*t+h*7)+.05*s_(5*t-h*13)
    m.xoay((-.42, .385, .93), [(.001, 0), (.09, .03), (.15, .14), (.17, .34), (.155, .5), (.17, .64), (.12, .78), (.05, .84), (.001, .86)], 'LdDaThuoc', 20, truc=(1, 0, 0), eo=eo, mau=(.25, .75, 1, .8), o=.7); [m.ong([(x, .385+e*.10, .87), (x+.04, .385+e*.16, .76), (x+.12*(1 if x > 0 else -1), .385+e*.13, .72)], [.06, .04, .018], 'LdDaThuoc', 8, mau=(.2, .85, 1, .7)) for x in (-.25, .27) for e in (-1, 1)]
    H(m, -.6, .6, .15, .62, 0, .03, SAT); m.mat(lambda p, q: (-.62+1.24*p, .12+.54*q, .035+.05*max(0, s_(p*21)*s_(q*15))), 18, 10, 'LdVaiDen', mau=(0, 1, 1, .3)); [m.ong([(u-.2, v, .07), (u+.2, v+R.uniform(-.1, .1), .09)], .035, G, 7, mau=(0, 1, 1, .3)) for u, v in ((-.3, .3), (.05, .45), (.3, .32), (0, .25))]; m.ucx.append(hop8(-1., 1., .02, .75, 0, 1.05))
def ke_thung(m):
    """giá thùng rượu: ba dưới, hai trên, một thùng vỡ nắp"""
    for v in (.18, .78): H(m, -1.25, 1.25, v-.06, v+.06, .0, .14, G, .015); [m.vat(np.array([(u+s*(.10-.09*a), v+c, .13+.13*a) for s in (-1, 1) for a in (0, 1) for c in (-.05, .05)]), G, b=.01, mau=go()) for u in (-1.2, -.4, .4, 1.2)]
    for k, (u, y) in enumerate(((-.8, .50), (0, .50), (.8, .50), (-.4, 1.17), (.4, 1.17))):
        r = .365; pr = [(r*(.84+.16*s_(pi*t)), t*.92) for t in np.linspace(0, 1, 9)]; m.xoay((u, .02, y), pr, VAN, 24, truc=(0, 1, 0), mau=go(.12), eo=lambda t, h: .012*abs(s_(t*9)), o=1.4); m.xoay((u, .06, y), [(.001, 0), (r*.83, 0)], VAN, 20, truc=(0, 1, 0), mau=go(.1)); 
        if k != 3: m.xoay((u, .90, y), [(r*.84, 0), (.001, 0)], VAN, 20, truc=(0, 1, 0), mau=go(.1), o=1.4)
        for t in (.06, .24, .76, .94): q = r*(.84+.16*s_(pi*t)); m.xoay((u, .02+t*.92-.02, y), [(q+.004, 0), (q+.012, .004), (q+.012, .036), (q+.004, .04)], SAT, 24, truc=(0, 1, 0), mau=(0, .3, 1, .4))
        k != 3 and (m.ong([(u, .90, y-.24), (u, .99, y-.24)], [.018, .014], G, 7, mau=go()), m.ong([(u, .96, y-.21), (u, .96, y-.27)], .008, G, 5, mau=go()))
    m.mat(lambda p, q: (-.8+.42*p*c_(2*pi*q), 1.12+.24*p*s_(2*pi*q), .006), 4, 18, 'LdVaiDo', mau=(.9, .3, 1, .3)); m.ucx += [hop8(-1.25, 1.25, .02, .95, 0, .88), hop8(-.78, .78, .02, .95, .88, 1.54)]
# ------------------------------------------------------------ trò chơi, sách, bản đồ, nhạc
def ban_co(m):
    """bàn cờ kiểu tafl 11 x 11, một vua, quân thủ và quân công; ván đang dở"""
    for s in (-1, 1): T(m, (s*.30, .08, 0), (-s*.30, .08, .56), .05, .05, CH, uv=TRON); T(m, (s*.30, .62, 0), (-s*.30, .62, .56), .05, .05, CH, uv=TRON)
    m.ong([(0, .06, .28), (0, .64, .28)], .017, G, 7, mau=go()); H(m, -.42, .42, 0, .70, .56, .60, CH, .008, None); o = .052; y = .616; c = (0, .35); H(m, c[0]-o*5.9, c[0]+o*5.9, c[1]-o*5.9, c[1]+o*5.9, .60, y, CH, .004, None)
    for i in range(12): k = (i-5.5)*o; H(m, k-.0014, k+.0014, c[1]-o*5.5, c[1]+o*5.5, y-.001, y+.0016, VG, .0004); H(m, c[0]-o*5.5, c[0]+o*5.5, c[1]+k-.0014, c[1]+k+.0014, y-.001, y+.0018, VG, .0004)
    for i, j in ((-5, -5), (-5, 5), (5, -5), (5, 5), (0, 0)): H(m, i*o-.02, i*o+.02, c[1]+j*o-.02, c[1]+j*o+.02, y-.001, y+.0022, 'LdVaiDo', .0004)
    quan = lambda u, v, vl, h=.028, tr=(0, 0, 1), yy=0: tron(m, (u, v, y+.002+yy), [(.001, 0), (.015, 0), (.016, h*.35), (.011, h*.75), (.001, h)], vl, 9, truc=tr)
    cong = [(i, s*5) for s in (-1, 1) for i in range(-2, 3)]+[(s*5, i) for s in (-1, 1) for i in range(-2, 3)]; thu = [(0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (2, 0), (-2, 0), (1, 1), (-1, -1)]
    for k, (i, j) in enumerate(cong): (i, j) = ((i, j), (i+1, j-(j > 0)+(j < 0)))[k % 5 == 3]; quan(i*o+R.normal(0, .003), c[1]+j*o+R.normal(0, .003), 'LdVaiDen')
    [quan(i*o+R.normal(0, .003), c[1]+j*o, 'LdBao') for i, j in thu]; quan(2*o, c[1]-3*o, VG, .05); [quan(u, v, vl, .028, (1, .3, 0), .014) for u, v, vl in ((.36, .5, 'LdVaiDen'), (.38, .2, 'LdBao'), (-.37, .42, 'LdVaiDen'))]; tron(m, (-.36, .12, .60), [(.001, .004), (.028, .0), (.034, .06), (.040, .10), (.034, .10), (.026, .01), (.001, .012)], VG, 12); m.ucx.append(hop8(-.42, .42, 0, .7, 0, .62))
def ban_viet(m):
    """bàn chép sách mặt nghiêng, da thuộc chép dở, cuộn, lọ mực sừng, bút lông"""
    for u in (-.55, .55): H(m, u-.04, u+.04, .06, .14, 0, 1.12, CH, .008, TET); H(m, u-.04, u+.04, .60, .68, 0, .80, CH, .008, TET); T(m, (u, .12, .16), (u, .62, .16), .05, .07); T(m, (u, .10, 1.09), (u, .74, .80), .05, .06)
    P = lambda u, v, d=0: (u, v, 1.14-.445*(v-.05)+d); m.vat(np.array([(u, v, P(u, v)[2]+d) for u in (-.64, .64) for v in (.04, .78) for d in (-.03, 0)]), CH, b=.008, uv=TRON, mau=go()); H(m, -.64, .64, .77, .80, .77, .85, CH, .006, None); H(m, -.55, .55, .10, .13, .15, .22, G); H(m, -.6, .6, -.0, .20, 1.13, 1.155, CH, .006, None)
    m.mat(lambda p, q: P(-.30+.56*p, .20+.42*q, .006+.012*abs(2*p-1)**5+.03*(q < .1)*(p > .7)), 14, 10, DAY, mau=(0, .05, 1, .7))
    for c in (0, 1):
        for i in range(11):
            if c and i > 6: break
            L_ = .21*(1-.25*(i in (4, 9))*R.random()); a = -.265+c*.27; m.vat(np.array([(u, v, P(u, v)[2]+d) for u in (a, a+L_) for v in (.25+i*.030, .255+i*.030) for d in (.007, .0095)]), 'LdVaiDen', b=.0004)
        m.vat(np.array([(u, v, P(u, v)[2]+d) for u in (-.268+c*.27, -.215+c*.27) for v in (.245, .295) for d in (.007, .011)]), ('LdVaiDo', VG)[c], b=.001)
    [m.ong([(u, v, h), (u+.36*c_(a), v+.36*s_(a), h)], .022, DAY, 9, mau=(0, .05, 1, float(R.uniform()))) for u, v, h, a in ((-.55, .05, 1.178, .15), (-.52, .11, 1.178, .05), (-.53, .08, 1.218, .1))]; tron(m, (.42, .09, 1.155), [(.001, 0), (.03, 0), (.028, .05), (.018, .06), (.015, .05), (.001, .05)], 'LdVaiDen', 10); m.ong([(.42, .09, 1.18), (.45, .07, 1.30), (.49, .05, 1.38)], [.003, .004, .001], 'LdVai', 5); m.mat(lambda p, q: (.45+.03*q+.035*(p-.5)*s_(pi*q), .07-.02*q, 1.29+.10*q), 3, 6, 'LdVai'); nen(m, (.54, .12, 1.155), .12, .022)
    H(m, -.28, .28, .98, 1.26, .44, .48, G); [T(m, (u, v, 0), (u*.85, 1.12+(v-1.12)*.8, .45), .05, .05) for u in (-.24, .24) for v in (1.0, 1.24)]; m.ucx += [hop8(-.64, .64, .03, .8, 0, .95), hop8(-.28, .28, .98, 1.26, 0, .48)]
def ban_ban_do(m):
    """bàn lớn, bản đồ đảo và bờ biển vẽ trên da (hình tự vẽ), quân gỗ đánh dấu, dao găm cắm"""
    for u in (-.95, .95): H(m, u-.05, u+.05, .10, .20, 0, .76, CH, .01, TET); H(m, u-.05, u+.05, .90, 1.0, 0, .76, CH, .01, TET); T(m, (u, .15, .2), (u, .95, .2), .06, .08)
    T(m, (-.95, .55, .2), (.95, .55, .2), .07, .09); [H(m, -1.2, 1.2, .0+i*.22, .0+i*.22+.215, .76, .80, G, .008, mau=go(.08)) for i in range(5)]
    dao_ = lambda u, v: (u/.30)**2+((v-.0)/.20)**2 < 1+.35*s_(5*math.atan2(v, u))+.15*s_(11*math.atan2(v, u)); nx, ny = 92, 46; W, D = 1.7, .84; nhom = {}
    for i in range(nx):
        for j in range(ny):
            u, v = W*((i+.5)/nx-.5), D*((j+.5)/ny-.5); bien = min(W/2-abs(u), D/2-abs(v)); la_ = lambda a, b: dao_(a+.12, b) or a > .60+.10*s_(b*13)+.05*s_(b*31); k = DAY
            if bien < .012*(1+s_(u*31)*s_(v*37)): continue
            if .035 < bien < .05: k = 'LdVaiDo'
            elif bien > .05:
                g = [la_(u+a, v+b) for a, b in ((.02, 0), (-.02, 0), (0, .02), (0, -.02))]
                if la_(u, v): k = 'LdVaiNau' if not all(g) else ('LdVaiLuc' if s_(u*45)*s_(v*52) > .55 else DAY)
                elif s_(v*70+1.5*s_(u*16)) > .86 and (i//4+j//3) % 2: k = 'LdVaiXanh'
                if math.hypot(u+.62, v+.22) < .012 or (abs(math.hypot(u+.62, v+.22)-.09) < .010) or (math.hypot(u+.62, v+.22) < .13 and min(abs(u+.62), abs(v+.22)) < .009): k = 'LdVaiDo'
            nhom.setdefault(k, []).append((i, j))
    y = lambda u, v: .806+.05*np.maximum(0, (u-.72)/.13)**2+.05*np.maximum(0, (-.76-u)/.09)**2+.0022*np.sin(u*9)*np.sin(v*11)
    for k, q in nhom.items(): q = np.array(q, float); a = np.repeat(q, 4, 0)+np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (len(q), 1)); u, v = W*(a[:, 0]/nx-.5), D*(a[:, 1]/ny-.5); F = np.array([t for i in range(len(q)) for t in ((4*i, 4*i+1, 4*i+2), (4*i, 4*i+2, 4*i+3))]); m.them(np.column_stack([u, v+.55, y(u, v)]), F, np.column_stack([u, v])[F]/2, k, (0, .06, 1, .5))
    for i, (u, v) in enumerate(((-.15, .55), (-.05, .62), (-.2, .45), (.45, .3), (.5, .4), (.42, .5), (.55, .62), (.38, .7))): tron(m, (u, v, .812), [(.001, 0), (.014, 0), (.014, .012), (.006, .02), (.010, .034), (.001, .044)], 'LdVaiDo' if i > 2 else VG, 8)
    import d06_nguoi as D6; D6.kiem(m, (.02, .66, 1.02), (-.12, -.1, -1), (1, .3, 0), .235); tron(m, (.95, .18, .80), [(.001, 0), (.035, 0), (.03, .02), (.012, .035), (.012, .07), (.04, .10), (.045, .15), (.038, .15), (.03, .105), (.001, .10)], VG, 14); m.ong([(-1.05, .2, .825), (-.75, .12, .825)], .024, DAY, 9); nen(m, (1.05, .85, .80), .10, .026); m.ucx.append(hop8(-1.2, 1.2, 0, 1.1, 0, .82))
def dan_lia(m):
    """đàn lia sáu dây kiểu Anglo-Saxon, đứt hai dây, nằm trên sàn"""
    P = lambda t: (lambda r: (.115*(1 if t < 1 else -1)*0, 0))(0)
    ng = [(.11*np.sign(c_(t))*abs(c_(t))**.6*(1+.0*s_(t)), .37+.36*np.sign(s_(t))*abs(s_(t))**.75) for t in np.linspace(0, 2*pi, 41)]
    m.ong([(u, v, .022) for u, v in ng], .017, CH, 7, uv=TRON, mau=go()); m.mat(lambda p, q: (.215*(p-.5), .03+.36*q, .036), 2, 4, CH, uv=TAM, mau=go()); m.mat(lambda p, q: (.215*(p-.5), .03+.36*q, .008), 2, 4, CH, uv=TRON, mau=go()); H(m, -.10, .10, .385, .40, .010, .036, CH, .004, TRON); H(m, -.05, .05, .14, .15, .036, .05, DAY, .002)
    [m.ong([(-.045+i*.018, .05, .040), (-.045+i*.018, .145, .052), (-.07+i*.028, .71, .040)], .0009, DAY, 3) for i in range(6) if i not in (1, 4)]; [m.ong([(-.045+i*.018, .05, .040), (-.03+i*.018, .2, .06), (.02+i*.03, .28, .038)], .0009, DAY, 3) for i in (1, 4)]; [m.ong([(-.07+i*.028, .715, .012), (-.07+i*.028, .715, .062)], .005, G, 5) for i in range(6)]
# ------------------------------------------------------------ nhà nguyện
def thanh_gia(m, c, h, vl=VG):
    u, v, y = c; w = h*.075; H(m, u-w, u+w, v-.014, v+.014, y, y+h, vl, .006); H(m, u-h*.31, u+h*.31, v-.014, v+.014, y+h*.60, y+h*.60+2*w, vl, .006); [tron(m, (u+a, v-.016, y+b), [(.001, 0), (w*1.6, .0), (w*1.6, .032), (.001, .032)], vl, 14, truc=(0, 1, 0)) for a, b in ((0, h), (-h*.31, h*.60+w), (h*.31, h*.60+w))]; [tron(m, (u+a, v+.012, y+b), [(w*.8, 0), (w*.75, .012), (.001, .02)], 'LdVaiDo', 8, truc=(0, 1, 0)) for a, b in ((0, h), (-h*.31, h*.60+w), (h*.31, h*.60+w), (0, h*.60+w))]
def ban_tho(m):
    for i in range(3):
        x = -.95; ch = 0 if i % 2 else .22
        while x < .95-.01: d = min(.95-x, .44 if ch == 0 else ch); ch = 0; m.vat(hop8(x+.004, x+d-.004, .06, .74, i*.30, i*.30+.294), 'LangDa', b=.014, mau=(.1, .1, 1, float(R.uniform())), o=1.6); x += d
    m.vat(hop8(-1.08, 1.08, 0, .82, .90, 1.0), 'LangDa', b=.02, mau=(.05, .05, 1, .5), o=2.6); e = lambda p: .02*s_(p*31)
    m.mat(lambda p, q: (-.80+1.6*p, *((.03+.80*(q/.5), 1.006) if q < .5 else (.835+.012*s_(p*37)*(q-.5), 1.006-.62*(q-.5)/.5))), 40, 20, 'LdVai', mau=lambda p, q: (float(np.clip(1-3.5*math.hypot(p-.72, q-.55), 0, 1)), 0, 1, .6), thung=lambda p, q: q > .93-.10*(p > .8)+.02*s_(p*60))
    m.mat(lambda p, q: (-.24+.48*p, *((.03+.81*(q/.5), 1.011) if q < .5 else (.846, 1.011-.74*(q-.5)/.5))), 8, 16, 'LdVaiDo'); thanh_gia(m, (0, .846+.012, .52), .26); H(m, -.16, .16, .12, .30, 1.0, 1.05, VG, .008); thanh_gia(m, (0, .21, 1.05), .62)
    chan_nen(m, (-.62, .28, 1.006)); nen(m, (-.62, .28, 1.42), .13); chan_nen(m, (.38, .45, 1.116), (.92, -.35, -.12)); nen(m, (-.35, .55, 1.006), .02, .03); tron(m, (.45, .22, 1.008), [(.001, 0), (.05, 0), (.045, .012), (.012, .025), (.012, .07), (.02, .08), (.012, .09), (.05, .12), (.062, .18), (.054, .18), (.04, .125), (.001, .12)], VG, 16)
    chan_nen(m, (-.75, 1.08, .112), (.8, .6, -.12)); m.ong([(-.2, 1.25, .022), (-.05, 1.22, .022)], .02, 'LdVai', 9); H(m, -.33, -.05, .30, .52, 1.012, 1.03, 'LdDaDo', .004); H(m, -.32, -.055, .305, .515, 1.03, 1.075, DAY, .004); H(m, -.33, -.05, .30, .52, 1.075, 1.09, 'LdDaDo', .004); H(m, -.21, -.17, .38, .44, 1.088, 1.096, VG, .003); m.ucx.append(hop8(-1.08, 1.08, 0, .84, 0, 1.0))
def hom_thanh(m):
    """hòm thánh tích hình nhà trên bệ gỗ, dát vàng, đá màu"""
    for s in (-1, 1): [H(m, s*.36-.035, s*.36+.035, v-.035, v+.035, 0, .70, CH, .008, TET) for v in (.08, .40)]
    H(m, -.45, .45, 0, .48, .70, .75, CH, .01, None); H(m, -.38, .38, .03, .45, .16, .19, VAN); y = .75; H(m, -.33, .33, .07, .41, y, y+.035, VG, .008); H(m, -.30, .30, .10, .38, y+.03, y+.26, CH, .006, None)
    for s in (-1, 1): m.vat(np.array([(u, .24+s*a, y+b+c*.018) for u in (-.33, .33) for a, b in ((.17, .245), (.0, .42)) for c in (0, 1)]), VG, b=.005, mau=(0, .1, 1, .4))
    for u in (-.30, .28): V = np.array([(u+a, v, h) for a in (0, .02) for v, h in ((.10, y+.255), (.38, y+.255), (.24, y+.415))]); F = np.array([(0, 2, 1), (3, 4, 5), (0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)]); m.them(V, F, (V[:, 1:]*2)[F], CH, (0, .1, 1, .5))
    m.ong([(-.36, .24, y+.435), (.36, .24, y+.435)], .013, VG, 8); [tron(m, (u, .24, y+.435), [(.001, -.03), (.025, 0), (.001, .03)], VG, 8) for u in (-.36, 0, .36)]
    for i in range(5): u = -.24+i*.12; m.ong([(u-.05+.0*i, .384, y+.05), (u-.05, .384, y+.17), (u-.035, .384, y+.205), (u, .384, y+.222), (u+.035, .384, y+.205), (u+.05, .384, y+.17), (u+.05, .384, y+.05)], .006, VG, 5); tron(m, (u, .380, y+.10), [(.022, 0), (.018, .012), (.001, .018)], ('LdVaiDo', 'LdVaiXanh', 'LdVaiLuc')[i % 3], 9, truc=(0, 1, 0))
    [H(m, u-.006, u+.006, .378, .392, y+.035, y+.255, VG, .002) for u in (-.30, .30)]; m.ucx.append(hop8(-.45, .45, 0, .48, 0, 1.2))
# ------------------------------------------------------------ vải tường, thảm lông, đèn
def tham_tuong(m, kieu):
    """thảm dệt treo từ thanh gỗ xuống sát sàn; hình dệt theo ô 2 cm, tự vẽ: A thuyền rồng và sóng, B cuộc đi săn dưới cây"""
    W, D = 2.6, 2.5; nx, ny = 118, 112; top = 2.66; P = lambda u, y: (u, .05+.022*s_(u*7+y*1.3)+.012*s_(u*15), y); nhom = {}
    trong = lambda x, y, Q: sum(((a[1] > y) != (b[1] > y)) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0] for a, b in zip(Q, Q[1:]+Q[:1])) % 2 == 1; dt = lambda x, y, a, b, r: (lambda p, d: np.linalg.norm(p-np.clip(p@d/(d@d), 0, 1)*d))(np.array([x-a[0], y-a[1]]), np.array([b[0]-a[0], b[1]-a[1]])) < r
    def thuyen(x, y, o, s=1, k=0):
        x, y = (x-o[0])/s, (y-o[1])/s; day_ = .10*x*x*6
        if abs(x) < .50 and day_-.02 < y < day_+.11: return ('LdVaiNau', VG_, 'LdVaiNau')[int((y-day_+.02)/.045) % 3]
        if .46 < x < .60 and abs(y-(.16+(x-.46)*1.9)) < .05: return 'LdVaiNau'
        if math.hypot(x-.63, y-.42) < .045 or (.63 < x < .74 and abs(y-.41) < .022): return VG_
        if -.60 < x < -.46 and abs(y-(.16-(x+.46)*1.7)) < .045: return 'LdVaiNau'
        if abs(x) < .014 and .1 < y < .86: return 'LdVaiDen'
        if abs(x) < .30-.05*(y > .7) and .34 < y < .82: return ('LdVaiDo', DAY)[int((x+1)/.085) % 2]
        i = round(x/.13); 
        if abs(i) < 4 and math.hypot(x-i*.13, y-day_-.115) < .042: return ('LdVaiXanh', 'LdVaiDo', VG_)[(i+k) % 3]
    VG_ = 'LdVaiVang'
    def nguoi(x, y, o, s, ao, giao=False):
        x, y = (x-o[0])*s, y-o[1]
        if math.hypot(x, y-.40) < .035: return DAY
        if abs(x) < .035+.03*(.36-y)/.2 and .16 < y < .36: return ao
        if .0 < y < .17 and min(abs(x-.03), abs(x+.03)) < .014: return 'LdVaiDen'
        if dt(x, y, (.02, .32), (.12, .26), .016): return ao
        if giao and dt(x, y, (-.10, .20), (.30, .34), .010): return VG_
    def thu(x, y, o, s, mau, gac=False):
        x, y = (x-o[0])*s, y-o[1]
        if (x/.20)**2+((y-.26)/.085)**2 < 1 or trong(x, y, [(.10, .28), (.20, .22), (.30, .44), (.24, .47)]) or trong(x, y, [(.24, .47), (.28, .40), (.38, .38), (.36, .43)]): return mau
        if .0 < y < .24 and min(abs(x-a-.10*(y-.2)*b) for a, b in ((-.15, 1), (-.10, -1), (.12, -1), (.17, 1))) < .014: return mau
        if gac and any(dt(x, y, a, b, .010) for a, b in (((.26, .46), (.20, .62)), ((.23, .54), (.30, .62)), ((.27, .46), (.36, .60)), ((.31, .53), (.28, .64)))): return VG_
    def cay(x, y, o, h=.95):
        x, y = x-o[0], y-o[1]
        if abs(x-.03*s_(y*9)) < .028 and 0 < y < h*.62: return 'LdVaiNau'
        return next(('LdVaiLuc' if s_(x*60)*s_(y*55) < .6 else VG_ for a, b, r in ((0, h*.78, .17), (-.17, h*.62, .12), (.17, h*.64, .12)) if math.hypot(x-a, y-b) < r*(1+.12*s_(6*math.atan2(y-b, x-a)))), None)
    for i in range(nx):
        for j in range(ny):
            u, y = W*((i+.5)/nx-.5), D*(j+.5)/ny; e = min(W/2-abs(u), y, D-y); k = 'LdVaiXanh' if kieu == 'A' else 'LdBao'
            if (kieu == 'A' and (y < .30*max(0, s_(u*3.1+1))**2*(1+.3*s_(u*23)) or math.hypot(u-.75, y-1.5) < .16*(1+.3*s_(5*math.atan2(y-1.5, u-.75))))) or (kieu == 'B' and (u < -.95 and y < .75*(1+.12*s_(u*31))*(-.95-u)/.35 or dt(u, y, (.35, 2.05), (.75, 1.15), .022+.01*s_(y*20)))): continue
            if e < .03: k = VG_
            elif e < .15: t = (u if min(y, D-y) < W/2-abs(u) else y); k = VG_ if abs(e-.09-.032*s_(t*21)) < .013 or abs(e-.09+.032*s_(t*21)) < .013 else 'LdVaiDo'
            elif e < .17: k = VG_
            elif kieu == 'A':
                k = thuyen(u, y, (-.38, .62), .95) or thuyen(u, y, (.55, 1.42), .72, 1) or ('LdVai' if (y < .62+.03*s_(u*14) and s_(y*52+2*s_(u*13)) > .75) else None) or (VG_ if math.hypot(u+.75, y-2.02) < .13 or (.16 < math.hypot(u+.75, y-2.02) < .22 and s_(10*math.atan2(y-2.02, u+.75)) > .5) else None) or ('LdVai' if any(abs(y-b-.35*abs(u-a)) < .012 and abs(u-a) < .08 for a, b in ((-.2, 2.1), (.1, 1.98), (.35, 2.16))) else None) or k
            else:
                k = nguoi(u, y, (-.75, .42), 1, 'LdVaiDo', True) or nguoi(u, y, (-.42, .36), 1, 'LdVaiXanh') or thu(u, y, (.62, .36), 1, 'LdVaiNau', True) or thu(u, y, (-.55, 1.32), 1, 'LdVaiDen') or nguoi(u, y, (-.58, 1.64), 1, 'LdVaiDo', True) or cay(u, y, (.12, .34)) or cay(u, y, (.55, 1.30), .85) or cay(u, y, (-1.02, 1.28), .8) or thu(u, y, (.10, 1.30), 1, 'LdVaiDo') or ('LdVaiLuc' if abs(y-.34-.02*s_(u*9)) < .02 or abs(y-1.28-.02*s_(u*8)) < .02 else None) or k
            nhom.setdefault(k, []).append((i, j))
    for k, q in nhom.items():
        q = np.array(q, float); a = np.repeat(q, 4, 0)+np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (len(q), 1)); u, y = W*(a[:, 0]/nx-.5), D*a[:, 1]/ny; F = np.array([t for i in range(len(q)) for t in ((4*i, 4*i+1, 4*i+2), (4*i, 4*i+2, 4*i+3))]); V = np.array([P(x, b+top-D-.13) for x, b in zip(u, y)]); m.them(V, F, np.column_stack([u, y])[F]/2, k, np.column_stack([.0*u, np.clip(.55-y*.5, 0, .5), .82+.18*np.sin(u*7+y*1.3), .5+0*u]))
    m.ong([(-W/2-.14, .06, top), (W/2+.14, .06, top)], .026, G, 9, mau=go()); [tron(m, (s*(W/2+.14), .06, top), [(.026, 0), (.045, .02), (.03, .06), (.001, .08)], VG, 10, truc=(s, 0, 0)) for s in (-1, 1)]; [m.ong([(u+.0, .055+.032*c_(t), top-.05+.075*s_(t)) for t in np.linspace(0, 2*pi, 9)], .012, 'LdVaiDo', 5, det=.5) for u in np.linspace(-W/2+.08, W/2-.08, 12)]; [m.ong([(s*.95, -.02, top-.02), (s*.95, .06, top-.035), (s*.95, .10, top+.01)], .010, SAT, 6) for s in (-1, 1)]
def tham_gau(m):
    """da gấu trải sàn, đầu và bốn chân; dài 2 m"""
    r0 = lambda t: .50+.13*c_(2*t)+.30*(max(0, c_(2*t-.0)*0+abs(s_(2*t)))**5); 
    def f(p, q): t = 2*pi*q; r = r0(t)*(1+.03*s_(t*23)); u, v = p*r*c_(t)*1.05, .95+p*r*s_(t)*1.3; return (u, v, .012+.045*(1-p**3)*(1+.4*s_(u*9)*s_(v*7)))
    m.mat(f, 12, 72, 'LdLong', o=1.); c = np.array([0, 1.72, .10]); m.ong([c+[0, -.16, -.02], c+[0, 0, .03], c+[0, .13, .02], c+[0, .22, -.02], c+[0, .30, -.03], c+[0, .335, -.03]], [.13, .155, .13, .085, .065, .03], 'LdLong', 14, o=1., det=.85); [m.ong([c+[s*.10, .01, .13], c+[s*.13, .0, .20]], [.05, .022], 'LdLong', 8, o=1.) for s in (-1, 1)]; tron(m, c+[0, .33, -.015], [(.028, 0), (.02, .014), (.001, .018)], 'LdDaThuoc', 8, truc=(0, 1, .2)); [tron(m, c+[s*.065, .135, .085], [(.014, 0), (.001, .012)], 'LdVaiDen', 7, truc=(s*.5, .6, .6)) for s in (-1, 1)]
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): t = math.atan2(b, a); r = r0(t); k = np.array([r*c_(t)*1.05, .95+r*s_(t)*1.3, .016]); [m.ong([k+[a*(.0+.02*i-.03), b*.0+.0, .012], k+[a*(.02*i-.02)+a*.03, b*.05, .004]], [.007, .001], DAY, 5) for i in range(4)]
def vong_nen(m, roi=False):
    """vòng nến sắt tám ngọn; roi: xích đứt, vòng rơi nghiêng trên sàn"""
    r = .62; y = 2.55; c = np.array([0, 0, y]); Q = (lambda p: np.array(p, float)) if not roi else (lambda p: (lambda q: np.array([q[0], q[1]*c_(.16)-q[2]*s_(.16)+.75, q[1]*s_(.16)+q[2]*c_(.16)+.145]))(np.array(p, float)-c)); n0 = len(m.V)
    m.xoay((0, 0, y), [(r, 0), (r+.010, 0), (r+.010, .06), (r, .06), (r, 0)], SAT, 36, mau=(0, .4, 1, .5)); [m.thanh((r*c_(t), r*s_(t), y+.03), (-r*c_(t), -r*s_(t), y+.03), .03, .012, SAT, b=.002) for t in (0, pi/2)]; tron(m, (0, 0, y+.0), [(.001, 0), (.06, 0), (.06, .05), (.001, .06)], SAT, 12)
    for i in range(8):
        t = 2*pi*(i+.5)/8; p = ((r+.005)*c_(t), (r+.005)*s_(t), y+.06); tron(m, p, [(.001, 0), (.05, .004), (.058, .02), (.052, .02), (.001, .008)], SAT, 12); roi and i in (1, 2, 5) or nen(m, (p[0], p[1], p[2]+.008), float(R.uniform(.05, .13)), .021)
    if not roi: [xich(m, (r*c_(t), r*s_(t), y+.06), (.02*c_(t), .02*s_(t), y+.75), .017) for t in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)]; xich(m, (0, 0, y+.73), (0, 0, 4.52), .021)
    for i in range(n0, len(m.V)): m.V[i] = np.array([Q(p) for p in m.V[i]])
    if roi:
        P = [np.array([-.35, 1.25, .02])]; a = 1.2
        for i in range(12): a += R.normal(.25, .35); P.append(P[-1]+[.10*c_(a), .10*s_(a), 0])
        [xich(m, p, q, .021) for p, q in zip(P, P[1:])]; [m.ong([(u, v, .021), (u+.09*c_(b), v+.09*s_(b), .021)], .02, 'LdVai', 9) for u, v, b in ((.7, 1.3, .4), (-.75, .3, 2.), (.5, 1.48, 1.1))]; k = min(v[:, 2].min() for v in m.V); m.V = [v-[0, 0, k-.002] for v in m.V]
# ------------------------------------------------------------ giáp, vũ khí, kho báu
def gia_giap(m):
    """giá chữ thập khoác áo giáp xích, mũ sắt có thanh mũi, thắt lưng, kiếm dựng"""
    H(m, -.30, .30, .22, .32, 0, .07, G); H(m, -.05, .05, .02, .54, 0, .07, G); T(m, (0, .27, .05), (0, .27, 1.62), .07, .07, CH, uv=TRON); m.ong([(-.27, .27, 1.38), (.27, .27, 1.38)], .032, G, 8)
    pr = [(.27, .62), (.255, .80), (.225, 1.0), (.235, 1.2), (.24, 1.33), (.185, 1.42), (.09, 1.47)]; m.xoay((0, .27, 0), [(r, h) for r, h in pr], 'LdGiap', 40, eo=lambda t, h: -.34*abs(s_(t))**1.5+.035*s_(9*t)*max(0, 1.05-h)*2, mau=(.0, .15, 1, .5), o=1.); 
    for s in (-1, 1): m.ong([(s*.20, .27, 1.37), (s*.33, .28, 1.30), (s*.37, .29, 1.12), (s*.375, .30, .98)], [.085, .08, .075, .085], 'LdGiap', 14, o=1., mau=(0, .1, 1, .5))
    m.xoay((0, .27, .98), [(.232, -.025), (.238, -.025), (.238, .025), (.232, .025)], 'LdDaThuoc', 36, eo=lambda t, h: -.33*abs(s_(t))**1.5); H(m, -.03, .03, .42, .445, .95, 1.01, VG, .006); tron(m, (0, .27, 1.60), [(.115, 0), (.122, .0), (.118, .06), (.095, .14), (.05, .20), (.001, .235)], SAT, 22, mau=(0, .2, 1, .8)); m.xoay((0, .27, 1.60), [(.123, -.004), (.128, 0), (.127, .03), (.120, .032)], VG, 22); m.vat(np.array([(s*(.016-.004*a), .39+.008*c, 1.62-.12*a) for s in (-1, 1) for a in (0, 1) for c in (0, 1)]), SAT, b=.003); m.vat(np.array([(s*.01, .27+t[0]+.0, t[1]) for s in (-1, 1) for t in ((.10, 1.71), (.118, 1.68), (-.10, 1.71), (-.118, 1.68))])[[0, 1, 2, 3, 4, 5, 6, 7]], VG, b=.002)
    import d06_nguoi as D6; D6.kiem(m, (.52, .20, .98), (0, -.06, -1), (1, 0, 0), .88); T(m, (.30, .10, .95), (.66, .10, .95), .04, .04); T(m, (.52, .10, 0), (.52, .10, .95), .05, .05); H(m, .38, .66, .0, .34, 0, .05, G); m.ucx.append(hop8(-.4, .4, .05, .5, 0, 1.8))
def gia_kiem(m):
    """giá năm kiếm, một chỗ trống, một kiếm rơi"""
    import d06_nguoi as D6
    for s in (-1, 1): T(m, (s*.82, .10, 0), (s*.82, .10, 1.45), .08, .08, CH, uv=TET); H(m, s*.82-.05, s*.82+.05, 0, .50, 0, .08, G); T(m, (s*.82, .44, .06), (s*.82, .12, .55), .05, .05)
    H(m, -.86, .86, .05, .17, 1.02, 1.07, CH, .008, None); H(m, -.86, .86, .10, .40, .10, .15, G); H(m, -.82, .82, .03, .06, .30, .98, VAN, .006); H(m, -.86, .86, .06, .14, 1.36, 1.44, CH, .01, None)
    for i in range(6):
        u = -.65+i*.26
        for e in (-.045, .045): m.ong([(u+e, .15, 1.045), (u+e, .26, 1.05), (u+e, .275, 1.075)], .008, SAT, 6)
        if i not in (2, 4): D6.kiem(m, (u, .215, 1.085), (0, .02, -1), (1, 0, 0), .84)
    D6.kiem(m, (-.18, .66, .022), (1, .22, -.008), (0, 1, 0), .82); m.ucx.append(hop8(-.88, .88, 0, .48, 0, 1.45))
def khien(m, c, truc, vl, r=.43, vo=False, k=0):
    """khiên tròn ván gỗ sơn, núm sắt, viền da; vo: mẻ một góc"""
    c, w = np.array(c, float), np.array(truc, float); w /= np.linalg.norm(w); a = np.cross(w, (0, 0, 1.)); a = a/np.linalg.norm(a) if np.linalg.norm(a) > .05 else np.array([1., 0, 0]); b = np.cross(w, a); g0 = R.uniform(0, 6); me = lambda p, q: vo and ((lambda t, s: s > .45+.25*abs(s_(t*3+k)) and c_(t-g0) > .55)(2*pi*q, p))
    P = lambda p, q, d: c+r*p*(a*c_(2*pi*q)+b*s_(2*pi*q))+w*(d-.0)
    for d, l in ((.012, False), (-.004, True)):
        for h, vv in enumerate(vl): m.mat(lambda p, q, d=d: P(p, q, d), 9, 48, vv if d > 0 else VAN, lat=l, mau=(.15*(d > 0), .15, 1, .5), thung=lambda p, q, h=h: me(p, q) or (int(q*8) % len(vl) != h)) if d > 0 or h == 0 else m.mat(lambda p, q, d=d: P(p, q, d), 9, 48, VAN, lat=l, mau=go(.1), thung=me)
    n = 48; Q = [i for i in range(n+1) if not me(.97, (i % n+.5)/n)]; doan = []; [doan[-1].append(i) if doan and doan[-1][-1] == i-1 else doan.append([i]) for i in Q]; [m.ong([P(1, i/n, .004) for i in q], .011, 'LdDaThuoc', 6) for q in doan if len(q) > 2]; m.xoay(c, [(.095, .012), (.09, .018), (.07, .022), (.065, .05), (.04, .075), (.001, .085)], SAT, 18, truc=w, mau=(0, .3, 1, .6))
def tuong_khien(m):
    for s in (-1, 1): T(m, (s*1.35, .09, 0), (s*1.35, .09, 1.95), .09, .09, CH, uv=TET); H(m, s*1.35-.05, s*1.35+.05, 0, .55, 0, .08, G); T(m, (s*1.35, .48, .06), (s*1.35, .12, .6), .055, .055)
    for y in (.55, 1.1, 1.78): H(m, -1.4, 1.4, .06, .13, y-.045, y+.045, G)
    MAU = [('LdVaiDo', 'LdBao'), ('LdVaiXanh', 'LdVaiVang'), ('LdVaiLuc', 'LdBao'), ('LdVaiDo', 'LdVaiDen'), ('LdVaiVang', 'LdVaiDo')]
    for i, (u, y, vo) in enumerate(((-.9, 1.42, 0), (0, 1.42, 1), (.9, 1.42, 0), (-.45, .72, 1), (.47, .70, 0))): khien(m, (u, .165, y), (R.normal(0, .02), 1, .05), MAU[i], vo=bool(vo), k=i)
    khien(m, (.95, .62, .02), (.03, -.02, 1), MAU[3][::-1], vo=True, k=7); m.ucx.append(hop8(-1.42, 1.42, 0, .5, 0, 1.95))
def ruong(m, day_=True, do=False):
    """rương sồi nẹp sắt mở nắp, đầy tiền và đồ quý"""
    n0 = len(m.V); a, d, h = .52, .60, .42
    for v in (.06, .06+d-.035): H(m, -a, a, v, v+.035, .06, h, VAN, .006)
    for s in (-1, 1): H(m, s*a-.018, s*a+.018, .06, .06+d, 0, h, G)
    H(m, -a, a, .06, .06+d, .06, .09, VAN); [H(m, u-.025, u+.025, .06+d-.002, .06+d+.008, .05, h+.004, SAT, .002) for u in (-.36, 0, .36)]; [H(m, u-.025, u+.025, .052, .062, .05, h, SAT, .002) for u in (-.36, .36)]; H(m, -.05, .05, .06+d+.006, .06+d+.014, h-.14, h-.02, SAT, .003)
    N = lambda r, t, e: (e, .085-r*s_(t)*0+r*c_(t), h+.02+r*s_(t))      # nắp cong mở ngửa quanh bản lề sau
    for i in range(7):
        t0, t1 = pi*i/7, pi*(i+1)/7; Q = lambda t, r: (.0+(.03-.0)+r*s_(t)*.62-.21*0, h+.31-r*c_(t)); m.vat(np.array([(u, *(lambda z: (max(.003, .20-z[0]), z[1]))(Q(t, r))) for u in (-a, a) for t in (t0, t1) for r in (.27, .30)]), VAN, b=.004, mau=go(.1))
    [m.ong([(u, max(.004, .175-.305*s_(t)*.62), h+.31-.305*c_(t)) for t in np.linspace(.05, pi-.05, 11)], .014, SAT, 5, det=.4) for u in (-.36, .36)]
    f = lambda u, v: .30+.10*c_(u*2.6)*c_((v-.36)*4)+.015*s_(u*31)*s_(v*29)
    if day_: m.mat(lambda p, q: (lambda u, v: (u, v, f(u, v)))(-a+.02+(2*a-.04)*p, .09+(d-.07)*q), 20, 14, VG, o=.5, mau=(0, .25, .8, .4)); rai_xu(m, 210, lambda: (lambda u, v: (u, v, f(u, v)+.003))(R.uniform(-a+.05, a-.05), R.uniform(.12, .06+d-.06))); tron(m, (-.22, .34, .38), [(.001, 0), (.035, .0), (.012, .03), (.012, .07), (.045, .10), (.052, .16), (.044, .16), (.001, .10)], VG, 14, truc=(.3, .2, .9)); m.ong([(.2+.055*c_(t), .36+.055*s_(t), .425+.02*s_(t)) for t in np.linspace(0, 5.6, 15)], [.004]+[.011]*13+[.004], VG, 7); [tron(m, (u, v, .405), [(.001, -.012), (.016, 0), (.001, .012)], vl, 6) for u, v, vl in ((.05, .45, 'LdVaiDo'), (-.05, .25, 'LdVaiXanh'), (.32, .28, 'LdVaiLuc'))]
    if do:
        for i in range(n0, len(m.V)): V = m.V[i]; V = V-[0, .66, 0]; t = 1.35; m.V[i] = np.column_stack([V[:, 0], V[:, 1]*c_(t)+V[:, 2]*s_(t), -V[:, 1]*s_(t)+V[:, 2]*c_(t)])
        k = min(v[:, 2].min() for v in m.V); k2 = min(v[:, 1].min() for v in m.V); m.V = [v-[0, k2, k] for v in m.V]; e = max(v[:, 1].max() for v in m.V); m.mat(lambda p, q: (.42*p*c_(pi*q)*1.1, e-.36+.55*p*s_(pi*q)+.02, .10*(1-p)**1.3+.004), 9, 20, VG, o=.5, mau=(0, .25, .8, .4)); rai_xu(m, 330, lambda: (lambda r, t: (1.1*r*c_(t)*.62, e-.34+r*s_(t)*.85, max(.004, .10*(1-min(1, r/.55))**1.3+.006)))(abs(R.normal(0, .42)), R.uniform(.1, pi-.1)), nghieng=.12); V = np.concatenate(m.V); m.ucx.append(hop8(-a, a, 0, e-.3, 0, .55))
    else: m.ucx.append(hop8(-a-.02, a+.02, .02, .69, 0, .95))
def dong_xu(m): rai_xu(m, 260, lambda: (lambda r, t: (r*c_(t), r*s_(t)*.7, .003+.02*max(0, 1-r/.25)*R.random()))(abs(R.normal(0, .30)), R.uniform(0, 2*pi)), nghieng=.08); tron(m, (.22, .1, .035), [(.001, 0), (.05, .01), (.075, .05), (.07, .05), (.045, .014), (.001, .01)], VG, 14, truc=(.5, .2, .4)); nem(m, (-.18, .12, 0), .20, .16, .10, 'LdDaThuoc', n=9, xep=.012)
# ------------------------------------------------------------ ghế cao, tủ sách
def ghe_cao(m):
    """ghế dài có lưng của chủ nhà (sum, chi): trụ đầu thú, đệm đỏ"""
    for u in (-.72, .72): H(m, u-.05, u+.05, .03, .13, 0, 1.5, CH, .012, TET); dau_thu(m, (u, .08, 1.48), 1.1, 1); H(m, u-.04, u+.04, .55, .63, 0, .78, CH, .01, TET); H(m, u-.04, u+.04, .08, .66, .74, .80, CH, .012, None)
    H(m, -.70, .70, .06, .62, .40, .45, CH, .01, None); [H(m, -.68+i*.4533, -.68+(i+1)*.4533-.012, .06, .10, .55, 1.36, CH, .01, TAM) for i in range(3)]; H(m, -.70, .70, .05, .11, 1.36, 1.44, CH, .012, None); [H(m, -.68+i*.4533, -.68+(i+1)*.4533-.012, .58, .605, .08, .39, CH, .008, TAM) for i in range(3)]; nem(m, (0, .36, .45), .46, 1.3, .10, 'LdDaDo', n=12); m.ucx += [hop8(-.77, .77, 0, .66, 0, .8), hop8(-.77, .77, 0, .14, .8, 1.5)]
def ke_sach(m):
    """tủ sách chép tay và cuộn da, một tầng gãy, sách rơi"""
    for u in (-.75, .75): H(m, u-.03, u+.03, .02, .40, 0, 2.0, CH, .008, None)
    H(m, -.78, .78, .0, .03, 0, 2.0, VAN, .006); H(m, -.80, .80, .0, .43, 2.0, 2.06, CH, .01, None)
    for k, y in enumerate((.12, .58, 1.04, 1.50)):
        if k == 2: m.vat(np.array([(u, v, y-.30*(u > 0)*.9+d) for u in (-.72, .72) for v in (.03, .39) for d in (0, .03)]), G, b=.006, mau=go()); nghi = lambda u: y+.03-.135*(u+.72)/.72*.98
        else: H(m, -.72, .72, .03, .39, y, y+.03, G); nghi = lambda u: y+.03
        x = -.68
        while x < (.6 if k != 2 else -.2):
            w = R.uniform(.05, .10); h = R.uniform(.24, .34); vl = ('LdDaThuoc', 'LdDaDo', 'LdVaiNau', 'LdVaiXanh', 'LdVaiLuc')[int(R.integers(5))]; yy = nghi(x+w)
            if R.random() < .28: [m.ong([(x+.03+.0*j, .06, yy+.028+.05*j), (x+.03, .37, yy+.028+.05*j)], .024, DAY, 8, mau=(0, .1, 1, float(R.uniform()))) for j in range(3)]; x += .085; continue
            H(m, x, x+w, .08, .33, yy, yy+h, vl, .006, mau=(0, .1, 1, float(R.uniform()))); H(m, x+.007, x+w-.007, .10, .336, yy+.008, yy+h-.008, DAY, .003); [H(m, x-.002, x+w+.002, .325, .34, yy+h*t, yy+h*t+.012, VG, .002) for t in (.2, .75) if R.random() < .5]; x += w+R.uniform(.004, .05)*(1 if R.random() < .8 else 4)
    for u, v, t, vl in ((.35, .62, .4, 'LdDaDo'), (.05, .80, 1.3, 'LdDaThuoc'), (-.45, .66, 2.3, 'LdVaiXanh')):
        c, s = c_(t), s_(t); Q = lambda a0, a1, b0, b1, y0, y1: np.array([(u+a*c-b*s, v+a*s+b*c, y) for a in (a0, a1) for b in (b0, b1) for y in (y0, y1)]); m.vat(Q(-.11, .11, -.15, .15, 0, .012), vl, b=.003); m.vat(Q(-.10, .105, -.14, .14, .012, .06), DAY, b=.004); m.vat(Q(-.11, .11, -.15, .15, .06, .072), vl, b=.003)
    m.ucx.append(hop8(-.8, .8, 0, .43, 0, 2.06))
VE = dict(GiuongVua=giuong_vua, GiuongBa=giuong_ba, NoiEm=noi_em, BanGuong=ban_guong, KhungDet=khung_det, BonTam=bon_tam, LoSuoi=lo_suoi, XienQuay=xien_quay, KeThung=ke_thung, BanCo=ban_co, BanViet=ban_viet, KeSach=ke_sach, BanBanDo=ban_ban_do, DanLia=dan_lia, BanTho=ban_tho, HomThanh=hom_thanh, ThamTuong_A=lambda m: tham_tuong(m, 'A'), ThamTuong_B=lambda m: tham_tuong(m, 'B'), ThamGau=tham_gau, VongNen=vong_nen, VongNenRoi=lambda m: vong_nen(m, True), GiaGiap=gia_giap, GiaKiem=gia_kiem, TuongKhien=tuong_khien, RuongVang=ruong, RuongDo=lambda m: ruong(m, True, True), DongXu=dong_xu, GheCao=ghe_cao)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; ra = next((x[3:] for x in a if x.startswith('ra=')), None); chon = [x for x in a if '=' not in x]
    if ra: d00_lib.FBX = ra.rstrip('/')+'/'
    for n, f in VE.items():
        if chon and n not in chon: continue
        R = np.random.default_rng(sum(map(ord, n))*7); m = Luoi('SM_LauDai_'+n); f(m); q = xuat(m, 'LauDaiDo'); print('DO', n, q['tam_giac'], q['ucx'], q['hop'], q['slot'], flush=True)
