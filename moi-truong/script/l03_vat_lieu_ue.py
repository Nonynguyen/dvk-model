# -*- coding: utf-8 -*-
"""L03: vật liệu làng cho Unreal, để dán vào pipeline/ue_final. CHƯA THỬ TRONG UE; HLSL đã biên dịch thử ngoài UE bằng l03_kiem_hlsl.py.

CÁCH DÙNG
 1. b2_vat_lieu.py: chép khối "DÁN VÀO b2" (LANG, m_lang, PHO, m_lang_pho) lên trước "# --- biển và mây", thêm m_lang, m_lang_pho vào danh sách trong chinh().
 2. dvk_bang.py: MI.update(mi_lang()); SLOT['Village'].update(SLOT_LANG). (mi_lang ở khối "DÁN VÀO dvk_bang")
 3. cau_hinh.json: texture.nhom thêm "Village"; nanite.bat_nhom.Village = true; canh.khong_do_bong thêm "SM_Pho_".

MÀU ĐỈNH NHÀ VÀ ĐỒ (tuyến tính)   R rêu | G cháy (0 nguyên, 1 thành than) | B che khuất (1 sáng) | A ngẫu nhiên theo mảnh
MÀU ĐỈNH SM_Pho_*                  R rêu | G bùn tro (0 đá lát, 1 bùn)     | B che khuất, thấp = trũng, ướt | A độ phủ (mờ mép)
R = 0 thì không có rêu, G = 0 thì không có vết cháy: nhiễu chỉ làm rách mép, không tự sinh.

THAM SỐ M_Lang
 Tint          (1,1,1)  nhân màu nền
 BurnAmount    1        nhân kênh G
 ThanHinh      1        0 = chỉ ám khói (đá, gạch, ngói, sắt); 1 = bề mặt đổi hẳn sang T_LangGoChay (gỗ, rơm)
 SootAmount    .85      độ đậm ám khói
 ThanUV        1        UV của than so với UV0 (1 = ô 2 m)
 MossAmount    1        nhân kênh R
 MossUp        .5       rêu ưu tiên mặt ngửa lên trời; 0 = đều mọi hướng
 ReuUV         .7       T_Moss vốn cho ô 4 m chia 1,6..3; UV0 làng là 2 m nên hệ số nhỏ hơn
 VarAmount     .22      sáng tối theo mảnh (kênh A), kèm lệch ấm lạnh nhẹ
 Wetness       .35      sau mưa: mặt ngửa và chỗ thấp sẫm, bóng hơn
 AOVaoMau      .45      phần che khuất nhân thẳng vào màu (Lumen không thấy hết khe nhỏ)
 TanSo1, TanSo2         nhiễu thế giới chu kỳ 70 cm và 420 cm (đơn vị 1/cm)
THAM SỐ M_LangPho: Tint, MossAmount, ReuUV, Wetness, Mem (bề rộng hạt mờ mép, 0 = mép cứng theo viên đá), TanSo2

SAMPLER: M_Lang 9 texture, M_LangPho 9 texture, đều dùng Shared: Wrap (chung=True) nên chỉ tốn 1 sampler + sampler nhiễu; dưới xa mức 16."""

# ==================================================================== DÁN VÀO b2_vat_lieu.py
LANG = '''float n1 = N1 - .5, n2 = N2 - .5;
float burn = saturate(VC.g * Burn), kb = saturate(burn * 5) * saturate((1 - burn) * 6);
float b = saturate(burn + (.55*n1 + .35*n2 + .20*(.5 - HB)) * kb);
float than = ss(.36, .60, b + .30*(.5 - HC) * kb) * ThanH;     // khe than đen trước, mặt khối sau
float soot = ss(.04, .80, b) * Soot;
float up = saturate(NW.z), kr = saturate(VC.r * 5);
float m = VC.r * Moss * lerp(1, .55 + .9*up, MossUp) + (.60*n1 + .50*n2 + .35*(HM - HB)) * kr; m = ss(.32, .68, m) * kr * (1 - .45*than);
float wet = Wet * saturate(.35 + .65*up + .8*n2) * (1 - .5*m);
'''
def m_lang(khoi, VER, mau_dinh):
    import unreal
    from dvk_ue import P, F1, F3, dat
    v = khoi('M_Lang')
    if not v: return
    u0 = v.uv(); t = v.bo('', 'T_LangDa', chung=True); c = v.bo('Than_', 'T_LangGoChay', v.nhan(u0, v.so('ThanUV', 1)), True); r = v.bo('Reu_', 'T_Moss', v.nhan(u0, v.so('ReuUV', .7)), True); vc = mau_dinh(v); wp = v.E(unreal.MaterialExpressionWorldPosition)
    ch = dict(VC=vc, HB=(t['BC'], 'A'), HC=(c['BC'], 'A'), HM=(r['BC'], 'A'), NW=v.E(unreal.MaterialExpressionVertexNormalWS), N1=v.nhieu(wp, 'TanSo1', 70, 3), N2=v.nhieu(wp, 'TanSo2', 420, 2), Burn=v.so('BurnAmount', 1), ThanH=v.so('ThanHinh', 1), Soot=v.so('SootAmount', .85), Moss=v.so('MossAmount', 1), MossUp=v.so('MossUp', .5), Wet=v.so('Wetness', .35))
    ao = v.ma(LANG+'return lerp(lerp(O.r, OC.r, than), OM.r, m) * lerp(.35, 1, VC.b);', F1, O=(t['ORM'], 'RGB'), OC=(c['ORM'], 'RGB'), OM=(r['ORM'], 'RGB'), **ch)
    v.ra(v.ma(LANG+'''float3 k = BC * T.rgb * (1 + Var*(VA - .5)*2) * lerp(float3(1.04, 1, .95), float3(.96, 1, 1.05), VA) * (1 + .22*n2);
float g = dot(k, float3(.3, .59, .11)); k = lerp(k, g * float3(1.03, 1, .96), .55*soot);
k = lerp(k, k*.11 + float3(.0075, .0072, .0070), .92*soot);
k = lerp(k, CC * (1 + .5*n1), than);
float3 cm = lerp(MC * float3(1.45, 1.25, .90), MC, ss(-.15, .15, n2)) * lerp(1, .6, soot);
k = lerp(k, cm, .94*m) * lerp(1, .62, wet);
return max(k * lerp(1, lerp(.35, 1, VC.b) * lerp(1, AO, .5), AOM), 0);''', F3, BC=(t['BC'], 'RGB'), CC=(c['BC'], 'RGB'), MC=(r['BC'], 'RGB'), VA=(vc, 'A'), T=v.mau('Tint', (1, 1, 1)), Var=v.so('VarAmount', .22), AOM=v.so('AOVaoMau', .45), AO=ao, **ch), P.MP_BASE_COLOR)
    v.ra(v.ma(LANG+'float q = lerp(lerp(O.g, .93, .5*soot), OC.g, than); return clamp(lerp(q * lerp(1, .58, wet), .93, m), .2, 1);', F1, O=(t['ORM'], 'RGB'), OC=(c['ORM'], 'RGB'), **ch), P.MP_ROUGHNESS)
    v.ra(v.ma(LANG+'return O.b * (1 - than) * (1 - m) * (1 - .6*soot);', F1, O=(t['ORM'], 'RGB'), **ch), P.MP_METALLIC)
    v.ra(v.ma(LANG+'return normalize(lerp(lerp(NB, NC, than), NM, .8*m));', F3, NB=(t['N'], 'RGB'), NC=(c['N'], 'RGB'), NM=(r['N'], 'RGB'), **ch), P.MP_NORMAL)
    v.ra(ao, P.MP_AMBIENT_OCCLUSION); v.xong(VER, ('nanite', 'instance'))

# mặt phố: đá lát chuyển sang bùn tro theo độ cao, mép tan theo độ cao viên đá cộng hạt mờ; masked, chạy được với Nanite
PHO = '''float n2 = N2 - .5;
float w = VC.g + .25*n2; float f = ss(.34, .66, w + (HB - HD) * .9 * saturate(4 * w * (1 - w)));
float h = lerp(HD, HB, f);
float m = ss(.36, .64, VC.r * Moss + (.5*(HM - h) + .5*n2) * saturate(VC.r * 5));
float am = Wet * saturate(.55 + 1.2*(1 - VC.b) + .6*n2), vung = Wet * ss(.62, .80, (1 - VC.b)*1.5 + .5*n2 + .75*(.55 - h)) * (1 - m);
'''
def m_lang_pho(khoi, VER, mau_dinh):
    import unreal
    from dvk_ue import P, F1, F3, dat
    v = khoi('M_LangPho')
    if not v: return
    dat(v.m, blend_mode=unreal.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.5)
    u0 = v.uv(); d = v.bo('Da_', 'T_LangDaLat', chung=True); b = v.bo('Bun_', 'T_LangBunTro', chung=True); r = v.bo('Reu_', 'T_Moss', v.nhan(u0, v.so('ReuUV', .7)), True); vc = mau_dinh(v); wp = v.E(unreal.MaterialExpressionWorldPosition)
    ch = dict(VC=vc, HD=(d['BC'], 'A'), HB=(b['BC'], 'A'), HM=(r['BC'], 'A'), N2=v.nhieu(wp, 'TanSo2', 420, 3), Moss=v.so('MossAmount', 1), Wet=v.so('Wetness', .6))
    v.ra(v.ma(PHO+'''float3 k = lerp(CD, CB, f) * T.rgb * (1 + .30*n2) * lerp(.7, 1, VC.b); k = lerp(k, CM, .9*m);
return max(k * (1 - .38*am) * (1 - .30*vung), 0);''', F3, CD=(d['BC'], 'RGB'), CB=(b['BC'], 'RGB'), CM=(r['BC'], 'RGB'), T=v.mau('Tint', (1, 1, 1)), **ch), P.MP_BASE_COLOR)
    v.ra(v.ma(PHO+'float q = lerp(OD.g, OB.g, f); q = lerp(q * (1 - .38*am), .93, m); return lerp(q, .08, vung);', F1, OD=(d['ORM'], 'RGB'), OB=(b['ORM'], 'RGB'), **ch), P.MP_ROUGHNESS)
    v.ra(v.ma(PHO+'return normalize(lerp(lerp(lerp(ND, NB, f), NM, .8*m), float3(0, 0, 1), .92*vung));', F3, ND=(d['N'], 'RGB'), NB=(b['N'], 'RGB'), NM=(r['N'], 'RGB'), **ch), P.MP_NORMAL)
    v.ra(v.ma(PHO+'return lerp(OD.r, OB.r, f) * lerp(.55, 1, VC.b);', F1, OD=(d['ORM'], 'RGB'), OB=(b['ORM'], 'RGB'), **ch), P.MP_AMBIENT_OCCLUSION)
    # hạt mờ: nhiễu xen kẽ theo điểm ảnh, đổi theo khung hình để TSR trộn mịn
    v.ra(v.ma(PHO+'''float2 px = Parameters.SvPosition.xy + 5.588238 * View.StateFrameIndexMod8;
float hat = frac(52.9829189 * frac(dot(px, float2(.06711056, .00583715)))) - .5;
return VA + (.9*(h - .5) + Mem*hat) * saturate(4 * VA * (1 - VA));''', F1, VA=(vc, 'A'), Mem=v.so('Mem', .5), **ch), P.MP_OPACITY_MASK)
    v.xong(VER, ('nanite', 'instance'))

# ==================================================================== DÁN VÀO dvk_bang.py
BO_LANG = {
 # bộ: tham số khác mặc định
 'Da':     dict(ThanHinh=0, SootAmount=.95),
 'Gach':   dict(ThanHinh=0, SootAmount=.95),
 'Vach':   dict(ThanHinh=0, SootAmount=1, VarAmount=.12),
 'GoDam':  dict(ThanHinh=1),
 'VanGo':  dict(ThanHinh=1),
 'GoChay': dict(ThanHinh=0, SootAmount=.25, MossAmount=.8, Wetness=.25),        # đã là than: kênh G chỉ làm sẫm thêm
 'Ngoi':   dict(ThanHinh=0, SootAmount=.8, MossAmount=1.15),
 'NgoiDa': dict(ThanHinh=0, SootAmount=.7, MossAmount=1.15),
 'Rom':    dict(ThanHinh=.85, MossAmount=1.2, MossUp=.7),
 'Sat':    dict(ThanHinh=0, SootAmount=.55, MossAmount=.5, VarAmount=.12),
 'DaLat':  dict(ThanHinh=0, SootAmount=.7, Wetness=.5),                         # sàn đá trong nhà, thềm; mặt phố dùng MI_LangPho
 'BunTro': dict(ThanHinh=0, SootAmount=.5, Wetness=.5, VarAmount=.08),
}
def mi_lang():
    """Tên MI -> (vật liệu gốc, texture, tham số, tùy chọn), cùng dạng với dvk_bang.MI."""
    bo = lambda t, tien='': {tien+'BC': t+'_BC', tien+'N': t+'_N', tien+'ORM': t+'_ORM'}; chung = dict(bo('T_LangGoChay', 'Than_'), **bo('T_Moss', 'Reu_'))
    m = {'MI_Lang'+k: ('M_Lang', dict(bo('T_Lang'+k), **chung), dict(s), {}) for k, s in BO_LANG.items()}
    m['MI_LangPho'] = ('M_LangPho', dict(bo('T_LangDaLat', 'Da_'), **bo('T_LangBunTro', 'Bun_'), **bo('T_Moss', 'Reu_')), {}, {}); return m
SLOT_LANG = dict({'M_Lang'+k: 'MI_Lang'+k for k in BO_LANG}, M_LangPho='MI_LangPho')
