# -*- coding: utf-8 -*-
"""D04: phần vỏ không phải tường: sàn, mái, cầu thang, bệ, cột, ban công, sân thượng, kính, ngai. Va chạm lấy nguyên từ d02_khoi_tho.bo_phan().
blender -b --factory-startup --python-exit-code 1 -P d04_vo.py [-- tên ...]   -> fbx/LauDai/"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from d00_lib import *; import d02_khoi_tho as D2
R = np.random.default_rng(1016); chon = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
go = lambda ch=0., reu=.05: (reu, ch, float(R.uniform(.75, 1)), float(R.uniform()))
def gan_lo(t, u, v): return min([math.hypot(u-a, v-b)-r for tt, a, b, r in L.LO_SAN if tt == t] or [99])
# ---------------------------------------------------------------- sàn
def san(t):
    m = Luoi('SM_LauDai_San_%d' % t); y = L.TANG[t]; ds = san_o(t)
    if t == 0:
        for a, b, c, d in ds:
            nu, nv = max(1, round((b-a)/1.)), max(1, round((d-c)/1.)); m.mat(lambda i, j: (a+(b-a)*i, c+(d-c)*j, y), nu, nv, 'LangDaLat', uv=(a/2, c/2, b/2, d/2), mau=lambda i, j: (0, float(np.clip(.25+.5*math.sin(i*31+j*17+a)*math.sin(j*23+c), 0, .6)), float(R.uniform(.7, 1)), .5))
        for p, q, w in (((0, -.68, 0), (0, -1.7, -.2), 5.), ((-22.6, 13, 0), (-24.2, 13, -.2), 3.8)): m.vat(dai8(p, q, w, .6), 'CastleTrim', b=.03, mau=(.3, .3, .5, .2), o=4.)
        return m
    if t == 5:      # sân thượng: đá lát dày trên xà
        for a, b, c, d in ds:
            for i in range(max(1, round((b-a)/.9))):
                w = (b-a)/max(1, round((b-a)/.9)); n = max(1, round((d-c)/.62)) if d-c > .45 else 1
                for j in range(n): h = (d-c)/n; m.vat(hop8(a+i*w+.006, a+(i+1)*w-.006, c+j*h+.006, c+(j+1)*h-.006, y-.13, y-float(R.uniform(0, .012))), 'LangDaLat', b=.012, mau=(float(R.uniform(0, .5)), .15, 1, float(R.uniform())))
    else:
        for a, b, c, d in ds:
            n = max(1, round((d-c)/.31)) if d-c > .45 else 1; w = (d-c)/n
            for j in range(n):
                x = a
                while x < b-.05:
                    e = min(b, x+R.uniform(2.6, 5.2)); e = b if b-e < .9 else e; v = c+(j+.5)*w; p, q = x, e
                    for s in (0, 1):      # đầu ván cạnh lỗ thủng: gãy so le, cháy
                        k = (p, q)[s]
                        if abs(k-(a, b)[s]) < 1e-6 and gan_lo(t, k, v) < .6: z = R.uniform(-.1, .55); p, q = (p-z, q) if s == 0 else (p, q+z)
                    g = gan_lo(t, (p+q)/2, v); m.vat(hop8(p+.005, q-.005, v-w/2+.005, v+w/2-.005, y-.055, y-float(R.uniform(0, .008))), 'LangVanGo', b=.006, mau=go(float(np.clip(1-min(gan_lo(t, p, v), gan_lo(t, q, v))/1.3, 0, .9))))
                    x = e
    for u0, v0, u1, v1, ma in L.san(t):      # xà đỡ, chạy theo v; khoang nào vướng lỗ thì gãy
        n = max(2, round((u1-u0)/1.25)); da = .13 if t == 5 else .055
        for i in range(n):
            u = u0+(i+.5)*(u1-u0)/n; x = v0
            for lo in sorted((b_-math.sqrt(max(0, r*r-(u-a_)**2)), b_+math.sqrt(max(0, r*r-(u-a_)**2))) for tt, a_, b_, r in L.LO_SAN if tt == t and abs(u-a_) < r and u0 <= a_ <= u1 and v0 <= b_ <= v1):
                if lo[0]-x > .3: m.thanh((u, x, y-da-.14), (u, lo[0]+R.uniform(0, .7), y-da-.14-R.uniform(0, .05)), .2, .27, 'LangGoDam', b=.02, mau=go(.55))
                x = lo[1]
            if t == 2 and ma == 'giap' and u > L.RIENG['u1']-.2 and u < L.RIENG['u0']+.2: x = max(x, L.RIENG['v1']+.1)
            if v1-x > .3: m.thanh((u, x-R.uniform(0, .3)*(x > v0), y-da-.14), (u, v1, y-da-.14), .2, .27, 'LangGoDam', b=.02, mau=go(.1))
    return m
# ---------------------------------------------------------------- mái
LO_MAI = {'SW': [(.0, .35, .5, 1.6), (1, .8, .55, 1.)], 'SE': [(0, .55, .45, 1.9), (1, .3, .6, 1.3)], 'W': [(0, .3, .5, 2.2), (1, .72, .55, 1.6), (0, .82, .35, 1.1)], 'E': [(0, .25, .5, 2.), (1, .6, .5, 2.6), (0, .8, .5, 1.5), (1, .15, .6, 1.2)]}
def mai(mm):
    m = Luoi('SM_LauDai_Mai_'+mm[0])
    for k, P in enumerate(mai_doc(mm)):
        A, B, C, D = P; lx, ly = np.linalg.norm(B-A), np.linalg.norm(D-A); ex, ey = (B-A)/lx, (D-A)/ly; n = np.cross(ex, ey); n = n if n[2] > 0 else -n; lo = [(a*lx, b*ly, r) for s, a, b, r in LO_MAI[mm[0]] if s == k]; d = lambda x, y: min([math.hypot(x-a, (y-b)*1.1)-r*(1+.22*math.sin(5*math.atan2(y-b, x-a)+a)+.1*math.sin(11*math.atan2(y-b, x-a))) for a, b, r in lo] or [9]); X = lambda x, y, z=0.: A+ex*x+ey*y+n*z
        nx, ny = round(lx/.36), round(ly/.32); hx, hy = lx/nx, ly/ny
        for j in range(ny):
            for i in range(-1, nx):      # từng viên ngói đá, so le
                x0, x1 = max(0, (i+.5*(j % 2))*hx), min(lx, (i+1+.5*(j % 2))*hx)
                if x1-x0 < .05 or d((x0+x1)/2, (j+.5)*hy) < 0 or R.random() < .012: continue
                z = R.uniform(0, .012); y0, y1 = j*hy-.03, (j+1)*hy+.05; c = (float(np.clip(R.uniform(-.2, .75), 0, 1)), float(np.clip(1-d((x0+x1)/2, (j+.5)*hy)/.8, 0, .8)), 1, float(R.uniform())); g = .004; F = [X(x0+g, y0, .035+z), X(x1-g, y0, .035+z), X(x1-g, y1, .008+z), X(x0+g, y1, .008+z)]; b0 = [F[0]-n*.022, F[1]-n*.022]; u0 = R.uniform(0, 1, 2); q = [u0, u0+[hx/2, 0], u0+[hx/2, hy/2], u0+[0, hy/2]]
                m.them(F+b0, [(0, 1, 2), (0, 2, 3), (4, 5, 1), (4, 1, 0)] if np.cross(F[1]-F[0], F[2]-F[0])@n > 0 else [(2, 1, 0), (3, 2, 0), (1, 5, 4), (0, 1, 4)], [np.array([q[0], q[1], q[2]]), np.array([q[0], q[2], q[3]]), np.array([q[0], q[1], q[1]]), np.array([q[0], q[1], q[0]])] if np.cross(F[1]-F[0], F[2]-F[0])@n > 0 else [np.array([q[2], q[1], q[0]]), np.array([q[3], q[2], q[0]]), np.array([q[1], q[1], q[0]]), np.array([q[0], q[1], q[0]])], 'LangNgoiDa', c)
        for j in range(round(ly/.42)):      # ván lót dưới ngói
            y0 = j*.42; x = 0
            while x < lx-.1:
                e = min(lx, x+R.uniform(1.5, 3.4)); xs = np.arange(x, e+.01, .3); ok = [d(q, y0+.2) > -R.uniform(0, .35) for q in xs]; i = 0
                while i < len(xs):
                    if not ok[i]: i += 1; continue
                    k_ = i
                    while k_+1 < len(xs) and ok[k_+1]: k_ += 1
                    if k_ > i: a_, b_ = xs[i], min(e, xs[k_]); m.vat(np.array([X(p, q, z) for p in (a_+.004, b_-.004) for q in (y0+.004, y0+.416) for z in (-.035, -.005)]), 'LangVanGo', b=.004, mau=go(float(np.clip(1-min(d(a_, y0+.2), d(b_, y0+.2))/1., 0, .9))))
                    i = k_+1
                x = e
        for i in range(round(lx/.95)+1):      # kèo
            x = min(lx-.1, max(.1, i*lx/round(lx/.95))); ys = np.arange(0, ly+.01, .4); i0 = 0; ds_ = [d(x, y) for y in ys]
            if min(ds_) < -.8 and R.random() < .75: a_ = next(q for q, s in enumerate(ds_) if s < -.1); b_ = len(ds_)-next(q for q, s in enumerate(ds_[::-1]) if s < -.1); doan = [(0, ys[a_]+R.uniform(0, .5)), (ys[min(b_, len(ys)-1)]-R.uniform(0, .4), ly)]
            else: doan = [(0, ly)]
            for p, q in doan: q-p > .3 and m.thanh(X(x, p, -.13), X(x, q, -.13), .13, .18, 'LangGoDam', b=.012, mau=go(.5 if len(doan) > 1 else .12))
        dau = X(0, ly, .03), X(lx, ly, .03)
    m.thanh(*dau, .3, .10, 'LangNgoiDa', b=.02, mau=(.5, .1, 1, .5)); _, u0, u1, v0, v1, y0, y1, h = mm; a0, a1, b0, b1 = (u0, u1, v0, v1) if h == 'v' else (v0, v1, u0, u1); n = round((b1-b0)/2.4); W = lambda a, b, y: (a, b, y) if h == 'v' else (b, a, y)
    for i in range(1, n):      # vì kèo: xà ngang, cột vua, chống xiên
        b = b0+i*(b1-b0)/n; c = (a0+a1)/2; e = (a1-a0)/2; f = lambda s, t: W(c+s*e*t, b, y0+(y1-y0)*(1-t)-.3); m.thanh(W(a0, b, y0+.02), W(a1, b, y0+.02), .22, .28, 'LangGoDam', b=.02, mau=go(.15)); m.thanh(W(c, b, y0+.1), W(c, b, y1-.35), .2, .2, 'LangGoDam', b=.02, mau=go(.15)); [m.thanh(W(c, b, y0+.4), f(s, .55), .15, .15, 'LangGoDam', b=.015, mau=go(.15)) for s in (-1, 1)]; [m.thanh(f(s, 1.), f(s, .03), .2, .22, 'LangGoDam', b=.02, mau=go(.15)) for s in (-1, 1)]
    return m
# ---------------------------------------------------------------- cầu thang, lan can
def lancan(m, p, q, cao=.95, cach=.9, buoc=.0):
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm((q-p)[:2]); n = max(1, round(l/cach)); z = np.array([0, 0, 1.])
    for i in range(n+1): a = p+(q-p)*i/n; m.thanh(a, a+z*(cao+.08), .09, .09, 'LangGoDam', b=.012, mau=go(.15))
    for h, w in ((cao, .08), (cao*.5, .055)): m.thanh(p+z*h, q+z*h, w, w, 'LangGoDam', b=.012, mau=go(.15))
def ve_thang(m, tim, v0, v1, y0, y1, w, n, theo='v'):
    """bậc gỗ đặc trên hai dầm; n bậc từ (v0, y0) tới (v1, y1)"""
    s = 1 if v1 > v0 else -1; P = lambda a, b, y: (a, b, y) if theo == 'v' else (b, a, y); d = (v1-v0)/n; h = (y1-y0)/n
    for i in range(n): a, b = v0+i*d, v0+(i+1)*d; y = y0+(i+1)*h-h*.5; p, q = P(tim-w/2+.05, a-s*.03, y-.05), P(tim+w/2-.05, b, y); lo, hi = np.minimum(p, q), np.maximum(p, q); m.vat(hop8(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), 'LangVanGo', b=.008, mau=go(.1)); p, q = P(tim-w/2+.08, b-s*.03, y-h+.0), P(tim+w/2-.08, b, y-.05); lo, hi = np.minimum(p, q), np.maximum(p, q); m.vat(hop8(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), 'LangVanGo', b=.004, mau=go(.3))
    for e in (-1, 1): m.thanh(P(tim+e*(w/2-.03), v0, y0-.08), P(tim+e*(w/2-.03), v1, y1-.08), .08, .30, 'LangGoDam', b=.012, mau=go(.12))
def thang(ma):
    m = Luoi('SM_LauDai_Thang_'+ma); A, B = L.LAN[ma]; T = L.THANG; g = (A[1]+B[0])/2; top = L.R[ma][3]; w = A[1]-A[0]
    for t in range(top):
        y = L.TANG[t]; ve_thang(m, sum(A)/2, T['v0'], T['v1'], y, y+T['giua'], w, 10); ve_thang(m, sum(B)/2, T['v1'], T['v0'], y+T['giua'], y+L.H1, w, 14); c = y+T['giua']; n = 6
        for i in range(n): v = T['v1']+(T['nghi1']+.1-T['v1'])*(i+.5)/n; h = (T['nghi1']+.1-T['v1'])/n; m.vat(hop8(A[0]-.05, B[1]+.05, v-h/2+.004, v+h/2-.004, c-.06, c), 'LangVanGo', b=.006, mau=go(.1))
        for u in (A[0]+.1, g, B[1]-.1): m.thanh((u, T['v1']+.05, c-.18), (u, T['nghi1']+.1, c-.18), .16, .22, 'LangGoDam', b=.015, mau=go(.1)); m.thanh((u, T['v1']+.1, c-.29), (u, T['v1']+.1, y if t == 0 else y+.02), .15, .15, 'LangGoDam', b=.015, mau=go(.1))
        lancan(m, (g, T['v0'], y), (g, T['v1'], c)); lancan(m, (g, T['v1'], c), (g, T['v0'], y+L.H1))
    y = L.TANG[top]; lancan(m, (g, T['v0']+.05, y), (g, T['nghi1'], y), 1.) if ma == 'td' else lancan(m, (A[0], T['v0']+.05, y), (g, T['v0']+.05, y), 1.); return m
def thang_rieng():
    m = Luoi('SM_LauDai_Thang_rieng'); r = L.RIENG; v = (r['v0']+r['v1'])/2; y = L.TANG[r['tang']]; e = r['v1']+.05; ve_thang(m, v, r['u0'], r['u1'], y, y+L.H1, r['v1']-r['v0'], 24, 'u'); lancan(m, (r['u0'], e, y), (r['u1'], e, y+L.H1)); lancan(m, (r['u0']+.15, e, y+L.H1), (r['u1']+.3, e, y+L.H1), 1.); lancan(m, (r['u0']+.15, r['v0'], y+L.H1), (r['u0']+.15, e, y+L.H1), 1.); return m
# ---------------------------------------------------------------- bệ, cột, ban công
def be():
    m = Luoi('SM_LauDai_Be'); T = L.THEM; b, h, nua = T['bac'], T['cao'], T['nua']; DA = (0, .15, 1, .4)
    for i in range(T['n']):
        v, y = T['v0']+i*b, i*h; ve = T['v0']+T['n']*b+.1
        for j in range(4):
            a0, a1 = -nua+j*nua/2, -nua+(j+1)*nua/2; m.vat(hop8(a0+.003, a1-.003, v+.02, v+b+.08 if i < 8 else ve, y+h-.07, y+h), 'LdDaNgai', b=.018, mau=(0, float(R.uniform(0, .3)), 1, float(R.uniform()))); k = (i+j) % 4; u0 = R.uniform()
            m.mat(lambda p, q: (a0+(a1-a0)*p, v+.05, y+(h-.07)*q), 4, 1, 'LdRune', uv=(u0, 1-(k+1)/4, u0+(a1-a0)/1.44, 1-k/4), mau=(0, .1, 1, .5))
        for s in (-1, 1): m.vat(hop8(*sorted((s*nua, s*(nua-.12))), v+.02, ve, y, y+h-.07), 'LdDaNgai', b=.01, mau=DA)
        m.vat(hop8(-nua+.02, nua-.02, v+.008, v+.03, y+h-.052, y+h-.030), 'LdVang', b=.004, mau=(0, .25, 1, .5))
    v1 = T['v0']+T['n']*b; n, k = 9, 4
    for i in range(n):
        for j in range(k): a, w, c, z = -nua+i*2*nua/n, 2*nua/n, v1+j*(27.35-v1)/k, (27.35-v1)/k; m.vat(hop8(a+.004, a+w-.004, c+.004, c+z-.004, L.BE-.08, L.BE), 'LdDaNgai', b=.012, mau=(0, float(R.uniform(0, .35)), 1, float(R.uniform())))
    [m.vat(hop8(*sorted((s*nua, s*(nua-.3))), v1, 27.35, 0, L.BE-.08), 'LdDaNgai', b=.02, mau=DA) for s in (-1, 1)]; return m
def cot():
    m = Luoi('SM_LauDai_Cot')
    for u, v in L.COT:
        gay = (u, v) == L.COT_GAY; cao = 2.6 if gay else 13.6; C = (0, .25, .5, .1); m.vat(hop8(u-.68, u+.68, v-.68, v+.68, 0, .32), 'CastleTrim', b=.04, mau=C, o=4.); m.xoay((u, v, .32), [(.66, 0), (.68, .08), (.62, .16), (.56, .2), (.60, .28), (.56, .36)], 'CastleTrim', 28, mau=C, o=4.); y = .68; i = 0
        while y < cao-.05:
            h = min(.72, cao-y); r = .53*(1-.05*y/14); dx = R.normal(0, .006, 2); gm = R.uniform(0, 6.28); m.xoay((u+dx[0], v+dx[1], y), [(r-.03, 0), (r, .022), (r+.004, h*.5), (r, h-.022), (r-.03, h)], 'CastleTrim', 28, mau=(0, float(R.uniform(.1, .55)), float(R.uniform(.3, .9)), .05), o=4., eo=lambda t, z, g=gm: .012*math.sin(3*t+g)-.05*max(0, math.cos(t-g))**24, g0=gm, g1=gm+2*math.pi); y += h; i += 1
        if gay: m.xoay((u, v, y), [(.50, 0), (.38, .16), (.18, .10), (.001, .22)], 'Rock', 22, mau=(0, .3, .5, .1), o=2., eo=lambda t, z: .22*math.sin(3*t+1)+.12*math.sin(7*t)); continue
        m.xoay((u, v, y), [(.52, 0), (.58, .05), (.52, .1), (.56, .16), (.74, .42)], 'CastleTrim', 28, mau=C, o=4.); m.vat(hop8(u-.78, u+.78, v-.78, v+.78, y+.42, 14.1), 'CastleTrim', b=.03, mau=C, o=4.)
    for v in (3.6, 7.6, 11.6, 15.6): m.thanh((-7.4, v, 13.93), (7.4, v, 13.93), .34, .34, 'LangGoDam', b=.03, mau=go(.3))
    return m
def ban_cong():
    m = Luoi('SM_LauDai_BanCong'); y = L.H1; lancan(m, (-7.25, 3.95, y), (7.25, 3.95, y), 1.05, .5); m.thanh((-7.35, 3.95, y-.2), (7.35, 3.95, y-.2), .26, .32, 'LangGoDam', b=.025, mau=go(.2)); [m.thanh((u, 3.95, y-.4), (u*.86, .75, y-1.7), .16, .18, 'LangGoDam', b=.02, mau=go(.2)) for u in (-5.8, 5.8)]
    for i in range(12): u = -6.6+i*1.2; m.vat(hop8(u-.45, u+.45, 4.09, 4.12, y-.34, y+.02), 'LdGoCham', b=.006, uv=(.505, .1*i % .8, .745, .1*i % .8+.2), mau=(0, .15, 1, .5))
    return m
def san_thuong():
    """rào quanh lỗ thủng (xà gãy), mái tháp thang; tường chắn đá do d04_tuong dựng"""
    m = Luoi('SM_LauDai_SanThuong')
    for t, u, v, r in L.LO_SAN:
        y = L.TANG[t]; a, b, c, d = u-r-.4, u+r+.4, v-r-.4, min(27.2, v+r)
        for (p, q) in (((a-.3, c), (b+.3, c)), ((a, c-.3), (a, d)), ((b, c-.3), (b, d))):
            p, q = np.array(p), np.array(q); l = np.linalg.norm(q-p); n = max(2, round(l/1.7))
            for i in range(n+1): w = p+(q-p)*i/n+R.normal(0, .04, 2); m.thanh((*w, y), (*(w+R.normal(0, .06, 2)), y+R.uniform(.75, 1.05)), .14, .14, 'LangGoDam', b=.015, mau=go(.7))
            for h in (.42, .84): m.thanh((*p, y+h+R.normal(0, .08)), (*q, y+h+R.normal(0, .08)), .13, .16, 'LangGoDam', b=.015, mau=go(.75))
    for h, a, b in ((.45, .3, 7.), (.95, .5, 6.7)): m.thanh((a, .25, 24+h), (b, .1, 24+h+.1), .2, .22, 'LangGoDam', b=.02, mau=go(.8))      # chặn chỗ tường chắn vỡ
    [m.thanh((u, .25, 24), (u+.05, .2, 25.1), .16, .16, 'LangGoDam', b=.015, mau=go(.8)) for u in (.7, 2.7, 4.8, 6.4)]
    P = [(-12.85, -.85), (-7.15, -.85), (-7.15, 8.85), (-12.85, 8.85)]; D = [(-10, 1.6, 31.2), (-10, 6.4, 31.2)]
    F = [[(*P[0], 28.4), (*P[1], 28.4), D[0]], [(*P[2], 28.4), (*P[3], 28.4), D[1]], [(*P[1], 28.4), (*P[2], 28.4), D[1], D[0]], [(*P[3], 28.4), (*P[0], 28.4), D[0], D[1]]]
    for f in F:      # mái bốn dốc lợp đá
        f = np.array(f, float); e = (f[1]-f[0])/np.linalg.norm(f[1]-f[0]); top = f[2:].mean(0) if len(f) == 4 else f[2]; w = top-f[0]; w -= (w@e)*e; H = np.linalg.norm(w); w /= H; n = np.cross(e, w); n = n if n[2] > 0 else -n; l = np.linalg.norm(f[1]-f[0]); xs = [(q-f[0])@e for q in (f[3] if len(f) == 4 else f[2], f[2])]
        for j in range(round(H/.32)):
            s = j*.32/H; x0, x1 = xs[0]*s, l+(xs[1]-l)*s; k = max(1, round((x1-x0)/.36))
            for i in range(k):
                if R.random() < .02: continue
                a_, b_ = x0+(x1-x0)*i/k, x0+(x1-x0)*(i+1)/k; X = lambda x, y, z: f[0]+e*x+w*y+n*z; z = R.uniform(0, .012); m.vat(np.array([X(p, q, r_+z-(.028 if q > j*.32 else 0)) for p in (a_+.004, b_-.004) for q in (j*.32-.03, j*.32+.36) for r_ in (.01, .035)]), 'LangNgoiDa', b=.003, mau=(float(np.clip(R.uniform(-.3, .8), 0, 1)), .05, 1, float(R.uniform())))
        c = f[:2].mean(0)
    b = np.array([[(*q, 28.38) for q in P][i] for i in (0, 1, 2, 3)]); m.mat(lambda i, j: b[0]+(b[1]-b[0])*i+(b[3]-b[0])*j, 1, 1, 'LangVanGo', hai=True, mau=go(.2)); return m
def kinh():
    """năm cửa kính sau ngai: từng mảnh kính sáu cạnh theo nẹp chì của T_LdKinh, vỡ theo mảnh; dưới cùng rụng hết"""
    m = Luoi('SM_LauDai_Kinh'); w, y0, y1 = 1.5, 4.0, 12.6; H = y1-y0
    for i, uc in enumerate((-5.2, -2.6, 0, 2.6, 5.2)):
        r = np.random.default_rng(i+3); lo = [(r.uniform(-.6, .6), r.uniform(y0+.5, y1-1), r.uniform(.3, .75)) for _ in range(4)]+[(r.uniform(-.3, .3), y0-.1, r.uniform(.7, 1.3))]; px, py = w/7.5, H/2048*512/8.6; con = {}
        for j in range(-1, 37):
            for k in range(-1, 9):
                x, y = -w/2+(k+.5*(j % 2))*px, y1-j*py; d = min(math.hypot(x-a, y-b)-c for a, b, c in lo)
                if d < r.normal(0, .10) or r.random() < .035 or y < y0-.05: continue
                a, b = px/2, py*2/3; P = np.array([(x, y+b), (x+a, y+b/2), (x+a, y-b/2), (x, y-b), (x-a, y-b/2), (x-a, y+b/2)])
                if d < .16 and r.random() < .6: P = P[:3+int(r.integers(1, 3))]      # mảnh còn dính nửa
                P[:, 0] = P[:, 0].clip(-w/2, w/2); P[:, 1] = P[:, 1].clip(y0, y1); vo = P[:, 1] > y1-w/2; q = np.hypot(P[:, 0], P[:, 1]-(y1-w/2)); P[vo & (q > w/2)] = (P-[0, y1-w/2])[vo & (q > w/2)]*(w/2/q[vo & (q > w/2)])[:, None]+[0, y1-w/2]
                V = np.column_stack([uc+P[:, 0], np.full(len(P), 28.02)+r.normal(0, .002, len(P)), P[:, 1]]); U = np.column_stack([P[:, 0]/w+.5, 1-(y1-P[:, 1])/H]); T = [(0, t, t+1) for t in range(1, len(P)-1) if abs(np.cross(P[t]-P[0], P[t+1]-P[0])) > 1e-6]; T and m.them(V, T, U[np.array(T)], 'LdKinh', (0, .1, 1, float(r.uniform())))
        [m.thanh((uc-w/2, 28.0, y), (uc+w/2, 28.0, y), .035, .035, 'LangSat', b=.004, mau=(0, .4, .6, .5)) for y in np.arange(y0+.7, y1-.6, 1.05)]; m.thanh((uc, 28.0, y0), (uc, 28.0, y1-.02), .035, .035, 'LangSat', b=.004, mau=(0, .4, .6, .5))
    return m
# ---------------------------------------------------------------- ngai gỗ chạm (theo ảnh chủ dự án gửi)
def ngai():
    m = Luoi('SM_NgaiVang'); u, v, y0 = L.NGAI; G, V_, D_ = 'LdGoCham', 'LdVang', 'LdDaDo'; TAM, TET, TRON = (.0, .0, .5, .5), (.505, 0, .745, 1), (.76, .02, .99, .5); mg = lambda: (0, float(R.uniform(.0, .2)), 1, float(R.uniform())); B = lambda a, b, c, d, e, f, m_=G, uv=TRON, r=.012: m.vat(hop8(u+a, u+b, v+c, v+d, y+e, y+f), m_, b=r, uv=uv, mau=mg())
    for i, (w, a, b, h0, h1) in enumerate(((1.4, -.95, 1., 0, .1), (1.2, -.8, 1., .1, .2))): m.vat(hop8(u-w, u+w, v+a, v+b, y0+h0, y0+h1), 'LdDaNgai', b=.018, mau=(0, .2, 1, .4))
    y = y0+.2; B(-.5, .5, -.30, .48, 0, .40, uv=(.505, 0, .745, .55)); B(-.52, .52, -.33, .48, .40, .46); m.mat(lambda p, q: (u-.48+.96*p, v-.31+.76*q, y+.46+.075*(16*p*(1-p)*q*(1-q))**.4), 14, 14, D_, uv=(0, 0, 1, .9), mau=(.35, .1, 1, .5)); B(-.5, .5, -.325, -.305, .02, .06, V_, None, .004); B(-.5, .5, -.325, -.305, .35, .38, V_, None, .004)
    for s in (-1, 1):      # tay ngai: hộp chạm trên hai trụ, hông có tấm chạm
        a, b = sorted((s*.52, s*.86)); c = s*.69; B(a, b, -.62, .48, .58, .83, uv=TET); B(a-.025, b+.025, -.645, .48, .83, .87); B(a-.02, b+.02, -.64, .48, .54, .58); B(a-.03, b+.03, -.66, .48, 0, .09); m.mat(lambda p, q: (u+a+.02+(b-a-.04)*p, v-.626, y+.60+.21*q), 1, 1, G, uv=(.03, .53, .47, .97), mau=mg()); m.mat(lambda p, q: (u+a+.01+(b-a-.02)*p, v-.60+1.04*q, y+.878), 1, 6, D_, uv=(0, 0, .35, 1), mau=(.1, .1, 1, .5))
        for d in (-.55, .38): m.xoay((u+c, v+d, y+.09), [(.105, 0), (.11, .03), (.075, .06), (.06, .12), (.085, .22), (.075, .32), (.055, .38), (.10, .42), (.105, .45)], G, 16, uv=TET, mau=mg())
        B(*sorted((s*.80, s*.77)), -.46, .32, .1, .54, uv=(0, .27, .5, .73)); m.xoay((u+c, v-.63, y+.705), [(.085, 0), (.085, .014), (.06, .024), (.03, .026), (.001, .045)], V_, 20, truc=(0, -1, 0), mau=(0, .15, 1, .5))
        # trụ lưng, đầu rồng trên đỉnh
        a, b = sorted((s*.62, s*.86)); B(a, b, .46, .72, 0, 4.22, uv=TET, r=.02); B(a-.03, b+.03, .43, .74, 4.22, 4.32); [B(a-.02, b+.02, .44, .73, h, h+.06, V_, None, .008) for h in (.95, 2.05, 3.15)]; t = np.linspace(0, 1, 16); P = [(u+s*(.74+.30*q*q), v+.58-.42*math.sin(q*2.6), y+4.32+.62*math.sin(q*1.9)-.10*q) for q in t]; m.ong(P, .105-.045*t, G, 12, uv=TET, mau=mg()); h = np.array(P[-1]); k = np.array(P[-1])-P[-3]; k /= np.linalg.norm(k); m.ong([h-k*.06, h+k*.05, h+k*.15, h+k*.27, h+k*.30], [.06, .095, .075, .045, .02], G, 12, uv=TRON, mau=mg()); m.ong([h-k*.0+(0, 0, -.05), h+k*.12+(0, 0, -.10), h+k*.22+(0, 0, -.115)], [.045, .035, .012], G, 8, uv=TRON, mau=mg())
        for e in (-1, 1): q = h+k*.07+np.array([e*.055, 0, .055]); m.ong([q, q-k*.10+(e*.02, 0, .10), q-k*.24+(e*.04, 0, .13)], [.022, .015, .003], V_, 7, mau=(0, .1, 1, .5)); m.xoay(q-(0, .01, .03), [(.001, -.018), (.018, 0), (.001, .018)], V_, 8, mau=(0, 0, 1, .5))
        [m.ong([np.array(P[i])+(0, .07, .03), np.array(P[i])+(0, .15, .11)], [.03, .003], V_, 5, mau=(0, .2, 1, .5)) for i in range(3, 15, 2)]
    # lưng: tấm sau, nệm da đỏ, tấm chạm trên, đỉnh vòm
    B(-.64, .64, .56, .70, .4, 3.98, uv=TRON); m.mat(lambda p, q: (u-.53+1.06*p, v+.545-.055*(16*p*(1-p)*q*(1-q))**.35, y+.56+2.10*q), 18, 34, D_, uv=(0, 0, 1.0, 2.), mau=lambda p, q: (float(np.clip(1.25-7*math.hypot((p-.5)*.55, q-.33), 0, 1)), .1, 1, .5)); [B(a, b, .50, .57, .50, 2.72, uv=(.76, 0, .99, 1)) for a, b in ((-.62, -.53), (.53, .62))]; B(-.62, .62, .48, .57, 2.66, 2.80); B(-.62, .62, .47, .56, 2.71, 2.75, V_, None, .005)
    m.mat(lambda p, q: (u-.60+1.2*p, v+.53, y+2.80+1.2*q), 1, 1, G, uv=(.0, .5, .5, 1.), mau=(0, .05, 1, .5)); B(-.62, .62, .47, .57, 3.96, 4.06); r = .62; cy = 4.06
    vo = [(u+r*math.cos(a), y+cy+r*.95*math.sin(a)) for a in np.linspace(math.pi, 0, 25)]
    m.mat(lambda p, q: (u+(2*p-1)*r, v+.53+.0*q, y+cy+q*r*.95*math.sqrt(max(0, 1-(2*p-1)**2))), 24, 6, G, uv=(.02, .51, .48, .75), mau=(0, .05, 1, .5)); m.mat(lambda p, q: (u+(2*p-1)*r, v+.66, y+cy+q*r*.95*math.sqrt(max(0, 1-(2*p-1)**2))), 24, 2, G, uv=TRON, mau=mg(), lat=True)
    for a, b, k, mt, d in ((.0, .085, 1, G, .13), (.10, .045, 1, V_, .05)): m.ong([(u+(r-a+.04)*math.cos(t), v+.58-(.07 if mt == V_ else 0), y+cy+(r-a+.04)*.95*math.sin(t)) for t in np.linspace(math.pi, 0, 25)], b, mt, 10, uv=TET if mt == G else None, mau=(0, .1, 1, .5), det=d/b if False else 1.)
    m.xoay((u, v+.50, y+cy+.24), [(.16, 0), (.16, .02), (.12, .035), (.05, .03), (.001, .06)], V_, 24, truc=(0, -1, 0), mau=(0, .1, 1, .5)); [m.ong([(u+.12*math.cos(t), v+.50, y+cy+.24+.12*math.sin(t)), (u+.27*math.cos(t), v+.49, y+cy+.24+.27*math.sin(t))], [.022, .004], V_, 6, mau=(0, .15, 1, .5)) for t in np.linspace(0, 2*math.pi, 12, endpoint=False) if .27*math.sin(t) > -.2]
    for i, t in enumerate(np.linspace(math.pi*.9, math.pi*.1, 9)): c, s_ = math.cos(t), math.sin(t); h = .16+.12*(1-abs(i-4)/4); m.ong([(u+(r+.1)*c, v+.58, y+cy+(r+.1)*.95*s_), (u+(r+.1+h*.5)*c, v+.58, y+cy+(r+.1+h*.5)*.95*s_), (u+(r+.1+h)*c, v+.58, y+cy+(r+.1+h)*.95*s_)], [.035, .055, .004], G if i % 2 else V_, 8, uv=TRON if i % 2 else None, mau=mg())
    m.V = [p*[.86, 1, 1] for p in m.V]; return m      # bề ngang thu lại cho vừa người ngồi
VE = {**{'SM_LauDai_San_%d' % t: (lambda t=t: san(t)) for t in range(6)}, **{'SM_LauDai_Mai_'+q[0]: (lambda q=q: mai(q)) for q in MAI}, 'SM_LauDai_Thang_tt': lambda: thang('tt'), 'SM_LauDai_Thang_td': lambda: thang('td'), 'SM_LauDai_Thang_rieng': thang_rieng, 'SM_LauDai_Be': be, 'SM_LauDai_Cot': cot, 'SM_LauDai_BanCong': ban_cong, 'SM_LauDai_SanThuong': san_thuong, 'SM_LauDai_Kinh': kinh, 'SM_NgaiVang': ngai}
if __name__ == '__main__':
    VA, bc = D2.bo_phan(), {}
    for n, f in VE.items():
        if chon and n not in chon: continue
        m = f(); m.ucx = VA[n][0] if n in VA else []; bc[n] = xuat(m); print('VO', n, bc[n]['tam_giac'], 'ucx', bc[n]['ucx'], bc[n]['slot'], bc[n]['hop'], flush=True)
    o = DVK+'/kit/reports/LAU_DAI/D04/vo.json'; os.makedirs(os.path.dirname(o), exist_ok=True); cu = json.load(open(o)) if os.path.exists(o) else {}; cu.update(bc); json.dump(cu, open(o, 'w'), indent=1)
