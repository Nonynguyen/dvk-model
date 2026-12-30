# -*- coding: utf-8 -*-
"""L13 (L08 làm lại bằng Painter): bốn bộ texture, chi tiết riêng từng món. Dùng chung cho l13_luoi.py (Blender) và l13_mat_na.py (numpy).
chi_tiet(món, P, N, mat, pid) -> mặt nạ 0..1 theo tọa độ thật của điểm; khóa 'cao' là độ nhô (mét) để dựng lưới nhiều tam giác."""
import os, sys, math
import numpy as np
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
MT = DVK+'/models/moi-truong/'; BC = DVK+'/kit/reports/LANG/L08/painter/'; TAM = os.environ.get('DVK_TAM', '').replace('\\', '/').rstrip('/')+'/'
FBX = MT+'fbx/VillageHero/'; TEX = MT+'textures/Village/T_LangHero'
BO = dict(Go=['ThungRuou', 'ThungGo', 'Ban', 'GheDau', 'GheNguyen'], KimLoaiGom=['De', 'NoiGang', 'ChumNuoc', 'BinhGom', 'BanTho'], VaiDa=['BaoTai', 'YenNgua', 'KhienVo', 'BienHieu'], Thuyen=['Thuyen'])
MON = {m: b for b, ds in BO.items() for m in ds}
LON = {'ThungRuou', 'ThungGo', 'Ban', 'GheNguyen', 'ChumNuoc', 'De', 'BanTho', 'Thuyen'}
def ten(m): return 'SM_Lang_Thuyen' if m == 'Thuyen' else 'SM_LangDo_'+m
def khoa(): return any(os.path.exists(DVK+'/pipeline/ue_final/khoa/'+f) for f in ('canh', 'BUILD'))
# ------------------------------------------------------------ nhiễu
def _h(i, j, k, s):
    n = (i*73856093) ^ (j*19349663) ^ (k*83492791) ^ (s*2654435761 & 0x7fffffff); n = (n ^ (n >> 13))*1274126177 & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff)/32767.5-1
def vn(P, f, s=1):
    """nhiễu giá trị mượt -1..1; f số hoặc 3 hệ số tần số (1/m)"""
    Q = np.asarray(P, float)*np.asarray(f, float)+s*3.17; I = np.floor(Q).astype(np.int64); t = Q-I; t = t*t*(3-2*t); i, j, k = I.T; a, b, c = t.T; r = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): r = r+_h(i+x, j+y, k+z, s)*(a if x else 1-a)*(b if y else 1-b)*(c if z else 1-c)
    return r
def fb(P, f, s=1, n=4): f = np.asarray(f, float); return sum(vn(P, f*2**i, s+i)*.5**i for i in range(n))/1.5
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def o_(x, w, m): return 1-ss(w-m, w+m, np.abs(x))      # dải mềm quanh 0
# ------------------------------------------------------------ đinh: (tâm, pháp tuyến, bán kính)
def thuyen_vo(x, t, sg, d=0):
    """mặt vỏ thuyền, chép đúng công thức vo() trong l07_tran.thuyen, trả tọa độ Blender"""
    r = 1.32*(1-(abs(x)/4.02)**2.4)+.03; c = 1.08+.36*(abs(x)/4)**2.6; a = -.27+.5*(abs(x)/4)**5; g = min(t, 1)*math.pi/2; d += max(0, t-1)*.2; return np.array([sg*(r*math.sin(g)**.62+d), -x, a+(c-a)*(1-math.cos(g)**1.25)])
def dinh(m):
    D = []; A = lambda p, n, r=.007: D.append((np.array(p, float), np.array(n, float)/np.linalg.norm(n), r))
    if m == 'ThungRuou':
        for t, dz in ((.06, 0), (.26, 0), (.74, 0), (.94, 0)):
            R = .29*(1+.18*(1-(2*t-1)**2))+.008
            for g in (1.9, 2.02): A((R*math.cos(g), R*math.sin(g), .9*t), (math.cos(g), math.sin(g), 0), .008)
    if m == 'ThungGo':
        for k in np.linspace(-1, 1, 4):
            z = .55*(.5+.36*k)
            for d in (-.03, .03):
                for a in (-1, 1):
                    for b in (-1, 1): A((a*.31, b*.352, z+d), (a, 0, 0)); A((a*.262, b*.4, z+d), (0, b, 0))
        for i in range(4):
            for y in (-.28, .28):
                for d in (-.03, .03): A((-.31+.62*(i+.5)/4+d, y+d*.3, .59), (0, 0, 1), .0065)
    if m == 'Ban': [A((x+d, y+d*.2, .78), (0, 0, 1), .008) for x in (-.3, -.1, .1, .3) for y in (-.8, .8) for d in (-.05, .05)]
    if m == 'GheNguyen': [A((x+d, y, .45), (0, 0, 1), .0075) for x in (-.05, .125) for y in (-.88, .88) for d in (-.05, .05)]; [A((-.142-.012*i, y, .58+.17*i+d), (1, 0, 0), .006) for i in range(2) for y in (-.88, .88) for d in (-.04, .04)]
    if m == 'Thuyen':
        for sg in (-1, 1):
            for i in range(8):
                t = .1+.9*(i+1)/8-.01
                for x in np.arange(-3.7, 3.75, .37):
                    if sg > 0 and i >= 3 and -.2 < x < 2.2: continue
                    p = thuyen_vo(x, t, sg, .022); q = thuyen_vo(x, t+.02, sg, .022)-thuyen_vo(x, t-.02, sg, .022); w = thuyen_vo(x+.02, t, sg, .022)-thuyen_vo(x-.02, t, sg, .022); n = np.cross(w, q); n = n*np.sign(n[0]*sg); A(p, n, .013)
    return D
def _dinh_mask(m, P, N):
    def gan(C, P, xa):      # điểm gần nhất, chia khúc cho đỡ tốn bộ nhớ (Blender không có scipy)
        d, i = np.full(len(P), np.inf), np.zeros(len(P), int)
        for a in range(0, len(P), 40000): q = P[a:a+40000]; e = (q**2).sum(1)[:, None]-2*q@C.T+(C**2).sum(1); k = e.argmin(1); d[a:a+40000], i[a:a+40000] = np.sqrt(np.maximum(e[np.arange(len(q)), k], 0)), k
        return np.where(d < xa, d, np.inf), i
    D = dinh(m); z = np.zeros(len(P))
    if not D: return z, z
    C = np.array([d[0] for d in D]); Nn = np.array([d[1] for d in D]); R = np.array([d[2] for d in D])
    d, i = gan(C, P, .05); ok = np.isfinite(d); i = np.where(ok, i, 0); dau = np.where(ok, (1-ss(R[i]*.95, R[i]*1.15, d))*((N*Nn[i]).sum(1) > .4), 0)
    # vệt gỉ chảy xuống dưới đinh trên mặt đứng
    k = np.array([1, 1, .10]); d2, i2 = gan((C-[0, 0, .07])*k, P*k, .03); ok = np.isfinite(d2); i2 = np.where(ok, i2, 0); dz = C[i2, 2]-P[:, 2]
    ro = np.where(ok & (dz > -.012), np.clip(1-d2/(R[i2]*1.5), 0, 1)*np.clip(1-dz/.17, 0, 1), 0)*(np.abs(N[:, 2]) < .8)
    if len(d): ro = np.maximum(ro, np.where(np.isfinite(d), np.clip(1-(d-R[i])/(R[i]*1.3), 0, 1)*.55*(dau < .5), 0))
    return dau, ro
# ------------------------------------------------------------ chi tiết từng món
def chi_tiet(m, P, N, mat, pid):
    """mat: mảng tên chất liệu của điểm; pid: số mảnh"""
    x, y, z = P.T; O = np.zeros(len(P)); L = {}; I = lambda *t: np.isin(mat, t).astype(float); up = np.clip(N[:, 2], 0, 1); dung = 1-np.abs(N[:, 2]); g1, g2, g3 = fb(P, 5, 3), fb(P, 17, 7), fb(P, 60, 11, 3)
    dau, ro = _dinh_mask(m, P, N); cao = O.copy()
    go = I('VanGo', 'GoDam', 'GoChay'); L['go'] = go*(1-dau); L['sat'] = np.maximum(I('Sat'), dau); L['nuoc'] = O.copy(); L['chay'] = O.copy(); L['than'] = I('GoChay')*.9; L['vet'] = O.copy(); L['sang'] = O.copy(); L['reu'] = O.copy(); L['sap'] = O.copy(); L['khac'] = O.copy(); L['ro'] = ro
    chan = 1-ss(.0, .13, z+.05*g1+.02*g2)      # chân vật ẩm
    L['nuoc'] = .8*chan
    if m == 'ThungRuou':
        a = np.arctan2(y, x); r = np.hypot(x, y); nap = (z > .8) & (r < .285) & (N[:, 2] > .5)
        # dấu nung trên nắp: vòng tròn, ba khía
        dv = np.abs(np.hypot(x, y)-.115); ba = np.minimum.reduce([np.abs(x*math.cos(t)-y*math.sin(t))+10*np.maximum(0, .02-(x*math.sin(t)+y*math.cos(t)))+10*np.maximum(0, (x*math.sin(t)+y*math.cos(t))-.082) for t in (0, TAU/3, 2*TAU/3)])
        k = np.maximum(o_(dv, .009, .003), o_(ba, .0075, .003))*nap*ss(-.75, -.2, g2+.3*g1); L['khac'] = k; cao -= .0022*k; L['chay'] = np.maximum(L['chay'], .35*np.exp(-(np.maximum(0, np.minimum(dv, ba)-.008)/.018)**2)*nap)
        # rượu rỉ dưới lỗ vòi
        w = .018+.05*np.clip((.45-z)/.45, 0, 1); L['vet'] = o_(y+.01*np.sin(z*19)+.012*g1, w, .02)*ss(.0, .03, .455-z)*(x > .2)*(.65+.35*ss(-.3, .3, vn(P, (60, 60, 3), 5)))*go
        L['chay'] = np.maximum(L['chay'], ss(.15, .75, .75*np.exp(-((a+1.75)/.55)**2)+.65*(z-.55)+.28*g1+.12*g2)*(z > .3))
        # vệt gỉ dưới đai
        for t in (.06, .26, .74, .94): dz = .9*t-.02-z; L['ro'] = np.maximum(L['ro'], .8*ss(.0, .004, dz)*np.clip(1-dz/(.05+.07*np.clip(vn(P, (45, 45, 0), 9)+.35, 0, 1)), 0, 1)*ss(-.25, .5, vn(P, (45, 45, 2), 9))*go*dung)
        L['reu'] = chan*ss(-.2, .5, g1)
    elif m == 'ThungGo':
        c = np.array([.31, .4, .55]); d = np.linalg.norm((P-c)*[1, 1, .8], axis=1); q = ss(.34, .08, d+.10*g1+.05*g2); L['chay'] = q; L['than'] = ss(.55, .85, q+.1*g2); cao -= .004*L['than']*(1+g2)
        # vết nạy cạnh nắp, phía -Y
        for yy, xx in ((-.37, -.31), (.12, -.31)): e = o_(y-yy, .022, .006)*(x < -.27)*ss(.495, .55, z); cao -= .006*e; L['sang'] = np.maximum(L['sang'], .8*e)
        # dấu nung: vòng và chữ thập ở mặt -X
        f = (N[:, 0] < -.6); u, v = y+.02, z-.29; r = np.hypot(u, v); k = np.maximum(o_(r-.085, .007, .0025), np.maximum(o_(u, .006, .0025)*(r < .085), o_(v, .006, .0025)*(r < .085)))*f*ss(-.8, -.1, g2+.3*g1); L['khac'] = k; cao -= .0018*k; L['chay'] = np.maximum(L['chay'], .3*o_(r-.085, .02, .02)*f)
        L['nuoc'] = np.maximum(L['nuoc'], .5*ss(.25, .6, vn(P, (28, 28, 1.6), 4)+.5*(z-.3))*dung); L['reu'] = np.maximum(chan, up*(z > .5)*o_(np.abs(x)-.31+.16, .05, .05))*ss(-.1, .5, g1)
    elif m == 'Ban':
        t = (z > .74)*(N[:, 2] > .5)
        for cx, cy, R in ((.12, -.52, .042), (.19, -.45, .042), (-.2, .3, .046), (.25, .62, .042)): L['vet'] = np.maximum(L['vet'], o_(np.hypot(x-cx, y-cy)-R, .0035, .002)*t*ss(-.5, .1, vn(P, 22, 5)))
        # vết dao băm quanh chỗ ngồi
        rg = np.random.default_rng(5); kn = O.copy()
        for _ in range(46):
            cx, cy = (.12, .15) if rg.random() < .6 else (-.17, -.35); cx, cy = rg.normal(cx, .07), rg.normal(cy, .1); a = rg.normal(.5, .5); l = rg.uniform(.03, .09); u, v = (x-cx)*math.cos(a)+(y-cy)*math.sin(a), -(x-cx)*math.sin(a)+(y-cy)*math.cos(a); kn = np.maximum(kn, o_(v, .0008, .0007)*o_(u, l/2, .01))
        L['khac'] = kn*t*.75; cao -= .0018*kn*t; L['sap'] = ss(.0, .3, .055-np.hypot(x+.05, y-.02)*(1+.35*vn(P, 40, 8))+.0)*0
        d = np.hypot(x+.1, y+.05); w = (d < .038+.013*vn(np.c_[np.arctan2(y+.05, x+.1), d*0, d*0], 1.7, 3)); L['sap'] = (w*t)*1.; cao += .0035*L['sap']*(1-ss(.0, .05, d)*.6)
        L['chay'] = np.maximum(.8*ss(.3, .75, np.exp(-((x-.31)**2+(y+.98)**2)/.045)+.22*g1), .5*np.exp(-((d-.055)/.02)**2)*t*(g2 > -.2)); L['sang'] = t*(.55*np.exp(-((np.abs(x)-.34)/.07)**2))*ss(-.4, .3, g1); L['reu'] = chan*ss(-.1, .5, g1)
        L['vet'] = np.maximum(L['vet'], .6*ss(.2, .5, .75*np.exp(-((x+.22)**2/.012+(y-.62)**2/.03))+.25*g1)*t)
    elif m == 'GheDau':
        t = (z > .43)*(N[:, 2] > .5); r = np.hypot(x-.01, y); L['sang'] = t*np.exp(-(r/.095)**2)*ss(-.8, .0, g1); cao -= .004*np.exp(-(r/.1)**2)*t
        a = np.arctan2(y, x); e = (np.hypot(x, y) > .158)*(z > .41); k = O.copy()
        for i in range(7): k = np.maximum(k, o_((a-.35-.085*i)*.165+(.15*(z-.43) if i != 4 else (z-.43)*2.2), .0018, .0012))
        L['khac'] = k*e; cao -= .003*k*e; L['chay'] = ss(.35, .75, .9*np.exp(-((x+.17)**2+(y-.07)**2)/.03-(z/.16)**2)+.2*g1); L['reu'] = chan*ss(.0, .5, g1); L['vet'] = .7*t*ss(.25, .5, .7*np.exp(-((x-.09)**2+(y-.07)**2)/.0028)+.2*g1)
    elif m == 'GheNguyen':
        s = (z > .43)*(z < .47)*(N[:, 2] > .5); L['sang'] = s*(.35+.65*np.exp(-((np.abs(y)-.45)/.26)**2))*ss(-.5, .4, g1)*.9
        f = (x < -.1)*(z > .5)*(N[:, 0] > .5); hoa = O.copy(); u, v = y, z-.665
        r = np.hypot(u, (z-.75)); th = np.arctan2(z-.75, u); b = (z > .68)*(z < .82)*(x < -.12)*(N[:, 0] > .5); hoa = np.maximum(o_(r-.066, .0035, .002), ((r < .058)*(np.abs(np.cos(3*th)) > .35+8*np.abs(r-.03)))*1.)*b; L['khac'] = hoa*.8; cao -= .003*hoa      # hoa sáu cánh khắc ở ván lưng
        for cy in (-.52, -.44, .7):      # sáp nhỏ giọt trên thanh tựa
            q = o_(y-cy-.006*np.sin(z*90), .012+.01*(z > .93), .004)*(x < -.13)*(z > .87+.05*(cy+.5)); L['sap'] = np.maximum(L['sap'], q)
        cao += .003*L['sap']; L['chay'] = ss(.25, .75, 1.0*np.exp(-((y-.95)/.22)**2)*(.4+z)+.2*g1); L['reu'] = chan*ss(-.2, .4, g1); L['nuoc'] = np.maximum(L['nuoc'], .5*s*ss(.3, .7, fb(P, 3, 21)+.4))
    elif m == 'De':
        t = (z > .835)*(N[:, 2] > .5); L['sang'] = np.maximum(t*(y < .2), (z > .77)*(y > .19)*up)*.95
        rg = np.random.default_rng(2)
        for _ in range(26): cx, cy = rg.uniform(-.07, .07), rg.uniform(-.24, .16); r = np.hypot(x-cx, y-cy); cao -= rg.uniform(.0008, .0018)*np.exp(-(r/rg.uniform(.007, .013))**2)*t
        k = np.maximum(np.abs(x-.03), np.abs(y-.17)) < .011; L['khac'] = k*t*1.; cao -= .012*k*t      # lỗ vuông cắm khuôn
        gt = (mat == 'GoDam')*(z > .49)*up; kn = O.copy()
        for _ in range(16): cx, cy, a = rg.uniform(-.18, .18), rg.uniform(-.2, .2), rg.uniform(0, 3); u, v = (x-cx)*math.cos(a)+(y-cy)*math.sin(a), -(x-cx)*math.sin(a)+(y-cy)*math.cos(a); kn = np.maximum(kn, o_(v, .0015, .001)*o_(u, .03, .008))
        cao -= .004*kn*gt; L['khac'] = np.maximum(L['khac'], kn*gt*.8); L['chay'] = np.maximum(.75*gt*ss(-.25, .4, g2), .5*ss(.3, .55, z+.08*g1)*(mat == 'GoDam')); L['ro'] = np.maximum(ro, .9*(mat == 'GoDam')*dung*np.maximum(ss(.0, .01, .4-z)*np.clip(1-(.4-z)/.12, 0, 1), ss(0, .01, .12-z)*np.clip(1-(.12-z)/.08, 0, 1))*ss(-.2, .5, vn(P, (40, 40, 2), 9))); L['reu'] = chan*ss(-.2, .4, g1)
        L['vet'] = .7*(np.hypot(x, y) < .2)*(mat == 'Sat')*(z < .6)      # vảy sắt đọng dưới chân
    elif m == 'NoiGang':
        r = np.hypot(x, y); trong = ((z > .07)*(((N*np.c_[x, y, 0*z]).sum(1) < 0)*(z > .1) | ((N[:, 2] > .4)*(r < .185)*(z < .33)))).astype(float)
        cao += .0022*o_(x-.0, .0025, .002)*(1-trong)*(z < .34)*(z > .05)      # gờ đúc
        cao += .0018*o_(z-.27, .004, .002)*(1-trong); L['muoi'] = ss(.31, .12, z+.06*g1)*(1-trong); L['vet'] = trong*np.maximum(o_(z-.225-.006*g1, .006, .004), .55*ss(.23, .1, z)*ss(-.4, .4, g2)); b = np.arctan2(y, x); L['cao_vet'] = O
        L['nuoc'] = np.maximum(.7*o_(((b-.6+np.pi) % TAU-np.pi)*r, .013+.02*(.33-z), .012)*(1-trong)*(z > .12), O); L['reu'] = O; L['chay'] = O
        k = o_(np.hypot(((b+2.2+np.pi) % TAU-np.pi)*.2, z-.21)-.03, .003, .002)*(1-trong); cao += .0015*k; L['khac'] = O      # dấu lò đúc nổi
    elif m in ('ChumNuoc', 'BinhGom'):
        a = np.arctan2(y, x); r = np.hypot(x, y); L['gom'] = I('gom_nau', 'gom_xanh'); R0 = {'ChumNuoc': .3, 'BinhGom': .11}[m]; H = {'ChumNuoc': .78, 'BinhGom': .43}[m]; trong = ((N*np.c_[x, y, 0*z]).sum(1) < -.1)*1.
        cao += .0009*R0/.3*np.sin(z*(150 if m == 'ChumNuoc' else 330)+1.5*g1)*(1-.5*trong)
        if m == 'ChumNuoc':
            kv = a-.6-.22*np.sin(z*7)-.09*vn(np.c_[z, z*0, z*0], 28, 4)-.03*vn(np.c_[z, z*0, z*0], 90, 6); nut = o_(kv*r, .0022, .0015)*(z > .22)*(z < .765)*(1-trong); L['khac'] = nut; cao -= .006*nut
            for zz in (.36, .5, .63):      # đinh ghim chì vá chum
                e = (np.abs(kv*r) < .034)*(np.abs(z-zz) < .0065)*(1-trong); h = (np.hypot(np.abs(kv*r)-.034, z-zz) < .011)*(1-trong); L['chi'] = np.maximum(L.get('chi', O), np.maximum(e, h)*1.); cao += .004*np.maximum(e, h)
            song = o_(z-.565-.014*np.sin(a*16), .0035, .002)*(1-trong)+o_(z-.6, .003, .002)*(1-trong)+o_(z-.53, .003, .002)*(1-trong); song = np.clip(song, 0, 1); cao -= .003*song; L['khac'] = np.maximum(L['khac'], .7*song)
            L['vet'] = np.maximum(.9*o_(z-.17-.012*g1, .012, .012), .35*ss(.17, .1, z))*(1-trong)+trong*.7*np.maximum(o_(z-.56, .012, .01), o_(z-.52, .006, .006)); L['men'] = O; L['nuoc'] = np.maximum(.5*chan, .7*ss(.2, .55, vn(P, (14, 14, .9), 6)+.4*(z-.35))*(1-trong)); L['reu'] = np.maximum(chan, up*(z > .7)*.6)*ss(-.3, .3, g1); L['xam'] = I('xam'); L['chay'] = ss(.35, .8, np.exp(-((a+2.3)/.5)**2)*(.35+z)+.2*g1)*.75
        else:
            tay = (np.hypot(x-.13, y) < .05)*(x > .06)*(np.abs(y) < .02); d = .235+.05*np.sin(a*3+1)+.045*np.sin(a*7+2)+.03*np.sin(a*13); L['men'] = np.maximum(ss(-.003, .003, z-d)*(1-trong), trong*(z > .36)); cao += .0014*L['men']
            c = np.linalg.norm(P-[-.05, -.058, .43], axis=1); s = (c < .022+.004*g3)*1.; cao -= .006*ss(.024, .008, c); L['me'] = s; L['men'] *= 1-s      # mẻ miệng
            L['chi'] = O; L['khac'] = .6*(o_(z-.3, .0015, .001)+o_(z-.312, .0015, .001))*(1-trong); L['vet'] = .5*(1-trong)*o_(z-.05-.01*g1, .008, .008); L['chay'] = .8*ss(.3, .8, np.exp(-((a-2.4)/.6)**2)*(1-z)+.2*g1); L['reu'] = O; L['xam'] = O
    elif m == 'BanTho':
        L['da'] = I('Da'); v = I('vai_tho'); L['vai'] = v; f = (N[:, 0] > .6)*(x > .2)*L['da']; r = np.hypot(y, z-.5); th = np.arctan2(z-.5, y)
        k = np.maximum(o_(r-.15, .008, .004), o_(r-.045, .007, .004)); k = np.maximum(k, o_(((th*12/TAU+.5) % 1-.5)*TAU/12*r, .007, .004)*(r > .06)*(r < .135)); k = k*f; L['khac'] = k; cao -= .008*k      # vòng tia khắc
        c = np.linalg.norm(P-[.33, -.78, 1.0], axis=1); s = ss(.17, .1, c+.03*g2)*L['da']; cao -= .02*s; L['me'] = s
        t = up*(z > .97)
        for cx, cy, R in ((.1, .5, .05), (-.05, .58, .035), (.02, -.52, .045), (.14, -.44, .03)): d = np.hypot(x-cx, y-cy); q = (d < R*(1+.3*vn(np.c_[np.arctan2(y-cy, x-cx), 0*d+cx*9, 0*d], 1.6, 3)))*t*L['da']; L['sap'] = np.maximum(L['sap'], q); cao += .006*q*(1-ss(0, R, d)*.7)
        for cy in (.46, .505, -.5): q = o_(y-cy-.004*np.sin(z*70), .007, .003)*(x > .3)*(z > .84+.1*abs(math.sin(cy*50)))*(z < 1.01)*L['da']; L['sap'] = np.maximum(L['sap'], q); cao += .004*q
        L['reu'] = np.maximum(ss(.42, .0, z+.12*g1), .8*up*(z < .2))*ss(-.35, .3, g1)*(1-v)+0; L['nuoc'] = np.maximum(.8*chan, .7*ss(.15, .5, vn(P, (11, 11, .8), 6)+.25)*dung*L['da']); L['chay'] = ss(.4, .8, np.exp(-((y+.75)/.3)**2-((x+.3)/.4)**2)*z+.2*g1)*.7
        L['vien'] = v*np.maximum(o_(np.abs(y)-.262, .008, .002), o_(np.abs(y)-.24, .003, .001)); L['vet'] = v*np.maximum(.8*ss(.15, .3, .5*np.exp(-((x-.12)**2+(y-.1)**2)/.018)+.18*g1)-.45*ss(.3, .42, .5*np.exp(-((x-.12)**2+(y-.1)**2)/.018)+.18*g1), .6*ss(.9, .72, z))
    elif m == 'BaoTai':
        L['bao'] = I('bao_bo', 'day'); a = np.arctan2(y, x); k = o_((((a-.35+np.pi) % TAU-np.pi))*.25+.004*np.sin(z*160), .003, .002)*(z < .6); L['khac'] = k; cao -= .003*k; cao += .0025*o_((((a-.35+np.pi) % TAU-np.pi))*.25, .012, .004)*np.sin(z*300)*(z < .6)      # đường khâu
        cao += .010*np.sin(a*9+3*g1)*ss(.42, .6, z)*(z < .68); u, v = (((a-2.6+np.pi) % TAU-np.pi))*.25, z-.3; q = (np.abs(u+.01*g1) < .06)*(np.abs(v+.12*u) < .05); L['va'] = q*1.; bd = np.minimum(.06-np.abs(u+.01*g1), .05-np.abs(v+.12*u)); cao += .003*q; L['chi_va'] = ((bd > .004)*(bd < .008)*(np.sin((u+v)*420) > -.2))*1.      # miếng vá
        t = o_(np.minimum(np.abs(((a+.9+np.pi) % TAU-np.pi)*.25-.045), np.abs(((a+.9+np.pi) % TAU-np.pi)*.25+.045)), .012, .002)*(z < .56); L['soc'] = t*ss(-.7, .1, g2)      # hai sọc dệt
        L['vet'] = ss(.2, .6, .75*np.exp(-(((a+2.2)/.6)**2+((z-.42)/.13)**2))+.25*g1); L['nuoc'] = np.maximum(1-ss(.05, .24, z+.06*g1), O); L['reu'] = .6*chan*ss(0, .5, g1); L['chay'] = ss(.4, .8, .8*np.exp(-(((a-1.6)/.4)**2+((z-.6)/.12)**2))+.2*g1)
    elif m == 'YenNgua':
        L['da'] = I('da'); L['vai'] = I('vai_do'); u = np.abs(y); t = up*L['da']*(z > .72); L['sang'] = t*np.exp(-((y/.13)**2+(x/.16)**2))*ss(-.7, .1, g1)
        for w in (.245, .235): L['khac'] = np.maximum(L['khac'], o_(u-w+.03*(np.abs(x) > .2), .0012, .001)*L['da']*(z > .5))
        kh = o_(u-.24+.03*(np.abs(x) > .2), .003, .0015)*(np.sin(x*520) > -.2)*L['da']*(z > .5); L['chi_va'] = kh; cao += .0012*kh-.0015*L['khac']; q = o_(np.abs(x)-.13, .0035, .002)*L['da']*(z > .72)*(u < .22); cao -= .004*q; L['khac'] = np.maximum(L['khac'], q)
        cao += .003*L['da']*np.sin(y*40+4*g1)*ss(.1, .26, np.abs(x))*(z > .5); L['soc'] = L['vai']*np.maximum(o_(u-.302, .007, .002), o_(u-.283, .003, .001)); L['chay'] = np.maximum(ss(.45, .8, np.exp(-((x-.3)**2+(y+.3)**2)/.02)+.2*g1), 0); L['than'] = O
        L['nuoc'] = np.maximum(.8*chan, .5*L['vai']*ss(.2, .6, fb(P, 4, 9)+.3)); L['reu'] = chan*ss(0, .5, g1); L['vet'] = .7*L['da']*ss(.35, .6, .6*np.exp(-((x+.2)**2+(y-.1)**2)/.012)+.25*g1)
    elif m == 'KhienVo':
        L['son1'] = I('son_xanh'); L['go'] = np.maximum(L['go'], L['son1'])*(1-L['sat']); r = np.hypot(x, y); tr = (N[:, 2] > .2)*L['son1']; q = ((x*y > 0) ^ (r < 0))*1.; ria = (r > .335)*(r < .36); L['son2'] = tr*np.maximum(q*(r < .335), ria*1.); L['son1'] = tr*(1-L['son2'])
        k = O.copy()
        for cx, cy, an, l, w in ((-.12, -.2, .5, .3, .0035), (.17, -.12, 2.2, .24, .003), (.0, -.3, .1, .2, .0025), (-.23, .0, 1.2, .16, .0035)): u, v = (x-cx)*math.cos(an)+(y-cy)*math.sin(an), -(x-cx)*math.sin(an)+(y-cy)*math.cos(an); k = np.maximum(k, o_(v, w*np.clip(1-(2*u/l)**2, 0, 1)+1e-5, .001)*(np.abs(u) < l/2))
        k = k*(N[:, 2] > .2)*(r < .5); L['khac'] = k; cao -= .007*k*(mat != 'Sat'); L['sang'] = np.clip(.0+k*0, 0, 1); L['vetchem'] = k; lo = np.minimum(np.hypot(x-.2, y+.24), np.hypot(x+.28, y+.1)); s = (lo < .007)*(N[:, 2] > .2); L['khac'] = np.maximum(L['khac'], s); cao -= .012*s
        L['chay'] = ss(.35, .8, .9*ss(-.02, .14, y+.03*g1)*(r < .6)*(.6+.4*g1)+.15*g2); L['than'] = np.maximum(L['than'], ss(.75, 1, L['chay']+.1*g2)); L['nuoc'] = .3+0*O; L['reu'] = ss(.0, .5, g1+.2)*(r > .25)*.7
    elif m == 'BienHieu':
        a = math.radians(38); X, Y, Z = x-.86, y, z+.14; u, v = X*math.cos(-a)-Z*math.sin(-a), X*math.sin(-a)+Z*math.cos(-a)      # hệ của tấm biển, xem thử thì v = trục dọc
        bang = np.isin(mat, ['VanGo', 'son_do']); L['go'] = bang*1.; f = bang*(np.abs(N[:, 1]) > .6); q = np.maximum.reduce([np.abs(u+.29)-.33, np.abs(v+.25)-.225]); vien = ((q > -.045)*(q < -.027))*1.; r = np.hypot(u+.28, v+.27); vong = ((r > .128)*(r < .142))*1.; L['son1'] = f*1.; la = O.copy()
        for sg in (-1, 1): d = np.hypot((u+.28-sg*.215)/.045, (v+.27)/.11); la = np.maximum(la, ((d < 1)*(np.abs(np.sin((v+.27)*70+np.abs(u+.28-sg*.215)*60*1)) > .35))*1.)
        L['son2'] = f*np.clip(vien*(1-(r < .15))+vong+la, 0, 1); L['son1'] = L['son1']*(1-L['son2']); cao += O
        L['nuoc'] = .6*ss(.1, .5, vn(P, (18, 18, 1.4), 6)+.2)*f; L['chay'] = ss(.4, .85, ss(-.35, -.62, u+.08*g1)*(.85+.3*g2)); L['than'] = ss(.7, .95, L['chay']); cao -= .003*L['than']*(1+g2); L['reu'] = .5*ss(.1, .5, g1)*up
        for xs in (-.5, -.04): L['ro'] = np.maximum(L['ro'], .8*bang*o_(u-xs, .03, .012)*ss(-.3, .4, g2))
    elif m == 'Thuyen':
        sgn = np.sign(x); L['go'] = go*(1-dau); X = -y; ngoai = ((N[:, 0]*sgn > .05) | (N[:, 2] < -.35))*(np.abs(x) > .0)*1.; van = go*np.isin(mat, ['VanGo', 'GoChay'])
        ho = np.hypot((y+1.2)/1.5, (z-.9)/1.0); L['chay'] = ss(.25, .8, np.clip(1.15-ho, 0, 1)*(x > -.5)+.28*g1+.1*g2); L['than'] = np.maximum(I('GoChay')*.95, ss(.62, .92, L['chay']+.12*g2)); cao -= .006*L['than']*(1+g2)*.5
        muc = .33+.10*(np.abs(X)/4)**2; L['hacin'] = ngoai*van*ss(.02, -.02, z-muc+.03*g1+.01*g2); L['son1'] = ngoai*van*(z > .78+.30*(np.abs(X)/4)**2.6)*1.; L['son2'] = ngoai*van*(z > .60+.27*(np.abs(X)/4)**2.6)*(1-L['son1'])*(z < 5)
        c = np.hypot(X-3.05, z-(1.0)); r = c/.17; th = np.arctan2(z-1.0, X-3.05); xo = o_(((c/.034-th/TAU) % 1)-.5, .22, .06)*(c < .15); mt_ = ngoai*van*np.maximum(xo, o_(c-.165, .011, .004)); L['mat'] = mt_*1.      # vòng xoắn sơn ở hai bên mũi
        L['vet'] = ngoai*np.maximum(.9*o_(z-muc-.06-.03*g1, .02, .02), .5*o_(z-muc-.16-.04*g1, .012, .02)); L['reu'] = np.maximum(ngoai*ss(muc+.05, muc-.25, z+.1*g1)*ss(-.25, .3, g1), (1-ngoai)*ss(.25, -.1, z+.1*g1)*ss(-.2, .3, g1)); L['nuoc'] = np.maximum((1-ngoai)*ss(.3, .0, z+.08*g1), .7*ngoai*ss(.1, .5, vn(P, (9, 9, .9), 6)+.1)*(z > muc))
        ha = vn(P, 38, 31)*.6+vn(P, 6, 33)*.8; L['ha'] = ngoai*van*(z < muc-.02)*ss(.62, .72, ha); cao += .006*L['ha']; L['ro'] = L['ro']*1.
    # nhãn chung
    L['chay'] = np.clip(L['chay'], 0, 1); L['cao'] = cao; L.pop('cao_vet', None)
    for k in L: L[k] = np.asarray(L[k], float) if k == 'cao' else np.clip(np.asarray(L[k], float), 0, 1)
    return L
TAU = 2*math.pi
