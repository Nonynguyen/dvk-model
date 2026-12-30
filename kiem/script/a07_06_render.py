"""A07 buoc 6: render kiem canh concept. ... -P a07_06_render.py -- high|low <thu muc ra> <tien to> [fbx]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math
import numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]
mode, out, pre = A[:3]
TEX = DVK+"/models/kiem/textures/Sword/T_Sword_"
if mode == "low":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=A[3])
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
else:
    bpy.ops.wm.open_mainfile(filepath=DVK+"/models/kiem/blender/Sword.blend")
    obs = [o for o in bpy.data.objects if o.name.startswith("HIGH_")]
    for o in bpy.data.objects: o.hide_render = o not in obs
sc = bpy.context.scene
m = bpy.data.materials.new("view"); m.use_nodes = True; nt = m.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
if mode == "low":
    def tex(k, cs):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + k + ".png"); t.image.colorspace_settings.name = cs; return t
    L(tex("BC", 'sRGB').outputs[0], b.inputs['Base Color'])
    sp = nt.nodes.new('ShaderNodeSeparateColor'); L(tex("ORM", 'Non-Color').outputs[0], sp.inputs[0])
    L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic'])
    s2 = nt.nodes.new('ShaderNodeSeparateColor'); L(tex("N", 'Non-Color').outputs[0], s2.inputs[0])
    iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L(s2.outputs[1], iv.inputs[1])   # DirectX -> OpenGL cua Blender
    cb = nt.nodes.new('ShaderNodeCombineColor'); L(s2.outputs[0], cb.inputs[0]); L(iv.outputs[0], cb.inputs[1]); L(s2.outputs[2], cb.inputs[2])
    nm = nt.nodes.new('ShaderNodeNormalMap'); L(cb.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
else:
    v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = "MatID"; sp = nt.nodes.new('ShaderNodeSeparateColor'); L(v.outputs[0], sp.inputs[0])
    prev = None
    for i, c in enumerate(((.57, .43, .22), (.36, .40, .54), (.035, .022, .014))):
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(sp.outputs[i], mx.inputs[0]); mx.inputs[7].default_value = (*c, 1)
        if prev: L(prev.outputs[2], mx.inputs[6])
        else: mx.inputs[6].default_value = (.15, .16, .21, 1)
        prev = mx
    L(prev.outputs[2], b.inputs['Base Color']); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .33
for o in obs: o.data.materials.clear(); o.data.materials.append(m)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
pr = bpy.context.preferences.addons['cycles'].preferences
try:
    pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception: pass
w = bpy.data.worlds.new("w2"); sc.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.03, .026, .023, 1)
def area(loc, tgt, sx, sy, e, col):
    l = bpy.data.lights.new("a", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col
    a = bpy.data.objects.new("a", l); sc.collection.objects.link(a)
    a.matrix_world = Matrix.Translation(loc) @ (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
if "back" in A[-1]: area((1.1, 1.0, .5), (0, 0, .2), .5, 1.6, 20, (1, .95, .88))
area((-1.1, -1.0, .5), (0, 0, .2), .5, 1.6, 20, (1, .95, .88)); area((1.3, -.7, .1), (0, 0, .1), .35, 1.6, 9, (.75, .85, 1))
area((.2, -1.6, -1.0), (0, 0, 0), .7, .3, 12, (1, .97, .92)); area((0, 1.2, .6), (0, 0, .2), 1, 1, 14, (.8, .88, 1)); area((-.5, -3.6, .5), (0, 0, .3), 1.6, 2.4, 18, (1, .97, .93))
sc.view_settings.view_transform = 'AgX'
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
def shot(fn, eye, tgt, res, ortho=None, lens=85):
    f = (Vector(tgt) - Vector(eye)).normalized(); r = f.cross(Vector((0, 0, -1))).normalized(); u = r.cross(f)
    cam.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.clip_start = .01
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{out}/{pre}_{fn}.png"
    bpy.ops.render.render(write_still=True)
S0, PX = .144, .001122
want = A[4].split(",") if len(A) > 4 else (A[3].split(",") if mode == "high" and len(A) > 3 else ["full", "hilt", "ricasso", "q34", "pommel"])
def row(y0, y1): return S0 + ((y0 + y1) / 2 - 471) * PX, (y1 - y0) * PX
if "full" in want: c, h = row(0, 1500); shot("full", (0, -3, c), (0, 0, c), (600, 3000), h)
if "hilt" in want: c, h = row(80, 560); shot("hilt", (0, -3, c), (0, 0, c), (1120, 1920), h)
if "ricasso" in want: c, h = row(455, 855); shot("ricasso", (0, -3, c), (0, 0, c), (900, 2400), h)
if "q34" in want: shot("q34", (.42, -.78, .02), (0, 0, .13), (1500, 1500), lens=75)
if "back" in want: shot("back", (-.42, .78, .02), (0, 0, .13), (1500, 1500), lens=75)
if "pommel" in want: shot("pommel", (.28, -.42, -.30), (0, 0, -.19), (1000, 1000), lens=70)
if "arm" in want: shot("arm", (.09, -.6, .115), (.075, 0, .115), (1600, 1000), .17)
