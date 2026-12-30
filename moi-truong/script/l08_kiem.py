# -*- coding: utf-8 -*-
"""L07, L08: kiểm đồ đã đặt bằng FBX thật. blender -b --factory-startup -t 6 --python-exit-code 1 -P l08_kiem.py -- do|tran [--ghi]
Đo: chìm/lơ lửng (mm so với mặt đỡ), đè nhau, đè tường, chắn đường đi thử 1,6 m, lấn lòng phố và lòng đường bến, cao quá 3 m trong khe nhìn biển, đếm theo nơi. Có lỗi thì thoát mã 1."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l08_goc import *
import bpy, collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; W = A[0]; ds = doc(DX+'placements_lang_%s.json' % W); LK = {}
def luoi(ten):
    """tam giác của FBX, hệ UE mét"""
    if ten in LK: return LK[ten]
    p = next(DVK+'/models/moi-truong/fbx/%s/%s.fbx' % (d, ten) for d in ('VillageProps', 'Weapons', 'Village') if os.path.exists(DVK+'/models/moi-truong/fbx/%s/%s.fbx' % (d, ten))); cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); r = None
    for o in [o for o in bpy.data.objects if o not in cu]:
        if o.type == 'MESH' and not o.name.startswith('UCX') and r is None: me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.array([x.co[:] for x in me.vertices])@M[:3, :3].T+M[:3, 3]; r = (v*[1, -1, 1], [tuple(t.vertices) for t in me.loop_triangles])
        bpy.data.objects.remove(o)
    LK[ten] = r; return r
TRUC = np.array([(math.cos(a)*math.cos(t), math.sin(a)*math.cos(t), math.sin(t)) for t in np.radians([0, 20, 45, 70, 90]) for a in np.radians(range(0, 180, 10))]+[(math.cos(a)*math.cos(t), math.sin(a)*math.cos(t), -math.sin(t)) for t in np.radians([20, 45, 70]) for a in np.radians(range(0, 180, 10))])
def xuyen(P, Q, them=()):
    """độ xuyên nhỏ nhất của hai bao lồi, mét; <= 0 là tách nhau"""
    T = np.vstack([TRUC, *them]) if len(them) else TRUC; a, b = P@T.T, Q@T.T; return float(np.minimum(a.max(0)-b.min(0), b.max(0)-a.min(0)).min())
KH = khoi_the_gioi(); kv, kf, ks = [], [], []
def truc_khoi(P): return np.array([chuan(np.cross(P[f[1]]-P[f[0]], P[f[2]]-P[f[0]])) for f in F6])
for i, (P, ten, cham) in enumerate(KH): o = len(kv); kv += P.tolist(); kf += [tuple(o+j for j in f) for f in F6]; ks += [i]*6
BK = BVHTree.FromPolygons(kv, kf); BD = bvh_dat(); KC = np.array([P.mean(0) for P, _, _ in KH]); KR = np.array([np.linalg.norm(P-P.mean(0), axis=1).max() for P, _, _ in KH])
TG = []; BV = []
for p in ds: v, f = luoi(p['asset']); M, o = ma_tran(p); w = v@M.T+o; TG.append(w); BV.append(BVHTree.FromPolygons(w.tolist(), f))
HU = [np.array(w)[sorted(set((w@TRUC.T).argmax(0).tolist()+(w@TRUC.T).argmin(0).tolist()))] for w in TG]; CT_ = np.array([w.mean(0) for w in TG]); RR = np.array([np.linalg.norm(w-w.mean(0), axis=1).max() for w in TG]); loi = collections.defaultdict(list); T = lambda i: '%d %s/%s' % (i, ds[i]['group'], ds[i]['asset'].replace('SM_LangDo_', '').replace('SM_', ''))
CHON = ('CumTen', 'BienDuong', 'Sword', 'Spear', 'Chong', 'CoTran', 'Thuyen', 'RaoChan'); hg = []
for i, p in enumerate(ds):
    w = TG[i]
    # 1. chìm, lơ lửng: đỉnh thấp nhất theo từng ô 12 cm so với mặt đỡ ngay dưới
    if p.get('tua') != 'treo':
        o = np.round(w[:, :2]/.12).astype(int); d = {}
        for j in np.argsort(w[:, 2]): d.setdefault(tuple(o[j]), j)
        kc = []
        for j in d.values():
            q = Vector(w[j]); s = q+Vector((0, 0, .25)); h = [BD.ray_cast(s, (0, 0, -1), 3)[0], BK.ray_cast(s, (0, 0, -1), 3)[0]]
            if p.get('tua') in ('do', 'sap'): h += [BV[k].ray_cast(q+Vector((0, 0, .02)), (0, 0, -1), 3)[0] for k in np.where(np.linalg.norm(CT_-CT_[i], axis=1) < RR+RR[i])[0] if k != i]; h = [x for x in h if x is None or x.z <= q.z+.03] if p.get('tua') == 'do' else h
            z = max([x.z for x in h if x is not None], default=None)
            if z is not None: kc.append(q.z-z)
        k = min(kc) if kc else 9; hg.append(k*1000); ch = any(c in p['asset'] for c in CHON)
        if k > .012: loi['lơ lửng'].append((T(i), round(k*1000)))
        if k < (-.08 if p.get('tua') == 'dat' else -.22 if p.get('tua') == 'cam' else -.015) and not ch: loi['chìm'].append((T(i), round(k*1000)))
    else:
        k = BK.find_nearest(Vector(V3(p['x'], p['y'], p['z'])/100))[3]
        if k > .06: loi['treo xa tường'].append((T(i), round(k*1000)))
    # 2. đè tường
    for j in np.where(np.linalg.norm(KC-CT_[i], axis=1) < KR+RR[i])[0]:
        P, ten, cham = KH[j]; x = xuyen(HU[i], P, (truc_khoi(P),))
        if x > .03 and 'CumTen' not in p['asset'] and not (p.get('tua') == 'treo' and x < .06):
            f = [tuple(q) for q in F6]; b = BVHTree.FromPolygons(P.tolist(), f); c = CT_[i]; trong = all(((c-P.mean(0))@n)*np.sign((P[F6[e][0]]-P.mean(0))@n) < abs((P[F6[e][0]]-P.mean(0))@n) for e, n in enumerate(truc_khoi(P)))
            if b.overlap(BV[i]) or trong: loi['đè khối nhà'].append((T(i), ten, round(x*100, 1)))
    # 3. đè nhau
    for j in np.where(np.linalg.norm(CT_-CT_[i], axis=1) < RR+RR[i])[0]:
        if j <= i: continue
        x = xuyen(HU[i], HU[j])
        if x > .025 and BV[i].overlap(BV[j]) and not any(c in ds[k]['asset'] for k in (i, j) for c in ('CumTen',)): loi['đè nhau'].append((T(i), T(j), round(x*100, 1)))
    # 4. đường đi thử, lòng phố
    D = day_bao(HU[i])
    for a, b, r, ten in (duong_thu() if i == 0 else DT): 
        if i == 0: DT = duong_thu()
        if np.linalg.norm((a+b)[:2]/2-CT_[i][:2]) > np.linalg.norm((a-b)[:2])/2+RR[i]+1: continue
        c, t = cach_doan(D, a, b); z = a[2]+(b[2]-a[2])*t; k = (D[:, 2] > z+.02) & (D[:, 2] < z+2.2)
        if k.any() and c[k].min() < r-.005: loi['chắn đường đi thử'].append((T(i), ten, 'còn %.2f m' % c[k].min()))
    for ten, V, r in (LONG if i else tuyen_long()):
        if i == 0: LONG = tuyen_long()
        Dt = D[D[:, 2] < dat_z(*CT_[i][:2])+2.5]
        if len(Dt) and p.get('tua') != 'sap':
            c = min(cach_doan(Dt, V[k], V[k+1])[0].min() for k in range(len(V)-1))
            if c < r-.005: loi['lấn '+ten].append((T(i), 'cách tim %.2f m' % c))
    # 5. khe nhìn từ P14 ra biển
    q = CT_[i][:2]-np.array(L.P14); u = L._u; s, n = q@u, abs(q@V3(-u[1], u[0], 0)[:2]); cao = HU[i][:, 2].max()-dat_z(*CT_[i][:2])
    if s > 0 and n < 7+.045*s and cao > 3: loi['cao quá 3 m trong khe biển'].append((T(i), round(float(cao), 2)))
    if W == 'do' and i == 0: CAY = L.xy([x for x in L.doc('island') if 'Tree' in x['asset']])
    if W == 'do' and np.hypot(*(CAY-CT_[i][:2]).T).min() < .5+RR[i]*.6 and p.get('tua') == 'dat': loi['sát cây'].append((T(i), round(float(np.hypot(*(CAY-CT_[i][:2]).T).min()), 2)))
dem = collections.Counter(p['group'] for p in ds); loai = collections.Counter(p['asset'] for p in ds)
for k, v in loi.items(): print('LOI', k, len(v)); [print('   ', *x) for x in v]
hg = np.array(hg); kq = dict(tong=len(ds), theo_noi=dict(dem), loai=dict(loai), va_cham=sum(bool(p['collide']) for p in ds), tam_giac=sum(len(luoi(p['asset'])[1]) for p in ds), ho_mm=dict(nho_nhat=round(float(hg.min()), 1), trung_vi=round(float(np.median(hg)), 1), lon_nhat=round(float(hg.max()), 1)), loi={k: [list(map(str, x)) for x in v] for k, v in loi.items()}); print('TONG', kq['tong'], kq['theo_noi'], 'va chạm', kq['va_cham'], 'tam giác', kq['tam_giac'], kq['ho_mm']); print('SAP LAN PHO', [(p['x'], p['y'], round(c, 2)) for p in VL if p['asset'] == 'SM_Lang_Sap' for c in [min(cach_doan(day_bao(khoi_vat(p, K2.sap())[0][0]), LONG[0][1][k], LONG[0][1][k+1])[0].min() for k in range(len(LONG[0][1])-1))] if c < 2.5]); print('SO LOI', sum(map(len, loi.values())))
json.dump(kq, open((BC8 if W == 'do' else BC7)+'kiem.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); sys.exit(1 if loi else 0)
