# -*- coding: utf-8 -*-
"""D05, D07, D08: đồ trong sảnh ngai và mảnh vỡ. blender -b --factory-startup --python-exit-code 1 -P d08_sanh.py [-- lưới...]
Lưới: thảm, 10 lá cờ, đống đổ nát (4 cỡ), cột gãy, cánh cửa vỡ, dụng cụ, vũ khí. Vị trí: bo-tri/laudai/sanh.json"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from d00_lib import *
R = np.random.default_rng(1042); LUOI, DAT = {}, []; go = lambda ch=0., reu=0.: (reu, ch, 1, float(R.uniform()))
# ---------------------------------------------------------------- thảm: phủ bậc thềm, rách, cháy, máu khô
def tham():
    m = Luoi('SM_LauDai_Tham'); w, v0, v1 = L.THAM; T = L.THEM; P = [(v0, .012)]; [P.append((v, .012)) for v in np.arange(v0+.25, T['v0']-.02, .25)]
    for i in range(T['n']): a, h = T['v0']+i*T['bac'], (i+1)*T['cao']; P += [(a-.012, h-T['cao']+.014), (a-.014, h+.008), (a+.03, h+.013), (a+T['bac']*.55, h+.011)]
    P += [(v, L.BE+.012) for v in np.arange(T['v0']+T['n']*T['bac']+.1, v1+.01, .25)]; P = np.array(P); cd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; nu, nv = 24, len(P)-1; vet = [(R.uniform(-1.1, 1.1), R.uniform(3, 24), R.uniform(.25, .7)) for _ in range(9)]; rach = [(1.35, 5.2, .55), (-1.4, 9.8, .8), (.5, 14.2, .28), (1.4, 17, .6), (-1.4, 3.2, .4)]; chay = [(1.3, 12, 1.2), (-1.2, 6.5, .9)]
    X = lambda p: (p-.5)*2*w
    def f(p, q): j = min(nv, round(q*nv)); x, (v, y) = X(p), P[j]; g = .018*max(0, math.sin(v*2.1+x*3)*math.sin(v*.9-x*2))**2*(1 if v < T['v0']-.5 else .15); mep = .05*max(0, abs(x)-w*.86)/(w*.14)*max(0, math.sin(v*1.3+x)); return (x+.02*math.sin(v*.8), v, y+g+mep*(v < T['v0']-.5))
    kc = lambda ds, x, v: min(math.hypot(x-a, v-b)-r*(1+.25*math.sin(7*math.atan2(v-b, x-a))) for a, b, r in ds); V = lambda q: P[min(nv, round(q*nv))][0]
    m.mat(f, nu, nv, 'LdTham', mau=lambda p, q: (float(np.clip(.75-kc(vet, X(p), V(q))*2.2, 0, 1)), float(np.clip(.9-kc(chay, X(p), V(q))*1.6-0*p, 0, 1)), 1, .5), thung=lambda p, q: kc(rach, X(p), V(q)) < 0, uv=(0, 0, 1, 1)); n = len(m.UV)-1; m.UV[n] = m.UV[n]*[1, cd[-1]/4]; return m
# ---------------------------------------------------------------- cờ treo: vải rủ, rách, cháy, chém
O_CO = [0, 1, 2, 3, 4, 7, 6, 8, 5, 9]
def co(i, kieu):
    """gốc: chỗ xà cắm vào tường; xà vươn theo +u 2,3 m, cờ rủ xuống 6 m"""
    m = Luoi('SM_LauDai_Co_%d' % i); o = O_CO[i]; c, h = o % 5, o//5; r = np.random.default_rng(i+20); W, H = 1.9, 6.; e = .004; uv = (c*.2+e, 1-(h+1)*.5+e, (c+1)*.2-e*2.2, 1-h*.5-e); k1, k2, k3 = r.uniform(0, 6, 3); m.thanh((-.1, 0, .06), (2.35, 0, .06), .07, .07, 'LangGoDam', b=.02, mau=go(.4 if kieu == 'chay' else .1)); m.xoay((2.35, 0, .06), [(.05, 0), (.06, .03), (.035, .09), (.001, .2)], 'LdVang', 12, truc=(1, 0, 0), mau=(0, .3, 1, .5)); m.thanh((0, 0, -.75), (1.1, 0, .02), .05, .05, 'LangSat', b=.01, mau=(0, .4, 1, .5))
    day_ = lambda p: 5.4+.5*math.sin(p*9+k1)+.35*math.sin(p*23+k2) if kieu != 'lanh' else 6.; lo = [(r.uniform(.15, .85), r.uniform(.25, .85), r.uniform(.05, .13)) for _ in range({'rach': 5, 'chay': 4, 'qua': 3, 'roi': 3}.get(kieu, 0))]
    chem = [(r.uniform(.2, .5), r.uniform(.3, .6), r.uniform(.25, .5)) for _ in range(3)] if kieu in ('chem', 'qua') else []; chay_ = lambda p: .55+.16*math.sin(p*7+k1)+.07*math.sin(p*19+k3)
    def thung(p, q):
        y = q*H
        if y > day_(p) or any(math.hypot((p-a)*W, (q-b)*H*.45) < s*W*(1+.3*math.sin(6*math.atan2(q-b, p-a))) for a, b, s in lo): return True
        if kieu == 'chay' and q > chay_(p): return True
        if kieu == 'roi' and q > .5+.9*abs(p-.2): return True
        return any(a < p < a+s and abs(q-b-(p-a)*.35) < .008+.018*math.sin(math.pi*(p-a)/s) for a, b, s in chem)
    f = lambda p, q: (.2+W*p*(1-.04*q)+.03*math.sin(q*5+k1), .075*math.sin(p*11+k1+q*1.2)*(.15+q)+.10*math.sin(p*4.5+k2-q*2)*q+.05*math.sin(q*7+k3)*q, .02-H*q+(.35*q*max(0, .4-p) if kieu == 'roi' else 0))
    ch = lambda p, q: float(np.clip(1-(chay_(p)-q)*5, 0, 1)) if kieu == 'chay' else float(np.clip(q*.5-.1, 0, .35)); m.mat(f, 72, 220, 'LdCo', uv=(uv[0], uv[3], uv[2], uv[1]), thung=thung, mau=lambda p, q: (float(np.clip(1.1-math.hypot((p-.6)*2, (q-.62)*5), 0, 1)) if kieu in ('chem', 'qua') else 0, ch(p, q), 1, .5)); [m.ong([(.2+W*(j+.5)/7+.035*math.cos(t), .03*math.sin(t)*1.6, .06+.055*math.sin(t)-.02) for t in np.linspace(0, 6.28, 9)], .008, 'LdDaThuoc', 5) for j in range(7)]; return m
def co_dat(i, u, v): """cờ rơi trải trên sàn"""; r = np.random.default_rng(i); m = Luoi('SM_LauDai_CoRoi_%d' % i); o = O_CO[i]; c, h = o % 5, o//5; f = lambda p, q: (1.9*(p-.5)+.12*math.sin(q*8), 4.4*(q-.5), .015+.10*max(0, math.sin(q*13+p*4+i))**3+.08*max(0, math.sin(p*9-q*5))**4); m.mat(f, 24, 56, 'LdCo', uv=(c*.2+.004, 1-h*.5-.004, (c+1)*.2-.009, 1-(h+1)*.5+.1), mau=lambda p, q: (float(np.clip(1.2-4*math.hypot(p-.5, q-.4), 0, 1)), float(np.clip(q*1.4-.7, 0, 1)), 1, .5), thung=lambda p, q: math.hypot(p-.8, (q-.75)*2) < .16 or q > .93+.05*math.sin(p*17)); return m
# ---------------------------------------------------------------- đá vỡ, gỗ gãy
def da(m, c, r, vl='Masonry', det=.8, bui=.35):
    """viên đá xây vỡ: khối hộp méo, vát, sứt góc"""
    s = np.array([R.uniform(.7, 1.35), R.uniform(.55, 1.), R.uniform(.4, .75)*det])*r; P = hop8(-s[0], s[0], -s[1], s[1], -s[2], s[2])*R.uniform(.72, 1., (8, 1)); a, b, g = R.uniform(0, 6.28), R.normal(0, .35), R.normal(0, .35); Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Y = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]]); m.vat(P@(Z@X@Y).T+np.array(c), vl, b=r*.10, mau=(0, bui*float(R.uniform(.3, 1.6)), float(R.uniform(0, 1)), .05), o=4.)
def dong(ten, r, cao, n, go_=6, seed=0):
    """đống đổ nát: lõi thấp + đá xây lăn quanh + ván xà gãy. Va chạm: nón cụt tám cạnh"""
    global R; R = np.random.default_rng(seed+500); m = Luoi(ten); h = lambda d: cao*max(0, 1-(d/r)**1.35); k = [R.uniform(0, 6.28) for _ in range(4)]; bien = lambda g: 1+.16*math.sin(2*g+k[0])+.10*math.sin(5*g+k[1])
    def loi(p, q): g = 2*math.pi*p; d = q*r*bien(g)*.97; return (d*math.cos(g), d*math.sin(g), max(-.05, h(d/bien(g))*.82-.03+.05*r**.3*math.sin(9*g+k[2])*math.sin(q*9)*(q < .95 and q > .05)))
    m.mat(loi, 36, 12, 'Rock', o=2.2, mau=lambda p, q: (0, .55, .4, .1), lat=False)
    for i in range(n): q = R.uniform()**.6; d = q*r*1.08; g = R.uniform(0, 6.28); s = float(np.clip(R.lognormal(-1.75, .42), .07, .42))*(1.15-.5*q); da(m, (d*bien(g)*math.cos(g), d*bien(g)*math.sin(g), h(d)*.85+s*.22), s, 'Masonry' if R.random() < .8 else 'CastleTrim')
    for i in range(n): g = R.uniform(0, 6.28); d = r*R.uniform(.6, 1.45); s = R.uniform(.025, .075); da(m, (d*math.cos(g), d*math.sin(g), max(0, h(d))+s*.35), s, 'Rock')
    for i in range(go_):
        g, d = R.uniform(0, 6.28), R.uniform(0, r*.6); p = np.array([d*math.cos(g), d*math.sin(g), h(d)*.75]); t = R.uniform(0, 6.28); l = R.uniform(.8, 1.9)*min(1.4, r**.5); q = p+l*np.array([math.cos(t), math.sin(t), R.uniform(.0, .55)]); q[2] = max(q[2], h(math.hypot(q[0], q[1]))+.08); (m.thanh(p, q, .17, .2, 'LangGoDam', b=.02, mau=go(.7)) if i % 2 else m.thanh(p, q, .24, .04, 'LangVanGo', b=.006, mau=go(.55)))
    n8 = [(r*.98*math.cos(a), r*.98*math.sin(a)) for a in np.linspace(0, 2*math.pi, 9)[:-1]]; t8 = [(x*.38, y*.38) for x, y in n8]; m.ucx.append(np.array([(x, y, -.1) for x, y in n8]+[(x, y, .05) for x, y in n8]+[(x, y, cao*.78) for x, y in t8])); return m
def cot_do():
    """cột gãy đổ: các tang trống lăn thành hàng theo +u"""
    m = Luoi('SM_LauDai_CotDo'); x = 0
    for i, h in enumerate((1.7, 1.5, .75, .72, 1.35)):
        r = .5; m.xoay((x, .12*math.sin(i*2.3), r*.97), [(.001, 0), (r-.05, .01), (r, .05), (r, h-.06), (r-.07, h-.01), (.001, h+.03)], 'CastleTrim', 26, truc=(1, .05*math.sin(i*3), .0), mau=(0, .4, .5, .1), o=4., eo=lambda t, z, i=i: .03*math.sin(3*t+i)-.07*max(0, math.cos(t-i))**16); m.ucx.append(np.array([(x+a, .12*math.sin(i*2.3)+r*.96*math.cos(t), r*.97+r*.96*math.sin(t)) for a in (0, h) for t in np.linspace(0, 2*math.pi, 9)[:-1]])); x += h+R.uniform(.06, .35)
    [da(m, (R.uniform(-.3, x), R.choice([-1, 1])*R.uniform(.5, .9), .06), R.uniform(.05, .16), 'CastleTrim') for _ in range(40)]; return m
def canh_cua(nam):
    """cánh cửa lớn 2,2 x 4,4 m, ván dày đai sắt, bị phá thủng; nam: nằm trên đất, ngược lại đứng (bản lề ở gốc, cánh theo +u)"""
    m = Luoi('SM_LauDai_CanhCua_'+('Do' if nam else 'Treo')); W, H = 2.1, 4.3; q = (lambda x, y, z: (x, y-H/2, .10+z)) if nam else (lambda x, y, z: (x, z, y+.04)); hn = lambda x: H-.9*(1-math.sqrt(max(0, 1-((x-0)/W)**2)))*2
    B = lambda x0, x1, y0, y1, z0, z1, vl, **k: m.vat(np.array([q(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]), vl, **k); lo = (1.25, 1.6, .55)
    for i in range(7):
        x = i*.3; t = hn(x+.15)-R.uniform(0, .03); d = abs(x+.15-lo[0])
        if d < lo[2]: e = math.sqrt(lo[2]**2-d*d); B(x+.004, x+.296, 0, lo[1]-e+R.uniform(-.2, .15), -.035, .035, 'LangVanGo', b=.008, mau=go(.45)); B(x+.004, x+.296, lo[1]+e+R.uniform(-.1, .25), t, -.035, .035, 'LangVanGo', b=.008, mau=go(.35))
        else: B(x+.004, x+.296, 0, t, -.035, .035, 'LangVanGo', b=.008, mau=go(.2))
    for y in (.45, 2.35, 3.35): B(-.02, W-.06, y-.06, y+.06, .035, .05, 'LangSat', b=.004, mau=(0, .3, 1, .5)); B(-.02, W-.06, y-.09, y+.09, -.10, -.035, 'LangGoDam', b=.012, mau=go(.3)); [m.xoay(q(.12+.3*i, y, .05), [(.028, 0), (.022, .012), (.001, .02)], 'LangSat', 8, truc=(0, 0, 1) if nam else (0, 1, 0), mau=(0, .4, 1, .5)) for i in range(7)]
    m.ucx.append(np.array([q(x, y, z) for x in (0, W) for y in (0, H-.4) for z in (-.09, .05)])); return m
# ---------------------------------------------------------------- dụng cụ, vũ khí bổ sung
def cu(ten, f): m = Luoi(ten); f(m); return m
def bua(m): m.ong([(0, -.42, .05), (0, .42, .05)], .02, 'LangGoDam', 8, mau=go()); m.vat(hop8(-.11, .11, .36, .48, .0, .11), 'LangSat', b=.012, mau=(0, .2, 1, .5))
def xa_beng(m): m.ong([(0, -.62, .02), (0, .45, .02), (0, .56, .035), (0, .63, .08)], [.016, .016, .015, .009], 'LangSat', 7, mau=(0, .3, 1, .5))
def duoc(m): m.ong([(0, -.35, .03), (0, .25, .035)], [.018, .024], 'LangGoDam', 7, mau=go(.3)); m.ong([(0, .2, .035), (0, .28, .045), (0, .42, .045), (0, .47, .04)], [.03, .05, .045, .012], 'LdVaiDen', 10, mau=(0, 1, 1, .5))
def xo(m): m.xoay((0, 0, .16), [(.001, -.15), (.13, -.15), (.13, -.16), (.165, .14), (.155, .14), (.12, -.13), (.001, -.13)], 'LangVanGo', 18, truc=(1, .2, .12), mau=go(.1)); [m.xoay((0, 0, .16), [(.139+.02*k, a), (.142+.02*k, a+.02)], 'LangSat', 18, truc=(1, .2, .12), mau=(0, .3, 1, .5)) for k, a in ((0, -.1), (1, .07))]
def moc(m):
    [m.ong([(0, 0, .05), (.09*math.cos(a), .10+.02*math.sin(a), .05+.07*math.sin(a)), (.16*math.cos(a), .02, .05+.11*abs(math.sin(a))), (.15*math.cos(a), -.07, .05+.1*abs(math.sin(a)))], [.013, .012, .010, .003], 'LangSat', 6, mau=(0, .3, 1, .5)) for a in (0, 2.1, 4.2)]; t = np.linspace(0, 1, 90); m.ong([((.12+.16*q)*math.cos(q*26)+.05, -.55+(.12+.16*q)*math.sin(q*26), .015+.035*abs(math.sin(q*13))) for q in t], .011, 'LdBao', 6)
def riu(m): m.ong([(0, -.4, .02), (.01, .4, .025)], [.016, .018], 'LangGoDam', 7, mau=go()); P = [(.0, .30), (.0, .38), (.10, .39), (.17, .47), (.185, .33), (.165, .20), (.09, .28)]; V = [(x, y, z) for z in (.012, .036) for x, y in P]; n = 7; V = np.array([(x, y, .024+(z-.024)*(1 if x < .05 else .5 if x < .12 else .12)) for x, y, z in V]); T = [(0, i, i+1) for i in range(1, n-1)]; T = [(b, a, c) for a, b, c in T]+[(a+n, b+n, c+n) for b, a, c in [(q[1], q[0], q[2]) for q in T]]+[t for i in range(n) for t in ((i, (i+1) % n, (i+1) % n+n), (i, (i+1) % n+n, i+n))]; T = np.array(T); m.them(V, T, V[T][:, :, :2]*2, 'LangSat', (0, .2, 1, .7)); m.them(V, T[:, ::-1], V[T[:, ::-1]][:, :, :2]*2, 'LangSat', (0, .2, 1, .7))
def kiem_(m): import d06_nguoi as D6; D6.kiem(m, (0, -.33, .035), (0, 1, -.03), (1, 0, .05), .80)
def dao_seax(m): m.ong([(0, -.16, .015), (0, -.02, .015)], .013, 'LangGoDam', 7, det=.8, mau=go()); P = np.array([(-.014, 0), (.014, 0), (.016, .22), (-.014, .33)]); V = np.r_[np.c_[P, np.full(4, .013)], np.c_[P*[.4, 1], np.full(4, .019)]]; T = np.array([(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]); m.them(V, T, V[T][:, :, :2]*2, 'LangSat', (0, .2, 1, .7)); m.them(V, T[:, ::-1], V[T[:, ::-1]][:, :, :2]*2, 'LangSat', (0, .2, 1, .7))
def giao(m, gay=False): l = 1.1 if gay else 1.9; m.ong([(0, -l*.55, .02), (0, l*.45, .02)], .0155, 'LangGoDam', 7, mau=go(.05)); m.ong([(0, l*.45, .02), (0, l*.45+.10, .02), (0, l*.45+.15, .02), (0, l*.45+.22, .02), (0, l*.45+.38, .02)], [.017, .012, .013, .032, .002], 'LangSat', 8, det=.28, mau=(0, .25, 1, .6))
def ten_(m): [m.ong([(x, y-.35, z), (x+dx, y+.35, z+.004)], .0045, 'LangGoDam', 5, mau=go()) or m.ong([(x+dx, y+.35, z+.004), (x+dx*1.05, y+.375, z+.004), (x+dx*1.1, y+.41, z+.004)], [.005, .010, .001], 'LangSat', 5, mau=(0, .2, 1, .5)) or [m.mat(lambda p, q, a=a: (x+.022*p*math.cos(a), y-.34+.12*q-.02*p, z+.022*p*math.sin(a)), 1, 1, 'LdVai', hai=False) for a in (.5, 2.6, 4.7)] for x, y, z, dx in ((0, 0, .012, .02), (.09, .1, .012, -.13), (-.12, -.05, .012, .22), (.2, -.15, .013, .1))]
def manh_vun(m): [da(m, (R.normal(0, .55), R.normal(0, .55), .02), R.uniform(.025, .085), 'Masonry' if R.random() < .5 else 'Rock') for _ in range(46)]; [m.thanh((x, y, .02), (x+R.normal(0, .3), y+R.normal(0, .3), .05), .06, .02, 'LangVanGo', b=.003, mau=go(.5)) for x, y in R.normal(0, .5, (6, 2))]
def vai_vun(m): m.mat(lambda p, q: (.9*(p-.5)+.1*math.sin(q*6), .7*(q-.5), .012+.07*max(0, math.sin(p*9+q*4))**3+.05*max(0, math.sin(q*11-p*3))**3), 16, 12, 'LdVaiDo', mau=lambda p, q: (.5*(p > .4), .4*q, 1, .5), thung=lambda p, q: math.hypot(p-.5, q-.5) > .42+.09*math.sin(7*math.atan2(q-.5, p-.5)))
def kinh_vun(m):
    for _ in range(60): x, y = R.normal(0, .5, 2); g = R.uniform(0, 6.28); s = R.uniform(.02, .07); P = np.array([(x+s*math.cos(g+a)*k, y+s*math.sin(g+a)*k, .008+R.uniform(0, .014)) for a, k in ((0, 1), (2.2, .8), (4.1, 1.1))]); u = np.array([R.uniform(.2, .8), R.uniform(.1, .9)]); m.them(P, [(0, 1, 2)], [u+(P[:, :2]-P[0, :2])/[1.5, 8.6]], 'LdKinh', (0, 0, 1, .5))
def ho_dan(m):
    """hố đá bắn: gờ đất đùn quanh lòng chảo tối, giữa có viên đá tròn vỡ"""
    k = R.uniform(0, 6.28, 3); pr = [(0, .012), (.35, .015), (.62, .05), (.80, .16), (.95, .17), (1.15, .08), (1.45, -.03)]; b = lambda g: 1+.13*math.sin(3*g+k[0])+.07*math.sin(7*g+k[1]); N = len(pr)-1
    def f(p, q): g = 2*math.pi*p; i = min(N-1, int(q*N)); t = q*N-i; r = pr[i][0]*(1-t)+pr[i+1][0]*t; return (r*b(g)*math.cos(g), r*b(g)*math.sin(g), (pr[i][1]*(1-t)+pr[i+1][1]*t)*(1+.35*math.sin(11*g+k[2])*(.3 < q < .95)))
    m.mat(f, 40, 12, 'LangBunTro', mau=lambda p, q: (0, float(np.clip(1-q*1.4, 0, .9)), 1, .5)); [da(m, (a*math.cos(g), a*math.sin(g), .10), R.uniform(.04, .16), 'Rock') for a, g in zip(R.uniform(.5, 1.7, 34), R.uniform(0, 6.28, 34))]
def da_ban(m): m.xoay((0, 0, .21), [(.001, -.22), (.11, -.19), (.19, -.11), (.22, 0), (.19, .11), (.11, .19), (.001, .22)], 'Rock', 16, eo=lambda t, z: .05*math.sin(3*t+z*9), o=1.5, mau=(0, .4, .5, .1)); m.ucx.append(hop8(-.17, .17, -.17, .17, 0, .4))
KIEU = [k for _, _, k in L.CO]
VE = {'SM_LauDai_Tham': tham, **{'SM_LauDai_Co_%d' % i: (lambda i=i: co(i, KIEU[i])) for i in range(10)}, 'SM_LauDai_CoRoi_4': lambda: co_dat(4, 0, 0), 'SM_LauDai_CoRoi_7': lambda: co_dat(7, 0, 0), 'SM_LauDai_CotDo': cot_do, 'SM_LauDai_CanhCua_Do': lambda: canh_cua(True), 'SM_LauDai_CanhCua_Treo': lambda: canh_cua(False), **{'SM_LauDai_Dong_'+k: (lambda k=k, a=a: dong('SM_LauDai_Dong_'+k, *a)) for k, a in dict(A=(1.5, .75, 90, 6, 1), B=(2.1, 1.05, 130, 9, 2), C=(3.6, 1.9, 230, 12, 3), D=(1.2, .5, 60, 4, 4)).items()},
 **{'SM_LauDai_'+n: (lambda n=n, f=f: cu('SM_LauDai_'+n, f)) for n, f in dict(Bua=bua, XaBeng=xa_beng, Duoc=duoc, Xo=xo, Moc=moc, Riu=riu, Kiem=kiem_, Seax=dao_seax, Giao=giao, GiaoGay=lambda m: giao(m, True), Ten=ten_, Vun=manh_vun, VaiVun=vai_vun, KinhVun=kinh_vun, HoDan=ho_dan, DaBan=da_ban).items()}}
if __name__ == '__main__':
    chon = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; bc = {}
    for n, f in VE.items():
        if chon and not any(n == c or (c.endswith('*') and n.startswith(c[:-1])) for c in chon): continue
        R = np.random.default_rng(sum(map(ord, n))); m = f(); m.ten = n; bc[n] = xuat(m, 'LauDaiDo'); print('SANH', n, bc[n]['tam_giac'], bc[n]['ucx'], bc[n]['hop'], flush=True)
