# -*- coding: utf-8 -*-
"""D11: ngọn lửa trên chậu than. Dùng lại bộ ảnh lửa CC0 64 khung T_Lua_Flame03_hollow đã có ở FX/Lua (b10_lua.py). Một lưới instance, mỗi chậu hai tấm quay theo mắt nhìn; mọi chuyển động ở vật liệu, CPU không tốn gì.
dat_khong_khi_lau_dai gọi dat_lua. Vật liệu tự dựng ở đây, không qua b2, để khỏi dựng lại mọi vật liệu khác."""
import os
# tấm dựng từ UV nên không phụ thuộc hướng của lưới; Size.xy: rộng, cao (cm)
DUNG = '''float2 d = Cam.xy - TT.xy; d /= max(length(d), 1); float s = lerp(.82, 1.12, frac(Rand*7.31))*(1 + .05*sin(T*5.3 + Rand*60));
float3 q = float3(-d.y, d.x, 0)*(UV.x - .5)*Rong*s + float3(0, 0, 1)*(1 - UV.y)*Cao*s + float3(d*6, 0); q.xy += float2(sin(T*1.7 + Rand*40), sin(T*1.3 + Rand*70))*5*(1 - UV.y);
return TT + q - WP;'''
KHUNG = 'float k = floor(frac((T*Nhip + Rand*64 + Them)/64)*64); return (float2(fmod(k, 8), floor(k/8)) + clamp(UV, .01, .99))/8;'
MAU = '''float3 c = pow(max(lerp(A, B, frac(T*Nhip + Rand*64)) - .025, 0), 1.7); float n = c.r;
float chan = smoothstep(1, .90, UV.y)*smoothstep(0, .06, UV.y)*smoothstep(0, .05, UV.x)*smoothstep(1, .95, UV.x);
float g = .86 + .09*sin(T*11.3 + Rand*50) + .07*sin(T*17.9 + Rand*90);
return (c*Tint.rgb + n*n*float3(.55, .30, .10)*smoothstep(.45, .9, UV.y))*Sang*g*chan;'''
def m_lua_chau(N, B):
    import unreal
    from dvk_ue import VatLieu, MATDIR, P, F2, F3, ST, dat, nap, con_moi
    VER = 'lua1|'+B.md5(os.path.abspath(__file__)); p = MATDIR+'/M_LuaChau'
    if con_moi(p, VER): return nap(p)
    tex = nap(B.UE+'/FX/Lua/T_Lua_Flame03_hollow')
    if not tex: N.loi('thiếu ảnh lửa FX/Lua/T_Lua_Flame03_hollow: chạy b10_lua'); return None
    v = VatLieu(N, 'M_LuaChau'); dat(v.m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True, max_world_position_offset_displacement=200.)
    X = unreal.MaterialPositionTransformSource; goc = v.E(unreal.MaterialExpressionTransformPosition, transform_source_type=X.TRANSFORMPOSSOURCE_INSTANCE, transform_type=X.TRANSFORMPOSSOURCE_WORLD); v.noi(v.E(unreal.MaterialExpressionConstant3Vector, -1800), goc, '')
    uv, rnd, T = v.uv(0), v.E(unreal.MaterialExpressionPerInstanceRandom), v.E(unreal.MaterialExpressionTime); nhip = v.so('Nhip', 26)
    wp = v.E(unreal.MaterialExpressionWorldPosition, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    v.ra(v.ma(DUNG, F3, WP=wp, TT=goc, Cam=v.E(unreal.MaterialExpressionCameraPositionWS), UV=uv, T=T, Rand=rnd, Rong=v.so('Rong', 84), Cao=v.so('Cao', 82)), P.MP_WORLD_POSITION_OFFSET)
    A = []
    for i in (0, 1):
        e = v.E(unreal.MaterialExpressionTextureSampleParameter2D, -700, parameter_name='Anh%d' % i, texture=tex, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR); v.noi(v.ma(KHUNG, F2, T=T, Nhip=nhip, Rand=rnd, UV=uv, Them=v.E(unreal.MaterialExpressionConstant, r=float(i))), e, 'UVs'); A.append((e, 'RGB'))
    v.ra(v.ma(MAU, F3, -400, A=A[0], B=A[1], UV=uv, T=T, Nhip=nhip, Rand=rnd, Tint=v.mau('Tint', (1.25, .92, .62)), Sang=v.so('Sang', 6)), P.MP_EMISSIVE_COLOR)
    return v.xong(VER, ('instance',))
def dat_lua(sinh, N, B, ds):
    """ds: [x, y, z miệng chậu] cm"""
    import unreal
    from dvk_ue import dat, EAL
    m = m_lua_chau(N, B)
    if not m: return
    V = unreal.Vector; a = sinh(unreal.DVKInstances, ten='INST_lua_chau', tm='Instances/laudai_khong_khi'); c = a.get_editor_property('instances'); c.set_static_mesh(EAL.load_asset('/Engine/BasicShapes/Plane')); c.set_material(0, m); c.set_collision_profile_name('NoCollision'); c.set_cast_shadow(False)
    dat(c, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False); c.set_cull_distances(5500, 6500)
    c.add_instances([unreal.Transform(V(x+dx, y+dy, z), unreal.Rotator(), V(.5, .5, 1)) for x, y, z in ds for dx, dy in ((-5, 3), (6, -4))], False, True); N.log('lửa chậu than', len(ds))
