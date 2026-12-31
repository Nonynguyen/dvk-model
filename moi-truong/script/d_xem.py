# -*- coding: utf-8 -*-
"""Xem nhanh mảnh npz, fbx của lâu đài bằng EEVEE. blender -b --factory-startup -P d_xem.py -- <ra.jpg> <góc: u,v,y,u,v,y,fov> [npz=<thư mục>] [fbx=<tệp,tệp>] [rong=1400] ; nhiều góc cách bằng ;"""
import os, sys, math, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, numpy as np, a17_mat
from mathutils import Vector
from d00_lib import *
a = sys.argv[sys.argv.index('--')+1:]; P = dict(q.split('=', 1) for q in a[2:]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; mats = a17_mat.materials()
bl = lambda p: Vector((p[1], -p[0], p[2]))
def anh_vl(ten):
    """vật liệu M_Lang*: ảnh nền đơn giản"""
    t = ten[2:]; f = next((g for n in ('Village', 'LauDai', 'Weapons', 'Castle') for g in glob.glob(DVK+'/models/moi-truong/textures/%s/T_%s_BC.png' % (n, t))), None); m = bpy.data.materials.get(ten) or bpy.data.materials.new(ten)
    if ten in mats: return mats[ten]
    if m.get('xong'): return m
    import d03_vat_lieu_ue as D3; q = D3.mi().get('MI'+ten[1:]); f = DVK+'/models/moi-truong/textures/LauDai/'+q[1]['BC']+'.png' if q else f; to = q[2].get('Tint', (1, 1, 1)) if q else (1, 1, 1)
    m['xong'] = 1; m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    if f:
        N = m.node_tree; i = N.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f, check_existing=True); tr = N.nodes.new('ShaderNodeMix'); tr.data_type = 'RGBA'; tr.blend_type = 'MULTIPLY'; tr.inputs[0].default_value = 1; tr.inputs[7].default_value = (*to, 1); uk = N.nodes.new('ShaderNodeUVMap'); uk.uv_map = 'UVMap'; us = N.nodes.new('ShaderNodeVectorMath'); us.operation = 'SCALE'; us.inputs[3].default_value = q[2].get('UV', 1) if q else 1; N.links.new(uk.outputs[0], us.inputs[0]); N.links.new(us.outputs[0], i.inputs[0]); N.links.new(i.outputs[0], tr.inputs[6]); N.links.new(tr.outputs[2], b.inputs['Base Color']); o = N.nodes.new('ShaderNodeTexImage'); o.image = bpy.data.images.load(f.replace('_BC', '_ORM'), check_existing=True); o.image.colorspace_settings.name = 'Non-Color'; s = N.nodes.new('ShaderNodeSeparateColor'); N.links.new(o.outputs[0], s.inputs[0]); N.links.new(s.outputs[1], b.inputs['Roughness']); N.links.new(s.outputs[2], b.inputs['Metallic'])
        n = N.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f.replace('_BC', '_N'), check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; k = N.nodes.new('ShaderNodeNormalMap'); k.convention = 'DIRECTX' if hasattr(k, 'convention') else k.convention; N.links.new(n.outputs[0], k.inputs[1]); N.links.new(k.outputs[0], b.inputs['Normal'])
    else: b.inputs['Base Color'].default_value = (.35, .3, .22, 1); print('khong co anh', ten)
    return m
if 'npz' in P:
    for f in sorted(glob.glob(P['npz']+'/*.npz')):
        if 'chi' in P and not any(c in f for c in P['chi'].split(',')): continue
        d = np.load(f); V, T, UV, M, C = [d[k] for k in ('V', 'T', 'UV', 'M', 'C')]; W = np.column_stack([V[:, 1], -V[:, 0], V[:, 2]]); me = bpy.data.meshes.new(os.path.basename(f)); me.from_pydata(W, [], T); [me.materials.append(mats[n]) for n in ('M_Masonry', 'M_CastleTrim', 'M_Rock')]; me.polygons.foreach_set('material_index', M.astype(np.int32)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV.astype('f').ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', C[T.ravel()].astype('f').ravel()); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(58)); sc.collection.objects.link(bpy.data.objects.new(me.name, me))
for f in [g for q in P.get('fbx', '').split(',') if q for g in sorted(glob.glob(q))]:
    cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f)
    for o in set(bpy.data.objects)-cu:
        if o.name.startswith('UCX'): bpy.data.objects.remove(o); continue
        for i, s in enumerate(o.data.materials): o.data.materials[i] = anh_vl(s.name.split('.')[0])
me = bpy.data.meshes.new('g'); g = 80; me.from_pydata([(-g, -g, -.15), (g, -g, -.15), (g, g, -.15), (-g, g, -.15)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('dat'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.12, .11, .06, 1); me.materials.append(m); P.get('dat', '1') == '1' and sc.collection.objects.link(bpy.data.objects.new('g', me))
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = float(P.get('troi', .9)); sc.world = w; s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.5; s.angle = .05; s.color = (1, .9, .75); o = bpy.data.objects.new('s', s); o.rotation_euler = Vector((.55, .6, -.6)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
for q in [x for x in P.get('den', '').split(';') if x]: u, v, y, k = map(float, q.split(',')); l = bpy.data.lights.new('d', 'POINT'); l.energy = k; l.color = (1, .8, .6); o = bpy.data.objects.new('d', l); o.location = bl((u, v, y)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.eevee.use_raytracing = True; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x = int(P.get('rong', 1400)); sc.render.resolution_y = int(P.get('cao', sc.render.resolution_x*.62))
for i, q in enumerate(a[1].split(';')):
    q = [float(x) for x in q.split(',')]; c = bpy.data.cameras.new('c'); c.clip_end = 500; c.clip_start = .02; c.angle = math.radians(q[6]); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = bl(q[:3]); o.rotation_euler = (bl(q[3:6])-bl(q[:3])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; sc.render.filepath = a[0].replace('.jpg', '_%d.jpg' % i if i else '.jpg'); bpy.ops.render.render(write_still=True)
