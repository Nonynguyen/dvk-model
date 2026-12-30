# -*- coding: utf-8 -*-
"""L10: tàn tro nguội trong phố (một lưới instance, chuyển động trong vật liệu), sương thấp ở bãi trận, tiếng nền theo chỗ. b2 gọi m_tan_tro, b5 gọi dat_khong_khi."""
TRO = '''float u = frac(T*.028 + Rand), k = smoothstep(0, .08, u)*(1 - smoothstep(.92, 1, u)); float3 l = WP - TT;
float g = T*(1.1 + Rand) + Rand*40, s, c; sincos(g, s, c);
float3 q = float3(l.x*c, l.y, l.x*s)*k;
return q - l + float3(45*sin(T*.31 + Rand*50) + 70*u, 35*sin(T*.23 + Rand*90), -380*u);'''
SUONG = dict(radial_fog_extinction=.35, height_fog_extinction=.30, height_fog_falloff=1700., height_fog_offset=0., fog_phase_g=.25)
SANG_TRONG = dict(auto_exposure_bias=.75, local_exposure_shadow_contrast_scale=.55, local_exposure_highlight_contrast_scale=.6)
def m_tan_tro(khoi, VER):
    import unreal
    from dvk_ue import P, F3, dat
    v = khoi('M_TanTro')
    if not v: return
    dat(v.m, two_sided=True, max_world_position_offset_displacement=480.)
    v.ra(v.mau('Tint', (.30, .29, .28)), P.MP_BASE_COLOR); v.ra(v.so('Roughness', 1), P.MP_ROUGHNESS); v.ra(v.so('Specular', .1), P.MP_SPECULAR)
    goc = v.E(unreal.MaterialExpressionTransformPosition, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD); v.noi(v.E(unreal.MaterialExpressionConstant3Vector, -1800), goc, '')
    v.ra(v.ma(TRO, F3, WP=v.E(unreal.MaterialExpressionWorldPosition, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), TT=goc, T=v.E(unreal.MaterialExpressionTime), Rand=v.E(unreal.MaterialExpressionPerInstanceRandom)), P.MP_WORLD_POSITION_OFFSET)
    v.xong(VER, ('instance',))
def dat_khong_khi(sinh, N, B):
    import unreal
    from dvk_ue import dat, nap, nap_mi, EAL
    V = unreal.Vector; J = B.doc_json(B.BO_TRI+'/lang_khong_khi.json')
    a = sinh(unreal.DVKInstances, ten='INST_tan_tro', tm='Instances/lang_khong_khi'); c = a.get_editor_property('instances'); c.set_static_mesh(EAL.load_asset('/Engine/BasicShapes/Plane')); c.set_material(0, nap_mi('M_TanTro')); c.set_collision_profile_name('NoCollision'); c.set_cast_shadow(False)
    dat(c, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False); c.set_cull_distances(2800, 3500); c.add_instances([unreal.Transform(V(*t[:3]), unreal.Rotator(), V(t[3], t[3], 1)) for t in J['tro']], False, True)
    for m in J['am']:
        w = nap(B.UE+'/Audio/'+m['tep'])
        if not w: N.canh('chưa có tiếng', m['tep']); continue
        q = sinh(unreal.AmbientSound, tuple(m['vt']), ten=m['ten'], tm='Audio'); k = q.get_component_by_class(unreal.AudioComponent); s = k.get_editor_property('attenuation_overrides')
        dat(s, attenuate=True, spatialize=True, attenuation_shape=unreal.AttenuationShape.SPHERE, attenuation_shape_extents=V(m['trong'], 0, 0), falloff_distance=float(m['tat'])); dat(k, sound=w, override_attenuation=True, attenuation_overrides=s)
    for i, m in enumerate(J['suong']):
        q = sinh(unreal.LocalFogVolume, tuple(m['vt']), ten='SuongBai_%d' % (i+1), tm='Lighting'); q.set_actor_scale3d(V(m['ti_le'], m['ti_le'], m['ti_le'])); dat(q.get_component_by_class(unreal.LocalFogVolumeComponent), fog_albedo=unreal.LinearColor(.80, .84, .88, 1), **SUONG)
    for m in J['toi']:
        q = sinh(unreal.PostProcessVolume, tuple(m['vt']), ten=m['ten'], tm='Lighting'); g = q.get_actor_bounds(False)[1]
        if min(g.x, g.y, g.z) < 1: N.loi(m['ten'], 'không có hộp'); continue
        q.set_actor_scale3d(V(*(n/k for n, k in zip(m['nua'], (g.x, g.y, g.z))))); r = unreal.Rotator(); r.yaw = m['yaw']; q.set_actor_rotation(r, False); s = q.get_editor_property('settings')
        for k, x in SANG_TRONG.items(): s.set_editor_property('override_'+k, True); s.set_editor_property(k, x)
        dat(q, settings=s, unbound=False, blend_radius=150., priority=2.)
    N.log('không khí: tro', len(J['tro']), 'tiếng', len(J['am']), 'sương', len(J['suong']))
