# -*- coding: utf-8 -*-
"""L07, L08: cảnh gốc để đặt và kiểm đồ, hệ Unreal (mét). Đất = lưới SM_IslandTerrain thật; nhà, sạp, giếng, cổng = khối của l02_khoi_tho.py."""
import csv
from l08_lib import *
import bo_cuc as L, l02_khoi_tho as K2
BT = L.BT; GX = L.GOC_BIEN
def doc(t): return json.load(open(t, encoding='utf-8'))
_dat = {}
def bvh_dat():
    """cây tia của 9 mảnh địa hình, tọa độ UE mét"""
    if 'b' in _dat: return _dat['b']
    import bpy
    from mathutils.bvhtree import BVHTree
    V, F = [], []; n = 0
    for i in range(9):
        cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=DVK+'/models/moi-truong/fbx/Island/SM_IslandTerrain_%02d.fbx' % i); moi = [o for o in bpy.data.objects if o not in cu]
        for o in moi:
            if o.type == 'MESH' and not o.name.startswith('UCX'):
                me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)@np.array(o.matrix_world)[:3, :3].T+np.array(o.matrix_world)[:3, 3]; t = np.empty(len(me.loop_triangles)*3, int); me.loop_triangles.foreach_get('vertices', t); V.append(v*[1, -1, 1]); F.append(t.reshape(-1, 3)+n); n += len(v)
        for o in moi: bpy.data.objects.remove(o)
    V = np.vstack(V); F = np.vstack(F); c = V[F].mean(1); g = (c[:, 0] > -95) & (c[:, 0] < 110) & (c[:, 1] > -30) & (c[:, 1] < 285); F = F[g]; ma = np.unique(F); idx = np.full(len(V), -1); idx[ma] = np.arange(len(ma)); _dat['V'], _dat['F'] = V[ma], idx[F]; _dat['b'] = BVHTree.FromPolygons(_dat['V'].tolist(), _dat['F'].tolist()); print('DAT', len(F), 'tam giac'); return _dat['b']
def dat_z(x, y):
    h = bvh_dat().ray_cast((x, y, 100), (0, 0, -1)); return h[0].z if h[0] else float(L.cao(x, y))
def dat_n(x, y, d=.35): return chuan(V3(-(dat_z(x+d, y)-dat_z(x-d, y))/(2*d), -(dat_z(x, y+d)-dat_z(x, y-d))/(2*d), 1))
NHA = {}
def nha(ma):
    if ma not in NHA: b = L.nha(ma); g = L.luoi_nha(b); b['san'] = float(L.cao(g[:, 0], g[:, 1]).max())+.15; b['k'], b['di'] = K2.CT[ma](b); NHA[ma] = b
    return NHA[ma]
def tg(b, x, z, y=0.): p = b['tam']+b['f']*z+b['t']*x; return V3(p[0], p[1], b['san']+y)
VL = doc(BT+'placements_lang.json')
def khoi_vat(p, k):
    """khối của vật lẻ (sạp, giếng, cổng...) đặt theo placements_lang.json"""
    M = ue_mt(p.get('pitch', 0), p['yaw'], p.get('roll', 0)); o = V3(p['x'], p['y'], p['z'])/100; return [(np.column_stack([P[:, 2], P[:, 0], P[:, 1]])@M.T+o, m, cham, thay) for P, m, cham, thay in k.ds]
def khoi_the_gioi(tran=False):
    """mọi khối lồi của làng: [(8 đỉnh UE mét, tên, có va chạm)]"""
    r = []
    for q in L.NHA: b = nha(q[0]); r += [(np.array([b['tam'][0]*e+b['f'][0]*P[:, 2]+b['t'][0]*P[:, 0] if i == 0 else b['tam'][1]*e+b['f'][1]*P[:, 2]+b['t'][1]*P[:, 0] if i == 1 else b['san']*e+P[:, 1] for i in range(3) for e in (np.ones(8),)]).T, q[0], cham) for P, m, cham, thay in b['k'].ds]
    kh = dict(SM_Lang_Sap=K2.sap(), SM_Lang_Sap_C=K2.sap(), SM_Lang_Gieng=K2.gieng(), SM_Lang_CongLang=K2.cong(), SM_Lang_CauTau=K2.cautau())
    for i, p in enumerate(VL):
        if p['asset'].startswith('SM_Lang_Sap') and min(L.cach([[p['x']/100, p['y']/100]], nha(q[0]))[0] for q in L.NHA) <= 0: print('CANH BAO: sạp', i, 'nằm trong nhà, bỏ khi kiểm', p['x'], p['y']); continue
        if p['asset'] in kh: r += [(P, p['asset'][8:]+str(i), cham) for P, m, cham, thay in khoi_vat(p, kh[p['asset']])]
    return r
F6 = K2.F6
def duong_thu():
    """đường đi thử: [(p, q, nửa rộng, tên)], mét"""
    R = [(r['ten'], float(r['x'])/100, float(r['y'])/100, float(r['z'])/100) for r in csv.DictReader(open(DVK+'/kit/reference/thu_lang.csv', encoding='utf-8'))]; o, da = [], set()
    for a, b in zip(R, R[1:]):
        k = frozenset([(round(a[1], 2), round(a[2], 2), round(a[3], 1)), (round(b[1], 2), round(b[2], 2), round(b[3], 1))])
        if len(k) == 2 and k not in da: da.add(k); o.append((V3(*a[1:]), V3(*b[1:]), .5 if 'thapcanh' in a[0] and abs(a[3]-b[3]) > .5 else .8, a[0].replace('_ve', '')+'>'+b[0].replace('_ve', '')))
    return o
def tuyen_long():
    """lòng phố (nửa 2,5 m) và lòng đường bến (nửa 2 m)"""
    V = L.min_(L.PHO); noi, bo, goc, dau = L.ben(); D = np.vstack([np.linspace((-55, 78), noi, 6), np.linspace(noi, goc, 60)[1:]]); return [('phố', V, L.RONG_PHO/2), ('đường bến', D, L.RONG_BEN/2)]
def cach_doan(P, a, b):
    """khoảng cách 2D từ các điểm P tới đoạn ab, kèm tham số t"""
    d = b[:2]-a[:2]; t = np.clip(((P[:, :2]-a[:2])@d)/max(1e-9, d@d), 0, 1); return np.linalg.norm(P[:, :2]-a[:2]-t[:, None]*d, axis=1), t
def day_bao(H, n=5):
    """điểm lấp trong hình chiếu bao lồi để đo cách đường"""
    c = H.mean(0); return np.vstack([c+(H-c)*k for k in np.linspace(0, 1, n)])
_m = {}
def mau():
    if not _m: _m.update(doc(BC8+'mau_do.json')); _m.update(doc(BC7+'mau_tran.json') if os.path.exists(BC7+'mau_tran.json') else {})
    return _m
def bao(ten):
    m = mau(); k = ten.replace('SM_LangDo_', '').replace('SM_Lang_', 'T_'); return np.array(m[k]['bao']) if k in m else None
def ma_tran(p): return ue_mt(p.get('pitch', 0), p['yaw'], p.get('roll', 0))*p.get('scale', 1), V3(p['x'], p['y'], p['z'])/100
def the_gioi(p, H=None): M, o = ma_tran(p); return (bao(p['asset']) if H is None else H)@M.T+o

# chỗ 11 sạp lúc bày hàng (cm): nhận sạp theo vị trí, để thêm bớt sạp không làm lệch hàng
SAP = [(-4020, 7358), (-4780, 7358), (-5160, 6700), (-4780, 6042), (-4400, 5940), (-4020, 6042), (-3742, 6320), (-1300, 7520), (-900, 8260), (1100, 7500), (2200, 7960)]
class Bay:
    """Người bày đồ. nơi: khung tọa độ nhà (x dọc mặt nhà, z ra phố, a = hướng mặt trước: 0 ra phố, 90 theo +x)."""
    def __init__(s): s.ds, s.nhom, s.b = [], '', None
    def noi(s, nhom, ma=None): s.nhom, s.b = nhom, nha(ma) if ma else None; return s
    def _ghi(s, ten, p, M, tua, **k):
        g = ue_goc(M); m = mau()[ten]; q = dict(asset=m['ten'], x=round(float(p[0])*100, 1), y=round(float(p[1])*100, 1), z=round(float(p[2])*100, 1), yaw=g[1], pitch=g[0], roll=g[2], scale=k.get('scale', 1.0), group=s.nhom, collide=m['ucx'] > 0, tua=tua); s.ds.append(q); return len(s.ds)-1
    def huong(s, a): a = math.radians(a); v = s.b['f']*math.cos(a)+s.b['t']*math.sin(a); return math.degrees(math.atan2(v[1], v[0]))
    def d(s, ten, x, z, a=0, y=0., tren=None, pitch=0, roll=0, nga=None, treo=False, lun=.0, nghieng=None):
        """nga/pitch, roll: xoay riêng trước khi quay yaw. nghieng: (dx, dz, độ) ngả đỉnh về hướng đó. tren: chỉ số vật đỡ."""
        p = tg(s.b, x, z, y); M = ue_mt(pitch, 0, roll); yaw = s.huong(a); M = ue_mt(0, yaw, 0)@M
        if nghieng: v = s.b['t']*nghieng[0]+s.b['f']*nghieng[1]; v = chuan(V3(v[0], v[1], 0)); r = math.radians(nghieng[2]); k = np.cross(V3(0, 0, 1), v); C = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); M = (np.eye(3)+math.sin(r)*C+(1-math.cos(r))*C@C)@M
        if treo: return s._ghi(ten, p, M, 'treo')
        if tren is not None: q = s.ds[tren]; p[2] = q['z']/100+mau()[q['asset'][10:]]['mat']
        p[2] -= (bao(mau()[ten]['ten'])@M.T)[:, 2].min()+lun; return s._ghi(ten, p, M, 'do' if tren is not None else 'san')
    def g(s, ten, x, y, yaw=0, pitch=0, roll=0, lun=.02, thang=False, chon=False):
        """đặt trên đất: ngả theo dốc. thang: giữ đứng; chon: phần dưới gốc nằm trong đất"""
        n = V3(0, 0, 1) if thang or chon else dat_n(x, y); M = ue_theo(n, yaw)@ue_mt(pitch, 0, roll); H = bao(mau()[ten]['ten'])@M.T
        if chon: z = dat_z(x, y)
        else: z = max(dat_z(x+h[0], y+h[1])-h[2] for h in H if h[2] < H[:, 2].min()+.12)-lun
        return s._ghi(ten, V3(x, y, z), M, 'dat')
    def ngoai(s, ten, x, z, a=0, **k): p = tg(s.b, x, z); return s.g(ten, p[0], p[1], s.huong(a), **k)
    def sap(s, i, ten, u, v, a=0, san=False, **k):
        """trên mặt sạp thứ i (u dọc, v sâu) hoặc dưới đất cạnh sạp"""
        p = min((q for q in VL if q['asset'].startswith('SM_Lang_Sap')), key=lambda q: math.hypot(q['x']-SAP[i][0], q['y']-SAP[i][1]))
        if math.hypot(p['x']-SAP[i][0], p['y']-SAP[i][1]) > 150: print('BO: sạp', i, 'không còn, bỏ', ten); return
        M = ue_mt(0, p['yaw'], 0); w = M@V3(v, u, 0)+V3(p['x'], p['y'], p['z'])/100
        if san: return s.g(ten, w[0], w[1], p['yaw']+a, **k)
        R = ue_mt(0, p['yaw']+a, 0)@ue_mt(k.get('pitch', 0), 0, k.get('roll', 0)); w[2] = p['z']/100+.96-(0 if k.get('chon') else (bao(mau()[ten]['ten'])@R.T)[:, 2].min()); return s._ghi(ten, w, R, 'sap')

# ---------------------------------------------------------------- ảnh xem thử (gọi từ l08_xem.py)
# mã: (mắt x, z, cao), (nhìn x, z, cao), tiêu cự; tọa độ nhà
GOC = dict(quanan=((3.3, .9, 1.9), (-4.6, -.9, .6), 18), quanruou=((-.6, -1.6, 1.9), (-5.2, 2.2, .7), 18), loren=((1.2, 3.6, 2.0), (4.0, -2.2, .6), 18), hiephoi=((-1.2, 2.2, 2.1), (-6.4, -2.6, .5), 18), kho=((5.8, -.6, 2.2), (-2.6, -3.6, .5), 18), nguyen=((.2, -3.6, 2.3), (-.3, 4.0, .5), 18), chuong=((0, 3.6, 2.2), (1.4, -3.0, .6), 18))
def THUYEN(tr):
    """nhìn vào mạn cháy của chiếc thuyền đầu"""
    p = [q for q in tr if 'Thuyen' in q['asset']][0]; M, o = ma_tran(p); return o+M@V3(5.2, -1.5, 3.4), o+M@V3(0, .6, .4), 26
def chay(A, X):
    import bpy
    dat_, may, den, troi, chup, vl = (X[k] for k in ('dat', 'may', 'den', 'troi', 'chup', 'vat_lieu')); do = doc(DX+'placements_lang_do.json'); tr = doc(DX+'placements_lang_tran.json')
    bvh_dat(); me = bpy.data.meshes.new('dat'); me.from_pydata((_dat['V']*[1, -1, 1]).tolist(), [], _dat['F'][:, ::-1].tolist()); me.materials.append(vl('M_LangDat')); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); bpy.context.scene.collection.objects.link(bpy.data.objects.new('dat', me)); troi(1.3, 4.5, (52, 0, 200))
    lam = lambda p: (p[0], -p[1], p[2])
    if A[0] == 'nha':
        for p in VL:
            if p['group'] != 'tran': dat_(p, DVK+'/models/moi-truong/fbx/Village/%s.fbx' % p['asset'])
        [dat_(p) for p in do]
        for m in A[1:]:
            b = nha(m); e, n, f = GOC[m]; l = den(lam(tg(b, e[0], e[1], 2.7)), 60, 1.5); c = may(lam(tg(b, *e)), lam(tg(b, *n)), f); chup(BC8+'anh/nha_%s.jpg' % m, 1600, 900, 24); bpy.data.objects.remove(l)
    elif A[0] == 'cho':
        for p in VL:
            if p['group'] != 'tran': dat_(p, DVK+'/models/moi-truong/fbx/Village/%s.fbx' % p['asset'])
        [dat_(p) for p in do]; may(lam((-36, 69.5, 14)), lam((-49, 65, 9)), 22); chup(BC8+'anh/cho.jpg', 1600, 900, 24)
    elif A[0] == 'tran':
        X['mat_phang'](500, 0, 'M_LangBien', (0, -400)); [dat_(p) for p in tr]
        P = {'1': ((-31, 152, 8.2), (-24, 200, 1.5), 26), '2': ((-15, 238, 5.0), (-26, 205, 2.0), 24), '3': THUYEN(tr)}[A[1]]; may(lam(P[0]), lam(P[1]), P[2]); chup(BC7+'anh/tran_%s.jpg' % A[1], 1600, 900, 24)
