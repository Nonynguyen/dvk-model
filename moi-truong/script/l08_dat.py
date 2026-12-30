# -*- coding: utf-8 -*-
"""L08: đặt đồ vào làng, ghi bo-tri/de-xuat/placements_lang_do.json (cm, trục UE, cùng khuôn placements_lang.json; thêm 'tua': vật tựa vào đâu, để kiểm).
blender -b --factory-startup --python-exit-code 1 -t 6 -P l08_dat.py    (sau l08_do.py)
Mỗi nơi một hai cụm kể chuyện, không rải đều. Tọa độ trong nhà: x dọc mặt nhà, z ra phố, a = hướng mặt trước."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l08_goc import *
import collections
def bay():
    B = Bay(); d, g, n, S = B.d, B.g, B.ngoai, B.sap
    # ---------------- Quán ăn: bữa ăn bỏ dở trên bàn dài, bếp bên trái
    B.noi('quanan', 'quanan'); d('BepLo', -5.1, -2.55); d('NoiTreo', -3.5, -3.1); d('DongCui', -2.45, -3.45, 90); d('TuDo', -1.25, -3.6); d('GioMay', -4.05, -2.2, 20)
    t = d('Ban', -3.7, -.3); d('GheDai', -3.7, .45, 2); d('GheDai', -3.75, -1.05, -3); d('DiaBanh', -4.4, -.2, 0, tren=t); d('DiaBanh', -3.3, -.42, 170, tren=t); d('CocThiec', -3.85, -.2, 30, tren=t); d('BatGo', -2.95, -.2, 60, tren=t); d('Chai', -3.75, -.5, 0, tren=t)
    t = d('Ban', -3.6, 1.75, 2); d('GheDai', -3.4, 1.12, 4); d('GheDai', -5.2, 1.0, 80, pitch=90); d('DiaBanh', -3.2, 1.7, 40, tren=t); d('CocThiec', -4.0, 1.8, 100, tren=t); d('DenLong', -4.45, 1.72, tren=t)
    t = d('BanTron', 4.5, 1.7); d('GheDau', 3.55, 1.6); d('GheDau', 5.35, 1.35, 40, pitch=88); d('CocThiec', 4.5, 1.7, 70, tren=t)
    y = 3.1; d('Giuong', 5.2, -.95, 90, y=y); d('Chau', 3.6, -1.35, y=y); d('ChanVai', 3.5, .6, 20, y=y); t = d('BanTron', 2.5, 3.6, y=y); d('Chai', 2.4, 3.65, tren=t); d('GheDau', 3.35, 3.55, y=y)
    # ---------------- Quán rượu: quầy, thùng nổ bung, ghế chất đống
    B.noi('quanruou', 'quanruou'); t = d('Quay', -4.85, .7, 90); d('CocThiec', -4.8, 1.5, 20, tren=t); d('CocThiec', -4.75, .1, 140, tren=t); d('Chai', -4.95, .8, tren=t); d('DenLong', -4.9, 2.0, tren=t); [d('ThungRuou', -5.78, z, a) for z, a in ((-.7, 90), (.1, 70), (.95, 100))]
    d('ThungRuouVo', -5.3, 3.2, 20); t = d('BanTron', .1, 2.2); d('GheDau', -.75, 2.45); d('GheDau', .85, 1.75, 50); d('GheDau', .15, 1.25, 20, pitch=88); d('CocThiec', .2, 2.3, 10, tren=t); d('BatGo', -.12, 2.1, 80, tren=t)
    t = d('GheDai', .3, 3.55, 3); d('GheDai', .25, 3.55, -6, tren=t); t = d('ThungRuou', 3.0, -3.75, 30); d('ThungRuou', 3.8, -3.8, 60); d('ThungRuou', 4.6, -3.75); d('ThungRuou', 3.9, -2.5, 80, pitch=90); d('ThungGo', 6.1, -3.5, 85)
    y = 3.2; d('Giuong', 1.15, -.3, 90, y=y); d('RuongSat', 1.2, 1.7, -90, y=y); d('GheDau', -2.72, 5.7, y=y)
    d('BienHieu', 1.15, 4.97, 0, y=4.75, treo=True); n('ChumNuoc', -4.6, 5.6)
    # ---------------- Lò rèn
    B.noi('loren', 'loren'); t = d('De', 4.15, -.35, 90); d('PhoiKiem', 4.15, -.37, 90, tren=t); d('BeLo', 2.72, -2.95); d('MangNuoc', 5.25, -1.15, 90); d('GiaVuKhi', 5.2, 1.45, -90); d('DaMai', 3.75, 1.75, 30); d('BuaKim', 3.3, -.55, 70); d('MongNgua', 3.4, -1.5); d('ThungGoVo', .75, -3.05, 90); d('ChauThan', -.35, -2.9)
    d('BuaKim', 4.75, .55, 20); d('MuSat', 4.35, 2.3); d('KhienVo', .15, 1.9, 40); d('GheDau', 3.45, .7); d('XoGieng', 4.5, -1.55, 30); d('DenLong', 5.35, 2.35)
    d('ThungRuou', -5.0, -1.4); d('BaoTai', -4.75, .75, 30); d('BaoTai', -4.45, 1.2, 100); d('DongCui', -3.3, -2.35, 90); d('GiaHang', -3.3, 1.45, 180); n('BanhXe', 5.0, 5.5); n('XeDay', -2.4, 5.6, 20)
    # ---------------- Hiệp hội: bàn hội đồng gãy đôi, rương bị cạy, sổ bay khắp sảnh
    B.noi('hiephoi', 'hiephoi'); d('BanVo', -5.7, -1.0); d('GheLungCao', -6.9, -2.0, 4); d('GheLungCao', -4.7, -2.05, -8); d('GheLungCao', -6.2, .5, 200, pitch=-88); d('GheLungCao', -8.1, -.9, 85); d('SoChay', -4.4, .4); d('SoChay', -3.5, -2.9, 70); d('SoChay', -.6, -2.6, 200)
    d('RuongSat', -7.8, -4.55); d('RuongSat', -6.35, -4.6, 8); t = d('Ban', .9, 2.25, 180); d('CanDong', .25, 2.3, 90, tren=t); d('SoBut', .85, 2.2, 180, tren=t); d('BanDo', 1.55, 2.25, 175, tren=t); d('GiaNen', -7.9, 2.2, 45); d('GiaNen', -3.7, -4.7)
    d('CoRach', -4.98, -5.36, 0, y=2.75, treo=True); d('CoRach', -6.08, -5.36, 0, y=2.75, treo=True); y = 3.4; d('GheLungCao', -6.5, 3.9, 0, y=y); d('SoChay', -6.4, 1.8, 40, y=y); d('ThungGo', -7.7, -.3, 80, y=y)
    # ---------------- Kho: hàng dồn chân tường, xe đẩy ngoài cửa
    B.noi('kho', 'kho'); d('DongBao', -5.6, -4.25); d('KienVai', -3.1, -4.2); d('GiaHang', -.3, -4.35); t = d('ThungGo', 1.35, -4.2, 4); d('ThungGo', 1.35, -4.2, 24, tren=t); d('ThungGo', 2.35, -4.2, -6); d('GioCa', 3.2, -4.25); d('GioCa', 3.95, -4.2, 90); d('ThungRuou', 5.3, -4.2); d('ThungRuou', 6.1, -4.15, 50); d('ThungGoVo', 6.0, -2.9, 0)
    d('BaoRach', -3.6, -2.7, 30); d('BaoTai', -4.45, -4.2, 60); d('DongBao', .2, -2.95); d('KienVai', -5.6, 2.75, 180); d('KienVai', -2.8, 2.75, 172); d('BaoTai', -1.75, 2.9); t = d('ThungGo', -6.7, .7, 90); d('DenLong', -6.7, .7, tren=t); d('ThungRuou', 3.4, 4.27); d('ThungRuou', 5.75, 4.27, 40); d('BaoTai', 4.6, 4.3, 80)
    d('DayThung', 2.1, 2.75); d('LuoiCa', 5.75, 1.0); d('ThangGo', 6.45, -2.2, 90, nghieng=(1, 0, 17)); d('BinhVo', 1.9, .75); n('XeDay', -4.4, 6.0, 5); n('BaoRach', -2.6, 6.4, 60); n('ThungGoVo', 4.3, 6.2, 180); n('ChumNuoc', -7.2, 5.8); n('XoGieng', -6.5, 5.95); n('ThungGo', 6.6, 5.9, 12)
    # ---------------- Nhà nguyện: ghế dài chất thành rào sau cửa, chuông rơi
    B.noi('nguyen', 'nguyen'); [d('GheNguyen', x, z, a) for x, z, a in ((-1.92, -.4, 180), (-1.95, -1.7, 183), (1.92, .9, 180), (1.95, -.4, 176))]; d('GheNguyen', -1.93, 2.15, 14); d('GheNguyen', -1.93, 2.95, 168); d('GheNguyen', -1.93, 3.62, 3, pitch=-89); d('GheNguyen', 1.93, 2.2, -15); d('GheNguyen', 1.95, 3.6, 5, pitch=-89); d('GheNguyen', 1.95, 2.95, 178, pitch=180)
    d('GiaNen', -1.55, -4.75, 0); d('GiaNen', 1.5, -4.9, 30, pitch=0); t = d('BanTho', 0, -5.75); d('CumNen', .5, -5.75, tren=t); d('CumNen', -1.0, -3.6); d('Chuong', 1.75, -2.5, 60); d('TayNai', -2.2, .85, 100); d('ChanVai', -1.65, -2.75, 90); d('BinhGom', -2.6, 1.35); d('GioMay', 1.35, -3.65)
    # ---------------- Nhà dân: chỉ nhìn vào, đồ gom sau cửa, vài món vứt trên bậc cửa
    B.noi('nha1', 'nha1'); d('Giuong', -2.85, -1.95, 90); d('KhungCui', .75, -2.2); d('NoiGang', -.9, -.8); d('ThungGo', 1.2, .8, 90); d('TayNai', .8, 3.2, 40); d('BinhVo', -2.5, 3.2); d('Chau', -3.5, 3.2)
    B.noi('nha2', 'nha2'); d('LuoiCa', -1.5, -1.1); d('GheDau', .35, -.8); d('GioCa', 1.5, -2.0); d('DayThung', 1.9, .7); n('LuoiCa', 2.7, 4.7, 120); n('GioCa', -2.2, 4.3)
    B.noi('nha3', 'nha3'); d('TuDo', -.75, -1.25, 20, pitch=-90); d('Noi', 1.2, -1.4, 30); d('ChanVai', 1.3, .4, 60); d('NoiGang', -1.7, .7, pitch=60); n('RuongSat', 2.5, 4.3, 160); n('BaoTai', -1.8, 4.2)
    B.noi('nha4', 'nha4'); t = d('Ban', 0, -1.7, 3); d('BatGo', -.4, -1.7, tren=t); d('BinhGom', .4, -1.75, tren=t); d('GheDai', .1, -.75, 5, pitch=90); d('GioMay', -1.9, .9); d('ChumNuoc', 2.8, 2.55)
    B.noi('lobanh', 'lobanh'); d('MangNhao', -2.8, -1.3, 90); t = d('Ban', -.9, -.6, 90); d('DiaBanh', -.68, .25, tren=t); d('XengBanh', -1.08, -.95, 88, tren=t); d('BaoTai', .9, -2.9); d('BaoTai', .3, -3.0, 70); n('SotTao', 1.1, 4.9, 15); d('BienHieu', 1.4, 3.83, 0, y=3.55, treo=True)
    B.noi('duoc', 'duoc'); t = d('Ban', -.9, -.2, 0); d('LoThuoc', -1.5, -.2, tren=t); d('CoiGia', -.8, -.25, tren=t); d('CanDong', -.2, -.15, 90, tren=t); d('GiaPhoi', .6, -2.0, 90); d('GiaHang', -1.8, -2.6); n('TuDo', -2.5, 5.45, 90, pitch=-90); d('LoThuoc', -2.0, 3.7)
    B.noi('chuong', 'chuong'); d('MangCo', -3.4, -2.75); d('MangCo', 3.6, -2.75); d('YenNgua', 1.6, -2.6, 90); d('BanhXe', -1.55, -2.6); d('MongNgua', 1.35, -1.5); d('MangNuoc', 2.2, 2.55); d('XoGieng', 1.2, 1.7, 50); d('BaoTai', 5.2, -2.85); n('DongCui', -2.0, 4.5, 90)
    B.noi('gaccong', 'gaccong'); d('GiaVuKhi', -1.5, -2.05); t = d('Ban', -1.5, -.2); d('SoBut', -1.7, -.2, tren=t); d('DenLong', -1.0, -.25, tren=t); d('GheDau', -2.9, -.4); d('KhienVo', .45, 3.52, 100); d('ThungRuou', 1.9, 3.25)
    # ---------------- Tháp canh
    B.noi('thapcanh', 'thapcanh'); d('ThungGo', 1.85, -1.75, 90); y = 8.4; d('ChauThan', 1.8, .4, y=y); d('BoTen', -2.0, 1.9, 200, y=y); d('GheDau', 1.95, 1.05, y=y); d('TuVa', 1.9, 1.8, 20, y=y)
    # ---------------- Chợ: mỗi sạp một nghề, sạp 7 và 10 bị tên bắn
    B.noi('cho'); S(0, 'SotTao', -.8, 0, 5); S(0, 'SotTao', -.2, .05, -8); S(0, 'CanDong', .6, 0, 0); S(0, 'BaoTai', -1.75, -.2, san=True); S(0, 'GheDau', -.6, -1.2, san=True)
    S(1, 'BinhGom', -.9, .1); S(1, 'BinhGom', -.55, -.2, 90); S(1, 'BinhVo', .3, .0); S(1, 'LoThuoc', .95, .1); S(1, 'ChumNuoc', 1.8, 0, san=True)
    S(2, 'KienVai', .1, 0, 0); S(2, 'ChanVai', 1.7, -1.5, 30, san=True); S(2, 'ThungGo', -1.75, -.1, 8, san=True); S(2, 'GiaPhoi', .2, -1.5, 0, san=True)
    S(3, 'GioCa', -.75, 0); S(3, 'GioCa', .1, .05, 60); S(2, 'LuoiCa', 2.05, -.4, 30, san=True)
    S(4, 'DiaBanh', -.6, .2, 20); S(4, 'GioMay', .1, 0); S(4, 'DiaBanh', .7, -.2, 200); S(4, 'GioMay', -1.8, .2, san=True, pitch=95); S(4, 'BaoTai', -1.8, -.75, san=True)
    S(5, 'NoiGang', .8, 0); S(5, 'BatGo', .3, .15); S(5, 'CocThiec', 1.1, .25); S(5, 'NoiGang', 1.8, .3, san=True, pitch=70)
    S(7, 'CumTen', .2, 0, chon=True); S(7, 'SotTao', -.8, 0, 10); S(7, 'GioMay', 1.7, 1.2, san=True, pitch=95); S(7, 'ThungGoVo', .2, 1.35, 90, san=True)
    S(8, 'BuaKim', -.5, 0, 80); S(8, 'MongNgua', .3, .1); S(8, 'BanhXe', -1.95, 0, san=True)
    S(9, 'BaoTai', -.6, 0); S(9, 'BaoRach', 1.85, 1.1, 0, san=True); S(9, 'DongBao', .3, -1.2, 180, san=True)
    S(10, 'CumTen', .5, 0, 90, chon=True); S(10, 'KienVai', -.6, 0, 4); S(10, 'KhienVo', -1.8, .2, 40, san=True)
    G_ = L.GIENG; g('XoGieng', G_[0]-1.35, G_[1]+.9, 40); g('MangNuoc', G_[0]+.3, G_[1]+2.0, 95); g('BinhVo', G_[0]-1.2, G_[1]+1.9, 0); g('ChumNuoc', G_[0]+1.7, G_[1]+1.2, 0)
    # ---------------- Dọc phố và khu hội
    B.noi('pho'); V = L.min_(L.PHO, 40); cd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=1))])
    def P(ten, m, le, a=0, **k):
        """m mét dọc phố từ V01, le mét lệch (dương = phía ngoài, xa tâm đảo); a so với hướng đi"""
        i = int(np.searchsorted(cd, m)); t = chuan(V[min(i+1, len(V)-1)]-V[max(i-1, 0)]); w = V3(t[1], -t[0], 0)[:2]; w = w if w@V[i] > 0 else -w; p = V[i]+w*le; return g(ten, p[0], p[1], math.degrees(math.atan2(t[1], t[0]))+a, **k)
    P('BienDuong', 9, 3.6, 80, chon=True); P('ThungGo', 14.5, -3.6, 10); P('BaoRach', 15.6, -3.8, 50); P('BanhXe', 21, 3.7)
    # rào chắn dựng vội trước ngã ra bến
    P('ThungRuou', 35, 3.7, 0, roll=90); P('GheDai', 36.6, 4.0, 95, pitch=90); P('KhienVo', 37.8, 3.6, 60); P('BoTen', 38.7, 4.1, 20); P('MuSat', 34.0, 3.5); P('ThungGo', 36.2, 4.9, 25)
    P('Khien', 92, 3.6, 0); P('BoTen', 87, 3.7, 60); P('ThungRuouVo', 84, 3.9)
    P('DongCui', 117, 3.5, 90); P('TayNai', 119.3, -3.5, 30); P('ChanVai', 120.8, -3.7, 70)
    P('XeDay', 136, 3.9, 100); P('ThungGoVo', 138.2, 3.9, 20); P('BaoTai', 139.9, 3.5); P('MuSat', 137.2, -3.3)
    P('DongCui', 154, -3.8, 90); P('ThungRuou', 155.3, -3.6); P('DenLong', 153.2, -3.4)
    P('KhienVo', 172, 3.5, 200); P('Khien', 173.2, 4.0, 40); P('CumTen', 171, 4.2, 0, chon=True)
    P('BienDuong', 186, -3.6, 200, chon=True); P('ThungGo', 180.5, -3.9, 30); P('BaoRach', 183, -3.9, 100)
    B.noi('khuhoi'); P('GheNguyen', 209, 3.9, 80); P('GheNguyen', 210.3, 4.6, 60, pitch=-89); P('KhienVo', 206.3, 3.5, 100); P('MuSat', 211.6, 3.6); P('BoTen', 207.3, 4.4, 40); P('ThungGo', 193, 3.8, 15); P('BaoTai', 194, 3.7, 60); P('BanhXe', 195.6, 3.6)
    return B.ds
def main():
    ds = bay(); os.makedirs(DX, exist_ok=True); json.dump(ds, open(DX+'placements_lang_do.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); c = collections.Counter(p['group'] for p in ds); print('TONG', len(ds), dict(c)); m = collections.Counter(p['asset'][10:] for p in ds); print('MAU DUNG', len(m)); print('KHONG DUNG', sorted(set(mau())-set(m)-{k for k in mau() if k.startswith('T_')}))
if __name__ == '__main__': main()
