# -*- coding: utf-8 -*-
"""L04/L05: dáng riêng từng nhà. Mỗi hàm nhận túi mảnh g và K (các sự kiện đã đọc từ công thức l02), xử lý phần riêng; mac_dinh() dựng nốt phần còn lại."""
from l04_bo import *
class Doc:
    """Sự kiện của một công thức, phân loại sẵn."""
    def __init__(s, k, b):
        s.k, s.b, s.ev = k, b, k.ev; s.mong = [e for e in s.ev if e['nc'] == 'mong']; s.chan = [e for e in s.ev if e['nc'] == 'chan_cua']; con = [e for e in s.ev if not e['nc']]; s.t = [Tuong(e, b) for e in con if e['loai'] in ('tuong', 'tron') and e['k']]; s.xong = set()
        for l in ('hop', 'xoay', 'dai', 'san', 'thang', 'lan_can', 'keo'): setattr(s, l, [e for e in con if e['loai'] == l])
        s.nhip = [(np.asarray(e['p']['p'], float), np.asarray(e['p']['q'], float)) for e in s.thang]
        for t in s.t:      # tường dưới sàn cao tới sát mặt sàn
            for e in s.san:
                if not t.tron and t.do_ == 0 and abs(t.y0+t.h+.2-e['p']['y']) < .06 and t.h > 1.5: t.h += .15; break
    def tang(s, y): return [t for t in s.t if not t.tron and abs(t.y0-y) < .05]
    def bo(s, *e): s.xong |= {id(x) for x in e}; s.giu = getattr(s, 'giu', [])+list(e)
    def con(s, l): return [e for e in getattr(s, l) if id(e) not in s.xong]
def mac_dinh(g, K, nen_='Da', kieu_tuong=None, lo_kieu='vuong', kieu_so='go', thang_da=False, san_z=True, keo_san=(0, 0), do_=None, chay_san=.35):
    nen(g, K.mong, K.b, nen_); vao = K.b['vao'] > 0
    for t in K.t:
        if id(t) in K.xong: continue
        k = (kieu_tuong and kieu_tuong(t)) or dict(Da='xay', Gach='xay', Vach='khung', Go='van', Mai='van', San='van')[t.m]
        lk = lo_kieu if k == 'xay' else 'vuong'
        if k == 'xay': tuong_xay(g, t, t.m if t.m in ('Da', 'Gach') else 'Da', lk)
        elif k == 'khung': tuong_khung(g, t)
        elif k == 'dat': tuong_dat(g, t)
        elif k == 'go': tuong_go(g, t)
        else: tuong_van(g, t)
        for lo in t.lo:
            g.khoi.append(t.diem((lo[0]+lo[1])/2, lo[3]+.1))
            if lo[2] > 0: cua_so(g, t, lo, kieu_so if k == 'xay' else 'go')
            elif not t.tron and k != 'dat': cua_di(g, t, lo, vao, vom=lk if lk == 'nhon' else 'vuong')
    for e in K.con('san'): san(g, e['p'], K.nhip, dam_z=san_z, keo=keo_san, chay=chay_san)
    for e in K.con('thang'): thang(g, e['p']['p'], e['p']['q'], e['p']['rong'], da=thang_da)
    for e in K.con('lan_can'): lan_can(g, e['p']['P'], e['p']['cao'])
    for e in K.con('hop'):
        p = e['p']; x0, x1, y0, y1, z0, z1 = (p[q] for q in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1')); d = (x1-x0, y1-y0, z1-z0); a = int(np.argmax(d)); c = A_((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)
        if p['m'] in ('Da', 'Gach'): (tru_da(g, x0, x1, y0-.04, y1, z0, z1, p['m'], vo=.5 if y1 > 5 else 0) if a == 1 else g.hop(x0, x1, y0, y1, z0, z1, p['m'], .04))
        elif p['m'] == 'San':      # chiếu nghỉ: ván trên hai thanh, gọn trong khối va chạm
            nn = max(2, round((z1-z0)/.24)); [g.van((x0, y1-.024, z0+(z1-z0)*(i+.5)/nn), (x1, y1-.024, z0+(z1-z0)*(i+.5)/nn), (z1-z0)/nn-.01, .045, 'VanGo', n=2, chay=.35, loai='san') for i in range(nn)]; [g.thanh((x, y1-.08, z0), (x, y1-.08, z1), .1, .09, 'GoDam', n=1, chay=.35, loai='dam') for x in (x0+.06, x1-.06)]
        elif a == 1: h = y1-y0; g.thanh((c[0], y0-.03, c[2]), (c[0], y1, c[2]), d[0], d[2], 'GoDam', n=3, chay=.4, loai='cot')
        else: q = [c.copy(), c.copy()]; q[0][a] -= d[a]/2; q[1][a] += d[a]/2; g.thanh(*q, d[2] if a == 0 else d[0], d[1], 'GoDam', n=3, chay=.4, loai='xa')
    for e in K.con('dai'): p = e['p']; q = A_(0, p['nang']-p['day']/2, 0); g.thanh(A_(*p['p'])+q, A_(*p['q'])+q, p['rong'], p['day'], 'GoDam', n=3, chay=.5, loai='xa')
    for e in K.chan: chan(g, e)
def chan(g, e):
    """Xà đổ chặn cửa, nằm trong hộp va chạm của l02."""
    x, y, z = e['p']['c']; w = e['p']['kt'][0]; dong(g, x, z, w*.42, .42, 'Da', 20, 2)
    for i in range(6): s = 1 if i % 2 else -1; o = g.u(-.22, .22); g.thanh((x-s*w*g.u(.4, .52), g.u(.0, .25), z+o), (x+s*w*g.u(.4, .52), g.u(.8, 1.5), z+o+g.u(-.1, .1)), g.u(.12, .2), g.u(.14, .22), 'GoChay' if i % 3 else 'GoDam', n=3, dau=('gay', 'chay'), chay=.85, loai='xa_do')
def ong_khoi(g, K, e, mat=None, mu=True, vo=.4):
    p = e['p']; K.bo(e); tru_da(g, p['x0'], p['x1'], -.04, p['y1'], p['z0'], p['z1'], mat or p['m'], lop=.34 if (mat or p['m']) == 'Da' else .42, vo=vo); y = p['y1']-1.; g.khoi.append(A_((p['x0']+p['x1'])/2, p['y1'], (p['z0']+p['z1'])/2))
    if mu: o = .09; [g.hop(p['x0']-o*k, p['x1']+o*k, y+.14*i, y+.14*i+.15, p['z0']-o*k, p['z1']+o*k, mat or p['m'], .025, chay=.35, reu=.2, loai='mu') for i, k in enumerate((.6, 1.1))]
def quanan(g, K):
    kq = K.keo[0]['p']; ong_khoi(g, K, next(e for e in K.hop if e['p']['y1'] > 6)); y2 = K.san[0]['p']['y']; tt = K.tang(y2)
    mac_dinh(g, K, keo_san=(.12, .0))
    cot = [e['p'] for e in K.hop if e['p']['m'] == 'Go']; zc = (cot[0]['z0']+cot[0]['z1'])/2; xs = [(p['x0']+p['x1'])/2 for p in cot]; g.thanh((xs[0]-.25, y2-.36, zc), (xs[-1]+.25, y2-.36, zc), .2, .24, 'GoDam', n=8, cong=.015, chay=.35, loai='xa')
    for x in xs:      # chống chéo hai bên cột hành lang
        for s in (-1, 1):
            if xs[0]-.1 < x+s*.6 < xs[-1]+.1: g.thanh((x, y2-1.0, zc), (x+s*.55, y2-.45, zc), .09, .12, 'GoDam', chay=.35, loai='cheo')
    mai_hoi(g, kq, 'VanGo', truoc=[(-.1, .58, -.1, 1.1), (.55, .8, -.1, .45)], sau=[(-.1, .3, -.1, 1.1), (.72, 1.1, .1, .8)], con=(.75, .5), tuong_=tt, noc=.9, hat=3); g.mai_y = (kq['y'], kq['w']/2, .16, kq['x'], kq['z'], False)
    z = kq['z']
    for x in (3.55,): cua_mai_z(g, x, kq, 1.7)
    # xà gác biển hiệu, đầu dầm chạm phố
    g.thanh((-2.4, y2-.5, zc), (-2.4, y2-.5, zc+.95), .1, .13, 'GoDam', chay=.3, loai='bien'); g.thanh((-2.4, y2-1.05, zc), (-2.4, y2-.55, zc+.6), .08, .09, 'GoDam', chay=.3, loai='bien')
    do_nat(g, K.tang(0), 5, 'Da', 3, tranh=[(.4, 6.2, -4.2, -1.9)])
def cua_mai_z(g, x, kq, w):
    """Cửa mái ở mặt trước mái hai dốc nóc dọc x."""
    a = {}; z0, n, y, rh = kq['z'], kq['d']/2, kq['y'], kq['rh']; g_ = g; h0 = 1.35; zt = n*.82; ym = lambda zz: y+rh*(1-zz/n)      # cao mặt mái chính tại zz
    zm = lambda yy: n*(1-(yy-y)/rh)
    for s in (-1, 1):
        X = x+s*w/2; g.thanh((X, ym(zt)-.2, z0+zt), (X, y+h0+.45, z0+zt), .15, .15, 'GoChay', chay=.75, loai='cua_mai'); g.thanh((X, y+h0+.42, z0+zt+.15), (X, y+h0+.42, z0+zm(y+h0+.42)-.25), .13, .15, 'GoChay', chay=.8, loai='cua_mai'); g.thanh((x+s*(w/2+.22), y+h0+.3, z0+zt), (x, y+h0+.45+w*.55, z0+zt), .12, .15, 'GoChay', chay=.8, loai='cua_mai')
    g.thanh((x-w/2-.08, y+h0+.42, z0+zt), (x+w/2+.08, y+h0+.42, z0+zt), .15, .16, 'GoDam', chay=.6, loai='cua_mai'); yk = y+h0+.36+w*.55; g.thanh((x, yk, z0+zt+.2), (x, yk, z0+max(zm(yk), 0)-.2), .12, .15, 'GoChay', chay=.8, loai='cua_mai'); g.thanh((x-w/2, ym(zt)+.12, z0+zt), (x+w/2, ym(zt)+.12, z0+zt), .13, .12, 'GoDam', chay=.6, loai='cua_mai')

def quanruou(g, K):
    g.tk = True
    y2 = K.san[0]['p']['y']; ck = next(e for e in K.hop if e['p']['y1'] > 6); ong_khoi(g, K, ck); kq = K.keo[0]['p']; t3 = K.tang(y2+2.7); canh = [t for t in K.t if t.dau and t.m == 'Gach']
    for t in canh: them_so(t, 3.3, 4.4, .9, (.3, .7))
    for t in t3: K.bo(t); tuong_khung(g, t, bong=.4, chay=.6)
    K.bo(*K.dai); [g.thanh((e['p']['p'][0], y2-.72, 4.3), (e['p']['q'][0], y2-.28, e['p']['q'][2]-.1), .14, .16, 'GoDam', chay=.35, loai='con_son') for e in K.dai]      # chống ban công nằm trên cửa
    mac_dinh(g, K, lo_kieu='cung', keo_san=(.1, .0)); mai_hoi(g, kq, 'Ngoi', truoc=[(-.1, .38, -.1, .85)], sau=[(-.1, .55, -.1, 1.1)], con=(.45, .6), tuong_=t3, noc=.72, hat=5); g.mai_y = (kq['y'], kq['w']/2, .14, kq['x'], kq['z'], True)
    x0, x1, z1 = kq['x']-kq['w']/2, kq['x']+kq['w']/2, kq['z']+kq['d']/2; y3 = y2+2.7; w2 = [t for t in K.tang(y2) if not t.dau]; X0, X1 = min(t.a[0] for t in w2), max(max(t.a[0], t.a[0]+t.e[0]*t.dl) for t in w2); Z0, Z1 = min(t.a[1] for t in w2), max(max(t.a[1], t.a[1]+t.e[1]*t.dl) for t in w2)
    for i, z in enumerate(np.linspace(Z0+.1, Z1, 8)):      # dầm sàn tầng ba cháy trơ
        h = g.co(.35); g.thanh((X0-.2, y3+.06, z), (X1+.2 if not h else X0+(X1-X0)*g.u(.3, .6), y3+.02, z), .16, .22, 'GoChay', n=4, cong=.03, dau=('', 'chay' if h else ''), chay=.85, loai='xa')
    for x in (x0+.1, x1-.1): g.thanh((x, y3-.02, Z1+.05), (x, kq['y']-.05, Z1+.05), .2, .2, 'GoChay', chay=.8, dau=('', ''), loai='cot'); g.thanh((x, kq['y']-.1, Z0), (x, kq['y']-.1, z1), .2, .2, 'GoDam', n=5, chay=.6, loai='xa_doc')
    g.thanh((x0-.05, kq['y']-.05, Z1+.08), (x1+.05, kq['y']-.05, Z1+.08), .2, .22, 'GoDam', n=5, chay=.6, loai='xa_doc'); g.thanh(((x0+x1)/2, kq['y'], Z1+.08), ((x0+x1)/2, kq['y']+kq['rh']-.15, Z1+.08), .17, .17, 'GoChay', chay=.8, loai='cot'); xm = (x0+x1)/2
    for s in (-1, 1): g.thanh((xm+s*(x1-x0)*.27, kq['y'], Z1+.08), (xm+s*(x1-x0)*.27, kq['y']+kq['rh']*.44, Z1+.08), .15, .15, 'GoChay', chay=.8, loai='cot')
    g.thanh((xm-(x1-x0)*.27, kq['y']+kq['rh']*.43, Z1+.08), (xm+(x1-x0)*.27, kq['y']+kq['rh']*.43, Z1+.08), .15, .16, 'GoChay', chay=.75, loai='xa_doc')
    tg = [t for t in K.tang(0) if t.mat == 'f' and not t.dau]; zf = tg[0].a[1]+tg[0].day/2      # con sơn đỡ phần nhô
    for x in np.linspace(X0+.15, X1-.15, 6):
        if abs(x-tg[0].lo[-1 if not tg[0].lo else 0][0]-tg[0].a[0]-.9) > 1.25: g.thanh((x, y2-.95, zf-.05), (x, y2-.3, zf+.42), .13, .15, 'GoDam', chay=.35, loai='con_son')
    ch = canh[0].ch; mai_hoi(g, dict(x=ch['x'], z=ch['z'], w=ch['w'], d=ch['d'], y=ch['h'], rh=ch['dau']+.1, huong='x'), 'Ngoi', truoc=[(-.1, .5, -.1, .7)], sau=[(.3, 1.1, -.1, 1.1)], con=(.6, .6), tuong_=canh, noc=1., hat=9)
    x = ch['x']+1.2; z = ch['z']+ch['d']/2; g.thanh((x, 3.3, z-.1), (x, 3.3, z+1.25), .1, .13, 'GoDam', chay=.35, loai='bien'); g.thanh((x, 2.6, z+.1), (x, 3.25, z+.8), .08, .09, 'GoDam', chay=.35, loai='bien'); [g.thanh((x, 3.27, z+k), (x, 3.05, z+k), .03, .03, 'Sat', n=1, chay=.2, loai='bien') for k in (.45, 1.1)]
    do_nat(g, K.tang(0), 5, 'Gach', 4)
def kho(g, K):
    cot = [e for e in K.hop if e['p']['m'] == 'Go']; K.bo(*cot, *K.dai); thap = [t for t in K.t if t.m == 'Go']; mac_dinh(g, K, lo_kieu='cung'); ch = thap[0].ch; P = {}
    for e in cot: p = e['p']; x, z = (p['x0']+p['x1'])/2, (p['z0']+p['z1'])/2; g.thanh((x, -.03, z), (x+g.u(-.04, .04), p['y1'], z+g.u(-.04, .04)), .3, .3, 'GoChay', n=4, xu=.06, dau=('', 'chay'), chay=.95, loai='cot'); P[(round(x, 2), round(z, 2))] = p['y1']; [g.hop(x-.22, x+.22, -.03, .14, z-.22, z+.22, 'Da', .03, chay=.3, loai='mu')]
    ds = sorted(P)
    for (x, z), h in P.items():      # xà còn nối giữa hai cột, chống chéo
        for (x2, z2), h2 in P.items():
            if (0 < x2-x < 3.2 and z == z2) or (x == x2 and z2 > z): m = min(h, h2); (m > 2.9) and (g.thanh((x, m-.35, z), (x2, m-.35, z2), .2, .24, 'GoChay', n=4, cong=.05, chay=.9, loai='xa'), z == z2 and g.thanh((x, m-1.1, z), (x+.7, m-.42, z), .12, .14, 'GoChay', chay=.9, loai='cheo'))
        if h > 3.4: g.thanh((x, h-.5, z), (x+g.u(-.9, .9), h-.25, z+g.u(.8, 1.4)*(1 if z < 0 else -1)), .17, .2, 'GoChay', dau=('', 'chay'), chay=.95, loai='rui')
    y = ch['h']; mai_hoi(g, dict(x=ch['x'], z=ch['z'], w=ch['w'], d=ch['d'], y=y, rh=ch['dau']+.15, huong='z'), 'VanGo', truoc=[(-.1, 1.1, -.1, .55)], sau=[(.45, 1.1, -.1, 1.1)], con=(.7, .6), ov=.45, tuong_=thap, noc=1., hat=4, tran=.45)
    zf = ch['z']+ch['d']/2; x = ch['x']; g.thanh((x, y-.35, zf-1.6), (x, y+.05, zf+2.5), .26, .3, 'GoDam', n=4, chay=.5, loai='can_cau'); g.thanh((x, y-2.5, zf+.05), (x, y-.25, zf+1.7), .18, .2, 'GoDam', chay=.5, loai='can_cau')
    for z in (zf-1.5, zf-.02): g.thanh((x-ch['w']/2, y-.55, z), (x+ch['w']/2, y-.55, z), .18, .2, 'GoDam', chay=.5, loai='xa_doc')
    g.cot((x-.2, y-.17, zf+2.25), (x+.2, y-.17, zf+2.25), .17, 'Sat', canh=10, n=1, chay=.2, loai='rong_roc'); g.cot((x, y-.17, zf+2.36), (x+.01, y-2., zf+2.38), .018, 'Sat', canh=5, n=2, chay=.2, loai='xich'); g.thanh((x, y-2.0, zf+2.26), (x, y-2.0, zf+2.46), .05, .12, 'Sat', n=1, chay=.2, loai='xich')
    R, cy, cz = 1.05, 4.5, ch['z']-.05; k = 14      # bánh xe đạp chân
    for s in (-.42, .42):
        q = [A_(x+s, cy+R*math.sin(2*math.pi*i/k), cz+R*math.cos(2*math.pi*i/k)) for i in range(k+1)]; [g.thanh(a+(a-b)*.04, b+(b-a)*.04, .07, .14, 'GoDam', up=tuple(dv((a+b)/2-A_(x+s, cy, cz))), n=1, chay=.5, loai='banh') for a, b in zip(q, q[1:])]; [g.thanh((x+s, cy-R*math.sin(a), cz-R*math.cos(a)), (x+s, cy+R*math.sin(a), cz+R*math.cos(a)), .07, .1, 'GoDam', up=(1, 0, 0), n=1, chay=.5, loai='banh') for a in (.3, 1.35, 2.4)]
    for i in range(k): a = 2*math.pi*(i+.5)/k; g.co(.75) and g.van((x-.5, cy+R*.96*math.sin(a), cz+R*.96*math.cos(a)), (x+.5, cy+R*.96*math.sin(a), cz+R*.96*math.cos(a)), .3, .035, 'VanGo', up=(0, math.sin(a), math.cos(a)), chay=.5, loai='banh')
    g.cot((x-ch['w']/2-.2, cy, cz), (x+ch['w']/2+.2, cy, cz), .1, 'GoDam', chay=.5, loai='banh'); [g.thanh((x+s*ch['w']/2, cy-.16, ch['z']-ch['d']/2), (x+s*ch['w']/2, cy-.16, ch['z']+ch['d']/2), .2, .2, 'GoDam', chay=.6, loai='xa_doc') for s in (-1, 1)]; do_nat(g, [t for t in K.tang(0) if t.m == 'Gach'], 8, 'Gach', 6, tranh=[(ch['x']-2, ch['x']+2, 1.8, 6)])
def thapcanh(g, K):
    g.dam_h = .15      # đầu người lên thang sát mép sàn chòi
    cot = [e for e in K.hop if e['p']['m'] == 'Go']; K.bo(*cot); mac_dinh(g, K); ys = K.san[0]['p']['y']; C = {}
    for e in cot: p = e['p']; x, z = (p['x0']+p['x1'])/2, (p['z0']+p['z1'])/2; g.cot((x, p['y0']-.6, z), (x, p['y1'], z), .15, 'GoDam', n=6, xu=.06, tl=lambda t: 1.08-.2*t, dau=('', 'chay'), chay=lambda L_: .3+.6*muot(5.5, 8, L_[:, 0]), loai='cot'); C[(np.sign(x), np.sign(z))] = p['y1']
    c = abs(cot[0]['p']['x0']+cot[0]['p']['x1'])/2; o = c+.12; y0 = cot[0]['p']['y0']
    for f in range(4):      # giằng chữ X ngoài bốn mặt
        W = [lambda a, y: A_(a, y, o), lambda a, y: A_(o, y, a), lambda a, y: A_(a, y, -o), lambda a, y: A_(-o, y, a)][f]
        for a, b in ((y0+.1, y0+2.7), (y0+2.7, ys-.35)):
            g.thanh(W(-c-.1, a), W(c+.1, b), .1, .14, 'GoDam', n=3, cong=.02, chay=.35, loai='cheo')
            if f != 1 or a < y0+1: g.thanh(W(c+.1, a+.06)*A_(1.03, 1, 1.03), W(-c-.1, b+.06)*A_(1.03, 1, 1.03), .1, .14, 'GoDam', n=3, cong=.02, chay=.35, loai='cheo')
            g.thanh(W(-c-.2, b), W(c+.2, b), .16, .2, 'GoDam', n=3, chay=.35, loai='xa')
        for i in range(3 if f != 1 else 1):      # khiên treo chân sàn
            a = (-1.3+1.3*i); q = W(a, ys-.35+g.u(-.05, .05)); nn = dv(W(0, 0)-A_(0, 0, 0)); g.cot(q+nn*.05, q+nn*.12, .42, 'VanGo', canh=14, n=1, chay=.35, loai='khien'); g.cot(q+nn*.1, q+nn*.2, .1, 'Sat', canh=8, n=1, tl=lambda t: 1-.4*t, chay=.2, loai='khien')
    h = {k: v for k, v in C.items()}; T_ = [k for k in h if h[k] > ys+2]; a, b = T_[0], T_[1]; lo = [k for k in h if k not in T_]      # khung mái còn sót
    for q in lo: g.thanh((a[0]*c, h[a]-.35, a[1]*c), (q[0]*c, h[q]-.12, q[1]*c), .15, .17, 'GoChay', n=4, cong=.03, chay=.85, loai='xa')
    g.thanh((b[0]*c, h[b]-.4, b[1]*c), (b[0]*c-b[0]*1.7, h[b]+.35, b[1]*c-b[1]*1.7), .13, .15, 'GoChay', dau=('', 'chay'), chay=.95, loai='rui'); g.thanh((a[0]*c*1.12, h[a]-.55, a[1]*c*1.12), (a[0]*c*.15, h[a]+1.05, a[1]*c*.15), .13, .15, 'GoChay', dau=('', 'chay'), chay=.95, loai='rui')
def chuong(g, K):
    kq = K.keo[0]['p']; tr = [t for t in K.t if t.dau > 1.4]; ph = [t for t in K.t if 0 < t.dau < 1.4]; mac_dinh(g, K, 'BunTro', kieu_tuong=lambda t: 'go' if t in tr else 'van'); mai_hoi(g, kq, 'Rom', truoc=[(-.1, .3, -.1, 1.), (.62, 1.1, -.1, .7)], sau=[(-.1, .42, -.1, 1.1), (.55, 1.1, -.1, 1.1)], con=(.6, .6), ov=.3, tuong_=K.t, noc=1., hat=2, xa=False)
    x0 = kq['x']-kq['w']/2; zf = kq['z']+kq['d']/2; g.thanh((x0+.1, kq['y']-.12, zf-.02), (-x0-.1, kq['y']-.12, zf-.02), .18, .2, 'GoDam', n=6, chay=.4, loai='xa_doc')
    for x in np.linspace(x0+.6, -x0-.6, 5): g.thanh((x, kq['y']-.05, kq['z']-kq['d']/2), (x, kq['y']-.05, zf), .15, .17, 'GoDam', n=2, chay=.5, loai='xa_doc')
    for ds, k, O in ((tr, 0, ([(-.1, 1.1, -.1, 1.1)], [(.4, 1.1, -.1, .9)])), (ph, 1, ([(-.1, .6, -.1, .8)], [(-.1, 1.1, -.1, 1.1)]))):
        c = ds[0].ch; mai_hoi(g, dict(x=c['x'], z=c['z'], w=c['w'], d=c['d'], y=c['h'], rh=c['dau']+.1, huong='z'), 'Rom', truoc=O[0], sau=O[1], con=(.7, .7), ov=.35, tuong_=ds, noc=1., hat=6+k, xa=False, tran=.4)
    c = tr[0].ch; zz = c['z']+c['d']/2; g.thanh((c['x'], c['h']+c['dau']*.55, zz-.3), (c['x'], c['h']+c['dau']*.62, zz+1.1), .13, .15, 'GoDam', chay=.35, loai='can_cau')
    do_nat(g, [t for t in K.t if t.mat == 'b' and t.dl > 5], 4, 'Da', 2, rong=(.35, .6))
def gaccong(g, K):
    da = [t for t in K.t if t.m == 'Da']; go = [t for t in K.t if t.m == 'Go']
    for t in da:      # tháp còn gần đủ, sứt một góc; cửa sổ thành khe bắn
        H = t.h; q = {'f': [(0, H), (t.dl*.72, H), (t.dl, H-.9)], 'r': [(0, H), (t.dl*.55, H), (t.dl, H-1.)], 'b': None, 'l': None}[t.mat]; t.xs, t.cs = ([u for u, _ in q], [v/H for _, v in q]) if q else ((0, t.dl), (1, 1)); t.lo = [((a+b)/2-.13, (a+b)/2+.13, c-.25, d+.25) if c > 0 else (a, b, c, d) for a, b, c, d in t.lo]
    for t in da: them_so(t, 4., 5.3, .3, (.3, .7))
    da[0].do_ = .2; mac_dinh_da(g, K, 'cung', kieu_tuong=lambda t: 'xay' if t.m == 'Da' else 'go', kieu_so='')
    c = da[0].ch; y = c['h']; X0, X1, Z0, Z1 = c['x']-c['w']/2-.2, c['x']+c['w']/2+.2, c['z']-c['d']/2-.2, c['z']+c['d']/2+.2; vo = lambda x, z: x > X1-1.5 and z > Z1-1.6
    for hx, a, b, k, s in ((1, X0-.28, X1+.28, Z1, 1), (1, X0-.28, X1+.28, Z0, -1), (0, Z0, Z1, X1, 1), (0, Z0, Z1, X0, -1)):      # con sơn, gờ, răng tường
        n = round((b-a)/.62)
        for i in range(n):
            u0, u1 = a+(b-a)*i/n, a+(b-a)*(i+1)/n; m = (u0+u1)/2; p = (m, k) if hx else (k, m)
            if vo(*p): continue
            B = lambda u0, u1, y0, y1, w0, w1, e=.03, c_=.2: g.da8(goc8(*((u0, u1) if hx else sorted((k+s*w0, k+s*w1))), y0, y1, *(sorted((k+s*w0, k+s*w1)) if hx else (u0, u1))), 'Da', e, chay=c_, reu=.15, loai='rang')
            B(m-.13, m+.13, y-.75, y-.38, -.1, .16); B(m-.13, m+.13, y-.42, y-.1, -.1, .3); B(u0+.003, u1-.003, y-.12, y+.16, -.42, .34)
            if i % 3 != 2: h = (.88 if i % 6 < 3 else .8) if (i//3) % 4 != 2 else .35; B(u0+.0, u1+.0, y+.14, y+.14+h*.55, -.1, .3); h > .5 and (B(u0+.03, u1-.02, y+.14+h*.54, y+.14+h, -.1, .29), B(u0-.03*(i % 3 == 0), u1+.03*(i % 3 == 1), y+.12+h, y+.22+h, -.14, .34))
    p = go[0].ch; x0, x1, z0, z1 = p['x']-p['w']/2, p['x']+p['w']/2, p['z']-p['d']/2, p['z']+p['d']/2; A, B, C, D = (x1+.4, p['h']-.1, z1+.35), (x1+.4, p['h']-.1, z0-.35), (x0-.02, p['h']+1.25, z0-.35), (x0-.02, p['h']+1.25, z1+.35); dl = z1-z0+.7; mat_mai(g, A, B, C, D, 'VanGo', vung((-1, dl*.45, -1, 9), (dl*.4, dl+1, -1, 1.3), hat=4), con=.8, chay=.5)
    g.thanh((x1, p['h']-.06, z0-.3), (x1, p['h']-.06, z1+.3), .2, .2, 'GoDam', n=3, chay=.4, loai='don_tay'); g.thanh((x0+.05, p['h']+1.08, z0-.3), (x0+.05, p['h']+1.08, z1+.3), .18, .2, 'GoDam', n=3, chay=.5, loai='don_tay')
    t = next(t for t in da if t.mat == 'f'); lo = next(q for q in t.lo if q[2] <= 0)
    for _ in range(5): q = t.diem(g.u(lo[0]-.4, lo[1]+.4), g.u(2.75, 3.4), t.day/2-.05); v = dv(A_(g.u(-.3, .3), g.u(.1, .5), 1)); g.cot(q, q+v*g.u(.5, .7), .012, 'GoDam', canh=5, n=1, chay=.3, loai='ten')
def mac_dinh_da(g, K, lk, **k): mac_dinh(g, K, lo_kieu=lk, **k)
def nha1(g, K):
    t = next(t for t in K.t if t.mat == 'f'); st = [e for e in K.hop if e['p']['m'] == 'Da']; K.bo(*st); y2 = K.san[0]['p']['y']
    for q in K.t: q.lo = [((a+b)/2-.18, (a+b)/2+.18, c, d) if 0 < c < 2 else (a, b, c, d) for a, b, c, d in q.lo]
    t.lo = [q for q in t.lo if not 2 < q[2] < 5]+[(3.6, 4.6, y2+.02, y2+2.05)]; [them_so(q, 4., 5., .75, (.25, .7)) for q in K.t]; mac_dinh(g, K, san_z=True)
    for e in st:      # thang đá ngoài trời: mỗi cột va chạm là một bậc đôi
        p = e['p']; m = (p['z0']+p['z1'])/2; h = p['y1']; b = st[1]['p']['y1']-st[0]['p']['y1']; tru_da(g, p['x0'], p['x1'], -.04, h-.16, p['z0']-.01, p['z1']+.01, lop=.38, dem=.018); g.hop(p['x0']-.04, p['x1']+.05, h-.17, h, p['z0']-.03, p['z1']+.05, 'Da', .03, chay=.15, reu=.35, loai='bac'); g.hop(p['x0']-.02, p['x1']+.03, h-.01, h+b*.42, p['z0']-.03, m, 'Da', .03, chay=.15, reu=.35, loai='bac')
    q = K.san[0]['p']; zf = t.a[1]+t.day/2
    for x in np.linspace(q['x0']+.15, q['x1']-.15, 6):
        if not any(a < x < b for a, b, _, _ in q['lo']): g.thanh((x, y2-1., zf-.05), (x, y2-.28, q['z1']-.12), .12, .15, 'GoDam', chay=.4, loai='con_son')
    g.thanh((q['x0'], y2-.27, q['z1']-.12), (q['lo'][0][0]+.1, y2-.27, q['z1']-.12), .15, .18, 'GoDam', dau=('', 'gay'), chay=.5, loai='xa'); g.thanh((q['lo'][0][1]-.1, y2-.27, q['z1']-.12), (q['x1'], y2-.27, q['z1']-.12), .15, .18, 'GoDam', dau=('gay', ''), chay=.5, loai='xa')
    lan_can(g, [(q['x0']+.05, y2, zf+.05), (q['x0']+.05, y2, q['z1']-.06), (q['lo'][0][0]-.05, y2, q['z1']-.06)], .95)
    c = t.ch; X0, X1, Z0, Z1 = c['x']-c['w']/2, c['x']+c['w']/2, c['z']-c['d']/2, c['z']+c['d']/2; H = c['h']; dl = c['w']+.8      # mái dốc một phía, chỉ còn góc trái sau
    for z, y in ((Z0, H+.95), (Z1, H-.12)):
        g.thanh((X0-.3, y, z), (X1+.2 if z == Z0 else X1*.6, y, z), .2, .2, 'GoDam', n=3, dau=('', 'chay'), chay=.6, loai='don_tay')
        for x in np.arange(X0+.1, X1 if z == Z0 else X1*.55, 1.5): h = cao_tuong(K.t, x, z, 99); g.thanh((x, min(h, y)-.6, z), (x, y-.05, z), .18, .18, 'GoChay', chay=.8, loai='cot_mai')
    mat_mai(g, (X0-.4, H-.18, Z1+.4), (X1+.4, H-.18, Z1+.4), (X1+.4, H+1.17, Z0-.4), (X0-.4, H+1.17, Z0-.4), 'NgoiDa', vung((-1, 2.9, 1.9, 9), (-1, 1.9, -1, 3), hat=3), con=.4, chay=.65)
def nha2(g, K):
    kq = K.keo[0]['p']; mac_dinh(g, K, 'BunTro'); mai_hoi(g, kq, 'Rom', truoc=[(-.1, .36, -.1, 1.1), (.68, 1.1, -.1, 1.1), (.3, .7, -.1, .28)], sau=[(-.1, .42, -.1, 1.1), (.6, 1.1, -.1, .8)], con=(.7, .7), ov=.12, tuong_=[], noc=1., hat=1, xa=False, tran=.35); g.mai_y = (1.2, kq['w']/2, .22, kq['x'], 0, True)
    y, rh, n = kq['y'], kq['rh'], kq['w']/2
    for z in (-kq['d']/2-.2, kq['d']/2+.2):      # xà sừng bắt chéo
        for s in (-1, 1): a, b = A_(s*n*1.02, y-.05, z+s*.07), A_(0, y+rh+.05, z+s*.07); g.thanh(a, b+(b-a)*.24, .16, .24, 'GoDam', n=5, cong=.06, tl=lambda t: 1.08-.35*t, chay=.35, reu=.2, loai='sung')
        g.thanh((-n*.5, y+rh*.47, z), (n*.5, y+rh*.47, z), .16, .2, 'GoDam', n=3, chay=.35, loai='sung')
    for s in (-1, 1):
        for z in np.linspace(-kq['d']/2+.1, kq['d']/2-.1, 5): g.cot((s*(n+.05), -.45, z), (s*(n-.04), y-.05, z), .1, 'GoDam', chay=.3, reu=.3, goc=True, loai='cot'); g.cot((s*(n+.95), -.5, z+.25), (s*(n-.55), y+rh*.17, z+.1), .075, 'GoDam', n=3, chay=.3, reu=.3, goc=True, loai='chong')
def nha3(g, K):
    ck = next(e for e in K.hop if e['p']['y1'] > 6); ong_khoi(g, K, ck); kq = K.keo[0]['p']; tr = [t for t in K.t if t.y0 > 1]; du = [t for t in K.t if t.y0 < 1]; mac_dinh(g, K, 'BunTro', kieu_tuong=lambda t: 'van' if t in tr else 'go'); mai_hoi(g, kq, 'VanGo', truoc=[(.0, .5, .25, .9)], sau=[(-.1, .32, -.1, .8), (.7, 1.1, -.1, .45)], con=(.6, .55), tuong_=tr, noc=.95, hat=8); c, u = du[0].ch, tr[0].ch; y = tr[0].y0
    for z in np.linspace(u['z']-u['d']/2+.02, u['z']+u['d']/2-.02, 9): h = g.co(.25) and abs(z) < 2; g.cot((u['x']-u['w']/2-.25, y-.02, z), (u['x']+u['w']/2+.25 if not h else u['x']+g.u(-1, 1), y-.02, z), .12, 'GoChay' if h else 'GoDam', n=4, cong=.02, dau=('', 'chay' if h else ''), chay=.55, loai='dam')
    for s in (-1, 1): x = u['x']+s*u['w']/2; g.thanh((x, y+.05, u['z']-u['d']/2-.2), (x, y+.05, u['z']+u['d']/2+.2), .2, .2, 'GoDam', n=3, chay=.45, loai='don_tay')
    for i in range(7):      # sàn gác còn vài tấm
        x = u['x']-u['w']/2+.3+i*.24; g.van((x, y+.12, u['z']-u['d']/2+.1), (x+g.u(-.03, .03), y+.12, u['z']+g.u(-1.5, 2.5)), .22, .045, 'VanGo', n=2, dau=('', 'gay'), chay=.7, loai='san')
    x = u['x']-u['w']/2-.05; z = 1.; [g.cot((x-1.05, -.05, z+k), (x-.02, y+.35, z+k), .045, 'GoDam', n=3, chay=.3, loai='thang') for k in (-.27, .27)]; [g.cot((x-1.05+1.03*i/9, -.05+(y+.4)*i/9, z-.33), (x-1.05+1.03*i/9, -.05+(y+.4)*i/9, z+.33), .026, 'GoDam', canh=6, n=1, chay=.3, loai='thang') for i in range(1, 9) if i != 5]
def nha4(g, K):
    kq = K.keo[0]['p']; K.bo(*K.lan_can); mac_dinh(g, K, 'BunTro', kieu_tuong=lambda t: 'dat'); c = K.t[0].ch; cx, cz = c['x'], c['z']; a, b, y, rh = kq['w']/2+.25, kq['d']/2+.25, kq['y']-.35, kq['rh']+.35; wa, wb = c['w']/2, c['d']/2; no = 1.05
    ya, yb = y+rh*(a-wa)/(a-no)-.2, y+rh*(b-wb)/b-.2
    for s in (-1, 1): g.thanh((cx+s*wa, ya, cz-wb-.2), (cx+s*wa, ya, cz+wb+.2), .17, .2, 'GoDam', n=4, chay=.4, loai='don_tay'); g.thanh((cx-wa-.2, yb, cz+s*wb), (cx+wa+.2, yb, cz+s*wb), .17, .2, 'GoDam', n=4, chay=.4, loai='don_tay')
    for sx in (-1, 0, 1):
        for sz in (-1, 1): g.cot((cx+sx*wa, .3 if sx == 0 else -.05, cz+sz*wb), (cx+sx*wa, max(ya, yb), cz+sz*wb), .11, 'GoDam', n=3, chay=.4, loai='cot')
    F = [(cx-a, y, cz+b), (cx+a, y, cz+b), (cx+a, y, cz-b), (cx-a, y, cz-b)]; N1, N2 = (cx-no, y+rh, cz), (cx+no, y+rh, cz); D_ = {0: (N2, N1), 1: (N2, N2), 2: (N1, N2), 3: (N1, N1)}; L1, L2 = 2*a, 2*b; mai_chop(g, F, lambda i: D_[i], 'Rom', [vung((-1, L1*.62, -1, 9), hat=2), vung((-1, 1.6, -1, 1.2), hat=3), vung((L1*.34, L1+1, -1, 9), hat=4), vung((-1, L2+1, -1, 9), hat=5)], con=[.7, .75, .6, .7], buoc=.8, chay=.5); g.thanh((cx-no-.1, y+rh-.12, cz), (cx+no+.15, y+rh-.12, cz), .15, .18, 'GoDam', chay=.6, loai='noc')
    g.mai_y = (2.2, a, .12, cx, cz, False)
    for i in range(9): x = cx-no-.2+i*.17; g.ong((x, y+rh+.1, cz-.3), (x+.03, y+rh+.12, cz+.3), [(.1, -.05), (.05, .06), (-.05, .06), (-.1, -.05)], 'Rom', n=2, chay=.3, reu=.4, loai='lop') if x < cx+.4 else None
    for e in K.lan_can: P = e['p']['P']; [rao_dan(g, p, q) for p, q in zip(P, P[1:])]
def rao_dan(g, p, q, h=1.):
    """Hàng rào đan: cọc cắm và cành uốn luồn trước sau."""
    p, q = A_(*p), A_(*q); d = q-p; dl = np.linalg.norm(d); e = d/dl; w = np.cross(e, (0, 1, 0)); n = max(2, round(dl/.42))
    for i in range(n+1): c = p+d*i/n; g.cot(c-A_(0, .1, 0), c+A_(g.u(-.04, .04), h+g.u(.02, .22), g.u(-.04, .04)), .035, 'GoDam', canh=6, n=1, tl=lambda t: 1-.35*t, chay=.25, reu=.25, loai='coc')
    y = .1; k = 0
    while y < h-.05:
        i = 0
        while i < n:
            m = min(n-i, g.r.randint(3, 5)); y_ = y+g.u(-.012, .012)
            if y < h*.6 or g.co(.7): [g.cot(p+d*j/n+w*.036*(1 if (j+k) % 2 else -1)-e*.02+A_(0, y_, 0), p+d*(j+1)/n+w*.036*(-1 if (j+k) % 2 else 1)+e*.02+A_(0, y_+g.u(-.008, .008), 0), .021, 'GoDam', canh=5, n=1, chay=.25, reu=.25, loai='canh_dan') for j in range(i, i+m)]
            i += m
        y += .062; k += 1
def lobanh(g, K):
    ck = next(e for e in K.hop if e['p']['y1'] > 5); ong_khoi(g, K, ck, 'Gach'); lo = next(t for t in K.t if t.tron); kq = K.keo[0]['p']; t = next(t for t in K.t if t.mat == 'f' and not t.tron); tg = [q for q in K.t if not q.tron]
    H, D_, W = t.h, t.dau, t.dl; n = 5; b = W/2/n; P = [(0, H-.1)]      # hồi giật cấp, sứt bên phải
    for i in range(n): P += [(i*b+.02, H+D_*(i+.75)/n+.1), ((i+1)*b-.02 if i < n-1 else W/2+b*.6, H+D_*(i+.75)/n+.12)]
    for i in range(n-1, 0, -1): P += [((2*n-i)*b-b*.4+.02*0, H+D_*(i-.25)/n+g.u(-.1, .1)), ((2*n-i+1)*b-b*.4, H+D_*(i-.25)/n-g.u(0, .25))]
    P = [q for q in P if q[0] <= W-.2]+[(W-.15, H-.3), (W, H-.35)]; t.bac = sorted(P, key=lambda q: q[0]) if False else P
    cu = next(q for q in t.lo if q[2] <= 0); t.lo = [q for q in t.lo if q[2] <= 0]; u = cu[0]-1.35 if cu[0] > 1.7 else cu[1]+1.35; t.lo += [(W/2-.35, W/2+.35, H+.3, H+1.25), (W*.27-.4, W*.27+.4, 3.0, 4.2), (W*.73-.4, W*.73+.4, 3.0, 4.2)]; mac_dinh(g, K, lo_kieu='cung')
    for i in range(n): x = i*b; y = H+D_*(i+.75)/n+.1; k = t.f(goc8(x-.05, x+b*(1.05 if i < n-1 else 1.65), y-.02, y+.1, -t.day/2-.06, t.day/2+.06)); g.da8(k, 'Da', .025, chay=.25, reu=.3, loai='mu')
    for i in (0, 1, 2): j = 2*n-1-i; k = t.f(goc8(j*b-b*.35, min((j+1)*b-b*.4+.05, W), H+D_*(i+.75)/n-.02 if i else H+D_*.55/n, H+D_*(i+.75)/n+.1 if i else H+D_*.55/n+.12, -t.day/2-.06, t.day/2+.06)); g.da8(k, 'Da', .025, chay=.25, reu=.3, loai='mu')
    for v in (2.75, H-.12): go_ngang(g, t, v, 'Gach', .06, .16)
    mai_hoi(g, kq, 'Ngoi', truoc=[(.45, .97, -.1, .7)], sau=[(.3, .97, -.1, 1.05)], con=(.5, .6), tuong_=tg, noc=1., hat=11, tran=-.12, ov=.3); g.mai_y = None
    x, z, r = lo.x, lo.z, lo.r+.12; k = 18; R = [(r*math.cos(2*math.pi*i/k), r*math.sin(2*math.pi*i/k)) for i in range(k)]; h = lo.h-.12; g.ong((x, h, z), (x, h+1.25, z), R, 'Gach', n=7, tl=lambda t: math.sqrt(max(0, 1-(t*.985)**2))*1.0+.02, xu=.012, chay=.35, reu=.25, loai='vom_lo')
    for i in range(14): a = 2*math.pi*i/14; g.da((x+math.sin(a)*(r+.03), h+.03, z+math.cos(a)*(r+.03)), (.62, .16, .24), 'Da', R=quay(a), xo=.03, chay=.2, reu=.3, loai='mu')
    a = .55; c = A_(x+math.sin(a)*(r-.05), 0, z+math.cos(a)*(r-.05)); e = A_(math.cos(a), 0, -math.sin(a)); nn = A_(math.sin(a), 0, math.cos(a)); f = Phang(*(c-e*.7)[[0, 2]], *(c+e*.7)[[0, 2]], 0, 1.75, .34, 'Gach', lo=[(.36, 1.04, .75, 1.15)]); tuong_xay(g, f, 'Gach', 'cung', goc=(0, 0)); f2 = Phang(*(c-e*.4-nn*.12)[[0, 2]], *(c+e*.4-nn*.12)[[0, 2]], .65, .7, .05); g.phien([(0, 0), (.8, 0), (.8, .7), (0, .7)], [], .06, f2.f, 'GoChay', chay=1., loai='mieng_lo')
    q = t.diem(u, 0); do_nat(g, tg, 3, 'Gach', 1)
def duoc(g, K):
    thap = next(t for t in K.t if t.tron); kq = K.keo[0]['p']; go = [t for t in K.t if t.m == 'Go']; tr = [t for t in K.t if t.dau]; thap.cs = tuple(max(c, thap.p_h*.94) if hasattr(thap, 'p_h') else max(c, thap.h*.96) for c in thap.cs); K.bo(thap); thap.lo = [(thap.dl*.05-.0, thap.dl*.05+.5, 3.4, 4.5)]; thap.lo = []; mac_dinh(g, K); tuong_tron_khung(g, thap)
    mai_hoi(g, kq, 'Ngoi', truoc=[(.0, .45, -.1, .75)], sau=[(-.1, .7, -.1, 1.1)], con=(.6, .5), tuong_=tr, noc=.9, hat=12); g.mai_y = (kq['y'], kq['w']/2, .1, kq['x'], kq['z'], True)
    n = 10; r = thap.r+.42; y = thap.h-.08; x, z = thap.x, thap.z; F = [(x+math.sin(2*math.pi*i/n)*r, y, z+math.cos(2*math.pi*i/n)*r) for i in range(n)]; giu = [vung((-1, 9, -1, 9), hat=i, xo=.2) if i in (7, 8, 9, 0, 1) else vung((-1, 9, -1, 1.3), hat=i) if i in (2, 6) else None for i in range(n)]; mai_chop(g, F, (x+.05, y+3.1, z), 'Ngoi', giu, con=[1. if i in (7, 8, 9, 0, 1, 4) else .5 for i in range(n)], buoc=.9); g.cot((x+.05, y+2.7, z), (x+.09, y+3.75, z), .05, 'Sat', canh=6, chay=.2, loai='mui')
    for i in range(n): a = 2*math.pi*i/n; q = A_(x+math.sin(a)*thap.r, y-.03, z+math.cos(a)*thap.r); g.thanh(q, A_(*F[i])+A_(0, .02, 0), .1, .12, 'GoDam', n=1, chay=.5, loai='con_son')
    p = go[0].ch; x0, x1, z0, z1 = p['x']-p['w']/2, p['x']+p['w']/2, p['z']-p['d']/2, p['z']+p['d']/2; h = p['h']; dl = z1-z0+.5
    for X, Y in ((x1, h-.05), (x0+.08, h+.78)): g.thanh((X, Y, z0-.2), (X, Y, z1+.2), .16, .17, 'GoDam', n=3, chay=.4, loai='don_tay')
    for zz in (z0+.1, z1-.1): g.thanh((x0+.08, 0, zz), (x0+.08, h+.75, zz), .15, .15, 'GoDam', chay=.4, loai='cot')
    mat_mai(g, (x1+.35, h-.12, z1+.25), (x1+.35, h-.12, z0-.25), (x0, h+.92, z0-.25), (x0, h+.92, z1+.25), 'VanGo', vung((-1, dl*.5, -1, 9), (dl*.45, dl+1, -1, .9), hat=2), con=.8, chay=.45)
    for zz in np.arange(z0+.5, z1, .7): g.cot((x0+.1, h+.55, zz), (x1-.05, h-.12, zz), .03, 'GoDam', canh=6, n=1, chay=.3, loai='sao_phoi')

# ---------------------------------------------------------------- khu hội
def hiephoi(g, K):
    g.tk = True
    y2 = K.san[0]['p']['y']; kq = K.keo[0]['p']; tru = [e for e in K.hop if e['p']['z0'] > 4 and e['p']['y0'] == 0]; lanh = [e for e in K.hop if e['p']['z0'] > 4 and e['p']['y0'] > 1]; chong_ = [e for e in K.hop if e['p']['z1'] < -5]; K.bo(*tru, *lanh, *chong_); lc = [t for t in K.t if t.h < 1.3]; thap = [t for t in K.t if t.h > 10]; tr = [t for t in K.t if t.dau or abs(t.y0-y2) < .05 and t.h > 2]
    for t in lc: n = max(1, int(t.dl/.78)); t.nhe = True; t.lo = [(t.dl*(i+.5)/n-.12, t.dl*(i+.5)/n+.12, .2, .48) for i in range(n)] if t.dl > 2 else [(t.dl*(i+.5)/2-.12, t.dl*(i+.5)/2+.12, .2, .48) for i in range(2)]
    for t in thap: t.lo = [((a+b)/2-.3, (a+b)/2+.3, c, d+.35) if c > 0 else (a, b, c, d) for a, b, c, d in t.lo]; them_so(t, 4.5, 5.9, .55); them_so(t, 8.75, 10.6, 1.25)
    for t in tr: t.lo = [((a+b)/2-.5, (a+b)/2+.5, .75, 2.35) if c > 0 else (a, b, c, d) for a, b, c, d in t.lo]; t.lo += [(t.dl/2-.42, t.dl/2+.42, t.h+.5, t.h+1.7)] if t.dau and float(t.dinh(t.dl/2)) > t.h+2. else []
    mac_dinh(g, K, lo_kieu='nhon', kieu_so='gothic', thang_da=True); p = [e['p'] for e in tru]; r = p[0]['x1']-p[0]['x0']; xs = [(q['x0']+q['x1'])/2 for q in p]; zc = (p[0]['z0']+p[0]['z1'])/2; D = p[0]['z1']-p[0]['z0']
    [tru_da(g, q['x0'], q['x1'], -.04, 1.77, q['z0'], q['z1'], lop=.42, dem=.006) for q in p]; vom_day(g, xs, zc, D-.02, 0, 1.75, y2-.05, r, dinh=3.0)
    for a, b in zip(xs, xs[1:]): g.da8(goc8((a+b)/2-.12, (a+b)/2+.12, 2.92, 3.24, zc-D/2-.05, zc+D/2+.07), 'Da', .03, chay=.15, loai='vom')
    for t in lc:
        u = 0
        while u < t.dl-.05: w = min(g.u(.7, 1.1), t.dl-u); w = t.dl-u if t.dl-u-w < .3 else w; g.co(.93) and g.da8(t.f(goc8(u+.004, u+w-.004, t.h-.03, t.h+.09, -t.day/2-.06, t.day/2+.06)), 'Da', .025, chay=.2, reu=.3, loai='mu'); u += w
    for t in thap: [go_ngang(g, t, v, nho=.09, day=.2) for v in (3.35, 6.4, 8.3, 11.35)]
    for t in [q for q in K.t if q.y0 < 1 and q not in thap and q.h > 2]: go_ngang(g, t, .42, nho=.08, day=.16)
    for i, e in enumerate(chong_): q = e['p']; tru_chong(g, q['x0'], q['x1'], q['z0'], q['z1']+.18, q['y1'], (0, 1), 6.3+.2*(i % 2), vo=i == 2)
    c = thap[0].ch; X, Z, w, H = c['x'], c['z'], c['w']/2+.12, c['h']
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))): tru_da(g, X+sx*w-.3, X+sx*w+.3, H*.0+8.3, H-.15+(.35 if i != 1 else -.6), Z+sz*w-.3, Z+sz*w+.3, lop=1.05, dem=.01); chop(g, X+sx*w, H+(.2 if i != 1 else -.75), Z+sz*w, .5, 1.75, vo=i == 1)
    f = c['w']/2-.05; F = [(X-f, H-.25, Z+f), (X+f, H-.25, Z+f), (X+f, H-.25, Z-f), (X-f, H-.25, Z-f)]; L_ = 2*f; mai_chop(g, F, (X, H+4.6, Z), 'NgoiDa', [vung((-1, 1.4, -1, 1.7), hat=1), None, vung((-1, L_+1, -1, 2.3), hat=2), vung((-1, L_+1, -1, 3.1), hat=3)], con=[.35, .3, .55, .6], buoc=.8, chay=.6)
    for y in (3.55, 6.6, 9.2): g.thanh((X-w+.05, y, Z-.8), (X+w-.05, y, Z-.8), .24, .28, 'GoChay', n=4, cong=.04, chay=.85, loai='xa_doc'); g.co(.7) and g.thanh((X+.9, y+.02, Z-w+.05), (X+.9, y+.02, Z+w-.05), .24, .28, 'GoChay', n=4, chay=.85, loai='xa_doc')
    mai_hoi(g, kq, 'NgoiDa', truoc=[(-.1, .13, -.1, .9)], sau=[(-.1, .5, -.1, 1.1), (.7, .95, -.1, .5)], con=(.45, .55), tuong_=[t for t in tr if t not in lc], noc=.62, hat=7); g.mai_y = (kq['y'], kq['d']/2, .1, kq['x'], kq['z'], False)
    for s in (-1, 1): x = kq['x']+s*kq['w']/2; t = next((t for t in tr if t.dau and abs(t.a[0]-x) < .2), None); t and float(t.dinh(t.dl/2)) > t.h+3 and chop(g, x, t.y0+float(t.dinh(t.dl/2))-.12, kq['z'], .4, 1.1)
    do_nat(g, [t for t in K.tang(0) if t not in thap], 5, 'Da', 3)
def nguyen(g, K):
    mt = [e for e in K.hop if e['p']['z1'] > 5]; ch = [e for e in K.hop if e['p']['z1'] < 5]; K.bo(*mt, *ch); kq = K.keo[0]['p']; hau = next(t for t in K.t if t.tron); hong = [t for t in K.t if t.mat in ('l', 'r')]; zs = sorted({(e['p']['z0']+e['p']['z1'])/2 for e in ch}); giua = [(a+b)/2 for a, b in zip(zs, zs[1:])]
    for t in hong: t.lo += [(abs(z-t.a[1])-.38, abs(z-t.a[1])+.38, 1.45, 3.5) for z in giua]
    uc = lambda a: (a/(2*math.pi)*hau.dl+hau.w/2) % hau.dl
    for a in (math.pi-.75, math.pi, math.pi+.75): hau.lo.append((uc(a)-.3, uc(a)+.3, 1.3, 2.75))
    mac_dinh(g, K, lo_kieu='nhon', kieu_so='gothic'); cot = {}
    for e in mt: p = e['p']; cot.setdefault((p['x0'], p['x1']), []).append((p['y0'], p['y1']))
    X = sorted(cot); x0, x1 = X[0][0], X[-1][1]; z0, z1 = mt[0]['p']['z0'], mt[0]['p']['z1']; dd = []
    for a, b in X: h = max(q[1] for q in cot[(a, b)]); dd += [(a-x0+.03, h), (b-x0-.03, h)]
    cua = [q for q in X if min(v[0] for v in cot[q]) > .5]; h1 = min(v[0] for v in cot[cua[0]]); u0, u1 = cua[0][0]-x0, cua[-1][1]-x0; gi = next(q for q in X if len(cot[q]) > 1); kh = sorted(cot[gi]); m = (gi[0]+gi[1])/2-x0; H = max(h for _, h in dd)
    t = Phang(x0, (z0+z1)/2, x1, (z0+z1)/2, 0, H, z1-z0, 'Da', lo=[(u0, u1, 0, h1), (m-.5, m+.38, kh[0][1]-.9, kh[1][0]-.35), (m-.3, m+.3, kh[1][1], kh[2][0]-.3), (m-2.35, m-1.75, 1.7, 3.9), (m-2.0, m-1.45, 5., 6.3)], dinh=dd, do_=.12); t.lo = [q for q in t.lo]; tuong_xay(g, t, 'Da', 'nhon', goc=(1, 1)); g.khoi.append(t.diem((u0+u1)/2, h1))
    vien_vom(g, t, dang_lo(u0-.22, u1+.22, 0, h1+.22, 'nhon'), .2, 'Da', day=.02, buoc=.32); [cua_so(g, t, q, 'gothic') for q in t.lo[1:] if q[1]-q[0] > .62]
    for v in (4.35, 8.25): go_ngang(g, t, v, nho=.1, day=.2)
    b = t.lo[2]; g.thanh(t.diem(b[0]-.1, b[3]-.1), t.diem(b[1]+.1, b[3]-.1), .14, .16, 'GoDam', chay=.3, loai='xa_doc'); chop(g, x0+.42, t.dinh(.35)-.15, (z0+z1)/2, .5, 1.5); xx = gi[0]-.35; chop(g, xx, H-.1, (z0+z1)/2, .52, 1.55); g.thanh((xx, H+1.85, (z0+z1)/2), (xx, H+2.75, (z0+z1)/2), .05, .05, 'Sat', n=1, chay=.1, loai='thap_gia'); g.thanh((xx-.2, H+2.5, (z0+z1)/2), (xx+.2, H+2.5, (z0+z1)/2), .05, .05, 'Sat', n=1, chay=.1, loai='thap_gia')
    for x in (x0-.12, x1-.33): tru_da(g, x, x+.45, -.04, 3.6 if x > 0 else 5.6, z1-.1, z1+.32, lop=.42); g.da8(np.array([(xx_, yy+(0 if (zz > z1 or yy < 1) and yy > -9 else 0)+(.0 if zz > z1 else .4)*(yy > 1), zz) for xx_ in (x-.03, x+.48) for yy in ((3.5, 3.62) if x > 0 else (5.5, 5.62)) for zz in (z1-.1, z1+.36)]), 'Da', .02, chay=.15, reu=.5, loai='mu')
    for i, e in enumerate(ch): q = e['p']; s = 1 if q['x0'] > 0 else -1; tru_chong(g, q['x0'], q['x1'], q['z0'], q['z1'], q['y1'], (-s, 0), 5.3, vo=i in (1, 5))
    mai_hoi(g, kq, 'NgoiDa', truoc=[(-.1, .3, -.1, .6)], sau=[(.58, .95, -.1, .5)], con=(.35, .5), tuong_=hong, noc=.45, hat=2, chay=.4, tran=-.1); F = [(hau.x+math.sin(2*math.pi*i/14)*(hau.r+.3), hau.h-.15, hau.z+math.cos(2*math.pi*i/14)*(hau.r+.3)) for i in range(5, 11)]
    go_ngang(g, hau, 1.0, nho=.07); [go_ngang(g, q, 1.0, nho=.07) for q in hong]; do_nat(g, hong, 5, 'Da', 2)
def loren(g, K):
    thap = next(t for t in K.t if t.tron); hop = K.hop; tru = [e for e in hop if e['p']['z0'] > 2 and e['p']['y0'] == 0]; ln = [e for e in hop if e['p']['y0'] > 1]; ck = next(e for e in hop if e['p']['y1'] > 6); de = [e for e in hop if e['p']['m'] == 'Go']; K.bo(*tru, *ln, *de); ong_khoi(g, K, ck, vo=.0); mac_dinh(g, K, lo_kieu='cung')
    p = [e['p'] for e in tru]; r = p[0]['x1']-p[0]['x0']; xs = [(q['x0']+q['x1'])/2 for q in p]; zc = (p[0]['z0']+p[0]['z1'])/2; D = p[0]['z1']-p[0]['z0']; [tru_da(g, q['x0'], q['x1'], -.04, 1.95, q['z0'], q['z1'], lop=.42) for q in p]; vom_day(g, xs, zc, D-.02, 0, 1.92, ln[0]['p']['y1'], r, dinh=3.02)
    q = ck['p']; x0, x1, z1 = q['x0'], q['x1'], q['z1']; P = goc8(x0-.15, x1+.15, 2.05, 3.3, z1-.1, z1+.85); P[[3, 7], 2] = z1+.05; P[[2, 3], 0] += .3; P[[6, 7], 0] -= .3; g.da8(P, 'Da', .03, chay=.75, loai='chup_lo'); [g.hop(x-.13, x+.13, 1.7, 2.08, z1-.1, z1+.7, 'Da', .03, chay=.6, loai='chup_lo') for x in (x0, x1)]; g.hop(x0-.05, x1+.05, -.03, .3, z1-.1, z1+.12, 'Da', .03, chay=.8, loai='chup_lo')
    for e in de: q = e['p']; c = A_((q['x0']+q['x1'])/2, 0, (q['z0']+q['z1'])/2); g.cot(c-A_(0, .03, 0), c+A_(0, .5, 0), .27, 'GoDam', canh=12, n=2, chay=.4, loai='de'); [g.cot(c+A_(0, y, 0), c+A_(0, y+.05, 0), .285, 'Sat', canh=12, n=1, chay=.2, loai='de') for y in (.08, .38)]; g.hop(c[0]-.2, c[0]+.2, .49, .6, c[2]-.12, c[2]+.12, 'Sat', .02, chay=.2, loai='de'); g.hop(c[0]-.12, c[0]+.12, .59, .7, c[2]-.07, c[2]+.07, 'Sat', .015, chay=.2, loai='de'); g.hop(c[0]-.3, c[0]+.24, .69, .84, c[2]-.095, c[2]+.095, 'Sat', .02, chay=.2, loai='de'); g.ong(c+A_(.22, .775, 0), c+A_(.48, .8, 0), [(.07*math.cos(a*math.pi/4), .06*math.sin(a*math.pi/4)) for a in range(8)], 'Sat', n=2, tl=lambda t: 1-.8*t, chay=.2, loai='de')
    kq = K.keo[0]['p']; hong = [t for t in K.t if not t.tron]; mai_hoi(g, kq, 'NgoiDa', truoc=[(.0, .42, -.1, 1.1), (.4, .7, -.1, .4)], sau=[(-.1, .3, -.1, 1.1), (.75, 1.1, .2, 1.)], con=(.6, .5), tuong_=hong, noc=1., hat=5, ov=.25); zf = kq['z']+kq['d']/2; g.thanh((kq['x']-kq['w']/2-.1, kq['y']-.12, zf-.02), (kq['x']+kq['w']/2, kq['y']-.12, zf-.02), .22, .24, 'GoDam', n=5, chay=.5, loai='don_tay')
    n = 12; r = thap.r+.3; y = max(thap.dinh(np.linspace(0, thap.dl, 40)))-.1; x, z = thap.x, thap.z; F = [(x+math.sin(2*math.pi*(i+.5)/n)*r, y, z+math.cos(2*math.pi*(i+.5)/n)*r) for i in range(n)]; giu = [vung((-1, 9, -1, 1.9+.25*(i % 3)), hat=i, xo=.3) if i in (5, 6, 7, 8, 9) else None for i in range(n)]
    for i in range(n): u = thap.dl*(i+1.)/n; h = float(thap.dinh(u % thap.dl)); a = 2*math.pi*(i+.5)/n; q = A_(x+math.sin(a)*thap.r, 0, z+math.cos(a)*thap.r); g.thanh(q+A_(0, min(h, y)-.8, 0), q+A_(0, y+.12, 0), .18, .2, 'GoChay', chay=.8, loai='cot_mai'); g.thanh(q+A_(0, y+.02, 0), A_(*F[i])+A_(0, -.06, 0), .13, .14, 'GoDam', n=1, chay=.6, loai='con_son')
    mai_chop(g, F, (x, y+3.2, z), 'NgoiDa', giu, con=[1. if i in (5, 6, 7, 8, 9) else .45 for i in range(n)], buoc=1., chay=.6); go_ngang(g, thap, 3.6, nho=.1, day=.2); do_nat(g, hong, 4, 'Da', 2, tranh=[(3.2, 6, -4.2, -1.2), (1.2, 2.9, -1., .6)])

# ---------------------------------------------------------------- vật lẻ
def le(fn, ten, dang):
    def f():
        k = fn(); [e.update(song=e['k']) for e in k.ev]; g = Nha(ten, sum(map(ord, ten))); g.khoi = []; dang(g, Doc(k, dict(vao=0))); return g, k, None, None, 'SM_Lang_'+ten
    return f
def sap(kieu):
    def f(g, K):
        b = K.hop[0]['p']; x0, x1, y1, z0, z1 = b['x0'], b['x1'], b['y1'], b['z0'], b['z1']; cot = [e['p'] for e in K.hop if e['p']['y0'] < -.1]; ch = .75 if kieu == 'B' else .3; T_ = {}
        for i, p in enumerate(cot): x, z = (p['x0']+p['x1'])/2, (p['z0']+p['z1'])/2; h = {'A': 2.3 if z > 0 else 1.95, 'B': (2.25, .98, 1.7, 2.1)[i], 'C': 2.2 if z > 0 else 2.}[kieu]; g.thanh((x, p['y0'], z), (x+g.u(-.03, .03), h, z), .11, .11, 'GoChay' if kieu == 'B' and h > 1.5 else 'GoDam', n=3, xu=.05, dau=('', 'chay' if kieu == 'B' else ''), chay=ch, goc=True, loai='cot'); T_[(np.sign(x), np.sign(z))] = (x, h, z)
        n = 6
        for i in range(n):      # mặt sạp
            z = z0+(z1-z0)*(i+.5)/n; gay = kieu == 'B' and i > 3; g.van((x0-g.u(0, .05), y1-.022, z), (x1+g.u(0, .05) if not gay else x0+(x1-x0)*g.u(.45, .75), y1-.022-.0, z), (z1-z0)/n-.012, .045, 'VanGo', n=2, dau=('', 'gay' if gay else ''), chay=ch, loai='mat')
        for x in (x0+.12, 0, x1-.12): g.thanh((x, y1-.09, z0+.02), (x, y1-.09, z1-.02), .07, .1, 'GoDam', n=1, chay=ch, loai='xa')
        for z in (z0+.1, z1-.1): g.thanh((x0+.05, y1-.13, z), (x1-.05, y1-.13, z), .07, .12, 'GoDam', n=2, chay=ch, loai='xa'); g.thanh((x0+.05, .28, z), (x1-.05, .28, z), .06, .08, 'GoDam', n=1, chay=ch, loai='xa')
        for x in (x0+.1, x1-.1): g.thanh((x, .3, z0+.1), (x, .3, z1-.1), .06, .08, 'GoDam', n=1, chay=ch, loai='xa')
        if kieu != 'B':
            for i in range(4): z = z0+.2+(z1-z0-.4)*i/3; g.co(.8) and g.van((x0+.06, .345, z), (x1-.06, .345, z), .24, .03, 'VanGo', chay=ch, loai='mat')
        else:
            g.van((x1-.75, .0, .25), (x1-.1, y1-.1, .1), .2, .04, 'VanGo', dau=('gay', 'gay'), chay=.8, loai='mat'); a, b_ = T_[(-1., -1.)], T_[(1., 1.)]; g.thanh((x0+.1, 2.05, -.62), (x0+.1, 1.95, .62), .09, .1, 'GoChay', dau=('', 'chay'), chay=.9, loai='xa'); g.thanh((x1-.1, 2.0, .62), (.1, .93, .3), .09, .1, 'GoChay', dau=('chay', 'chay'), chay=.95, loai='xa'); return
        for z in (-1, 1): a, b_ = T_[(-1., z)], T_[(1., z)]; g.thanh((a[0]-.2, a[1]-.03, a[2]), (b_[0]+.2, b_[1]-.03, b_[2]), .09, .1, 'GoDam', n=3, chay=ch, loai='xa')
        yt, ys = T_[(1., 1.)][1]+.03, T_[(1., -1.)][1]+.03; zt, zs = .6, -.6; k = (yt-ys)/(zt-zs); A, B, C, D = [(x, ys+k*(z-zs), z) for x, z in ((x0-.12, -1.), (x1+.12, -1.), (x1+.12, 1.05), (x0-.12, 1.05))]; mat_mai(g, A, B, C, D, 'VanGo' if kieu == 'A' else 'Rom', vung((-1, 1.9, -1, 9), (1.5, 9, 1.1, 9), hat=2, xo=.3) if kieu == 'A' else vung((-1, 9, -1, 9), hat=5, xo=.3), buoc=.7, con=1., chay=ch, rui=(.06, .07))
    return f
def gieng(g, K):
    t = K.t[0]; h = t.h; n = 13
    for lop in range(4):
        y0 = t.y0+(h-.12)*lop/4; y1 = t.y0+(h-.12)*(lop+1)/4
        for i in range(n): a0, a1 = 2*math.pi*(i+.5*(lop % 2))/n+.008, 2*math.pi*(i+1+.5*(lop % 2))/n-.008; o = g.u(-.015, .025); g.da8(np.array([(t.x+math.sin(a)*r, y, t.z+math.cos(a)*r) for a in (a0, a1) for y in (y0+.004, y1-.004) for r in (t.r-t.day/2, t.r+t.day/2+o)]), 'Da', .03, chay=.08, reu=.35, goc=lop == 0, loai='gieng')
    for i in range(11): a0, a1 = 2*math.pi*i/11+.008, 2*math.pi*(i+1)/11-.008; y = t.y0+h-.12; g.co(.93) and g.da8(np.array([(t.x+math.sin(a)*r, yy, t.z+math.cos(a)*r) for a in (a0, a1) for yy in (y-.01, y+.12+g.u(-.015, .01)) for r in (t.r-t.day/2-.05, t.r+t.day/2+.08)]), 'Da', .035, chay=.08, reu=.45, loai='gieng')
    k = 16; P = [(math.cos(2*math.pi*i/k)*(t.r-.12), 0, math.sin(2*math.pi*i/k)*(t.r-.12)) for i in range(k)]; g.cot((0, .02, 0), (0, .12, 0), t.r-t.day/2+.03, 'BunTro', canh=16, n=1, chay=.9, loai='nuoc')
    c = [e['p'] for e in K.hop if e['p']['y1'] > 2 and e['p']['y0'] == 0]; H = c[0]['y1']; X = max(abs(c[0]['x0']+c[0]['x1'])/2, .5)
    for s in (-1, 1): g.thanh((s*X, -.3, 0), (s*X, H, 0), .19, .19, 'GoDam', n=4, xu=.05, chay=.25, reu=.2, goc=True, loai='cot'); [g.thanh((s*X, H-.55, 0), (s*X, H-.1, z*.55), .09, .11, 'GoDam', chay=.25, loai='cheo') for z in (-1, 1)]; g.thanh((s*X, H-.08, -.72), (s*X, H-.08, .72), .13, .14, 'GoDam', n=1, chay=.25, loai='xa')
    g.cot((-X-.28, 1.62, 0), (X+.4, 1.62, 0), .1, 'GoDam', canh=10, n=3, chay=.25, loai='truc'); g.thanh((X+.36, 1.62, 0), (X+.36, 1.28, .12), .05, .06, 'Sat', n=1, chay=.1, loai='truc'); g.cot((X+.34, 1.3, .12), (X+.62, 1.3, .12), .03, 'GoDam', canh=8, n=1, chay=.2, loai='truc')
    for i in range(6): g.cot((-.22+.07*i, 1.62, 0), (-.16+.07*i, 1.62, 0), .125, 'Rom', canh=10, n=1, chay=.2, loai='day')
    g.cot((.05, 1.54, .11), (.05, .5, .12), .018, 'Rom', canh=5, n=2, chay=.2, loai='day')
    mai_hoi(g, dict(x=0, z=0, w=2*X+.3, d=1.45, y=H+.02, rh=.75, huong='x'), 'VanGo', truoc=[(-.1, .75, -.1, 1.2)], sau=[(.2, 1.1, -.1, 1.2)], con=(1., 1.), ov=.18, noc=1., hat=3, buoc=.6, tran=.15, xa=False, chay=.25, dam=(.1, .12))
def cong(g, K):
    for e in K.hop:
        p = e['p']; n0 = len(g.m); cao_ = p['y1'] > 2; tru_da(g, p['x0'], p['x1'], p['y0'], p['y1'], p['z0'], p['z1'], lop=.4, vo=0 if cao_ else .7, chay=.12, dem=.02); g.m[n0]['goc'] = g.m[n0+1]['goc'] = True; x = (p['x0']+p['x1'])/2; s = -1 if x < 0 else 1; g.hop(p['x0']-.1, p['x1']+.1, -.5, .22, p['z0']-.1, p['z1']+.1, 'Da', .05, chay=.08, reu=.4, goc=True, loai='mu')
        if cao_: g.hop(p['x0']-.1, p['x1']+.1, p['y1']-.06, p['y1']+.12, p['z0']-.1, p['z1']+.1, 'Da', .04, chay=.1, reu=.4, loai='mu'); g.da8((lambda P: (P.__setitem__((slice(None), 0), np.where(P[:, 1] > p['y1']+.2, x+(P[:, 0]-x)*.35, P[:, 0])), P.__setitem__((slice(None), 2), np.where(P[:, 1] > p['y1']+.2, P[:, 2]*.35, P[:, 2])), P)[-1])(goc8(p['x0'], p['x1'], p['y1']+.1, p['y1']+.55, p['z0'], p['z1'])), 'Da', .03, chay=.1, reu=.5, loai='mu')
        for y in (.5, 1.35): g.thanh((x-s*.55, y, .32), (x-s*.74, y, .32), .05, .09, 'Sat', n=1, chay=.1, loai='ban_le')
    x = -2.72      # cánh cổng mở gập theo trụ trái
    for i in range(6): g.van((x-.02, .1, .28+.22*i), (x-.02, 1.75-g.u(0, .9)*(i/6), .28+.22*i), .21, .05, 'VanGo', up=(1, 0, 0), dau=('', 'gay'), chay=.4, reu=.15, loai='canh')
    for y in (.5, 1.35): g.thanh((x+.03, y, .2), (x+.03, y, .28+.22*(5.4 if y < 1 else 3)), .1, .13, 'GoDam', up=(0, 1, 0), chay=.4, loai='canh')
    for e in K.dai: p = e['p']; q = A_(0, p['nang']-p['day']/2, 0); g.thanh(A_(*p['p'])+q, A_(*p['q'])+q-A_(0, .25, 0), .28, .3, 'GoChay', n=4, dau=('chay', 'gay'), chay=.85, goc=True, loai='xa')
def cautau(g, K):
    for i, e in enumerate(K.hop):
        p = e['p']; x0, x1, y0, y1, z0, z1 = (p[q] for q in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1'))
        if y1-y0 > 2: x, z = (x0+x1)/2, (z0+z1)/2; g.cot((x, y0, z), (x+g.u(-.03, .03), y1, z+g.u(-.03, .03)), .18, 'GoDam', canh=10, n=8, xu=.06, tl=lambda t: 1.08-.14*t, chay=.15, reu=.35, goc=True, loai='coc'); y1 > .3 and g.cot((x, y1-.18, z), (x, y1-.1, z), .18, 'Sat', canh=10, n=1, chay=.1, loai='dai')
        elif z1-z0 > 3: continue
        elif y1 < -.05: g.thanh((x0-.25, (y0+y1)/2, (z0+z1)/2), (x1+.25, (y0+y1)/2, (z0+z1)/2), z1-z0, y1-y0, 'GoDam', n=4, chay=.15, reu=.2, loai='xa')
        else:
            w = z1-z0; k = 2; [g.van((x0-g.u(0, .06)*(x0 < -1.5), y1-.04+g.u(-.008, .0), z0+w*(j+.5)/k), (x1+g.u(0, .06)*(x1 > 1.5), y1-.04+g.u(-.008, .0), z0+w*(j+.5)/k), w/k-.006+.012, .07, 'VanGo', n=3, dau=('gay' if x0 > -1.5 else '', 'gay' if x1 < 1.5 else ''), chay=.12, reu=.15, loai='san') for j in range(k)]
    dk = [e['p'] for e in K.hop if e['p']['y1']-e['p']['y0'] > 2]; zz = sorted({round((p['z0']+p['z1'])/2, 3) for p in dk}); L1 = max(e['p']['z1'] for e in K.hop); r = max(p['x1'] for p in dk)
    for x in (-r+.32, 0, r-.32): 
        for a, b in zip([0]+zz, zz+[L1-.03]): g.thanh((x, -.165, a-.1*(a > 0)), (x, -.165, b), .16, .19, 'GoDam', n=3, chay=.12, reu=.2, loai='dam')
    for i, z in enumerate(zz): s = 1 if i % 2 else -1; g.thanh((s*(r-.1), -2.6, z+.16), (-s*(r-.1), -.5, z+.16), .1, .16, 'GoDam', n=3, chay=.12, reu=.4, loai='cheo')
LE = dict(sap=le(T.sap, 'Sap', sap('A')), sap_b=le(T.sap, 'Sap_B', sap('B')), sap_c=le(T.sap, 'Sap_C', sap('C')), gieng=le(T.gieng, 'Gieng', gieng), cong=le(T.cong, 'CongLang', cong), cautau=le(T.cautau, 'CauTau', cautau))
DANG = {n: globals()[n] for n in T.CT}
def dung(ma):
    if ma in LE: return LE[ma]()
    b, k, d = cong_thuc(ma); g = Nha(ma, sum(map(ord, ma))); g.khoi = []; g.duong = d or []; K = Doc(k, b); DANG[ma](g, K); return g, k, d, b, 'SM_Lang_'+k.ten
