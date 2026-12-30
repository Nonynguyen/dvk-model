# -*- coding: utf-8 -*-
"""Render xem thử nhà L04/L05 từ blender/Village_<mã>.blend. Tự chờ khi có khóa canh/BUILD trong pipeline/ue_final/khoa.
blender -b --factory-startup -t 6 -P l04_xem.py -- <thư mục ra> <mã> [ngoai cheo sau ngam trong1 trong2 trong3 …]
blender -b --factory-startup -t 6 -P l04_xem.py -- <thư mục ra> bong          bóng đen 15 nhà"""
import os, sys, math, json, time, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
from l04_bo import DVK, L, T
import l04_nha as N
KH = DVK+'/pipeline/ue_final/khoa'; TX = DVK+'/models/moi-truong/textures/Village/'; OUT = None; sc = bpy.context.scene
def cho():
    t = time.time()
    while os.path.exists(KH+'/canh') or os.path.exists(KH+'/BUILD'):
        if time.time()-t > 540: print('CHO_KHOA', flush=True); sys.exit(3)
        time.sleep(3)
def vat_lieu(m):
    bo = m.name.split('.')[0].replace('M_Lang', ''); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = lambda t: nt.nodes.new('ShaderNode'+t); l = nt.links.new; b = n('BsdfPrincipled'); o = n('OutputMaterial'); l(b.outputs[0], o.inputs[0]); c = n('VertexColor'); c.layer_name = 'Col'; s = n('SeparateColor'); l(c.outputs[0], s.inputs[0])
    def anh(h, mau):
        p = TX+'T_Lang%s_%s.png' % (bo, h); t = n('TexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.image.colorspace_settings.name = 'sRGB' if mau else 'Non-Color'; return t
    def tron(f, a, k, kieu='MIX'):
        x = n('Mix'); x.data_type = 'RGBA'; x.blend_type = kieu; x.clamp_factor = True; (l(f, x.inputs[0]) if not isinstance(f, float) else setattr(x.inputs[0], 'default_value', f)); l(a, x.inputs[6]); (l(k, x.inputs[7]) if not isinstance(k, tuple) else setattr(x.inputs[7], 'default_value', k)); return x.outputs[2]
    def ty(x, a, b_, c_=0., d_=1.): r = n('MapRange'); r.interpolation_type = 'SMOOTHSTEP'; l(x, r.inputs[0]); [setattr(r.inputs[i+1], 'default_value', v) for i, v in enumerate((a, b_, c_, d_))]; return r.outputs[0]
    bc = anh('BC', 1); orm = anh('ORM', 0); so = n('SeparateColor'); l(orm.outputs[0], so.inputs[0]); k = bc.outputs[0]; a = n('Math'); a.operation = 'MULTIPLY_ADD'; l(c.outputs[1], a.inputs[0]); a.inputs[1].default_value = .35; a.inputs[2].default_value = .82; cb = n('CombineColor'); [l(a.outputs[0], cb.inputs[i]) for i in range(3)]; k = tron(1., k, cb.outputs[0], 'MULTIPLY')
    if bo == 'Vach' and 'och' in sc.get('mau_vach', ''): k = tron(1., k, (1.25, .98, .62, 1), 'MULTIPLY')
    if bo != 'GoChay': k = tron(ty(s.outputs[1], .3, 1., 0., .88), k, (.018, .017, .016, 1))
    tex = n('TexNoise'); tex.inputs['Scale'].default_value = 9.; tex.inputs['Detail'].default_value = 5; ge = n('NewGeometry'); l(ge.outputs['Position'], tex.inputs['Vector']); ad = n('Math'); ad.operation = 'MULTIPLY_ADD'; l(tex.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .7; l(s.outputs[0], ad.inputs[2]); k = tron(ty(ad.outputs[0], .72, 1.05, 0., .8), k, (.045, .055, .018, 1)); ao = n('CombineColor'); q = ty(s.outputs[2], 0., .75, .25, 1.); [l(q, ao.inputs[i]) for i in range(3)]; k = tron(1., k, ao.outputs[0], 'MULTIPLY'); l(k, b.inputs['Base Color']); l(so.outputs[1], b.inputs['Roughness']); l(so.outputs[2], b.inputs['Metallic'])
    nm = anh('N', 0); sn = n('SeparateColor'); l(nm.outputs[0], sn.inputs[0]); iv = n('Math'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.; l(sn.outputs[1], iv.inputs[1]); cn = n('CombineColor'); l(sn.outputs[0], cn.inputs[0]); l(iv.outputs[0], cn.inputs[1]); l(sn.outputs[2], cn.inputs[2]); nn = n('NormalMap'); l(cn.outputs[0], nn.inputs['Color']); l(nn.outputs[0], b.inputs['Normal'])
def canh():
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.42, .47, .54, 1); bg.inputs[1].default_value = .95
    li = bpy.data.lights.new('sun', 'SUN'); li.energy = 3.6; li.angle = .12; li.color = (1, .87, .7); o = bpy.data.objects.new('sun', li); o.rotation_euler = Vector((-.62, .55, -.52)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    me = bpy.data.meshes.new('dat'); me.from_pydata([(-80, -80, -.3), (80, -80, -.3), (80, 80, -.3), (-80, 80, -.3)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('dat'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.085, .078, .045, 1); b.inputs['Roughness'].default_value = .95; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('dat', me))
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.eevee.use_raytracing = True; sc.eevee.use_shadows = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
def chup(ten, e, t, fov=60, res=(1280, 800), tr=None):
    cho(); c = bpy.data.cameras.new(ten); c.clip_start = .04; c.clip_end = 500; o = bpy.data.objects.new(ten, c); sc.collection.objects.link(o); o.location = e; o.rotation_euler = (Vector(t)-Vector(e)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fov); sc.camera = o
    if tr: c.type = 'ORTHO'; c.ortho_scale = tr
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = OUT+'/'+ten+'.png'; bpy.ops.render.render(write_still=True); print('ANH', ten, flush=True)
def mo(ma, tat=True):
    with bpy.data.libraries.load(DVK+'/models/moi-truong/blender/Village_%s.blend' % ma) as (a, b): b.objects = [n for n in a.objects if n.startswith('SM_')]
    o = b.objects[0]; sc.collection.objects.link(o); return o
def main(a):
    global OUT; OUT = a[0]; ma = a[1]; os.makedirs(OUT, exist_ok=True)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    if ma == 'bong':
        m = bpy.data.materials.new('den'); m.use_nodes = True; m.node_tree.nodes.clear(); e = m.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); u = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], u.inputs[0]); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.view_settings.view_transform = 'Standard'; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 8
        ds = a[2:] or [n[0] for n in L.NHA]
        for i, k in enumerate(ds):      # nhìn từ phố, chéo 25 độ, xếp lưới 5 x 3
            o = mo(k); [o.data.materials.__setitem__(j, m) for j in range(len(o.data.materials))]; o.rotation_euler[2] = math.radians(25*(1 if o.get('s', 1) > 0 else -1)); o.location = (-(i//5)*0, (i % 5)*23, -(i//5)*19)
        chup('bong_den', (200, 46, -11.5), (0, 46, -11.5), res=(1900, 960), tr=116); return
    canh(); o = mo(ma); [vat_lieu(m) for m in o.data.materials if m]; s = o.get('s', 1); Q = lambda x, y, z: (z, -s*x, y); d = json.loads(o['duong']) if 'duong' in o else []; bb = np.array([tuple(v) for v in o.bound_box]); hh = bb[:, 2].max(); R = max(np.ptp(bb[:, 1]), hh*1.35); k = a[2:] or ['ngoai']
    for v in k:
        if v == 'ngoai': chup(ma+'_ngoai', Q(-R*.55, 2.6, bb[:, 0].max()+R*.82), Q(0, hh*.40, 0), 58)
        elif v == 'cheo': chup(ma+'_cheo', Q(R*.8, 2.2, bb[:, 0].max()+R*.6), Q(0, hh*.42, 0), 60)
        elif v == 'sau': chup(ma+'_sau', Q(R*.7, hh*.9, bb[:, 0].min()-R*.7), Q(0, hh*.35, 0), 60)
        elif v == 'gan': chup(ma+'_gan', Q(-1.5, 1.7, bb[:, 0].max()+3.2), Q(1.2, 2.3, 0), 75)
        elif v == 'ngam':
            UP = [e for e in []]; b, kk, dd = N.cong_thuc(ma); Uv, Uf = [], []
            for P in [q[0] for q in kk.ds if q[2]]: n0 = len(Uv); Uv += P.tolist(); Uf += [tuple(n0+i for i in f) for f in T.F6]
            may, e, ph, kx, mat = N.ngam_may(ma, b, dd, N.cay(Uv, Uf)); chup(ma+'_ngam', Q(*may), Q(*(may+e*5)), 90)
        elif v.startswith('trong'): i = int(v[5:]); A, B = d[i], d[min(i+1, len(d)-1)]; chup(ma+'_trong%d' % i, Q(A[0], A[2]+1.75, A[1]), Q(B[0], B[2]+1.45, B[1]), 88)
        elif v.startswith('mat='): q = [float(x) for x in v[4:].split(',')]; chup(ma+'_mat%d' % int(abs(sum(q))*10), Q(*q[:3]), Q(*q[3:6]), 85)
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[sys.argv.index('--')+1:])
