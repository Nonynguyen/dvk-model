# -*- coding: utf-8 -*-
"""D14: dựng dự án Painter cho một bộ nhân vật; dùng lại thao tác giao diện của l13_spp. Giữ painter.lock trước khi gọi.
DVK_TAM=<tạm> <python của SubstancePainterMCP> -B d14_spp.py <bộ> <tao|bake|lop|xuat|mo|dong|het>; RA=<thư mục> đổi chỗ xuất"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); BO, VIEC = sys.argv[1:3]
import l13_spp as S, d14_bo as B, numpy as np
sp91, L = S.sp91, S.L
class _B: pass
b_ = _B(); b_.khoa, b_.TAM, b_.MT, b_.BO = B.khoa, B.TAM, B.MT, {BO: [BO]}
S.B, S.BO, S.TS, S.SPP, S.KE = b_, BO, B.TS(BO), B.SPP(BO), B.TAM+'kenh/'+BO+'_'
RAY = dict(NhaVua=.030, VuongMien=.010, Ngua=.045).get(BO, .030)
def bake():
    d = float(np.load(B.TAM+BO+'.npz')['cheo']); r = RAY/d; t = time.time(); print('bake', sp91.bake(S.TS, B.TAM+BO+'_high.fbx', 11, maps=('Normal', 'WorldSpaceNormal', 'AO', 'Curvature', 'Position'), match_by_name=True, front=r, rear=r, timeout=1500), 'tia %.5f' % r, round(time.time()-t), 's', flush=True); S.cho(); print('luu', sp91.save_as(S.SPP))
S.bake = bake
def xuat(): r = sp91.export(os.environ.get('RA') or B.MT+'textures/LauDai', [S.TS]); print(r); assert len(r['files']) == 3, r
def lop():
    assert S.tt()['path'] == S.SPP, S.tt(); import d14_lop; co = S.nhap(); L.edition(); L.use_set(S.TS); S.xoa(); d14_lop.dung(BO, co, S.lop); print('luu', sp91.save_as(S.SPP), flush=True)
def dong():
    b = S.tt()
    if b['open'] and b['path'] != S.SPP: sys.exit('khong phai du an cua minh: %s' % b)
    if b['dirty']: sp91.save_as(S.SPP)
    sp91.py('import substance_painter.project as p\np.close()')
if __name__ == '__main__':
    if VIEC == 'mo': sp91.py("import substance_painter.project as p\nassert not p.is_open()\np.open(params['p'])", p=S.SPP); S.cho()
    for v in ('tao', 'lop', 'xuat', 'dong') if VIEC == 'het' else (VIEC,):
        if v != 'mo': dict(tao=S.tao, bake=bake, lop=lop, xuat=xuat, dong=dong)[v]()
    print(S.tt())
