# -*- coding: utf-8 -*-
"""Đối chiếu FBX L04/L05: nhập lại từng tệp, so UCX và hộp bao va chạm với l02 (công thức hiện tại), đếm tam giác, slot, UV, màu đỉnh.
blender -b --factory-startup -t 6 --python-exit-code 1 -P l04_kiem.py      ghi kit/reports/LANG/L04/kiem/fbx.json"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np
from l04_bo import *
import l04_nha as N, l04_dang
sys.stdout.reconfigure(encoding='utf-8'); kq, loi = {}, []
def goc(o): return np.array([o.matrix_world@v.co for v in o.data.vertices])
for ma in list(T.CT)+list(l04_dang.LE):
    if ma in T.CT: b, k, d = cong_thuc(ma); s = 1 if b['trong'] else -1; ten = 'SM_Lang_'+k.ten
    else: k = {'sap_b': T.sap, 'sap_c': T.sap}.get(ma) or getattr(T, ma); k = k(); s = 1; ten = 'SM_Lang_'+k.ten+{'sap_b': '_B', 'sap_c': '_C'}.get(ma, '')
    f = N.FBX+'/'+ten+'.fbx'; bpy.ops.wm.read_factory_settings(use_empty=True)
    if not os.path.exists(f): loi.append(ma+' thiếu FBX'); continue
    bpy.ops.import_scene.fbx(filepath=f); O = [o for o in bpy.data.objects if o.type == 'MESH']; u = sorted((o for o in O if o.name.startswith('UCX_'+ten+'_')), key=lambda o: o.name); m = [o for o in O if o.name == ten]; UP = [q[0] for q in k.ds if q[2]]; er = []
    if len(m) != 1: loi.append(ma+' không có đúng một lưới chính'); continue
    m = m[0]; m.data.calc_loop_triangles(); tg = len(m.data.loop_triangles); lech = 0.
    if len(u) != len(UP): er.append('số UCX %d khác %d' % (len(u), len(UP)))
    else:
        for o, P in zip(u, UP): A, Q = goc(o), np.column_stack([P[:, 2], -s*P[:, 0], P[:, 1]]); lech = max(lech, float(abs(A.min(0)-Q.min(0)).max()), float(abs(A.max(0)-Q.max(0)).max()))
        if lech > .002: er.append('UCX lệch %.4f m' % lech)
    V = goc(m); A = np.vstack([np.column_stack([P[:, 2], -s*P[:, 0], P[:, 1]]) for P in UP]); ca = m.data.color_attributes
    if tg > 80000: er.append('quá 80.000 tam giác: %d' % tg)
    if len(ca) != 1 or not m.data.uv_layers: er.append('thiếu màu đỉnh hoặc UV')
    if not np.isfinite(V).all(): er.append('đỉnh hỏng')
    if any(not (q and q.name.split('.')[0].replace('M_Lang', '') in N.BO) for q in m.data.materials): er.append('slot lạ')
    kq[ma] = dict(ten=ten, tam_giac=tg, ucx=len(u), ucx_l02=len(UP), ucx_lech_m=round(lech, 4), hop_bao=[V.min(0).round(2).tolist(), V.max(0).round(2).tolist()], hop_bao_ucx=[A.min(0).round(2).tolist(), A.max(0).round(2).tolist()], slot=[q.name for q in m.data.materials], mb=round(os.path.getsize(f)/1e6, 1), loi=er); loi += [ma+' '+e for e in er]; print('FBX', ma, tg, len(u), len(UP), round(lech, 4), er, flush=True)
json.dump(dict(nha=kq, loi=loi), open(N.BC+'/fbx.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('LOI', loi)
