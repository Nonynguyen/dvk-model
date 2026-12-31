# -*- coding: utf-8 -*-
"""D11: tiếng nền theo chỗ, quạ, bụi trong cột sáng rọi ngai. b5_canh gọi dat_khong_khi_lau_dai SAU L9.dat_fauna. Số liệu: pipeline/lau-dai/khong_khi_ld.py.
Mưa lọt qua lỗ trần không cần gì thêm: DVKWeather.usf hỏi độ cao mái theo từng điểm từ ảnh chụp thẳng xuống."""
def dat_khong_khi_lau_dai(sinh, N, B):
    import unreal
    from dvk_ue import dat, nap, nap_mi, EAL
    V = unreal.Vector; J = B.doc_json(B.BO_TRI+'/laudai_khong_khi.json'); so = 0
    for m in J['am']:
        w = nap(B.UE+'/Audio/'+m['tep'])
        if not w: N.canh('chưa có tiếng', m['tep']); continue
        q = sinh(unreal.AmbientSound, tuple(m['vt']), ten=m['ten'], tm='Audio/LauDai'); k = q.get_component_by_class(unreal.AudioComponent); s = k.get_editor_property('attenuation_overrides')
        dat(s, attenuate=True, spatialize=True, attenuation_shape=unreal.AttenuationShape.SPHERE, attenuation_shape_extents=V(m['trong'], 0, 0), falloff_distance=float(m['tat'])); dat(k, sound=w, override_attenuation=True, attenuation_overrides=s, volume_multiplier=float(m['to']), pitch_multiplier=float(m['cao'])); so += 1
    def st(lop, **k):
        x = lop()
        for n, g in k.items(): x.set_editor_property(n, g)
        return x
    F = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, unreal.DVKFauna)]
    if len(F) != 1: N.loi('cần đúng một actor Fauna, thấy', len(F))
    else: F[0].set_editor_property('dan', list(F[0].get_editor_property('dan'))+[st(unreal.DVKThuDan, loai=unreal.DVKThu.QUA, ten=d['ten'], tam=V(*d['tam']), ban_kinh=float(d['ban_kinh']), cao=float(d['cao']), so_con=int(d['so_con']), diem=[st(unreal.DVKThuDiem, vi_tri=V(*p[:3]), huong=float(p[3])) for p in d['diem']]) for d in J['dan']])
    a = sinh(unreal.DVKInstances, ten='INST_bui_ngai', tm='Instances/laudai_khong_khi'); c = a.get_editor_property('instances'); c.set_static_mesh(EAL.load_asset('/Engine/BasicShapes/Plane')); c.set_material(0, nap_mi('M_TanTro')); c.set_collision_profile_name('NoCollision'); c.set_cast_shadow(False)
    dat(c, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False); c.set_cull_distances(2800, 3500); c.add_instances([unreal.Transform(V(*t[:3]), unreal.Rotator(), V(t[3], t[3], 1)) for t in J['bui']], False, True)
    N.log('không khí lâu đài: tiếng', so, 'đàn quạ', len(J['dan']), 'bụi', len(J['bui']))
    import d11_lua_ue; d11_lua_ue.dat_lua(sinh, N, B, J['lua'])
