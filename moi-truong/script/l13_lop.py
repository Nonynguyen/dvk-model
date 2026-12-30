# -*- coding: utf-8 -*-
"""L13: bảng lớp của bốn bộ, từ dưới lên. mask = ảnh vùng (l13_mat_na.py); g = generator của Painter nhân lên mask đó.
ME: Mask Editor, đọc curvature, AO, world space normal đã bake, trộn với một grunge có sẵn của Painter chiếu ba mặt."""
def ME(can=.5, tuong=.0, canh=0., ao=0., tren=0., gr=None, tl=2, gop='Multiply', do=1., khe=False, canh_c=.6, them=None):
    """can, tuong: global balance, contrast. canh: độ đậm curvature; khe: đảo curvature; ao: chỉ lấy chỗ khuất; tren: mặt ngửa lên trời; gr: grunge"""
    v = dict(curvature_opacity=canh, ao_opacity=ao, ws_opacity=tren, global_balance=can, global_contrast=tuong, texture_opacity=do if gr else 0)
    if canh: v.update(curvature_blendmode='Normal', curvature_contrast=canh_c, curvature_invert=khe)
    if ao: v.update(ao_blendmode='Normal' if not canh else 'Max (Lighten)', ao_invert=True)
    if tren: v.update(ws_blendmode='Normal')
    if gr: v.update(texture_blendmode=gop, texture_scale=tl, texture_triplanar=True)
    v.update(them or {}); return ('Mask Editor', v, {'Texture': gr} if gr else {})
def dung(B, co, lop):
    m = lambda t: co.get('m_'+t)
    def L(ten, vung, **k):      # bỏ lớp nếu bộ này không có vùng đó
        if vung and not m(vung): return
        lop(ten, mask=m(vung) if vung else None, **k)
    lop('Nen', anh={'Base color': co['nen_BC'], 'Roughness': co['nen_R'], 'Metallic': co['nen_M'], 'Normal': co['nen_N']})
    # ---- sơn (khiên, biển hiệu, thuyền): bong theo cạnh và grunge
    son = {'VaiDa': ('3C4A50', 'A39A80'), 'Thuyen': ('4B5A50', '8F8A78')}.get(B)
    if son:
        bong = [ME(.72, .5, gr='Grunge Paint Peeled', tl=2, gop='Normal')]      # mòn ở cạnh do lớp Go mon canh nằm trên lo
        L('Lot son xam', 'son1', mau='6E685C', ro=.86, metal=0, g=[ME(.70, .5, gr='Grunge Paint Scratched', tl=2, gop='Normal')], mo=70)
        L('Son nen', 'son1', mau=son[0], ro=.68, metal=0, cao=.012, g=bong); L('Son hoa tiet', 'son2', mau=son[1], ro=.7, metal=0, cao=.014, g=bong)
        L('Vong xoan mui thuyen', 'mat', mau='A98F58', ro=.72, metal=0, cao=.012, g=bong[:1])
        L('Hac in duoi muc nuoc', 'hacin', mau='1E1C1A', ro=.55, metal=0, cao=.008, g=[ME(.66, .4, gr='Grunge Leaky Paint', tl=2, gop='Normal')])
    # ---- vải, da, gốm: chi tiết riêng
    L('Men xanh xam', 'men', mau='56706C', ro=.26, metal=0, cao=.01, g=[ME(.80, .3, gr='Grunge Spots', tl=3, gop='Normal')])
    L('Soc det', 'soc', mau='4E5356', ro=.9, metal=0, g=[ME(.62, .3, gr='Grunge Fluff', tl=3, gop='Normal')], mo=80)
    L('Mieng va', 'va', mau='6B5C45', ro=.93, metal=0, mo=75); L('Vien det', 'vien', mau='5A4A44', ro=.9, metal=0, mo=85)
    L('Chi khau', 'chi_va', mau='9A8C6E', ro=.85, metal=0, cao=.02)
    # ---- mòn cạnh theo curvature
    L('Go mon canh', 'go', mau='A3957F', ro=.72, metal=0, g=[ME(.5, .35, canh=1., gr='Grunge Wood Hard', tl=2)], mo=75)
    L('Da mon canh', 'da', mau='A9A291' if B == 'KimLoaiGom' else '8D735A', ro=.7, metal=0, g=[ME(.5, .3, canh=1., gr='Grunge Leather' if B == 'VaiDa' else 'Grunge Rock', tl=2)], mo=70)
    L('Gom mon canh', 'gom', mau='A58A74', ro=.8, metal=0, g=[ME(.5, .4, canh=1., gr='Grunge Dirt Scratched', tl=3)], mo=70)
    L('Gi loang', 'sat', mau='57392A', ro=.93, metal=.1, g=[ME(.55, .35, gr='Grunge Rust Fine', tl=2, gop='Normal')], mo=65)
    L('Sat ho o canh', 'sat', mau='8C8780', ro=.42, metal=.95, g=[ME(.5, .45, canh=1., gr='Grunge Scratches Rough', tl=2)], mo=80)
    L('Mat bong do cham tay', 'sang', mau='9A8B73' if B == 'Go' else '9A9893' if B == 'KimLoaiGom' else '84664A', ro=.38, metal=.95 if B == 'KimLoaiGom' else 0, g=[ME(.66, .2, gr='Grunge Wipe Brushed', tl=2, gop='Normal')], mo=55 if B != 'KimLoaiGom' else 90)
    # ---- bẩn khe, nước, bụi, rêu
    lop('Ban trong khe', mau='241F19', ro=.92, g=[ME(.5, .25, ao=1., gr='Grunge Dirt', tl=2)], mo=80)
    L('Vet gi chay', 'ro', mau='5B3A26', ro=.85, g=[ME(.68, .15, gr='Grunge Leak Small', tl=2, gop='Normal')], mo=75)
    L('Vet nuoc am', 'nuoc', mau='2E2A23', ro=.62, g=[ME(.6, .2, gr='Grunge Humidity', tl=2, gop='Normal')], mo=58)
    L('Vet rieng', 'vet', mau={'Go': '35211E', 'KimLoaiGom': '8E897C', 'VaiDa': '2C241D', 'Thuyen': '9B988C'}[B], ro=.7, g=[ME(.68, .2, gr='Grunge Stains Heavy', tl=2, gop='Normal')], mo=72)
    lop('Bui mat tren', mau='837B6B', ro=.96, g=[ME(.5, .15, tren=1., gr='Grunge Dust Spread', tl=2, them=dict(ws_direction_topbottom_opacity=1.))], mo=42)
    L('Reu', 'reu', mau='454B2C', ro=.95, metal=0, cao=.015, g=[ME(.60, .45, gr='Grunge Croncrete Moss Small', tl=2, gop='Normal')], mo=80)
    # ---- khắc, nung, sáp, chì
    L('Net khac, dau nung', 'khac', mau='19140F', ro=.9, metal=0, mo=85)
    L('Chi va', 'chi', mau='5C5E60', ro=.5, metal=.85); L('Me lo cot gom', 'me', mau='9C8370' if B == 'KimLoaiGom' else '8A8272', ro=.92, metal=0, mo=70)
    L('Ha bien', 'ha', mau='A7A394', ro=.88, metal=0, cao=.03)
    # ---- cháy nhiều năm trước: xém, than nguội, muội xám
    L('Chay xem', 'chay', mau='17140F', ro=.93, metal=0, g=[ME(.68, .3, gr='Grunge Charcoal', tl=2, gop='Normal')], mo=88)
    if 'than_BC' in co: L('Than nut', 'than', anh={'Base color': co['than_BC'], 'Roughness': co['than_R'], 'Normal': co['than_N']}, metal=0)
    L('Muoi day noi', 'muoi', mau='100F0E', ro=.95, metal=0, g=[ME(.7, .25, gr='Grunge Concrete Burnt', tl=2, gop='Normal')], mo=92)
    L('Tro xam dong lai', 'chay', mau='6A6761', ro=.97, metal=0, g=[ME(.42, .3, tren=1., gr='Grunge Dusty Powder Soft', tl=2, them=dict(ws_direction_topbottom_opacity=1.))], mo=40)
    L('Sap nen', 'sap', mau='A59B82', ro=.45, metal=0, cao=.02)
