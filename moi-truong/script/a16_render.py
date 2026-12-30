"""Render kiem tra tu Island.blend (khong luu lai). -- out_dir ten_anh ... ; bien moi truong FAST=1 cho anh nho."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.open_mainfile(filepath=DVK+r"/models/moi-truong/blender/Island.blend")
from a16_lib import *
from mathutils import Euler
A = sys.argv[sys.argv.index("--")+1:]; OUT = A[0]; want = A[1:]; FAST = os.environ.get("FAST"); sc = scene; H = json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/heightfield.json"))); Z = np.array(H["z"]).reshape(H["ny"], H["nx"])/100
def gz(x, y): return float(height(np.array([[x, y]], float))[0])
PLG = json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_grass.json"))); GX = np.array([[e["x"]/100, e["y"]/100] for e in PLG])
def me_of(n): return bpy.data.objects[n].data
GC = bpy.data.collections.new("Grass"); sc.collection.children.link(GC)
def grass(cx, cy, look, rad=140):
    for o in list(GC.objects): bpy.data.objects.remove(o)
    d = np.hypot(GX[:, 0]-cx, GX[:, 1]-cy); f = norm(np.array([look[0]-cx, look[1]-cy], float)); fr = (GX-[cx, cy])@f; I = np.where((d < rad) & (fr > -6))[0]
    for i in I:
        e = PLG[i]; lv = "" if d[i] < 22 else "_LOD1" if d[i] < 60 else "_LOD2"; o = bpy.data.objects.new("g", me_of(e["asset"]+lv)); o.location = (e["x"]/100, -e["y"]/100, e["z"]/100); o.rotation_euler = (0, 0, -math.radians(e["yaw"])); o.scale = (e["scale"],)*3; GC.objects.link(o)
def setlod(cx, cy):
    for o in bpy.data.collections["Placed"].objects:
        n = o.name.split(".")[0][2:]
        if "TreeBG" in n: o.data = me_of(n+("" if math.hypot(o.location.x-cx, -o.location.y-cy) < 110 else "_LOD1"))
        elif "Tree" in n or "Root" in n: d = math.hypot(o.location.x-cx, -o.location.y-cy); o.data = me_of(n+("" if d < 28 else "_LOD1" if d < 75 else "_LOD2"))
def castle():
    """thanh that cua track Thanh + vu khi track A19, doc ban moi nhat trong Export (khong dung mock)"""
    import contextlib, io, a17_mat
    EXP = os.path.join(ROOT, "models/moi-truong/bo-tri"); CM = a17_mat.materials(); me = {}; c = bpy.data.collections.new("Castle"); sc.collection.children.link(c); wm = bpy.data.materials.new("FieldW"); t = NT(wm); tx = os.path.join(ROOT, "models/moi-truong/textures/Weapons/T_FieldWeapons_")
    def im(k, d): x = t.n('ShaderNodeTexImage', image=bpy.data.images.load(tx+k+".png")); x.image.colorspace_settings.name = 'Non-Color' if d else 'sRGB'; return x.outputs[0]
    o_ = t.n('ShaderNodeSeparateColor'); t.l(im("ORM", 1), o_.inputs[0]); b = t.n('ShaderNodeBsdfPrincipled'); t.l(im("BC", 0), b.inputs['Base Color']); t.l(o_.outputs[1], b.inputs['Roughness']); t.l(o_.outputs[2], b.inputs['Metallic']); t.l(b.outputs[0], t.n('ShaderNodeOutputMaterial').inputs[0])
    for js, sub in (("placements_castle.json", "Castle"), ("placements_weapons.json", "Weapons")):
        P = json.load(open(os.path.join(EXP, js), encoding="utf-8"))
        for n in sorted({e["asset"] for e in P}):
            old = set(bpy.data.objects)
            with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "models/moi-truong/fbx", sub, n+".fbx"))
            new = set(bpy.data.objects)-old; o = next(x for x in new if x.type == 'MESH' and not x.name.startswith("UCX")); me[n] = (o.data, o.matrix_world.copy())
            for k, m in enumerate(o.data.materials): o.data.materials[k] = wm if sub == "Weapons" else CM[m.name.split(".")[0]]
            for x in new: bpy.data.objects.remove(x)
        for e in P: d, m = me[e["asset"]]; o = bpy.data.objects.new("c", d); c.objects.link(o); o.matrix_world = Matrix.Translation((e["x"]/100, -e["y"]/100, e["z"]/100)) @ Euler((math.radians(e.get("roll", 0)), -math.radians(e.get("pitch", 0)), -math.radians(e["yaw"]))).to_matrix().to_4x4() @ Matrix.Scale(e.get("scale", 1), 4) @ m
castle()
if os.environ.get("FRAMES"):  # thu cay khung: "SM_Tree_A,x,y,yaw,scale;..."
    fr = [e for e in json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_island.json"))) if e["group"] == "frame"]
    for q in fr: o = min((o for o in bpy.data.collections["Placed"].objects if "Tree" in o.name), key=lambda o: math.hypot(o.location.x-q["x"]/100, o.location.y+q["y"]/100)); bpy.data.objects.remove(o)
    for q in os.environ["FRAMES"].split(";"): n, x, y, w, k = q.split(","); x, y, w, k = map(float, (x, y, w, k)); o = bpy.data.objects.new("i_"+n, me_of(n)); o.matrix_world = Matrix.Translation((x, -y, gz(x, y)-.08)) @ Matrix.Rotation(-math.radians(w), 4, 'Z') @ Matrix.Scale(k, 4); bpy.data.collections["Placed"].objects.link(o)
# troi may xam, nang loe thap tu dong
w = bpy.data.worlds.new("W"); sc.world = w; t = NT(w); g = t.n('ShaderNodeTexCoord'); s = t.n('ShaderNodeSeparateXYZ'); t.l(g.outputs['Generated'], s.inputs[0]); z = t.m('ADD', t.m('MAXIMUM', s.outputs[2], 0.), .16); c = t.n('ShaderNodeCombineXYZ'); t.l(t.m('DIVIDE', s.outputs[0], z), c.inputs[0]); t.l(t.m('DIVIDE', s.outputs[1], z), c.inputs[1])
nz = t.n('ShaderNodeTexNoise'); t.l(c.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = .75; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .56; nz.inputs['Distortion'].default_value = .35; r = t.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); t.l(nz.outputs[0], r.inputs[0]); r.inputs[1].default_value = .36; r.inputs[2].default_value = .66
cl = t.mix(r.outputs[0], (.115, .130, .155, 1), (.40, .43, .47, 1)); hz_ = t.m('POWER', t.m('SUBTRACT', 1., t.m('MINIMUM', t.m('ABSOLUTE', s.outputs[2]), 1.)), 9.); cl = t.mix(t.m('MULTIPLY', hz_, .75), cl, (.42, .45, .48, 1)); e_ = t.m('MAXIMUM', t.m('ADD', t.m('MULTIPLY', s.outputs[1], -.86), t.m('MULTIPLY', s.outputs[0], .50)), 0.); cl = t.mix(t.m('MULTIPLY', t.m('POWER', e_, 7.), .55), cl, (.95, .80, .60, 1)); bg = t.n('ShaderNodeBackground'); t.l(cl, bg.inputs[0]); bg.inputs[1].default_value = 1.15; t.l(bg.outputs[0], t.n('ShaderNodeOutputWorld').inputs[0])
s = bpy.data.lights.new("Sun", 'SUN'); s.energy = 3.6; s.angle = .10; s.color = (1, .85, .66); so = bpy.data.objects.new("Sun", s); so.rotation_euler = Vector((-.30, -1, .52)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so)
me = bpy.data.meshes.new("sea"); R = 3000; me.from_pydata([(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("sea"); t = NT(m); tc = t.n('ShaderNodeNewGeometry'); n = t.n('ShaderNodeTexNoise'); t.l(tc.outputs['Position'], n.inputs['Vector']); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 6; b = t.n('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .6; t.l(n.outputs[0], b.inputs['Height']); t.out((lambda q: q.outputs[0])(t.n('ShaderNodeRGB')), .12, b.outputs[0]); next(x for x in t.t.nodes if x.type == 'RGB').outputs[0].default_value = (.020, .034, .040, 1); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("sea", me))
# suong: the tich mong theo do cao + lop thap tren dong co
if not os.environ.get("NOFOG"):
    me = bpy.data.meshes.new("fog"); R = 900; v = [(x, y, z) for z in (-1, 60) for x, y in ((-R, -R), (R, -R), (R, R), (-R, R))]; me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m = bpy.data.materials.new("fog"); t = NT(m); gp = t.n('ShaderNodeNewGeometry'); s = t.n('ShaderNodeSeparateXYZ'); t.l(gp.outputs['Position'], s.inputs[0]); n = t.n('ShaderNodeTexNoise'); t.l(gp.outputs['Position'], n.inputs['Vector']); n.inputs['Scale'].default_value = .035; n.inputs['Detail'].default_value = 3
    e1 = t.m('MULTIPLY', t.m('EXPONENT', t.m('MULTIPLY', s.outputs[2], -.045)), .0009); e2 = t.m('MULTIPLY', t.m('EXPONENT', t.m('MULTIPLY', t.m('MAXIMUM', t.m('SUBTRACT', s.outputs[2], 9.6), 0.), -.62)), t.m('MULTIPLY', t.m('MAXIMUM', t.m('SUBTRACT', n.outputs[0], .38), 0.),   .042)); vs = t.n('ShaderNodeVolumeScatter'); vs.inputs[0].default_value = (.93, .96, 1, 1); t.l(t.m('ADD', e1, e2), vs.inputs[1]); vs.inputs['Anisotropy'].default_value = .25; t.l(vs.outputs[0], t.n('ShaderNodeOutputMaterial').inputs[1]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("fog", me))
sc.render.engine = 'BLENDER_EEVEE'; E = sc.eevee; E.taa_render_samples = 24 if FAST else 48; E.volumetric_end = 420; E.volumetric_samples = 96; E.volumetric_tile_size = '8'; E.volumetric_sample_distribution = .85; E.use_shadows = True; E.shadow_ray_count = 1; E.use_raytracing = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = .55; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; cam = bpy.data.cameras.new("C"); co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = 5000; cam.clip_start = .08
def shot(name, x, y, look, fov=80, h=1.7, lz=None, res=(1860, 846), z=None):
    if want and name not in want: return
    t0 = time.time(); co.location = (x, -y, (gz(x, y)+h) if z is None else z); T_ = Vector((look[0], -look[1], gz(*look)+1.7 if lz is None else lz)); co.rotation_euler = (T_-co.location).to_track_quat('-Z', 'Y').to_euler(); cam.type = 'PERSP'; cam.angle = math.radians(fov); grass(x, y, look); setlod(x, y); k = .6 if FAST else 1; sc.render.resolution_x, sc.render.resolution_y = int(res[0]*k), int(res[1]*k); sc.render.filepath = os.path.join(OUT, name+".jpg"); bpy.ops.render.render(write_still=True); log(name, "%.1f s" % (time.time()-t0))
LK = (-80+60*math.cos(math.radians(38)), -52+60*math.sin(math.radians(38)))   # nhin giua thanh
shot("P10_eye", -80, -52, LK, 88, 1.65, lz=16.3)
shot("P10_cam", -80-3.5*math.cos(math.radians(38)), -52-3.5*math.sin(math.radians(38)), LK, 75, lz=17, z=gz(-80, -52)+2)
shot("P01_eye", -162, -168, (-125, -140), 85, lz=6.5)
shot("P01_back", -166.5, -170, (-148, -155), 85, 2.4, lz=5)
shot("P04_eye", -172, -106, (-168, -84), 85, lz=6)
shot("P04_sea", -172, -106, (-205, -138), 85)
shot("P06_eye", -152, -64, (-134, -56), 80, lz=8.6)
shot("P08_eye", -110, -70, (-90, -66), 80, lz=10.6)
shot("P09_eye", -90, -68, (-60, -30), 85, lz=13)
shot("P12_eye", -88, -20, (-32, 0), 90, lz=15)
shot("P12_left", -88, -20, (-46, -20), 90, lz=13)
shot("P14_left", -70, 28, (-60, 0), 90, lz=12)
shot("P14_eye", -70, 28, (-32, 0), 85, lz=14)
shot("P14_back", -70, 28, (-82, -30), 85, lz=11)
shot("P16_eye", -46, 18, (-32, 2), 85, lz=15)
shot("P18_eye", -26, 0, (0, 4), 85, lz=12.6)
shot("mud", -80.3, -46, (-80, -38), 70, 1.6, lz=8.7, res=(1600, 1000))
shot("mound", -62, -46, (-45, -30), 70, 1.7, lz=12.2, res=(1600, 1000))
shot("shore", -158, -172, (-172, -160), 80, 1.7, lz=1.2, res=(1600, 1000))
if "top" in want:
    for o in sc.collection.objects:
        if o.name.startswith("fog"): o.hide_render = True
    cam.type = 'ORTHO'; cam.ortho_scale = 560; co.location = (0, 0, 400); co.rotation_euler = (0, 0, -math.pi/2); setlod(9e9, 0); sc.render.resolution_x = sc.render.resolution_y = 1600; sc.render.filepath = os.path.join(OUT, "top.jpg"); bpy.ops.render.render(write_still=True)
