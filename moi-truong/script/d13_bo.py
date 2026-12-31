# -*- coding: utf-8 -*-
"""D13: đồ vật lâu đài qua Substance Painter. CÁCH DÙNG KHUNG NÀY (bộ khác, ví dụ nhân vật, viết mô-đun riêng rồi thay các bảng dưới):
 0. Đặt DVK_TAM=<thư mục tạm>/ (có gạch chéo cuối); PYTHONUTF8=1. Bảng cần có trong mô-đun bộ: BO, TS, FBX, TEX, SPP, BC, GIU, PHAN, HE, nguon, uu, dinh, chi_tiet, lop_slot, vat_lieu.
 1. BO[bo] = [tên lưới]. Tên bộ không có dấu gạch dưới. Texture set = 'LdHero'+bo, slot 'M_LdHero'+bo, texture T_LdHero<bo>_BC|N|ORM, dự án painter/LauDai_<bo>.spp.
 2. blender -b ... -P d13_luoi.py -- <bo> thap : đọc FBX đang dùng (nguon), hàn đỉnh, chia mảnh, trải UV 0..1, ghi <TAM>/<bo>.npz, <bo>_low.fbx, FBX thay thế.
    npz: V, T, U (UV mới, theo góc), UM (UV cũ), C (màu đỉnh, góc), S (slot cũ), P (số mảnh), m (tên lưới), N (pháp tuyến), D (đảo), dich (độ dời Y của từng lưới khi bake).
 3. ... -- <bo> cao : <bo>_high.fbx, mảnh '<lưới>_%04d_high' khớp '_low'. Muốn dùng lưới cao có sẵn (điêu khắc) thì tự ghi tệp này, cùng tên mảnh, cùng 'dich'.
 4. python d13_mat_na.py <bo> (numpy, scipy, opencv, pillow) : <TAM>/kenh/<bo>_nen_{BC,N,R,M,AO}.png từ texture cũ, và <bo>_m_<mặt nạ>.png từ chi_tiet().
 5. python -B d13_spp.py <bo> het : tạo .spp, bake, dựng lớp theo d13_lop.dung(B, co, lop), xuất vào textures/LauDai, đóng. PYTHONPATH = <SubstancePainterMCP>/src, Python có numpy.
    Painter phải mở sẵn với --enable-remote-scripting, không có dự án nào mở. Một người một lúc. Không đè .spp có sẵn: dựng lại thì tự xóa tệp của mình trước.
 6. blender ... -P d13_kiem.py -- <bo> : so hình, UCX, UV, màu đỉnh với bản cũ, ghi painter/laudai/kiem.json.
 chi_tiet(m, P, N, lop, pid, H, C) trả dict mặt nạ 0..1 cho từng điểm; khóa 'cao' là mét đẩy dọc pháp tuyến, dùng chung cho lưới cao. Vì gọi trên hai bộ điểm khác nhau
    nên mọi thứ phải là hàm của tọa độ P, không dùng số ngẫu nhiên theo chỉ số điểm. Mặt nạ mới chỉ có tác dụng khi d13_lop có lớp mang tên vùng đó.
 lop(ten, mau, metal, ro, cao, anh, mask, g, mo, kieu): một lớp fill; bỏ kênh nào thì kênh đó tắt; g = [ME(...)] generator nhân lên mask ảnh; khoảng 12 giây một lớp.
 Sửa bảng lớp rồi: d13_spp.py <bo> mo, lop, xuat, dong (không bake lại). Sửa lưới: phải tao lại; tệp .assbin cạnh FBX là bản nạp sẵn, tao tự xóa.
 Máu và muội nằm trong ảnh (lấy từ màu đỉnh R, G) nên MI của bộ đặt Mau = 0, Muoi = 0; màu đỉnh vẫn giữ nguyên nghĩa."""
import os, sys, json, math, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import l13_bo as L
from l13_bo import fb, ss, o_, khoa, DVK, MT, TAM, TAU
from concurrent.futures import ThreadPoolExecutor
_vn, _tp = L.vn, ThreadPoolExecutor(6)
def vn(P, f, s=1):
    """vn của L13, chia khúc chạy nhiều luồng"""
    P = np.asarray(P, float); n = len(P)
    if n < 20000: return _vn(P, f, s)
    return np.concatenate(list(_tp.map(lambda q: _vn(q, f, s), np.array_split(P, max(6, n//60000)))))
L.vn = vn      # fb của L13 cũng dùng bản này
FBX, TEX, SPP, BC = os.environ.get('DVK_FBX_RA') or MT+'fbx/LauDaiHero/', MT+'textures/LauDai/', MT+'painter/', MT+'painter/laudai/'
TS = lambda bo: 'LdHero'+bo                      # tên texture set, slot = 'M_'+TS, texture = 'T_'+TS+'_BC|N|ORM'
_ld = lambda s: ['SM_LauDai_'+x for x in s.split()]
BO = dict(NgaiGhe=['SM_NgaiVang'], NgaiLung=['SM_NgaiVang'], GiuongVua=_ld('GiuongVua'), GiuongBa=_ld('GiuongBa NoiEm'), GoNho=_ld('GheCao KhungDet BanGuong BanCo DanLia'), GoKho=_ld('BonTam KeThung'), KeSach=_ld('KeSach'), BanGiay=_ld('BanViet BanBanDo'),
          BanTho=_ld('BanTho VongNen VongNenRoi'), RuongQuy=_ld('HomThanh RuongVang RuongDo'), MayBan=_ld('MayDa NoLon'), MayGay=_ld('MayDaGay'), MuiThuyen=_ld('MuiThuyen Thang ThangGay'), XeHuc=_ld('XeHuc'), XeChay=_ld('XeChay KhienDa'),
          VuKhi=_ld('Kiem Seax Riu Giao GiaoGay Bua XaBeng Moc Xo Duoc GiaGiap GiaKiem TuongKhien'), Cua=_ld('CanhCua_Do CanhCua_Treo'))
# một lưới chia cho nhiều bộ: (bộ, lưới) -> hàm nhận tâm mảnh (n, 3) trả về mảnh nào thuộc bộ đó
PHAN = {('NgaiGhe', 'SM_NgaiVang'): lambda c: c[:, 0] < 26.42, ('NgaiLung', 'SM_NgaiVang'): lambda c: c[:, 0] >= 26.42}
GIU = {'SM_NgaiVang': ('LdDaNgai',), 'SM_LauDai_GiuongVua': ('LdVaiDo',), 'SM_LauDai_RuongDo': ('LdVang',), 'SM_LauDai_RuongVang': ('LdVang',)}             # slot giữ vật liệu lặp cũ, không vào bộ
HE = {'SM_LauDai_'+k: 1.7 for k in 'Kiem Seax Riu Giao GiaoGay Bua XaBeng Moc Xo Duoc DanLia'.split()}                                          # hệ số điểm ảnh riêng của món (mặc định 1)
LOP_SLOT = dict(LdGoCham='go_cham', LangGoDam='go', LangVanGo='go', LangGoChay='go_chay', LangSat='sat', LangDa='da', Rock='da', LdDaNgai='da', LdDaDo='da_do', LdDaThuoc='da_thuoc', LdVang='vang', LdBao='bao', LdLong='long', LdGiap='giap')
def lop_slot(s): return LOP_SLOT.get(s) or ('vai' if s.startswith('LdVai') else 'khac')
def ten(m): return m
def nguon(m):
    """FBX hiện hành của một lưới: thư mục sau đè thư mục trước, như dvk_bang.ds_luoi"""
    r = [MT+'fbx/%s/%s.fbx' % (t, m) for t in ('LauDaiTho', 'LauDai', 'LauDaiDo', 'TuSi')]; r = [f for f in r if os.path.exists(f)]; return r[-1]
N_NEN = dict(LdGoCham=.55, LdDaDo=.75)       # phần normal texture gốc còn giữ khi lưới nhiều tam giác đã có hình chạm
DINH_SAT = set()                             # lưới có đinh sắt; mặc định đinh mạ vàng
def vat_lieu(slot):
    """slot -> (tiền tố texture đầy đủ đường dẫn, tint tuyến tính, lặp UV) theo bảng của dự án"""
    sys.path[:0] = [DVK+'/pipeline/ue_final']; import dvk_bang as D; k = D.MI[D.SLOT['LauDai']['M_'+slot]]; t = k[1]['BC'][:-3]; f = glob.glob(MT+'textures/*/'+t+'_BC.png'); return f[0][:-7], tuple(k[2].get('Tint', (1, 1, 1))), float(k[2].get('UV', 1))
CAO_TEX = dict(LdGoCham='LauDai/T_LdGoCham', LdDaDo='LauDai/T_LdDaDo')      # kênh A của BC là độ cao, dùng đẩy lưới nhiều tam giác
CHAM = dict(LdGoCham=.012, LdDaDo=.015)          # chiều sâu chạm, mét
# ------------------------------------------------------------ ưu tiên điểm ảnh theo chỗ (tọa độ Blender: X = v, Y = -u, Z = cao)
def uu(m, c, n):
    r = np.ones(len(c))
    if m == 'SM_NgaiVang': r = np.where(n[:, 0] > .7, .45, r); r = np.where((c[:, 2] > 6.4), r*.8, r)      # lưng quay vào tường; phần trên đầu người nhìn xa hơn
    return r
def dinh(m):
    """đinh tán trên lưới nhiều tam giác: (tâm, pháp tuyến, bán kính)"""
    D = []; A = lambda p, n, r: D.append((np.array(p, float), np.array(n, float), r))
    if m == 'SM_NgaiVang':
        v, y, k = 26., 2.45, .86
        for s in (-1, 1): [A((v+.50, s*.575*k, z), (-1, 0, 0), .0125) for z in np.arange(y+.60, y+2.62, .084)]
        [A((v+.48, u*k, y+2.685), (-1, 0, 0), .0105) for u in np.linspace(-.56, .56, 14)]; [A((v-.33, u*k, y+.43), (-1, 0, 0), .0115) for u in np.linspace(-.49, .49, 14)]
        for s in (-1, 1):
            [A((v-.645, s*u*k, y+.85), (-1, 0, 0), .010) for u in np.linspace(.52, .86, 6)]; [A((v+z, s*(.86+.025)*k, y+.85), (0, s, 0), .010) for z in np.arange(-.60, .44, .078)]; [A((v+z, s*(.52-.025)*k, y+.85), (0, -s, 0), .010) for z in np.arange(-.60, .40, .078)]
    return D
NGOAI = set(_ld('MayDa MayDaGay NoLon MuiThuyen Thang ThangGay XeHuc XeChay KhienDa'))      # đồ công thành ngoài trời: bùn, mưa
THEP = set(_ld('Kiem Seax Riu Giao GiaoGay GiaKiem TuongKhien')); DAM_MAU = set(_ld('Kiem Seax Riu Giao GiaoGay'))      # lưỡi thép; vũ khí rơi trong trận
CHEM = {'SM_LauDai_'+k: v for k, v in dict(CanhCua_Do=60, CanhCua_Treo=60, TuongKhien=70, KhienDa=60, XeHuc=60, GiuongVua=10, GheCao=14, BanTho=8, KeThung=16, MayDa=30, MayDaGay=60, NoLon=24, XeChay=16, GiaKiem=8, BanViet=10, BanBanDo=10).items()}
def chem(P, n, hat, dai=(.05, .14), w=.0028):
    """nhát chém, vết cứa: n mặt phẳng ngẫu nhiên trong hộp bao, chỉ hiện nơi chạm bề mặt. Theo tọa độ nên lưới và ảnh khớp nhau"""
    r = np.random.default_rng(hat); lo, hi = chem.hop; k = np.zeros(len(P))
    for _ in range(n*6):
        c = r.uniform(lo, hi); nn = r.normal(size=3); nn /= np.linalg.norm(nn); l = r.uniform(*dai); q = np.flatnonzero((np.abs(P-c) < l).all(1))
        if len(q): d = P[q]-c; e = np.linalg.norm(d, axis=1)/l; k[q] = np.maximum(k[q], o_(d@nn, w*np.sqrt(np.clip(1-e*e, 0, 1)), .0016)*(e < 1))
    return k
CHI_CAO = False       # d13_luoi.cao bật: chỉ cần 'cao', bỏ qua mặt nạ nặng
L.dinh = dinh      # _dinh_mask của L13 gọi dinh theo tên trong mô-đun của nó
# ------------------------------------------------------------ mặt nạ
def mau_muoi(P, R, G, H):
    """máu khô, muội: cùng công thức M_LauDai nhưng tính ở độ phân giải ảnh. Trả (viền mỏng, vũng dày, muội)"""
    n1, n2 = .8*fb(P, 26, 41, 4), .8*fb(P, 160, 47, 2); q = R+(.75*n1+.55*n2+.25*(.5-H))*np.clip(R*6, 0, 1); return ss(.42, .58, q), ss(.55, .95, R+.8*n1)*ss(.45, .6, q), np.clip(G*(1+1.2*n2), 0, 1)
# tâm nến (x, y) và bán kính sáp chảy, mét
NEN = {'SM_LauDai_BanViet': ([(.12, -.54)], .15), 'SM_LauDai_BanTho': ([(.28, .62), (.55, .35), (.42, -.45)], .20), 'SM_LauDai_VongNen': ([(a*.58, b*.24) for a in (-1, 1) for b in (-1, 1)]+[(a*.24, b*.58) for a in (-1, 1) for b in (-1, 1)], .085),
       'SM_LauDai_VongNenRoi': ([(x, s*y) for s in (-1, 1) for x, y in ((.17, .24), (.50, .58), (.97, .58), (1.31, .24))], .085)}
def chi_tiet(m, P, N, lop, pid, H, C):
    """P, N: điểm và pháp tuyến; lop: chất (LOP_SLOT); H: độ cao texture gốc 0..1; C: màu đỉnh gốc. Trả dict mặt nạ 0..1, 'cao' = đẩy thêm (m)"""
    x, y, z = P.T; O = np.zeros(len(P)); I = lambda *t: np.isin(lop, t).astype(float); Z = {}; g1, g2 = fb(P, 5, 3), fb(P, 17, 7); up = np.clip(N[:, 2], 0, 1); cao = O.copy()
    dau = O if CHI_CAO else L._dinh_mask(m, P, N)[0]; Z['dinh'] = dau
    ch = I('go_cham')*(1-dau); Z['cham_cao'] = ch*ss(.60, .92, H); Z['cham_sau'] = ch*(1-ss(.16, .42, H)); Z['go'] = I('go', 'go_cham', 'go_chay')*(1-dau); Z['sat'] = I('sat'); Z['vang'] = np.maximum(I('vang'), dau); Z['da'] = I('da'); Z['da_do'] = I('da_do')*(1-dau); Z['da_thuoc'] = I('da_thuoc'); Z['vai'] = I('vai', 'long'); Z['bao'] = I('bao')
    ld = I('go_cham', 'da_do', 'da_thuoc', 'vang', 'vai', 'bao', 'long', 'giap'); a, b, mu = (O, O, O) if CHI_CAO else mau_muoi(P, C[:, 0]*ld, C[:, 1], H); Z['mau'], Z['mau_day'], Z['muoi'] = a, b, mu; Z['reu'] = C[:, 0]*(1-ld)*ss(-.3, .4, g2)
    Z['sang'], Z['mon'], Z['khac'], Z['sap'], Z['rach'] = (O.copy() for _ in range(5))
    Z['bun'], Z['nuoc'], Z['thep'], Z['vet'] = (O.copy() for _ in range(4)); goo = Z['go']; san = .14+.05*g1+.03*g2
    if m in CHEM: Z['khac'] = chem(P, CHEM[m], sum(map(ord, m)))*np.maximum(goo, .6*I('da_thuoc', 'vai')); cao -= .0045*Z['khac']
    if m in NGOAI: Z['bun'] = np.clip(ss(.55, .0, z+.16*g1+.07*g2), 0, 1); Z['nuoc'] = goo*ss(-.1, .5, fb(P, (7, 7, 1.2), 23))*.8
    elif m != 'SM_NgaiVang' and m not in DAM_MAU: Z['nuoc'] = goo*ss(san, san-.09, z)*(P[:, 2].min() < .3 if len(P) else 0)
    if m in THEP: Z['thep'] = Z['sat']
    if m in DAM_MAU: d = x*{'SM_LauDai_Riu': 1}.get(m, 1); q = np.clip((d-.08)/.3, 0, 1)*Z['sat']; Z['mau'] = np.maximum(Z['mau'], q*ss(-.05, .25, fb(P, 22, 61, 4)+.15)*(not CHI_CAO)); Z['sang'] = goo*np.exp(-((x+.05)/.35)**2)*.8
    if m == 'SM_LauDai_BonTam': Z['nuoc'] = np.maximum(Z['nuoc'], goo*ss(-.35, .25, fb(P, (9, 9, 1.4), 31)+.8*(z-.35)))
    if m in ('SM_LauDai_BanViet', 'SM_LauDai_BanBanDo', 'SM_LauDai_BanCo'): Z['vet'] = (up > .8)*np.maximum(goo, I('bao'))*ss(.30, .42, fb(P, 11, 37, 4))
    if m in ('SM_LauDai_GheCao', 'SM_LauDai_BanViet', 'SM_LauDai_BanGuong', 'SM_LauDai_KhungDet', 'SM_LauDai_NoiEm', 'SM_LauDai_DanLia'): Z['sang'] = np.maximum(goo, I('da_do'))*(.35+.65*up)*ss(-.1, .5, fb(P, 6, 43, 3))*ss(.3, .5, z+(m[-5:] == 'DanLia'))
    if m in NEN and len(P):      # sáp nến chỉ chảy quanh chỗ có nến
        q, r = NEN[m]; d = np.min([np.hypot(x-a_, y-b_) for a_, b_ in q], 0); Z['sap'] = (up > .55)*ss(.38, .46, fb(P, 16, 53, 3)+.5*ss(r, r*.35, d))*ss(r, r*.6, d+.02*g2)*(z > .7 if 'Roi' not in m else 1)*.95; cao += .0025*Z['sap']
    if m == 'SM_NgaiVang':
        v, h, u = x-26, z-2.45, -y/.86; au = np.abs(u); d = I('da_do'); g = I('go_cham')
        tay = (au > .45)*(h > .50)*(h < .95); Z['sang'] = np.maximum(tay*np.exp(-((v+.50)/.22)**2)*(up+.6*ss(.8, .84, h)), .75*tay*up*np.exp(-((v+.1)/.4)**2))*ss(-.9, .1, g2)      # chỗ bàn tay, cẳng tay tựa
        ngoi = d*(h < .6)*(au < .5); Z['sang'] = np.maximum(Z['sang'], ngoi*np.exp(-(u/.27)**2-((v-.0)/.26)**2)*.9); lung = d*(h > .55)*(au < .55); Z['sang'] = np.maximum(Z['sang'], lung*np.exp(-(u/.30)**2-((h-1.15)/.34)**2)*.7)
        cao -= .010*ngoi*np.exp(-(u/.25)**2-((v-.02)/.22)**2)
        mep = np.maximum(ngoi*np.maximum(ss(-.24, -.30, v), ss(.40, .47, au)), np.maximum(lung*ss(.45, .52, au), tay*d*np.maximum(ss(-.52, -.59, v), 0))); Z['mon'] = np.clip(mep*ss(-.7, .2, g2+.5*g1), 0, 1)
        # vết rách, chém cũ trên da: vài đường cong mảnh, mép hở
        for c, uu_, hh, gx, l in ((lung, .22, 1.95, 1.05, .19), (lung, -.31, .86, .45, .13), (lung, -.12, 2.30, 2.2, .11)):
            p, q = (u-uu_)*math.cos(gx)+(h-hh)*math.sin(gx), -(u-uu_)*math.sin(gx)+(h-hh)*math.cos(gx); w = .0065*np.sqrt(np.clip(1-(p/l)**2, 0, 1)); k = c*o_(q+.02*(p/l)**2+.004*vn(P, 40, 5), w, .003)*(np.abs(p) < l); Z['rach'] = np.maximum(Z['rach'], k)
        k = ngoi*o_((v-.12)-.25*(u-.2)+.004*vn(P, 40, 6), .0055*np.sqrt(np.clip(1-((u-.2)/.13)**2, 0, 1)), .003)*(np.abs(u-.2) < .13); Z['rach'] = np.maximum(Z['rach'], k); cao -= .006*Z['rach']
        # vết chém trên gỗ tay ngai và trụ trước: đòn gươm của trận trong sảnh
        for uu_, vv, hh, tx in ((.70, -.20, .86, .5), (.60, -.42, .86, -.35), (-.74, .05, .86, .25)):
            e = tay*(np.sign(u) == np.sign(uu_))*(h > .82)*g*o_((v-vv)-tx*(u-uu_), .0035, .0025); Z['khac'] = np.maximum(Z['khac'], e)
        for hh, s in ((1.45, -1), (1.62, -1), (2.62, 1)): e = g*(np.sign(u) == s)*(au > .6)*(N[:, 0] < -.5)*(h > 1)*o_((h-hh)-.45*(au-.74), .006*ss(.62, .70, au), .003); Z['khac'] = np.maximum(Z['khac'], e)
        cao -= .007*Z['khac']
        # sáp nến nhỏ trên tay ngai trái
        q = np.hypot(v+.30, (u+.66)*.86); w = np.arctan2(v+.30, u+.66); r = .030+.012*vn(np.c_[np.cos(w)*1.3, np.sin(w)*1.3, 0*w], 1.6, 9); Z['sap'] = ss(.004, -.004, q-r)*(h > .84)*(u < 0)*(up > .5); cao += .0045*Z['sap']
    Z['cao'] = cao; return Z
