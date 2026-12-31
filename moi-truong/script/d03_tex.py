# -*- coding: utf-8 -*-
"""D03: texture riêng của lâu đài, tự vẽ. <python venv: numpy scipy opencv pillow> d03_tex.py [<thư mục data MPFB, để lấy da người CC0>] [tên...]
Ra models/moi-truong/textures/LauDai/T_Ld*_{BC,N,ORM}.png. BC.a = độ cao. Normal kiểu DirectX. ORM = AO, nhám, kim loại."""
import os, sys, math, glob, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
RA = DVK+'/models/moi-truong/textures/LauDai/'; ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); M3 = lambda x: np.repeat(x[..., None], 3, 2)
def nhieu(h, w, f, bac=4, hat=0, k=.5):
    """nhiễu lặp được, -1..1; f: số ô trên cạnh ngắn"""
    r = np.random.default_rng(hat); o = np.zeros((h, w), np.float32); a, t = 1., 0.
    for i in range(bac):
        q = f*2**i; ny, nx = max(2, round(q*h/min(h, w))), max(2, round(q*w/min(h, w)))
        if max(ny*2 > h, nx*2 > w): break
        g = np.pad(r.normal(size=(ny, nx)).astype(np.float32), 3, mode='wrap'); s = cv2.resize(g, None, fx=w/nx, fy=h/ny, interpolation=cv2.INTER_CUBIC); y0, x0 = round(3*h/ny), round(3*w/nx); o += a*s[y0:y0+h, x0:x0+w]; t += a*a; a *= k
    return np.clip(o/math.sqrt(t)/2, -1, 1)
def ghi(ten, bc, h, ro, me=0., cao=4., ao=None):
    os.makedirs(RA, exist_ok=True); H, W = h.shape; h = h.astype(np.float32); p = np.pad(h, 2, mode='wrap'); dx = cv2.Sobel(p, cv2.CV_32F, 1, 0, ksize=3)[2:-2, 2:-2]*cao; dy = cv2.Sobel(p, cv2.CV_32F, 0, 1, ksize=3)[2:-2, 2:-2]*cao; n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    if ao is None: q = np.pad(h, 40, mode='wrap'); ao = np.clip(1-1.6*np.maximum(0, cv2.GaussianBlur(q, (0, 0), 7)[40:-40, 40:-40]-h), .25, 1)
    b8 = lambda x: (np.clip(x, 0, 1)*255+.5).astype(np.uint8); F = lambda x: np.broadcast_to(np.asarray(x, np.float32), (H, W)); hh = (h-h.min())/max(1e-6, np.ptp(h))
    Image.fromarray(b8(np.dstack([bc, hh]))).save(RA+ten+'_BC.png'); Image.fromarray(b8(n*.5+.5)).save(RA+ten+'_N.png'); Image.fromarray(b8(np.dstack([F(ao), F(ro), F(me)]))).save(RA+ten+'_ORM.png'); print(ten, W, H, flush=True)
def det(H, W, so=128):
    """sợi dệt: độ cao 0..1"""
    y, x = np.mgrid[:H, :W].astype(np.float32); p = W/so; a, b = x/p+.12*nhieu(H, W, 20, 3, 5), y/p+.12*nhieu(H, W, 20, 3, 6); i, j = np.floor(a), np.floor(b); len_ = (i+j) % 2 == 0; u, v = a-i-.5, b-j-.5
    return np.where(len_, np.sqrt(np.clip(1-(2*u)**2*.95, 0, 1))*(.7+.3*np.cos(np.pi*v)), np.sqrt(np.clip(1-(2*v)**2*.95, 0, 1))*(.7+.3*np.cos(np.pi*u)))
def vai():
    H = W = 1024; d = det(H, W); n = nhieu(H, W, 5, 5, 1); f = nhieu(H, W, 90, 3, 2); k = .60*(.80+.28*d)*(1+.22*n+.14*f); ban = ss(.15, .7, nhieu(H, W, 4, 5, 3)); bc = M3(k)*np.array([1.02, 1, .95]); bc = bc*(1-.38*ban[..., None]*np.array([.6, .8, 1.])); ghi('T_LdVai', bc, d*.5+.25*f+.25*n, .92-.06*d, cao=1.6)
def giap():
    H = W = 1024; so = 24; p = W/so; y, x = np.mgrid[:H, :W].astype(np.float32); h = np.zeros((H, W), np.float32); r0, day = .60*p, .15*p; rng = np.random.default_rng(3); jt = rng.uniform(-.06, .06, (so*2, so, 2))
    for dj in range(-2, 3):
        for di in range(-1, 2):
            j = np.floor(y/(p/2)).astype(int)+dj; lech = (j % 2)*.5; i = np.floor(x/p-lech).astype(int)+di; t = jt[j % (so*2), i % so]; cx, cy = (i+lech+.5+t[..., 0])*p, (j+.5+t[..., 1])*p/2; X, Y = x-cx, y-cy; r = np.hypot(X, Y*1.12); q = np.abs(r-r0)/day; ngh = .5+.32*np.where(j % 2 == 0, 1, -1)*X/r0+.10*Y/r0; h = np.maximum(h, np.where(q < 1, np.sqrt(np.clip(1-q*q, 0, 1))*.35+ngh*.6, 0))
    ri = ss(.1, .75, nhieu(H, W, 6, 5, 4)+.25*nhieu(H, W, 60, 2, 9)); g = ss(.02, .45, h); bc = M3(.03+.40*g)*np.array([.98, 1, 1.03]); bc = bc*(1-.75*ri[..., None])+.75*ri[..., None]*np.array([.17, .085, .045])*(.3+g[..., None]); ghi('T_LdGiapXich', bc, h, .42+.38*ri+.1*(1-g), .92*g*(1-.75*ri), cao=2.5, ao=.25+.75*g)
def day_ben(H, W, day=.34, chu=2, lop=3):
    """dải tết ba sợi chạy dọc: trả (mặt nạ, độ cao); W rộng, H dài (chu vòng)"""
    y, x = np.mgrid[:H, :W].astype(np.float32); u = (x+.5)/W*2-1; t = y/H*2*np.pi*chu; m, h = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for k in range(lop): f = t+k*2*np.pi/lop; c = .62*np.sin(f); z = .5+.3*np.cos(2*f+k); d = np.abs(u-c)/(day*(1+.35*np.abs(np.cos(f)))); hh = np.where(d < 1, z+.4*np.sqrt(np.clip(1-d*d, 0, 1)), 0); m = np.maximum(m, ss(1, .82, d)); h = np.maximum(h, hh)
    return m, h
def tham():
    """thảm: U ngang (cả bề rộng), V lặp mỗi 4 m; mép vàng tết, giữa đỏ thẫm có ô thoi, con vật cách điệu"""
    W, H = 1024, 1024; d = det(H, W, 160); y, x = np.mgrid[:H, :W].astype(np.float32); u, v = x/W, y/H; do, vang, tham_ = np.array([.33, .018, .022]), np.array([.62, .40, .10]), np.array([.13, .012, .018]); bc = np.ones((H, W, 3))*do
    a, b = (u-.5)*4.5, v*6; q = np.abs((a+b) % 1-.5)+np.abs((a-b) % 1-.5); th = np.minimum(np.abs((a+b+.5) % 1-.5), np.abs((a-b+.5) % 1-.5)); trong = ss(.355, .345, np.abs(u-.5)); bc += (tham_-bc)*(ss(.055, .035, th)*trong)[..., None]
    A, B = ((a+b) % 1-.5), ((a-b) % 1-.5); X, Y = (A-B)*1.0, (A+B)*1.0; r, g = np.hypot(X, Y), np.arctan2(Y, X); hoa = ss(.03, 0, r-.17-.08*np.cos(4*g))*(1-ss(.03, 0, r-.07-.03*np.cos(4*g))); bc += (vang*.8-bc)*(hoa*trong*.85)[..., None]; cao = d*.4+hoa*trong*.25
    m, hh = day_ben(H, 90, chu=5)
    for x0 in (42, W-132): bc[:, x0:x0+90] = bc[:, x0:x0+90]*(1-m[..., None])+m[..., None]*vang*(.55+.5*hh[..., None]); cao[:, x0:x0+90] += .4*hh
    for c, w in ((26, 9), (146, 7), (W-147, 7), (W-27, 9)): k = ss(w+1.5, w-1.5, np.abs(x-c)); bc = bc*(1-k[..., None])+k[..., None]*vang; cao += .3*k
    n = nhieu(H, W, 5, 5, 8); f = nhieu(H, W, 100, 2, 9); bc *= (.62+.42*d)[..., None]*(1+.28*n+.2*f)[..., None]; bui = ss(.1, .8, nhieu(H, W, 3, 6, 10))[..., None]*.45; bc = bc*(1-bui)+bui*np.array([.13, .11, .085])*(.6+.5*d[..., None]); ghi('T_LdTham', np.maximum(bc, 0), cao+.12*f, .95-.08*d, cao=1.8)
def vang():
    H = W = 1024; n = nhieu(H, W, 6, 6, 21); f = nhieu(H, W, 60, 3, 22); x = np.zeros((H, W), np.float32); r = np.random.default_rng(4)
    for i in range(420): a = r.uniform(0, W, 2); g = r.uniform(0, np.pi); l = r.uniform(20, 160); cv2.line(x, tuple(int(q) for q in a), (int(a[0]+l*np.cos(g)), int(a[1]+l*np.sin(g))), float(r.uniform(.2, .8)), 1, cv2.LINE_AA)
    bu = ss(-.1, .8, n); vet = cv2.GaussianBlur(ss(.35, .75, nhieu(H, W, 24, 3, 23)), (0, 0), 1.5); bc = np.array([.83, .58, .22])*(1+.12*f)[..., None]; bc = bc*(1-.62*bu[..., None])+.62*bu[..., None]*np.array([.16, .10, .045]); ghi('T_LdVang', bc, .5+.12*n+.06*f-.25*vet-.12*x, .30+.34*bu+.12*x, .98-.45*bu, cao=2.2)
def da_ngai():
    """đá xám đậm mài nhẵn, vân mờ, nứt chân chim"""
    H = W = 2048; n = nhieu(H, W, 4, 7, 31); v = nhieu(H, W, 3, 6, 32); f = nhieu(H, W, 160, 3, 33); van = ss(.05, .0, np.abs(v)); nu = ss(.018, .0, np.abs(nhieu(H, W, 5, 5, 34)))*ss(.0, .3, nhieu(H, W, 3, 2, 35)); ro_ = ss(.35, .6, nhieu(H, W, 40, 4, 36)); k = .155*(1+.38*n+.22*f); bc = M3(k)*np.array([.97, 1., 1.05]); bc += (van*.035)[..., None]; bc *= (1-.75*nu-.25*ro_)[..., None]; ghi('T_LdDaNgai', np.maximum(bc, 0), .6+.10*n+.05*f-.45*nu-.18*ro_, .52+.16*ro_+.1*n, cao=3.2)
RUNE = 'ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ'
def rune():
    """dải rune khắc: 4 hàng, mỗi hàng 1/4 chiều cao, lặp theo U; vàng còn sót trong nét"""
    W, H = 2048, 1024; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); fo = next((p for p in ('C:/Windows/Fonts/seguihis.ttf',) if os.path.exists(p)), None); r = np.random.default_rng(7)
    ft = ImageFont.truetype(fo, 168)
    for h in range(4):
        n = 14
        for i in range(n): c = RUNE[int(r.integers(len(RUNE)))]; b = d.textbbox((0, 0), c, font=ft); cx = (i+.5)*W/n; d.text((cx-(b[0]+b[2])/2, (h+.5)*H/4-(b[1]+b[3])/2), c, fill=255, font=ft)
        [d.rectangle((0, y, W, y+7), fill=255) for y in (h*H//4+12, (h+1)*H//4-20)]
    k = cv2.GaussianBlur(np.asarray(im, np.float32)/255, (0, 0), 3.2); k = ss(.2, .8, k); n = nhieu(H, W, 5, 6, 41); f = nhieu(H, W, 80, 3, 42); con = k*ss(-.35, .1, nhieu(H, W, 7, 5, 43)); bc = M3(.17*(1+.35*n+.2*f)); bc = bc*(1-k[..., None]*.55); bc = bc*(1-con[..., None])+con[..., None]*np.array([.80, .55, .20])*(.75+.3*f[..., None]); ghi('T_LdRune', np.maximum(bc, 0), .7+.1*n+.05*f-.6*k, .62-.25*con, .92*con, cao=4.5, ao=1-.35*k)
def kinh():
    """kính ghép chì: một ô cửa cao, xanh lục và vàng kim, hoa văn thoi và mặt trời; tự vẽ"""
    W, H = 512, 2048; y, x = np.mgrid[:H, :W].astype(np.float32); u, v = x/W*2-1, y/W*2; r = np.random.default_rng(9); P = []
    for j in range(-1, 36):
        for i in range(-1, 9): P.append(((i+.5*(j % 2))*W/7.5, j*W/8.6))
    P = np.array(P)+r.normal(0, 5, (len(P), 2)); from scipy.spatial import cKDTree; dd, ii = cKDTree(P).query(np.stack([x.ravel(), y.ravel()], 1), k=2); chi = ss(5.5, 3., (dd[:, 1]-dd[:, 0])/2*1.6).reshape(H, W); ii = ii[:, 0].reshape(H, W); C = np.array([[.05, .42, .20], [.10, .55, .24], [.03, .28, .17], [.32, .58, .16], [.75, .56, .12]]); mau = C[r.choice(5, len(P), p=[.3, .26, .22, .14, .08])]
    for cy in (1.3, 4., 6.6):
        R = np.hypot(P[:, 0]/W*2-1, P[:, 1]/W*2-cy); mau[R < .30] = [.95, .72, .18]; mau[(R > .30) & (R < .56)] = [.80, .42, .06]; mau[(R > .56) & (R < .8)] = [.02, .20, .13]; q = np.abs(np.hypot(u, v-cy)-.84); chi = np.maximum(chi, ss(.04, .02, q))
    bien = ss(.80, .82, np.abs(u)); bc = mau[ii]*(1+.25*nhieu(H, W, 14, 4, 51))[..., None]; bc = bc*(1-bien[..., None])+bien[..., None]*np.array([.70, .46, .08])*(.7+.4*(np.floor(v*7) % 2))[..., None]; chi = np.maximum(chi, ss(.03, .015, np.abs(np.abs(u)-.81))); chi = np.maximum(chi, ss(.03, .015, np.abs((v*7 % 1)-.5)/7*2-0)*bien); bui = ss(-.2, .8, nhieu(H, W, 4, 5, 52))*.4; bc = bc*(1-chi[..., None])*(1-bui[..., None])+chi[..., None]*.02
    ghi('T_LdKinh', np.maximum(bc, 0), .4+.4*chi+.06*nhieu(H, W, 20, 3, 53), .16+.5*chi+.4*bui, .3*chi, cao=2.)
# ------------------------------------------------------------ cờ
def cong(P, n=14, kin=True):
    """Catmull-Rom qua các điểm"""
    P = np.array(P, float); k = len(P); o = []
    for i in range(k if kin else k-1):
        a, b, c, d = (P[(i+j) % k] if kin else P[min(k-1, max(0, i+j))] for j in (-1, 0, 1, 2)); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o)
class Ve:
    """vẽ trong ô cờ: tọa độ x -1..1, y 0..5 (đỉnh 0)"""
    def __init__(s, w, h): s.w, s.h = w*3, h*3; s.im = Image.new('RGB', (s.w, s.h)); s.d = ImageDraw.Draw(s.im)
    def p(s, P): return [((x+1)/2*s.w, y/5*s.h) for x, y in P]
    def da(s, P, m, cv=False): s.d.polygon(s.p(cong(P) if cv else P), fill=m)
    def net(s, P, r, m, cv=True, nhon=(1, 1)):
        Q = cong(P, 20, False) if cv else np.array(P, float); n = len(Q)
        for i, (x, y) in enumerate(Q): t = i/max(1, n-1); k = r*(nhon[0]*(1-t)+nhon[1]*t if nhon[0] != nhon[1] else 1)*s.w/2; X, Y = s.p([(x, y)])[0]; s.d.ellipse((X-k, Y-k, X+k, Y+k), fill=m)
    def tron(s, x, y, r, m): X, Y = s.p([(x, y)])[0]; k = r*s.w/2; s.d.ellipse((X-k, Y-k, X+k, Y+k), fill=m)
    def chu(s, x0, y0, x1, y1, m): s.d.rectangle((*s.p([(x0, y0)])[0], *s.p([(x1, y1)])[0]), fill=m)
VANG, TRANG, DEN, DO, XANH, LUC, NAU = (196, 142, 44), (205, 196, 172), (22, 20, 20), (128, 20, 22), (24, 42, 84), (28, 66, 42), (84, 52, 26)
def rong(v, cx, cy, k, m, m2):
    """rồng hai chân đuôi xoắn, kiểu chạm Anglo-Saxon"""
    q = lambda P: [(cx+k*x, cy+k*y) for x, y in P]
    v.net(q([(.30, -.95), (.02, -1.0), (-.18, -.72), (.0, -.42), (.28, -.12), (.30, .25), (.02, .48), (-.30, .36), (-.42, .72), (-.12, 1.05), (.26, .92), (.22, .66), (.02, .70)]), .13*k, m, nhon=(1.1, .28)); v.da(q([(.22, -1.1), (.52, -1.08), (.80, -.92), (.56, -.88), (.74, -.76), (.44, -.78), (.26, -.82)]), m); v.da(q([(.16, -1.06), (.02, -1.34), (.30, -1.14)]), m); v.tron(cx+.34*k, cy-.99*k, .035*k, m2); v.net(q([(.78, -.86), (.92, -.80), (1.0, -.90)]), .018*k, DO)
    v.da(q([(.08, -.30), (-.30, -.95), (-.86, -1.02), (-.70, -.80), (-.92, -.62), (-.66, -.52), (-.78, -.30), (-.48, -.28), (-.46, -.06), (-.18, -.10)]), m)
    for a in ((-.80, -.96), (-.84, -.60), (-.70, -.31)): v.net(q([(.02, -.26), ((a[0])*.5, a[1]*.62-.03), a]), .018*k, m2)
    for dx in (.0, .26): v.net(q([(.12+dx*.7, .32), (.20+dx, .56), (.34+dx, .60)]), .05*k, m, nhon=(1.2, .5)); [v.net(q([(.34+dx, .60), (.46+dx, .56+e)]), .022*k, m) for e in (-.05, .04, .12)]
def qua(v, cx, cy, k, m, m2):
    q = lambda P: [(cx+k*x, cy+k*y) for x, y in P]
    v.da(q([(-.72, -.22), (-.50, -.42), (-.22, -.40), (.0, -.20), (.30, -.05), (.52, .30), (.80, .72), (.40, .52), (.05, .42), (-.25, .20), (-.40, -.08)]), m, True); v.da(q([(-.98, -.16), (-.62, -.34), (-.60, -.18)]), m)
    v.da(q([(-.1, -.1), (.10, -.80), (.40, -1.25), (.42, -.95), (.66, -1.10), (.60, -.78), (.86, -.82), (.68, -.48), (.88, -.40), (.44, .02), (.2, .2)]), m); [v.net(q([(.08, -.05), (.3+.08*i, -.75+.2*i)]), .016*k, m2) for i in range(4)]; v.tron(cx-.56*k, cy-.28*k, .035*k, m2); [v.net(q([(x, .34), (x-.03, .62), (x-.14, .68)]), .03*k, m) for x in (-.08, .12)]
def loi(v, cx, cy, k, m, m2):
    """lợn lòi"""
    q = lambda P: [(cx+k*x, cy+k*y) for x, y in P]
    v.da(q([(-.95, .10), (-.70, -.20), (-.42, -.46), (.0, -.50), (.45, -.42), (.80, -.22), (.86, .05), (.72, .28), (.2, .26), (-.3, .30), (-.62, .24)]), m, True); [v.da(q([(-.5+.13*i, -.44), (-.44+.13*i, -.68), (-.38+.13*i, -.44)]), m2) for i in range(8)]; [v.net(q([(x, .2), (x+.03, .5), (x-.02, .74)]), .06*k, m, nhon=(1.3, .7)) for x in (-.45, -.22, .42, .66)]; v.net(q([(-.76, .12), (-.84, -.02), (-.78, -.12)]), .022*k, TRANG); v.tron(cx-.60*k, cy-.14*k, .035*k, m2); v.net(q([(.84, -.1), (1., -.2), (.94, -.34)]), .025*k, m)
def thap_gia(v, cx, cy, r, m, m2=None):
    for a in range(4): g = a*math.pi/2; c, s = math.cos(g), math.sin(g); q = lambda x, y: (cx+r*(x*c-y*s), cy+r*(x*s+y*c)); v.da([q(0, 0), q(-.10, .25), q(-.34, .98), q(0, .84), q(.34, .98), q(.10, .25)], m)
    v.tron(cx, cy, .3*r, m); m2 and v.tron(cx, cy, .17*r, m2)
def vien(v, m, m2): [v.chu(*b, m) for b in ((-1, 0, -.88, 5), (.88, 0, 1, 5), (-1, 0, 1, .12))]; [(v.tron(s*.94, .3+.3*i, .03, m2)) for s in (-1, 1) for i in range(16)]
def co():
    """10 ô: 5 cột x 2 hàng. 0-4: rồng vàng nền đỏ, thập giá nền xanh, lợn lòi nền lục, rồng trắng nền đen đỏ chẻ đôi, sọc đỏ vàng; 5: quạ Viking, 6: thập giá đỏ nền trắng, 7: hai rồng nền xanh, 8: mặt trời, 9: ô quả trám"""
    S = 2048; w, h = S//5, S//2; bc = np.zeros((S, S, 3), np.float32); nen = [DO, XANH, LUC, DEN, DO, TRANG, TRANG, XANH, NAU, DO]
    for i in range(10):
        v = Ve(w, h); v.chu(-1, 0, 1, 5, nen[i])
        if i == 0: rong(v, 0, 1.9, .82, VANG, DO); [thap_gia(v, x, 4., .2, VANG) for x in (-.45, 0, .45)]
        if i == 1: thap_gia(v, 0, 1.7, .72, VANG, XANH); [v.tron(x, y, .10, TRANG) for x in (-.6, .6) for y in (.7, 2.7)]; [v.chu(-.88, y, .88, y+.1, VANG) for y in (3.4, 3.7)]
        if i == 2: loi(v, 0, 1.6, .78, TRANG, VANG); loi(v, 0, 3.5, .78, TRANG, VANG)
        if i == 3: v.chu(0, 0, 1, 5, DO); rong(v, 0, 2.1, .85, TRANG, DEN)
        if i == 4: [v.da([(-1, y), (1, y-1.), (1, y-.5), (-1, y+.5)], VANG) for y in (1., 2., 3., 4., 5., 6.)]; v.tron(0, 2.2, .62, DO); thap_gia(v, 0, 2.2, .5, VANG)
        if i == 5: qua(v, 0, 1.9, .9, DEN, DO); [v.da([(-1+.4*k, 3.6), (-.8+.4*k, 4.), (-.6+.4*k, 3.6)], DO) for k in range(5)]
        if i == 6: thap_gia(v, 0, 1.8, .78, DO, TRANG); v.chu(-.88, 3.5, .88, 3.65, DO)
        if i == 7: rong(v, .0, 1.35, .62, VANG, XANH); rong(v, .0, 3.35, .62, VANG, XANH)
        if i == 8:
            [v.da([(math.cos(a-.13)*.42, 2+math.sin(a-.13)*.42), (math.cos(a)*(.86 if j % 2 else .68), 2+math.sin(a)*(.86 if j % 2 else .68)), (math.cos(a+.13)*.42, 2+math.sin(a+.13)*.42)], VANG) for j, a in enumerate(np.linspace(0, 2*np.pi, 16, endpoint=False))]; v.tron(0, 2, .42, VANG); v.tron(0, 2, .3, DO); thap_gia(v, 0, 2, .26, VANG)
        if i == 9: [v.da([(x, y-.4), (x+.32, y), (x, y+.4), (x-.32, y)], VANG if (a+b) % 2 else TRANG) for a, x in enumerate((-.6, 0, .6)) for b, y in enumerate(np.arange(.7, 4.9, .85))]
        vien(v, VANG if nen[i] != TRANG else DO, nen[i]); a = np.asarray(v.im.resize((w, h), Image.LANCZOS), np.float32)/255; r_, c_ = divmod(i, 5); bc[r_*h:(r_+1)*h, c_*w:(c_+1)*w] = a**2.2
    bc[:, 5*w:] = bc[:, 5*w-3:5*w-2]; bc = np.maximum(bc, 0)**(1/2.2); d = det(S, S, 340); n = nhieu(S, S, 6, 6, 61); f = nhieu(S, S, 150, 2, 62); bui = ss(.0, .8, nhieu(S, S, 5, 6, 63))[..., None]*.42; bc = bc*(.70+.34*d)[..., None]*(1+.20*n+.1*f)[..., None]; bc = bc*(1-bui)+bui*np.array([.26, .22, .17]); ghi('T_LdCo', bc, d*.6+.2*n, .93-.05*d, cao=1.3)
def nguoi():
    """da người MakeHuman (CC0), làm tái, giảm màu"""
    im = Image.open(glob.glob(DATA+'/skins/middleage_caucasian_male/*diffuse.png')[0]).convert('RGB').resize((2048, 2048), Image.LANCZOS); a = np.asarray(im, np.float32)/255; g = a@np.array([.3, .59, .11]); a = g[..., None]*.55+a*.45; a = a*np.array([.88, .90, .88])*.86; n = nhieu(2048, 2048, 10, 6, 71); vet = ss(.2, .8, n)[..., None]*.35; a = a*(1-vet)+vet*np.array([.20, .15, .10]); f = g-cv2.GaussianBlur(g, (0, 0), 6); ghi('T_LdNguoi', a, .5+f*1.6+.04*nhieu(2048, 2048, 200, 2, 72), .62+.1*n, cao=1.4, ao=1.)
def toc():
    H = W = 1024; r = np.random.default_rng(8); s = cv2.GaussianBlur(np.tile(r.normal(size=(1, W)).astype(np.float32), (H, 1)), (0, 0), 1.2); x = np.arange(W, dtype=np.float32)[None]+14*nhieu(H, W, 4, 4, 81); s = cv2.remap(s, np.float32(x % (W-1)), np.float32(np.zeros((H, W))), cv2.INTER_LINEAR); s = np.clip(s/np.std(s)/3, -1, 1); k = ss(-.35, .9, nhieu(H, W, 12, 3, 82)); bc = np.array([.115, .072, .042])*(1+.75*s)[..., None]*(1-.4*k)[..., None]; ghi('T_LdToc', np.maximum(bc, .004), .5+.4*s, .55-.1*s, cao=3., ao=.65+.35*ss(-.6, .3, s))
def toc_bac():
    import shutil; [shutil.copy(RA+'T_LdToc_%s.png' % k, RA+'T_LdTocBac_%s.png' % k) for k in ('N', 'ORM')]; a = np.asarray(Image.open(RA+'T_LdToc_BC.png'), np.float32)/255; g = a[..., :3].mean(2); g = np.clip(.20+.62*(g/np.percentile(g, 95)), 0, 1); Image.fromarray((np.dstack([g*1.0, g*.965, g*.88, a[..., 3]])*255).clip(0, 255).astype(np.uint8)).save(RA+'T_LdTocBac_BC.png'); print('T_LdTocBac')
def da_thuoc():
    """da thuộc sẫm, nhăn, mòn mép: ủng, đai, bao kiếm"""
    H = W = 1024; n = nhieu(H, W, 7, 6, 91); from scipy.spatial import cKDTree; r = np.random.default_rng(5); P = r.uniform(0, W, (5200, 2)); y, x = np.mgrid[:H, :W]; d, _ = cKDTree(P, boxsize=W).query(np.stack([x.ravel(), y.ravel()], 1), k=2); c = ss(0, 5, (d[:, 1]-d[:, 0])).reshape(H, W); mon = ss(.2, .8, nhieu(H, W, 5, 6, 92)); bc = np.array([.17, .095, .05])*(.6+.45*c)[..., None]*(1+.3*n)[..., None]; bc = bc*(1-.4*mon[..., None])+.4*mon[..., None]*np.array([.30, .20, .12]); ghi('T_LdDaThuoc', bc, .55*c+.3*n, .62+.2*mon-.08*c, cao=1.6)
def dan(H, W, n, day=.30, cong_=.13):
    """nan đan kiểu hoa văn Anglo-Saxon: (mặt nạ, độ cao), n ô ngang, lặp được"""
    y, x = np.mgrid[:H, :W].astype(np.float32); a, b = (x+y)/W*n, (x-y)/W*n; a, b = a+cong_*np.sin(2*np.pi*b), b+cong_*np.sin(2*np.pi*a); m, h = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32); i, j = np.floor(a), np.floor(b)
    for u, tr in ((a-i-.5, 1), (b-j-.5, 0)): d = np.abs(u)/day; len_ = np.cos(np.pi*((b if tr else a)-.5))*np.where(((i if tr else j) % 2) == 0, 1, -1); hh = np.where(d < 1, .45+.25*len_*(1 if tr else -1)+.35*np.sqrt(np.clip(1-d*d, 0, 1))-.12*ss(.25, .05, np.abs(d-.45)), 0); m = np.maximum(m, ss(1, .85, d)); h = np.maximum(h, hh)
    return m, h
def go_cham():
    """gỗ sồi chạm: u 0..0,5 = tấm hoa văn đan có hai huy hiệu tròn; 0,5..0,75 = dải tết cho trụ; 0,75..1 = gỗ trơn có gờ"""
    S = 2048; h = np.zeros((S, S), np.float32); m = np.zeros((S, S), np.float32); a, b = dan(S, 1024, 6); m[:, :1024], h[:, :1024] = a, b; y, x = np.mgrid[:S, :1024].astype(np.float32); u = x/512-1
    for cy in (512, 1536):
        v = (y-cy)/512; r, g = np.hypot(u, v), np.arctan2(v, u); t = r < .74; k = np.maximum(ss(.05, .03, np.abs(r-.70)), ss(.03, .015, np.abs(r-.42))); hoa = ss(.02, -.02, r-(.30+.10*np.cos(8*g)))*(.6+.4*np.cos(8*g)); la = ss(.02, -.02, np.abs(r-.56)-.09*np.abs(np.cos(6*g))); q = np.clip(np.maximum.reduce([k, hoa, la]), 0, 1); h[:, :1024] = np.where(t, q*.8+.1, h[:, :1024]); m[:, :1024] = np.where(t, q, m[:, :1024])
    k = ss(.93, .95, np.abs(u)); h[:, :1024] = np.maximum(h[:, :1024]*(1-k), k*.75); m[:, :1024] = np.maximum(m[:, :1024], k); a, b = day_ben(S, 440, day=.30, chu=4); h[:, 1060:1500], m[:, 1060:1500] = b*.8, a; h[:, 1024:1056] = h[:, 1504:1536] = .7; m[:, 1024:1056] = m[:, 1504:1536] = 1; h[:, 1536:] = .55; m[:, 1536:] = 1; [h.__setitem__((slice(None), slice(c-6, c+6)), .3) for c in (1600, 1984)]
    s = nhieu(S, S, 6, 5, 101); r = np.random.default_rng(3); go = cv2.GaussianBlur(np.tile(r.normal(size=(1, S)).astype(np.float32), (S, 1)), (0, 0), 1.6); go = cv2.remap(go, np.float32((np.arange(S)[None]+26*nhieu(S, S, 3, 4, 102)) % (S-1)), np.zeros((S, S), np.float32), cv2.INTER_LINEAR); go /= np.std(go)*3; n = nhieu(S, S, 90, 3, 103); k = .55+.5*h; bc = np.array([.185, .092, .040])*(k*(1+.30*go+.22*s+.1*n))[..., None]; bc *= (.42+.58*np.maximum(m, .0))[..., None]; va = (ss(.55, .95, h)*ss(-.1, .35, nhieu(S, S, 8, 5, 104)))[..., None]*.62; va[:, 1536:] = 0; bc = bc*(1-va)+va*np.array([.52, .33, .11])
    ghi('T_LdGoCham', np.maximum(bc, .003), h+.04*go+.02*n, .50+.12*go+.12*s+.2*(1-m)-.1*va[..., 0], .55*va[..., 0], cao=5.)
def da_do():
    """da đỏ sẫm bọc lưng ngai: đường khâu chéo, đinh đồng, sờn"""
    H = W = 1024; y, x = np.mgrid[:H, :W].astype(np.float32); a, b = (x+y)/W*4, (x-y)/W*4; A, B = np.abs((a+.5) % 1-.5), np.abs((b+.5) % 1-.5); d = np.minimum(A, B); phong = np.sqrt(np.clip(d*2, 0, 1)); r = np.hypot(A, B); di = ss(.075, .055, r); n = nhieu(H, W, 6, 6, 111); f = nhieu(H, W, 110, 3, 112); mon = ss(.15, .75, nhieu(H, W, 4, 6, 113)); bc = np.array([.215, .042, .026])*(.55+.55*phong)[..., None]*(1+.28*n+.2*f)[..., None]; bc = bc*(1-.5*mon[..., None])+.5*mon[..., None]*np.array([.17, .075, .045]); bc = bc*(1-di[..., None])+di[..., None]*np.array([.56, .37, .13]); ghi('T_LdDaDo', np.maximum(bc, 0), .7*phong+.05*f+.3*di*np.sqrt(np.clip(1-(r/.075)**2, 0, 1)), .55+.2*mon-.2*di, .9*di, cao=3.5)
def long_thu():
    """lông thú: áo choàng của vua"""
    H = W = 1024; r = np.random.default_rng(6); im = np.zeros((H, W), np.float32); mau = np.zeros((H, W), np.float32)
    for i in range(26000): x0, y0 = r.uniform(0, W), r.uniform(-30, H); g = np.pi/2+r.normal(0, .35); l = r.uniform(18, 46); z = float(.25+.75*i/26000*r.uniform(.6, 1)); [cv2.line(t_, (int(x0+dx), int(y0+dy)), (int(x0+dx+l*np.cos(g)), int(y0+dy+l*np.sin(g))), v_, 1, cv2.LINE_AA) for dx, dy in ((0, 0), (-W if x0 > W-50 else 0, 0), (0, -H if y0 > H-50 else 0)) for t_, v_ in ((im, z), (mau, float(r.uniform())))]
    n = nhieu(H, W, 5, 5, 121); bc = (np.array([.36, .27, .17])*(1-mau[..., None])+np.array([.62, .52, .38])*mau[..., None])*(.25+.85*im[..., None])*(1+.35*n[..., None]); ghi('T_LdLong', np.maximum(bc, 0), im+.2*n, .9, cao=2.2, ao=.35+.65*im)
VIEC = dict(go_cham=go_cham, da_do=da_do, long_thu=long_thu, vai=vai, giap=giap, tham=tham, vang=vang, da_ngai=da_ngai, rune=rune, kinh=kinh, co=co, nguoi=nguoi, toc=toc, toc_bac=toc_bac, da_thuoc=da_thuoc); DATA = sys.argv[1] if len(sys.argv) > 1 else ''
def lam(n):
    try: VIEC[n]()
    except Exception: import traceback; print('HONG', n, traceback.format_exc(), flush=True)
if __name__ == '__main__':
    with Pool(4) as p: ds = sys.argv[2:] or list(VIEC); p.map(lam, [d for d in ds if d != 'toc_bac'], chunksize=1); 'toc_bac' in ds and lam('toc_bac')
