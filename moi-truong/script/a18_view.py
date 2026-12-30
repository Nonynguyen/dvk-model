"""Anh bo mau: -- file.blend  out.jpg  camx camy camz  lookx looky lookz  fov  [an: ten,ten]  ; doi tuong xep hang theo ten truyen o SHOW env"""
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
A = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); from a16_lib import NT, img, mat; sc = bpy.context.scene
show = [s.split("@") for s in os.environ["SHOW"].split()]
for o in bpy.data.objects: o.hide_render = True
for n, p in show: o = bpy.data.objects[n].copy(); sc.collection.objects.link(o); x, y, r = [float(v) for v in p.split(",")]; o.location = (x, y, 0); o.rotation_euler[2] = math.radians(r); o.hide_render = False
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground"); bg.inputs[0].default_value = (.60, .64, .70, 1); bg.inputs[1].default_value = .8
if not bg.outputs[0].links: w.node_tree.links.new(bg.outputs[0], (w.node_tree.nodes.get("World Output") or w.node_tree.nodes.new("ShaderNodeOutputWorld")).inputs[0])
s = bpy.data.lights.new("S", 'SUN'); s.energy = 2.2; s.angle = .25; s.color = (1, .90, .76); so = bpy.data.objects.new("S", s); so.rotation_euler = (math.radians(52), 0, math.radians(35)); sc.collection.objects.link(so)
me = bpy.data.meshes.new("g"); R = 60; me.from_pydata([(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name="UVMap"); [setattr(d, "uv", c) for d, c in zip(me.uv_layers[0].data, ((0, 0), (40, 0), (40, 40), (0, 40)))]; m = bpy.data.materials.new("g"); t = NT(m); x = t.tex("T_GroundForest", t.uv(1.)); t.out(x['c'], x['r'], t.nrm(x['n'])); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("g", me))
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .4; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
f = [float(v) for v in A[2:9]]; c = bpy.data.cameras.new("C"); co = bpy.data.objects.new("C", c); sc.collection.objects.link(co); sc.camera = co; co.location = f[:3]; co.rotation_euler = (Vector(f[3:6])-Vector(f[:3])).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(f[6]); c.clip_end = 500; W, H = [int(v) for v in (A[9] if len(A) > 9 else "1500x1000").split("x")]; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = A[1]; bpy.ops.render.render(write_still=True)
