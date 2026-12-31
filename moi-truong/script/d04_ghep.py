# -*- coding: utf-8 -*-
"""D04: npz tường đá -> fbx/LauDai/SM_LauDai_Tuong_*.fbx. Mảnh đầu của mỗi mặt tường mang toàn bộ va chạm của mặt đó (từ d02_khoi_tho.va_tuong), các mảnh _B, _C chỉ để nhìn.
blender -b --factory-startup --python-exit-code 1 -P d04_ghep.py -- <thư mục npz> [tên...]"""
import os, sys, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from d00_lib import *; import d02_khoi_tho as D2
a = sys.argv[sys.argv.index('--')+1:]; VL = ['Masonry', 'CastleTrim', 'Rock']; VA = {D2.TEN(h, k): (h, k) for h, k in MAT}; bc = {}
for f in sorted(glob.glob(a[0]+'/SM_LauDai_Tuong*.npz')):
    ten = os.path.basename(f)[:-4]
    if a[1:] and ten not in a[1:]: continue
    d = np.load(f); m = Luoi(ten); m.goc_sac = 58; co = sorted(set(d['M'].tolist())); m.them(d['V'], d['T'], d['UV'], np.array([m.vl(VL[i]) for i in range(max(co)+1)])[d['M'].astype(int)], d['C']); m.ucx = D2.va_tuong(*VA[ten]) if ten in VA else []; bc[ten] = xuat(m); print('GHEP', ten, bc[ten]['tam_giac'], bc[ten]['ucx'], flush=True)
o = DVK+'/kit/reports/LAU_DAI/D04'; os.makedirs(o, exist_ok=True); json.dump(bc, open(o+'/tuong.json', 'w'), indent=1); thieu = [n for n in VA if not a[1:] and n not in bc]; qua = [n for n, b in bc.items() if b['tam_giac'] > 80000]; print('XONG', len(bc), 'thieu', thieu, 'qua 80k', qua, 'tong', sum(b['tam_giac'] for b in bc.values()))
