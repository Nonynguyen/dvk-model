# -*- coding: utf-8 -*-
"""L06: mặt phố, chợ, lối giếng, đường bến, nền khu hội: lưới phủ mỏng SM_Pho_*, không va chạm, bám đúng lưới địa hình đã xuất.
blender -b --factory-startup --python-exit-code 1 -t 6 -P l06_pho.py [-- kiem]      (kiem: chỉ đo lại FBX đã xuất)
Ghi fbx/Village/SM_Pho_*.fbx, bo-tri/de-xuat/placements_lang_pho.json, kit/reports/LANG/L06/do_lech.json.
Một lưới ô 25 cm chung theo trục thế giới; mỗi ô thuộc đúng một mảng nên các mảng khít nhau, không chồng, không tranh mặt.
Màu đỉnh (tuyến tính): R rêu, G bùn tro (0 đá lát, 1 bùn), B che khuất, A độ phủ (1 giữa đường, 0 ở mép). UV0 = tọa độ thế giới / 2 m. Slot M_LangPho.
Gốc lưới = gốc thế giới, đặt ở (0, 0, 0). l06_co.py import phần hình học ở đây (không cần bpy)."""
import os, sys, json, math
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
sys.path.insert(0, DVK+'/pipeline/lang'); sys.dont_write_bytecode = True
import numpy as np, bo_cuc as L
MT = DVK+'/models/moi-truong'; FBX = MT+'/fbx/Village'; RP = DVK+'/kit/reports/LANG/L06'
O = .25; NANG = .015; NANG_MEP = .012; MEP = 1.3      # cỡ ô, độ nâng giữa và mép (m), bề rộng dải mờ
MANG = ('ChinhTay', 'ChinhDong', 'Cho', 'Gieng', 'Ben', 'Hoi')
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def nhieu(x, y, o, hat):
    """Nhiễu giá trị trơn 0..1 theo tọa độ thế giới, chu kỳ o mét."""
    g = np.random.default_rng(hat).random((128, 128)); x, y = np.asarray(x)/o+64, np.asarray(y)/o+64; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x-i, y-j; a, b = a*a*(3-2*a), b*b*(3-2*b); q = lambda p, r: g[r % 128, p % 128]
    return (q(i, j)*(1-a)+q(i+1, j)*a)*(1-b)+(q(i, j+1)*(1-a)+q(i+1, j+1)*a)*b
def cach_duong(P, D):
    """(khoảng cách tới đường gấp khúc D, vị trí dọc đường tính bằng mét)."""
    P = np.atleast_2d(P); D = np.asarray(D, float); r = np.full(len(P), 1e9); s = np.zeros(len(P)); dai = 0.
    for a, b in zip(D, D[1:]):
        v = b-a; l = np.linalg.norm(v)
        if l < 1e-6: continue
        t = np.clip((P-a)@v/l/l, 0, 1); d = np.linalg.norm(P-a-t[:, None]*v, axis=1); w = d < r; r = np.where(w, d, r); s = np.where(w, dai+t*l, s); dai += l
    return r, s
def truoc_nha(ma, ra=.6): b = L.nha(ma); return b['tam']+b['f']*(b['d']/2+ra)
def hinh():
    V = L.min_(L.PHO); noi, bo, goc, dau = L.ben(); g = np.array(L.GIENG, float); lg = np.vstack([[(-45, 66.5)], L.LOI_GIENG]); iv = int(np.argmin(np.linalg.norm(V-np.array(L.PHO[4]), axis=1))); hoi = np.array([75.5, 12.5])
    ben = np.vstack([[(-45, 66.5), (-55, 78)], noi[None], goc[None]+.6*L._u]); nhanh = [np.array([hoi, truoc_nha(m)]) for m in ('hiephoi', 'nguyen', 'loren')]
    return dict(V=V, iv=iv, ben=ben, gieng=lg, tam_gieng=g, cho=np.array(L.CHO[:2]), r_cho=L.CHO[2], hoi=hoi, r_hoi=8.5, nhanh=nhanh)
H = hinh()
def phu(P):
    """Khoảng cách có dấu tới từng mảng (âm = bên trong), mét; mép lượn theo nhiễu ±0,35 m, lòng đường tối thiểu giữ nguyên bề rộng hợp đồng."""
    P = np.atleast_2d(np.asarray(P, float)); x, y = P[:, 0], P[:, 1]; w = .35*nhieu(x, y, 2.6, 5)+.15*nhieu(x, y, .8, 6); d, s = cach_duong(P, H['V']); i = np.linalg.norm(np.diff(H['V'][:H['iv']+1], axis=0), axis=1).sum(); r = {}
    f = d-L.RONG_PHO/2-w; r['ChinhTay'] = np.where(s <= i, f, 99); r['ChinhDong'] = np.where(s > i, f, 99); r['Cho'] = np.hypot(x-H['cho'][0], y-H['cho'][1])-H['r_cho']-2*w
    r['Gieng'] = np.minimum(cach_duong(P, H['gieng'])[0]-1.2-w, np.hypot(x-H['tam_gieng'][0], y-H['tam_gieng'][1])-2.6-w); r['Ben'] = cach_duong(P, H['ben'])[0]-L.RONG_BEN/2-w
    r['Hoi'] = np.minimum(np.hypot(x-H['hoi'][0], (y-H['hoi'][1])/1.15)-H['r_hoi']-2*w, np.min([cach_duong(P, n)[0]-1.6-w for n in H['nhanh']], axis=0))
    s = np.full(len(P), -99.)          # trong lòng nhà thì cắt: chỉ luồn dưới chân tường 40 cm
    for n in L.NHA: b = L.nha(n[0]); D = P-b['tam']; s = np.maximum(s, np.minimum(b['w']/2-abs(D@b['t']), b['d']/2-abs(D@b['f'])))
    return {k: np.maximum(v, s-.4) for k, v in r.items()}
def do_phu(P):
    """(độ phủ 0..1, khoảng cách có dấu tới mép chung)."""
    r = phu(P); d = np.min(list(r.values()), axis=0); return 1-ss(-MEP*.35, MEP*.65, d), d
THU_TU = ('Cho', 'ChinhTay', 'ChinhDong', 'Hoi', 'Gieng', 'Ben')         # ô chung thuộc mảng đứng trước
def dia_hinh():
    """Lưới thật đọc từ FBX địa hình, trục UE (mét): đỉnh, tam giác."""
    import bpy, glob
    Vs, Ts, n = [], [], 0
    for f in sorted(glob.glob(MT+'/fbx/Island/SM_IslandTerrain_*.fbx')):
        cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f)
        for o in set(bpy.data.objects)-cu:
            if o.type == 'MESH' and not o.name.startswith('UCX'): v, t = doc_luoi(o); Vs.append(v); Ts.append(t+n); n += len(v)
            bpy.data.objects.remove(o)
    return np.vstack(Vs), np.vstack(Ts)
def doc_luoi(o):
    me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); M = np.array(o.matrix_world); v = v@M[:3, :3].T+M[:3, 3]; t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', t); return v*[1, -1, 1], t.reshape(-1, 3)
class Tia:
    """Độ cao trên lưới tại (x, y) bằng tia thẳng xuống; hệ UE mét."""
    def __init__(s, V, T, vung=None):
        from mathutils.bvhtree import BVHTree
        if vung is not None: k = V[T][:, :, :2]; T = T[((k.max(1) >= vung[0]) & (k.min(1) <= vung[1])).all(1)]
        s.V, s.T = V, T; s.b = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)
    def __call__(s, P):
        from mathutils import Vector
        d = Vector((0, 0, -1)); o = np.full(len(P), np.nan)
        for i, (x, y) in enumerate(P):
            h = s.b.ray_cast(Vector((x, y, 80.)), d)[0]
            if h is not None: o[i] = h.z
        return o
def dung(z_that):
    """Lưới của từng mảng: {tên: (V, Q, màu)}. z_that: hàm độ cao địa hình thật."""
    n = int(200/O); ax = (np.arange(-n, n+1))*O; X, Y = np.meshgrid(ax, ax); P = np.column_stack([X.ravel(), Y.ravel()]); gan = np.zeros(len(P), bool)
    for D in (H['V'], H['ben'], H['gieng'], np.vstack([H['cho'], H['cho']+.01]), np.vstack([H['hoi'], H['hoi']+.01])): gan |= cach_duong(P, D)[0] < 14
    for D in H['nhanh']: gan |= cach_duong(P, D)[0] < 5
    ig = np.flatnonzero(gan); r = {k: np.full(len(P), 99.) for k in MANG}; q = phu(P[ig])
    for k in MANG: r[k][ig] = q[k]
    d = np.min([r[k] for k in MANG], axis=0); W = 2*n+1; d2 = d.reshape(W, W); c = np.minimum(np.minimum(d2[:-1, :-1], d2[1:, :-1]), np.minimum(d2[:-1, 1:], d2[1:, 1:])) < MEP*.65         # ô còn độ phủ > 0
    J, I = np.nonzero(c); tam = np.array([r[k] for k in THU_TU])[:, (J*W+I)]; ben_trong = tam < .3; chu = np.where(ben_trong.any(0), ben_trong.argmax(0), tam.argmin(0)); A = 1-ss(-MEP*.35, MEP*.65, d); ra = {}
    dv, sv = cach_duong(P[ig], H['V']); db, sb = cach_duong(P[ig], H['ben'])
    x, y = P[ig].T; t1, t2, t3 = nhieu(x, y, 5.5, 11), nhieu(x, y, 1.7, 12), nhieu(x, y, .7, 13); di = d[ig]; ve = lambda q: np.exp(-((q-.78)/.24)**2)          # hai vệt bánh xe cách tâm 0,78 m
    cho_ = np.hypot(x-H['cho'][0], y-H['cho'][1]); lan = np.maximum(ss(1.2, -.2, q['Ben'])*ss(.0, 1.5, np.minimum(q['Cho'], np.minimum(q['ChinhTay'], q['ChinhDong']))), ss(1, -.3, q['Gieng'])*ss(0, 1.2, np.minimum(q['Cho'], q['ChinhTay']))*.55)      # đường bến là bùn, lối giếng nửa đá nửa bùn
    G = np.clip(ss(-1.9, -.1, di)*.70+ss(.42, .66, .6*t1+.4*t2)*.85+.06+lan*.9+.10*ve(dv)*(dv < 2.6)+ss(3.2, 1.2, cho_)*.5*ss(.3, .6, t2)-.12+(t3-.5)*.25, 0, 1)
    R = np.clip(ss(-1.8, .1, di)*.6*ss(.35, .7, t2)+ss(.52, .8, t1)*.36*ss(.4, .7, t3), 0, .75); B = np.clip(1-.22*ve(dv)*(dv < 2.6)*ss(.2, .5, t1+.2)-.25*ve(db)*(q['Ben'] < 0)-.12*(t2-.5), .5, 1)
    mau = np.zeros((len(P), 4)); mau[ig] = np.column_stack([R, G, B, A[ig]])
    for k, ten in enumerate(THU_TU):
        o = np.flatnonzero(chu == k); 
        if not len(o): continue
        a = J[o]*W+I[o]; F = np.column_stack([a, a+1, a+W+1, a+W]); u, inv = np.unique(F, return_inverse=True); ra[ten] = [P[u], inv.reshape(-1, 4), mau[u]]
    tat = np.unique(np.concatenate([np.round(v[0]/O).astype(int) for v in ra.values()]), axis=0); z = z_that(tat*O); zt = {tuple(k): v for k, v in zip(tat.tolist(), z)}
    for ten, m in ra.items(): m.append(np.array([zt[tuple(k)] for k in np.round(m[0]/O).astype(int).tolist()]))
    return ra
def mau_do(V, T, buoc=6):
    """Điểm dày trên mỗi tam giác (trọng tâm chia đều), khoảng 4 cm một điểm với ô 25 cm."""
    b = np.array([(i, j, buoc-i-j) for i in range(buoc+1) for j in range(buoc+1-i)], float)/buoc; return np.einsum('bk,tkc->btc', b, V[T]).reshape(-1, 3)
def do_lech(V, T, tia):
    """Khe = mặt phố trừ mặt địa hình (cm): lấy ở điểm dày trên mặt phố và ở mọi đỉnh địa hình nằm dưới phố."""
    M = np.unique(np.round(mau_do(V, T), 5), axis=0); k1 = (M[:, 2]-tia(M[:, :2]))*100; lo, hi = V[:, :2].min(0), V[:, :2].max(0); D = tia.V[np.unique(tia.T)]; D = D[((D[:, :2] >= lo) & (D[:, :2] <= hi)).all(1)]; k2 = (Tia(V, T)(D[:, :2])-D[:, 2])*100; k2 = k2[np.isfinite(k2) & (k2 > -30)]; return k1, k2, M
def tom(k): return dict(n=int(len(k)), nho_nhat=round(float(np.nanmin(k)), 3), tb=round(float(np.nanmean(k)), 3), lon_nhat=round(float(np.nanmax(k)), 3), duoi_0=int((k <= 0).sum()), tren_2cm=int((k > 2).sum()), truot_tia=int(np.isnan(k).sum())) if len(k) else dict(n=0)
def ep_khe(V, T, tia, lo=.004, hi=.0185):
    """Chỗ địa hình gãy trong lòng ô: dời ba đỉnh của tam giác vi phạm cho khe nằm trong [lo, hi] mét."""
    for _ in range(14):
        M = mau_do(V, T, 5); k = (M[:, 2]-tia(M[:, :2])).reshape(-1, len(T)); mn, mx = k.min(0), k.max(0); day = np.clip(lo-mn, 0, None)-np.clip(mx-hi, 0, None)*(mn > lo+.001)
        i = np.flatnonzero(abs(day) > 2e-4)
        if not len(i): break
        dz = np.zeros(len(V)); np.maximum.at(dz, T[i].ravel(), np.repeat(np.maximum(day[i], 0), 3)); am = np.zeros(len(V)); np.minimum.at(am, T[i].ravel(), np.repeat(np.minimum(day[i], 0), 3)); V[:, 2] += np.where(dz > 0, dz, am*.7)
    return V
def chia(Q, V, tia):
    """Chọn đường chéo của mỗi ô khớp địa hình hơn."""
    c = V[Q].mean(1); z = tia(c[:, :2]); e1 = abs((V[Q[:, 0], 2]+V[Q[:, 2], 2])/2-NANG-z); e2 = abs((V[Q[:, 1], 2]+V[Q[:, 3], 2])/2-NANG-z); w = (e1 <= e2)[:, None]
    return np.vstack([np.where(w, Q[:, [0, 1, 2]], Q[:, [0, 1, 3]]), np.where(w, Q[:, [0, 2, 3]], Q[:, [1, 2, 3]])])
def main(chi_kiem=False):
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    os.makedirs(RP, exist_ok=True); os.makedirs(MT+'/bo-tri/de-xuat', exist_ok=True); DV, DT = dia_hinh(); tia = Tia(DV, DT, (np.array([-100., -5.]), np.array([110., 275.]))); print('DIA HINH', len(DV), 'dinh', len(tia.T), 'tam giac trong vung', flush=True)
    if not chi_kiem:
        ra = dung(tia); ds = []; mt = bpy.data.materials.new('M_LangPho')
        # ghép các mảng để ép khe chung một lượt: đỉnh ở mối nối phải giống nhau
        khoa, Va, Qa, cat = {}, [], [], []
        for ten, (P, Q, C, z) in ra.items():
            ix = []
            for p, h, c in zip(P, z, C):
                k = (round(p[0]/O), round(p[1]/O))
                if k not in khoa: khoa[k] = len(Va); Va.append((p[0], p[1], h+NANG_MEP+(NANG-NANG_MEP)*c[3]))
                ix.append(khoa[k])
            Qa.append(np.array(ix)[Q]); cat.append(len(Q))
        Va = np.array(Va); Ta = [chia(Q, Va, tia) for Q in Qa]; Va = ep_khe(Va, np.vstack(Ta), tia)
        nz = np.array([(0, 0, 1.)]*len(Va)); fn = np.cross(Va[np.vstack(Ta)][:, 1]-Va[np.vstack(Ta)][:, 0], Va[np.vstack(Ta)][:, 2]-Va[np.vstack(Ta)][:, 0]); nz[:] = 0; [np.add.at(nz, np.vstack(Ta)[:, i], fn) for i in range(3)]; nz /= np.linalg.norm(nz, axis=1, keepdims=True)
        mc = {}; [mc.update({(round(p[0]/O), round(p[1]/O)): c for p, c in zip(m[0], m[2])}) for m in ra.values()]; Ca = np.array([mc[(round(p[0]/O), round(p[1]/O))] for p in Va])
        for ten, T in zip(ra, Ta):
            u, t = np.unique(T, return_inverse=True); t = t.reshape(-1, 3); v = Va[u]*[1, -1, 1]; me = bpy.data.meshes.new('SM_Pho_'+ten); me.from_pydata(v.tolist(), [], t[:, ::-1].tolist()); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); xy = Va[u][lv]
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.column_stack([xy[:, 1]/2, xy[:, 0]/2]).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', Ca[u].astype(np.float32).ravel()); me.color_attributes.active_color = a
            me.materials.append(mt); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set_from_vertices((nz[u]*[1, -1, 1]).tolist()); me.update(); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath='%s/%s.fbx' % (FBX, o.name), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False); ds.append(dict(asset=o.name, x=0., y=0., z=0., yaw=0., pitch=0, roll=0, scale=1.0, group='pho', collide=False)); bpy.data.objects.remove(o)
        json.dump(ds, open(MT+'/bo-tri/de-xuat/placements_lang_pho.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # đo trên FBX đã xuất, nhập lại
    kq = {}; hf = []; tong = []
    for p in json.load(open(MT+'/bo-tri/de-xuat/placements_lang_pho.json', encoding='utf-8')):
        bpy.ops.import_scene.fbx(filepath='%s/%s.fbx' % (FBX, p['asset'])); o = bpy.context.selected_objects[0]; V, T = doc_luoi(o); me = o.data; C = np.empty(len(me.color_attributes[0].data)*4, np.float32); me.color_attributes[0].data.foreach_get('color', C); C = C.reshape(-1, 4)
        k1, k2, M = do_lech(V, T, tia); lh = (L.cao(M[:, 0], M[:, 1])-tia(M[:, :2]))*100; hf.append(lh); tong += [k1, k2]; e = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); kq[p['asset']] = dict(tam_giac=len(T), dien_tich_m2=round(float(np.linalg.norm(e, axis=1).sum()/2), 1), khe_mat_pho_cm=tom(k1), khe_dinh_dia_hinh_cm=tom(k2), mau_dinh_min_max=[C.min(0).round(3).tolist(), C.max(0).round(3).tolist()], slot=[m.name for m in me.materials], ucx=0); print('PHO', p['asset'], kq[p['asset']], flush=True); bpy.data.objects.remove(o)
    hf = np.concatenate(hf); kq['_tong'] = tom(np.concatenate(tong)); kq['_heightfield_50cm_tru_luoi_that_cm'] = dict(p1=round(float(np.nanpercentile(hf, 1)), 2), p99=round(float(np.nanpercentile(hf, 99)), 2), nho_nhat=round(float(np.nanmin(hf)), 2), lon_nhat=round(float(np.nanmax(hf)), 2)); print('TONG', kq['_tong'], kq['_heightfield_50cm_tru_luoi_that_cm']); json.dump(kq, open(RP+'/do_lech.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__': main('kiem' in sys.argv)
