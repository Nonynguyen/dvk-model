# -*- coding: utf-8 -*-
"""L09: tính điểm đậu, vòng lượn, đường chuột từ khối của l02_khoi_tho.py. python l09_diem.py -> fbx/Fauna/fauna_diem.json và ảnh sơ đồ. Chạy lại khi bố cục hay nhà đổi.
Đơn vị cm Unreal. dan: ten, loai, tam (tâm vòng lượn), ban_kinh, cao (biên độ cao thấp), so_con, diem [x, y, z, hướng độ]. Với chuột, diem là các mốc của đường chạy, hai đầu là hang."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, l02_khoi_tho as T
L = T.L; RA = T.DVK+'/models/moi-truong/fbx/Fauna'; F6 = T.F6
def nha(ma): b = L.nha(ma); g = L.luoi_nha(b); b['san'] = float(L.cao(g[:, 0], g[:, 1]).max())+.15; k, _ = T.CT[ma](b); return b, k.ds
def ra(b, p, h=None): q = T.the_gioi(b, p[0], p[2]); return [round(float(q[0])*100, 1), round(float(q[1])*100, 1), round((b['san']+p[1])*100, 1), round(h if h is not None else b['az']+(0 if b['trong'] else 180), 1)]
def cat(ds, p, q, cham=True):
    """Đoạn p-q có đi vào khối nào không (khối lồi, thử từng mặt)."""
    p, q = np.array(p, float), np.array(q, float)
    for P, m, c, t in ds:
        if cham and not c: continue
        a0, a1 = 0., 1.; c0 = P.mean(0); ok = True
        for f in F6:
            n = np.cross(P[f[1]]-P[f[0]], P[f[2]]-P[f[0]]); l = np.linalg.norm(n)
            if l < 1e-9: continue
            n = n/l; o = P[f[0]]; n = n if n@(c0-o) < 0 else -n; d0, d1 = n@(p-o), n@(q-o)
            if d0 > 0 and d1 > 0: ok = False; break
            if d0*d1 < 0: t_ = d0/(d0-d1); a0, a1 = (max(a0, t_), a1) if d0 > 0 else (a0, min(a1, t_))
        if ok and a0 <= a1: return True
    return False
def dinh_nha(ma, n, thap=2.5, cach=.7):
    """Đỉnh cao nhất, bằng phẳng, thoáng phía trên."""
    b, ds = nha(ma); u = []
    for P, m, c, t in ds:
        if not (c and t): continue
        y = P[:, 1].max(); tr = P[P[:, 1] > y-.02]
        if len(tr) == 4 and y > thap and min(np.ptp(P[:, 0]), np.ptp(P[:, 2])) >= .11: u.append((y, tr[:, 0].mean(), tr[:, 2].mean()))
    ra_ = []
    for y, x, z in sorted(u, reverse=True):
        if all(math.dist((x, y, z), q) > cach for q in ra_) and not cat(ds, (x, y+.05, z), (x, y+3, z), False) and not any(cat(ds, (x, y+.18, z), (x+dx, y+.18, z+dz), False) for dx, dz in ((.3, 0), (-.3, 0), (0, .3), (0, -.3))): ra_.append((x, y, z))
        if len(ra_) == n: break
    r = np.random.default_rng(len(ma)+n); return b, [ra(b, p, r.uniform(0, 360)) for p in ra_]
def treo(ma, n):
    """Mặt dưới các xà mái, chỗ treo cách sàn trên 2,6 m, bên dưới thoáng."""
    b, ds = nha(ma); u = []; r = np.random.default_rng(5)
    for P, m, c, t in ds:
        if m != 'Mai' or not t: continue
        A, B = P[:4], P[4:]
        for k in (.3, .5, .7, .8, .87, .94):
            a = A[np.argsort(A[:, 1])[:2]].mean(0); e = B[np.argsort(B[:, 1])[:2]].mean(0); p = a*(1-k)+e*k
            if p[1] > 2.6 and abs(p[0]) < b['w']/2-.8 and abs(p[2]) < b['d']/2-.8 and not cat(ds, p-[0, .02, 0], p-[0, 1.2, 0], False): u.append(p)
    r.shuffle(u); ra_ = []
    for p in u:
        if all(np.linalg.norm(p-q) > .45 for q in ra_): ra_.append(p)
        if len(ra_) == n: break
    return b, [ra(b, p, r.uniform(0, 360)) for p in ra_]
def duong(ma, P, y=.02):
    b, ds = nha(ma); loi = []
    for a, c in zip(P, P[1:]):
        if cat(ds, (a[0], .06, a[1]), (c[0], .06, c[1])): loi.append((ma, a, c))
        for k in np.linspace(0, 1, 9):
            x, z = a[0]*(1-k)+c[0]*k, a[1]*(1-k)+c[1]*k
            if not cat(ds, (x, .06, z), (x, -.4, z)): loi.append((ma, 'không có sàn', round(x, 2), round(z, 2)))
    return b, [ra(b, (x, y, z), 0) for x, z in P], loi
def main():
    D, loi = [], []; tb = lambda d, up: [round(float(np.mean([p[i] for p in d])), 1) for i in (0, 1)]+[round(max(p[2] for p in d)+up, 1)]
    for ma, n in (('hiephoi', 3), ('nguyen', 3), ('quanruou', 2)): b, d = dinh_nha(ma, n*3); D.append(dict(ten='qua_'+ma, loai='qua', tam=tb(d, 700), ban_kinh=1400, cao=300, so_con=n, diem=d)); len(d) < n+1 and loi.append(('ít điểm đậu', ma, len(d)))
    BT = json.load(open(T.DVK+'/pipeline/lang/bai_tran.json', encoding='utf-8')); cao_ = dict(chong=1.4, xe=.95, rao=.9)      # bãi trận: đậu trên vật rồi C++ tự hạ xuống mặt thật
    xa = [q for q in BT if q[0] in ('xe', 'rao') and q[1] < -25 and q[2] > 130]+[q for q in BT if q[0] in ('khien', 'giap') and 150 < q[2] < 200][:5]; gan = [q for q in BT if q[0] == 'chong']
    for ten, qs in (('qua_bai_tran', xa), ('qua_coc_chong', gan)): d = [[round(q[1]*100, 1), round(q[2]*100, 1), round((float(L.cao(q[1], q[2]))+cao_.get(q[0], .12))*100, 1), round((q[3]*37) % 360, 1)] for q in qs]; D.append(dict(ten=ten, loai='qua', tam=tb(d, 1100), ban_kinh=1600, cao=350, so_con=3, diem=d))
    noi, bo, goc, dau = L.ben(); u = (dau-goc)/np.linalg.norm(dau-goc); n = np.array([-u[1], u[0]]); r = L.CAU_TAU['rong']/2; dl = L.CAU_TAU['lui']+L.CAU_TAU['dai']; coc = [(2+i*(dl-2.4)/8, x) for i in range(4, 9) for x in (-r+.1, r-.1) if (i+(x > 0)) % 3]      # cùng công thức cọc trong l02 cautau()
    d = [[*(round(float(v)*100, 1) for v in goc+u*z+n*x), round((L.CAU_TAU['san']+.9)*100, 1), round((i*83) % 360, 1)] for i, (z, x) in enumerate(coc)]; D.append(dict(ten='mong_cau_tau', loai='mong_bien', tam=[*(round(float(v)*100, 1) for v in dau+u*4), 1300], ban_kinh=2400, cao=350, so_con=3, diem=d)); D.append(dict(ten='mong_khe_bien', loai='mong_bien', tam=[*(round(float(v)*100, 1) for v in dau+u*22-n*6), 1900], ban_kinh=3600, cao=600, so_con=5, diem=[]))
    for ma, so, P in (('kho', 4, [(-7.2, 2.9), (-7.25, -4.45), (-4, -4.45), (2, -4.45), (7.2, -4.45)]), ('quanruou', 3, [(1.1, 3.75), (-1.2, 3.75), (-5.95, 3.75), (-5.95, -1.8)]), ('quanan', 3, [(-6.05, 3.3), (-2, 3.3), (2, 3.3), (6.05, 3.3)])): b, d, l = duong(ma, P); loi += l; D.append(dict(ten='chuot_'+('cho' if ma == 'quanan' else ma), loai='chuot', tam=tb(d, 0), ban_kinh=0, cao=0, so_con=so, diem=d))
    for ma, so in (('nguyen', 5), ('kho', 3)): b, d = treo(ma, so+2); D.append(dict(ten='doi_'+ma, loai='doi', tam=[*tb(d, 0)[:2], round((b['san']+b['cao']+2)*100, 1)], ban_kinh=800, cao=200, so_con=so, diem=d)); len(d) < so and loi.append(('ít chỗ treo', ma, len(d)))
    json.dump(dict(_doc='Sinh từ l09_diem.py, cm Unreal', dan=D), open(RA+'/fauna_diem.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('tong', sum(q['so_con'] for q in D)); [print(q['ten'], q['so_con'], 'con', len(q['diem']), 'diem', q['tam']) for q in D]; print('LOI', loi)
    from PIL import Image, ImageDraw, ImageFont
    W, Hh, tl = 1600, 1000, 4.3; X = lambda y: 60+(y/100+20)*tl; Y = lambda x: 60+(115-x/100)*tl; im = Image.new('RGB', (W, Hh), (236, 232, 222)); g = ImageDraw.Draw(im); f = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 20); mau = dict(qua=(25, 25, 28), mong_bien=(40, 110, 170), chuot=(150, 80, 30), doi=(120, 40, 120))
    for m in L.NHA: b = L.nha(m[0]); g.polygon([(X(p[1]*100), Y(p[0]*100)) for p in (b['tam']+b['t']*i*b['w']/2+b['f']*j*b['d']/2 for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1)))], fill=(190, 176, 150), outline=(110, 98, 80))
    pv = [(X(p[1]*100), Y(p[0]*100)) for p in L.min_(L.PHO)]; g.line(pv, fill=(170, 160, 145), width=9)
    for q in D:
        c = mau[q['loai']]; R = q['ban_kinh']/100*tl; x, y = X(q['tam'][1]), Y(q['tam'][0])
        if R: g.ellipse((x-R, y-R, x+R, y+R), outline=c, width=2)
        if q['loai'] == 'chuot': g.line([(X(p[1]), Y(p[0])) for p in q['diem']], fill=c, width=4)
        for p in q['diem']: g.ellipse((X(p[1])-3, Y(p[0])-3, X(p[1])+3, Y(p[0])+3), fill=c)
        g.text((x+8, y-R-24 if R else y+10), '%s: %d con' % (dict(qua='Quạ', mong_bien='Mòng biển', chuot='Chuột', doi='Dơi')[q['loai']], q['so_con']), fill=c, font=f)
    g.text((60, 18), 'Chỗ đậu (chấm), vòng lượn và đường chuột chạy. Bắc ở trên, biển ở bên phải.', fill=(30, 30, 30), font=f); im.save(T.DVK+'/kit/reports/LANG/L09/so_do.png')
    return bool(loi)
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())
