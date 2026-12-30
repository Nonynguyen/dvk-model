"""Atlas T_Leaves (2x2 the cum la soi ua) va T_Grass (4 cot bong co cao / 4 o co thap / 2 co kho rap + duong xi + la uot do). venv python."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import os, glob, cv2, numpy as np, math
ROOT = DVK; D = os.path.join(ROOT, "models/moi-truong/nguon/Island/download"); OUT = os.path.join(ROOT, "models/moi-truong/textures/Island")
def rd(n, k):
    im = cv2.imread([x for x in glob.glob(os.path.join(D, n, "*")) if k in x][0], cv2.IMREAD_UNCHANGED).astype(np.float32); im /= 65535. if im.max() > 256 else 255.
    return im[..., :3][..., ::-1] if im.ndim == 3 else im
def norm(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
class Card:
    """Anh ghep nhieu lop: mau tuyen tinh, normal (DX), alpha, do sau tuong doi."""
    def __init__(s, w, h, ss=2): s.k = ss; s.w, s.h = w*ss, h*ss; s.c = np.zeros((s.h, s.w, 3), np.float32); s.n = np.zeros((s.h, s.w, 3), np.float32); s.n[..., 2] = 1; s.a = np.zeros((s.h, s.w), np.float32)
    def paste(s, spr, M, tint=1., shade=.45):
        """spr=(c,n,a); M 2x3 anh xa sprite->the (px sieu mau). normal xoay theo M."""
        c, n, a = spr; x = np.array([[0, 0, 1], [c.shape[1], 0, 1], [0, c.shape[0], 1], [c.shape[1], c.shape[0], 1]]).T; q = M@x; x0, y0 = np.floor(q.min(1)).astype(int)-24; x1, y1 = np.ceil(q.max(1)).astype(int)+24; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, s.w), min(y1, s.h)
        if x1 <= x0+2 or y1 <= y0+2: return
        m = M.copy(); m[:, 2] -= [x0, y0]; sz = (x1-x0, y1-y0); A = cv2.warpAffine(a, m, sz, flags=cv2.INTER_AREA); C = cv2.warpAffine(c, m, sz, flags=cv2.INTER_LINEAR); N = cv2.warpAffine(n, m, sz, flags=cv2.INTER_LINEAR)
        r = M[:, :2]/np.linalg.norm(M[:, 0]); N = np.dstack([N[..., 0]*r[0, 0]+N[..., 1]*r[0, 1], N[..., 0]*r[1, 0]+N[..., 1]*r[1, 1], np.maximum(N[..., 2], .05)])
        R = (slice(y0, y1), slice(x0, x1)); sh = cv2.GaussianBlur(np.roll(A, (10, 4), (0, 1)), (0, 0), 7)*shade; s.c[R] *= (1-sh*(1-A))[..., None]
        W = A[..., None]; s.c[R] = s.c[R]*(1-W)+C*tint*W; s.n[R] = s.n[R]*(1-W)+N*W; s.a[R] = 1-(1-s.a[R])*(1-A)
    def strip(s, P, W, col, fold=.7, vein=.12, rng=None, tipcol=None, shade=.35):
        """La co: duong giua P (n,2) px sieu mau, be rong W(n), mau col theo doc; lay mau day dac."""
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(L[-1]*1.6)+2; t = np.linspace(0, L[-1], n); X = np.column_stack([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])]); w = np.interp(t, L, W); T = norm(np.gradient(X, axis=0)); Nn = np.column_stack([-T[:, 1], T[:, 0]])
        m = max(3, int(w.max()*1.7)+2); v = np.linspace(-1, 1, m); Q = X[:, None]+Nn[:, None]*(v[None, :, None]*w[:, None, None]/2); ij = np.round(Q).astype(int); ok = (ij[..., 0] >= 0) & (ij[..., 0] < s.w) & (ij[..., 1] >= 0) & (ij[..., 1] < s.h)
        u = (t/L[-1])[:, None]; C = col[0]*(1-u[..., None])+col[1]*u[..., None] if tipcol is None else np.where(u[..., None] < .6, col[0]+(col[1]-col[0])*(u[..., None]/.6), col[1]+(tipcol-col[1])*((u[..., None]-.6)/.4))
        st = 1+vein*np.interp(v*3+3, np.arange(7), rng.normal(0, 1, 7))[None, :]-.18*np.exp(-(v/.12)**2)[None, :]+.05*np.interp(t, np.linspace(0, L[-1], 24), rng.normal(0, 1, 24))[:, None]; C = C*st[..., None]*(.42+.58*np.clip(u/.35, 0, 1))[..., None]
        side = -np.sign(v)*fold*np.abs(v)**.5; NN = norm(np.dstack([Nn[:, 0:1]*side, Nn[:, 1:2]*side, np.ones((n, m))]))
        y, x = ij[..., 1][ok], ij[..., 0][ok]; s.c[y, x] = np.broadcast_to(C, (n, m, 3))[ok]; s.n[y, x] = NN[ok]; s.a[y, x] = 1
    def out(s):
        k = s.k; r = lambda z: cv2.resize(z, (s.w//k, s.h//k), interpolation=cv2.INTER_AREA); a = r(s.a); c = r(s.c*s.a[..., None])/np.maximum(a, 1e-4)[..., None]; n = r(s.n*s.a[..., None])/np.maximum(a, 1e-4)[..., None]; return c, n, a
def bleed(c, a, fill):
    """Loang mau ra ngoai mep alpha: khong vien trang/den khi loc mip."""
    w = (a > .35).astype(np.float32); C = c*w[..., None]; o = C.copy(); done = w.copy(); s = 1.5
    while done.min() < .5 and s < 400:
        W = cv2.GaussianBlur(w, (0, 0), s); B = cv2.GaussianBlur(C, (0, 0), s)/np.maximum(W, 1e-9)[..., None]; q = (done < .5) & (W > 1e-3); o[q] = B[q]; done[q] = 1; s *= 1.8
    o[done < .5] = fill; return o
def write(name, c, n, a, rough, ao, fill):
    c = bleed(c, a, fill); n = bleed(n, a, (0, 0, 1)); n = norm(n)
    # giu mep gon: keo tuong phan alpha
    a = np.clip((a-.5)*1.25+.5, 0, 1); cv2.imwrite(os.path.join(OUT, name+"_BC.png"), (np.dstack([np.clip(c, 0, 1)[..., ::-1]**(1/2.2), a])*255+.5).astype(np.uint8)); cv2.imwrite(os.path.join(OUT, name+"_N.png"), ((n[..., ::-1]*.5+.5)*255+.5).astype(np.uint8))
    cv2.imwrite(os.path.join(OUT, name+"_ORM.png"), (np.dstack([np.zeros_like(a), np.full_like(a, rough), ao]).clip(0, 1)*255+.5).astype(np.uint8)); print(name, "phu alpha %.3f" % (a > .33).mean(), flush=True)

# ---------------------------------------------------------------- la soi : sprite cuong o goc (0,cy), ngon ve +x
def sprites(n, stem, mean, sat):
    c, nm, o = rd(n, "_Color")**2.2, rd(n, "NormalDX")*2-1, rd(n, "Opacity"); o = o if o.ndim == 2 else o.mean(2); k, l, st, _ = cv2.connectedComponentsWithStats((o > .4).astype(np.uint8)); R = []
    for i in range(1, k):
        x, y, w, h, A = st[i]
        if A < 40000: continue
        q = (slice(y-3, y+h+3), slice(x-3, x+w+3)); a = o[q]*(l[q] == i); C = c[q]; N = nm[q]; m = a > .5; C = C/C[m].mean(0)*mean; g = C.mean(2, keepdims=True); C = np.clip(g+(C-g)*sat, .002, 1); C[~m] = np.array(mean)
        if stem == "R": a, C, N = a[:, ::-1], C[:, ::-1], N[:, ::-1]*[-1, 1, 1]
        else: a, C, N = [np.rot90(z, -1).copy() for z in (a, C, N)]; N = np.dstack([-N[..., 1], N[..., 0], N[..., 2]])  # cuong duoi -> cuong trai
        R.append((np.ascontiguousarray(C, np.float32), np.ascontiguousarray(N, np.float32), np.ascontiguousarray(a, np.float32)))
    return R
BR = sprites("LeafSet012", "R", (.215, .140, .048), .85); GR = sprites("LeafSet016", "B", (.135, .118, .034), .8)
def place(cd, spr, p, ang, L, tint, squash=1.):
    c = spr[0]; k = L/c.shape[1]; ca, sa = math.cos(ang), math.sin(ang); M = np.array([[ca*k, -sa*k*squash, 0], [sa*k, ca*k*squash, 0]]); M[:, 2] = np.array(p)-M[:, :2]@[0, c.shape[0]/2]; cd.paste(spr, M.astype(np.float64), tint)
def curve(rng, p, ang, L, n=24, g=.10, bend=0.):
    P = [np.array(p, float)]; a = ang; b = 0
    for i in range(n): b = .6*b+rng.normal(0, g); a += b*.5+bend/n; P.append(P[-1]+L/n*np.array([math.cos(a), math.sin(a)]))
    return np.array(P)
WOOD = np.array([[.055, .043, .032], [.075, .055, .036]])
def soft(x, W, m=.47): d = (x-W/2)/(W*m); return W/2+W*m*np.where(np.abs(d) < .6, d, np.sign(d)*(.6+.4*np.tanh((np.abs(d)-.6)/.4)))
def leaf_card(seed, w, h, nsub, dens, size, arch):
    """Nhanh con dai: cuong giua canh duoi, canh phu so le, la nho moc so le va chum o dau canh."""
    rng = np.random.default_rng(seed); cd = Card(w, h, 2); W, Hh = cd.w, cd.h; todo = []; main = curve(rng, (W*.5, Hh*.998), -math.pi/2, Hh*.90, 40, .13, arch); main[:, 0] = soft(main[:, 0], W, .30); main[:, 1] = np.maximum(main[:, 1], 40); br = [(main, 11, 0)]
    for i in range(nsub):
        t = .14+.80*(i+rng.uniform(0, .6))/nsub; j = int(t*40); d = main[min(j+1, 40)]-main[j]; a0 = math.atan2(d[1], d[0]); s = 1 if i % 2 else -1; L = Hh*rng.uniform(.10, .24)*(1.15-.6*t); q = curve(rng, main[j], a0+s*rng.uniform(.45, 1.0), L, 14, .20, -s*.4); q[:, 0] = soft(q[:, 0], W, .36); br.append((q, 5.5, 1))
        if rng.random() < .55: k = rng.integers(4, 10); e = q[k+1]-q[k]; q2 = curve(rng, q[k], math.atan2(e[1], e[0])-s*rng.uniform(.5, .9), L*.5, 8, .2); q2[:, 0] = soft(q2[:, 0], W, .37); br.append((q2, 4, 1))
    for q, wd, lv in br:
        n = len(q); cd.strip(q, np.linspace(wd, 2.4, n), WOOD, .9, .1, rng); e = q[-1]-q[-2]; ea = math.atan2(e[1], e[0])
        for k in range(int(rng.integers(2, 5)*min(1, dens*1.3))): todo.append((q[-1]-e*rng.uniform(0, 1.5), ea+rng.uniform(-1.1, 1.1)))
        sd = 1
        for j in range(3 if lv else 14, n-1, 2):
            sd = -sd
            if rng.random() < dens*(.75 if lv else .45): d = q[j+1]-q[j]; todo.append((q[j], math.atan2(d[1], d[0])+sd*rng.uniform(.55, 1.15)))
    for i in rng.permutation(len(todo)):
        p, a = todo[i]; spr = BR[rng.integers(len(BR))] if rng.random() < .70 else GR[rng.integers(len(GR))]; hue = np.array([1, 1, 1])*rng.uniform(.6, 1.35)*np.array([rng.uniform(.93, 1.08), 1, rng.uniform(.8, 1.1)]); L = Hh*size*rng.uniform(.6, 1.3); p = np.array([soft(p[0], W, .37), p[1]]); place(cd, spr, p, a, L, hue.astype(np.float32), rng.uniform(.5, 1.) if spr[0].shape[0] < 420 else rng.uniform(.45, .75))
    return cd.out()
print("la", len(BR), len(GR)); C, N, A = np.zeros((2048, 2048, 3), np.float32), np.zeros((2048, 2048, 3), np.float32), np.zeros((2048, 2048), np.float32)
for i, (sd, ns, dn, sz, ar) in enumerate(((1, 9, .9, .064, .5), (2, 8, .75, .066, -.4), (3, 10, .85, .058, .7), (4, 7, .6, .068, -.7), (5, 9, .7, .062, .2), (6, 8, .5, .06, -.3), (7, 9, .28, .062, .6), (8, 10, .12, .06, -.5))):
    q = (slice(i//4*1024, i//4*1024+1024), slice(i % 4*512, i % 4*512+512)); C[q], N[q], A[q] = leaf_card(sd, 512, 1024, ns, dn, sz, ar)
write("T_Leaves", C, N, A, .78, 1-.25*cv2.GaussianBlur(A, (0, 0), 30), (.09, .065, .025))

# ---------------------------------------------------------------- co
fc, fn, fo = rd("Foliage002", "_Color")**2.2, rd("Foliage002", "NormalDX")*2-1, rd("Foliage002", "Opacity"); fo = fo if fo.ndim == 2 else fo.mean(2); k_, l_, st_, _ = cv2.connectedComponentsWithStats((fo > .35).astype(np.uint8)); HEAD = []
for x, y, w, h, a in st_[1:]:
    if a < 30000: continue
    h = int(h*.56); q = (slice(y, y+h), slice(max(x-4, 0), x+w+4)); al = fo[q]; c = fc[q]; c = c/c[al > .5].mean(0)*np.array([.31, .25, .125]); nn = fn[q]; al, c, nn = [np.rot90(z, -1).copy() for z in (al, c, nn)]; nn = np.dstack([-nn[..., 1], nn[..., 0], nn[..., 2]]); HEAD.append((c.astype(np.float32)[:, ::-1].copy(), (nn*[-1, 1, 1]).astype(np.float32)[:, ::-1].copy(), al.astype(np.float32)[:, ::-1].copy()))
print("bong co", len(HEAD), HEAD[0][0].shape)
STRAW = np.array([.275, .225, .098]); OLIVE = np.array([.115, .122, .036]); GREEN = np.array([.066, .088, .022]); RUST = np.array([.17, .098, .040]); PALE = np.array([.37, .315, .165])
def pick(rng, ps):
    b = [STRAW, OLIVE, GREEN, RUST, PALE][rng.choice(5, p=ps)]; return b*rng.uniform(.7, 1.25)*np.array([rng.uniform(.92, 1.08), 1, rng.uniform(.85, 1.15)])
def soft(x, W, m=.47): d = (x-W/2)/(W*m); return W/2+W*m*np.where(np.abs(d) < .6, d, np.sign(d)*(.6+.4*np.tanh((np.abs(d)-.6)/.4)))
def grass_cell(seed, w, h, n, hr, wd, ps_b, ps_t, heads=0, lean=.10, bend=.6, spread=.40, hang=.25):
    rng = np.random.default_rng(seed); cd = Card(w, h, 2); W, Hh = cd.w, cd.h; order = np.sort(rng.random(n))
    for i, o in enumerate(order):
        x = W*(.5+spread*rng.uniform(-1, 1)); L = Hh*rng.uniform(*hr); s = np.sign(rng.normal(.35, 1)); a = -math.pi/2+rng.normal(0, lean)+(x/W-.5)*.5; bd = s*abs(rng.normal(0, bend)); m = 26; P = [np.array([x, Hh+4.])]; aa = a
        for j in range(m): aa += bd/m*(2*j/m); P.append(P[-1]+L/m*np.array([math.cos(aa), math.sin(aa)]))
        P = np.array(P); P[:, 0] = soft(P[:, 0], W); P[:, 1] = np.maximum(P[:, 1], 5); t = np.linspace(0, 1, m+1); ww = wd*2*rng.uniform(.65, 1.25)*np.clip(np.minimum(.55+1.6*t, 1.0)*(1-t**2.6), .05, 1); dk = .55+.6*o
        cd.strip(P, np.maximum(ww, 1.6), (pick(rng, ps_b)*dk, pick(rng, ps_t)*dk), .8, .10, rng)
    for i in range(heads):
        x = W*(.5+spread*.62*rng.uniform(-1, 1)); L = Hh*rng.uniform(.58, .76); s = np.sign(rng.normal(.8, 1)); a = -math.pi/2+rng.normal(0, .07); m = 24; P = [np.array([x, Hh+4.])]; aa = a; bd = s*rng.uniform(.12, .5)
        for j in range(m): aa += bd/m*(2*j/m); P.append(P[-1]+L/m*np.array([math.cos(aa), math.sin(aa)]))
        P = np.array(P); P[:, 0] = soft(P[:, 0], W); cl = pick(rng, [.6, 0, 0, .1, .3]); cd.strip(P, np.linspace(5.5, 3.2, m+1), (cl*.6, cl), .8, .05, rng); hd = HEAD[rng.integers(len(HEAD))]; hl = Hh*rng.uniform(.17, .25)
        place(cd, hd, P[-1], aa+s*rng.uniform(0, .25), hl, rng.uniform(.75, 1.25), rng.uniform(.75, 1.1))
    return cd.out()
def fern(seed, w, h):
    rng = np.random.default_rng(seed); cd = Card(w, h, 2); W = cd.w; m = 60; y = np.linspace(W*.998, W*.03, m); x = W*.5+W*.03*np.sin(np.linspace(0, 2.5, m)); P = np.column_stack([x, y]); N_ = 21
    for i in range(N_):
        t = .10+.88*i/N_; p = np.array([np.interp(t*(m-1), np.arange(m), x), np.interp(t*(m-1), np.arange(m), y)]); ln = W*.45*(1-t)**.75*min(1, (t+.22)/.40)+8
        for s in (-1, 1):
            a = -math.pi/2+s*(1.32-.45*t); q = curve(rng, p, a, ln*rng.uniform(.9, 1.05), 14, .02, -s*.35); col = GREEN*1.15*rng.uniform(.8, 1.25) if rng.random() < .72 else RUST*rng.uniform(.7, 1.1); cd.strip(q, np.linspace(4, 2, 15), (col*.7, col), .6, .05, rng); k = 15
            for j in range(1, k):
                u = j/k; c = q[0]+(q[-1]-q[0])*u; c = np.array([np.interp(u*14, np.arange(15), q[:, 0]), np.interp(u*14, np.arange(15), q[:, 1])])
                for z in (-1, 1): l = min(ln*.15, W*.052)*(1-u*.8)+3; b = a-s*.35*u+z*1.15; r = np.array([c, c+l*.6*np.array([math.cos(b), math.sin(b)]), c+l*np.array([math.cos(b-z*.25), math.sin(b-z*.25)])]); cd.strip(r, np.array([.42*l, .36*l, 1.5]), (col*rng.uniform(.75, 1), col*rng.uniform(.95, 1.25)), .7, .06, rng)
    cd.strip(P, np.linspace(11, 3, m), (RUST*.5, GREEN*1.2), .8, .05, rng); return cd.out()
def weed(seed, w, h):  # cum la kho do nau ven re cay
    rng = np.random.default_rng(seed); cd = Card(w, h, 2); W = cd.w
    for i in range(9):
        q = curve(rng, (W*(.5+.05*rng.normal()), W*.998), -math.pi/2+rng.uniform(-.75, .75), W*rng.uniform(.55, .88), 22, .10, rng.uniform(-.4, .4)); cd.strip(q, np.linspace(7, 2.5, 23), (RUST*.35, RUST*.7), .8, .05, rng)
        for j in range(5, 23, 2):
            for z in (-1, 1):
                if rng.random() < .85: d = q[min(j+1, 22)]-q[j-1]; sp = BR[rng.integers(len(BR))] if rng.random() < .75 else GR[rng.integers(len(GR))]; place(cd, sp, q[j], math.atan2(d[1], d[0])+z*rng.uniform(.4, 1.2), W*rng.uniform(.10, .19), np.array([.74, .64, .46], np.float32)*rng.uniform(.6, 1.1), rng.uniform(.45, .7))
    return cd.out()
C, N, A = np.zeros((2048, 2048, 3), np.float32), np.zeros((2048, 2048, 3), np.float32), np.zeros((2048, 2048), np.float32)
def putc(x, y, T): h, w = T[2].shape; C[y:y+h, x:x+w], N[y:y+h, x:x+w], A[y:y+h, x:x+w] = T
for i in range(4): putc(i*512, 0, grass_cell(10+i, 512, 1024, 58, (.36, .93), 6.0, [.36, .38, .16, .02, .08], [.58, .14, .02, .04, .22], (4, 3, 5, 0)[i], .09, .7, .34))
for i in range(4): putc(i*512, 1024, grass_cell(20+i, 512, 512, 62, (.35, .92), 5.5, [.10, .48, .42, 0, 0], [.30, .46, .16, .04, .04], 0, .22, .8, .36))
for i in range(2): putc(i*512, 1536, grass_cell(30+i, 512, 512, 52, (.5, .95), 4.6, [.52, .18, .02, .04, .24], [.52, 0, 0, .06, .42], 1, .2, 1.0, .36))
putc(1024, 1536, fern(5, 512, 512)); putc(1536, 1536, weed(6, 512, 512))
gy = np.zeros((2048, 1), np.float32); gy[:1024, 0] = np.linspace(1, .35, 1024); gy[1024:1536, 0] = np.linspace(1, .4, 512); gy[1536:, 0] = np.linspace(1, .4, 512); write("T_Grass", C, N, A, .80, np.broadcast_to(gy, (2048, 2048)), (.09, .075, .03))
R = []
for nm in ("T_Leaves", "T_Grass"):
    b = cv2.imread(os.path.join(OUT, nm+"_BC.png"), -1).astype(np.float32); a = b[..., 3:]/255; R += [b[..., :3]*a+205*(1-a), cv2.imread(os.path.join(OUT, nm+"_N.png")).astype(np.float32)]
cv2.imwrite(os.path.join(ROOT, "kit", "reports", "A18", "01", "00_atlas.jpg"), cv2.resize(np.vstack([np.hstack(R[:2]), np.hstack(R[2:])]), (2048, 2048), interpolation=cv2.INTER_AREA))

# ---------------------------------------------------------------- T_LeavesBG: 4 bui la dac cho rung nen (tan nhin tu xa, 1024)
def clump(seed, n, W=512):
    rng = np.random.default_rng(seed); cd = Card(W, W, 2); K = cd.w; m = 9; am = rng.uniform(.62, 1.12, m); th0 = rng.uniform(0, 6.28); Q = []
    for i in range(n):
        a = rng.uniform(0, 6.283); t = ((a-th0) % 6.283)/6.283*m; j = int(t) % m; f = t-int(t); f = f*f*(3-2*f); R = K*.385*(am[j]*(1-f)+am[(j+1) % m]*f)*(1.22 if rng.random() < .10 else 1.); r = R*rng.uniform(0, 1)**.5; Q.append((r/R, a, r))
    Q.sort(key=lambda q: -q[0]*.6-rng.uniform(0, .4))
    for u, a, r in Q:
        spr = BR[rng.integers(len(BR))] if rng.random() < .55 else GR[rng.integers(len(GR))]; hue = np.array([.60, .68, .60])*rng.uniform(.45, 1.2)*np.array([rng.uniform(.9, 1.08), 1, rng.uniform(.8, 1.1)]); place(cd, spr, (K/2+r*math.cos(a), K/2+r*math.sin(a)), a+rng.normal(0, .7), K*rng.uniform(.085, .135), hue.astype(np.float32), rng.uniform(.55, 1.))
    return cd.out()
C, N, A = np.zeros((1024, 1024, 3), np.float32), np.zeros((1024, 1024, 3), np.float32), np.zeros((1024, 1024), np.float32)
for i, (sd, n) in enumerate(((71, 420), (72, 360), (73, 300), (74, 230))): q = (slice(i//2*512, i//2*512+512), slice(i % 2*512, i % 2*512+512)); C[q], N[q], A[q] = clump(sd, n)
write("T_LeavesBG", C, N, A, .85, 1-.25*cv2.GaussianBlur(A, (0, 0), 24), (.05, .045, .018))
