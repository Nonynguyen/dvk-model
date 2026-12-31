# -*- coding: utf-8 -*-
"""D03: vật liệu riêng của lâu đài, dvk_bang và b2_vat_lieu gọi vào. Màu đỉnh: R = máu khô, G = muội cháy, B = AO, A = số ngẫu nhiên."""
CH = '''float n1 = N1 - .5, n2 = N2 - .5;
float mau = ss(.42, .58, VC.r * Mau + (.75*n1 + .55*n2 + .25*(.5 - HB)) * saturate(VC.r * 6));
float dam = ss(.55, .95, VC.r * Mau + .8*n1); float mu = saturate(VC.g * Muoi * (1 + 1.2*n2));
'''
def m_lau_dai(khoi, VER, mau_dinh): _goc(khoi, VER, mau_dinh, 'M_LauDai'); _goc(khoi, VER, mau_dinh, 'M_LauDaiCo')      # bản Co: cờ treo bay nhẹ, tách riêng để tường và đồ không phải chịu WPO
def _goc(khoi, VER, mau_dinh, ten):
    import unreal
    from dvk_ue import P, F1, F3, dat
    v = khoi(ten)
    if not v: return
    dat(v.m, two_sided=True); t = v.bo('', 'T_LdVai', v.nhan(v.uv(), v.so('UV', 1)), True); vc = mau_dinh(v); wp = v.E(unreal.MaterialExpressionWorldPosition); ch = dict(VC=vc, HB=(t['BC'], 'A'), N1=v.nhieu(wp, 'TanSo1', 26, 4), N2=v.nhieu(wp, 'TanSo2', 160, 2), Mau=v.so('Mau', 1), Muoi=v.so('Muoi', 1))
    mu = v.ma(CH+'''float3 k = BC * T.rgb * (1 + Var*(VA - .5)*2) * (1 + .20*n2); k = lerp(k, k*.10 + .006, .93*mu);
float3 m = lerp(float3(.085, .012, .007), float3(.028, .005, .004), dam); k = lerp(k, m * (.55 + .6*HB), .90*mau); return max(k * lerp(1, lerp(.35, 1, VC.b) * lerp(1, O.r, .6), AOM), 0);''', F3, BC=(t['BC'], 'RGB'), O=(t['ORM'], 'RGB'), T=v.mau('Tint', (1, 1, 1)), VA=(vc, 'A'), Var=v.so('VarAmount', .15), AOM=v.so('AOVaoMau', .6), **ch); v.ra(mu, P.MP_BASE_COLOR)
    v.ra(v.ma(CH+'return clamp(lerp(lerp(O.g * NhamX, .95, .6*mu), lerp(.62, .38, dam), .8*mau), .12, 1);', F1, O=(t['ORM'], 'RGB'), NhamX=v.so('NhamX', 1), **ch), P.MP_ROUGHNESS); v.ra(v.ma(CH+'return O.b * (1 - mau) * (1 - .7*mu);', F1, O=(t['ORM'], 'RGB'), **ch), P.MP_METALLIC)
    if ten == 'M_LauDaiCo':      # gốc lưới ở cán cờ: càng xuống thấp càng bay xa; phần trên gốc và cờ nằm sàn đứng yên
        v.ra(v.ma('float h = saturate(-L.z/600); float a = h*h*Bien; float p = W.x*.013 + W.y*.017; return N * a * (sin(T*1.3 + p - h*4) * .7 + sin(T*2.9 + p*2 - h*9 + L.x*.02) * .3);', F3, L=v.E(unreal.MaterialExpressionLocalPosition), W=v.E(unreal.MaterialExpressionObjectPositionWS), N=v.E(unreal.MaterialExpressionVertexNormalWS), T=v.E(unreal.MaterialExpressionTime), Bien=v.so('BienDoBay', 16)), P.MP_WORLD_POSITION_OFFSET)
    v.ra(v.ma('return normalize(float3(N.xy * F, N.z));', F3, N=(t['N'], 'RGB'), F=v.so('GoGhe', 1)), P.MP_NORMAL); v.ra(v.ma('return O.r * lerp(.4, 1, VC.b);', F1, O=(t['ORM'], 'RGB'), VC=vc), P.MP_AMBIENT_OCCLUSION); v.ra(v.ma('return BC * BC * Phat;', F3, BC=(t['BC'], 'RGB'), Phat=v.so('Phat', 0)), P.MP_EMISSIVE_COLOR); v.xong(VER, ('nanite', 'instance'))
B = lambda n: {k: 'T_Ld%s_%s' % (n, k) for k in ('BC', 'N', 'ORM')}
NGUOI = ('NhaVua', 'VuongMien', 'LinhGiap', 'LinhVai', 'Ngua')
def hero():
    """bộ Painter đã xuất đủ ba ảnh"""
    import glob, os
    d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/textures/LauDai/T_LdHero'; return sorted(b for b in (f[len(d):-7] for f in glob.glob(d+'*_BC.png')) if all(os.path.exists(d+b+k) for k in ('_N.png', '_ORM.png')))
def luoi_hero():
    """lưới thay thế trong fbx/LauDaiHero chỉ dùng khi mọi bộ của nó đã có ảnh; bo.json do d13_ghi_bo.py ghi"""
    import json, os
    f = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/fbx/LauDaiHero/'; co = set(hero())
    if not os.path.exists(f+'bo.json'): return {}
    can = {}; [can.setdefault(m, set()).add(b) for b, ds in json.load(open(f+'bo.json', encoding='utf-8')).items() for m in ds]
    return {m: f.replace('\\', '/')+m+'.fbx' for m, bs in can.items() if bs <= co and os.path.exists(f+m+'.fbx')}
def mi():
    m = {'DaNgai': ('DaNgai', dict(Tint=(1.5, 1.5, 1.5), VarAmount=.25)), 'Rune': ('Rune', dict(Tint=(1.3, 1.3, 1.3))), 'Vang': ('Vang', dict(Muoi=.6)), 'Tham': ('Tham', dict(Tint=(1.1, 1, 1))), 'Kinh': ('Kinh', dict(Phat=1.6, VarAmount=0)), 'Co': ('Co', dict(VarAmount=0)), 'GoCham': ('GoCham', dict(Tint=(1.35, 1.25, 1.15))), 'DaDo': ('DaDo', dict(Tint=(1.35, 1.1, 1.1))), 'Long': ('Long', dict(Tint=(1.25, 1.02, .82))), 'Ngua': ('Long', dict(Tint=(.55, .34, .20), UV=2.2, VarAmount=.6)), 'Nguoi': ('Nguoi', dict(Tint=(.66, .62, .57), VarAmount=.05, AOVaoMau=.3)), 'Toc': ('Toc', {}), 'TocBac': ('TocBac', dict(Tint=(.72, .71, .68))), 'Giap': ('GiapXich', dict(VarAmount=.1)), 'DaThuoc': ('DaThuoc', {}), 'Vai': ('Vai', dict(Tint=(.9, .85, .75), UV=3.5))}
    for n, c in dict(VaiDo=(.34, .055, .045), VaiXanh=(.07, .11, .22), VaiNau=(.30, .19, .10), VaiLuc=(.12, .17, .08), VaiDen=(.07, .065, .06), VaiVang=(.55, .38, .12), Bao=(.58, .48, .32)).items(): m[n] = ('Vai', dict(Tint=c, VarAmount=.25, UV=3.5))
    for b in hero():      # bộ vẽ bằng Painter: màu, muội nằm sẵn trong ảnh. Đồ vật: máu cũng trong ảnh; nhân vật: máu theo màu đỉnh R để mỗi xác một khác
        n = b in NGUOI; m['Hero'+b] = ('Hero'+b, dict(Mau=1 if n else 0, Muoi=0, VarAmount=0 if n else .04, AOVaoMau=.4, **({'Tint': (.9, .9, .9)} if b == 'NhaVua' else {})))
        if b == 'Ngua':      # chăn yên
            for c, t in dict(Nau=(.27, .17, .10), Do=(.30, .045, .04)).items(): m['HeroNgua_'+c] = ('HeroNgua', dict(Tint=t, Mau=1, Muoi=0, VarAmount=0, AOVaoMau=.4))
        if b == 'LinhVai':      # áo nhuộm: cùng ảnh, khác màu
            for c, t in dict(Xanh=(.085, .12, .19), Nau=(.27, .17, .10), Luc=(.10, .15, .085), Vang=(.40, .28, .11), Bao=(.52, .44, .32)).items(): m['HeroLinhVai_'+c] = ('HeroLinhVai', dict(Tint=t, Mau=1, Muoi=0, VarAmount=0, AOVaoMau=.4))
    return {'MI_Ld'+k: ('M_LauDaiCo' if k == 'Co' else 'M_LauDai', B(t), s, {}) for k, (t, s) in m.items()}
SLOT = {'M'+k[2:]: k for k in mi()}
