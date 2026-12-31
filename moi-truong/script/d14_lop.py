# -*- coding: utf-8 -*-
"""D14: bảng lớp cho nhân vật, dưới lên. mask = ảnh vùng (d14_mat_na); g = generator của Painter (curvature, AO, hướng mặt, grunge) nhân lên mask. Vùng không có trong bộ thì bỏ lớp."""
from l13_lop import ME
def dung(B, co, lop):
    m = lambda t: co.get('m_'+t); vua = B in ('NhaVua', 'VuongMien')
    def L(ten, vung, **k):
        if vung and not m(vung): return
        lop(ten, mask=m(vung) if vung else None, **k)
    lop('Nen', anh={'Base color': co['nen_BC'], 'Roughness': co['nen_R'], 'Metallic': co['nen_M'], 'Normal': co['nen_N']})
    # ---- da người chết: tái, mạch xanh, tím bầm, hốc mắt sẫm, lem bẩn
    L('Da tai vang', 'da', mau='C9BC9E', g=[ME(.55, .1, gr='Grunge Dirt', tl=2, gop='Normal')], mo=26)
    L('Vet tim tu mau', 'tim', mau='5B3B4C', g=[ME(.66, .1, gr='Grunge Humidity', tl=2, gop='Normal')], mo=44)
    L('Gan xanh', 'gan', mau='586A74', mo=54)
    L('Hoc mat sam', 'hoc_mat', mau='4A333B', mo=46)
    L('Nep da toi', 'da', mau='5A3E36', g=[ME(.5, .25, canh=1., khe=True, ao=.6)], mo=48)
    L('Rau lun phun', 'rau_on', mau='2C211B', mo=40)
    L('Da nhon', 'da', ro=.38, g=[ME(.45, .3, canh=1., canh_c=.5, gr='Grunge Wipe Brushed', tl=2)], mo=45)
    L('Lem ban tren da', 'ban_da', mau='3B2C20', ro=.8, g=[ME(.60, .2, gr='Grunge Dirt', tl=2, gop='Normal')], mo=22 if vua else 46)
    # ---- long bào: nhung sờn, chỉ vàng
    L('Nhung bac o nep', 'nhung', mau='BE4A56', ro=.70, g=[ME(.46, .25, canh=1., gr='Grunge Fluff', tl=2)], mo=40)
    L('Nhung sam trong nep', 'nhung', mau='32060F', ro=.95, g=[ME(.5, .2, ao=1.)], mo=40)
    L('Chi vang xin trong khe', 'theu', mau='4C3113', ro=.65, metal=.4, g=[ME(.5, .25, canh=.8, khe=True, ao=1., gr='Grunge Dirt', tl=2)], mo=55)
    L('Chi vang sang canh', 'theu', mau='EAC87C', ro=.30, metal=1, g=[ME(.5, .4, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=62)
    # ---- vải lính
    L('Vai bac nang', 'vai', mau='D9D2C2' if B == 'LinhVai' else '8C7E6A', g=[ME(.45, .25, canh=1., gr='Grunge Fluff', tl=2)], mo=42)
    L('Mo hoi', 'mo_hoi', mau='6B5C42', ro=.8, g=[ME(.66, .1, gr='Grunge Humidity', tl=2, gop='Normal')], mo=48)
    L('Mieng va', 'va', mau='8D7E66', ro=.94, metal=0, mo=72); L('Chi khau', 'chi_va', mau='CBBE9C', ro=.85, metal=0, mo=80)
    L('Vet rach', 'rach', mau='17120E', ro=.95, metal=0, mo=90); L('Gau xo soi', 'gau_xo', mau='A89B80', ro=.96, metal=0, g=[ME(.55, .4, gr='Grunge Fluff', tl=3, gop='Normal')], mo=60)
    # ---- kim loại
    L('Xich sang mat vong', 'xich', mau='B4B2AC', ro=.30, metal=1, g=[ME(.46, .4, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=55)
    L('Xich den trong khe', 'xich', mau='16130F', ro=.85, metal=.3, g=[ME(.5, .25, canh=.6, khe=True, ao=1.)], mo=62)
    L('Gi loang', 'gi', mau='5A3420', ro=.92, metal=.12, g=[ME(.62, .35, gr='Grunge Rust Fine', tl=2, gop='Normal')], mo=62)
    L('Sat xuoc sang', 'sat', mau='B5B3AE', ro=.28, metal=1, g=[ME(.5, .45, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=72)
    L('Dong xin nau', 'dong', mau='3E2D1A', ro=.75, metal=.4, g=[ME(.52, .25, canh=.8, khe=True, ao=1., gr='Grunge Dirt', tl=2)], mo=76)
    L('Dong sang canh', 'dong', mau='D2A65C', ro=.30, metal=1, g=[ME(.5, .45, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=68)
    L('Vang xin trong khe', 'vang', mau='3A230D', ro=.70, metal=.45, g=[ME(.52, .2, canh=.9, khe=True, ao=1., gr='Grunge Dirt', tl=2)], mo=84)
    L('Vang mo khong deu', 'vang', mau='9C6A24', ro=.50, metal=.9, g=[ME(.52, .2, gr='Grunge Wipe Brushed', tl=2, gop='Normal')], mo=36)
    L('Vang mon sang canh', 'vang', mau='F2CC7E', ro=.20, metal=1, g=[ME(.5, .4, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=76)
    L('Thep xuoc', 'kiem', mau='D5D6D6', ro=.20, metal=1, g=[ME(.5, .45, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=66)
    L('Trai xin chan', 'trai', mau='7A6648', ro=.5, g=[ME(.5, .2, ao=1.)], mo=50)
    # ---- da thuộc
    L('Da thuoc mon canh', 'da_thuoc', mau='9A7350' if not vua else '8A5A48', ro=.74, metal=0, g=[ME(.48, .35, canh=1., gr='Grunge Leather', tl=2)], mo=66)
    L('Da nut chan chim', 'nut', mau='2A190F', ro=.9, metal=0, mo=52)
    # ---- tóc, râu, lông: khe sợi tối, sợi nổi sáng
    L('Khe soi toi', 'toc', mau='3E3930' if vua else '120C08', ro=.8, metal=0, g=[ME(.5, .45, ao=1.)], mo=20)
    L('Soi noi sang', 'toc', mau='D8D2C4' if vua else '8A6748', ro=.78 if vua else .42, metal=0, g=[ME(.5, .6, canh=.5)], mo=12)
    L('Ngon soi ban', 'ngon', mau='7C6C50' if vua else '3A2C20', ro=.8, metal=0, mo=16 if vua else 40)
    # ---- ngựa: lông bết từng mảng, sống cơ sáng, rãnh tối, bọt mồ hôi khô
    L('Long sang song co', 'ngua', mau='A87850', ro=.62, g=[ME(.48, .3, canh=1., gr='Grunge Fluff', tl=2)], mo=20); L('Long toi ranh co', 'ngua', mau='23160F', ro=.85, g=[ME(.5, .25, canh=1., khe=True, ao=.8)], mo=28)
    L('Long bet am', 'bet', mau='2E1D13', ro=.48, g=[ME(.6, .2, gr='Grunge Humidity', tl=2, gop='Normal')], mo=34); L('Bot mo hoi kho', 'bot_mo_hoi', mau='B9AD98', ro=.9, g=[ME(.6, .2, gr='Grunge Dust Spread', tl=2, gop='Normal')], mo=42); L('Mong nut ban', 'mong', mau='2B2119', ro=.8, g=[ME(.55, .3, ao=.6, gr='Grunge Dirt', tl=2)], mo=60)
    # ---- bẩn chung, bùn, bụi, máu khô
    if B != 'VuongMien': L('Ban trong khe', 'ban', mau='1F1812', ro=.92, g=[ME(.5, .2, ao=1., gr='Grunge Dirt', tl=2)], mo=30 if vua else 62)
    L('Bun kho', 'bun', mau='54422D', ro=.96, metal=0, g=[ME(.62, .3, gr='Grunge Dirt', tl=2, gop='Normal')], mo=80); L('Bun am chan', 'bun', mau='2C2117', ro=.7, metal=0, g=[ME(.42, .35, gr='Grunge Stains Heavy', tl=2, gop='Normal')], mo=62)
    L('Bui gau ao', 'bui_gau', mau='8A7C66', ro=.96, g=[ME(.58, .2, gr='Grunge Dust Spread', tl=2, gop='Normal')], mo=48); L('Bui tran roi', 'bui_tran', mau='9A9080', ro=.96, g=[ME(.5, .2, gr='Grunge Dust Spread', tl=2, gop='Normal')], mo=22)
    L('Mau kho', 'mau', mau='3E0A08', ro=.58, metal=0, g=[ME(.86, .1, gr='Grunge Stains Heavy', tl=2, gop='Normal')], mo=88); L('Mau dong day', 'mau_day', mau='1B0505', ro=.34, metal=0, mo=85)
