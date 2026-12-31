# -*- coding: utf-8 -*-
"""D13: dựng dự án Painter 9.1.1 cho một bộ đồ lâu đài; dùng lại thao tác giao diện của l13_spp.
DVK_TAM=<tạm> <python của SubstancePainterMCP> -B d13_spp.py <bộ> <tao|bake|lop|xuat|mo|dong|het> ; het = tao + lop + xuat + dong
Phải giữ khóa Painter (thư mục painter.lock) trước khi gọi. Không đè .spp có sẵn, không đụng dự án không phải của mình."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); BO, VIEC = sys.argv[1:3]
import l13_spp as S, d13_bo as B, numpy as np
sp91, L = S.sp91, S.L
S.B, S.BO, S.TS, S.SPP, S.KE = B, BO, B.TS(BO), B.SPP+'LauDai_%s.spp' % BO, B.TAM+'kenh/'+BO+'_'
class _Gio:      # rút ngắn các quãng nghỉ cố định của l13_spp, sp91_layers; vòng chờ 'Painter hết bận' vẫn nguyên
    time = staticmethod(time.time); sleep = staticmethod(lambda t: time.sleep(t*float(os.environ.get('NGHI', .5))))
S.time = L.time = _Gio
RAY = .022      # mét: chạm sâu nhất 11 mm, đinh nhô 6 mm, cạnh bào lùi vài mm
def bake():
    Z = np.load(B.TAM+BO+'.npz'); V = Z['V'].copy(); ten = B.BO[BO]; k = Z['m'][np.searchsorted(np.arange(len(Z['m'])), 0)]; lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for m, d in zip(ten, Z['dich']): q = V[np.unique(Z['T'][Z['m'] == m])]+[0, d, 0]; lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
    d = float(np.linalg.norm(hi-lo)); r = RAY/d; t = time.time(); print('bake', sp91.bake(S.TS, B.TAM+BO+'_high.fbx', 11, maps=('Normal', 'WorldSpaceNormal', 'AO', 'Curvature', 'Position'), match_by_name=True, front=r, rear=r, timeout=1500), 'tia %.5f' % r, round(time.time()-t), 's', flush=True); S.cho(); print('luu', sp91.save_as(S.SPP))
S.bake = bake
_tao = S.tao
def tao(): [os.remove(B.TAM+BO+e) for e in ('_high.assbin', '_low.assbin') if os.path.exists(B.TAM+BO+e)]; _tao()      # Painter giữ bản nạp sẵn cũ của lưới, phải bỏ
S.tao = tao
def xuat():
    while S.B.khoa(): time.sleep(3)      # Unreal đang nhập hay đo: không ghi đè texture lúc này
    r = sp91.export(B.TEX if os.environ.get('RA', '') == '' else os.environ['RA'], [S.TS]); print(r); assert len(r['files']) == 3, r
def lop():
    assert S.tt()['path'] == S.SPP, S.tt(); import d13_lop; co = S.nhap(); L.edition(); L.use_set(S.TS); S.xoa(); d13_lop.dung(BO, co, S.lop); print('luu', sp91.save_as(S.SPP), flush=True)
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
