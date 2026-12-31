# -*- coding: utf-8 -*-
"""D13: bảng lớp cho đồ lâu đài, dưới lên. mask = ảnh vùng (d13_mat_na), g = generator của Painter nhân lên mask. Lớp không có vùng trong bộ thì bỏ.
Dấu thời gian: đồ dùng hằng ngày tới vài hôm trước; bụi, muội, máu khô của trận trong sảnh, không có rỉ sét nhiều năm."""
from l13_lop import ME
def dung(B, co, lop):
    m = lambda t: co.get('m_'+t)
    def L(ten, vung, **k):
        if vung and not m(vung): return
        lop(ten, mask=m(vung) if vung else None, **k)
    xa = {'NgaiLung': 2, 'NgaiGhe': 2}.get(B, 3)      # độ lặp grunge
    lop('Nen', anh={'Base color': co['nen_BC'], 'Roughness': co['nen_R'], 'Metallic': co['nen_M'], 'Normal': co['nen_N']})
    # ---- gỗ chạm: lòng chạm sẫm, thếp vàng còn sót ở mặt nổi, cạnh mòn lộ gỗ
    L('Long cham dau sam', 'cham_sau', mau='140B06', ro=.82, metal=0, g=[ME(.74, .1, gr='Grunge Dirt', tl=xa, gop='Normal')], mo=70)
    L('Thep vang con sot', 'cham_cao', mau='B98A3C', ro=.40, metal=.85, cao=.006, g=[ME(.56, .55, gr='Grunge Paint Peeled', tl=xa, gop='Normal')], mo=88)
    L('Thep vang mong', 'cham_cao', mau='7C5524', ro=.52, metal=.45, g=[ME(.60, .25, gr='Grunge Dirt Scratched', tl=xa, gop='Normal')], mo=45)
    L('Go mon canh', 'go', mau='8A6A48', ro=.62, metal=0, g=[ME(.46, .4, canh=1., gr='Grunge Wood Hard', tl=xa)], mo=48)
    L('Sap danh bong go', 'go', ro=.40, g=[ME(.52, .2, gr='Grunge Wipe Brushed', tl=xa, gop='Normal')], mo=38)
    # ---- da bọc: sờn mép, nứt chân chim, bóng chỗ tựa, vết rách
    L('Da san canh chan', 'da_do', mau='5A2218', ro=.66, metal=0, g=[ME(.48, .3, canh=1., gr='Grunge Leather', tl=xa)], mo=50)
    L('Da nut chan chim', 'da_do', mau='7A4A36', ro=.86, metal=0, g=[ME(.40, .5, gr='Grunge Scratches Rough', tl=xa, gop='Normal')], mo=22)
    L('Da mon mep', 'mon', mau='74452F', ro=.86, metal=0, g=[ME(.55, .45, gr='Grunge Leather', tl=xa, gop='Normal')], mo=52)
    L('Da thuoc mon', 'da_thuoc', mau='7C5A3C', ro=.75, metal=0, g=[ME(.48, .35, canh=1., gr='Grunge Leather', tl=xa)], mo=65)
    L('Vet rach lo ruot', 'rach', mau='8F7C5C', ro=.95, metal=0, mo=88)
    L('Vai xo mep', 'vai', mau='9A917F', ro=.95, metal=0, g=[ME(.46, .3, canh=1., gr='Grunge Fluff', tl=3)], mo=45)
    # ---- kim loại
    L('Vang xin trong khe', 'vang', mau='4A2E12', ro=.66, metal=.55, g=[ME(.52, .25, canh=.8, khe=True, ao=1., gr='Grunge Dirt', tl=xa)], mo=78)
    L('Vang xuoc sang', 'vang', mau='E0BC74', ro=.26, metal=1, g=[ME(.48, .5, canh=1., gr='Grunge Scratches Rough', tl=xa)], mo=70)
    L('Thep xam', 'thep', mau='7E7C78', ro=.40, metal=.96, g=[ME(.78, .2, gr='Grunge Scratches Rough', tl=xa, gop='Normal')], mo=78)
    L('Gi loang', 'sat', mau='4E3528', ro=.90, metal=.15, g=[ME(.48, .4, gr='Grunge Rust Fine', tl=xa, gop='Normal')], mo=55)
    L('Sat ho o canh', 'sat', mau='9A958D', ro=.38, metal=.95, g=[ME(.5, .45, canh=1., gr='Grunge Scratches Rough', tl=xa)], mo=80)
    L('Da mon canh', 'da', mau='A9A496', ro=.8, metal=0, g=[ME(.5, .3, canh=1., gr='Grunge Rock', tl=xa)], mo=60)
    L('Cham tay bong', 'sang', mau='6A4326', ro=.27, g=[ME(.74, .15, gr='Grunge Wipe Brushed', tl=xa, gop='Normal')], mo=48)
    # ---- bẩn, khắc, bụi
    lop('Ban trong khe', mau='1C1611', ro=.92, g=[ME(.5, .2, ao=1., gr='Grunge Dirt', tl=xa)], mo=72)
    L('Vet chem lo go moi', 'khac', mau='A07A4E', ro=.80, metal=0, mo=85)
    lop('Bui mat tren', mau='7A7060', ro=.96, metal=0, g=[ME(.5, .15, tren=1., gr='Grunge Dust Spread', tl=xa, them=dict(ws_direction_topbottom_opacity=1.))], mo=26)
    L('Vet muc, ruou', 'vet', mau='1E1512', ro=.62, metal=0, g=[ME(.70, .2, gr='Grunge Stains Heavy', tl=xa, gop='Normal')], mo=52)
    L('Vet nuoc am', 'nuoc', mau='2A251E', ro=.55, g=[ME(.60, .2, gr='Grunge Humidity', tl=xa, gop='Normal')], mo=46)
    L('Bun ban', 'bun', mau='4A3C2B', ro=.94, metal=0, cao=.010, g=[ME(.66, .3, gr='Grunge Dirt', tl=xa, gop='Normal')], mo=82)
    L('Reu am', 'reu', mau='454B2C', ro=.95, metal=0, g=[ME(.6, .45, gr='Grunge Croncrete Moss Small', tl=2, gop='Normal')], mo=70)
    L('Muoi khoi', 'muoi', mau='12100E', ro=.94, metal=0, g=[ME(.66, .2, gr='Grunge Concrete Burnt', tl=xa, gop='Normal')], mo=88)
    # ---- máu khô: viền mỏng đỏ nâu, vũng dày gần đen
    L('Mau kho', 'mau', mau='4B130C', ro=.60, metal=0, g=[ME(.84, .1, gr='Grunge Stains Heavy', tl=xa, gop='Normal')], mo=90)
    L('Mau dong day', 'mau_day', mau='1F0705', ro=.36, metal=0, cao=.012, mo=88)
    L('Sap nen', 'sap', mau='A0906A', ro=.40, metal=0, cao=.015)
