"""Render kiem tu FBX NHAP LAI + texture da xuat.  -- <kieu tex|high|wire|clay> <goc,goc> [tep ra tien to]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math
import numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; mode, want, pre = A[0], A[1].split(","), A[2]; R = DVK+"/"; sys.path.insert(0, R + "models/giao/script"); import giao_shape as sh
if mode in ('tex', 'clay', 'both'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=R + "models/giao/fbx/SM_GiaoVong.fbx"); obs = [o for o in bpy.data.objects if o.type == 'MESH']
elif mode == 'high':
    bpy.ops.wm.open_mainfile(filepath=R + "models/giao/tmp/Giao_High.blend"); obs = [o for o in bpy.data.objects if o.name.startswith("HIGH_")]
else: bpy.ops.wm.open_mainfile(filepath=R + "models/giao/blender/Giao_Low.blend"); obs = [bpy.data.objects["GIAO_quad"]]; bpy.context.window.scene = bpy.data.scenes['GIAO'] if bpy.context.window else None
for c in bpy.data.collections: c.hide_render = c.hide_viewport = False
for o in bpy.data.objects: o.hide_render = o not in obs
sc = bpy.context.scene
def tmat(name, base):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new; N = nt.nodes.new
    def tex(k, cs): t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(base + k + ".png"); t.image.colorspace_settings.name = cs; return t
    sp = N('ShaderNodeSeparateColor'); L(tex("ORM", 'Non-Color').outputs[0], sp.inputs[0]); L(tex("BC", 'sRGB').outputs[0], b.inputs['Base Color']); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic'])
    s2 = N('ShaderNodeSeparateColor'); L(tex("N", 'Non-Color').outputs[0], s2.inputs[0]); iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L(s2.outputs[1], iv.inputs[1]); cb = N('ShaderNodeCombineColor'); L(s2.outputs[0], cb.inputs[0]); L(iv.outputs[0], cb.inputs[1]); L(s2.outputs[2], cb.inputs[2]); nm = N('ShaderNodeNormalMap'); L(cb.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal']); return m
if mode in ('tex', 'both'): m = tmat("view", R + "models/giao/textures/T_Giao_")
else:
    m = bpy.data.materials.new("clay"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.42, .43, .46, 1) if mode != 'wire' else (.62, .64, .70, 1); b.inputs['Roughness'].default_value = .5; b.inputs['Metallic'].default_value = .0
for o in obs: o.data.materials.clear(); o.data.materials.append(m)
if mode == 'wire':
    o = obs[0]; k = bpy.data.materials.new("day"); k.use_nodes = True; kb = next(n for n in k.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); kb.inputs['Base Color'].default_value = (.01, .03, .16, 1); kb.inputs['Roughness'].default_value = 1; o.data.materials.append(k)
    w = o.modifiers.new("w", 'WIREFRAME'); w.thickness = .0004; w.use_replace = False; w.material_offset = 1; w.offset = 1; w.use_even_offset = False
if mode == 'both':                                       # dat canh cay kiem that cua du an
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=DVK+"/models/kiem/fbx/Sword/SM_KiemVong.fbx"); km = tmat("kiem", DVK+"/models/kiem/textures/Sword/T_Sword_")
    for o in set(bpy.data.objects) - old: o.data.materials.clear(); o.data.materials.append(km); o.matrix_world = Matrix.Translation((.42, 0, float(sh.wz(1050)) / 100 + .144)) @ Matrix.Rotation(math.pi, 4, 'Y') @ o.matrix_world
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; pr = bpy.context.preferences.addons['cycles'].preferences
try:
    pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception: pass
w = bpy.data.worlds.new("w2"); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.03, .028, .028, 1)
def area(loc, tgt, sx, sy, e, col):
    l = bpy.data.lights.new("a", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; a = bpy.data.objects.new("a", l); sc.collection.objects.link(a); a.matrix_world = Matrix.Translation(loc) @ (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
s = -1 if 'back' in want else 1                          # bo den cua kiem, keo cao theo chieu dai riu
area((-1.1, -1.0 * s, .3), (0, 0, 0), .5, 2.4, 30, (1, .95, .88)); area((1.3, -.7 * s, 0), (0, 0, 0), .35, 2.4, 14, (.75, .85, 1)); area((.2, -1.6 * s, -1.5), (0, 0, -.6), .7, .3, 14, (1, .97, .92)); area((0, 1.2 * s, .6), (0, 0, .2), 1, 1, 14, (.8, .88, 1)); area((-.5, -3.6 * s, .2), (0, 0, -.1), 1.8, 3.2, 34, (1, .97, .93))
sc.view_settings.view_transform = 'AgX'; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
def shot(fn, eye, tgt, res, ortho=None, lens=85):
    f = (Vector(tgt) - Vector(eye)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f); cam.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4(); cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.clip_start = .01
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{R}tmp/{pre}_{fn}.png"; bpy.ops.render.render(write_still=True)
K = sh.PX / 100
def crop(n, cx, y0, y1, w, k): z = float(sh.wz((y0 + y1) / 2)) / 100; shot(n, (cx * K, -3 * s, z), (cx * K, 0, z), (int(w * k), int((y1 - y0) * k)), max(w, y1 - y0) * K)
if 'full' in want: crop('full', 0, 0, 3909, 420, .75)
if 'head' in want: crop('head', 0, 10, 1350, 420, 1.35)
if 'hub' in want: crop('hub', 0, 740, 1360, 400, 3)
if 'mid' in want: crop('mid', 0, 1240, 2060, 160, 2)
if 'foot' in want: crop('foot', 0, 3220, 3909, 270, 2.5)
Zc = lambda y: float(sh.wz(y)) / 100
if 'q34' in want: shot('q34', (.42, -.72, Zc(1000) + .22), (0, 0, Zc(1010)), (1400, 1400), lens=100)
if 'q34b' in want: shot('q34b', (-.40, -.80, Zc(720) + .10), (0, 0, Zc(700)), (1100, 1500), lens=80)
if 'q34f' in want: shot('q34f', (-.42, -.72, Zc(3600) + .2), (0, 0, Zc(3630)), (1300, 1500), lens=100)
if 'back' in want: crop('back', 0, 10, 1350, 420, 1.35)
if 'duo' in want: shot('duo', (.17, -4, -.22), (.17, 0, -.22), (1000, 2150), 2.6)
if 'duohead' in want: shot('duohead', (.21, -3, Zc(900)), (.21, 0, Zc(900)), (1500, 1500), .75)
