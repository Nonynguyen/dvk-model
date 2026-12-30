# -*- coding: utf-8 -*-
"""L07: bãi chiến trường dọc đường bến.
blender -b --factory-startup --python-exit-code 1 -t 6 -P l07_tran.py -- [mau] [dat]     (mặc định cả hai; cần l08_do.py chạy trước cho khiên, giáp, cụm tên)
mau: fbx/VillageProps/SM_Lang_Thuyen|Chong|RaoChan|Xe|CoTran.fbx, cùng tên, cùng cỡ và UCX với khối thô l02_khoi_tho.py.
dat: bo-tri/de-xuat/placements_lang_tran.json, đủ vật trong pipeline/lang/bai_tran.json. Không có xác người.
Kiếm, giáo dùng lại fbx/Weapons, cắm theo cách của a19_place.py (pitch, roll suy từ hướng nghiêng, lún đủ để lưỡi ăn đất)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l08_goc import *
from l08_do import banh, vong_day, _thung_go, mat_van
import collections
TR = np.array([[0, 0, 1], [-1, 0, 0], [0, 1, 0]], float)      # trục công thức l02 (x dọc, y lên, z trước) -> Blender
G, GC, GD = 'VanGo', 'GoChay', 'GoDam'
def moi(ten, k, hat, chay, reu=.5):
    h = Hinh(ten, hat, chay, reu); h.ucx = [P@TR.T for P, m, cham, thay in k.ds if cham]; return h
def thuyen():
    """thuyền đổ bộ 8 m, ván chồng mí; mạn phải thủng vì lửa, mũi còn nguyên"""
    h = moi('Thuyen', K2.thuyen(), 47, lambda p: .1+.85*max(0, 1-math.hypot((p[1]+1.2)/1.5, (p[0]-.9)/1.0))); r = h.r
    rong = lambda x: 1.32*(1-(abs(x)/4.02)**2.4)+.03; cao = lambda x: 1.08+.36*(abs(x)/4)**2.6; day = lambda x: -.27+.5*(abs(x)/4)**5
    def vo(x, t, sg, d=0): b, c, a = rong(x), cao(x), day(x); g = min(t, 1)*math.pi/2; d += max(0, t-1)*.2; return V3(x, a+(c-a)*(1-math.cos(g)**1.25), sg*(b*math.sin(g)**.62+d))
    n = 8; N = 18
    with h.o(mt=TR):
        for sg in (-1, 1):
            for i in range(n):
                t0, t1 = .1+.9*i/n, .1+.9*(i+1)/n+.018; hong = sg > 0 and i >= 3
                for a, b in ([(0, 18)] if not hong else [(0, 9-(i % 3)), (13+(i*2 % 3), 18)]):
                    V, L_ = [], []
                    for j in range(a, b+1):
                        x = -3.98+7.96*j/N; du = 0
                        if hong and j in (a, b) and 0 < j < N: du = h.mau(.14)
                        for t, d in ((t0, .034), (t1, .012), (t1, -.014), (t0, .008)): V.append(vo(x+du, t, sg, d)); L_.append((x+du, t*1.7, d))
                    k = b-a; F = [(j*4+e, j*4+(e+1) % 4, j*4+4+(e+1) % 4, j*4+4+e) for j in range(k) for e in range(4)]+[(3, 2, 1, 0), (k*4, k*4+1, k*4+2, k*4+3)]; F = F if sg < 0 else [f[::-1] for f in F]; h.them(V, F, GC if hong and i > 5 else G, loc=L_)
            for j in range(9):      # sườn
                x = -3.2+.8*j; gay = sg > 0 and j in (4, 5); P = [vo(x, t, sg, -.05) for t in np.linspace(.12, .62 if gay else 1.0, 6)]; [h.go(p, q, .06, .055, GC if gay else GD, up=(1, 0, 0), n=1) for p, q in zip(P, P[1:])]
            for a, b in (((-3.95, .3), (1.5, 3.95)) if sg > 0 else ((-3.95, 3.95),)): X = np.linspace(a, b, 9); [h.go(vo(p, 1, sg, .0)+V3(0, .02, 0), vo(q, 1, sg, .0)+V3(0, .02, 0), .09, .05, GD, up=(0, 1, 0), n=1) for p, q in zip(X, X[1:])]
        h.go((-3.4, -.27, 0), (3.4, -.27, 0), .12, .1, GD, up=(0, 1, 0), n=4)
        for sg in (-1, 1): P = [(sg*3.3, -.27, 0), (sg*3.75, -.05, 0), (sg*3.97, .5, 0), (sg*4.0, 1.1, 0), (sg*3.96, 1.43, 0)]; h.ong(P, [.07, .075, .075, .065, .05], 8, GD)
        for x, g in ((-2.3, 0), (-.7, 0), (.9, 1), (2.4, 0)): b = rong(x)*.93; h.go((x, .68, -b), (x, .68, b if not g else .15), .24, .045, GC if g else G, up=(0, 1, 0), gay=(0, .15 if g else 0), n=2)
        for i in range(4): h.go((-2.9, -.08, -.42+.28*i), (2.9+h.mau(.2), -.08, -.42+.28*i), .24, .03, G, up=(0, 1, 0), n=4, gay=(0, .1 if i == 2 else 0))
        for p, q in (((-2.6, .74, -.5), (1.5, .8, -.75)), ((-1.8, .0, .35), (1.9, .06, .1))): h.ong([p, q], .026, 7, G); d = chuan(V3(*q)-V3(*p)); h.go(V3(*q), V3(*q)+d*.6, .16, .025, G, up=(0, 1, 0), thon=(.5, 1))
        [h.go((-2.6+.9*i, vo(-2.6+.9*i, 1, -1)[1]+.04, -rong(-2.6+.9*i)-.02), (-2.6+.9*i, vo(-2.6+.9*i, 1, -1)[1]+.13, -rong(-2.6+.9*i)-.02), .035, .035, GD, up=(1, 0, 0)) for i in range(6)]
    return h
def nhon(h, p, q, r, m=GD, sun=0):
    """cọc tròn đẽo nhọn, đỉnh cháy sém"""
    p, q = V3(*p), V3(*q); d = q-p; L_ = np.linalg.norm(d); s = .22/L_; h.ong([p, p+d*.5+V3(h.mau(.015), 0, h.mau(.015)), q-d*s, q-d*s*.4, q], [r, r*.95, r*.88, r*.5, .006], 9, m, chay=[c for c in (0, 0, .1+sun, .45+sun, .6+sun) for _ in range(9)])
def chong():
    h = moi('Chong', K2.chong(), 49, .1, .6)
    with h.o(mt=TR):
        for i in range(5):
            a, b = (-1+.5*i, -.3, -.7), (-1+.5*i+.1+h.mau(.05), 1.7+h.mau(.08), .8)
            if i == 3: b = tuple(V3(*a)+(V3(*b)-V3(*a))*.62); h.go(a, b, .12, .12, GC, up=(1, 0, 0), gay=(0, .16), n=3)
            else: nhon(h, a, b, .066)
        h.ong([(-1.2, .84, .02), (0, .8, .06), (1.3, .83, .02)], [.055, .06, .05], 9, GD); [vong_day_ngang(h, -.97+.5*i+.05, .83, .04) for i in range(5)]
        [nhon(h, (x, -.25, 1.0), (x-.05, .95, .02), .05) for x in (-.75, .8)]
        [h.da_manh((x, .03, -.72+h.mau(.1)), (.22, .18, .2)) for x in (-1.0, -.45, .1, .55, 1.05)]
    return h
def vong_day_ngang(h, x, y, z):
    for k in range(3): h.ong([(x-.03+.03*k+.012*math.sin(a), y+.09*math.cos(a), z+.085*math.sin(a)) for a in np.linspace(0, TAU, 9)], .011, 5, '@day', nap=False)
def rao():
    """rào dựng vội: bàn lật, thùng, bao cát, cọc xiên"""
    h = moi('RaoChan', K2.rao(), 51, lambda p: .12+.5*max(0, float(nh(p, 1.3, 2))), .55); r = h.r
    with h.o(mt=TR):
        with h.o(-.72, .42, .12, 12, 0, 0): [h.go((-.75, -.4+.2*i, 0), (.75, -.4+.2*i, 0), .19, .045, GC if i == 4 else G, up=(0, 0, 1), n=2, gay=(0, .12 if i == 4 else 0)) for i in range(5)]; [h.go((x, -.42, -.05), (x, .42, -.05), .08, .05, GD, up=(0, 0, 1)) for x in (-.5, .5)]; [h.go((x, y, -.06), (x, y, -.6), .07, .07, G, up=(1, 0, 0)) for x in (-.55, .55) for y in (-.3,)]
        with h.o(.55, 0, .0, mt=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)): h.thung(.27, .82, bo=(5,), m=G)
        for x, y, z, a in ((1.12, .13, .02, 5), (1.2, .13, -.25, -8), (1.12, .36, -.08, 4)): h.cuc((x, y, z), (.36, .14, .2), 12, 7, '@bao_bo', .1, f=lambda p: p*(1, 1-.2*abs(p[0]), 1))
        [nhon(h, (x, -.2, -.45), (x+h.mau(.3), 1.25+h.mau(.12), .5), .045) for x in (-1.35, -.2, .28, 1.38)]
        h.go((-1.0, 1.02, .12), (1.6, .98, .3), .16, .035, G, up=(0, 0, 1), gay=(.1, .14), n=4); h.go((-1.5, .55, .28), (.35, .85, .32), .14, .03, GC, up=(0, 0, 1), gay=(.12, .12), n=4); h.go((-.1, .3, .33), (1.45, .62, .34), .15, .03, G, up=(0, 0, 1), gay=(.05, .1), n=3)
        [h.da_manh((r.uniform(-1.4, 1.4), .02, r.uniform(-.4, .45)), (.2, .16, .18)) for _ in range(9)]
    return h
def xe():
    """xe chở cháy: một bánh vỡ nên sàn sệ xuống"""
    h = moi('Xe', K2.xe(), 53, lambda p: .3+.6*float(np.clip(.5-p[1]*.7, 0, 1)), .5)
    with h.o(mt=TR):
        with h.o(0, .75, 0, 0, 0, math.degrees(.18)):
            [h.go((-1.3+(h.mau(.03)), .07, -.6+.2*i), (1.3-(.35*h.r.random() if i > 3 else 0), .07, -.6+.2*i), .19, .04, GC if i > 3 else G, up=(0, 1, 0), n=4, gay=(0, .14 if i > 3 else 0)) for i in range(7)]; [h.go((-1.3, -.02, z), (1.3, -.02, z), .09, .11, GD, up=(0, 1, 0), n=2) for z in (-.55, .55)]; [h.go((x, -.02, -.65), (x, -.02, .65), .08, .08, GD, up=(0, 1, 0)) for x in (-1.0, -.45, .5, 1.1)]
            for x in (-1.2, -.6, 0, .6, 1.2): h.go((x, .05, -.68), (x, .5, -.74), .05, .05, GD, up=(1, 0, 0))
            for y in (.2, .38): h.go((-1.28, y, -.72), (1.26, y, -.72), .13, .025, G, up=(0, 0, 1), n=3)
            for x in (-1.2, -.6): h.go((x, .05, .68), (x, .4 if x < -1 else .28, .74), .05, .05, GC, up=(1, 0, 0), gay=(0, .06))
            h.go((-1.28, .2, .72), (-.1, .2, .72), .13, .025, GC, up=(0, 0, 1), gay=(0, .16), n=3)
        for z in (-.85, .85):
            with h.o(-.5, .58, z): banh(h, .55, GC if z > 0 else G, bo=(3, 4) if z > 0 else ())
        h.ong([(-.5, .58, -.9), (-.5, .58, .9)], .035, 8, 'Sat'); [h.go((1.15, .85, z), (1.32, .0, z), .07, .07, GD, up=(1, 0, 0)) for z in (-.5, .5)]
        [h.da_manh((h.mau(.8), .02, h.mau(.5)), (.2, .12, .18), GC) for _ in range(9)]; h.cuc((-.75, .82, -.2), (.3, .13, .26), 12, 6, '@bao_bo', .15, chay=[.35]*84)
    return h
def cotran():
    """cờ trận 2,9 m nghiêng, vải rách bay theo +x"""
    h = moi('CoTran', K2.co(), 55, .12, .35)
    with h.o(mt=TR):
        a = .12; g = lambda s: V3(-math.sin(a)*(s-1.45), 1.3+math.cos(a)*(s-1.45), 0); h.ong([g(-.25), g(1.2), g(2.75)], [.034, .031, .026], 9, GD); h.ong([g(2.72), g(2.8), g(2.9)], [.036, .03, .004], 8, 'Sat'); goc = g(2.62)
        h.vai(lambda u, v: goc+V3((1.15-.25*v)*u, -.82*v-.24*u*u-.05*math.sin(u*7), .09*math.sin(u*7+v*2)*u**.7), 18, 12, '@vai_do', .008, thung=lambda u, v: u > .74+.2*math.sin(v*17)*math.cos(v*7) or math.hypot((u-.45)*1.2, v-.6) < .09 or (v > .86 and u > .3 and math.sin(u*31) > -.2)); [h.ong([g(2.62-.27*i)+V3(.03*math.cos(t), .0, .03*math.sin(t)+0) for t in np.linspace(0, TAU, 7)], .008, 4, '@day', nap=False) for i in range(4)]
        [h.da_manh((.17*math.cos(t), .02, .17*math.sin(t)), (.18, .13, .16)) for t in (.3, 1.6, 2.9, 4.3, 5.4)]
    return h
def dung():
    kq, loi = {}, []
    for f, k in ((thuyen, K2.thuyen), (chong, K2.chong), (rao, K2.rao), (xe, K2.xe), (cotran, K2.co)):
        h = f(); q = xuat(h, tien='SM_Lang_'); T = np.vstack([P@TR.T*[1, -1, 1] for P, m, c, t in k().ds]); B = np.array(q['bao']); kq['T_'+h.ten] = q; print('%-8s %5d tg ucx %d cao %.2f | thô %s..%s | chi tiết %s..%s' % (h.ten, q['tam_giac'], q['ucx'], q['cao'], T.min(0).round(2).tolist(), T.max(0).round(2).tolist(), B.min(0).round(2).tolist(), B.max(0).round(2).tolist()))
        if q['tam_giac'] > 8000: loi.append((h.ten, q['tam_giac']))
        if q['ucx'] != sum(c for _, _, c, _ in k().ds): loi.append((h.ten, 'ucx'))
    os.makedirs(BC7, exist_ok=True); json.dump(kq, open(BC7+'mau_tran.json', 'w', encoding='utf-8'), ensure_ascii=False); print('VUOT', loi)
KIEM = dict(SM_FieldSword_A=22, SM_FieldSword_B=16, SM_FieldSpear_A=20, SM_FieldSpear_B=20)      # phần lưới dưới gốc, cm (BURY của a19_place.py)
def dat():
    B = Bay(); B.noi('tran'); r = random.Random(1914); Q = doc(DVK+'/pipeline/lang/bai_tran.json'); dem = collections.Counter(); T5 = dict(thuyen='T_Thuyen', chong='T_Chong', rao='T_RaoChan', xe='T_Xe', co='T_CoTran'); doi = []; cu = [p for p in VL if p['group'] == 'tran']; D = tuyen_long()[1][1]
    for q in Q:
        t, x, y = q[0], q[1], q[2]; dem[t] += 1; n = dem[t]; yaw = GX+q[3]
        if t in T5:      # giữ đúng vị trí và hướng của khối thô, chỉ ngả theo dốc khi là thuyền, xe, rào
            yaw += 180 if t in ('chong', 'rao') else 0; z = dat_z(x, y); M = ue_mt(0, yaw, 0) if t in ('co', 'chong') else ue_theo(dat_n(x, y, 1.2), yaw)
            if t == 'thuyen': M = M@ue_mt(9 if n % 2 else -8, 0, 0); z += .12 
            if t == 'xe': H = bao('SM_Lang_Xe')@M.T; z = max(dat_z(x+h[0], y+h[1])-h[2] for h in H if h[2] < H[:, 2].min()+.1)-.05
            m = mau()[T5[t]]; g = ue_goc(M); B.ds.append(dict(asset=m['ten'], x=round(x*100, 1), y=round(y*100, 1), z=round(z*100, 1), yaw=g[1], pitch=g[0], roll=g[2], scale=1.0, group='tran', collide=t != 'co', tua='dat')); continue
        if t in ('kiem', 'giao'):
            a = ('SM_FieldSword_A', 'SM_FieldSword_A', 'SM_FieldSword_B')[n % 3] if t == 'kiem' else ('SM_FieldSpear_A', 'SM_FieldSpear_B')[n % 2]; th = math.radians(r.uniform(7, 24) if t == 'kiem' else r.uniform(5, 14)); s = r.uniform(1.1, 1.25) if t == 'kiem' else r.uniform(.94, 1.0)
            ph = math.radians(yaw); yw = 90+r.uniform(-16, 16) if a == 'SM_FieldSpear_A' else math.degrees(ph)+r.uniform(-35, 35) if a == 'SM_FieldSpear_B' else yaw+r.uniform(0, 180)      # vải giáo bay về đông như a19
            k = ph-math.radians(yw); ux, uy, uz = math.sin(th)*math.cos(k), math.sin(th)*math.sin(k), math.cos(th); lun = KIEM[a]*s*math.cos(th)-max(0, KIEM[a]*s*math.cos(th)-13)*r.uniform(0, .6)
            z = dat_z(x, y)*100+KIEM[a]*s*math.cos(th)-lun; B.ds.append(dict(asset=a, x=round(x*100, 1), y=round(y*100, 1), z=round(z, 1), yaw=round((yw+180) % 360-180, 2), pitch=round(math.degrees(math.atan2(-ux, uz)), 2), roll=round(math.degrees(math.asin(uy)), 2), scale=round(s, 3), group='tran', collide=False, tua='dat', lun_cm=round(lun, 1))); continue
        ten = {'khien': 'KhienVo' if n % 3 == 0 else 'Khien', 'giap': 'Giap', 'ten': 'CumTen'}[t]
        if t == 'ten': B.g(ten, x, y, yaw, chon=True)
        elif t == 'khien' and n % 4 == 1:      # khiên cắm nghiêng, mép ăn đất
            th = r.uniform(58, 74); M = ue_mt(0, yaw, 0)@ue_mt(th, 0, 0); H = bao('SM_LangDo_'+ten)@M.T; B._ghi(ten, V3(x, y, dat_z(x, y)-H[:, 2].min()-.16), M, 'cam')
        else: B.g(ten, x, y, yaw, lun=.05, roll=180 if t == 'khien' and n % 5 == 3 else 0)
    # lòng đường 4 m phải trống: vật lấn thì đẩy vuông góc ra mép
    for i, p in [(i, p) for _ in range(4) for i, p in enumerate(B.ds)]:
        W = day_bao(the_gioi(p)) if bao(p['asset']) is not None else V3(p['x'], p['y'], p['z'])[None]/100; k = min(range(len(D)-1), key=lambda k: cach_doan(W, D[k], D[k+1])[0].min()); c = cach_doan(W, D[k], D[k+1])[0].min(); ngua = 1.0 if 'Field' in p['asset'] else 0
        if c < 2.05+ngua*.35:
            d = chuan(D[k+1]-D[k]); v = V3(d[1], -d[0], 0)[:2]; s = 1 if (V3(p['x'], p['y'], 0)[:2]/100-D[k])@v > 0 else -1; e = 2.1+ngua*.35-c; nx, ny = p['x']/100+s*v[0]*e, p['y']/100+s*v[1]*e; p['z'] = round(p['z']+(dat_z(nx, ny)-dat_z(p['x']/100, p['y']/100))*100, 1); p['x'], p['y'] = round(nx*100, 1), round(ny*100, 1); doi.append((p['asset'], round(float(e), 2)))
    json.dump(B.ds, open(DX+'placements_lang_tran.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('TRAN', len(B.ds), dict(dem), 'đẩy khỏi lòng đường', doi); print('thay', len(cu), 'vật nhóm tran đang có trong placements_lang.json')
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    if not A or 'mau' in A: dung()
    if not A or 'dat' in A: dat()
