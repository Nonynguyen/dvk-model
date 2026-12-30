# -*- coding: utf-8 -*-
"""L04/L05: nhà cháy chi tiết của làng, thay một-một khối thô của l02 (cùng tên SM_Lang_*, va chạm UCX lấy nguyên từ l02).
blender -b --factory-startup -t 6 --python-exit-code 1 -P l04_nha.py -- [quanan hiephoi … sap gieng cong cautau | tat_ca] [khong_fbx]
Ghi fbx/VillageHouse/SM_Lang_*.fbx, blender/Village_<mã>.blend, kit/reports/LANG/L04/kiem/<mã>.json. Xem ảnh: l04_xem.py; đối chiếu FBX: l04_kiem.py."""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from l04_bo import *
import l04_dang
FBX = DVK+'/models/moi-truong/fbx/VillageHouse'; BL = DVK+'/models/moi-truong/blender'; BC = DVK+'/kit/reports/LANG/L04/kiem'
BO = ['Da', 'Gach', 'Vach', 'GoDam', 'VanGo', 'GoChay', 'Ngoi', 'NgoiDa', 'Rom', 'Sat', 'DaLat', 'BunTro']
VIEN_DA = [(.523, 1.445, .55, .37), (.464, .95, .72, .23), (1.6, .95, .46, .23), (.44, .36, .6, .32), (1.66, .364, .57, .3), (.773, .677, .66, .23)]      # tâm và cỡ (m) sáu viên trong T_LangDa

def cay(V, F, eps=0.): return BVHTree.FromPolygons([Vector(v) for v in V], F, epsilon=eps)
def lo_lung(g):
    """Bỏ mảnh không nối (chạm dưới 1,2 cm) tới móng. Trả về danh sách mảnh bị bỏ."""
    n = len(g.m); lo = np.array([m['V'].min(0) for m in g.m])-.012; hi = np.array([m['V'].max(0) for m in g.m])+.012; cha = list(range(n+1)); T_ = [None]*n
    def tim(i):
        while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
        return i
    def c(i):
        if T_[i] is None: T_[i] = cay(g.m[i]['V'], g.m[i]['F'], .012)
        return T_[i]
    def sat(i, j):
        V = g.m[i]['V']; V = V[np.all((V >= lo[j]) & (V <= hi[j]), 1)][:60]; T2 = c(j); return any(T2.find_nearest(Vector(v), .012)[0] is not None for v in V)
    for i, m in enumerate(g.m):
        if m['goc']: cha[tim(i)] = tim(n)
    for i in np.argsort([m['V'][:, 1].min() for m in g.m]):
        for j in np.where(np.all(lo[i] <= hi, 1) & np.all(hi[i] >= lo, 1))[0]:
            a, b = tim(int(i)), tim(int(j))
            if a != b and (c(int(i)).overlap(c(int(j))) or sat(int(i), int(j)) or sat(int(j), int(i))): cha[a] = b
    r = tim(n); bo = [i for i in range(n) if tim(i) != r]; ra = [(g.m[i]['loai'], [round(float(x), 2) for x in g.m[i]['V'].mean(0)], round(float(np.ptp(g.m[i]['V'], 0).max()), 2)) for i in bo]; s = set(bo); g.m = [m for i, m in enumerate(g.m) if i not in s]; return ra
def vong(P, g):
    """Lệch, võng tự nhiên: làm trên cả nhà nên chỗ nối không hở. Mặt đi và cầu thang giữ nguyên trong 6 mm."""
    Q = P.copy(); k = muot(.1, 1.2, P[:, 1]); Q[:, 0] += .014*k*nhieu(P, 2.7, 5); Q[:, 2] += .014*k*nhieu(P, 2.7, 6)
    if getattr(g, 'mai_y', None): y0, nua, sau, x0, z0, doc = g.mai_y; h = muot(y0, y0+2.5, P[:, 1]); a = (P[:, 2]-z0 if doc else P[:, 0]-x0)/nua; Q[:, 1] -= sau*h*np.clip(1-a*a, 0, 1); Q[:, 1] += .02*h*nhieu(P, 1.9, 8)
    for f in getattr(g, 'bien', []): Q = f(P, Q)
    return Q
def gom(g):
    """Ghép mảnh thành một lưới: đỉnh, mặt, slot, UV, màu đỉnh, chỉ số mảnh."""
    V, F, M, UV, C, mm, o = [], [], [], [], [], [], 0; r = np.random.default_rng(5)
    for i, m in enumerate(g.m):
        P, L_, n = m['V'], m['L'], len(m['V']); F += [tuple(o+j for j in f) for f in m['F']]; M += [BO.index(m['mat'])]*len(m['F']); mm += [i]*len(m['F']); ch = m['chay']; ch = np.clip(np.broadcast_to(ch(L_) if callable(ch) else float(ch), (n,)), 0, 1)
        if m['mat'] == 'GoChay': ch = np.maximum(ch, .7)
        C.append(np.column_stack([np.full(n, m['reu']), ch, np.ones(n), np.full(n, r.random())])); ox, oy = m['o']; c = None; tl = 1.
        if m['mat'] == 'VanGo' and m['tho']: ox = (int(ox*50) % 9+.5)*2/9; oy = oy
        if m['mat'] == 'Da' and not m['tho'] and m['loai'] != 'tuong' and n in (12, 24): a = VIEN_DA[int(ox*997) % 6]; c = L_.mean(0); kt = np.ptp(L_, 0)
        for f in m['F']:
            q = L_[list(f)]; k = int(abs(np.cross(q[1]-q[0], q[2]-q[0])).argmax()); u, v = ({1: (2, 0), 2: (1, 0), 0: (1, 2)} if m['tho'] else {2: (0, 1), 0: (2, 1), 1: (0, 2)})[k]
            if c is not None: tl = min(1, a[2]/max(kt[u], .05), a[3]/max(kt[v], .05)); tl = max(tl, .4); UV += [((x[u]-c[u])*tl/2+a[0]/2, (x[v]-c[v])*tl/2+a[1]/2) for x in q]
            else: UV += [((x[u]+ox)/2, (x[v]+oy)/2) for x in q]
        V.append(P); o += n
    return np.vstack(V), F, np.array(M), np.array(UV), np.vstack(C), np.array(mm)
def mau(V, F, C, g, moc_khoi):
    """R rêu, G cháy, B che khuất (dò tia), A ngẫu nhiên theo mảnh."""
    n = np.zeros_like(V)
    for f in F: q = V[list(f)]; k = np.cross(q[1]-q[0], q[2]-q[0]) if len(f) == 3 else np.cross(q[2]-q[0], q[3]-q[1]); n[list(f)] += k
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); T_ = cay(V, F); r = np.random.default_rng(3); H = r.standard_normal((64, 3)); H /= np.linalg.norm(H, axis=1, keepdims=True); ao = np.empty(len(V)); ray = T_.ray_cast
    for i, (p, q) in enumerate(zip(V, n)):
        d = q+H[(i*7+np.arange(9)) % 64]*.98; s = 0.; p0 = Vector(p+q*.025)
        for e in d: h = ray(p0, Vector(e), 2.4)[3]; s += 0 if h is None else (1-h/2.4)**.7
        ao[i] = 1-s/9
    n1, n2, y = nhieu(V, 1.4, 1), nhieu(V, .35, 2), V[:, 1]; G = C[:, 1]+.16*n1+.1*n2+.06*muot(2, 8, y)
    for p in moc_khoi: q = V-p; d = np.hypot(np.hypot(q[:, 0], q[:, 2]), np.where(q[:, 1] > 0, q[:, 1]*.5, q[:, 1]*1.6)); G += .42*np.exp(-(d/.75)**2)      # khói đen liếm trên cửa
    G = np.clip(G, 0, 1); up = np.clip(n[:, 1], 0, 1); bac = .5+.5*n@g.bac; R = C[:, 0]*(.5+.5*up)+up**1.5*(.34+.4*n1)+.5*np.exp(-np.maximum(y, 0)/.7)*(.5+.5*n1)+.22*bac*(n1+.3)+.12*n2-.08; kin = np.array([ray(Vector(p+q*.03), Vector((0, 1, 0)), 14.)[0] is not None for p, q in zip(V, n)]); R = np.clip(R*(1-.45*G)*np.where(kin, .55, 1.), 0, 1); return np.column_stack([R, G, np.clip(ao, 0, 1), C[:, 3]])

def ngam_may(ma, b, d, U):
    """Chỗ máy quay ở điểm ngắm (tay đỡ 3 m, lệch vai 42 cm, bị khối va chạm đẩy lại gần) và hướng nhìn."""
    q = d[-1]; dich = A_(*L.NGAM[ma][3][:2])-b['tam']; dich = A_(dich@b['t'], L.NGAM[ma][3][2]-b['san'], dich@b['f']); mat = A_(q[0], q[2]+1.65, q[1]); e = dv(dich-mat); ph = dv(np.cross(e, (0, 1, 0)))*(-1 if b['trong'] else 1); may = mat-e*3+ph*.42+A_(0, .08, 0); a = dv(may-mat); h = U.ray_cast(Vector(mat), Vector(a), float(np.linalg.norm(may-mat))+.14)[3]; k = max(.05, (h-.16) if h else float(np.linalg.norm(may-mat))); return mat+a*k, e, ph, k, mat
def don_ngam(g, ma, b, d, U):
    """Bỏ mảnh trang trí nằm trong khung nhìn ở điểm ngắm: cháy sập đúng chỗ đó."""
    may, e, ph, k, mat = ngam_may(ma, b, d, U); bo = 0; cho = ('xa', 'cot_mai', 'rui', 'me', 'lop', 'nan', 'vua', 'giang', 'noc', 'cua_mai', 'cheo', 'tua')
    gan = lambda m, r: cay(m['V'], [tuple(f) for f in m['F']]).find_nearest(Vector(may), r)[0] is not None
    for m in g.m:      # cọc cháy sát ống kính: cụt xuống dưới khung hình
        if m['loai'] == 'cot' and m['mat'] == 'GoChay' and gan(m, 1.): y = m['V'][:, 1]; c = max(may[1]-1., y.min()+.3); m['V'][:, 1] = np.where(y > c, c+(y-c)*.12, y)
    n = len(g.m); g.m = [m for m in g.m if not (m['loai'] in ('xa', 'rui') and m['mat'] == 'GoChay' and gan(m, .6))]; bo += n-len(g.m)
    for _ in range(12):
        V, F, mm = [], [], []; o = 0
        for i, m in enumerate(g.m): V.append(m['V']); F += [tuple(o+j for j in f) for f in m['F']]; mm += [i]*len(m['F']); o += len(m['V'])
        T_ = cay(np.vstack(V), F); trung = {mm[q[2]] for i in np.linspace(-.34, .34, 21) for j in np.linspace(-.15, .15, 11) for q in [T_.ray_cast(Vector(may), Vector(dv(e+ph*i+A_(0, j, 0))), 9.)] if q[0]}|{mm[q[2]] for q in T_.find_nearest_range(Vector(may), .35)}; x = {i for i in trung if g.m[i]['loai'] in cho}
        if not x: break
        g.m = [m for i, m in enumerate(g.m) if i not in x]; bo += len(x)
    return bo
def duong_di(d, U, buoc=.12):
    """Điểm chân nhân vật dọc đường đi thử, cao độ dò trên khối va chạm."""
    o = []
    for a, b in zip(d, d[1:]):
        k = max(2, int(math.hypot(b[0]-a[0], b[1]-a[1])/buoc))
        for i in range(k+1): t = i/k; x, z, y = (a[j]+(b[j]-a[j])*t for j in range(3)); h = U.ray_cast(Vector((x, y+1.1, z)), Vector((0, -1, 0)), 3.5)[0]; (h is not None) and o.append((x, h[1], z))
    return o
def kiem_di(g, V, F, mm, d, U, ma, b):
    """Quét khối nhân vật và máy quay qua phần nhìn thấy."""
    T_ = cay(V, F); loi, hep = {}, []; D = duong_di(d, U); r = .34
    for x, y, z in D:
        tn = 9; lh = None
        for h in np.arange(.42, 1.63, .12):
            p = Vector((x, y+h, z)); q = T_.find_nearest_range(p, .82); c = U.find_nearest(p, .82)[3]; c = .82 if c is None else c
            for co, _, fi, di in q:
                if co[1] < y+(.48 if g.m[mm[fi]]['loai'] in ('bac', 'con') else .33): continue
                if di < r and U.find_nearest(p, r+.05)[3] is None or di < r and U.find_nearest(p, r+.05)[3] > di+.035: k = g.m[mm[fi]]; loi.setdefault((k['loai'], k['mat']), []).append([round(v, 2) for v in (co[0], co[1]-y, co[2], di)])
                nga = math.hypot(co[0]-x, co[2]-z); abs(co[1]-p[1]) < .1 and nga-c < tn and (tn := nga-c, lh := (g.m[mm[fi]]['loai'], round(co[0], 2), round(co[1]-y, 2), round(co[2], 2)))
        hep.append((tn, lh))
        q = T_.find_nearest_range(Vector((x, y+.18, z)), .3)      # vật thấp dưới chân
        for co, _, fi, di in q:
            k = g.m[mm[fi]]
            if k['loai'] not in ('nen', 'san', 'bac', 'con', 'dam', 'tuong') and co[1] > y+.05: loi.setdefault(('thap', k['loai']), []).append([round(v, 2) for v in (co[0], co[1]-y, co[2], di)])
    o = dict(diem=len(D), chan={'/'.join(k): dict(so=len(v), vd=v[:3]) for k, v in loi.items()}, hep_nhat_so_voi_va_cham=round(float(min(q[0] for q in hep)), 3), hep_o=min(hep, key=lambda q: q[0])[1])
    if ma in L.NGAM:
        may, e, ph, k, mat = ngam_may(ma, b, d, U); gan = T_.find_nearest(Vector(may), .3)[3]; ch, tong, day = 0, 0, {}
        for i in np.linspace(-.35, .35, 15):
            for j in np.linspace(-.16, .16, 9):
                v = dv(e+ph*i+A_(0, j, 0)); hh = T_.ray_cast(Vector(may), Vector(v), 9.); tong += 1
                if hh[0]: ch += 1; kk = g.m[mm[hh[2]]]['loai']; day[kk] = day.get(kk, 0)+1
        t = T_.ray_cast(Vector(may), Vector(e), 12.); o['ngam'] = dict(may=[round(float(x), 2) for x in may], tay_may_m=round(k, 2), vat_gan_may_m=None if gan is None else round(gan, 2), tia_giua_bi_chan=None if t[0] is None else g.m[mm[t[2]]]['loai'], khung_bi_che_pt=round(100*ch/tong), che_boi=day)
    return o

def dung(ma, xuat=True):
    t0 = time.time(); le = ma in l04_dang.LE; g, k, d, b, ten = l04_dang.dung(ma); s = 1 if b is None or b['trong'] else -1; UP = [q[0] for q in k.ds if q[2]]; Uv, Uf = [], []
    for P in UP: o = len(Uv); Uv += P.tolist(); Uf += [tuple(o+i for i in f) for f in T.F6]
    don = don_ngam(g, ma, b, d, cay(Uv, Uf)) if ma in L.NGAM else 0; bo = [] if le and ma == 'cautau' else lo_lung(g)
    for m in g.m: m['V'] = vong(m['V'], g)
    V, F, M, UV, C, mm = gom(g); g.bac = A_(0, 0, 0)
    if b is not None: g.bac = A_(b['t'][0], 0, b['f'][0])
    C = mau(V, F, C, g, getattr(g, 'khoi', [])); tg = int(sum(len(f)-2 for f in F)); kq = dict(ma=ma, ten=ten, tam_giac=tg, manh=len(g.m), manh_bo_vi_lo_lung=len(bo), bo_theo_loai={k: sum(q[0] == k for q in bo) for k in {q[0] for q in bo}}, bo=bo[:40])
    kq['don_o_diem_ngam'] = don; tk = {}
    for m in g.m: tk[m['loai']] = tk.get(m['loai'], 0)+sum(len(f)-2 for f in m['F'])
    kq['tam_giac_theo_loai'] = dict(sorted(tk.items(), key=lambda q: -q[1]))
    if d: kq['di'] = kiem_di(g, V, F, mm, d, cay(Uv, Uf), ma, b)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
    ra = lambda P: np.column_stack([P[:, 2], -s*P[:, 0], P[:, 1]]); W = ra(V); lat = s > 0; me = bpy.data.meshes.new(ten); FF = [f[::-1] for f in F] if lat else F; me.from_pydata(W.tolist(), [], FF); u = me.uv_layers.new(name='UVMap'); idx = []; o = 0
    for f in F: idx += list(range(o, o+len(f)))[::-1] if lat else range(o, o+len(f)); o += len(f)
    u.data.foreach_set('uv', UV[idx].astype(np.float32).ravel()); dung_ = sorted(set(M.tolist()))
    for i in dung_: me.materials.append(bpy.data.materials.get('M_Lang'+BO[i]) or bpy.data.materials.new('M_Lang'+BO[i]))
    me.polygons.foreach_set('material_index', [dung_.index(i) for i in M]); vi = np.concatenate([np.array(f) for f in FF]); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', C[vi].astype(np.float32).ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0; me.shade_smooth(); me.update(); ob = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    ns = np.empty((len(me.polygons), 3)); me.polygons.foreach_get('normal', ns.ravel()) if False else None; ns = np.array([p.normal for p in me.polygons]); ke = {}
    for i, f in enumerate(FF):
        for a, c in zip(f, f[1:]+f[:1]): ke.setdefault((min(a, c), max(a, c)), []).append(i)
    sac = np.array([(len(q) != 2) or ns[q[0]]@ns[q[1]] < .766 for q in (ke[tuple(sorted(e.vertices))] for e in me.edges)]); at = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); at.data.foreach_set('value', sac); me.update(); ds = [ob]
    for i, P in enumerate(UP):
        Q = ra(P); c = Q.mean(0); fs = [f if np.cross(Q[f[1]]-Q[f[0]], Q[f[2]]-Q[f[0]])@(Q[list(f)].mean(0)-c) > 0 else f[::-1] for f in T.F6]; m2 = bpy.data.meshes.new('UCX_%s_%03d' % (ten, i)); m2.from_pydata(Q.tolist(), [], fs); q = bpy.data.objects.new(m2.name, m2); bpy.context.scene.collection.objects.link(q); ds.append(q)
    A = np.vstack(UP) if UP else V; kq.update(ucx=len(UP), slot=[BO[i] for i in dung_], hop_bao=[[round(float(v), 3) for v in W.min(0)], [round(float(v), 3) for v in W.max(0)]], hop_bao_ucx=[[round(float(v), 3) for v in ra(A).min(0)], [round(float(v), 3) for v in ra(A).max(0)]])
    if xuat:
        os.makedirs(FBX, exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ds]; bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=FBX+'/'+ten+'.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False)
    for q in ds[1:]: q.hide_render = True; q.hide_set(True)
    if d: ob['duong'] = json.dumps([[float(q[0]), float(q[1]), float(q[2])] for q in d])
    ob['s'] = s; bpy.ops.wm.save_as_mainfile(filepath=BL+'/Village_%s.blend' % ma, compress=True); os.makedirs(BC, exist_ok=True); json.dump(kq, open(BC+'/%s.json' % ma, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('NHA', ma, json.dumps({a: c for a, c in kq.items() if a != 'bo'}, ensure_ascii=False), 'BO', bo[:12], '%.0fs' % (time.time()-t0), flush=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['tat_ca']; x = 'khong_fbx' not in a; a = [q for q in a if q != 'khong_fbx']; sys.stdout.reconfigure(encoding='utf-8')
    for ma in (list(T.CT)+list(l04_dang.LE) if a == ['tat_ca'] else a):
        try: dung(ma, x)
        except Exception: import traceback; print('HONG', ma, ' | '.join('%s:%d' % (os.path.basename(q.filename), q.lineno) for q in traceback.extract_tb(sys.exc_info()[2])[1:]), repr(sys.exc_info()[1]), flush=True); hong = 1
    sys.exit(1 if 'hong' in globals() else 0)
