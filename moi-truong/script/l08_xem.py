# -*- coding: utf-8 -*-
"""L07, L08: ảnh xem thử bằng Eevee. Không chạy khi pipeline/ue_final/khoa có 'canh' hoặc 'BUILD' (script tự từ chối).
blender -b --factory-startup -t 6 -P l08_xem.py -- bang <1..n>     bảng mẫu, mỗi trang 20 mẫu
                                                  -- nha <mã> ...    trong nhà, khối thô + đồ
                                                  -- tran <1|2>      bãi trận
Texture T_Lang<Bộ> chưa có thì dùng màu trơn thay."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l08_lib import *
import bpy
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--')+1:]; K = DVK+'/pipeline/ue_final/khoa'
if any(os.path.exists(K+'/'+f) for f in ('canh', 'BUILD')): print('DANG KHOA, khong render'); sys.exit(3)
TX = DVK+'/models/moi-truong/textures/Village/T_Lang'; TX2 = DVK+'/models/moi-truong/textures/'
TRON = dict(Da=(.16, .155, .14), Gach=(.2, .1, .07), Vach=(.33, .29, .22), GoDam=(.075, .052, .035), VanGo=(.16, .115, .075), GoChay=(.014, .013, .013), Ngoi=(.2, .08, .05), NgoiDa=(.08, .085, .09), Rom=(.27, .2, .09), Sat=(.10, .065, .045), DaLat=(.14, .13, .12), BunTro=(.09, .08, .07), Dat=(.085, .08, .055), Bien=(.05, .08, .09), Tho_Da=(.17, .165, .15), Tho_Gach=(.2, .12, .09), Tho_Go=(.1, .075, .055), Tho_Vach=(.3, .27, .21), Tho_Mai=(.05, .045, .04), Tho_San=(.13, .1, .075))
def nut(m, kieu, **k):
    n = m.node_tree.nodes.new(kieu)
    for a, b in k.items(): setattr(n, a, b)
    return n
def vat_lieu(ten):
    m = bpy.data.materials.get(ten)
    if m and m.get('xong'): return m
    m = m or bpy.data.materials.new(ten); m['xong'] = 1; m.use_nodes = True; T = m.node_tree; T.nodes.clear(); L = T.links.new; b = nut(m, 'ShaderNodeBsdfPrincipled'); o = nut(m, 'ShaderNodeOutputMaterial'); L(b.outputs[0], o.inputs[0]); s = ten.replace('M_Lang', '').replace('M_', ''); g = TX+s if os.path.exists(TX+s+'_BC.png') else TX2+'Weapons/T_FieldWeapons' if 'Field' in ten else None; a = nut(m, 'ShaderNodeVertexColor', layer_name='Col'); sp = nut(m, 'ShaderNodeSeparateColor'); L(a.outputs[0], sp.inputs[0])
    if g:
        i = [nut(m, 'ShaderNodeTexImage') for _ in range(3)]
        for q, h in zip(i, ('BC', 'N', 'ORM')):
            q.image = bpy.data.images.load(g+'_'+h+'.png', check_existing=True)
            if h != 'BC': q.image.colorspace_settings.name = 'Non-Color'
        mau = i[0].outputs[0]; r = nut(m, 'ShaderNodeSeparateColor'); L(i[2].outputs[0], r.inputs[0]); L(r.outputs[1], b.inputs['Roughness']); L(r.outputs[2], b.inputs['Metallic']); sx = nut(m, 'ShaderNodeSeparateColor'); cx = nut(m, 'ShaderNodeCombineColor'); tr = nut(m, 'ShaderNodeMath', operation='SUBTRACT'); tr.inputs[0].default_value = 1; L(i[1].outputs[0], sx.inputs[0]); L(sx.outputs[0], cx.inputs[0]); L(sx.outputs[1], tr.inputs[1]); L(tr.outputs[0], cx.inputs[1]); L(sx.outputs[2], cx.inputs[2]); nm = nut(m, 'ShaderNodeNormalMap'); L(cx.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
    else:
        c = nut(m, 'ShaderNodeRGB'); c.outputs[0].default_value = (*TRON.get(s, (.2, .19, .17)), 1); n = nut(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 7; n.inputs['Detail'].default_value = 6; tc = nut(m, 'ShaderNodeTexCoord'); L(tc.outputs['Object'], n.inputs['Vector']); q = nut(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); q.inputs[0].default_value = .75; L(c.outputs[0], q.inputs[6]); rp = nut(m, 'ShaderNodeMapRange'); L(n.outputs[0], rp.inputs[0]); rp.inputs[3].default_value = .3; rp.inputs[4].default_value = 1.5; L(rp.outputs[0], q.inputs[7]); mau = q.outputs[2]; b.inputs['Roughness'].default_value = .88 if s != 'Sat' else .6; b.inputs['Metallic'].default_value = .6 if s == 'Sat' else 0
    if ten != 'M_FieldWeapons' and s not in ('Dat', 'Bien') and not ten.startswith('M_Tho'):
        def tron(x, k, c, he):
            q = nut(m, 'ShaderNodeMix', data_type='RGBA'); f = nut(m, 'ShaderNodeMath', operation='MULTIPLY'); f.inputs[1].default_value = he; f.use_clamp = True; L(k, f.inputs[0]); L(f.outputs[0], q.inputs[0]); L(x, q.inputs[6]); q.inputs[7].default_value = (*c, 1); return q.outputs[2]
        mau = tron(mau, sp.outputs[1], (.016, .015, .015), .95); mau = tron(mau, sp.outputs[0], (.055, .07, .022), .6); q = nut(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); q.inputs[0].default_value = .8; L(mau, q.inputs[6]); L(sp.outputs[2], q.inputs[7]); mau = q.outputs[2]
    L(mau, b.inputs['Base Color']); return m
LUOI = {}
def nhap(duong):
    """nhập một FBX, trả về lưới (bỏ UCX), nhớ lại để dùng chung"""
    if duong in LUOI: return LUOI[duong]
    cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=duong); r = None
    for o in [o for o in bpy.data.objects if o not in cu]:
        if o.type == 'MESH' and not o.name.startswith('UCX') and r is None: me = o.data; me.transform(o.matrix_world); r = me
        bpy.data.objects.remove(o)
    if r.color_attributes: r.color_attributes[0].name = 'Col'
    for i, m in enumerate(r.materials): t = m.name.split('.')[0]; r.materials[i] = vat_lieu('M_FieldWeapons' if 'FieldWeapons' in t else t)
    LUOI[duong] = r; return r
def tim(ten):
    for d in ('VillageProps', 'VillageHouse', 'Village', 'Weapons', 'Castle', 'Island'):
        p = DVK+'/models/moi-truong/fbx/%s/%s.fbx' % (d, ten)
        if os.path.exists(p): return p
    raise SystemExit('không thấy '+ten)
S_ = np.diag([1., -1., 1.])
def dat(p, duong=None):
    me = nhap(duong or tim(p['asset'])); o = bpy.data.objects.new(p['asset'], me); M = np.eye(4); M[:3, :3] = S_@ue_mt(p.get('pitch', 0), p['yaw'], p.get('roll', 0))@S_*p.get('scale', 1); M[:3, 3] = p['x']/100, -p['y']/100, p['z']/100; o.matrix_world = Matrix(M.tolist()); bpy.context.scene.collection.objects.link(o); return o
def may(p, q, tieu=28):
    c = bpy.data.cameras.new('c'); c.lens = tieu; c.clip_start = .05; c.clip_end = 900; o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(q)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o; return o
def den(v, e, co=1., mau=(1, .95, .88)): l = bpy.data.lights.new('d', 'AREA'); l.energy = e; l.size = co; l.color = mau; o = bpy.data.objects.new('d', l); o.location = v; bpy.context.scene.collection.objects.link(o); return o
def troi(k=.7, nang=3., goc=(50, 0, 35)):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = k; bpy.context.scene.world = w; l = bpy.data.lights.new('s', 'SUN'); l.energy = nang; l.angle = .05; l.color = (1, .93, .82); o = bpy.data.objects.new('s', l); o.rotation_euler = [math.radians(v) for v in goc]; bpy.context.scene.collection.objects.link(o)
def chup(f, w=1600, h=1000, mau_=32):
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = mau_
    try: s.eevee.use_raytracing = True
    except Exception: pass
    s.view_settings.view_transform = 'AgX'; s.render.resolution_x, s.render.resolution_y = w, h; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.render.filepath = f; os.makedirs(os.path.dirname(f), exist_ok=True); bpy.ops.render.render(write_still=True); print('ANH', f)
def mat_phang(co, z, vl, c=(0, 0)): me = bpy.data.meshes.new('mp'); me.from_pydata([(c[0]+x*co, c[1]+y*co, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); me.materials.append(vat_lieu(vl)); o = bpy.data.objects.new('mp', me); bpy.context.scene.collection.objects.link(o)
def chu(t, p, co=.1):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = co; c.align_x = 'CENTER'; o = bpy.data.objects.new('t', c); o.location = p; o.rotation_euler = (math.radians(62), 0, math.radians(90)); m = bpy.data.materials.get('chu') or bpy.data.materials.new('chu'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = 1; c.materials.append(m); bpy.context.scene.collection.objects.link(o)
def don(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def bang(trang):
    ds = list(json.load(open(BC8+'mau_do.json', encoding='utf-8')).items()); n = 20; ds = ds[(trang-1)*n:trang*n]; mat_phang(40, 0, 'M_LangBunTro'); troi(1.6, 6, (48, 0, 120))
    for i, (t, q) in enumerate(ds):      # mỗi ô 1 m, phóng vật cho vừa ô
        B = np.array(q['bao']); co = max(np.ptp(B[:, 0]), np.ptp(B[:, 1]), np.ptp(B[:, 2])*.9); k = .78/co; c, h = i % 5, i//5; o = dat(dict(asset=q['ten'], x=0, y=0, z=0, yaw=35)); o.scale = (k, k, k); o.location = (h*1.55, (c-2)*1.3, -min(0, B[:, 2].min()*k)); chu('%s  %.2f m  %d' % (t, max(np.ptp(B[:, j]) for j in range(3)), q['tam_giac']), (h*1.55+.66, (c-2)*1.3, .02), .075)
    may((9.6, 0, 8.6), (2.45, 0, .1), 50); chup(BC8+'anh/bang_mau_%d.jpg' % trang, 1800, 1350)
if __name__ == '__main__':
    don()
    if A[0] == 'bang': bang(int(A[1]))
    else:
        import l08_goc; l08_goc.chay(A, globals())
