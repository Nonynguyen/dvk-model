# -*- coding: utf-8 -*-
"""D02: khối thô lâu đài, va chạm thật. blender -b --factory-startup --python-exit-code 1 -P d02_khoi_tho.py
Ghi fbx/LauDaiTho/SM_LauDai_*.fbx, bo-tri/de-xuat/placements_laudai.json, bo-tri/laudai_go.json (vật cũ phải gỡ), kit/reference/thu_laudai.csv.
Bản chi tiết (D04) cùng tên trong fbx/LauDai/ sẽ thay phần nhìn, giữ nguyên va chạm từ hàm va_* ở đây."""
import os, sys, math, json, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from d00_lib import *
TEN = lambda h, k: 'SM_LauDai_Tuong_%s%s%d' % (h, 'm' if k < 0 else '', abs(k))
def va_tuong(h, k):
    o = [hop_tuong(h, k, r) for t in range(6) for r in doan_tuong(t, h, k)]
    if (h, k) in (('v', -22), ('h', 28), ('h', 18), ('v', -8)):      # tháp tây bắc gãy, không lên được: hộp thô
        for a in (range(18, 28, 2) if h == 'v' else range(-22, -8, 2)):
            z = min(thap_cao(*((k, b) if h == 'v' else (b, k))) for b in (a, a+2)); y0 = 24 if (h, k) == ('v', -8) else 14.1
            if z > y0+.3: o.append(hop_tuong(h, k, (a, a+2, L.NG, y0, z)))
    return o
def va_san(t):
    y = L.TANG[t]; o = [hop8(a, b, c, d, y-(L.DAY_SAN if t else 1.), y) for a, b, c, d in san_o(t)]
    if t == 0:
        o += [dai8((0, -.68, 0), (0, -1.7, -.2), 5., .6), dai8((-22.6, 13, 0), (-24.2, 13, -.2), 3.8, .6)]
    return o
def lan_can(p, q, cao=1., day=.12): return dai8((p[0], p[1], p[2]+cao), (q[0], q[1], q[2]+cao), day, cao)
def va_thang(m):
    A, B = L.LAN[m]; T = L.THANG; g = (A[1]+B[0])/2; o = []; top = L.R[m][3]
    for t in range(top):
        y = L.TANG[t]; a, b = sum(A)/2, sum(B)/2; w = A[1]-A[0]+.04; o += [dai8((a, T['v0'], y), (a, T['v1'], y+T['giua']), w, .3), dai8((b, T['v1'], y+T['giua']), (b, T['v0'], y+L.H1), w, .3), hop8(A[0]-.05, B[1]+.05, T['v1'], T['nghi1']+.1, y+T['giua']-.3, y+T['giua'])]
        o += [lan_can((g, T['v0'], y), (g, T['v1'], y+T['giua']), .95), lan_can((g, T['v1'], y+T['giua']), (g, T['v0'], y+L.H1), .95)]
    y = L.TANG[top]; o.append(lan_can((g, T['v0']+.05, y), (g, T['nghi1'], y)) if m == 'td' else lan_can((A[0], T['v0']+.05, y), (g, T['v0']+.05, y))); return o
def va_rieng():
    r = L.RIENG; v = (r['v0']+r['v1'])/2; y = L.TANG[r['tang']]; w = r['v1']-r['v0']; e = r['v1']+.05
    return [dai8((r['u0'], v, y), (r['u1'], v, y+L.H1), w, .3), lan_can((r['u0'], e, y), (r['u1'], e, y+L.H1), .95), lan_can((r['u0']+.15, e, y+L.H1), (r['u1']+.3, e, y+L.H1)), lan_can((r['u0']+.15, r['v0'], y+L.H1), (r['u0']+.15, e, y+L.H1))]
def va_be():
    T = L.THEM; v1 = T['v0']+T['n']*T['bac']; return [dai8((0, T['v0']-.1, 0), (0, v1, L.BE), 2*T['nua'], .3), hop8(-T['nua'], T['nua'], v1, 27.4, -.1, L.BE)]
def va_ngai():
    """ngai gỗ theo ảnh chủ dự án: bệ đá, mặt ngồi cao 0,55, hai tay hộp, lưng cao 4,7"""
    u, v, y = L.NGAI; b = y+.2; return [hop8(-1.2, 1.2, v-.95, v+1.0, y, b), hop8(-.43, .43, v-.32, v+.5, b, b+.52), hop8(-.74, -.43, v-.62, v+.5, b, b+.86), hop8(.43, .74, v-.62, v+.5, b, b+.86), hop8(-.74, .74, v+.46, v+.72, b, b+4.7)]
def va_cot(): return [hop8(u-.55, u+.55, v-.55, v+.55, 0, 14.1 if (u, v) != L.COT_GAY else 2.6) for u, v in L.COT]
def va_ban_cong(): return [lan_can((-7.6, 3.95, L.H1), (7.6, 3.95, L.H1), 1.05, .3)]
def va_mai(m): return [tam8(P, .3) for P in mai_doc(m)]
def va_san_thuong():
    y = 24.; o = []
    for p, q in (((-8.4, -.4), (8.4, -.4)), ((8.4, -.4), (8.4, 28.4)), ((-8.4, 28.4), (8.4, 28.4)), ((-8.4, 8.4), (-8.4, 28.4))): o.append(lan_can((*p, y), (*q, y), 1.25, .6))
    for u, v in ((8, 0), (8, 28), (-8, 28)): o.append(hop8(u-1.5, u+1.5, v-1.5, v+1.5, 24, 28.4))
    # rào quanh lỗ thủng ở ba tầng trên: xà và đá đổ
    for t, u, v, r in L.LO_SAN: o += [lan_can((u-r-.5, v-r-.4, L.TANG[t]), (u+r+.5, v-r-.4, L.TANG[t]), .95, .25), lan_can((u-r-.4, v-r-.4, L.TANG[t]), (u-r-.4, min(27.4, v+r), L.TANG[t]), .95, .25), lan_can((u+r+.4, v-r-.4, L.TANG[t]), (u+r+.4, min(27.4, v+r), L.TANG[t]), .95, .25)]
    return o+[tam8([(-12.9, -.9, 28.7), (-12.9, 8.9, 28.7), (-7.1, 8.9, 28.7), (-7.1, -.9, 28.7)], .3)]
def bo_phan():
    """tên -> (khối va chạm, vật liệu khối thô)"""
    o = {TEN(h, k): (va_tuong(h, k), 'Tho_Da') for h, k in MAT}
    for t in range(6): o['SM_LauDai_San_%d' % t] = (va_san(t), 'Tho_San')
    o.update(SM_LauDai_Thang_tt=(va_thang('tt'), 'Tho_Go'), SM_LauDai_Thang_td=(va_thang('td'), 'Tho_Go'), SM_LauDai_Thang_rieng=(va_rieng(), 'Tho_Go'), SM_LauDai_Be=(va_be(), 'Tho_Da'), SM_NgaiVang=(va_ngai(), 'Tho_Vach'), SM_LauDai_Cot=(va_cot(), 'Tho_Da'), SM_LauDai_BanCong=(va_ban_cong(), 'Tho_Go'), SM_LauDai_SanThuong=(va_san_thuong(), 'Tho_Da'))
    for m in MAI: o['SM_LauDai_Mai_'+m[0]] = (va_mai(m), 'Tho_Mai')
    return o
def main():
    os.makedirs(FBX+'LauDaiTho', exist_ok=True); bc, ds = {}, []
    for ten, (kh, vl) in bo_phan().items():
        m = Luoi(ten); [m.khoi(P, vl) for P in kh]
        if ten == 'SM_LauDai_Be': m.hop(-L.THAM[0], L.THAM[0], L.THAM[1], L.THEM['v0'], 0, .02, 'Tho_Gach', cham=False)
        bc[ten] = xuat(m, 'LauDaiTho'); ds.append(dat(ten, nhom='vo'))
    json.dump(ds, open(BT+'de-xuat/placements_laudai.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    C = json.load(open(BT+'placements_castle.json', encoding='utf-8')); json.dump([dict(asset=p['asset'], x=p['x'], y=p['y']) for p in C if p.get('group') in ('court_block', 'keep')], open(BT+'laudai_go.json', 'w', encoding='utf-8'), indent=1)
    with open(DVK+'/kit/reference/thu_laudai.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['ten', 'x', 'y', 'z', 'viec', 'nhin_x', 'nhin_y', 'nhin_z'])
        for ten, u, v, y, viec, nh in L.duong(): p = L.dao(u, v, L.DAT-L.SAN if y is None else y); q = [round(c*100) for c in L.dao(*nh)] if nh else ['']*3; w.writerow([ten, *[round(c*100) for c in p], viec, *q])
    o = DVK+'/kit/reports/LAU_DAI/D02'; os.makedirs(o, exist_ok=True); json.dump(bc, open(o+'/khoi_tho.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KHOI', len(bc), 'luoi', sum(b['ucx'] for b in bc.values()), 'ucx'); [print(n, b['ucx'], b['hop']) for n, b in bc.items()]
if __name__ == '__main__': main()
