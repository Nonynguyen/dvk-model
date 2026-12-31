# -*- coding: utf-8 -*-
"""D14: hoa văn thêu tự vẽ cho long bào: rồng thân bện kiểu Bắc Âu (thế kỷ 11), dải dây tết, đĩa rồng. Trả bản đồ độ cao 0..1 (cv2, numpy).
ve(tên) -> ảnh float; chạy trực tiếp để xem: python d14_hoa_van.py <ra.jpg>"""
import sys, math, numpy as np, cv2
def cong(P, n=60):
    """Catmull-Rom qua các điểm"""
    P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
class Ve:
    def __init__(s, w, h, tl): s.H = np.zeros((h, w), np.float32); s.tl = tl; s.w, s.h = w, h; s.day = []
    def dai(s, P, r, dinh=True): P = cong(P); t = np.linspace(0, 1, len(P)); R = np.interp(t, np.linspace(0, 1, len(r)), r); s.day.append((P, R))
    def _to(s, P, R, xoa=0.):
        """vẽ một đoạn dải: mặt cắt vồng, có rãnh giữa; xoa: chừa khe tối hai bên"""
        q = (P*s.tl); r = R*s.tl; x0, y0 = np.maximum(np.floor(q.min(0)-r.max()*1.8-4), 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)+r.max()*1.8+4), [s.w, s.h]).astype(int)
        if x1 <= x0 or y1 <= y0: return
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); D = np.full(X.shape, 1e9, np.float32); K = np.zeros(X.shape, np.int32); so = len(q[::2])
        for i, ((x, y), rr) in enumerate(zip(q[::2], r[::2])): d = np.hypot(X-x, Y-y)/rr; m = d < D; D[m] = d[m]; K[m] = i
        if xoa: D[(K < 1) | (K > so-2)] = 1e9      # đoạn đè lên: không vẽ chỏm tròn ở hai đầu
        o = s.H[y0:y1, x0:x1]; k = np.clip(1-D**2, 0, 1)**.45; k = k*(1-.35*np.exp(-(D/.16)**2))
        if xoa: o[D < 1+xoa] = 0
        m = D < 1; o[m] = np.maximum(k[m], .15)
    def xong(s):
        for P, R in s.day: s._to(P, R)
        A = [(P*s.tl)[::3] for P, _ in s.day]; cat = []
        for a in range(len(A)):
            for b in range(a, len(A)):
                P, Q = A[a], A[b]; D = np.hypot(P[:, None, 0]-Q[None, :, 0], P[:, None, 1]-Q[None, :, 1]); r = 2.2
                if a == b: I, J = np.indices(D.shape); D[np.abs(I-J) < 26] = 1e9; D[J < I] = 1e9
                while D.min() < r*2: i, j = np.unravel_index(D.argmin(), D.shape); cat.append((a, i, b, j)); D[max(0, i-16):i+17, max(0, j-16):j+17] = 1e9
        moc = sorted([(a, i, k, 0) for k, (a, i, b, j) in enumerate(cat)]+[(b, j, k, 1) for k, (a, i, b, j) in enumerate(cat)]); tren = {}; lat = 0; cu = -1
        for a, i, k, ph in moc:
            if a != cu: lat, cu = 0, a
            if k in tren: lat = 1 if tren[k] != ph else 0
            else: tren[k] = ph if lat == 0 else 1-ph; 
            lat = 0 if tren[k] == ph and False else (1 if (tren[k] == ph) else 0)
        for k, (a, i, b, j) in enumerate(cat):
            c, m = (a, i) if tren[k] == 0 else (b, j); P, R = s.day[c]; e = max(6, int(R[min(len(R)-1, m*3)]*s.tl*2.2+.03*s.tl)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P*s.tl, axis=0).T))]; z = np.abs(L-L[min(len(L)-1, m*3)]) < e; s._to(P[z], R[z], .45)
        return s.H
    def giot(s, P, h=1., rong=0.):
        """mảng đặc (đầu, mắt), vồng nhẹ"""
        q = (np.array(cong(np.vstack([P, P[:1]]), 16))*s.tl).astype(np.int32); m = np.zeros(s.H.shape, np.uint8)
        if rong: cv2.fillPoly(m, [q], 1); m = cv2.dilate(m, np.ones((int(rong*s.tl)*2+1,)*2, np.uint8)); s.H[m > 0] = 0; m[:] = 0
        cv2.fillPoly(m, [q], 1); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); d = np.clip(d/max(1e-3, min(d.max(), .035*s.tl)), 0, 1)**.5; s.H[m > 0] = (d*h)[m > 0]
def rong(v, o=(0, 0), k=1., lat=False):
    """một con rồng trong khung 1 x 1, quay mặt sang phải (lat: trái)"""
    T = lambda P: np.array([(o[0]+((1-x) if lat else x)*k, o[1]+y*k) for x, y in P])
    v.dai(T([(.66, .25), (.56, .17), (.40, .16), (.24, .26), (.20, .44), (.34, .58), (.56, .62), (.76, .70), (.80, .84), (.66, .93), (.46, .90), (.32, .76), (.34, .58), (.50, .44), (.72, .42), (.90, .52), (.93, .72), (.86, .88)]), [.050*k, .046*k, .054*k, .058*k, .052*k, .040*k, .030*k, .022*k, .014*k])      # cổ, thân, đuôi bện
    v.dai(T([(.24, .30), (.10, .34), (.06, .50), (.14, .62), (.26, .66), (.44, .74), (.60, .80), (.72, .92), (.88, .95), (.96, .88), (.90, .80)]), [.012*k, .017*k, .018*k, .016*k, .012*k, .008*k])      # dây leo
    v.dai(T([(.40, .16), (.30, .06), (.14, .06), (.06, .16), (.13, .24), (.21, .18), (.16, .13)]), [.026*k, .022*k, .017*k, .012*k, .008*k])      # bờm
    v.dai(T([(.52, .60), (.60, .50), (.62, .34), (.76, .32), (.88, .38), (.97, .34)]), [.028*k, .024*k, .016*k, .015*k, .010*k])      # chân trước
    v.dai(T([(.88, .38), (.95, .43), (.99, .42)]), [.012*k, .007*k]); v.dai(T([(.88, .38), (.92, .30), (.98, .27)]), [.012*k, .007*k]); return T
def dau_rong(v, T, k):
    v.giot(T([(.60, .20), (.62, .11), (.72, .07), (.82, .10), (.93, .11), (.99, .16), (.97, .20), (.86, .195), (.80, .215), (.88, .25), (.93, .30), (.86, .31), (.76, .285), (.68, .30)]), 1., .004*k); v.giot(T([(.70, .155), (.735, .125), (.78, .145), (.74, .175)]), .02); v.giot(T([(.73, .150), (.742, .140), (.752, .150), (.742, .160)]), 1.); v.dai(T([(.64, .12), (.56, .05), (.60, -.0), (.68, .015)]), [.016*k, .011*k, .006*k])
def ve(ten, S=1024):
    if ten == 'rong':      # hai con đối mặt qua cây đời: ngực áo; tỉ lệ 2:1
        v = Ve(S*2, S, S); a = rong(v, (.0, .0), .97); b = rong(v, (1.03, .0), .97, True); v.dai([(1.0, .98), (1.0, .70), (1.0, .40), (1.0, .12)], [.020, .017, .013, .006]); [v.dai([(1.0, .40), (1+e*.05, .30), (1+e*.10, .36), (1+e*.06, .42)], [.012, .005]) for e in (-1, 1)]; v.xong(); H = v.H; v.day = []; dau_rong(v, a, .97); dau_rong(v, b, .97); [v._to(P, R, .3) for P, R in v.day]; return H
    if ten == 'gau':      # dải gấu áo: rồng nối đuôi, lặp theo chiều ngang, tỉ lệ 1:1
        v = Ve(S, S, S); a = rong(v, (.03, .02), .94); v.xong(); v.day = []; dau_rong(v, a, .94); [v._to(P, R, .3) for P, R in v.day]; return v.H
    if ten == 'tet':      # dải tết ba dây, lặp dọc x, tỉ lệ 2:1
        v = Ve(S, S//2, S//2); t = np.linspace(-.25, 2.25, 26); [v.dai(np.c_[t, .5+.34*np.sin(math.pi*(t*1.)*2+f*2*math.pi/3)], [.075, .075]) for f in range(3)]; return v.xong()
    if ten == 'dia':      # họa tiết rải: cành cuốn tròn
        v = Ve(S//2, S//2, S//2); c = .5
        for i in range(4): g = i*math.pi/2; R = lambda r, a: (c+r*math.cos(g+a), c+r*math.sin(g+a)); v.dai([R(.05, 0), R(.18, .10), R(.33, .25), R(.40, .60), R(.33, .95), R(.22, .92), R(.20, .62)], [.030, .028, .022, .012]); v.dai([R(.10, .8), R(.22, .78), R(.44, .785)], [.012, .022, .006])
        v.xong(); v.giot([(.5+.07*math.cos(a), .5+.07*math.sin(a)) for a in np.arange(8)*math.pi/4], 1., .012); return v.H
if __name__ == '__main__': A = [ve(n) for n in ('rong', 'gau', 'tet', 'dia')]; h = 512; o = np.hstack([cv2.resize(a, (a.shape[1]*h//a.shape[0], h), interpolation=cv2.INTER_AREA) for a in A]); cv2.imwrite(sys.argv[1], o*255)
