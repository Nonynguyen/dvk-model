# -*- coding: utf-8 -*-
"""D13: so FBX mới (fbx/LauDaiHero) với FBX đang dùng: hộp bao, hình, UCX, số tam giác, slot, UV, màu đỉnh.
blender -b --factory-startup --python-exit-code 1 -t 6 -P d13_kiem.py [-- <bộ> ...]   -> painter/laudai/kiem.json. Thoát mã 1 nếu có lưới hỏng."""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.argv = sys.argv[:1]+['--', 'Go', 'khong']
import numpy as np, d13_bo as B, d13_luoi as D
KQ = {}; J = B.BC+'kiem.json'; KQ = json.load(open(J, encoding='utf-8')) if A and os.path.exists(J) else {}
mau_o = lambda P, C: {tuple(p): c for p, c in zip(np.round(P.reshape(-1, 3), 4).tolist(), C.reshape(-1, 4).tolist())}
for m in dict.fromkeys(m for b in (A or B.BO) for m in B.BO[b]):
    if not os.path.exists(B.FBX+m+'.fbx'): print('thieu', m); KQ[m] = dict(dat=False, thieu=True); continue
    a, b = D.nap(B.nguon(m)), D.nap(B.FBX+m+'.fbx'); dt = lambda r, k=slice(None): np.linalg.norm(np.cross(r['V'][r['T'][k]][:, 1]-r['V'][r['T'][k]][:, 0], r['V'][r['T'][k]][:, 2]-r['V'][r['T'][k]][:, 0]), axis=1).sum()/2
    va, vb = a['V'][np.unique(a['T'])], b['V'][np.unique(b['T'])]; hop = 100*max(np.abs(va.min(0)-vb.min(0)).max(), np.abs(va.max(0)-vb.max(0)).max()); from mathutils.kdtree import KDTree
    k = KDTree(len(va)); [k.insert(p, i) for i, p in enumerate(va.tolist())]; k.balance(); lech = 100*max(k.find(p)[2] for p in vb.tolist())
    uc = len(a['ucx']) == len(b['ucx']) and all(x[0] == y[0] and x[1].shape == y[1].shape and np.abs(x[1]-y[1]).max() < 1e-4 for x, y in zip(a['ucx'], b['ucx'])); he = np.array([s.startswith('LdHero') for s in b['S']]); u = b['U'][he]; ca, cb = mau_o(a['V'][a['T']], a['C']), mau_o(b['V'][b['T']], b['C']); mc = np.mean([max(abs(p-q) for p, q in zip(ca[x], cb[x])) for x in cb if x in ca]) if cb else 1; tb = lambda r: (r['C'].mean((0, 1))).round(3).tolist()
    r = dict(ten=b['ten'], tam_giac_cu=len(a['T']), tam_giac=len(b['T']), dien_tich=[round(float(dt(a)), 3), round(float(dt(b)), 3)], lech_hop_cm=round(float(hop), 4), lech_dinh_cm=round(float(lech), 4), ucx=len(b['ucx']), ucx_trung=bool(uc), slot=b['slot'], uv=[round(float(u.min()), 4), round(float(u.max()), 4)], mau_tb=[tb(a), tb(b)]); r['dat'] = bool(b['ten'] == m and hop < .01 and lech < .01 and uc and u.min() >= 0 and u.max() <= 1 and abs(dt(a)-dt(b)) < 2e-3*dt(a) and np.abs(np.subtract(*r['mau_tb'])).max() < .02 and b['slot'][0].startswith('LdHero')); KQ[m] = r; print('DAT ' if r['dat'] else 'HONG', m, r, flush=True)
json.dump(KQ, open(J, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); h = [m for m, r in KQ.items() if not r['dat']]; print('DAT', len(KQ)-len(h), '/', len(KQ), h); sys.exit(1 if h else 0)
