# -*- coding: utf-8 -*-
"""L13: kiểm từ FBX đã xuất, so với bản cũ. blender -b --factory-startup -t 6 -P l13_kiem.py    -> painter/kiem.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l13_bo as B, bpy, numpy as np
def nap(f):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for q in list(bpy.data.materials): bpy.data.materials.remove(q)
    bpy.ops.import_scene.fbx(filepath=f); r = dict(ucx=[])
    for o in bpy.data.objects:
        V = np.array([o.matrix_world@v.co for v in o.data.vertices])
        if o.name.startswith('UCX'): r['ucx'].append((o.name, V))
        else: o.data.calc_loop_triangles(); r.update(ten=o.name, V=V, tg=len(o.data.loop_triangles), slot=[m.name for m in o.data.materials], uv=np.array([u.uv for u in o.data.uv_layers[0].data]), lt=np.array([t.loops for t in o.data.loop_triangles]), col=np.array([c.color for c in o.data.color_attributes[0].data]))
    r['ucx'].sort(key=lambda x: x[0]); return r
KQ = {}
for m, bo in B.MON.items():
    f = B.FBX+B.ten(m)+'.fbx'
    if not os.path.exists(f): continue
    a, b = nap(B.MT+'fbx/VillageProps/%s.fbx' % B.ten(m)), nap(f); hop = max(np.abs(a['V'].min(0)-b['V'].min(0)).max(), np.abs(a['V'].max(0)-b['V'].max(0)).max())*100
    uc = len(a['ucx']) == len(b['ucx']) and all(x[0] == y[0] and len(x[1]) == len(y[1]) and max(np.linalg.norm(y[1]-p, axis=1).min() for p in x[1]) < 1e-4 for x, y in zip(a['ucx'], b['ucx']))
    # bao lồi: độ lệch hàm tựa giữa bản cũ và mới theo 400 hướng
    D = np.random.default_rng(0).normal(size=(400, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; tua = lambda V: (V@D.T).max(0); bl = round(float(np.abs(tua(a['V'])-tua(b['V'])).max()*100), 3)
    q = b['uv'][b['lt']]; han = 8000 if m in B.LON else 1500; KQ[m] = dict(bo=bo, ten=b['ten'], tam_giac_cu=a['tg'], tam_giac=b['tg'], han=han, lech_hop_bao_cm=round(float(hop), 3), lech_bao_loi_cm=bl, ucx=len(b['ucx']), ucx_trung=bool(uc), slot=b['slot'], uv=[round(float(q.min()), 4), round(float(q.max()), 4)], mau_dinh=[[round(float(b['col'][:, i].min()), 2), round(float(b['col'][:, i].max()), 2)] for i in range(4)], dat=bool(hop <= .5 and bl <= .5 and uc and b['tg'] <= han and b['ten'] == B.ten(m) and b['slot'] == ['M_LangHero'+bo] and q.min() >= 0 and q.max() <= 1)); print(m, KQ[m])
json.dump(KQ, open(B.BC+'kiem.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('DAT', sum(k['dat'] for k in KQ.values()), '/', len(KQ))
