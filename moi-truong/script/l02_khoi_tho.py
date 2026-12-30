# -*- coding: utf-8 -*-
"""L02: khối thô của làng. Mỗi công trình một FBX, va chạm UCX đúng theo từng hộp.
blender -b --factory-startup --python-exit-code 1 -P l02_khoi_tho.py
Ghi models/moi-truong/fbx/Village/SM_Lang_*.fbx, bo-tri/placements_lang.json, bo-tri/lang_ben.json, kit/reference/thu_lang.csv.
Hệ trục trong công thức (mét): x dọc mặt nhà, y lên, z ra phố, gốc ở tâm nhà trên mặt sàn. Lưới xuất ra: X = z (mặt tiền), Y = ±x, Z = y."""
import os, sys, json, math, random, csv
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
sys.path.insert(0, DVK+'/pipeline/lang'); sys.dont_write_bytecode = True
import numpy as np, bo_cuc as L
FBX = DVK+'/models/moi-truong/fbx/Village'; BT = L.BT
MAT = ['Da', 'Gach', 'Go', 'Vach', 'Mai', 'San']
F6 = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]

class Khoi:
    """Túi khối lồi 8 đỉnh. cham: có va chạm; thay: có hình."""
    def __init__(s, ten, hat=1): s.ten, s.ds, s.r = ten, [], random.Random(hat)
    def khoi8(s, P, m='Da', cham=True, thay=True): s.ds.append((np.array(P, float), m, cham, thay))
    def hop(s, x0, x1, y0, y1, z0, z1, m='Da', **k):
        if x1-x0 > .02 and y1-y0 > .02 and z1-z0 > .02: s.khoi8([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], m, **k)
    def xoay(s, c, kt, m='Go', ry=0, rx=0, rz=0, **k):
        cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
        R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])@np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        s.khoi8([np.array(c)+R@np.array([i*kt[0]/2, j*kt[1]/2, l*kt[2]/2]) for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)], m, **k)
    def dai(s, p, q, rong, day, nang=0, m='Go', **k):
        """Dải nối hai điểm: mặt trên đi qua p, q (nâng thêm nang), dày xuống dưới."""
        p, q = np.array(p, float), np.array(q, float); d = q-p; n = np.array([-d[2], 0, d[0]]); n = n/np.linalg.norm(n)*rong/2; u = np.array([0, nang, 0]); v = np.array([0, nang-day, 0])
        s.khoi8([a+b+c for a in (p, q) for b in (v, u) for c in (-n, n)], m, **k)
    def tron(s, x, z, r, y0, h, m='Da', n=12, day=.45, ho=(), do_=0):
        c = 1.
        for i in range(n):
            a = 2*math.pi*i/n; c = min(1, max(1-do_, c+(s.r.random()-.5)*do_*1.3)); lo = 2.4 if i in ho else 0
            if h*c > lo: s.xoay((x+math.sin(a)*r, y0+(lo+h*c)/2, z+math.cos(a)*r), (2*r*math.tan(math.pi/n)+.12, h*c-lo, day), m, ry=a)
    def tuong(s, x0, z0, x1, z1, y0, h, m='Da', day=.4, lo=(), do_=0, dau=0):
        """Tường thẳng, đỉnh vỡ theo do_, dau: chiều cao đầu hồi. lo: (u0, u1, v0, v1) tính từ đầu x0,z0 và chân tường."""
        dl = math.hypot(x1-x0, z1-z0); ax = abs(x1-x0) > abs(z1-z0); mep = sorted({0, dl, *[i*dl/max(1, round(dl/1.1)) for i in range(1, max(1, round(dl/1.1)))], *[u for q in lo for u in q[:2] if 0 < u < dl]}); c = 1-do_*.3*s.r.random()
        for a, b in zip(mep, mep[1:]):
            if b-a < .02: continue
            t = (a+b)/2/dl; c = min(1, max(1-do_, c+(s.r.random()-.5)*do_)); H = (h+dau*(1-abs(2*t-1)))*c; doan = [(0, H)]
            for u0, u1, v0, v1 in lo:
                if u0-.01 <= a and b <= u1+.01: doan = [w for p, q in doan for w in ((p, min(q, v0)), (max(p, v1), q)) if w[1]-w[0] > .05]
            for p, q in doan:
                if ax: X = sorted((x0+(x1-x0)*a/dl, x0+(x1-x0)*b/dl)); s.hop(X[0], X[1], y0+p, y0+q, z0-day/2, z0+day/2, m)
                else: Z = sorted((z0+(z1-z0)*a/dl, z0+(z1-z0)*b/dl)); s.hop(x0-day/2, x0+day/2, y0+p, y0+q, Z[0], Z[1], m)
    def nha(s, x, z, w, d, y=0, h=3, m='Da', cua=(), do_=0, dau=0, huong='x', cs=1, bo='', day=.4):
        """Bốn tường. cua: (mặt f|b|l|r, tâm theo x hoặc z, rộng, cao). huong: trục nóc. bo: mặt để trống. cs: số tầng cửa sổ."""
        for f in 'fblr':
            if f in bo: continue
            fb = f in 'fb'; a0, dl = (x-w/2, w) if fb else (z-d/2, d); k = z+(d/2 if f == 'f' else -d/2) if fb else x+(w/2 if f == 'r' else -w/2); lo = [(c-r/2-a0, c+r/2-a0, -.1, cao) for g, c, r, cao in cua if g == f]
            n = int(dl//2.6)
            for t in range(cs):
                for i in range(n):
                    u = dl*(i+.5)/n
                    if not any(q[0]-.7 < u < q[1]+.7 for q in lo) and (t+1)*2.9 <= h+.6: lo.append((u-.45, u+.45, t*2.9+1.05, t*2.9+2.05))
            g = dau if (fb and huong == 'z') or (not fb and huong == 'x') else 0
            if fb: s.tuong(a0, k, a0+dl, k, y, h, m, day, lo, do_, g)
            else: s.tuong(k, a0, k, a0+dl, y, h, m, day, lo, do_, g)
    def san(s, x0, x1, z0, z1, y, lo=(), m='San', day=.2):
        X = sorted({x0, x1, *[v for q in lo for v in q[:2] if x0 < v < x1]}); Z = sorted({z0, z1, *[v for q in lo for v in q[2:] if z0 < v < z1]})
        for a, b in zip(X, X[1:]):
            for c, d in zip(Z, Z[1:]):
                if not any(q[0] <= (a+b)/2 <= q[1] and q[2] <= (c+d)/2 <= q[3] for q in lo): s.hop(a, b, y-day, y, c, d, m)
    def lan_can(s, *P, cao=1., m='Go'):
        for p, q in zip(P, P[1:]): s.dai(p, q, .1, 1., cao, m, thay=False); s.dai(p, q, .1, .12, cao, m, cham=False); s.dai(p, q, .06, .08, cao*.55, m, cham=False)
    def thang(s, p, q, rong, m='Go'):
        """Cầu thang: dốc phẳng để đi, bậc chỉ có hình. p dưới, q trên."""
        p, q = np.array(p, float), np.array(q, float); n = max(2, round((q[1]-p[1])/.19)); s.dai(p, q, rong, .3, m=m, thay=False); d = q-p
        for i in range(n):
            a, b = p+d*i/n, p+d*(i+1)/n; a[1] = b[1] = p[1]+d[1]*(i+.6)/n; s.dai(a, b, rong, .16, m=m, cham=False)
    def keo(s, x, z, w, d, y, rh, huong='x', con=.65, buoc=1.2):
        """Vì kèo cháy, không va chạm (nằm trên 4 m)."""
        dl, nua = (w, d/2) if huong == 'x' else (d, w/2); n = round(dl/buoc)
        for i in range(n+1):
            for sg in (-1, 1):
                if s.r.random() > con: continue
                o = -dl/2+i*dl/n; k = 1 if s.r.random() < .75 else .55; a, b = (o, y, sg*nua), (o, y+rh*k, sg*nua*(1-k)); P = [(x+v[0], v[1], z+v[2]) if huong == 'x' else (x+v[2], v[1], z+v[0]) for v in (a, b)]; s.dai(*P, .2, .24, m='Mai', cham=False)
        if huong == 'x': s.hop(x-dl/2, x+dl*.1, y+rh-.25, y+rh, z-.12, z+.12, 'Mai', cham=False)
        else: s.hop(x-.12, x+.12, y+rh-.25, y+rh, z-dl/2, z+dl*.1, 'Mai', cham=False)

# ---------------------------------------------------------------- công thức. Trả về (khối, đường đi thử [(x, z, y, ghi chú)])
def mong(k, b, cua_x):
    k.hop(-b['w']/2-.2, b['w']/2+.2, -1.3, 0, -b['d']/2-.2, b['d']/2+.2)
    z0 = b['d']/2+.2; g = lambda x, z: float(L.cao(*(b['tam']+b['f']*z+b['t']*x)))-b['san']; ha = max(.05, -g(cua_x, z0+1.2)); dl = max(.8, ha*2.4); ha = max(.05, -g(cua_x, z0+dl))
    k.dai((cua_x, 0, z0-.05), (cua_x, -ha-.03, z0+dl), 2.4, .5, m='Da')
def chan_cua(k, x, z, rong=1.8): k.xoay((x, .75, z), (rong+.1, 1.5, .7), 'Go', rz=.12)      # xà đổ chặn cửa: chỉ nhìn vào
def hiephoi(b):
    k = Khoi('HiepHoi', 3); mong(k, b, -2.4); y2 = 3.4
    k.nha(-2.4, -1.2, 12.6, 8.8, 0, y2-.2, cua=[('f', -2.4, 1.8, 2.7), ('r', 1.5, 1.6, 2.4)]); k.nha(-2.4, -1.2, 12.6, 8.8, y2, 3.2, do_=.55, dau=4, cua=[('f', -4, 1.9, 9)])
    k.san(-8.7, 3.9, -5.6, 5, y2, [(-2.3, 1.7, -5.5, -3.7), (1.2, 3, .2, 2.2)]); k.thang((2.6, 0, -4.6), (-2.3, y2, -4.6), 1.8, 'Da'); k.lan_can((-2.3, y2, -3.65), (1.75, y2, -3.65), (1.75, y2, -5.4)); k.lan_can((1.15, y2, 2.9), (1.15, y2, .1), (3.7, y2, .1))
    for i in range(6): x = -8.7+2.52*i; k.hop(x-.28, x+.28, 0, 2.9, 4.42, 4.98)
    k.hop(-8.9, 4.1, 2.75, 3.2, 4.4, 5); k.tuong(-8.8, 5, 4, 5, y2, 1.05, day=.3); k.tuong(-8.75, 3.3, -8.75, 5, y2, 1.05, day=.3); k.tuong(3.95, 3.3, 3.95, 5, y2, 1.05, day=.3)
    k.nha(6.3, 2.8, 4.7, 4.7, 0, 12, do_=.12, cua=[('l', 1.5, 1.6, 2.4)], cs=4)
    for x in (-8, -4.4, -.8, 2.8): k.hop(x-.45, x+.45, 0, 4.6, -6.1, -5.6)
    k.keo(-2.4, -1.2, 12.6, 8.8, y2+3, 4.6)
    return k, [(-2.4, 8, 0), (-2.4, 1, 0), (3, -1.5, 0), (3.2, -4.6, 0), (-3.4, -4.6, y2), (-4, -1.5, y2), (-4, 3.9, y2, 'ngam')]
def nguyen(b):
    k = Khoi('NhaNguyen', 5); mong(k, b, 0); k.nha(0, .1, 6.4, 9.2, 0, 5.4, bo='f', do_=.5, cua=[('b', 0, 4, 9)], cs=0); k.tron(0, -4.2, 2.6, 0, 4.4, do_=.45, n=14, ho=(12, 13, 0, 1, 2) and ())
    k.ds = [q for q in k.ds if not (abs(q[0][:, 0].mean()) < 2.3 and -4.2 < q[0][:, 2].mean() < 0 and q[0][:, 1].max() > .5)]      # mở hậu cung vào lòng nhà
    for i in range(-5, 6):
        x = i*.64; u = abs(i)/5; h = 13 if i in (0, -1) else 7.5 if i == 1 else (9.6-u*3)*(1 if i < 0 else .6); lo = 3.1 if abs(i) <= 1 else 0
        for p, q in ([(lo, 6), (7.6, 9.4), (11.2, 13)] if i == 0 else [(lo, h)]):
            if h > p: k.hop(x-.32, x+.32, p, min(h, q), 4.75, 5.6)
    for x in (-3.8, 3.8):
        for z in (-3, -.2, 2.6): k.hop(x-.45, x+.45, 0, 3.6, z-.45, z+.45)
    k.keo(0, .1, 6.4, 9, 5.2, 4, 'z', .5)
    return k, [(0, 9.5, 0), (0, 3, 0), (0, -4, 0)]
def loren(b):
    k = Khoi('LoRen', 7); mong(k, b, 2.4); k.tron(-3.2, -.6, 2.8, 0, 7, do_=.35, ho=(3,)); k.nha(2.4, -.6, 7, 6.4, 0, 3.6, bo='fl', do_=.35); k.tuong(-.9, -3.8, -.9, -1.8, 0, 3.4)
    for x in (-1.1, 5.8): k.hop(x-.3, x+.3, 0, 3.1, 2.6, 3.2)
    k.hop(-1.4, 6.1, 3.1, 3.6, 2.6, 3.2); k.hop(3.8, 5.5, 0, 9, -3.9, -2.2); k.hop(1.6, 2.5, 0, .85, -.6, .1, 'Go'); k.keo(2.4, -.6, 7, 6.4, 3.6, 1.6)
    return k, [(2.4, 7.5, 0), (2.4, 1.6, 0), (.6, -1.2, 0), (-2.8, -.6, 0)]
def quanruou(b):
    k = Khoi('QuanRuou', 9); mong(k, b, -2.4); y2 = 3.2
    k.nha(-2.4, 0, 8, 8.4, 0, y2-.2, 'Gach', cua=[('f', -2.4, 1.8, 2.5), ('r', -.4, 1.6, 2.3)]); k.nha(-2.4, .3, 8.6, 9, y2, 2.7, 'Vach', do_=.25, day=.3, cua=[('f', -1.5, 2.4, 9)]); k.nha(-2.4, .4, 9.2, 9.6, y2+2.7, 2, 'Vach', do_=.95, dau=3.8, huong='z', day=.3, bo='f', cs=0)
    k.san(-6.7, 1.9, -4.2, 4.8, y2, [(-4.4, -.7, -4.1, -2.4), (-6.2, -4.6, 1.8, 3.6)]); k.san(-3.1, .1, 4.8, 6.2, y2); k.thang((0, 0, -3.25), (-4.4, y2, -3.25), 1.6); k.lan_can((-4.4, y2, -2.35), (-.65, y2, -2.35), (-.65, y2, -4)); k.lan_can((-6.5, y2, 1.75), (-4.55, y2, 1.75), (-4.55, y2, 3.65), (-6.5, y2, 3.65)); k.lan_can((-3.1, y2, 4.7), (-3.1, y2, 6.15), (.1, y2, 6.15), (.1, y2, 4.7))
    for x in (-3, 0): k.dai((x, 1.9, 4.2), (x, 3, 6), .2, .2, cham=False)
    k.nha(4.5, -1.2, 4.8, 6.6, 0, 5.2, 'Gach', do_=.45, dau=2.4, cua=[('l', -.4, 1.6, 2.3)], cs=2); k.hop(.8, 2, 0, 12.2, -4, -2.8); k.keo(-2.4, .4, 9.2, 9.6, 7.9, 3.8, 'z', .55)
    return k, [(-2.4, 8.5, 0), (-2.4, 1, 0), (.7, -1, 0), (.4, -3.25, 0), (-5.4, -3.25, y2), (-5.2, 0, y2), (-1.5, 2.5, y2), (-1.5, 5.4, y2, 'ngam')]
def quanan(b):
    k = Khoi('QuanAn', 11); mong(k, b, 0); y2 = 3.1
    k.nha(0, -.7, 12.4, 7, 0, y2-.2, cua=[('f', 0, 1.8, 2.5)]); k.nha(0, -.7, 12.4, 7, y2, 2.6, 'Vach', do_=.35, dau=3.6, day=.3, cua=[('f', 0, 1.8, 2.3)])
    k.san(-6.2, 6.2, -4.2, 4.3, y2, [(.6, 4.3, -4.1, -2.3), (3.9, 6.2, 2.8, 4.3), (-5.4, -3.8, .2, 1.9)]); k.thang((5, 0, -3.1), (.6, y2, -3.1), 1.6); k.lan_can((.6, y2, -2.25), (4.35, y2, -2.25), (4.35, y2, -4)); k.lan_can((-5.45, y2, 2.5), (-5.45, y2, .15), (-3.75, y2, .15), (-3.75, y2, 2.5)); k.lan_can((-6.1, y2, 2.9), (-6.1, y2, 4.25), (3.85, y2, 4.25), (3.85, y2, 2.9))
    for i in range(6): x = -6+2.4*i; k.hop(x-.12, x+.12, 0, y2-.2, 4, 4.24, 'Go')
    k.hop(-5.9, -4.6, 0, 9.8, -4.3, -3.1); k.keo(0, -.7, 12.4, 7, y2+2.6, 3.6)
    return k, [(1.2, 7.5, 0), (0, 5.3, 0), (0, 1, 0), (5.3, -1, 0), (5.5, -3.1, 0), (-.4, -3.1, y2), (-1, -1, y2), (0, 1.5, y2), (0, 3.6, y2, 'ngam')]
def kho(b):
    k = Khoi('KhoHang', 13); mong(k, b, 0); k.nha(0, -.6, 15.4, 8.6, 0, 3.1, 'Gach', do_=.75, cua=[('f', 0, 2.4, 9)])
    for i in range(6):
        for z in (-3.4, 1.8): x = -7+2.8*i; k.hop(x-.16, x+.16, 0, 2+3.4*k.r.random(), z-.16, z+.16, 'Go')
    k.nha(4.6, 3.5, 3.6, 2.6, 0, 6.6, 'Go', do_=.4, dau=2, huong='z', bo='b', day=.25, cs=2); k.dai((4.6, 6.6, 4), (4.6, 7.2, 6.4), .3, .3, cham=False)
    for i in range(3): k.dai((-6+4*i, .4, -3), (-4.6+4*i, 3.6, 1.5), .25, .25, m='Mai', cham=False)
    return k, [(0, 8.5, 0), (0, 0, 0), (-5.6, -1, 0), (5.6, -1, 0)]
def thapcanh(b):
    k = Khoi('ThapCanh', 15); mong(k, b, .7); k.nha(0, 0, 4.9, 4.9, 0, 3, day=.3, cs=0, cua=[('f', .7, 1.5, 2.2)]); c, w = 1.8, 1.
    G = [(-c, -c), (-c, c), (c, c), (c, -c), (-c, -c)]; e = .5
    for i in range(4):
        (x0, z0), (x1, z1) = G[i], G[i+1]; dx, dz = np.sign(x1-x0), np.sign(z1-z0); y0, y1 = 2.1*i, 2.1*(i+1); p, q = (x0+dx*e, y0, z0+dz*e), (x1-dx*e, y1, z1-dz*e); k.thang(p, q, w)
        if i < 3: k.hop(x1-e, x1+e, y1-.16, y1, z1-e, z1+e, 'San')
        nx, nz = (-dz if i % 2 else dz, dx); tr = lambda P, s_: (P[0]+(s_*.47 if dz else 0), P[1], P[2]+(s_*.47 if dx else 0)); trong = -np.sign(x0) if dz else -np.sign(z0)
        k.lan_can(tr(p, trong), tr(q, trong)); k.lan_can(tr(p, -trong), tr(q, -trong))
    k.lan_can((-2.27, 2.1, 1.3), (-2.27, 2.1, 2.27), (-1.3, 2.1, 2.27)); k.lan_can((1.3, 4.2, 2.27), (2.27, 4.2, 2.27), (2.27, 4.2, 1.3)); k.lan_can((2.27, 6.3, -1.3), (2.27, 6.3, -2.27), (1.3, 6.3, -2.27))
    for x in (-2.4, 2.4):
        for z in (-2.4, 2.4): k.hop(x-.13, x+.13, 3, 9.6 if x*z > 0 else 11, z-.13, z+.13, 'Go')
    k.san(-2.4, 2.4, -2.4, 2.4, 8.4, [(-1.3, 2.4, -2.4, -1.3), (1.2, 2.4, -1.3, -.1)]); k.lan_can((-2.35, 8.4, -2.35), (-2.35, 8.4, 2.35), (2.35, 8.4, 2.35), (2.35, 8.4, -.05), (1.15, 8.4, -.05), (1.15, 8.4, -1.25), (-1.25, 8.4, -1.25)); k.lan_can((-1.35, 8.4, -2.35), (-2.35, 8.4, -2.35))
    return k, [(.7, 6, 0), (.7, 1.1, 0), (0, -.6, 0), (-1.1, -1.8, 0), (-1.8, -1.8, 0), (-1.8, 1.8, 2.1), (1.8, 1.8, 4.2), (1.8, -1.8, 6.3), (-1.8, -1.8, 8.4), (-1.6, .2, 8.4), (0, 1.5, 8.4, 'ngam')]
def chuong(b):
    k = Khoi('ChuongNgua', 17); mong(k, b, 0); k.nha(0, -2.1, 11.6, 2.6, 0, 2.6, 'Go', bo='f', do_=.4, day=.25, cs=0); k.nha(-4.5, 1.2, 2.6, 4, 0, 3, 'Go', do_=.4, dau=1.6, huong='z', day=.3); k.nha(4.6, 1.1, 2.4, 3.8, 0, 2.2, 'Go', do_=.6, dau=1.2, huong='z', day=.25)
    for x in (-1.9, 1.9): k.hop(x-.14, x+.14, 0, 2.4, -.9, -.62, 'Go')
    k.lan_can((-3.1, 0, 3.2), (-1.1, 0, 3.2)); k.lan_can((1.1, 0, 3.2), (3.3, 0, 3.2)); k.keo(0, -2.1, 11.6, 2.8, 2.5, 1)
    return k, [(0, 7, 0), (0, 1, 0), (0, -2, 0)]
def gaccong(b):
    k = Khoi('NhaGacCong', 19); mong(k, b, -1.4); k.nha(-1.4, 0, 4.8, 5.6, 0, 6.6, do_=.3, cua=[('f', -1.4, 1.6, 2.4)], cs=2); k.nha(2.5, -.2, 2.8, 5, 0, 2.6, 'Go', do_=.5, day=.25); chan_cua(k, -1.4, 2.6); return k, None
def nha1(b):
    k = Khoi('NhaDan1', 21); mong(k, b, -.9); k.nha(-.9, -.4, 5.6, 5.8, 0, 6.2, do_=.45, cua=[('f', -.9, 1.6, 2.4)], cs=2); chan_cua(k, -.9, 2.3)
    for i in range(3, 9): k.hop(2.3, 3.5, 0, 3.1*(i+1)/9, 2.6-.52*(i+1), 2.6-.52*i)
    k.san(-3.6, 1.7, 2.5, 3.5, 3.1, [(-1.6, .2, 2, 4)], 'Go', .14); return k, None
def nha2(b):
    k = Khoi('NhaDan2', 23); mong(k, b, 0); k.nha(0, 0, 6.2, 6.6, 0, 1.6, do_=.3, dau=3.4, huong='z', cua=[('f', 0, 1.5, 2.2)], cs=0); chan_cua(k, 0, 3); k.keo(0, 0, 8, 7, .7, 4.3, 'z', .8, 1); return k, None
def nha3(b):
    k = Khoi('NhaDan3', 25); mong(k, b, .4); k.nha(.4, 0, 6.2, 5.8, 0, 2.7, 'Go', cua=[('f', .4, 1.6, 2.3)]); k.nha(.4, .1, 7, 6.6, 2.7, 1.6, 'Go', do_=.55, dau=2.6, huong='z', day=.25, cs=0); chan_cua(k, .4, 2.6); k.hop(2.9, 3.9, 0, 7.4, -2.9, -1.9); k.keo(.4, .1, 7, 6.6, 4.2, 2.6, 'z', .5); return k, None
def nha4(b):
    k = Khoi('NhaDan4', 27); mong(k, b, 0); k.nha(0, -.6, 6.4, 5.2, 0, 2.1, 'Vach', do_=.35, day=.3, cua=[('f', 0, 1.4, 2)]); chan_cua(k, 0, 1.7); k.keo(0, -.6, 7.6, 6.4, 1.9, 2.9, 'x', .8, .9); k.lan_can((-3.8, 0, 3.2), (-.9, 0, 3.2)); k.lan_can((.9, 0, 3.2), (3.8, 0, 3.2)); return k, None
def lobanh(b):
    k = Khoi('LoBanh', 29); mong(k, b, -1.2); k.nha(-1.2, 0, 6.2, 7.2, 0, 4.8, 'Gach', do_=.3, dau=2.8, huong='z', cua=[('f', -1.2, 1.6, 2.4)], cs=1); chan_cua(k, -1.2, 3.3); k.tron(3.1, -1.4, 1.4, 0, 1.6, 'Gach', 10); k.hop(2.6, 3.6, 0, 6.4, -3.8, -2.8, 'Gach'); k.keo(-1.2, 0, 6.2, 7.2, 4.8, 2.8, 'z', .6); return k, None
def duoc(b):
    k = Khoi('TiemDuoc', 31); mong(k, b, -.9); k.nha(-.9, 0, 4.8, 6.2, 0, 2.8, cua=[('f', -.9, 1.5, 2.3)]); k.nha(-.9, .2, 5.6, 7, 2.8, 2.5, 'Vach', do_=.45, dau=3, huong='z', day=.3, cs=1); chan_cua(k, -.9, 2.8); k.tron(2.5, 2.2, 1.2, 0, 6, 'Vach', 10, .3, do_=.35); k.nha(2.8, -1.7, 2, 3.8, 0, 2, 'Go', do_=.5, day=.2, cs=0); k.keo(-.9, .2, 5.6, 7, 5.2, 3, 'z', .5); return k, None
CT = dict(hiephoi=hiephoi, nguyen=nguyen, loren=loren, quanruou=quanruou, quanan=quanan, kho=kho, thapcanh=thapcanh, chuong=chuong, gaccong=gaccong, nha1=nha1, nha2=nha2, nha3=nha3, nha4=nha4, lobanh=lobanh, duoc=duoc)
# vật lẻ: gốc ở mặt đất, X lưới = z
def sap():
    k = Khoi('Sap', 41); k.hop(-1.3, 1.3, .84, .96, -.7, .7, 'Go'); k.hop(-1.2, 1.2, 0, .84, -.6, .6, 'Go', thay=False)
    for x in (-1.2, 1.2):
        for z in (-.6, .6): k.hop(x-.06, x+.06, -.3, 2.3 if x*z > 0 else 1.5, z-.06, z+.06, 'Go', cham=False)
    k.xoay((0, 2.2, 0), (2.8, .06, 1.9), 'Mai', rx=.25, cham=False); return k
def gieng():
    k = Khoi('Gieng', 43); k.tron(0, 0, 1.1, -.4, 1.3, n=10, day=.35); k.hop(-.8, .8, -.4, .7, -.8, .8, 'San')
    for x in (-1.15, 1.15): k.hop(x-.09, x+.09, 0, 2.8, -.09, .09, 'Go')
    k.hop(-1.5, 1.5, 2.65, 2.9, -.15, .15, 'Go', cham=False); return k
def cong():
    k = Khoi('CongLang', 45)
    for x in (-3.4, 3.4): k.hop(x-.6, x+.6, -.6, 2.6 if x < 0 else 1.7, -.6, .6)
    k.dai((3.2, 1.9, 0), (4.6, .2, 2.6), .3, .3, cham=False); return k
def thuyen():
    k = Khoi('Thuyen', 47)
    for i, (a, b, c, d) in enumerate(((-4, -2.4, .3, 1.1), (-2.4, 0, 1.1, 1.3), (0, 2.4, 1.3, 1.1), (2.4, 4, 1.1, .3))):
        for sg in (-1, 1): k.khoi8([(x, y, sg*(w*(1 if y > 0 else .6)+o)) for x, w in ((a, c), (b, d)) for y in (-.3, 1.1+(.35 if abs(x) > 3 else 0)) for o in (0, .12)], 'Go')
        k.hop(a, b, -.3, .15, -min(c, d)*.8, min(c, d)*.8, 'Go')
    return k
def chong():
    k = Khoi('Chong', 49)
    for i in range(5): k.dai((-1+.5*i, -.2, -.7), (-1+.5*i+.1, 1.7, .8), .13, .13, cham=False)
    k.hop(-1.1, 1.2, 0, 1.4, -.3, .5, thay=False); k.hop(-1.2, 1.3, .75, .9, -.05, .1, 'Go', cham=False); return k
def rao():
    k = Khoi('RaoChan', 51); k.hop(-1.5, 1.5, -.2, .9, -.35, .35, 'Go'); k.xoay((.3, 1.1, 0), (2.6, .16, .2), rz=.2, cham=False); return k
def xe():
    k = Khoi('Xe', 53); k.xoay((0, .75, 0), (2.6, .2, 1.4), rz=.18); k.hop(-1.2, 1.2, 0, .7, -.7, .7, thay=False); [k.xoay((-.5, .6, z), (1.1, 1.1, .1), cham=False) for z in (-.85, .85)]; return k
def co():
    k = Khoi('CoTran', 55); k.xoay((0, 1.3, 0), (.09, 2.9, .09), rz=.12, cham=False); k.hop(-.5, .75, 1.7, 2.5, -.02, .02, 'Mai', cham=False); return k
def cautau():
    """x ngang cầu, z dọc trục từ gốc cầu ra biển; y=0 là mặt cầu."""
    k = Khoi('CauTau', 57); c = L.CAU_TAU; dl = c['lui']+c['dai']; r = c['rong']/2; n = round(dl/.5); day = -c['san']; k.hop(-r, r, -.3, 0, 0, dl, 'San', thay=False)
    for i in range(n):
        a = 0
        if i > n*.45 and k.r.random() < .3: a = r*.7*k.r.random()+.2      # ván gãy một bên, va chạm vẫn liền
        k.hop(-r+(a if i % 2 else 0), r-(0 if i % 2 else a), -.12, 0, i*dl/n+.02, (i+1)*dl/n-.02, 'San', cham=False)
    for i in range(9):
        z = 2+i*(dl-2.4)/8
        for x in (-r+.1, r-.1): k.hop(x-.16, x+.16, day-6, (.9 if (i+(x > 0)) % 3 else -.1), z-.16, z+.16, 'Go')
        k.hop(-r, r, -.42, -.14, z-.12, z+.12, 'Go', cham=False)
    return k

def the_gioi(b, x, z): return b['tam']+b['f']*z+b['t']*x
def main():
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    ml = {n: bpy.data.materials.new('M_Tho_'+n) for n in MAT}; os.makedirs(FBX, exist_ok=True); bc = {}
    def luoi(ten, V, F, mi, uv):
        me = bpy.data.meshes.new(ten); me.from_pydata(V, [], F); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(uv, float).ravel())
        if mi is not None:
            for n in MAT: me.materials.append(ml[n])
            me.polygons.foreach_set('material_index', mi)
            c = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); c.data.foreach_set('color', np.tile([.2, 0, 1, .5], len(me.loops)).astype('f'))
        me.update(); o = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(o); return o
    def xuat(k, s=1):
        ten = 'SM_Lang_'+k.ten; V, F, mi, uv, ob = [], [], [], [], []; n_ucx = 0
        for P, m, cham, thay in k.ds:
            Q = np.column_stack([P[:, 2], -s*P[:, 0], P[:, 1]]); c = Q.mean(0); fs = []      # Blender: Y = -Y của UE
            for f in F6:
                p = Q[list(f)]; n = np.cross(p[1]-p[0], p[2]-p[0]); fs.append(f if n@(p.mean(0)-c) > 0 else f[::-1])
            def uvs(f): p = Q[list(f)]; n = abs(np.cross(p[1]-p[0], p[2]-p[0])); a = int(n.argmax()); return [(q[(a+1) % 3]/2, q[(a+2) % 3]/2) for q in p]
            if thay: o = len(V); V += Q.tolist(); F += [tuple(o+i for i in f) for f in fs]; mi += [MAT.index(m)]*6; uv += [t for f in fs for t in uvs(f)]
            if cham: ob.append(luoi('UCX_%s_%03d' % (ten, n_ucx), Q.tolist(), fs, None, [t for f in fs for t in uvs(f)])); n_ucx += 1
        dung = sorted(set(mi)); o = luoi(ten, V, F, mi, uv); me = o.data      # bỏ slot không dùng
        for i in reversed(range(len(MAT))):
            if i not in dung: me.materials.pop(index=i)
        me.polygons.foreach_set('material_index', [dung.index(i) for i in mi]); ob.insert(0, o); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ob]; bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=FBX+'/'+ten+'.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False)
        for q in ob: d = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(d)
        A = np.vstack([q[0] for q in k.ds]); bc[ten] = dict(khoi=len(k.ds), ucx=n_ucx, cao=round(float(A[:, 1].max()), 2)); return ten
    dat = []; thu = {}
    def them(a, x, y, z, yaw, nhom, cham=True): dat.append(dict(asset=a, x=round(float(x)*100, 1), y=round(float(y)*100, 1), z=round(float(z)*100, 1), yaw=round(float(yaw) % 360, 2), pitch=0, roll=0, scale=1.0, group=nhom, collide=cham))
    duong = []
    for ma in [n[0] for n in L.NHA]:
        b = L.nha(ma); g = L.luoi_nha(b); b['san'] = float(L.cao(g[:, 0], g[:, 1]).max())+.15; k, d = CT[ma](b); s = 1 if b['trong'] else -1
        them(xuat(k, s), *b['tam'], b['san'], b['az']+(0 if b['trong'] else 180), 'nha')
        if d:
            assert b['vao'], ma; thu[ma] = [(ma+'_%d' % (i+1), *the_gioi(b, q[0], q[1]), None if i == 0 else b['san']+q[2], q[3] if len(q) > 3 else '') for i, q in enumerate(d)]; duong.append(np.linspace(the_gioi(b, d[0][0], d[0][1]), the_gioi(b, d[1][0], d[1][1]), 12))
    V = L.min_(L.PHO); duong = np.vstack(duong+[V]); r = random.Random(7); sp = [(L.CHO[0]+7.6*math.cos(a), L.CHO[1]+7.6*math.sin(a), math.degrees(a)+90+r.random()*20-10) for a in (i*math.pi/6 for i in range(12))]+[(-13, 75.2, 100), (-9, 82.6, 95), (11, 75, 82), (22, 79.6, 72), (33, 69, 65)]
    gi = np.array(L.LOI_GIENG); gd = np.vstack([np.linspace(gi[i], gi[i+1], 20) for i in range(2)]+[np.linspace((-45, 66.5), gi[0], 20), np.linspace((-45, 66.5), (-55, 78), 20)]); ten = xuat(sap()); n = 0
    nhas = [L.nha(q[0]) for q in L.NHA]; dv = np.vstack([np.linspace(V[i], V[i+1], 12) for i in range(len(V)-1)])
    for x, y, yaw in sp:
        if n < 12 and np.linalg.norm(duong-(x, y), axis=1).min() > 2.6 and np.linalg.norm(gd-(x, y), axis=1).min() > 2.4:
            if min(float(L.cach(np.array([(x, y)]), b)[0]) for b in nhas) < 1.0: print('sap trong nha, bo', round(x, 1), round(y, 1)); continue
            a = math.radians(yaw+90); hop = np.array([(i*1.4*math.cos(a)-j*.95*math.sin(a), i*1.4*math.sin(a)+j*.95*math.cos(a)) for i in np.linspace(-1, 1, 9) for j in np.linspace(-1, 1, 7)]); x0, y0 = x, y
            for _ in range(60):      # đẩy dần ra khỏi lòng phố 5 m
                kc = np.linalg.norm((hop+(x, y))[:, None]-dv[None], axis=2)
                if kc.min() >= L.RONG_PHO/2+.05: break
                h = np.array((x, y))-dv[int(np.linalg.norm(dv-(x, y), axis=1).argmin())]; h /= np.linalg.norm(h); x, y = x+h[0]*.05, y+h[1]*.05
            dich = math.hypot(x-x0, y-y0); assert dich < 1.5, ('sap doi qua xa', x0, y0, dich); them(ten+('_C' if n % 3 == 1 else ''), x, y, L.cao(x, y), yaw+90, 'cho'); n += 1
            if dich: print('sap doi', round(dich, 2), 'm, cach nha', round(min(float(L.cach(np.array([(x, y)]), b)[0]) for b in nhas), 1))
    bc['sap'] = n; them(xuat(gieng()), *L.GIENG, L.cao(*L.GIENG), 30, 'cho'); t = V[10]-V[8]; i = int(np.argmin(np.linalg.norm(V-(-60, 50), axis=1))); t = V[i+1]-V[i]; them(xuat(cong()), *V[i], L.cao(*V[i]), math.degrees(math.atan2(t[1], t[0])), 'cong')
    noi, bo, goc, dau = L.ben(); them(xuat(cautau()), *goc, L.CAU_TAU['san'], L.GOC_BIEN, 'ben'); json.dump(dict(_doc='Cầu tàu, cm: b5_canh dời tường biển ra quanh mặt cầu', goc=[round(v*100, 1) for v in goc], dau=[round(v*100, 1) for v in dau], rong=L.CAU_TAU['rong']*100, san=L.CAU_TAU['san']*100), open(BT+'lang_ben.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    BF = json.load(open(DVK+'/pipeline/lang/bai_tran.json', encoding='utf-8')); tn = {}
    for q in BF:
        f = dict(thuyen=thuyen, chong=chong, rao=rao, xe=xe, co=co).get(q[0])
        if not f: continue
        if q[0] not in tn: tn[q[0]] = xuat(f())
        # chỗ đặt do l07_tran.py ghi vào de-xuat/placements_lang_tran.json
    json.dump(dat, open(BT+'placements_lang.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # đường đi thử: theo phố, tới nhà nào thì rẽ vào nhà đó rồi quay ra đúng lối cũ
    moc = [(i*12, [('V%02d' % (i+1), *p, None, '')]) for i, p in enumerate(L.PHO)]
    for ma, ds in thu.items(): i = int(np.argmin(np.linalg.norm(V-np.array(ds[0][1:3]), axis=1))); re_ = ('re_'+ma, *V[i], None, ''); moc.append((i+.5, [re_]+ds+[(q[0]+'_ve', *q[1:4], '') for q in ds[-2::-1]]+[re_]))
    di = [q for _, ds in sorted(moc, key=lambda m: m[0]) for q in ds]; D = {q[0]: q for q in L.diem()}; di += [(q[0]+'_ve', *q[1:]) for q in reversed([m for _, ds in sorted(moc, key=lambda m: m[0]) for m in ds if m[0][0] == 'V' and int(m[0][1:]) >= 3])]
    pt = lambda n, gc='': (n, D[n][1], D[n][2], D[n][3], gc); ra = ['D01']+['D%02d' % i for i in range(2, 8)]+['T01', 'T02']; di += [pt('G01'), pt('G02', 'nhin'), pt('G01')]+[('V03', *L.PHO[2], None, '')]+[pt(n, 'nhin' if n == 'T02' else '') for n in ra]+[pt(n) for n in ra[-2::-1]]+[('V02', *L.PHO[1], None, ''), ('V01', *L.PHO[0], None, '')]
    with open(DVK+'/kit/reference/thu_lang.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['ten', 'x', 'y', 'z', 'viec', 'nhin_x', 'nhin_y', 'nhin_z'])
        for ten_, x, y, z, gc in di:
            z = float(L.cao(x, y)) if z is None else z; nh = [v*100 for v in L.NGAM[ten_.split('_')[0]][3]] if gc == 'ngam' else [v*100 for v in ((-45, 66.5, 10) if ten_ == 'G02' else (*L.P14, 12))] if gc == 'nhin' else ['', '', '']; w.writerow([ten_, round(x*100), round(y*100), round(z*100), gc and 'ngam', *nh])
    os.makedirs(DVK+'/kit/reports/LANG/L02', exist_ok=True); json.dump(bc, open(DVK+'/kit/reports/LANG/L02/khoi_tho.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for a, v in bc.items(): print(a, v)
    print('dat', len(dat), 'moc di', len(di))
if __name__ == '__main__': main()
