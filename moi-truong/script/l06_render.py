# -*- coding: utf-8 -*-
"""L06: ảnh mặt phố trong Blender: địa hình, cây thật (Island.blend), cỏ đề xuất, SM_Pho_* đã xuất, nhà khối thô L02. Không lưu gì vào .blend.
blender -b --factory-startup -t 6 --python-exit-code 1 -P l06_render.py -- <thư mục ra> [cho dong gieng ben hoi mep]
Dùng lại trời, nắng, sương của a16_render.py (nạp phần đầu tệp, bỏ thành cho nhẹ). Tự dừng nếu có tệp khóa canh hoặc BUILD."""
import os, sys, glob
HD = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.insert(0, HD); sys.dont_write_bytecode = True
A_ = sys.argv[sys.argv.index('--')+1:]; RA = A_[0]; MUON = A_[1:]
s = open(HD+'/a16_render.py', encoding='utf-8').read().split('\nLK = (')[0]
for a, b in (('\ncastle()\n', '\n'), ('bo-tri/placements_grass.json', 'bo-tri/de-xuat/placements_grass.json'), ('rad=140', 'rad=60')): assert a in s, a; s = s.replace(a, b)
sys.argv = [sys.argv[0], '--', RA]; exec(compile(s, HD+'/a16_render.py', 'exec'), globals())
import l06_pho as S
def khoa():
    k = [q for q in ('canh', 'BUILD') if os.path.exists(DVK+'/pipeline/ue_final/khoa/'+q)]
    if k: print('DUNG: dang co khoa', k, flush=True); sys.exit(0)
def anh_(n, d): i = bpy.data.images.load('%s/models/moi-truong/textures/%s.png' % (DVK, n), check_existing=True); i.colorspace_settings.name = 'Non-Color' if d else 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; return i
def vat_lieu():
    m = bpy.data.materials.new('PHO'); t = NT(m); m.surface_render_method = 'DITHERED'; uv = t.n('ShaderNodeUVMap', uv_map='UVMap'); mp = t.n('ShaderNodeMapping'); t.l(uv.outputs[0], mp.inputs[0]); mp.inputs[3].default_value = (.7, .7, .7)
    def bo(n, u):
        b, q, o = [t.n('ShaderNodeTexImage', image=anh_(n+'_'+k, k != 'BC')) for k in ('BC', 'N', 'ORM')]; [t.l(u, x.inputs[0]) for x in (b, q, o)]; e = t.n('ShaderNodeSeparateColor'); t.l(o.outputs[0], e.inputs[0]); return b.outputs[0], b.outputs[1], q.outputs[0], e.outputs[1]
    CD, HD_, ND, RD = bo('Village/T_LangDaLat', uv.outputs[0]); CB, HB, NB, RB = bo('Village/T_LangBunTro', uv.outputs[0]); CM, HM, NM, RM = bo('Island/T_Moss', mp.outputs[0]); vc = t.n('ShaderNodeVertexColor', layer_name='Col'); q = t.n('ShaderNodeSeparateColor'); t.l(vc.outputs[0], q.inputs[0]); R, G, B = q.outputs[:3]; VA = vc.outputs[1]
    gp = t.n('ShaderNodeNewGeometry'); nz = t.n('ShaderNodeTexNoise'); t.l(gp.outputs['Position'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = .24; nz.inputs['Detail'].default_value = 3; n2 = t.m('MULTIPLY', t.m('SUBTRACT', nz.outputs[0], .5), 1.5); M, Ad, Su = (lambda a, b: t.m('MULTIPLY', a, b)), (lambda a, b: t.m('ADD', a, b)), (lambda a, b: t.m('SUBTRACT', a, b))
    def ss_(a, b, x): r = t.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); t.l(x, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = a, b; return r.outputs[0]
    par = lambda x: t.m('MULTIPLY', M(4., x), Su(1., x), clamp=True); w = Ad(G, M(.25, n2)); f = ss_(.34, .66, Ad(w, M(M(Su(HB, HD_), .9), par(w)))); h = Ad(M(HD_, Su(1., f)), M(HB, f)); mo_ = ss_(.36, .64, Ad(R, M(Ad(M(.5, Su(HM, h)), M(.5, n2)), t.m('MULTIPLY', R, 5., clamp=True)))); am = M(.6, t.m('ADD', Ad(.55, M(1.2, Su(1., B))), M(.6, n2), clamp=True)); vu = M(M(.6, ss_(.62, .80, Ad(Ad(M(Su(1., B), 1.5), M(.5, n2)), M(.75, Su(.55, h))))), Su(1., mo_))
    k = M(M(Ad(1., M(.3, n2)), Ad(.7, M(.3, B))), 1.); c = t.mix(1., t.mix(f, CD, CB), (lambda x: (t.l(k, x.inputs[0]), t.l(k, x.inputs[1]), t.l(k, x.inputs[2]), x.outputs[0])[-1])(t.n('ShaderNodeCombineColor')), 'MULTIPLY'); c = t.mix(M(.9, mo_), c, CM); d = M(Su(1., M(.38, am)), Su(1., M(.3, vu))); c = t.mix(Su(1., d), c, (0, 0, 0, 1)); r = Ad(M(M(Ad(M(RD, Su(1., f)), M(RB, f)), Su(1., M(.38, am))), Su(1., mo_)), M(.93, mo_)); r = Ad(M(r, Su(1., vu)), M(.08, vu))
    N = t.nrm(t.mix(M(.92, vu), t.mix(M(.8, mo_), t.mix(f, ND, NB), NM), (.5, .5, 1, 1))); b = t.n('ShaderNodeBsdfPrincipled'); t.l(c, b.inputs['Base Color']); t.l(r, b.inputs['Roughness']); t.l(N, b.inputs['Normal']); t.l(ss_(.32, .68, Ad(VA, M(M(.9, Su(h, .5)), par(VA)))), b.inputs['Alpha']); t.l(b.outputs[0], t.n('ShaderNodeOutputMaterial').inputs[0]); return m
VL = vat_lieu(); C2 = bpy.data.collections.new('Lang'); sc.collection.children.link(C2); XAM = {}
def nhap(f):
    cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); moi = set(bpy.data.objects)-cu; o = next(x for x in moi if x.type == 'MESH' and not x.name.startswith('UCX')); d, m = o.data, o.matrix_world.copy(); [bpy.data.objects.remove(x) for x in moi]; return d, m
kho = {}
for js in ('de-xuat/placements_lang_pho.json', 'placements_lang.json'):
    for e in json.load(open(S.MT+'/bo-tri/'+js, encoding='utf-8')):
        if e['group'] in ('ben', 'tran'): continue
        n = e['asset']
        if n not in kho:
            kho[n] = nhap('%s/%s.fbx' % (S.FBX, n)); mau = dict(Da=(.17, .16, .135), Gach=(.10, .065, .05), Go=(.03, .026, .022), Vach=(.18, .17, .14), Mai=(.022, .021, .02), San=(.05, .043, .036))
            for i, q in enumerate(kho[n][0].materials):
                k = q.name.split('.')[0].replace('M_Tho_', '')
                if e['group'] == 'pho': kho[n][0].materials[i] = VL; continue
                if k not in XAM: XAM[k] = bpy.data.materials.new('xam_'+k); t = NT(XAM[k]); b = t.n('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*mau[k], 1); b.inputs['Roughness'].default_value = .9; t.l(b.outputs[0], t.n('ShaderNodeOutputMaterial').inputs[0])
                kho[n][0].materials[i] = XAM[k]
        d, m = kho[n]; o = bpy.data.objects.new('l', d); C2.objects.link(o); o.matrix_world = Matrix.Translation((e['x']/100, -e['y']/100, e['z']/100)) @ Matrix.Rotation(-math.radians(e['yaw']), 4, 'Z') @ m
E.taa_render_samples = 32; hz = lambda p: float(S.L.cao(*p))
CANH = dict(cho=((-61, 49), (-42, 69), 1.7, 80), dong=((-9, 79.5), (22, 77.5), 1.7, 80), gieng=((-46.5, 69), (-40, 83), 1.7, 75), ben=((-54, 88), (-45, 122), 1.7, 75), hoi=((66, 31), (79, 8), 1.7, 85), mep=((14, 74.4), (19, 79.5), 1.25, 65))
for ten, (mat, toi, cao_, fov) in CANH.items():
    if MUON and ten not in MUON: continue
    khoa(); shot('', 0, 0, (1, 1), res=(8, 8)) if False else None; want = []; shot(ten, *mat, toi, fov, z=hz(mat)+cao_, lz=hz(toi)+(.2 if ten == 'mep' else .9), res=(1600, 800)); print('XONG', ten, flush=True)
