# -*- coding: utf-8 -*-
"""L08: các mẫu đồ trung cổ của làng.
blender -b --factory-startup --python-exit-code 1 -t 6 -P l08_do.py -- [tên mẫu ...]
Ghi fbx/VillageProps/SM_LangDo_<Tên>.fbx và kit/reports/LANG/L08/mau_do.json (tam giác, UCX, bao lồi hệ UE để đặt và kiểm).
Mặt trước quay về +X, chiều dài theo Y, gốc ở mặt sàn (đồ treo: gốc ở chỗ treo)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l08_lib import *
MAU, LON, MAT = {}, set(), {}
def mau(lon=0, mat=None):
    def g(f): MAU[f.__name__] = f; lon and LON.add(f.__name__); mat and MAT.__setitem__(f.__name__, mat); return f
    return g
G, GC = 'VanGo', 'GoChay'
def H(f, hat, chay=.08, reu=.35): return Hinh(f, hat, chay, reu)
# ---- mảnh dùng lại
def mat_van(h, dx, dy, z, n, day=.04, m=G, gay=None):
    """mặt ván n tấm, dài theo Y"""
    for i in range(n):
        w = dx/n; x = -dx/2+w*(i+.5); g = gay[i] if gay else (0, 0); h.go((x, -dy/2+h.mau(.012), z-day/2+h.mau(.002)), (x, dy/2+h.mau(.012), z-day/2), w-.006, day, m, gay=g)
def chan(h, P, z0, z1, r=.07, m=G, cheo=0):
    for x, y in P: h.go((x*(1+cheo), y*(1+cheo*.5), z0), (x, y, z1), r, r, m, up=(1, 0, 0))
def vong_day(h, c, r, rd=.012, n=20, m='@day', rx=0, ry=0):
    with h.o(*c, rx, ry): h.ong([(r*math.cos(TAU*i/n), r*math.sin(TAU*i/n), 0) for i in range(n+1)], rd, 6, m, nap=False)
def xich(h, p, q, n, r=.022):
    p, q = np.array(p, float), np.array(q, float); d = q-p
    for i in range(n):
        c = p+d*(i+.5)/n; a = chuan(d); b = chuan(np.cross(a, V3(.2, 1, .1) if i % 2 else V3(1, .1, .2))); l = np.linalg.norm(d)/n*.62; h.ong([c+a*l*math.cos(TAU*k/8)+b*r*.7*math.sin(TAU*k/8) for k in range(9)], r*.22, 4, 'Sat', nap=False)
def binh(h, prof, m, n=18, day=.012):
    """gốm thành dày: prof mặt ngoài từ đáy lên miệng"""
    t = [(max(r-day, .001), max(z, prof[0][1]+day)) for r, z in prof[::-1]]; h.xoe([(0, prof[0][1])]+prof+t+[(0, prof[0][1]+day)], n, m, meo=.015)

# ================= bàn ghế
@mau(1, .78)
def Ban():
    h = H('Ban', 1); mat_van(h, .8, 2.2, .78, 4)
    for y in (-.8, .8):
        h.go((-.34, y, .71), (.34, y, .71), .08, .06); [h.go((x*1.15, y, 0), (x*.75, y, .7), .08, .07, up=(1, 0, 0)) for x in (-.3, .3)]; h.go((-.27, y, .2), (.27, y, .2), .06, .05)
    h.go((0, -.85, .2), (0, .85, .2), .09, .045); h.va(-.4, .4, -1.1, 1.1, 0, .78); return h
@mau(1)
def BanVo():
    h = H('BanVo', 2, chay=lambda p: .15+.75*max(0, 1-abs(p[1])/.9))
    for sg in (-1, 1):
        with h.o(0, sg*1.12, 0, rx=sg*21):
            for i in range(4): h.go((-.3+.2*i, sg*.95, .74), (-.3+.2*i, -sg*(.85+h.mau(.12)), .74), .194, .042, GC if i in (1, 2) else G, gay=(0, .16), n=4)
            h.go((-.34, sg*.72, .69), (.34, sg*.72, .69), .08, .06); [h.go((x*1.15, sg*.72, .05), (x*.75, sg*.72, .69), .08, .07, up=(1, 0, 0)) for x in (-.3, .3)]
    h.go((-.2, -.3, .03), (.15, .45, .05), .1, .035, GC, gay=(.08, .1)); h.go((.3, .1, .03), (.42, -.4, .03), .07, .03, GC, gay=(.05, .1))
    for sg in (-1, 1): h.va8([(x, sg*y, z) for x in (-.4, .4) for y, z in ((.2, 0), (.25, .32), (2.05, 0), (2.05, 1.0))])
    return h
@mau(1, .76)
def BanTron():
    h = H('BanTron', 3); R = .56
    for i in range(6):
        y0, y1 = -R+R*2*i/6+.003, -R+R*2*(i+1)/6-.003; P = [(math.sqrt(max(0, R*R-y*y)), y) for y in np.linspace(y0, y1, 5)]; P += [(-x, y) for x, y in P[::-1]]; e = len(P); L = [(x, y, z) for z in (.72, .76) for x, y in P]; h.them(L, [tuple(range(e-1, -1, -1)), tuple(range(e, 2*e))]+[(j, (j+1) % e, e+(j+1) % e, e+j) for j in range(e)], G, loc=L)
    h.xoe([(.07, .06), (.09, .12), (.055, .2), (.05, .45), (.08, .62), (.1, .72)], 12, 'GoDam')
    for a in range(3): c, s = math.cos(a*TAU/3), math.sin(a*TAU/3); h.go((c*.4, s*.4, .035), (c*.03, s*.03, .16), .07, .07, 'GoDam'); h.go((c*.4, s*.4, .69), (-c*.4, -s*.4, .69), .06, .05)
    h.va_tron(.54, .1, .66); h.va_tron(.2, .66); return h
@mau(1, .46)
def GheDai():
    h = H('GheDai', 4); [h.go((x, -.9, .435), (x, .9, .435), .15, .045, n=3) for x in (-.079, .079)]
    for y in (-.68, .68): h.go((0, y, .39), (0, y, .06), .27, .045, up=(0, 1, 0)); [h.go((x, y, 0), (x, y, .1), .07, .05, up=(0, 1, 0)) for x in (-.11, .11)]
    h.go((0, -.7, .22), (0, .7, .22), .035, .08); h.va(-.155, .155, -.9, .9, 0, .457); return h
@mau(0, .45)
def GheDau():
    h = H('GheDau', 5); h.xoe([(.15, .405), (.165, .415), (.165, .44), (.155, .45)], 14, G, nap=True)
    for a in range(3): c, s = math.cos(a*TAU/3+.5), math.sin(a*TAU/3+.5); h.ong([(c*.19, s*.19, 0), (c*.09, s*.09, .41)], [.017, .022], 7, G)
    return h
@mau(1, .46)
def GheLungCao():
    h = H('GheLungCao', 6, .15); [h.go((-.2, y, 0), (-.27, y, 1.28), .055, .055, 'GoDam', up=(1, 0, 0), n=3) for y in (-.22, .22)]; [h.go((.2, y, 0), (.2, y, .68), .055, .055, 'GoDam', up=(1, 0, 0)) for y in (-.22, .22)]
    mat_van(h, .44, .5, .46, 3); [h.go((-.24, y, .68), (.23, y, .69), .06, .035, 'GoDam') for y in (-.22, .22)]; [h.go((-.225, -.15+.1*i, .52), (-.255, -.15+.1*i, 1.18), .08, .018, G, up=(1, 0, 0)) for i in range(4)]
    h.go((-.27, -.27, 1.24), (-.27, .27, 1.24), .05, .12, 'GoDam', cong=.03, n=4); [h.go(*q, .035, .04) for q in (((-.2, -.22, .16), (.2, -.22, .16)), ((-.2, .22, .16), (.2, .22, .16)), ((.2, -.22, .2), (.2, .22, .2)))]
    h.vai(lambda u, v: (-.17+.36*u, -.2+.4*v, .485+.02*math.sin(math.pi*u)*math.sin(math.pi*v)), 5, 5, '@vai_do', .012); h.va(-.24, .24, -.25, .25, 0, .46); h.va(-.3, -.2, -.25, .25, .46, 1.3); return h
@mau(1, .45)
def GheNguyen():
    h = H('GheNguyen', 7)
    for y in (-.88, .88): h.hop((-.16, y, .47), (.05, .05, .94), G); h.hop((.0, y, .2), (.36, .045, .4), G, tho=2); h.go((-.16, y, .92), (.0, y, .84), .06, .05)
    [h.go((x, -.93, .43), (x, .93, .43), .17, .04, n=3) for x in (-.05, .125)]; [h.go((-.15-.012*i, -.92, .58+.17*i), (-.15-.012*i, .92, .58+.17*i), .15, .025, up=(1, 0, 0), n=3) for i in range(2)]; h.go((-.18, -.95, .95), (-.18, .95, .95), .08, .045, n=3); h.go((-.05, -.86, .12), (-.05, .86, .12), .06, .05)
    h.va(-.14, .21, -.93, .93, 0, .45); h.va(-.22, -.12, -.93, .93, 0, .97); return h
@mau(1, 1.08)
def Quay():
    h = H('Quay', 8, .15); mat_van(h, .66, 3., 1.08, 3, .05); n = 15
    for i in range(n): y = -1.42+2.84*(i+.5)/n; h.go((.25, y, .03), (.25, y, 1.02), .182, .028, GC if i in (10, 11, 12) else G, up=(1, 0, 0), gay=(0, .14) if i == 11 else (0, 0))
    for z in (.1, .96): h.go((.285, -1.45, z), (.285, 1.45, z), .04, .1, 'GoDam', up=(0, 0, 1))
    for y in (-1.44, 0, 1.44): h.hop((-.2, y, .51), (.07, .07, 1.02), 'GoDam'); h.hop((.22, y, .51), (.07, .07, 1.02), 'GoDam')
    for y in (-1.44, 1.44): [h.go((x, y, .02), (x, y, 1.02), .15, .025, up=(0, 1, 0)) for x in (-.12, .03, .16)]
    h.go((-.05, -1.42, .45), (-.05, 1.42, .45), .4, .03, n=3); h.va(-.33, .33, -1.5, 1.5, 0, 1.08); return h
# ================= thùng, hòm, bao
@mau(1, .9)
def ThungRuou(): h = H('ThungRuou', 9); h.thung(.29, .9); h.ong([(.345, 0, .45), (.375, 0, .45)], .022, 8, 'GoDam'); h.va_tron(.345, .9); return h
@mau(1)
def ThungRuouVo():
    h = H('ThungRuouVo', 10, .45); h.thung(.29, .9, dai=(.06, .26), nap=(1, 0), bo=(3, 4), gay={2: .55, 5: .35, 9: .7}, ho=.16, m=GC); r = h.r
    for i in range(5): a = r.uniform(-.2, 1.9); d = .45+.13*i; h.go((d*math.cos(a), d*math.sin(a), .02), (d*math.cos(a)+r.uniform(-.4, .4), d*math.sin(a)+r.uniform(.2, .5), .03), .08, .02, GC, cong=.035, n=4, gay=(0, .1))
    for x, y, a in ((.55, .25, 6), (-.1, .62, 9)):
        with h.o(x, y, .035, a, 4): h.xoe([(.3, -.02), (.305, -.02), (.31, .02), (.305, .02), (.3, -.02)], 24, 'Sat', nhip=lambda a, t: 1+.12*math.sin(2*a))
    h.va_tron(.33, .6); return h
def _thung_go(h, x, y, z, m=G, bo=()):
    for i, k in enumerate(np.linspace(-1, 1, 4)):
        for sg in (-1, 1):
            if (i, sg) not in bo: h.go((sg*(x/2-.012), -y/2, z*(.5+.36*k)), (sg*(x/2-.012), y/2, z*(.5+.36*k)), z/4-.012, .022, m, up=(1, 0, 0))
            if (i, sg, 1) not in bo: h.go((-x/2+.025, sg*(y/2-.012), z*(.5+.36*k)), (x/2-.025, sg*(y/2-.012), z*(.5+.36*k)), z/4-.012, .022, m, up=(0, 1, 0))
    for a in (-1, 1):
        for b in (-1, 1): h.hop((a*(x/2-.045), b*(y/2-.045), z/2), (.04, .04, z), 'GoDam')
    for i in range(4): h.go((-x/2+x*(i+.5)/4, -y/2+.03, .02), (-x/2+x*(i+.5)/4, y/2-.03, .02), x/4-.008, .02, m)
@mau(1, .57)
def ThungGo():
    h = H('ThungGo', 11); _thung_go(h, .62, .8, .55); [h.go((-.31+.62*(i+.5)/4, -.41, .56), (-.31+.62*(i+.5)/4, .41, .56), .148, .022) for i in range(4)]; [h.go((-.3, y, .58), (.3, y, .58), .05, .02) for y in (-.28, .28)]; h.va(-.31, .31, -.41, .41, 0, .57); return h
@mau(1)
def ThungGoVo():
    h = H('ThungGoVo', 12, .5); _thung_go(h, .62, .8, .55, GC, {(3, 1), (2, 1), (3, -1, 1), (1, 1, 1), (3, 1, 1)}); r = h.r
    for i in range(4): x, y = .45+.12*i, r.uniform(-.5, .3); h.go((x, y, .02), (x+r.uniform(-.25, .25), y+.5, .035), .11, .02, GC, gay=(0, .12))
    [h.da_manh((r.uniform(-.2, .2), r.uniform(-.3, .3), .07), (.12, .1, .09), GC) for _ in range(6)]; h.va(-.31, .31, -.4, .4, 0, .4); return h
@mau()
def SotTao():
    h = H('SotTao', 13); r = h.r
    for i in range(3): [h.go((sg*.2, -.28, .05+.085*i), (sg*.215, .28, .05+.085*i), .07, .014, up=(1, 0, 0), n=1) for sg in (-1, 1)]; [h.go((-.2, sg*.27, .05+.085*i), (.2, sg*.27, .05+.085*i), .07, .014, up=(0, 1, 0), n=1) for sg in (-1, 1)]
    h.hop((0, 0, .015), (.4, .54, .02)); [h.hop((a*.18, b*.25, .13), (.03, .03, .26)) for a in (-1, 1) for b in (-1, 1)]; h.hop((0, 0, .13), (.37, .5, .02), '@tao')
    for i in range(19): h.cuc((r.uniform(-.15, .15), r.uniform(-.22, .22), .165+r.uniform(0, .035)), (.036, .036, .031), 7, 4, '@tao', .12)
    for x, y in ((.3, .1), (.36, -.12), (.27, -.25)): h.cuc((x, y, .03), (.036, .036, .031), 7, 4, '@tao', .12)
    return h
def _bao(h, x, y, z, R, rz=0, dung=1):
    with h.o(x, y, z, 0, 0, rz):
        if dung: h.cuc((0, 0, R[2]*.86), R, 14, 9, '@bao_bo', .09, day=-.86, f=lambda p: p*(1-.55*max(0, p[2]-.55)/.45, 1-.55*max(0, p[2]-.55)/.45, 1)); h.xoe([(R[0]*.2, R[2]*1.72), (R[0]*.13, R[2]*1.8), (R[0]*.27, R[2]*1.98), (R[0]*.1, R[2]*1.95)], 10, '@bao_bo', meo=.2); vong_day(h, (0, 0, R[2]*1.8), R[0]*.15, .009, 10)
        else: h.cuc((0, 0, R[2]*.8), R, 14, 8, '@bao_bo', .1, day=-.8); [h.cuc((a*R[0]*.93, b*R[1]*.72, R[2]*.7), (R[0]*.16, R[1]*.2, R[2]*.22), 6, 4, '@bao_bo', .1) for a in (-1, 1) for b in (-1, 1)]
@mau()
def BaoTai(): h = H('BaoTai', 14); _bao(h, 0, 0, 0, (.27, .24, .36)); return h
@mau(1)
def DongBao():
    h = H('DongBao', 15); _bao(h, 0, -.42, 0, (.28, .4, .15), 4, 0); _bao(h, 0, .42, 0, (.28, .4, .15), -5, 0); _bao(h, .03, -.05, .235, (.28, .4, .14), 8, 0); _bao(h, .45, .35, 0, (.24, .22, .32), 40); h.va(-.27, .27, -.8, .8, 0, .27); h.va(-.25, .3, -.42, .33, .27, .48); return h
@mau()
def BaoRach():
    h = H('BaoRach', 16); h.cuc((0, 0, .13), (.27, .4, .16), 14, 8, '@bao_bo', .16, day=-.8, f=lambda p: p*(1, 1, 1-.35*max(0, p[1]))); h.cuc((.08, .5, .0), (.34, .4, .1), 14, 6, '@hat', .16, day=0)
    r = h.r; [h.cuc((.08+r.uniform(-.45, .45), .55+r.uniform(-.45, .45), .008), (.03, .04, .012), 5, 3, '@hat', .1) for _ in range(8)]; h.vai(lambda u, v: (-.18+.36*u, .28+.2*v, .2-.14*v+.03*math.sin(u*9)), 5, 3, '@bao_bo', .006); return h
@mau(1)
def KienVai():
    h = H('KienVai', 17, chay=lambda p: .1+.8*max(0, p[1]+.1)); r = h.r
    for i, (x, z, m) in enumerate(((-.2, .13, '@vai_xanh'), (.08, .13, '@vai_tho'), (.34, .12, '@vai_do'), (-.07, .36, '@vai_do'), (.2, .35, '@vai_tho'))):
        R, d = .125, .5+r.uniform(-.06, .06)
        with h.o(x, 0, z, 90, 0, 0): h.xoe([(0, -d), (R*.35, -d-.012), (R*.7, -d+.008), (R, -d), (R*1.02, -d*.3), (R*.98, d*.3), (R, d), (R*.7, d-.008), (R*.35, d+.012), (0, d)], 14, m, meo=.03)
    for y in (-.28, .28): h.ong([(-.34, y, .1), (-.24, y, .29), (-.06, y, .495), (.2, y, .487), (.4, y, .25), (.475, y, .1)], .012, 6, '@day')
    h.vai(lambda u, v: (.44+.32*u, -.38+.6*v, .02+.12*(1-u)**3+.012*math.sin(v*14+u*5)), 6, 8, '@vai_do', .008); h.va(-.32, .46, -.52, .52, 0, .46); return h
@mau(1, .52)
def RuongSat():
    h = H('RuongSat', 18, .12); _thung_go(h, .5, .86, .4, 'GoDam')
    for y in (-.3, 0, .3): h.hop((.256, y, .2), (.012, .055, .4), 'Sat', .003); h.hop((-.256, y, .2), (.012, .055, .4), 'Sat', .003)
    for z in (.03, .385): [h.hop((sg*.257, 0, z), (.012, .87, .045), 'Sat', .003) for sg in (-1, 1)]; [h.hop((0, sg*.437, z), (.51, .012, .045), 'Sat', .003) for sg in (-1, 1)]
    with h.o(-.25, 0, .41, 0, -112, 0):      # nắp bị cạy, bật ra sau
        k = 7
        for i in range(k): a0, a1 = math.pi*i/k, math.pi*(i+1)/k; P = [(.25+.25*math.cos(a), .16*math.sin(a)) for a in (a0, a1)]; c = ((P[0][0]+P[1][0])/2, (P[0][1]+P[1][1])/2); n = V3(P[1][1]-P[0][1], 0, -(P[1][0]-P[0][0])); h.go((c[0], -.43, c[1]), (c[0], .43, c[1]), math.dist(*P)+.004, .02, 'GoDam', up=n, n=1)
        for y in (-.3, .3): h.vai(lambda u, v: (.25+.265*math.cos(math.pi*u), y-.027+.054*v, .175*math.sin(math.pi*u)), 8, 1, 'Sat', .008)
        h.hop((.5, .02, .02), (.02, .09, .12), 'Sat', .004)
    h.go((.31, .1, .02), (.5, .32, .02), .06, .012, 'Sat'); h.hop((0, 0, .1), (.42, .78, .02), '@xam')
    for _ in range(7):
        with h.o(h.mau(.17), h.mau(.33), .113, h.mau(14), h.mau(14)): h.xoe([(0, 0), (.02, 0), (.02, .004), (0, .004)], 8, '@dong')
    h.va(-.26, .26, -.44, .44, 0, .4); return h
@mau()
def GioMay():
    h = H('GioMay', 19); h.xoe([(0, .012), (.15, .0), (.2, .1), (.225, .22), (.235, .25), (.222, .252), (.205, .22), (.185, .1), (.14, .03), (0, .03)], 18, '@may_dan', meo=.03); h.ong([(0, .225*math.cos(a), .24+.24*math.sin(a)) for a in np.linspace(0, math.pi, 11)], .011, 6, '@day')
    [h.cuc((h.mau(.1), h.mau(.1), .13+h.mau(.02)), (.055, .05, .045), 7, 4, '@rau', .2) for _ in range(9)]; h.xoe([(0, .1), (.18, .1)], 12, '@rau'); return h
@mau()
def GioCa():
    h = H('GioCa', 20); k = lambda a, t: 1
    h.xoe([(0, .01), (.26, .0), (.3, .12), (.34, .3), (.352, .32), (.33, .32), (.28, .12), (.24, .03), (0, .03)], 18, '@may_dan', meo=.03); h.xoe([(0, .2), (.29, .19)], 12, '@ca', meo=.1)
    for i in range(9):
        with h.o(h.mau(.15), h.mau(.15), .245+.012*(i % 4), h.mau(20), h.mau(12), h.r.uniform(0, 360)): h.cuc((0, 0, 0), (.16, .045, .025), 8, 6, '@ca', .04, f=lambda p: p*(1, 1-.35*p[0], 1)); h.vai(lambda u, v: (-.14-.07*u, (v-.5)*(.03+.08*u), 0), 1, 2, '@ca', .004)
    return h
# ================= gốm, bếp
P_BINH = [(.075, 0), (.12, .06), (.145, .16), (.135, .25), (.085, .33), (.06, .37), (.062, .41), (.078, .43)]
@mau()
def BinhGom(): h = H('BinhGom', 21); binh(h, P_BINH, '@gom_xanh', 20); h.ong([(.062, 0, .4), (.12, 0, .41), (.155, 0, .35), (.15, 0, .27), (.13, 0, .23)], .013, 7, '@gom_xanh'); return h
@mau()
def BinhVo():
    h = H('BinhVo', 22); r = h.r; vo = [.2+.13*nh(V3(math.cos(a), math.sin(a), 0), 2.2, 4)+(.05 if i % 2 else 0) for i, a in enumerate(np.arange(18)*TAU/18)]; f = lambda t: np.interp(t, [0, .06, .16, .25, .33], [.075, .12, .145, .135, .085]); V = []
    for d in (0, .012):
        for j in range(5): V += [((f(vo[i]*j/4)-d)*math.cos(TAU*i/18), (f(vo[i]*j/4)-d)*math.sin(TAU*i/18), vo[i]*j/4+(d if j == 0 else 0)) for i in range(18)]
    F = [(j*18+i, j*18+(i+1) % 18, j*18+18+(i+1) % 18, j*18+18+i) for j in range(4) for i in range(18)]; F += [tuple(90+x for x in q[::-1]) for q in F]+[(72+i, 72+(i+1) % 18, 162+(i+1) % 18, 162+i) for i in range(18)]+[tuple(range(17, -1, -1)), tuple(range(90, 108))]; h.them(V, F, '@gom_nau')
    for _ in range(9):
        a, d, s = r.uniform(0, TAU), r.uniform(.2, .48), r.uniform(.04, .085)
        with h.o(d*math.cos(a), d*math.sin(a), .012, r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(0, 360)): P = [(s*q*math.cos(t), s*q*math.sin(t)) for t, q in ((0, 1), (1.4, .8), (2.6, 1.1), (3.7, .7), (5, .9))]; h.them([(x, y, z+.8*(x*x+y*y)/s*.2) for z in (0, .009) for x, y in P], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)]+[(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)], '@gom_nau')
    return h
@mau(1, .78)
def ChumNuoc(): h = H('ChumNuoc', 23, reu=.6); binh(h, [(.19, 0), (.28, .12), (.345, .32), (.34, .5), (.27, .66), (.22, .71), (.235, .76), (.255, .78)], '@gom_nau', 22, .022); h.xoe([(0, .5), (.315, .5)], 16, '@xam'); h.va_tron(.335, .78); return h
def _coc(h, x, y, rz, nga=0):
    with h.o(x, y, .036 if nga else 0, 0, 90 if nga else 0, 0):
        with h.o(rz=rz): binh(h, [(.04, 0), (.043, .008), (.037, .02), (.034, .09), (.036, .115)], '@thiec', 12, .004); h.ong([(.035, 0, .1), (.065, 0, .095), (.07, 0, .05), (.037, 0, .03)], .005, 5, '@thiec')
@mau()
def CocThiec(): h = H('CocThiec', 24, 0, .05); _coc(h, 0, 0, 20); _coc(h, .16, .09, 200); _coc(h, .02, -.19, 180, 1); return h
P_CHAI = [(.04, 0), (.044, .015), (.044, .14), (.034, .18), (.015, .215), (.0135, .26), (.018, .265), (.018, .275)]
@mau()
def Chai():
    h = H('Chai', 25, 0, .1); binh(h, P_CHAI, '@chai', 12, .004); h.ong([(0, 0, .262), (0, 0, .295)], .011, 7, G)
    with h.o(.13, .06): binh(h, [(r*1.15, z*.82) for r, z in P_CHAI], '@chai', 12, .004)
    with h.o(-.03, -.13, .044, 0, 90, -50): binh(h, P_CHAI, '@chai', 12, .004)
    return h
@mau()
def LoThuoc():
    h = H('LoThuoc', 26, 0, .1)
    for i, (x, y, s, m) in enumerate(((0, 0, 1, '@gom_xanh'), (.12, .05, .72, '@gom_nau'), (-.02, .16, .8, '@gom_xanh'), (.1, -.11, .62, '@chai'), (-.09, -.12, .85, '@gom_nau'))):
        with h.o(x, y, 0, k=s): h.xoe([(0, 0), (.045, 0), (.056, .03), (.056, .09), (.04, .115), (.043, .13)], 10, m, meo=.015); h.xoe([(0, .126), (.04, .125), (.046, .135), (.03, .15), (0, .152)], 8, '@vai_tho' if i % 2 else '@bao_bo', meo=.05); vong_day(h, (0, 0, .122), .043, .003, 6)
    return h
@mau()
def DiaBanh():
    h = H('DiaBanh', 27, 0, .1); h.xoe([(0, .006), (.06, 0), (.115, .018), (.12, .024), (.112, .026), (.06, .012), (0, .012)], 20, '@gom_nau'); h.cuc((.01, 0, .04), (.075, .055, .036), 12, 7, '@banh', .12, day=-.7, f=lambda p: V3(min(p[0], .45+.08*math.sin(p[1]*9)), p[1], p[2]))
    h.cuc((.13, .14, .012), (.03, .025, .014), 7, 4, '@banh', .2); h.hop((-.02, .165, .006), (.13, .018, .004), 'Sat', .002); h.ong([(-.08, .165, .008), (-.16, .168, .008)], .009, 6, G); return h
@mau()
def BatGo():
    h = H('BatGo', 28, .05, .1)
    for i in range(3):
        with h.o(h.mau(.006), h.mau(.006), .026*i, h.mau(4), h.mau(4)): h.xoe([(0, 0), (.04, 0), (.07, .025), (.083, .06), (.077, .06), (.063, .027), (.03, .012), (0, .012)], 14, G)
    with h.o(.19, .03, .012, 0, 0, 70): h.ong([(-.12, 0, .0), (.03, 0, .004), (.07, 0, .01)], [.006, .006, .008], 6, G); h.cuc((.1, 0, .008), (.032, .022, .01), 8, 4, G, 0)
    return h
@mau()
def NoiTreo():
    h = H('NoiTreo', 29, .25)
    for a in range(3): c, s = math.cos(a*TAU/3+.3), math.sin(a*TAU/3+.3); h.ong([(c*.52, s*.52, 0), (c*.02, s*.02, 1.28), (-c*.03, -s*.03, 1.38)], .014, 7, 'Sat')
    xich(h, (0, 0, 1.27), (0, 0, .78), 6); h.ong([(0, .19*math.cos(a), .56+.21*math.sin(a)) for a in np.linspace(0, math.pi, 11)], .008, 6, 'Sat')
    h.xoe([(0, .26), (.1, .27), (.19, .34), (.215, .44), (.19, .53), (.2, .565), (.185, .565), (.175, .53), (.195, .44), (.17, .35), (.09, .29), (0, .285)], 20, 'Sat'); h.xoe([(0, .42), (.19, .42)], 14, '@xam')
    r = h.r; [h.go((.05*math.cos(a), .05*math.sin(a), .07), (.32*math.cos(a), .32*math.sin(a), .035), .07, .06, GC, gay=(.05, 0), chay=(.6, .1)) for a in (.3, 1.6, 2.7, 3.9, 5.3)]; h.cuc((0, 0, 0), (.36, .36, .045), 12, 4, '@xam', .15, day=0); return h
@mau()
def NoiGang(): h = H('NoiGang', 30, .15); [h.ong([(c*.13, s*.13, .07), (c*.15, s*.15, 0)], [.018, .013], 6, 'Sat') for c, s in ((math.cos(a), math.sin(a)) for a in (.4, 2.5, 4.6))]; h.xoe([(0, .05), (.11, .06), (.19, .13), (.21, .22), (.18, .31), (.195, .34), (.18, .34), (.165, .31), (.19, .22), (.17, .14), (.09, .085), (0, .08)], 20, 'Sat'); h.ong([(.1+.1*math.sin(a), .19*math.cos(a), .32+.03*math.sin(a)) for a in np.linspace(0, math.pi, 9)], .007, 6, 'Sat'); return h
@mau(1, .72)
def BepLo():
    h = H('BepLo', 31, .35)
    for z, k in ((.0, 0), (.24, .5), (.48, 0)):
        for i in range(4): y = -.75+.5*(i+.5-k*.5)+(.25*k); [h.hop((sg*.33+h.mau(.01), max(-.62, min(.62, -.6+.4*i+(.1 if k else 0))), z+.115), (.26, .385, .225), 'Da', .025, tho=1) for sg in (-1, 1)]
        for y in (-.66, .66): h.hop((0, y, z+.115), (.42, .3, .22), 'Da', .025)
    h.hop((0, 0, .5), (.42, 1.05, .1), '@xam'); r = h.r; [h.da_manh((h.mau(.15), h.mau(.42), .575), (.12, .1, .08), GC) for _ in range(14)]
    for y in (-.62, .62): h.ong([(0, y, .7), (0, y, 1.06), (.05, y, 1.1), (.08, y, 1.06)], .013, 6, 'Sat')
    h.ong([(.04, -.8, 1.09), (.04, .72, 1.09), (.04, .72, .99), (.04, .82, .99)], .01, 6, 'Sat'); h.cuc((.04, .02, 1.08), (.075, .2, .07), 10, 6, GC, .15); h.va(-.46, .46, -.81, .81, 0, .7); return h
@mau()
def CoiGia(): h = H('CoiGia', 32); h.xoe([(0, 0), (.075, 0), (.07, .02), (.055, .035), (.085, .09), (.1, .16), (.082, .16), (.065, .1), (.03, .06), (0, .055)], 16, 'Da'); h.ong([(.01, 0, .07), (.1, .02, .25), (.115, .023, .28)], [.026, .014, .019], 8, G); return h
@mau()
def XengBanh(): h = H('XengBanh', 33); h.go((0, -.95, .02), (0, .5, .022), .034, .03, n=3); h.go((0, .45, .02), (0, .95, .018), .3, .018, vat=.008); return h
@mau(1, .5)
def MangNhao(): h = H('MangNhao', 34, .1); [h.go((sg*.24, -.6, .37), (sg*.24, .6, .37), .25, .03, up=(1, 0, -sg*.45), n=2) for sg in (-1, 1)]; [h.hop((0, sg*.57, .37), (.44, .03, .24), G, tho=0) for sg in (-1, 1)]; h.go((0, -.58, .26), (0, .58, .26), .4, .03); h.cuc((0, -.05, .27), (.17, .42, .1), 12, 5, '@vai_tho', .2, day=0); [h.go((x*1.2, y, 0), (x, y, .27), .06, .06, up=(1, 0, 0)) for x in (-.17, .17) for y in (-.45, .45)]; h.va(-.3, .3, -.6, .6, 0, .48); return h
@mau(1, .3)
def Chau(): h = H('Chau', 35); h.thung(.31, .3, 1.02, 14, (.18, .8), (1, 0)); h.xoe([(0, .16), (.29, .16)], 14, '@xam'); h.vai(lambda u, v: (.12+.24*u, -.12+.3*v, .16+.17*math.sin(min(1, u*1.6)*math.pi*.55)-.22*max(0, u-.62)/.38+.012*math.sin(v*12)), 8, 7, '@vai_tho', .01); h.va_tron(.32, .3); return h
@mau()
def XoGieng(): h = H('XoGieng', 36); h.thung(.125, .27, 1.04, 9, (.15, .82), (1, 0), day=.014); h.ong([(0, .13*math.cos(a), .25+.17*math.sin(a)) for a in np.linspace(0, math.pi, 9)], .006, 5, 'Sat'); vong_day(h, (.25, .02, .015), .1, .012, 16); vong_day(h, (.26, .03, .037), .09, .012, 16); h.ong([(.16, .02, .05), (.08, .01, .3), (0, 0, .42)], .011, 6, '@day'); return h
# ================= rèn, ngựa, kho
@mau(1, .84)
def De():
    h = H('De', 37); h.xoe([(.27, 0), (.24, .06), (.22, .3), (.225, .5), (.215, .51), (0, .51)], 14, 'GoDam', meo=.05); [h.xoe([(.226, z), (.234, z), (.234, z+.035), (.226, z+.035)], 20, 'Sat') for z in (.12, .4)]
    def tang(z0, z1, a0, b0, a1, b1): V = [(sx*a, sy*b, z) for z, a, b in ((z0, a0, b0), (z1, a1, b1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; h.them(V, [(3, 2, 1, 0), (4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], 'Sat')
    tang(.51, .56, .12, .19, .11, .17); tang(.56, .66, .1, .13, .05, .08); tang(.66, .73, .05, .08, .075, .2); h.hop((0, -.03, .785), (.15, .46, .11), 'Sat', .008); h.ong([(0, .19, .79), (0, .3, .795), (0, .39, .81), (0, .45, .825)], [.056, .05, .03, .006], 10, 'Sat'); h.va_tron(.25, .51); h.va(-.08, .08, -.26, .3, .51, .84); return h
@mau(1)
def BeLo():
    h = H('BeLo', 38, .25); [h.go((sg*.16, y, 0), (sg*.16, y, .62), .07, .07, 'GoDam', up=(1, 0, 0)) for sg in (-1, 1) for y in (-.32, .34)]; [h.go((-.2, y, .42), (.2, y, .42), .06, .06, 'GoDam') for y in (-.32, .34)]
    la = lambda v: .06+.26*math.sin(math.pi*min(1, .12+v*.8))**.8
    with h.o(0, 0, .5):
        for z, k in ((0, 0), (.34, 1)):
            with h.o(0, -.55, 0, rx=k*19): V = [(sg*la(j/8), 1.1*j/8, z0) for z0 in (0, .03) for sg, js in ((1, range(9)), (-1, range(8, -1, -1))) for j in js]; h.them(V, [tuple(range(17, -1, -1)), tuple(range(18, 36))]+[(i, (i+1) % 18, 18+(i+1) % 18, 18+i) for i in range(18)], G)
        for sg in (-1, 1): h.vai(lambda u, v: (sg*(la(u)*(1-.3*abs(math.sin(v*math.pi*3)))), -.55+1.1*u, .02+v*(.36*u)), 10, 9, '@da', .006, thung=lambda u, v: sg > 0 and math.hypot((u-.62)*1.6, v-.5) < .24+.05*math.sin(u*40))
        h.vai(lambda u, v: ((u*2-1)*la(1)*(1-.3*abs(math.sin(v*math.pi*3))), .55, .02+v*.36), 4, 9, '@da', .006); h.ong([(0, -.52, .015), (0, -.8, .01), (0, -.98, 0)], [.05, .035, .022], 8, 'Sat'); h.go((0, .5, .42), (0, .85, .5), .05, .04, G)
    h.va(-.3, .3, -.5, .55, 0, .95); return h
@mau()
def BuaKim():
    h = H('BuaKim', 39)
    with h.o(0, 0, .02, 0, 0, 12): h.ong([(0, -.2, .012), (0, .14, .012)], .014, 7, G); h.hop((0, .15, .015), (.13, .045, .045), 'Sat', .006)
    with h.o(.2, -.02, .012, 0, 0, -14):
        for sg in (-1, 1): h.ong([(sg*.045, -.27, 0), (sg*.02, -.05, .003*sg), (0, .02, .004*sg), (-sg*.03, .09, 0), (-sg*.006, .17, 0)], [.007, .008, .012, .01, .008], 6, 'Sat')
        h.ong([(0, .02, -.01), (0, .02, .02)], .009, 6, 'Sat')
    h.go((-.17, -.2, .008), (-.12, .12, .008), .028, .007, 'Sat'); h.ong([(-.17, -.2, .012), (-.187, -.31, .012)], .013, 6, G); return h
@mau(1)
def GiaVuKhi():
    h = H('GiaVuKhi', 40); [h.go((0, y, 0), (-.12, y, 1.35), .08, .06, 'GoDam', up=(1, 0, 0)) for y in (-.8, .8)]; [h.go((-.46, y, 0), (-.13, y, 1.2), .06, .05, 'GoDam', up=(1, 0, 0)) for y in (-.8, .8)]; h.go((.06, -.9, .12), (.06, .9, .12), .16, .04); h.go((-.05, -.9, 1.12), (-.05, .9, 1.12), .09, .04, n=3)
    for i in range(8): y = -.7+.2*i; h.go((-.02, y, 1.13), (.08, y, 1.15), .03, .03)
    with h.o(.05, -.32, .14, 3, -5, 90): h.go((0, 0, .02), (0, 0, .82), .05, .008, 'Sat', up=(0, 1, 0), thon=(.35, 1)); h.go((-.1, 0, .83), (.1, 0, .83), .025, .025, 'Sat'); h.ong([(0, 0, .83), (0, 0, 1.0)], .015, 7, '@da'); h.cuc((0, 0, 1.02), (.025, .025, .025), 8, 5, 'Sat', 0)
    h.ong([(.04, .5, .14), (-.06, .47, 1.95)], .016, 8, G); h.go((-.059, .47, 1.93), (-.072, .466, 2.2), .05, .012, 'Sat', up=(1, 0, 0), thon=(1, .1)); h.go((.25, .35, .02), (.75, -.4, .02), .032, .03, GC, gay=(0, .08)); h.va(-.45, .14, -.88, .88, 0, 1.25); return h
@mau()
def PhoiKiem(): h = H('PhoiKiem', 41); h.go((0, -.42, .01), (0, .36, .01), .055, .01, 'Sat', n=4, cong_n=.012, thon=(1, .8)); h.go((0, -.56, .01), (0, -.42, .01), .022, .008, 'Sat'); h.go((.12, -.3, .012), (.17, .3, .012), .035, .024, 'Sat'); h.go((-.1, -.35, .012), (-.13, .15, .012), .03, .022, 'Sat'); return h
@mau(1)
def DaMai():
    h = H('DaMai', 42); [h.go((x*1.25, y, 0), (x, y, .72), .07, .06, 'GoDam', up=(1, 0, 0)) for x in (-.3, .3) for y in (-.2, .2)]; [h.go((-.36, y, .69), (.36, y, .69), .06, .08, 'GoDam') for y in (-.2, .2)]
    with h.o(0, 0, .74, 90): h.xoe([(0, -.055), (.29, -.055), (.3, -.045), (.297, 0), (.3, .045), (.29, .055), (0, .055)], 26, 'Da', meo=.012)
    h.ong([(0, -.28, .74), (0, .3, .74), (0, .32, .74), (.0, .33, .6), (0, .44, .6)], .014, 7, 'Sat'); [h.go((sg*.36, -.24, .25), (sg*.36, .24, .25), .05, .04) for sg in (-1, 1)]; h.va(-.38, .38, -.25, .25, 0, .76); h.va(-.24, .24, -.06, .06, .76, 1.03); return h
@mau()
def MongNgua():
    h = H('MongNgua', 43, .1, .15); r = h.r
    for i, (x, y, z) in enumerate(((0, 0, .006), (.1, .06, .006), (.03, .09, .018), (-.12, .05, .006), (.06, -.12, .006))):
        with h.o(x, y, z, h.mau(5), h.mau(5), r.uniform(0, 360)): P = [(.052*math.cos(a)*(1.12 if abs(a) < 1 else 1), .058*math.sin(a)) for a in np.linspace(-2.5, 2.5, 11)]; h.vai(lambda u, v: tuple(np.array([np.interp(u*10, range(11), [p[k] for p in P]) for k in (0, 1)])*(1+.42*(v-.5)))+(0,), 10, 1, 'Sat', .01)
    return h
@mau(1, .42)
def MangNuoc():
    h = H('MangNuoc', 44, reu=.75); [h.go((sg*.24, -.85, .27), (sg*.24, .85, .27), .3, .045, 'GoDam', up=(1, 0, 0), n=3) for sg in (-1, 1)]; [h.hop((0, sg*.8, .27), (.44, .05, .3), 'GoDam', tho=0) for sg in (-1, 1)]; h.go((0, -.82, .12), (0, .82, .12), .44, .04, 'GoDam', n=3); h.hop((0, 0, .32), (.42, 1.54, .01), '@xam'); [h.go((-.32, y, .05), (.32, y, .05), .1, .1, 'GoDam') for y in (-.6, .6)]; [h.go((-.27, y, .4), (.27, y, .4), .04, .015, 'Sat') for y in (-.45, .45)]; h.va(-.28, .28, -.86, .86, 0, .42); return h
@mau(1)
def MangCo():
    h = H('MangCo', 45); [h.go((x, y*.85, 0), (-x*1.1, y*.85, .85), .07, .06, 'GoDam', up=(1, 0, 0)) for x in (-.3, .3) for y in (-1, 1)]
    for sg in (-1, 1): h.go((sg*.33, -.95, .82), (sg*.33, .95, .82), .06, .06, 'GoDam', n=3); [h.go((sg*.05, -.8+.2*i, .4), (sg*.32, -.8+.2*i, .82), .03, .025) for i in range(9)]
    h.go((0, -.92, .4), (0, .92, .4), .1, .05, 'GoDam'); h.cuc((0, 0, .6), (.24, .78, .2), 14, 7, 'Rom', .2, day=-.8); r = h.r
    for i in range(46): x, y = r.uniform(-.24, .24), r.uniform(-.8, .8); z = .7+.12*(1-abs(y)/.9); a = r.uniform(0, TAU); d = V3(math.cos(a), math.sin(a), r.uniform(-.4, .5))*.15; h.go(V3(x, y, z)-d, V3(x, y, z)+d, .007, .005, 'Rom', n=1)
    h.cuc((.42, .2, 0), (.28, .5, .06), 12, 4, 'Rom', .3, day=0); h.va(-.36, .36, -.95, .95, 0, .85); return h
@mau()
def YenNgua():
    h = H('YenNgua', 46, .12); [h.go((x*1.3, y, 0), (x*.3, y, .78), .055, .05, 'GoDam', up=(1, 0, 0)) for x in (-.24, .24) for y in (-.3, .3)]; h.go((0, -.42, .8), (0, .42, .8), .1, .07, 'GoDam')
    yen = lambda u, v: (math.sin((u-.5)*2.5)*.3, -.27+.54*v, .87+.10*(2*v-1)**2+.05*(v > .85)-.42*abs(u-.5)**1.6*1.9); h.vai(lambda u, v: (yen(u, v)[0]*1.12, -.33+.66*v, yen(u, .5)[2]-.02-.16*max(0, abs(u-.5)-.25)), 12, 6, '@vai_do', .012); h.vai(yen, 12, 9, '@da', .035); h.cuc((0, -.29, .985), (.07, .035, .07), 8, 6, '@da', .05)
    for sg in (-1, 1): h.ong([(sg*.27, -.02, .75), (sg*.3, 0, .42)], .011, 5, '@da'); h.ong([(sg*.3, .055*math.sin(a), .36+.06*math.cos(a)) for a in np.linspace(0, TAU, 11)], .007, 5, 'Sat', nap=False)
    return h
def banh(h, R=.45, m=G, bo=(), rd=.055, nan=10):
    """bánh xe nằm trong mặt phẳng XY"""
    k = 5
    for i in range(k):
        if i in bo: continue
        a0, a1 = TAU*i/k+.01, TAU*(i+1)/k-.01; V, L = [], []
        for j in range(6):
            a = a0+(a1-a0)*j/5
            for r, z in ((R-.075, -.03), (R, -.03), (R, .03), (R-.075, .03)): V.append((r*math.cos(a), r*math.sin(a), z)); L.append((a*R, r, z))
        h.them(V, [(j*4+e, j*4+(e+1) % 4, j*4+4+(e+1) % 4, j*4+4+e)[::-1] for j in range(5) for e in range(4)]+[(0, 1, 2, 3)[::-1][::-1], (23, 22, 21, 20)], m, loc=L)
        h.vai(lambda u, v: ((R+.006)*math.cos(a0+(a1-a0)*u), (R+.006)*math.sin(a0+(a1-a0)*u), -.028+.056*v), 6, 1, 'Sat', .008)
    for i in range(nan):
        if int(i/nan*k) not in bo: a = TAU*(i+.5)/nan; h.ong([(rd*math.cos(a), rd*math.sin(a), 0), ((R-.06)*math.cos(a), (R-.06)*math.sin(a), 0)], [.022, .016], 6, m)
        elif i % 2: a = TAU*(i+.5)/nan; h.go((rd*math.cos(a), rd*math.sin(a), 0), (R*.55*math.cos(a), R*.55*math.sin(a), 0), .035, .03, GC, gay=(0, .08))
    h.xoe([(0, -.1), (.05, -.1), (.065, -.06), (.07, 0), (.065, .06), (.05, .1), (0, .1)], 12, m); [h.xoe([(.064, z), (.072, z), (.072, z+.02), (.064, z+.02)], 14, 'Sat') for z in (-.075, .055)]
@mau()
def BanhXe():
    h = H('BanhXe', 47, reu=.5)
    with h.o(0, 0, .1): banh(h, .5, bo=(3,))
    return h
@mau(1)
def XeDay():
    h = H('XeDay', 48, .2); mat_van(h, .8, 1.3, .56, 5); [h.go((x, -.7, .5), (x, 1.5, .5), .07, .07, 'GoDam', n=3) for x in (-.33, .33)]; [h.go((sg*.39, -.65, .66), (sg*.42, .65, .66), .18, .025, up=(1, 0, 0)) for sg in (-1, 1)]; h.go((-.38, -.65, .66), (.38, -.65, .66), .18, .025, up=(0, 1, 0))
    for sg in (-1, 1):
        with h.o(sg*.5, -.15, .42, 0, 90): banh(h, .42)
    h.ong([(-.5, -.15, .42), (.5, -.15, .42)], .025, 7, 'Sat'); [h.go((x, .62, 0), (x, .58, .48), .06, .06, 'GoDam', up=(1, 0, 0)) for x in (-.33, .33)]; h.va(-.55, .55, -.7, .7, 0, .72); return h
@mau()
def ThangGo(): h = H('ThangGo', 49); [h.go((x, 0, 0), (x*.85, 0, 2.7), .05, .06, up=(0, 1, 0), n=4) for x in (-.23, .23)]; [h.ong([(-.24, 0, .3+.3*i), (.24, 0, .3+.3*i)], .017, 7, G) for i in range(8) if i != 5]; h.go((-.21, 0, 1.8), (-.05, .02, 1.74), .034, .03, GC, gay=(0, .06)); return h
@mau()
def DayThung():
    h = H('DayThung', 50); P = [((.2+.012*math.sin(a*.9)-.02*(a//TAU % 2))*math.cos(a), (.2+.012*math.sin(a*.9)-.02*(a//TAU % 2))*math.sin(a), .018+.030*a/TAU*.9) for a in np.arange(0, TAU*4.6, TAU/16)]; h.ong(P, .019, 6, '@day'); h.ong([(.215+.3*t, -.09*math.sin(t*5), .017) for t in np.linspace(0, 1, 12)], .018, 6, '@day'); return h
@mau()
def DongCui():
    h = H('DongCui', 51, .1, .6); r = h.r
    for hg, n in ((0, 6), (1, 5), (2, 3)):
        for i in range(n): y = (i-(n-1)/2)*.155; R = .07+h.mau(.01); L = .3+h.mau(.03); x = h.mau(.03); h.ong([(x-L, y, .07+hg*.128), (x+L, y+h.mau(.01), .07+hg*.128)], R, 9, 'GoDam')
    return h
@mau(1)
def GiaHang():
    h = H('GiaHang', 52, .2); [h.hop((x, y, .95), (.06, .06, 1.9), 'GoDam') for x in (-.2, .2) for y in (-.8, .8)]
    for z in (.2, .8, 1.4): [h.go((x, -.85, z), (x, .85, z), .145, .028, GC if z > 1 and x > 0 else G, n=3, cong=-.012*z, gay=(0, .2) if z > 1 and x > 0 else (0, 0)) for x in (-.16, 0, .16)]
    for y in (-.8, .8): h.go((-.2, y, .25), (.2, y, 1.75), .05, .02, up=(0, 1, 0))
    with h.o(.0, -.45, .81): binh(h, P_BINH, '@gom_nau', 14)
    with h.o(-.02, -.12, .81): binh(h, [(r*.8, z*.6) for r, z in P_BINH], '@gom_xanh', 14)
    h.hop((0, .4, .31), (.32, .4, .18), G); h.cuc((0, .35, .88), (.15, .24, .09), 10, 6, '@bao_bo', .15, day=-.7); h.va(-.24, .24, -.86, .86, 0, 1.9); return h
MAT['GiaHang'] = .82
# ================= nhà ở, hội, nguyện
@mau(1)
def TuDo():
    h = H('TuDo', 53, .3); x, y, z = .45, 1.0, 1.75
    for i in range(5): h.go((-x/2+.012, -y/2+y*(i+.5)/5, .06), (-x/2+.012, -y/2+y*(i+.5)/5, z), y/5-.004, .022, up=(1, 0, 0))
    for sg in (-1, 1): [h.go((-x/2+x*(i+.5)/2, sg*(y/2-.012), .02), (-x/2+x*(i+.5)/2, sg*(y/2-.012), z), x/2-.004, .024, up=(0, 1, 0)) for i in range(2)]
    for q in (.1, .65, 1.2, z-.01): h.go((0, -y/2+.02, q), (0, y/2-.02, q), x-.03, .025)
    h.go((.02, -y/2-.04, z+.02), (.02, y/2+.04, z+.02), x+.08, .045, 'GoDam')
    for sg, a in ((-1, 62), (1, -18)):
        with h.o(x/2, sg*(y/2-.02), 0, 0, 3 if sg > 0 else 0, -sg*0+(a if sg < 0 else a)): [h.go((.012, -sg*(.115+.235*i), .1), (.012, -sg*(.115+.235*i), z-.03), .228, .022, up=(1, 0, 0)) for i in range(2)]; [h.go((.03, -sg*.02, q), (.03, -sg*.44, q), .06, .015, 'Sat') for q in (.4, 1.4)]
    with h.o(0, -.2, .665): binh(h, [(r*.7, z_*.6) for r, z_ in P_BINH], '@gom_nau', 12)
    with h.o(-.04, .15, 1.21): h.xoe([(0, 0), (.05, 0), (.11, .02), (.115, .026), (.05, .012), (0, .012)], 14, '@gom_xanh')
    h.va(-.23, .23, -.52, .52, 0, 1.8); return h
@mau(1)
def Giuong():
    h = H('Giuong', 54, chay=lambda p: .12+.6*max(0, p[1]-.2)); [h.hop((sg*.46, -.97, .5), (.07, .07, 1.0), 'GoDam') for sg in (-1, 1)]; [h.hop((sg*.46, .97, .32), (.07, .07, .64), 'GoDam') for sg in (-1, 1)]; [h.go((-.45, -.97, .55+.14*i), (.45, -.97, .55+.14*i), .13, .025, up=(0, 1, 0)) for i in range(3)]; h.go((-.45, .97, .48), (.45, .97, .48), .16, .025, up=(0, 1, 0))
    h.go((-.46, -.95, .34), (-.46, .95, .34), .14, .035, 'GoDam', up=(1, 0, 0)); h.go((.46, -.95, .34), (.46, .3, .3), .14, .035, 'GoDam', up=(1, 0, 0), gay=(0, .15)); h.go((.46, .95, .34), (.48, .35, .06), .14, .035, GC, up=(1, 0, 0), gay=(0, .15))
    for i in range(9): y = -.8+.2*i; sap = i > 5; h.go((-.44, y, .33), (.44, y+h.mau(.03), .08 if sap else .33), .12, .02, GC if sap else G, gay=(0, .1) if sap else (0, 0))
    f = lambda u, v: .44-.18*max(0, v-.62)*2.2*(.4+u)+.035*math.sin(u*6+v*4)*math.sin(v*9); h.vai(lambda u, v: (-.43+.86*u, -.9+1.75*v, f(u, v)-.02), 8, 12, '@bao_bo', .09); h.vai(lambda u, v: (-.5+1.0*u, -.25+1.0*v, f(u, .37+v*.57)+.055-.25*max(0, abs(u-.5)-.44)/.06+.015*math.sin(v*17+u*6)), 14, 12, '@vai_xanh', .012, thung=lambda u, v: v > .75 and u > .45+.2*math.sin(v*30)); h.cuc((0, -.72, .53), (.3, .16, .075), 12, 6, '@vai_tho', .12); h.va(-.5, .5, -1, 1, 0, .5); h.va(-.5, .5, -1.02, -.93, .5, 1.0); return h
@mau()
def Noi():
    h = H('Noi', 55, .2)
    for y in (-.3, .3): h.vai(lambda u, v: (-.27+.54*u, y-.015+.03*v, .015+.1*(2*u-1)**2), 8, 1, 'GoDam', .035)
    for y in (-.34, .34): [h.go((-.18+.12*i, y*1.02, .1), (-.2+.133*i, y*1.12, .5+(.12 if y < 0 else 0)-.02*abs(i-1.5)), .125, .02, up=(0, 1, 0)) for i in range(4)]
    for sg in (-1, 1): [h.go((sg*(.19+.03*i), -.35, .17+.13*i), (sg*(.19+.03*i), .36, .17+.13*i), .125, .018, up=(1, 0, 0)) for i in range(3)]
    h.go((0, -.34, .12), (0, .34, .12), .36, .02); h.vai(lambda u, v: (-.2+.5*u, -.25+.5*v, .24+.05*math.sin(u*5+v*7)+.2*math.exp(-((u-.86)/.13)**2)-.3*max(0, u-.88)/.12), 12, 8, '@vai_tho', .014); return h
@mau(1)
def KhungCui():
    h = H('KhungCui', 56, .2); [h.go((x, sg*.62, 0), (x, sg*.62, 1.5 if x < 0 else 1.0), .08, .07, 'GoDam', up=(1, 0, 0)) for x in (-.4, .4) for sg in (-1, 1)]; [h.go((-.42, sg*.62, z), (.42, sg*.62, z), .06, .07, 'GoDam') for z in (.3, .9) for sg in (-1, 1)]; [h.go((x, -.6, z), (x, .6, z), .07, .07, 'GoDam') for x, z in ((-.4, 1.46), (.4, .3), (-.4, .3))]
    for x, z in ((-.42, .92), (.4, .86)): h.ong([(x, -.66, z), (x, .66, z)], .05, 10, G)
    h.vai(lambda u, v: (.37-.42*v, -.42+.84*u, .91+.012*math.sin(u*9)-.03*math.sin(v*3)), 8, 6, '@vai_xanh', .006, thung=lambda u, v: v > .72+.18*math.sin(u*23)); r = h.r
    for i in range(20): y = -.42+.84*i/19; d = r.random(); P = [(-.05, y, .9), (-.38, y, .965)] if d > .4 else [(-.38, y, .965), (-.3, y+h.mau(.03), .7+.1*d)]; h.ong(P, .0035, 3, '@day', nap=False)
    for x in (-.12, -.2): h.go((x, -.5, 1.05), (x, .5, 1.05), .03, .1, G); h.ong([(x, -.4, 1.1), (x-.1, -.4, 1.44)], .006, 4, '@day'); h.ong([(x, .4, 1.1), (x-.1, .4, 1.44)], .006, 4, '@day')
    h.go((.62, -.5, .42), (.62, .5, .42), .26, .04); [h.go((.62, y, 0), (.62, y, .41), .22, .04, up=(0, 1, 0)) for y in (-.4, .4)]; h.va(-.46, .46, -.68, .68, 0, 1.05); return h
@mau()
def CanDong():
    h = H('CanDong', 57, .05, .1); h.xoe([(0, 0), (.09, 0), (.09, .012), (.05, .025), (.014, .04), (.011, .2), (.016, .22), (.01, .24), (.009, .42), (.016, .435), (0, .455)], 14, '@dong'); h.ong([(0, -.2, .385), (0, -.1, .407), (0, 0, .41), (0, .1, .413), (0, .2, .435)], [.004, .007, .009, .007, .004], 6, '@dong')
    for y, z in ((-.2, .1), (.2, .15)):
        for a in range(3): h.ong([(0, y, .385 if y < 0 else .435), (.065*math.cos(a*TAU/3), y+.065*math.sin(a*TAU/3), z+.015)], .0018, 3, '@dong', nap=False)
        h.xoe([(0, z), (.045, z+.004), (.072, z+.018), (.07, z+.02), (.04, z+.008), (0, z+.005)], 14, '@dong')
    for i in range(3):
        with h.o(.14, -.05+.055*i): h.xoe([(0, 0), (.02-.003*i, 0), (.018-.003*i, .035-.006*i), (.006, .04-.006*i), (.009, .052-.006*i), (0, .056-.006*i)], 10, '@dong')
    return h
def _sach(h, a=.24, b=.17, t=.045, bia='@bia_sach'):
    h.hop((0, 0, t/2), (b-.012, a-.012, t-.012), '@giay', .002); [h.hop((0, 0, z), (b, a, .006), bia, .002) for z in (.003, t-.003)]; h.hop((-b/2, 0, t/2), (.008, a, t), bia, .003)
@mau()
def SoBut():
    h = H('SoBut', 58, .05, .05); [h.hop((sg*.105, 0, .008), (.21, .3, .012), '@bia_sach', .003, tho=1) for sg in (-1, 1)]
    for sg in (-1, 1): h.vai(lambda u, v: (sg*.2*u, -.14+.28*v, .03+.028*math.sin(math.pi*min(1, u*1.15+.05))*(1-u*.4)-.012*u), 7, 4, '@giay', .012)
    h.vai(lambda u, v: (.02+.16*u, -.13+.27*v, .068+.05*math.sin(u*2.6)), 6, 4, '@giay', .002)
    with h.o(.27, .13): h.xoe([(0, 0), (.03, 0), (.034, .02), (.02, .045), (.014, .05), (.012, .046), (0, .04)], 12, '@thiec')
    h.vai(lambda u, v: (.27-.10*u, .13-.05*u+(v-.5)*(.004+.036*math.sin(math.pi*min(1, u*1.05))*(u > .25)), .045+.2*u-.05*u*u), 8, 2, '@sap', .002)
    with h.o(-.3, .05, 0, 0, 0, 25): _sach(h)
    return h
@mau()
def SoChay():
    h = H('SoChay', 59, chay=lambda p: .35+.4*float(nh(p, 4, 2)), reu=.2); r = h.r
    with h.o(0, 0, 0, 0, 0, 30): _sach(h)
    with h.o(.05, .02, .046, 3, 4, 75): _sach(h, .22, .15, .035)
    for i in range(9):
        a, d = r.uniform(0, TAU), r.uniform(.2, .62); ph = r.random()*6
        with h.o(d*math.cos(a), d*math.sin(a), .006, 0, 0, r.uniform(0, 360)): h.vai(lambda u, v: (-.075+.15*u, -.1+.2*v, .022*abs(math.sin(ph+u*3+v*2))), 4, 5, '@giay_chay' if i % 3 else '@giay', .002)
    return h
@mau()
def BanDo():
    h = H('BanDo', 60, .05, .05); h.vai(lambda u, v: (-.24+.48*u, -.34+.68*v, .006+.07*max(0, v-.86)**.8*2+.03*max(0, .12-v)*3+.004*math.sin(u*8)), 6, 14, '@ban_do', .003); h.ong([(.3, -.26, .02), (.31, .2, .02)], .018, 8, '@giay'); [h.da_manh((x, y, .018), (.04, .035, .03), 'Da') for x, y in ((-.2, -.27), (.19, .24))]; return h
@mau()
def GiaNen():
    h = H('GiaNen', 61, .08, .15); [h.ong([(.02*math.cos(a), .02*math.sin(a), .1), (.12*math.cos(a), .12*math.sin(a), .07), (.2*math.cos(a), .2*math.sin(a), 0)], .012, 6, 'Sat') for a in (0, TAU/3, 2*TAU/3)]; h.xoe([(0, .08), (.02, .09), (.014, .2), (.014, .6), (.026, .63), (.014, .66), (.013, 1.2), (.022, 1.23), (0, 1.25)], 10, 'Sat')
    for y, z in ((0, 1.36), (-.2, 1.26), (.2, 1.26)):
        h.ong([(0, 0, 1.12), (0, y*.6, 1.08 if y else 1.2), (0, y, z-.1), (0, y, z-.02)], .009, 6, 'Sat')
        with h.o(0, y, z): h.xoe([(0, -.03), (.03, -.02), (.05, 0), (.047, .003), (0, -.01)], 12, 'Sat'); c = .06+.05*h.r.random(); h.xoe([(.03, -.01), (.027, .02), (.02, .04), (.019, c), (.013, c-.006), (0, c-.01)], 10, '@sap', meo=.08); h.ong([(.02, .005, .03), (.034, .006, .0), (.036, .006, -.06)], [.007, .008, .004], 5, '@sap'); h.ong([(0, 0, c-.01), (.003, 0, c+.01)], .002, 4, GC)
    return h
@mau()
def CumNen():
    h = H('CumNen', 62, 0, .1); r = h.r; h.cuc((0, 0, 0), (.15, .13, .014), 14, 4, '@sap', .2, day=0)
    for i, (x, y) in enumerate(((0, 0), (.07, .03), (-.06, .05), (.02, -.07), (-.07, -.05), (.1, -.05))):
        c = r.uniform(.04, .17)
        with h.o(x, y, 0, h.mau(3), h.mau(3)): h.xoe([(.036, 0), (.026, .015), (.021, .04), (.02, c), (.012, c-.007), (0, c-.012)], 10, '@sap', meo=.1); h.ong([(0, 0, c-.012), (.003, 0, c+.012)], .002, 4, GC)
    return h
@mau(1)
def Chuong():
    h = H('Chuong', 63, reu=.5)
    with h.o(0, 0, .45, 0, 104, 0): h.xoe([(.45, -.42), (.47, -.4), (.42, -.28), (.34, -.1), (.29, .1), (.27, .26), (.21, .36), (.09, .41), (0, .42)], 28, '@dong', meo=.008); h.xoe([(0, .38), (.2, .33), (.245, .24), (.265, .1), (.31, -.1), (.39, -.28), (.45, -.42)], 28, '@dong'); [h.xoe([(R, z), (R+.012, z+.01), (R, z+.02)], 28, '@dong') for R, z in ((.425, -.3), (.296, .08))]; h.ong([(0, .1*math.cos(a), .4+.13*math.sin(a)) for a in np.linspace(0, math.pi, 9)], .022, 7, 'Sat'); h.ong([(0, 0, .3), (.13, 0, -.1), (.2, 0, -.38)], .015, 6, 'Sat'); h.cuc((.21, 0, -.4), (.055, .055, .065), 8, 6, 'Sat', 0)
    zmin = min(v[2] for v in h.V); h.V = [[x, y, z-zmin-.012] for x, y, z in h.V]; h.va(-.38, .42, -.42, .42, 0, .86); return h
@mau(1, 1.0)
def BanTho():
    h = H('BanTho', 64, .04, .5); h.hop((0, 0, .06), (.62, 1.5, .12), 'Da', .02); [h.hop((h.mau(.004), y, .5), (.46, .44, .76), 'Da', .02, tho=2) for y in (-.445, 0, .445)]; h.hop((0, 0, .94), (.66, 1.56, .12), 'Da', .02)
    h.vai(lambda u, v: ((-.342+.684*min(1, max(0, (u-.22)/.56))) if .0 < u else -.342, -.3+.6*v, 1.006 if .22 <= u <= .78 else 1.006-(.22-u if u < .22 else u-.78)*1.9+.01*math.sin(v*14)), 18, 8, '@vai_tho', .008, thung=lambda u, v: u > .9+.06*math.sin(v*25)); h.va(-.33, .33, -.78, .78, 0, 1.0); return h
@mau()
def TayNai():
    h = H('TayNai', 65, .05, .3); h.cuc((0, 0, .15), (.25, .22, .18), 14, 8, '@vai_do', .1, day=-.8); [h.cuc((a*.07, b*.02, .34), (.09, .035, .05), 8, 5, '@vai_do', .25) for a, b in ((-1, 1), (1, -1))]; h.xoe([(.05, .29), (.035, .32), (.06, .35)], 10, '@vai_do', meo=.1)
    h.vai(lambda u, v: (.2+.42*u, -.2+.36*v, .012+.07*(1-u)**2+.018*math.sin(v*9+u*6)), 8, 7, '@vai_tho', .01)
    with h.o(.3, -.02, .045, 90, 0, 40):      # ngựa gỗ đồ chơi
        h.cuc((0, 0, 0), (.05, .025, .02), 8, 5, G, 0); h.ong([(.035, .01, 0), (.06, .055, 0)], .013, 6, G); h.cuc((.072, .062, 0), (.024, .012, .011), 7, 4, G, 0); [h.ong([(x, -.01, z), (x*1.3, -.055, z)], .006, 5, G) for x in (-.03, .03) for z in (-.012, .012)]
    return h
@mau()
def ChanVai(): h = H('ChanVai', 66, chay=lambda p: .1+.8*max(0, p[1]), reu=.4); h.vai(lambda u, v: (-.45+.9*u+.05*math.sin(v*6), -.6+1.2*v+.05*math.sin(u*5), .018+.045*max(0, math.sin(u*9+v*4))*math.sin(math.pi*u)*math.sin(math.pi*v)+.05*math.exp(-((u-.5)**2+(v-.3)**2)*30)), 14, 16, '@vai_xanh', .012, thung=lambda u, v: v > .8+.12*math.sin(u*19) or math.hypot(u-.7, v-.6) < .09); return h
# ================= phố
@mau()
def BienHieu():
    """gốc ở mặt tường, tay sắt vươn theo +X; xích trong đã đứt"""
    h = H('BienHieu', 67, .3); h.hop((.012, 0, 0), (.024, .09, .34), 'Sat', .004); h.ong([(0, 0, .1), (.95, 0, .1), (1.02, 0, .13), (1.0, 0, .17)], .014, 7, 'Sat'); h.ong([(.01, 0, -.13), (.2, 0, -.05), (.4, 0, .09)], .011, 6, 'Sat'); h.ong([(.4+.075*math.cos(a), 0, .025+.075*math.sin(a)) for a in np.linspace(1.4, 6.6, 12)], .007, 5, 'Sat')
    xich(h, (.88, 0, .09), (.86, 0, -.13), 5, .018); xich(h, (.3, 0, .09), (.31, 0, -.02), 3, .018)
    with h.o(.86, 0, -.14, 0, -38, 0):      # biển lệch, còn treo một góc
        for i in range(3): h.go((-.62, 0, -.1-.15*i), (.04, 0, -.1-.15*i), .148, .026, '@son_do' if i == 1 else G, up=(0, 1, 0), gay=(.06, 0) if i == 2 else (0, 0))
        [h.go((x, sg*.02, -.03), (x, sg*.02, -.48), .035, .01, 'Sat', up=(0, 1, 0)) for x in (-.5, -.04) for sg in (-1, 1)]; h.ong([(-.04, 0, .02), (-.04, 0, -.05)], .012, 5, 'Sat')
        for sg in (-1, 1): h.ong([(-.28, sg*.02, -.1), (-.28, sg*.02, -.38)], .009, 5, 'Sat'); h.ong([(-.28+.1*math.sin(a), sg*.02, -.29-.09*math.cos(a)) for a in np.linspace(-1.4, 1.4, 9)], .009, 5, 'Sat'); h.go((-.34, sg*.02, -.16), (-.22, sg*.02, -.16), .016, .012, 'Sat')
    return h
@mau()
def DenLong():
    h = H('DenLong', 68, .1); h.xoe([(0, 0), (.085, 0), (.09, .012), (.08, .02), (0, .022)], 6, 'Sat'); [h.ong([(.07*math.cos(a), .07*math.sin(a), .015), (.075*math.cos(a), .075*math.sin(a), .2)], .006, 5, 'Sat') for a in np.arange(6)*TAU/6]; h.xoe([(.09, .2), (.085, .21), (.05, .25), (.025, .27), (.02, .285), (0, .29)], 6, 'Sat', nap=True); vong_day(h, (0, 0, .325), .04, .004, 12, 'Sat', 90); h.xoe([(.028, .02), (.024, .07), (0, .068)], 9, '@sap'); [h.vai(lambda u, v: tuple((1-u)*V3(.068*math.cos(a), .068*math.sin(a), .03+.16*v)+u*V3(.068*math.cos(a+TAU/6), .068*math.sin(a+TAU/6), .03+.16*v)), 2, 4, '@sung', .002, thung=lambda u, v: a > 4 or (a > 2 and v > .4+.2*u)) for a in np.arange(6)*TAU/6]; return h
@mau()
def BienDuong(): h = H('BienDuong', 69, .1, .6); h.go((0, 0, -.35), (.05, .03, 2.15), .1, .1, 'GoDam', up=(1, 0, 0), n=4, gay=(0, .08)); [(h.go((.03, -.12, z), (.03, .72*d, z+.05), .16, .03, G, up=(1, 0, 0), n=2), h.go((.03, .72*d, z+.05), (.03, .84*d, z+.058), .16, .03, G, up=(1, 0, 0), thon=(1, .15), n=1)) for z, d in ((1.9, 1),)]; h.go((.03, .1, 1.62), (.02, -.62, 1.48), .15, .03, GC, up=(1, 0, 0), gay=(0, .12)); [h.da_manh((.16*math.cos(a), .16*math.sin(a), .04), (.17, .15, .13)) for a in (.4, 1.7, 3, 4.4, 5.5)]; return h
@mau()
def MuSat(): h = H('MuSat', 70, .1); [h.xoe(P, 20, 'Sat', nhip=lambda a, t: 1+.14*math.cos(2*a)) for P in ([(.175, .03), (.13, .045), (.115, .05), (.113, .12), (.095, .18), (.06, .22), (0, .235)], [(0, .225), (.058, .21), (.092, .172), (.108, .12), (.11, .05), (.125, .038), (.175, .03)])]; h.vai(lambda u, v: (-.13+.26*u, (v-.5)*.02, .05+.198*math.sin(math.pi*(.06+.88*u))**.62), 10, 1, 'Sat', .012); return h
def mui_ten(h, p, d, L=.72, gay=0):
    p, d = np.asarray(p, float), chuan(np.asarray(d, float)); b = chuan(np.cross(d, V3(.3, .5, .8))); c = np.cross(d, b); h.ong([p, p+d*L*(.5 if gay else 1)], .0048, 5, G)
    if not gay:
        for k in range(3): a = TAU*k/3; n = b*math.cos(a)+c*math.sin(a); h.vai(lambda u, v: tuple(p+d*(L-.03-.13*u)+n*(.003+v*.011*min(1, u*4+.2))), 3, 1, '@vai_tho', .0015)
@mau()
def BoTen():
    h = H('BoTen', 71, .05); r = h.r
    with h.o(0, 0, .075, 0, 90, 0): h.xoe([(0, -.3), (.055, -.3), (.068, -.1), (.075, .2), (.07, .2), (.063, -.1), (0, -.28)], 12, '@da', meo=.04); [h.xoe([(.07, z), (.079, z), (.079, z+.02), (.07, z+.02)], 12, '@da') for z in (-.2, .1)]; [mui_ten(h, (h.mau(.035), h.mau(.035), -.25), (h.mau(.05), h.mau(.05), 1)) for _ in range(6)]
    [mui_ten(h, (.3+h.mau(.1), .16+h.mau(.08), .02), (1, h.mau(.7), 0)) for _ in range(3)]; return h
@mau()
def CumTen():
    """tên cắm đất, bãi trận và mặt sạp"""
    h = H('CumTen', 72, .05); r = h.r
    for i in range(7): a, d = r.uniform(0, TAU), r.uniform(.02, .42); mui_ten(h, (d*math.cos(a), d*math.sin(a), -.05), (.38+h.mau(.12), .1+h.mau(.12), 1), .72, i in (2, 5))
    mui_ten(h, (.2, -.4, .012), (.3, 1, .0)); return h
@mau()
def CoRach():
    """cờ hội rách, gốc ở thanh treo, rủ xuống"""
    h = H('CoRach', 73, chay=lambda p: .1+.7*max(0, -p[2]-.9)); h.ong([(.04, -.48, 0), (.04, .48, 0)], .016, 7, G); h.vai(lambda u, v: (.045+.03*math.sin(u*9+v*2)*v, -.42+.84*u, .02-1.6*v), 12, 16, '@vai_xanh', .008, thung=lambda u, v: v > .72+.2*math.sin(u*13)*math.cos(u*5) or math.hypot((u-.3), (v-.45)*1.8) < .1); h.vai(lambda u, v: (.054+.03*math.sin((.42+.16*u)*9+v*1.4)*v*.7, -.42+.84*(.42+.16*u), .0-1.1*v), 3, 12, '@vai_do', .012, thung=lambda u, v: v > .92 and u > .4); return h
@mau(1)
def GiaPhoi():
    """giá phơi: thảo dược hoặc vải"""
    h = H('GiaPhoi', 74); [h.go((x*1.0, y, 0), (-x*.08, y, 1.6), .045, .04, 'GoDam', up=(1, 0, 0)) for x in (-.3, .3) for y in (-.62, .62)]; h.ong([(0, -.74, 1.56), (0, .74, 1.55)], .02, 8, G); r = h.r
    for i in range(7):
        y = -.52+.17*i; L = r.uniform(.28, .44); h.ong([(0, y, 1.57), (0, y, 1.47)], .006, 4, '@day')
        for k in range(8): a = TAU*k/8+i; w = r.uniform(.03, .08); h.ong([(0, y, 1.48), (w*.4*math.cos(a), y+w*.4*math.sin(a), 1.48-L*.5), (w*math.cos(a), y+w*math.sin(a), 1.48-L)], [.006, .012, .004], 4, '@thao_duoc')
    h.va(-.1, .1, -.7, .7, 1.0, 1.58); h.va(-.3, .3, -.66, -.58, 0, 1.0); h.va(-.3, .3, .58, .66, 0, 1.0); return h
@mau()
def LuoiCa():
    h = H('LuoiCa', 75, .05, .5); h.cuc((0, 0, .0), (.5, .42, .24), 18, 7, '@luoi', .24, day=0); h.vai(lambda u, v: (.3+.5*u, -.35+.8*v, .02+.12*(1-u)**2+.02*math.sin(v*12+u*4)), 7, 9, '@luoi', .008); [h.ong([(.5*math.cos(a), .42*math.sin(a), .08), (.5*math.cos(a)+.05, .42*math.sin(a)+.08, .09)], .035, 8, G) for a in (.2, 1.1, 2.3, 3.8, 5.2)]; h.ong([(.75, -.3, .02), (.7, 0, .03), (.78, .2, .02), (.72, .42, .02)], .012, 5, '@day'); return h
@mau()
def ChauThan():
    """giỏ lửa sắt, than nguội"""
    h = H('ChauThan', 76, .3); [h.ong([(.3*math.cos(a), .3*math.sin(a), 0), (.16*math.cos(a), .16*math.sin(a), .5), (.27*math.cos(a), .27*math.sin(a), .92)], .013, 6, 'Sat') for a in np.arange(3)*TAU/3+.4]; [h.ong([(R*math.cos(a), R*math.sin(a), z) for a in np.linspace(0, TAU, 13)], .01, 5, 'Sat', nap=False) for R, z in ((.175, .56), (.225, .72), (.275, .88))]; [h.go((.17*math.cos(a), .17*math.sin(a), .56), (.275*math.cos(a), .275*math.sin(a), .88), .03, .008, 'Sat', up=(math.cos(a), math.sin(a), 0)) for a in np.arange(12)*TAU/12]; h.xoe([(0, .55), (.17, .56)], 12, 'Sat'); h.xoe([(.0, .54), (.172, .55)], 12, 'Sat'); [h.da_manh((h.mau(.12), h.mau(.12), .62+h.r.uniform(0, .14)), (.13, .11, .09), GC) for _ in range(6)]; [h.go((h.mau(.05), h.mau(.05), .68), (.2*math.cos(a), .2*math.sin(a), 1.0), .05, .05, GC, gay=(0, .05)) for a in (.5, 2.4, 4.2)]; return h
@mau()
def TuVa(): h = H('TuVa', 77, .02, .1); P = [(.2*math.cos(a), .2*math.sin(a), .045) for a in np.linspace(-.3, 2.3, 12)]; h.ong(P, [.042, .036, .031, .027, .023, .02, .017, .015, .013, .011, .009, .008], 9, '@sung'); h.ong([P[1], P[2]], [.04, .035], 9, '@dong'); h.ong([(.19, 0, .06), (.05, .02, .012), (-.03, .1, .012), (-.13, .15, .05)], .004, 4, '@da'); return h
# ================= bãi trận
def _khien(h, vo=0):
    R = .42; n = 6; r = h.r
    for i in range(n):
        if vo and i in (4, 5): continue
        y0, y1 = -R+R*2*i/n+.002, -R+R*2*(i+1)/n-.002; c = lambda q: .05*(1-q*q/(R*R)); P = [(math.sqrt(max(.0004, R*R-y*y)), y) for y in np.linspace(y0, y1, 4)]
        if vo and i == 3: P = [(x*(.5+.3*r.random()), y) for x, y in P]
        k = 6; V = [((-1+2*a/k)*x, y, c(math.hypot((-1+2*a/k)*x, y))+z) for z in (0, .012) for a in range(k+1) for x, y in P]; w = 4; o = (k+1)*w; F = []
        for a in range(k):
            for b in range(w-1): q = (a*w+b, (a+1)*w+b, (a+1)*w+b+1, a*w+b+1); F += [tuple(o+x for x in q), q[::-1]]
        bien = [b*w for b in range(k+1)][::-1]; F += [(a*w+w-1, (a+1)*w+w-1, o+(a+1)*w+w-1, o+a*w+w-1)[::-1] for a in range(k)]+[(a*w, (a+1)*w, o+(a+1)*w, o+a*w) for a in range(k)]+[(b, b+1, o+b+1, o+b)[::-1] for b in range(w-1)]+[(k*w+b, k*w+b+1, o+k*w+b+1, o+k*w+b) for b in range(w-1)]; U = [[(V[j][1]/R*.5+.5, V[j][0]/R*.5+.5) for j in f] for f in F]; h.them(V, F, '@son_xanh' if vo else '@son_do', uv=U)
    goc = TAU*(.57 if vo else 1)
    with h.o(0, 0, 0, 0, 0, 170 if vo else 0): h.vai(lambda u, v: ((R+.004-.03*v)*math.cos(goc*u), (R+.004-.03*v)*math.sin(goc*u), .018+.006*v), 26, 1, 'Sat', .014)
    h.xoe([(.1, .055), (.095, .065), (.075, .07), (.06, .1), (.03, .118), (0, .122)], 16, 'Sat'); [h.cuc((.085*math.cos(a), .085*math.sin(a), .068), (.007, .007, .005), 5, 3, 'Sat', 0) for a in np.arange(6)*TAU/6]; h.go((-.3, -.05, -.012), (.3, -.05, -.012), .04, .02, G); h.ong([(-.1, .08, .0), (-.03, .08, -.04), (.06, .08, -.04), (.12, .08, 0)], .012, 5, '@da')
@mau()
def Khien(): h = H('Khien', 78, .05, .5); _khien(h); return h
@mau()
def KhienVo():
    h = H('KhienVo', 79, .25, .5); _khien(h, 1); h.go((-.25, .4, .0), (.2, .47, .01), .13, .012, '@son_xanh', gay=(.05, .12)); return h
@mau()
def Giap():
    """giáp ngực gỉ rỗng, nằm ngửa hơi nghiêng; nhìn vào thấy lòng trống"""
    h = H('Giap', 80, .1, .55); w = lambda t: .155+.045*math.sin(math.pi*(t*.9+.12))
    with h.o(0, 0, .13, 0, 82, 0):
        for sg in (1, -1): d = .13 if sg > 0 else .1; h.vai(lambda u, v: (sg*(-.02-d*math.sin(math.pi*u)**.7)*(1-.25*v), (2*u-1)*w(v)*(1 if sg > 0 else .97), -.25+.5*v-.1*max(0, v-.78)*4*math.sin(math.pi*u)**2), 10, 7, 'Sat', .007, thung=lambda u, v: v > .8 and abs(u-.5) > .33 or (sg > 0 and math.hypot(u-.62, (v-.45)) < .06))
        [h.ong([(.03, sg*.11, .24), (0, sg*.12, .285), (-.04, sg*.11, .24)], .012, 5, '@da') for sg in (-1, 1)]
        for k in range(3): h.vai(lambda u, v: (-(.1+.02*k)*math.sin(math.pi*u)**.7-.02, (2*u-1)*(.165+.012*k), -.24-.055*k-.065*v), 8, 1, 'Sat', .006)
    zmin = min(v[2] for v in h.V); h.V = [[x, y, z-zmin] for x, y, z in h.V]
    for x, y, a in ((.02, .33, 30), (-.32, -.27, 200)):
        with h.o(x, y, .0, 0, 0, a): [h.vai(lambda u, v: (.1*math.cos(math.pi*u)*(1-.12*k), -.07+.05*k+.075*v, .012+(.09-.012*k)*math.sin(math.pi*u)), 7, 1, 'Sat', .006) for k in range(3)]
    with h.o(-.43, .12, .0, 78, 0, 20): h.xoe([(.115, .0), (.12, .1), (.105, .19), (.06, .25), (0, .265)], 12, 'Sat', nhip=lambda a, t: 1+.12*math.cos(2*a)); h.xoe([(0, .255), (.057, .24), (.1, .185), (.114, .1), (.11, .0)], 12, 'Sat', nhip=lambda a, t: 1+.12*math.cos(2*a))
    zmin = min(v[2] for v in h.V); h.V = [[x, y, z-zmin] for x, y, z in h.V]; return h

def main():
    import bpy, time
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    chon = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; f = BC8+'mau_do.json'; os.makedirs(BC8, exist_ok=True); kq = json.load(open(f, encoding='utf-8')) if chon and os.path.exists(f) else {}; loi = []
    for n, g in MAU.items():
        if chon and n not in chon: continue
        t = time.time(); q = xuat(g()); q.update(lon=n in LON, mat=MAT.get(n)); kq[n] = q; han = 8000 if n in LON else 1500
        if q['tam_giac'] > han: loi.append((n, q['tam_giac'], han))
        if (q['ucx'] > 0) != (n in LON): loi.append((n, 'ucx', q['ucx']))
        print('%-12s %5d tg  ucx %d  cao %.2f thap %.3f  %.1fs %s' % (n, q['tam_giac'], q['ucx'], q['cao'], q['thap'], time.time()-t, ' '.join(q['slot'])))
    json.dump(kq, open(f, 'w', encoding='utf-8'), ensure_ascii=False); print('MAU', len(kq), 'tam giac', sum(q['tam_giac'] for q in kq.values())); print('VUOT', loi)
if __name__ == '__main__': main()
