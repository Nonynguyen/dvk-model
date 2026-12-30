# -*- coding: utf-8 -*-
"""L06: bỏ cỏ trong nhà, trên phố, chợ, lối giếng, đường bến, nền khu hội; thêm cỏ dại thưa ở mép nhà và khe đường. python l06_co.py (chỉ cần numpy)
Đọc bo-tri/placements_grass.json (KHÔNG ghi đè), ghi bo-tri/de-xuat/placements_grass.json và kit/reports/LANG/L06/co.json.
Chạy lại sau a16_grassclear.py hay khi bố cục đổi."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, l06_pho as S
L = S.L
BO_NHA = 1.0; BO_DUONG = .10          # cụm cách tường dưới 1 m bị bỏ (như bo_cuc.kiem); trên đường bỏ tới quá mép 10 cm; sau đó cỏ dại thưa trồng lại
def trong_nha(P):
    d = np.min([L.cach(P, L.nha(n[0])) for n in L.NHA], axis=0); return d
def main():
    co = L.doc('grass'); P = L.xy(co); dn = trong_nha(P); _, dd = S.do_phu(P); dg = np.hypot(*(P-L.GIENG).T); nha = dn < BO_NHA; duong = (dd < BO_DUONG) & ~nha; gieng = (dg < 1.6) & ~nha & ~duong; bo = nha | duong | gieng; giu = [p for p, b in zip(co, bo) if not b]
    noi, bo_, goc, dau = L.ben(); r = np.random.default_rng(66); moi = []
    def them(p, ten, s, nhom):
        z = float(L.cao(*p)); e = .3; gx, gy = [(float(L.cao(p[0]+a, p[1]+b))-float(L.cao(p[0]-a, p[1]-b)))/2/e for a, b in ((e, 0), (0, e))]
        moi.append(dict(asset=ten, x=round(p[0]*100, 1), y=round(p[1]*100, 1), z=round(z*100-1.5-6*math.hypot(gx, gy)*s, 1), yaw=round(float(r.uniform(0, 360)), 1), pitch=0, roll=0, scale=round(float(s), 3), group=nhom, collide=False))
    xa = lambda p, k: not moi or min(math.hypot(m['x']/100-p[0], m['y']/100-p[1]) for m in moi[-160:]) > k
    # 1. mép nhà: ngoài tường 6..55 cm, mọc thành đám theo nhiễu, chừa lối cửa giữa mặt tiền
    for n in L.NHA:
        b = L.nha(n[0]); cv = 2*(b['w']+b['d'])
        for _ in range(int(cv*3.0)):
            s = r.uniform(0, cv); o = .06+.5*r.random()**1.7; w, d = b['w'], b['d']
            if s < w: q = (s-w/2, d/2+o)
            elif s < w+d: q = (w/2+o, s-w-d/2)
            elif s < 2*w+d: q = (s-w-d-w/2, -d/2-o)
            else: q = (-w/2-o, s-2*w-d-d/2)
            if q[1] > 0 and abs(q[0]) < 1.3 and q[1] > d/2-.1: continue
            p = b['tam']+b['t']*q[0]+b['f']*q[1]
            if S.nhieu(*p, 2.2, 31) < .46 or trong_nha(p)[0] < .05 or S.do_phu(p)[0][0] > .75 or not xa(p, .16): continue
            u = r.random(); them(p, 'SM_Fern_A' if u < .10 else 'SM_Grass_C' if u < .5 else 'SM_Grass_A' if u < .8 else 'SM_Grass_B', r.uniform(.22, .42) if u < .10 else r.uniform(.40, .82), 'lang_mep_nha')
    # 2. khe đường: cỏ thấp, dày ở mép, thưa dần vào lòng đường, tránh hai vệt bánh xe
    V = S.H['V']; lo, hi = np.array([-75., 0.]), np.array([90., 100.])
    U = np.vstack([r.uniform(lo, hi, (60000, 2)), S.H['ben'][2]+r.random((9000, 1))*(goc-S.H['ben'][2])+r.uniform(-3, 3, (9000, 2))]); A, d = S.do_phu(U); dv = S.cach_duong(U, V)[0]; dc = np.hypot(*(U-S.H['cho']).T); n1 = S.nhieu(U[:, 0], U[:, 1], 2.4, 41); n2 = S.nhieu(U[:, 0], U[:, 1], .9, 42)
    xs = np.where(d < .25, S.ss(-1.7, .1, d)*.30+.035, 0)*S.ss(.45, .75, .6*n1+.4*n2)*np.where((abs(dv-.78) < .3) & (dv < 2.5), .15, 1)*np.where(dc < 3, .3, 1)
    for p, k, dd_, x in zip(U, r.random(len(U)), d, xs):
        if k < x and trong_nha(p)[0] > .1 and math.hypot(*(p-L.GIENG)) > 1.5 and xa(p, .22): them(p, ('SM_Grass_A', 'SM_Grass_C', 'SM_Grass_B')[int(r.choice(3, p=[.5, .35, .15]))], r.uniform(.20, .36) if dd_ < -.8 else r.uniform(.30, .58), 'lang_khe_duong')
    ra = giu+moi; f = S.MT+'/bo-tri/de-xuat/placements_grass.json'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8', newline='\n').write(json.dumps(ra, indent=0))
    # kiểm lại trên tệp đã ghi
    K = json.load(open(f, encoding='utf-8')); Q = L.xy(K); z = np.array([p['z'] for p in K]); lz = z-L.cao(Q[:, 0], Q[:, 1])*100; m = np.array([p['group'].startswith('lang_') for p in K]); kq = dict(goc=len(co), bo=int(bo.sum()), bo_trong_nha=int(nha.sum()), bo_tren_duong=int(duong.sum()), bo_quanh_gieng=int(gieng.sum()), them_mep_nha=sum(p['group'] == 'lang_mep_nha' for p in moi), them_khe_duong=sum(p['group'] == 'lang_khe_duong' for p in moi), cuoi=len(K),
        con_trong_nha=int((trong_nha(Q) <= 0).sum()), co_cu_con_trong_long_duong=int((S.do_phu(Q[~m])[1] < BO_DUONG).sum()), co_moi_chon_cm=[round(float(lz[m].min()), 1), round(float(lz[m].max()), 1)], co_moi_scale_max=max(p['scale'] for p in moi)); os.makedirs(S.RP, exist_ok=True); json.dump(kq, open(S.RP+'/co.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(kq)
if __name__ == '__main__': main()
