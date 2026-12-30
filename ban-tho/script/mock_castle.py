# Dao Vong Kiem - track THANH (ban MOCK). Chay nen:
#   blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P mock_castle.py
# Sinh mo-dun -> models/ban-tho/xuat/Castle/SM_*.fbx, placements_castle.json, CastleKit_mock.blend
#
# QUY DOI: ue_x=100*bx, ue_y=-100*by, ue_z=100*bz ; yaw_UE = -yaw_Blender.
#   Diem cuc bo (x,y,z) cua Blender thanh (x,-y,z) trong UE, nen tuong co goc o (min x,min y) cua Blender
#   se trai theo +X va -Y cuc bo trong UE.
# QUY UOC MO-DUN: mat ngoai (co lo chau mai) huong -Y cuc bo Blender.
#   Nam: yaw_B=-90 (UE +90) | Dong: 0 (0) | Bac: +90 (-90) | Tay: 180 (180)
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, json, math, random, os
from mathutils import Matrix, Vector, noise

ROOT = DVK
OUT = os.path.join(ROOT, 'models/ban-tho/xuat/Castle')
JSON = os.path.join(ROOT, 'models/ban-tho/xuat/placements_castle.json')
BLEND = os.path.join(ROOT, 'models/ban-tho/blender/CastleKit_mock.blend')
MATS = ['M_Stone', 'M_StoneDark', 'M_Moss']
S, D, G = 0, 1, 2
COL = {'M_Stone': (.33, .31, .27, 1), 'M_StoneDark': (.17, .16, .15, 1), 'M_Moss': (.12, .16, .05, 1)}

T3 = Matrix.Translation
def RZ(deg): return Matrix.Rotation(math.radians(deg), 4, 'Z')
def nz(p, s=.5, o=0): return noise.noise(Vector((p[0]*s+o, p[1]*s+3.1, p[2]*s+7.7)))

class MB:
    def __init__(self, name, seed):
        self.name = name; self.r = random.Random(seed); self.V = []; self.F = []; self.M = []; self.UV = []
        self.xf = Matrix.Identity(4); self.ucx = []; self.mossh = 1.3
    def face(self, pts, mat):
        n = (pts[1]-pts[0]).cross(pts[2]-pts[0])
        if len(pts) == 4: n += (pts[2]-pts[0]).cross(pts[3]-pts[0])
        if n.length < 1e-6: return
        a = [abs(c) for c in n]; k = a.index(max(a))
        uv = [((p.x, p.y) if k == 2 else (p.y, p.z) if k == 0 else (p.x, p.z)) for p in pts]
        i = len(self.V); self.V += [self.xf @ p for p in pts]; self.F.append(tuple(range(i, i+len(pts))))
        self.M.append(mat); self.UV += [(u*.5, v*.5) for u, v in uv]       # 1 UV = 2 m
    def hexa(self, FR, b, t, mat, top=None, skip=''):
        p = [FR @ Vector(q) for q in list(b)+list(t)]
        quads = {'b': (3, 2, 1, 0), 't': (4, 5, 6, 7), 'f': (0, 1, 5, 4), 'r': (1, 2, 6, 5), 'k': (2, 3, 7, 6), 'l': (3, 0, 4, 7)}
        vol = (p[1]-p[0]).cross(p[3]-p[0]).dot(p[4]-p[0])
        for k, q in quads.items():
            if k in skip: continue
            pts = [p[i] for i in q]
            if vol < 0: pts.reverse()
            self.face(pts, top if (k == 't' and top is not None) else mat)
    def box(self, FR, s0, s1, t0, t1, z0, z1, mat, top=None, skip='', j=0.0, taper=0.0):
        r = self.r
        def q(s, t, z): return (s+r.uniform(-j, j), t+r.uniform(-j, j), z+r.uniform(-j, j))
        a = taper
        self.hexa(FR, [q(s0, t0, z0), q(s1, t0, z0), q(s1, t1, z0), q(s0, t1, z0)],
                  [q(s0+a, t0+a, z1), q(s1-a, t0+a, z1), q(s1-a, t1-a, z1), q(s0+a, t1-a, z1)], mat, top, skip)
    def stone(self, p, dark=.16):
        """vat lieu mot vien da: reu tap trung o chan theo mang nhieu"""
        n = nz(p, .55, 11)
        lim = self.mossh*(1+1.6*n)
        if p[2] < lim and self.r.random() < .6: return G
        if n > .46 and self.r.random() < .5: return G
        return D if self.r.random() < dark else S
    def hull(self, pts, mat=None, moss=True):
        bm = bmesh.new()
        for p in pts: bm.verts.new(p)
        g = bmesh.ops.convex_hull(bm, input=bm.verts)
        bm.normal_update()
        cen = sum((Vector(p) for p in pts), Vector())/len(pts)
        for f in bm.faces:
            q = [v.co.copy() for v in f.verts]
            nn = (q[1]-q[0]).cross(q[2]-q[0])
            if nn.dot(q[0]-cen) < 0: q.reverse(); nn = -nn
            m = mat
            if m is None: m = S
            if moss and nn.length > 0 and nn.normalized().z > .55 and nz(q[0], .8, 5) > -.05: m = G
            self.face(q, m)
        bm.free()
    def chunk(self, c, size, rot, mat=None, moss=True, jit=.14):
        """khoi da xay bi vat canh"""
        r = self.r; pts = []
        R = Matrix.LocRotScale(Vector(c), rot, None)
        for i in range(8):
            sg = [(1 if i >> k & 1 else -1) for k in range(3)]
            p = [sg[k]*size[k]*.5*(1-r.uniform(0, jit)) for k in range(3)]
            for k in range(3):
                q = list(p); q[k] *= 1-r.uniform(.08, .28); pts.append(R @ Vector(q))
        self.hull(pts, mat, moss)
    def col_box(self, x0, x1, y0, y1, z0, z1, xf=None):
        self.ucx.append([(xf or Matrix()) @ Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    def tris(self): return sum(len(f)-2 for f in self.F)

def euler(r, a=1.0):
    from mathutils import Euler
    return Euler((r.uniform(-a, a), r.uniform(-a, a), r.uniform(0, 6.28))).to_quaternion()

# ------------------------------------------------------------------ vom nhon
class Arch:                       # vom gothic deu canh, tam moi cung nam o chan vom doi dien
    def __init__(s, c, base, spring, hw, th): s.c, s.base, s.spring, s.hw, s.th = c, base, spring, hw, th; s.R = 2*hw; s.apex = spring+s.R*math.sqrt(3)/2
    def half(s, z, ex=0.0):
        if z <= s.spring: return s.hw+ex
        q = (s.R+ex)**2-(z-s.spring)**2
        return max(0, math.sqrt(q)-s.hw) if q > 0 else 0

class Slit:
    def __init__(s, c, z, h=1.2, w=.2): s.c, s.z, s.h, s.w = c, z, h, w

def ring(mb, FR, A, t0, t1, n=6, th=None, dark=.12, jamb=.5):
    th = th or A.th; r = mb.r
    nj = max(1, round((A.spring-A.base)/jamb)); h = (A.spring-A.base)/nj
    for sd in (-1, 1):
        for i in range(nj):
            e = .10 if i % 2 else 0; f = r.uniform(0, .04)
            a, b = sorted((A.c+sd*A.hw, A.c+sd*(A.hw+th+e)))
            z = A.base+i*h
            p = FR @ Vector((a, t0, z)); mb.box(FR, a, b, t0-f, t1, z+.012, z+h-.012, mb.stone(p, dark))
        for i in range(n):
            a0, a1 = math.radians(60*i/n), math.radians(60*(i+1)/n); g = .004
            e = .07 if i % 2 else 0; f = r.uniform(0, .04)
            P = [(A.R, a0+g), (A.R+th+e, a0+g), (A.R+th+e, a1-g), (A.R, a1-g)]
            q = [(A.c+sd*(R*math.cos(a)-A.hw), A.spring+R*math.sin(a)) for R, a in P]
            m = mb.stone((q[0][0], 0, q[0][1]), dark)
            mb.hexa(FR, [(s, t0-f, z) for s, z in q], [(s, t1, z) for s, z in q], m)
    c, ap = A.c, A.apex; w = th*.5; k = th*.866          # da khoa dinh vom
    q = [(c, ap), (c+w, ap+k), (c, ap+th*1.45), (c-w, ap+k)]
    mb.hexa(FR, [(s, t0-.05, z) for s, z in q], [(s, t1, z) for s, z in q], S)

# ------------------------------------------------------------------ mat da xay
def sub(iv, a, b):
    out = []
    for x, y in iv:
        if b <= x or a >= y: out.append((x, y)); continue
        if a-x > .03: out.append((x, a))
        if y-b > .03: out.append((b, y))
    return out

def masonry(mb, FR, L, T, z0, z1, ch, bl, prof=None, arches=(), slits=(), front=True, back=True,
            core=None, rel=None, flush=False, miss=.03, dmax=.055):
    """loi theo tung hang da + tung vien loi ra khoi mach. prof(za,zb)->[(s0,s1)] cho mep vo giat cap"""
    r = mb.r; n = max(1, round((z1-z0)/ch)); h = (z1-z0)/n
    core = core or (0, L); rel = rel or (0, L); runs = []; rows = []
    for i in range(n):
        za, zb = z0+i*h, z0+(i+1)*h; iv = prof(za, zb) if prof else [(0, L)]
        ci, ri = list(iv), list(iv)
        for A in arches:
            if zb > A.base+.01 and za < A.apex: ci = sub(ci, A.c-A.half(za)-.05, A.c+A.half(za)+.05)
            if zb > A.base+.01 and za < A.apex+A.th*1.5:
                w = A.half(za, A.th)+.04 if za < A.apex+A.th*.8 else .1
                ri = sub(ri, A.c-w, A.c+w)
        for q in slits:
            if zb > q.z+.01 and za < q.z+q.h-.01: ci = sub(ci, q.c-q.w/2, q.c+q.w/2); ri = sub(ri, q.c-q.w/2-.24, q.c+q.w/2+.24)
        ci = [(max(a, core[0]), min(b, core[1])) for a, b in ci if min(b, core[1])-max(a, core[0]) > .05]
        ci = [(round(a, 3), round(b, 3)) for a, b in ci]; rows.append((za, zb, ri))
        if runs and runs[-1][2] == ci: runs[-1][1] = zb
        else: runs.append([za, zb, ci])
        if prof:                                             # da lo ra o canh vo
            for a, b in iv:
                for e, sg in ((a, -1), (b, 1)):
                    if .05 < e < L-.05:
                        k = max(2, round(T/.55)); w = T/k
                        for j in range(k):
                            if r.random() < .15: continue
                            x = r.uniform(.12, .5); s0, s1 = sorted((e-sg*.1, e+sg*x))
                            if r.random() < .45:
                                c = FR @ Vector((e+sg*x*.3, (j+.5)*w, (za+zb)/2)); q = (FR.to_3x3() @ Matrix.Rotation(r.uniform(-.25, .25), 3, 'Y')).to_quaternion()
                                mb.chunk(c, (min(x+.35, .9), w*.95, (zb-za)*r.uniform(.8, 1.15)), q, D if r.random() < .35 else S, moss=r.random() < .4, jit=.22); continue
                            mb.box(FR, max(0, s0), min(L, s1), j*w+.03, (j+1)*w-.03, za+.02, zb-r.uniform(.02, .12), mb.stone(FR @ Vector((e, 0, za)), .3), j=.03)
    for za, zb, ci in runs:
        for a, b in ci: mb.box(FR, a, b, 0, T, za, zb, D, top=G if prof else S)
    def face_rows(F2, flip):
        for i, (za, zb, ri) in enumerate(rows):
            for a, b in ri:
                if flip: a, b = L-b, L-a
                lo, hi = (rel if not flip else (L-rel[1], L-rel[0])); a, b = max(a, lo), min(b, hi)
                if b-a < .12: continue
                cuts = [a]; k = math.floor(a/bl)-1
                while True:
                    k += 1; s = (k+(.5 if i % 2 else 0))*bl+r.uniform(-.13, .13)*bl
                    if s > b-.3*bl: break
                    if s > cuts[-1]+.3*bl: cuts.append(s)
                cuts.append(b)
                for c0, c1 in zip(cuts, cuts[1:]):
                    if r.random() < miss: 
                        if r.random() < .5:
                            q = [F2 @ Vector(v) for v in ((c0+.03, -.006, za+.03), (c1-.03, -.006, za+.03), (c1-.03, -.006, zb-.03), (c0+.03, -.006, zb-.03))]; mb.face(q, G)
                        continue
                    ed0 = flush and i % 2 and c0 < .01; ed1 = flush and i % 2 and c1 > L-.01
                    d = .035 if (ed0 or ed1) else r.uniform(.012, dmax)
                    m = S if (ed0 or ed1) else mb.stone(F2 @ Vector(((c0+c1)/2, 0, (za+zb)/2)))
                    g = .014; bv = .03
                    A0, A1 = c0+(0 if ed0 else g), c1-(0 if ed1 else g); B0, B1 = c0+(0 if ed0 else g+bv), c1-(0 if ed1 else g+bv)
                    if B1-B0 < .04: continue
                    lo4 = [(A0, 0, za+g), (A1, 0, za+g), (A1, 0, zb-g), (A0, 0, zb-g)]
                    hi4 = [(B0, -d, za+g+bv), (B1, -d, za+g+bv), (B1, -d, zb-g-bv), (B0, -d, zb-g-bv)]
                    lo4 = [F2 @ Vector(v) for v in lo4]; hi4 = [F2 @ Vector(v) for v in hi4]
                    mb.face(hi4, m)
                    for x in range(4): y = (x+1) % 4; mb.face([lo4[x], lo4[y], hi4[y], hi4[x]], m)
    if front: face_rows(FR, False)
    if back: face_rows(FR @ T3((L, T, 0)) @ RZ(180), True)
    for q in slits:
        w = q.w/2
        mb.box(FR, q.c-w-.02, q.c+w+.02, .45, min(T, .8), q.z, q.z+q.h, D)
        for sd in (-1, 1):
            k = 2
            for i in range(k):
                a, b = sorted((q.c+sd*w, q.c+sd*(w+.22+.08*(i % 2)))); mb.box(FR, a, b, -.075, .3, q.z+i*q.h/k+.01, q.z+(i+1)*q.h/k-.01, S)
        mb.box(FR, q.c-w-.3, q.c+w+.3, -.08, .3, q.z+q.h, q.z+q.h+.26, S); mb.box(FR, q.c-w-.26, q.c+w+.26, -.1, .3, q.z-.16, q.z, S, top=G)

def quoins(mb, x, y, z0, z1, h=.65, w=.62, pr=.06, half=None):
    """da goc xen ke dai-ngan o 4 goc thap (tam 0,0)"""
    n = round((z1-z0)/h); h = (z1-z0)/n
    for cx, cy in ((-x, -y), (x, -y), (x, y), (-x, y)):
        if half and not half(cx, cy): continue
        for i in range(n):
            a, b = (w*1.6, w*.8) if i % 2 else (w*.8, w*1.6); sx, sy = (1 if cx > 0 else -1), (1 if cy > 0 else -1)
            x0, x1 = sorted((cx+sx*pr, cx-sx*a)); y0, y1 = sorted((cy+sy*pr, cy-sy*b)); z = z0+i*h
            mb.box(Matrix(), x0, x1, y0, y1, z+.012, z+h-.012, mb.stone((cx, cy, z), .1), skip='')

def merlons(mb, FR, L, t0, t1, z0, z1, n, frac=.6, miss=(), low=()):
    p = L/n
    for i in range(n):
        if i in miss: 
            c = (i+.5)*p; mb.box(FR, c-p*.2, c+p*.12, t0+.03, t1-.04, z0-.02, z0+.28, D, top=G, j=.04); continue
        c = (i+.5)*p; w = p*frac/2; h = z1-z0; ht = h*(.62 if i in low else 1); jj = mb.r.uniform(-.02, .02)
        mb.box(FR, c-w, c+w, t0+.02+jj, t1-.02, z0, z0+ht*.45, mb.stone((c, 0, 9), .2), skip='b')
        mb.box(FR, c-w+.02, c+w-.02, t0+.035, t1-.035, z0+ht*.45+.01, z0+ht-.16, mb.stone((c+3, 0, 9), .2), skip='b')
        if i not in low: mb.box(FR, c-w-.045, c+w+.045, t0-.0, t1+.0, z1-.16, z1, S, top=G if nz((c, 0, z1), .9, 2) > 0 else S, taper=.05)

# ------------------------------------------------------------------ mo-dun
def wall_like(mb, prof=None, parapet=True, slits=()):
    I = T3((0, .13, 0)); T = .81
    masonry(mb, I, 4, T, 0, 4.5, .5, 1.0, prof, slits=slits, flush=True)
    if parapet:
        mb.box(Matrix(), 0, 4, 0, 1.0, 4.5, 4.72, S, top=G)                       # go da
        masonry(mb, T3((0, .1, 0)), 4, .42, 4.72, 5.22, .5, 1.0, flush=True, back=True)
        merlons(mb, T3((0, .05, 0)), 4, 0, .52, 5.22, 6.0, 2, .6)

def SM_Wall():
    mb = MB('SM_Wall', 11); wall_like(mb, slits=[Slit(2, 2.0, 1.0)]); mb.col_box(0, 4, 0, 1, 0, 5.22); mb.col_box(0, 4, 0, .55, 5.2, 6); return mb

def SM_WallBroken():
    mb = MB('SM_WallBroken', 23)
    e = [4, 4, 4, 3.75, 3.3, 3.0, 2.45, 2.2, 1.55, 1.3, .7]
    masonry(mb, T3((0, .13, 0)), 4, .81, 0, 5.5, .5, 1.0, lambda a, b: [(0, e[min(10, round(a/.5))])], flush=True, miss=.08)
    mb.box(Matrix(), 0, .95, 0, .3, 4.5, 4.72, S, top=G); mb.chunk((.35, .5, 5.72), (.6, .7, .5), euler(mb.r, .1))
    for i in range(12):
        s = mb.r.uniform(.2, .55); mb.chunk((mb.r.uniform(1.4, 3.7), mb.r.choice([.3, .7]), .1), (s, s*.7, s*.6), euler(mb.r, .4), jit=.2) if i < 5 else None
    for x, z in ((2.6, 3.1), (3.5, 2.1), (1.8, 4.1), (3.9, 1.6)):
        mb.chunk((x-.25, .5+mb.r.uniform(-.15, .15), z), (.55, .6, .4), euler(mb.r, .2))
    mb.col_box(0, 4, 0, 1, 0, 1.7); mb.col_box(0, 3.1, 0, 1, 1.6, 3.2); mb.col_box(0, 1.8, 0, 1, 3.1, 5.4); return mb

def SM_WallBase():
    """de tuong co chan xoai, 4 x 1,5 x 3 m; tuong 6 m dat len tren o y=+0,5"""
    mb = MB('SM_WallBase', 31); mb.mossh = 1.5
    masonry(mb, T3((0, .1, 0)), 4, 1.32, 0, 2.5, .5, 1.0, flush=True, dmax=.09)
    I = Matrix()
    for i in range(4):
        g0, g1 = (0 if i == 0 else .012), (0 if i == 3 else .012)
        mb.hexa(I, [(i+g0, 0, 2.5), (i+1-g1, 0, 2.5), (i+1-g1, 1.5, 2.5), (i+g0, 1.5, 2.5)],
                [(i+g0, .56, 3.0), (i+1-g1, .56, 3.0), (i+1-g1, 1.5, 3.0), (i+g0, 1.5, 3.0)], G if i in (1, 2) else S)
    mb.col_box(0, 4, 0, 1.5, 0, 3); return mb

def SM_WallCorner():
    """goc/thap canh 3 x 3 x 7,5 m"""
    mb = MB('SM_WallCorner', 41); C = T3((1.5, 1.5, 0)); h = 1.36
    for k in range(4):
        FR = C @ RZ(90*k) @ T3((-h, -h, 0))
        masonry(mb, FR, 2*h, .7, 0, 6.0, .5, .95, back=False, rel=(.35, 2*h-.35), core=(0, 2*h) if k % 2 == 0 else (.7, 2*h-.7), slits=[Slit(h, 3.0, 1.0)] if k % 2 == 0 else ())
        masonry(mb, C @ RZ(90*k) @ T3((-1.42, -1.42, 0)), 2.84, .42, 6.25, 6.75, .5, .95)
        merlons(mb, C @ RZ(90*k) @ T3((-1.45, -1.45, 0)), 2.9, 0, .5, 6.75, 7.5, 2, .62, miss=(1,) if k == 1 else ())
    old = mb.xf; mb.xf = C; quoins(mb, h, h, 0, 6, .5, .4); mb.xf = old
    for a, b in ((.3, .95), (2.05, 2.7)): mb.box(Matrix(), 0, 3, a, b, 0, 5.95, S); mb.box(Matrix(), a, b, 0, 3, 0, 5.95, S)
    mb.box(Matrix(), 0, 3, 0, 3, 6.0, 6.25, S, top=G); mb.col_box(0, 3, 0, 3, 0, 7.0); return mb

def SM_Gate():
    """12 x 3 x 11 m, long cong rong 4,4 m, dinh vom 6,0 m"""
    mb = MB('SM_Gate', 53); I = Matrix(); c = 6.0; mb.mossh = 1.1
    Ain, Aout = Arch(c, 0, 2.2, 2.2, .6), Arch(c, 0, 2.2, 2.65, .52)
    # lop truoc va lop sau: hai cap vom lui dan
    masonry(mb, T3((0, .85, 0)), 12, .6, 0, 7.5, .5, 1.1, arches=[Aout], back=False, rel=(2.5, 9.5), core=(.5, 11.5))
    masonry(mb, T3((0, 1.45, 0)), 12, 1.45, 0, 9.0, .5, 1.1, arches=[Ain], front=False, core=(.5, 11.5), rel=(0, 12))
    ring(mb, T3((0, .85, 0)), Aout, -.22, .66, 7); ring(mb, T3((0, 1.4, 0)), Ain, 0, 1.56, 7)
    H = Arch(c, 2.0, 2.2, 3.17, .16)                                                     # go bao vom
    H.R = Aout.R+.52; H.off = 0
    for sd in (-1, 1):
        n = 7; R0, R1 = Aout.R+.5, Aout.R+.68
        for i in range(n):
            a0, a1 = math.radians(63.5*i/n), math.radians(63.5*(i+1)/n)
            q = [(c+sd*max(0, R*math.cos(a)-Aout.hw), 2.2+R*math.sin(a)) for R, a in ((R0, a0), (R1, a0), (R1, a1), (R0, a1))]
            mb.hexa(I, [(s, .5, z) for s, z in q], [(s, .9, z) for s, z in q], S)
    # hai tru
    for x0 in (0, 9.4):
        F = T3((x0+.12, .12, 0)); w, d = 2.36, 2.76
        fr = [(F, w, d), (F @ T3((w, 0, 0)) @ RZ(90), d, w), (F @ T3((w, d, 0)) @ RZ(180), w, d), (F @ T3((0, d, 0)) @ RZ(270), d, w)]
        for k, (f, l, t) in enumerate(fr):
            masonry(mb, f, l, .5, 0, 9.5, .5, .95, front=True, back=False, rel=(.3, l-.3), core=(0, l) if k % 2 == 0 else (.5, l-.5),
                    slits=[Slit(l/2, 5.0, 1.0)] if k == 0 else ())
        old = mb.xf; mb.xf = T3((x0+1.3, 1.5, 0)); quoins(mb, w/2, d/2, 0, 9.5, .5, .42); mb.xf = old
        for z in (3.5, ): mb.box(I, x0+.02, x0+2.58, .02, .5, z, z+.2, S, top=G)
        mb.box(I, x0, x0+2.6, 0, 3, 9.5, 9.75, S, top=G)
        P = T3((x0+.04, .04, 0)); w, d = 2.52, 2.92
        for k, (f, l) in enumerate([(P, w), (P @ T3((w, 0, 0)) @ RZ(90), d), (P @ T3((w, d, 0)) @ RZ(180), w), (P @ T3((0, d, 0)) @ RZ(270), d)]):
            masonry(mb, f, l, .4, 9.75, 10.2, .45, .9); merlons(mb, f, l, 0, .46, 10.2, 11.0, 2, .6, low=(0,) if (k == 1 and x0 == 0) else ())
    for a, b in ((0, .4), (11.6, 12)): mb.box(I, a, b, .65, 2.1, 0, 9.45, S)                # go noi kin voi tuong ke
    # con son + lan can tren vom
    n = 11
    for i in range(n):
        s = 2.72+(9.28-2.72)*(i+.5)/n; w = .15
        mb.hexa(I, [(s-w, .62, 6.95), (s+w, .62, 6.95), (s+w, .95, 6.95), (s-w, .95, 6.95)], [(s-w, .3, 7.4), (s+w, .3, 7.4), (s+w, .95, 7.4), (s-w, .95, 7.4)], S)
    mb.box(I, 2.5, 9.5, .22, 1.6, 7.4, 7.65, S, top=G)
    masonry(mb, T3((0, .34, 0)), 12, .55, 7.65, 9.15, .5, 1.0, front=True, core=(2.5, 9.5), rel=(2.6, 9.4), slits=())
    mb.box(I, 2.5, 9.5, .8, 2.95, 8.8, 9.0, S, top=G)
    merlons(mb, T3((2.6, .3, 0)), 6.8, 0, .6, 9.15, 10.0, 5, .6, low=(3,)); merlons(mb, T3((9.4, 2.95, 0)) @ RZ(180), 6.8, 0, .45, 9.0, 9.8, 5, .6, miss=(1,))
    mb.col_box(0, 3.75, 0, 3, 0, 11); mb.col_box(8.25, 12, 0, 3, 0, 11); mb.col_box(3.75, 8.25, .2, 3, 6.1, 10)
    for sd in (-1, 1): mb.ucx.append([Vector((c+sd*a, y, z)) for a, z in ((2.25, 4.3), (2.25, 6.1), (1.05, 6.1)) for y in (.6, 3)])
    return mb

def SM_TowerIntact():
    """10 x 10 x 22 m, tam o chan"""
    mb = MB('SM_TowerIntact', 67); h = 4.72; I = Matrix(); mb.mossh = 2.6
    A = Arch(h, 13.0, 15.3, 1.75, .5); T = 1.2
    for k in range(4):
        FR = RZ(90*k) @ T3((-h, -h, 0)); cr = (0, 2*h) if k % 2 == 0 else (T, 2*h-T)
        sl = {0: [Slit(3.2, 4.55, 1.3), Slit(6.3, 9.1, 1.3)], 1: [Slit(4.7, 7.8, 1.3)], 2: [Slit(4.7, 9.1, 1.3)], 3: [Slit(5.6, 6.5, 1.3), Slit(3.4, 9.75, 1.3)]}[k]
        masonry(mb, FR, 2*h, T, 0, 12.35, .65, 1.35, back=False, core=cr, rel=(.7, 2*h-.7), slits=sl)
        masonry(mb, FR, 2*h, T, 13.0, 19.5, .65, 1.35, back=False, core=cr, rel=(.7, 2*h-.7), arches=[A])
        ring(mb, FR, A, -.14, T+.04, 6, dark=.05); mb.box(FR, A.c-2.5, A.c+2.5, -.2, T+.1, 12.98, 13.16, S, top=G)
        # vom phu lui vao va mau da tracery con sot
        mb.box(FR, A.c-.1, A.c+.1, .5, .75, 13.1, 13.1+[2.9, 1.1, 3.6, 2.2][k], S, j=.02)
        # chan xoai
        q = 5.0; F = RZ(90*k)
        mb.hexa(F, [(-q, -q, 0), (q, -q, 0), (q, -4.3, 0), (-q, -4.3, 0)], [(-q, -q, .9), (q, -q, .9), (q, -4.3, .9), (-q, -4.3, .9)], D)
        mb.hexa(F, [(-q, -q, .9), (q, -q, .9), (q, -4.3, .9), (-q, -4.3, .9)], [(-4.75, -4.75, 1.4), (4.75, -4.75, 1.4), (4.75, -4.2, 1.4), (-4.75, -4.2, 1.4)], G)
        P = RZ(90*k) @ T3((-4.9, -4.9, 0))
        masonry(mb, P, 9.8, .55, 19.85, 20.6, .75, 1.35)
        merlons(mb, P @ T3((1.25, -.02, 0)), 7.3, 0, .6, 20.6, 21.6, 4, .58, miss={0: (2,), 1: (0,), 3: ()}.get(k, ()), low={3: (1,), 2: (2,)}.get(k, ()))
        c = P @ T3((.0, .0, 0)); mb.box(c, -.05, 1.25, -.05, 1.25, 20.6, 21.75, mb.stone((k*3, 0, 9), .1), j=.02); mb.box(c, -.1, 1.3, -.1, 1.3, 21.75, 22.0, S, top=G, taper=.06)
        for i in range(13):                                                              # con son do lan can
            s = .5+i*.733; mb.hexa(P, [(s-.13, .2, 19.15), (s+.13, .2, 19.15), (s+.13, .4, 19.15), (s-.13, .4, 19.15)], [(s-.13, -.02, 19.55), (s+.13, -.02, 19.55), (s+.13, .4, 19.55), (s-.13, .4, 19.55)], S)
    quoins(mb, h, h, 1.3, 19.5, .65, .62)
    mb.box(I, -4.95, 4.95, -4.95, 4.95, 12.35, 13.0, S, top=G)                             # go chia tang + san
    for k in range(4): mb.box(RZ(90*k), -5, 5, -5, -3.4, 19.5, 19.85, S, top=G)
    mb.col_box(-5, 5, -5, 5, 0, 13); mb.col_box(-5, 5, -5, 5, 19, 20.6)
    for x in (-1, 1):
        for y in (-1, 1): a, b = sorted((x*5, x*1.8)); e, f = sorted((y*5, y*1.8)); mb.col_box(a, b, e, f, 13, 19)
    return mb

def SM_TowerBroken():
    """than thap 9 x 9 nga 20 do ve -X cuc bo, mep +X toac ra; goc thap con dung"""
    mb = MB('SM_TowerBroken', 79); h = 4.4; T = 1.15; mb.mossh = .8; tilt = Matrix.Rotation(math.radians(-20), 4, 'Y')
    rr = random.Random(5)
    bite = {}
    def right(a):                                       # mep vo ben phai, giat theo tung hang
        i = round(a/.65)
        if i not in bite:
            z = a
            base = 1.6 if z < .5 else 3.1 if z < 3 else 3.7-.12*(z-3) if z < 7 else 3.0-.6*(z-7) if z < 10 else 1.1
            bite[i] = max(.5, base+rr.uniform(-.45, .45)+.75*math.sin(z*1.15+.6))
        return 2*h-bite[i]
    crack = lambda a: 4.7+.32*(a-6)+.35*math.sin(a*2.3)
    def pf(a, b):
        iv = [(0, right(a))]
        if a > 5.1: iv = sub(iv, crack(a), crack(a)+.14+.07*(a-5))
        return iv
    def pb(a, b): return [(max(.05, 2*h-right(a)+.7*math.sin(a*3)+.3), 2*h)]     # tuong sau: s dao chieu
    mb.xf = tilt
    top = 10.4
    for k in (0, 2, 3):
        FR = RZ(90*k) @ T3((-h, -h, 0)); cr = (0, 2*h) if k == 0 else (0, 2*h) if k == 2 else (T, 2*h-T)
        sl = {0: [Slit(2.4, 7.15, 1.3), Slit(3.3, 3.25, 1.3)], 2: [], 3: [Slit(5.4, 6.5, 1.3), Slit(3.0, 2.6, 1.3)]}[k]
        masonry(mb, FR, 2*h, T, -1.95, top, .65, 1.3, prof={0: pf, 2: pb}.get(k), back=False, core=cr, rel=(.6, 2*h) if k == 0 else (0, 2*h-.6) if k == 2 else (.6, 2*h-.6), slits=sl, miss=.05)
    # tuong ben vo (+X): chi con manh phia sau
    FR = RZ(90) @ T3((-h, -h, 0))
    masonry(mb, FR, 2*h, T, -1.95, 5.85, .65, 1.3, prof=lambda a, b: [(1.8+.55*abs(a)+rr.uniform(-.3, .3), 2*h-1.2)] if a < 4.5 else [], back=False, rel=(0, 2*h-1.2))
    quoins(mb, h, h, -1.3, top, .65, .6, half=lambda x, y: x < 0)
    # gờ + lan can + lo chau mai phan con lai
    mb.box(Matrix(), -4.55, 3.4, -4.55, -3.3, top, top+.3, S, top=G); mb.box(Matrix(), -4.55, 2.9, 3.3, 4.55, top, top+.3, S, top=G); mb.box(Matrix(), -4.55, -3.3, -3.3, 3.3, top, top+.3, S, top=G)
    P = lambda k: RZ(90*k) @ T3((-4.5, -4.5, 0)); z = top+.3
    masonry(mb, P(0), 9, .5, z, z+.65, .65, 1.3, prof=lambda a, b: [(0, 7.75)]); masonry(mb, P(2), 9, .5, z, z+.65, .65, 1.3, prof=lambda a, b: [(1.7, 9)]); masonry(mb, P(3), 9, .5, z, z+.65, .65, 1.3)
    merlons(mb, P(0), 7.6, 0, .55, z+.65, z+1.6, 5, .58, low=(4,)); merlons(mb, P(2) @ T3((1.8, 0, 0)), 7.2, 0, .55, z+.65, z+1.6, 4, .58, miss=(0,)); merlons(mb, P(3), 9, 0, .55, z+.65, z+1.6, 5, .58, miss=(3,))
    mb.box(Matrix(), -3.4, 1.8, -3.4, 3.4, 6.2, 6.6, D, top=G, j=.15)                                   # san tang vo
    for i in range(16):                                                                   # da ket trong long thap vo
        s = mb.r.uniform(.6, 1.5); mb.chunk((mb.r.uniform(-1.5, 3.0), mb.r.uniform(-3, 3), mb.r.uniform(-.5, 1.6)), (s, s*.8, s*.65), euler(mb.r, .5))
    mb.xf = Matrix()
    # goc thap: hai manh tuong con dung phia +X, thap dan
    prf = [(.0, 8.8), (.3, 8.6), (.5, 8.2), (1.1, 7.7), (1.4, 6.6), (2.2, 5.9), (3.4, 5.4)]
    F = RZ(90) @ T3((-4.4, -5.0, 0))
    masonry(mb, F, 8.8, 1.25, 0, 4.55, .65, 1.3, prof=lambda a, b: [prf[min(6, round(a/.65))]], back=True, miss=.08)
    for y0, sg in ((-4.4, 0), (3.2, 2)):
        L = 3.4; F = (T3((1.55, -4.4, 0)) if sg == 0 else T3((4.95, 4.4, 0)) @ RZ(180))
        e = [0, .3, .9, 1.7, 2.3]
        masonry(mb, F, L, 1.2, 0, 2.6, .65, 1.3, prof=(lambda a, b: [(e[min(4, round(a/.65))], L)]) if sg == 0 else (lambda a, b: [(0, L-e[min(4, round(a/.65))])]), back=False, miss=.08)
    mb.col_box(-4.5, 1.6, -4.5, 4.5, -2, 11.8, tilt); mb.ucx.append([Vector((x, y, 0)) for x in (0, 5) for y in (-4.4, 4.4)]+[Vector((x, y, 3)) for x in (2, 4.8) for y in (-3.4, 3.4)])
    return mb

def SM_Steps():
    mb = MB('SM_Steps', 83); mb.mossh = .3
    for i in range(6):
        cuts = [0]+[x+mb.r.uniform(-.2, .2) for x in ((1.3, 2.7) if i % 2 else (.8, 2.0, 3.2))]+[4]
        for a, b in zip(cuts, cuts[1:]): mb.box(Matrix(), a+.008, b-.008, i*.5+(mb.r.uniform(0, .05) if i else 0), 3 if i == 5 else (i+1)*.5+.12, i*.25-.01 if i else 0, (i+1)*.25-mb.r.uniform(0, .012), mb.stone((a, i, .5), .15), top=G if mb.r.random() < .22 else S)
        if i < 5: mb.box(Matrix(), .02, 3.98, (i+1)*.5, 3, i*.25, (i+1)*.25, D, skip='t')
    mb.ucx.append([Vector((x, y, z)) for x in (0, 4) for y, z in ((0, 0), (0, .25), (2.5, 1.5), (3, 1.5), (3, 0))]); return mb

def SM_Rubble():
    """dong do nat khoang 7 x 6 x 2,7 m"""
    mb = MB('SM_Rubble', 97); r = mb.r; n = 16; rings = [(1, -.15), (.8, .55), (.55, 1.25), (.28, 1.8)]; X, Y = 3.2, 2.7; P = []
    for k, (q, z) in enumerate(rings):
        P.append([Vector((math.cos(a := i*2*math.pi/n)*X*q*(1+.14*nz((math.cos(a), math.sin(a), k), 1.5, 1)), math.sin(a)*Y*q*(1+.14*nz((math.sin(a), k, math.cos(a)), 1.5, 4)), z+(r.uniform(-.12, .12) if k else 0))) for i in range(n)])
    for a, b in zip(P, P[1:]):
        for i in range(n):
            j = (i+1) % n; m = G if r.random() < .5 else D; mb.face([a[i], a[j], b[j]], m); mb.face([a[i], b[j], b[i]], m)
    c = Vector((0, 0, 1.95))
    for i in range(n): mb.face([P[-1][i], P[-1][(i+1) % n], c], G)
    def surf(x, y): q = math.hypot(x/X, y/Y); return max(0, 1.95*(1-q))+.02
    for i in range(78):
        big = i < 13; a = r.uniform(0, 6.283); q = math.sqrt(r.uniform(.0, .75 if big else 1.15)); x, y = math.cos(a)*X*q, math.sin(a)*Y*q
        s = r.uniform(.95, 1.55) if big else r.uniform(.28, .8)*(1.15-.3*q)
        mb.chunk((x, y, surf(x, y)+s*.12), (s, s*r.uniform(.6, .95), s*r.uniform(.45, .75)), euler(r, .55), D if r.random() < .22 else S, moss=r.random() < .55, jit=.18)
    mb.ucx.append([Vector((math.cos(a)*X*q, math.sin(a)*Y*q, z)) for q, z in ((.97, 0), (.62, 1.9)) for a in [i*math.pi/6 for i in range(12)]]); return mb

def rockpts(r, c, R, n=34):
    out = []; q = euler(r, .35)
    for i in range(n):
        v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); k = max(abs(v.x), abs(v.y), abs(v.z))
        v = v*(.55+.45/k*.62)*r.uniform(.86, 1.05); out.append(Vector(c)+q @ Vector((v.x*R[0], v.y*R[1], v.z*R[2])))
    return out

def SM_Rock():
    """mom da goc khoang 6 x 5 x 2,5 m, chim 0,6 m"""
    mb = MB('SM_Rock', 101); r = mb.r
    for c, R in (((0, 0, .5), (2.1, 1.7, 1.55)), ((-1.5, .6, .2), (1.4, 1.5, 1.35)), ((1.6, -.5, .15), (1.3, 1.4, 1.25)), ((.5, 1.4, .0), (1.6, 1.0, 1.0)), ((-.7, -1.4, .0), (1.5, 1.0, .95)), ((2.3, .8, -.15), (.9, .8, .8)), ((-2.4, -.6, -.15), (.8, .9, .85))):
        p = rockpts(r, c, R); p = [Vector((v.x, v.y, max(v.z, -.6))) for v in p]; mb.hull(p, S if r.random() < .65 else D); mb.ucx.append([v for v in p])
    return mb

def SM_Boulder():
    """mot tang da xay roi, khoang 1,3 m"""
    mb = MB('SM_Boulder', 103); r = mb.r
    mb.chunk((0, 0, .32), (1.3, 1.0, .85), euler(r, .22), S, jit=.2); mb.chunk((.75, .35, .12), (.5, .42, .36), euler(r, .4), D); mb.chunk((-.6, -.55, .08), (.36, .4, .3), euler(r, .4), S)
    mb.col_box(-.55, .55, -.42, .42, 0, .65); return mb

KIT = [SM_Wall, SM_WallCorner, SM_Gate, SM_TowerIntact, SM_TowerBroken, SM_Steps, SM_WallBroken, SM_Rubble, SM_WallBase, SM_Rock, SM_Boulder]

# ------------------------------------------------------------------ lap
PL = []
def put(asset, bx, by, bz=0, yaw=0, group='castle', scale=1.0, collide=True):
    y = (-yaw+180) % 360-180
    PL.append(dict(asset=asset, x=round(bx*100, 1), y=round(-by*100, 1), z=round(1200+bz*100, 1), yaw=round(y, 2), pitch=0, roll=0, scale=round(scale, 3), group=group, collide=collide))
# E = toa do dong (m) = ue_y/100
def south(a, E, x=-32, z=0, **k): put(a, x, -E, z, -90, **k)             # chiem E..E+4, x..x+1
def southF(a, E, x=-32, z=0, **k): put(a, x+1, -(E+4), z, 90, **k)        # dao: dau day o E+4, vo dan ve tay
def east(a, x, z=0, E=36, **k): put(a, x, -E, z, 0, **k)                  # chiem x..x+4
def eastF(a, x, z=0, E=36, **k): put(a, x+4, -E+1, z, 180, **k)
def west(a, x, z=0, E=-36, **k): put(a, x+4, -E, z, 180, **k)
def westF(a, x, z=0, E=-36, **k): put(a, x, -E-1, z, 0, **k)
def north(a, E, x=32, z=0, **k): put(a, x, -E, z, 90, **k)                # chiem E-4..E
def northF(a, E, x=32, z=0, **k): put(a, x-1, -(E-4), z, -90, **k)

PATH = [(-70, 28), (-54, 28), (-46, 18), (-40, 0), (-26, 0)]
def pdist(x, E):
    b = 1e9
    for (ax, ay), (cx, cy) in zip(PATH, PATH[1:]):
        dx, dy = cx-ax, cy-ay; t = max(0, min(1, ((x-ax)*dx+(E-ay)*dy)/(dx*dx+dy*dy))); b = min(b, math.hypot(x-ax-t*dx, E-ay-t*dy))
    return b
RAD = {'SM_Rock': 3.4, 'SM_Rubble': 3.8, 'SM_Boulder': 1.0}
def scat(a, x, E, s, group='rubble', yaw=None, z=0, r=random.Random(9)):
    if pdist(x, E) < 2.6+RAD[a]*s or math.hypot(x, E) > 47.5: return False
    put(a, x, -E, z, r.uniform(-180, 180) if yaw is None else yaw, group=group, scale=s, collide=not (a == 'SM_Boulder' and s < .6)); return True

def layout():
    r = random.Random(2024)
    put('SM_Gate', -33, 6, 0, -90, group='gate')
    for E in (-21.5, -17.5, -13.5, -9.5, 5.5, 9.5, 13.5): south('SM_WallBase', E, -32.5, group='wall_south')
    for E in (-9.5, -13.5, 5.5, 9.5, 13.5): south('SM_Wall', E, z=3, group='wall_south')
    southF('SM_WallBroken', -17.5, z=3, group='wall_south'); southF('SM_WallBroken', -25.5, z=0, group='wall_south')
    put('SM_TowerIntact', -29, -20.5, 0, -90, group='tower_east'); put('SM_TowerBroken', -28, 29.5, 0, -101, group='tower_west')
    south('SM_Wall', 25, group='wall_south'); south('SM_Wall', 29, group='wall_south')
    # goc va thap canh giua tuong
    for x, E in ((-32, 36), (29, 36), (29, -33)): put('SM_WallCorner', x, -E, 0, 0, group='corner')
    put('SM_WallCorner', -1.5, -36.5, 0, 0, group='corner'); put('SM_WallCorner', -1.5, 33.5, 0, 0, group='corner')
    for x in range(-29, -1, 4): east('SM_Wall', x, group='wall_east')
    for x in (1, 5, 21, 25): east('SM_Wall', x, group='wall_east')
    east('SM_WallBroken', 9, group='wall_east'); east('SM_WallBroken', 13, group='wall_east'); eastF('SM_WallBroken', 17, group='wall_east')
    west('SM_WallBroken', -25, group='wall_west'); west('SM_WallBroken', -21, group='wall_west')
    for x in (-17, -13, -9, -5): west('SM_Wall', x, group='wall_west')
    westF('SM_WallBroken', 1, group='wall_west'); west('SM_WallBroken', 5, group='wall_west'); west('SM_Wall', 9, group='wall_west'); westF('SM_WallBroken', 13, group='wall_west'); west('SM_WallBroken', 17, group='wall_west'); west('SM_WallBroken', 21, group='wall_west'); west('SM_Wall', 25, group='wall_west')
    # tuong bac thua, do nat
    north('SM_Wall', 33, group='wall_north'); north('SM_WallBroken', 29, group='wall_north'); northF('SM_WallBroken', 13, group='wall_north'); north('SM_Wall', 9, group='wall_north'); north('SM_WallBroken', 5, group='wall_north')
    northF('SM_WallBroken', -13, group='wall_north'); north('SM_Wall', -17, group='wall_north'); north('SM_WallBroken', -21, group='wall_north'); northF('SM_WallBroken', -29, group='wall_north')
    # san truoc: hai tuong ben E=+-12, day san bi da sap chan tu x>-16
    for x in (-31, -27, -23, -19): put('SM_Wall', x, 12, 0, 0, group='court'); put('SM_Wall', x+4, -12, 0, 180, group='court')
    put('SM_WallBroken', -15, 12, 0, 0, group='court'); put('SM_WallBroken', -15, -13, 0, 0, group='court')
    put('SM_Steps', -19, -9, 0, 180, group='court')
    for x, E, s, a in ((-10.4, -10, 1.35, 20), (-10.6, -5, 1.3, 95), (-10.9, 0, 1.25, 200), (-10.6, 5, 1.3, 310), (-10.4, 10, 1.35, 160), (-7, -7.5, 1.5, 60), (-6.6, 0, 1.7, 130), (-7, 7.5, 1.5, 240)):
        put('SM_Rubble', x, -E, 0, a, group='court_block', scale=s)
    for E in (-14, -10, 2, 6, 10): south('SM_WallBase', E, -5.5, group='keep')
    for E in (6, 10): south('SM_Wall', E, -5, z=3, group='keep')
    south('SM_WallBroken', -14, -5, z=3, group='keep'); southF('SM_WallBroken', 2, -5, z=3, group='keep'); southF('SM_WallBroken', -10, -5, z=3, group='keep'); south('SM_WallBase', -6, -5.5, group='keep'); south('SM_WallBase', -2, -5.5, group='keep')
    # da do o chan thap gay: lon sat chan, nho dan ra xa
    for x, E, s, z in ((-33.8, -24.6, 1.25, 0), (-35.0, -29.5, 1.15, 0), (-33.0, -34.2, 1.05, 0), (-34.6, -20.0, 1.1, 0), (-29.0, -23.4, 1.3, .9), (-32.6, -27.0, 1.0, .9), (-35.4, -15.0, .8, 0), (-28.0, -35.8, 1.0, 0), (-23.0, -36.0, .9, 0), (-22.0, -30, 1.1, 0), (-38.2, -23.0, .8, 0), (-37.9, -28.0, .6, 0), (-38.0, -17.6, .6, 0), (-30.5, -20.0, .9, 1.4), (-35.2, -31.6, .8, 0)):
        scat('SM_Rubble', x, E, s, 'rubble_west', z=z)
    for x, E, s in ((-37.4, -31.0, .8), (-36.2, -11.0, .55), (-30.5, -37.0, 1.0), (-40.4, -20.5, .6), (-35.8, -26.8, .9)): scat('SM_Rock', x, E, s, 'rock')
    k = 0
    while k < 62:
        a = r.uniform(math.radians(110), math.radians(320)); d = 5+abs(r.gauss(0, 7)); x = -31+math.cos(a)*d; E = -27+math.sin(a)*d*1.35
        if E > -7 or x > -33.6 and E > -38: continue
        s = max(.25, 1.75-.11*d)*r.uniform(.75, 1.2); k += 1; scat('SM_Boulder', x, E, s, 'rubble_west')
    # mom da reu ben phai cong va duoi thap cao
    for x, E, s in ((-35.4, 10.2, .65), (-36.0, 14.8, 1.0), (-36.2, 20.0, 1.3), (-35.6, 25.6, 1.45), (-34.0, 31.4, 1.35), (-31.0, 35.9, 1.2), (-26, 38.4, 1.0), (-39.6, 22.8, .85), (-38.4, 27.6, .8), (-21, 38, .7), (6, 38, .8), (24, 38, .8), (-8, -38.2, .8), (12, -38, .85), (26, -37.5, .8), (34, -20, .9), (34.5, 10, .85)):
        scat('SM_Rock', x, E, s, 'rock')
    for x, E, s in ((-33.9, 27.5, .5), (-34.0, 8.6, .42), (14.5, 36.5, .8), (19.5, -36.5, .8), (3.5, -36.5, .7), (31.5, 19, 1.0), (31.5, -3, 1.1), (31.5, -9, 1.0), (31.5, -27, .9)): scat('SM_Rubble', x, E, s, 'rubble')
    for i in range(34):
        E = r.uniform(5, 38); x = -34.8-abs(r.gauss(0, 3)); scat('SM_Boulder', x, E, max(.22, 1.0-.14*(-34.8-x))*r.uniform(.5, 1.1), 'rubble_east')

# ------------------------------------------------------------------ xuat
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'
    mats = []
    for n in MATS:
        m = bpy.data.materials.new(n); m.diffuse_color = COL[n]; m.use_nodes = True
        b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = COL[n]; b.inputs['Roughness'].default_value = .9; mats.append(m)
    kc = bpy.data.collections.new('Kit'); sc.collection.children.link(kc); objs = {}; os.makedirs(OUT, exist_ok=True); info = {}
    for i, fn in enumerate(KIT):
        mb = fn(); me = bpy.data.meshes.new(mb.name); me.from_pydata(mb.V, [], mb.F)
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', mb.M); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for t in mb.UV for c in t])
        me.update(); me.validate(); o = bpy.data.objects.new(mb.name, me); kc.objects.link(o); sel = [o]
        for j, pts in enumerate(mb.ucx):
            bm = bmesh.new(); [bm.verts.new(p) for p in pts]; res = bmesh.ops.convex_hull(bm, input=bm.verts)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            nm = f'UCX_{mb.name}_{j:02d}'; um = bpy.data.meshes.new(nm); bm.to_mesh(um); bm.free(); u = bpy.data.objects.new(nm, um); u.display_type = 'WIRE'; u.hide_render = True; kc.objects.link(u); sel.append(u)
        bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in sel]; bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, mb.name+'.fbx'), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False)
        info[mb.name] = mb.tris(); objs[mb.name] = sel
        print(f'KIT {mb.name:16s} tris={mb.tris():6d} ucx={len(mb.ucx)}')
    layout()
    json.dump(PL, open(JSON, 'w'), indent=1); print('PLACEMENTS', len(PL), 'SCENE TRIS', sum(info[p['asset']] for p in PL))
    ac = bpy.data.collections.new('Assembled'); sc.collection.children.link(ac)
    for i, p in enumerate(PL):
        o = bpy.data.objects.new(f"{p['asset']}__{i:03d}", objs[p['asset']][0].data); o.location = (p['x']/100, -p['y']/100, p['z']/100); o.rotation_euler[2] = math.radians(-p['yaw']); o.scale = [p['scale']]*3; ac.objects.link(o)
    x = 60                                                   # xep bo mo-dun ra ngoai canh lap
    for n, sel in objs.items():
        for o in sel: o.location = (x, 0, 0)
        x += 16
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
main()
