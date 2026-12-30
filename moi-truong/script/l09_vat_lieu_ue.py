# -*- coding: utf-8 -*-
"""L09: M_Fauna, MI_Fauna và actor DVKFauna. Chạy trong Unreal, người điều phối gọi từ b2_vat_lieu.py và b5_canh.py. [CHUA THU] trong UE 5.9.
b2: sys.path.append(B.MT+'/script'); import l09_vat_lieu_ue as L9; thêm lambda: L9.m_fauna(khoi, VER) vào danh sách trong chinh()
dvk_bang: MI['MI_Fauna'] = ('M_Fauna', _bo('T_Fauna'), {}, {}); SLOT['Fauna'] = {'M_Fauna': 'MI_Fauna'}; ds_luoi thêm ('Fauna', 'Environment/Fauna'); nanite tắt
b5: L9.dat_fauna(sinh, luoi) sau dat_vat()"""
import os, json, unreal
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
# Dữ liệu theo từng con: Pha (rad), Bien (0 lượn, 1 đập cánh hoặc chạy hết cỡ), Chuot (1: thân nhún theo bước). Mã màu đỉnh, UV1: đầu tệp l09_dong_vat.py.
# FBX lật V của mọi kênh UV nên phải lấy 1 - UV1.y. Kết quả là độ dời trong hệ trục của lưới, cm.
DAY_DINH = '''float3 o = 0; float a = UV1.x*100, b = (1 - UV1.y)*100, cw = (VA - .5)*2;
if (VC.r > .5) {
  float y = abs(a), s = a < 0 ? -1 : 1, K = VC.g*50, d = max(y - K, 0);
  float a1 = .16 + Bien*GocVai*sin(Pha), a2 = -.10*(1 - Bien) + Bien*(GocCo*sin(Pha - 1.15) - .12), s1, c1, s2, c2; sincos(a1, s1, c1); sincos(a2, s2, c2);
  float y2 = y > K ? K + d*c2 - b*s2 : y, h2 = y > K ? d*s2 + b*c2 : b;
  o = float3(-d*Bien*.22*max(cos(Pha), 0), s*(y2*c1 - h2*s1 - y), y2*s1 + h2*c1 - b);
} else {
  if (VC.b > .01) {
    float t = T*.45 + Rand*37, i = floor(t), f = smoothstep(0, .16, frac(t));
    float2 h = frac(sin(float2(i, i + 1)*12.9898 + Rand*78.233)*43758.5453) - .5; float g = lerp(h.x, h.y, f)*GocDau*VC.b*(1 - Bien), sg, cg; sincos(g, sg, cg);
    o.xy = float2(a*cg - b*sg, a*sg + b*cg) - float2(a, b);
  }
  o.y += VC.g*(Bien*3.2*sin(Pha - 5*VC.g) + (1 - Bien)*1.1*sin(T*1.3 + Rand*40 - 3*VC.g));
  o.x += cw*Bien*1.9*cos(Pha); o.z += abs(cw)*Bien*.9*max(-sin(Pha)*sign(cw), 0);
  o.z += Chuot*Bien*.45*abs(sin(Pha))*(1 - abs(cw));
}
return o;'''
def m_fauna(khoi, VER):
    from dvk_ue import P, F1, F3, dat
    v = khoi('M_Fauna')
    if not v: return
    dat(v.m, max_world_position_offset_displacement=75.0)      # nới khung cắt theo sải cánh đang đập; cũng là mức chặn mỗi trục
    t = v.bo('', 'T_Fauna'); vc = v.E(unreal.MaterialExpressionVertexColor); rnd = v.E(unreal.MaterialExpressionPerInstanceRandom); cd = [v.E(unreal.MaterialExpressionPerInstanceCustomData, data_index=i, const_default_value=0.0) for i in range(3)]
    v.ra(v.ma('return C * T.rgb * lerp(.82, 1.14, Rand);', F3, C=(t['BC'], 'RGB'), T=v.mau('Tint', (1, 1, 1)), Rand=rnd), P.MP_BASE_COLOR)
    v.ra((t['N'], 'RGB'), P.MP_NORMAL); v.ra((t['ORM'], 'R'), P.MP_AMBIENT_OCCLUSION); v.ra((t['ORM'], 'G'), P.MP_ROUGHNESS); v.ra(v.so('Specular', .3), P.MP_SPECULAR)
    w = v.ma(DAY_DINH, F3, UV1=v.uv(1), VC=vc, VA=(vc, 'A'), Rand=rnd, T=v.E(unreal.MaterialExpressionTime), Pha=cd[0], Bien=cd[1], Chuot=cd[2], GocVai=v.so('GocVai', .78), GocCo=v.so('GocCo', .55), GocDau=v.so('GocDau', 1.9))
    x = v.E(unreal.MaterialExpressionTransform, -500, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); v.noi(w, x, ''); v.ra(x, P.MP_WORLD_POSITION_OFFSET)
    v.xong(VER, ('instance',))

LUOI = dict(luoi_qua_dau='SM_Fauna_Qua_Dau', luoi_qua_bay='SM_Fauna_Qua_Bay', luoi_mong_dau='SM_Fauna_MongBien_Dau', luoi_mong_bay='SM_Fauna_MongBien_Bay', luoi_chuot='SM_Fauna_Chuot', luoi_doi_treo='SM_Fauna_Doi_Treo', luoi_doi_bay='SM_Fauna_Doi_Bay')
def dat_fauna(sinh, luoi):
    """sinh, luoi: hàm cùng tên trong b5_canh.py. Actor phải ở gốc tọa độ."""
    J = json.load(open(DVK+'/models/moi-truong/fbx/Fauna/fauna_diem.json', encoding='utf-8')); V = unreal.Vector; L = dict(qua=unreal.DVKThu.QUA, mong_bien=unreal.DVKThu.MONG_BIEN, chuot=unreal.DVKThu.CHUOT, doi=unreal.DVKThu.DOI); a = sinh(unreal.DVKFauna, (0, 0, 0), ten='Fauna', tm='Fauna')
    def st(lop, **k):
        x = lop()
        for n, g in k.items(): x.set_editor_property(n, g)
        return x
    a.set_editor_property('dan', [st(unreal.DVKThuDan, loai=L[d['loai']], ten=d['ten'], tam=V(*d['tam']), ban_kinh=float(d['ban_kinh']), cao=float(d['cao']), so_con=int(d['so_con']), diem=[st(unreal.DVKThuDiem, vi_tri=V(*p[:3]), huong=float(p[3])) for p in d['diem']]) for d in J['dan']])
    for k, n in LUOI.items(): a.set_editor_property(k, luoi(n))      # tham chiếu cứng để lưới được đóng gói theo map
    return a
