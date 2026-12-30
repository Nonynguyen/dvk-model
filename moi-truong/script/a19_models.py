"""A19: render 5 mau. ... -P a19_models.py -- clay|tex <thu muc ra> <ten> [lod] ; hoac close: can canh tung mau"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; mode, out, pre = A[:3]; lod = A[3] if len(A) > 3 else ""
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
FB = DVK+"/models/moi-truong/fbx/Weapons/"; TEX = DVK+"/models/moi-truong/textures/Weapons/T_FieldWeapons_"
m = bpy.data.materials.new("v"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L, N = nt.links.new, nt.nodes.new
if mode == "clay": b.inputs['Base Color'].default_value = (.45, .43, .4, 1); b.inputs['Roughness'].default_value = .6
else:
    def tex(k, cs):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + k + ".png"); t.image.colorspace_settings.name = cs; return t
    L(tex("BC", 'sRGB').outputs[0], b.inputs['Base Color']); s = N('ShaderNodeSeparateColor'); L(tex("ORM", 'Non-Color').outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    cv = N('ShaderNodeRGBCurve'); c = cv.mapping.curves[1].points; c[0].location, c[1].location = (0, 1), (1, 0); cv.mapping.update()
    nm = N('ShaderNodeNormalMap'); L(tex("N", 'Non-Color').outputs[0], cv.inputs[1]); L(cv.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
X = {"SM_FieldSword_A": -1.05, "SM_FieldSword_B": -.62, "SM_FieldSpear_A": -.15, "SM_FieldSpear_B": .95, "SM_FieldStake_A": 1.85}; ob = {}
for n, x in X.items():
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=FB + n + lod + ".fbx"); o = [q for q in bpy.data.objects if q not in old][0]
    o.data.materials.clear(); o.data.materials.append(m); o.location.x = x; ob[n] = o
g = bpy.data.materials.new("g"); g.use_nodes = True; next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.055, .05, .04, 1)
me = bpy.data.meshes.new("g"); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); me.materials.append(g); go = bpy.data.objects.new("g", me); sc.collection.objects.link(go)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .47, .54, 1); bg.inputs[1].default_value = .7
l = bpy.data.lights.new("s", 'SUN'); l.energy, l.angle, l.color = 3.2, .15, (1, .93, .82); lo = bpy.data.objects.new("s", l); lo.rotation_euler = (.9, .1, -.75); sc.collection.objects.link(lo)
sc.view_settings.view_transform = 'AgX'; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
def shot(fn, eye, tgt, res, lens):
    f = (Vector(tgt) - Vector(eye)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    cam.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4(); cam.data.lens = lens; cam.data.clip_start = .02
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{out}/{pre}_{fn}.png"; bpy.ops.render.render(write_still=True)
want = A[4].split(",") if len(A) > 4 else ["all", "hiltA", "hiltB", "blade", "stake", "break", "cloth"]
V = {"all": ((.4, -5.2, 1.25), (.4, 0, 1.0), (1800, 1050), 50), "hiltA": ((-.85, -1.0, 1.0), (-1.05, 0, .62), (900, 1100), 50), "hiltB": ((-.42, -1.0, .85), (-.60, 0, .52), (900, 1100), 50), "blade": ((-1.0, -.7, .42), (-1.05, 0, .28), (900, 1100), 60),
     "stake": ((1.6, -1.6, 1.5), (1.87, 0, .85), (900, 1100), 45), "break": ((.75, -1.5, 1.25), (1.05, 0, .92), (1000, 1100), 45), "cloth": ((.52, -2.5, 1.75), (.52, 0, 1.62), (1500, 1000), 50)}
for k in want: shot(k, *V[k])
