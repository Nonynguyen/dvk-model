# -*- coding: utf-8 -*-
"""D11: ánh sáng trong lâu đài; b5_canh gọi dat_anh_sang. Cột sáng rọi ngai có nhãn DVKSangTroi: DVKWeather giảm theo mây mưa. Cường độ tính bằng candela."""
import os, math, json
D = os.path.dirname(os.path.abspath(__file__))
TROI, NEN, LUA = (.90, .95, 1.), (.76, .87, 1.), (1., .64, .33)
# phòng: chậu than / nến cháy leo lét (u, v, cao so với sàn, candela, bán kính m)
LUA_ = dict(ngai=[(-4.2, 2.2, 1.2, 26, 11), (5.6, 8.9, 1.2, 26, 11), (-5.9, 19.6, 2.4, 22, 10), (4.9, 23.6, 3.4, 22, 10)], an=[(-15, 13, 1.4, 20, 10), (-20.6, 9.4, 1.2, 14, 8)], bep=[(-20.6, 23, 1.0, 26, 10)], gac=[(-17, 6.6, 1.3, 14, 8)], hd=[(17, 4, 1.4, 16, 8)], ng=[(20.4, 13, 1.6, 20, 10)], thu=[(15, 23, 1.4, 18, 10)], hau=[(-17, 6.8, 1.3, 12, 7)], vua=[(-20.8, 13, 1.2, 22, 10)], canh=[(-15, 23, 1.3, 12, 9)], tam=[(17, 6.6, 1.3, 12, 7)], hh=[(20.6, 13, 1.3, 16, 9)], con=[(15, 26.4, 1.3, 14, 9)], giap=[(-14.6, 16.6, 1.4, 16, 9)], bau=[(15, 24, 1.4, 18, 11)], sum=[(0, 7, 1.4, 16, 9)], chi=[(-6.2, 20, 1.4, 18, 10)], cung=[(5.5, 8, 1.3, 12, 9)])
TEP = os.path.join(D, '../bo-tri/laudai_den.json')      # Python của UE không có numpy: bay_phong.py gọi ghi_den(), UE chỉ đọc tệp này
def ghi_den(L):
    P = lambda u, v, y: [round(100*float(c), 1) for c in L.dao(u, v, y)]; ds = []
    def den(ten, vt, mau, cd, bk, bong=False, tan=1., nhan='', **k): ds.append(dict(ten=ten, vt=vt, mau=mau, cd=float(cd), bk=float(bk), bong=bong, tan=tan, nhan=nhan, k=k))
    a, b = P(-.3, 23.9, 25.6), P(0, 25.75, 3.3); d = [y-x for x, y in zip(a, b)]; huong = [math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0]))]
    den('Den_RoiNgai', a, TROI, 1700, 34, True, 50., 'DVKSangTroi', inner_cone_angle=3.5, outer_cone_angle=7.5, source_radius=25.); ds[-1]['huong'] = huong
    den('Den_NguaNgai', P(0, 24.6, 6.5), TROI, 7, 13, False, .3, 'DVKSangTroi')      # sáng dội từ bậc đá quanh ngai
    for i, (v, y) in enumerate(((4, 8.5), (10.5, 9.5), (17, 9.5))): den('Den_Sanh_%d' % i, P(0, v, y), NEN, 6, 15, False, .15, 'DVKSangTroi', source_radius=120., specular_scale=.15)
    for m, R in L.R.items():
        if m in ('ngai', 'ngam'): continue
        for t in range(R[2], R[3]+1): den('Den_Nen_%s_%d' % (m, t), P((R[4]+R[6])/2, (R[5]+R[7])/2, L.TANG[t]+3.4), NEN, 1.6+.018*(R[6]-R[4])*(R[7]-R[5]), max(7., .75*math.hypot(R[6]-R[4], R[7]-R[5])), False, .1, 'DVKSangTroi', source_radius=80., specular_scale=.1)
    for m, q in LUA_.items():
        for i, (u, v, y, cd, r) in enumerate(q): den('Den_Lua_%s_%d' % (m, i), P(u, v, L.TANG[L.R[m][2]]+y), LUA, cd*.62, r, m == 'ngai' and i < 2, .5, 'DVKLua', source_radius=8.)
    json.dump(dict(den=ds, ppv=dict(vt=P(0, 14, 11.8), nua=[13.6, 21.6, 12.])), open(TEP, 'w', encoding='utf-8'), indent=1); return len(ds)
def dat_anh_sang(sinh, N):
    import unreal
    from dvk_ue import dat
    V = unreal.Vector; J = json.load(open(TEP, encoding='utf-8'))
    for e in J['den']:
        r = None
        if 'huong' in e: r = unreal.Rotator(); r.pitch, r.yaw = e['huong']
        a = sinh(unreal.SpotLight if r else unreal.PointLight, tuple(e['vt']), r, e['ten'], 'Lighting/LauDai'); c = a.get_component_by_class(unreal.LocalLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); q = [int(255*x) for x in e['mau']]
        dat(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=e['cd'], attenuation_radius=e['bk']*100, light_color=unreal.Color(r=q[0], g=q[1], b=q[2], a=255), cast_shadows=e['bong'], volumetric_scattering_intensity=float(e['tan']), **e['k']); a.set_editor_property('tags', [e['nhan']])
    p = J['ppv']; q = sinh(unreal.PostProcessVolume, tuple(p['vt']), ten='PPV_LauDai', tm='Lighting/LauDai'); e = q.get_actor_bounds(False)[1]; q.set_actor_scale3d(V(*(x*100/k for x, k in zip(p['nua'], (e.x, e.y, e.z))))); s = q.get_editor_property('settings')
    for k, x in dict(auto_exposure_bias=.1, local_exposure_shadow_contrast_scale=.7, local_exposure_highlight_contrast_scale=.6).items(): s.set_editor_property('override_'+k, True); s.set_editor_property(k, x)
    dat(q, settings=s, unbound=False, blend_radius=120., priority=3.); N.log('ánh sáng lâu đài', len(J['den']), 'đèn')
