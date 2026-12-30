"""Render anh kiem tra tu Island_mock.blend (khong luu lai blend). -- [ten anh ...]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, math, os, sys, json
from mathutils import Vector, Matrix, Euler
OUT = DVK+r"/kit/reports/MOCK/island"
want = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
sc = bpy.context.scene; hf = json.load(open(DVK+r"/models/ban-tho/xuat/heightfield.json"))
def gz(x, y):
    fx = (x*100-hf["origin_x"])/hf["step"]; fy = (y*100-hf["origin_y"])/hf["step"]; a, b = int(fx), int(fy); u, v = fx-a, fy-b; z = hf["z"]; n = hf["nx"]
    return ((z[b*n+a]*(1-u)+z[b*n+a+1]*u)*(1-v)+(z[(b+1)*n+a]*(1-u)+z[(b+1)*n+a+1]*u)*v)/100
def real_castle():
    """Nhap FBX cua track Thanh (chi doc) de xem bo cuc; False neu chua co."""
    M = DVK+r"/models/ban-tho/xuat"; pj = os.path.join(M, "placements_castle.json")
    if not os.path.exists(pj): return False
    P = json.load(open(pj)); me = {}; c = bpy.data.collections.new("REAL_Castle"); sc.collection.children.link(c)
    for n in {e["asset"] for e in P}:
        f = os.path.join(M, "Castle", n+".fbx")
        if not os.path.exists(f): return False
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); new = set(bpy.data.objects)-old; o = next(x for x in new if x.type == 'MESH' and not x.name.startswith("UCX")); me[n] = (o.data, o.matrix_world.copy())
        for x in new: bpy.data.objects.remove(x)
    for e in P:
        z = e["z"]/100 if e.get("z") is not None else gz(e["x"]/100, e["y"]/100)+e.get("z_offset", 0)/100; d, m = me[e["asset"]]; o = bpy.data.objects.new("c", d); c.objects.link(o)
        o.matrix_world = Matrix.Translation((e["x"]/100, -e["y"]/100, z)) @ Euler((math.radians(e.get("roll", 0)), -math.radians(e.get("pitch", 0)), -math.radians(e["yaw"]))).to_matrix().to_4x4() @ Matrix.Scale(e.get("scale", 1), 4) @ m
    return True
REAL = real_castle(); print("thanh that:", REAL); bpy.data.collections["PREVIEW_Castle"].hide_render = REAL
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value = (.52, .56, .62, 1); bg.inputs[1].default_value = .75
if not bg.outputs[0].links:
    o = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], o.inputs[0])
s = bpy.data.lights.new("Sun", 'SUN'); s.energy = 3.2; s.angle = .06; s.color = (1, .87, .70); so = bpy.data.objects.new("Sun", s); so.rotation_euler = (math.radians(58), 0, math.radians(70)); sc.collection.objects.link(so)
me = bpy.data.meshes.new("sea"); R = 4000; me.from_pydata([(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("sea"); m.use_nodes = True
b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (.03, .06, .075, 1); b.inputs["Roughness"].default_value = .35; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("sea", me))
ENG = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in ENG else 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .7; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
cam = bpy.data.cameras.new("C"); co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = 6000; cam.clip_start = .1
def eye(name, x, y, look, fov=80, h=1.7, res=(1600, 800), lz=None):
    if want and name not in want: return
    z = gz(x, y)+h; co.location = (x, -y, z); t = Vector((look[0], -look[1], (gz(*look)+1.7) if lz is None else lz)); co.rotation_euler = (t-co.location).to_track_quat('-Z', 'Y').to_euler()
    cam.type = 'PERSP'; cam.angle = math.radians(fov); sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.join(OUT, name+".jpg"); bpy.ops.render.render(write_still=True)
eye("P01_eye", -162, -168, (-120, -130), 85, lz=8)
eye("P01_back", -166.5, -170, (-148, -155), 85, 2.4, lz=6)
eye("P04_sea", -172, -106, (-205, -138), 85)
eye("P06_eye", -152, -64, (-134, -56), 80, lz=9.5)
eye("P08_eye", -110, -70, (-90, -66), 80, lz=11)
eye("P09_eye", -90, -68, (-60, -30), 80, lz=13)
eye("P10_approach", -87.6, -64.2, (-28, -12), 90, 2.0, lz=17)
eye("P10_eye", -80, -52, (-20, -6), 90, lz=16)
eye("P10_sea", -80, -52, (-32.4, -67.5), 85, lz=10.5)
eye("P12_eye", -88, -20, (-32, 0), 90, lz=15)
eye("P14_eye", -70, 28, (-32, 0), 85, lz=14)
eye("P14_sea", -70, 28, (-58.4, 71.5), 85, lz=11.4)
if not want or "top" in want:
    cam.type = 'ORTHO'; cam.ortho_scale = 560; co.location = (0, 0, 500); co.rotation_euler = (0, 0, -math.pi/2); sc.render.resolution_x = sc.render.resolution_y = 1400; sc.render.filepath = os.path.join(OUT, "top.jpg"); bpy.ops.render.render(write_still=True)
if not want or "kit" in want:
    lc = bpy.context.view_layer.layer_collection.children
    for c in lc: c.exclude = c.name != "Kit"
    x = 0; oy = 3000
    for n, wd in (("SM_Tree_A", 17), ("SM_Tree_B", 17), ("SM_Tree_C", 21), ("SM_Rock_B", 4.5), ("SM_Rock_A", 3), ("SM_Rock_C", 2.4), ("SM_Root_A", 3.4), ("SM_Root_B", 3.4), ("SM_Grass_A", 2), ("SM_Grass_B", 2), ("SM_Grass_C", 2)):
        o = bpy.data.objects[n]; o.location = (x+wd/2, oy, 0); x += wd
    for o in bpy.data.collections["Kit"].objects: o.hide_render = o.name.startswith("UCX")
    p = bpy.data.meshes.new("pl"); p.from_pydata([(-80, oy-60, 0), (180, oy-60, 0), (180, oy+400, 0), (-80, oy+400, 0)], [], [(0, 1, 2, 3)]); p.materials.append(bpy.data.materials["M_Sand"]); po = bpy.data.objects.new("pl", p); po.location.z = .005; sc.collection.objects.link(po); bpy.data.objects['sea'].hide_render = True
    cam.type = 'PERSP'; cam.angle = math.radians(66); co.location = (28, oy-46, 8); co.rotation_euler = (math.radians(92), 0, 0); sc.render.resolution_x, sc.render.resolution_y = 1800, 1000; sc.render.filepath = os.path.join(OUT, "kit_trees.jpg"); bpy.ops.render.render(write_still=True)
    co.location = (66, oy-13, 3.2); co.rotation_euler = (math.radians(79), 0, 0); cam.angle = math.radians(82); sc.render.resolution_x, sc.render.resolution_y = 1800, 700; sc.render.filepath = os.path.join(OUT, "kit_small.jpg"); bpy.ops.render.render(write_still=True)
