"""Render kiem v2 (Cycles) tu FBX da xuat. ... -P mock_weapons_v2render.py -- <kiem.fbx> <thu muc ra>"""
import bpy, sys, math
from math import radians
from mathutils import Matrix, Vector
fbx, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
o = bpy.data.objects[0]; sc = bpy.context.scene
COL = {"M_Steel": ((.15, .16, .21), .32), "M_Gold": ((.57, .43, .22), .36), "M_Silver": ((.36, .40, .54), .24)}
GOLD_DARK = (.085, .05, .02)
for i, s in enumerate(o.material_slots):
    c, r = COL[s.material.name.split(".")[0]]
    m = bpy.data.materials.new("v"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = r
    if o.data.color_attributes:                       # cavity: ranh toi, go sang (nhu cong thuc de xuat cho UE)
        nt = m.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = o.data.color_attributes[0].name
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        dark = GOLD_DARK if "Gold" in s.material.name else tuple(x * .22 for x in c)
        mx.inputs[6].default_value = (*dark, 1); mx.inputs[7].default_value = (*c, 1)
        nt.links.new(vc.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    o.data.materials[i] = m
zmin = min(v.co.z for v in o.data.vertices); zmax = max(v.co.z for v in o.data.vertices)
if zmax > 5: raise SystemExit("don vi la")
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.018, .015, .013, 1)
def area(loc, tgt, sx, sy, e, col):
    l = bpy.data.lights.new("a", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col
    a = bpy.data.objects.new("a", l); sc.collection.objects.link(a)
    a.matrix_world = Matrix.Translation(loc) @ (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
area((-1.1, -1.0, .5), (0, 0, .2), .5, 1.6, 20, (1, .95, .88))
area((1.3, -.7, .1), (0, 0, .1), .35, 1.6, 8, (.75, .85, 1))
area((.2, -1.6, 1.2), (0, 0, 0), .7, .3, 10, (1, 1, 1))
area((0, 1.2, .6), (0, 0, .2), 1, 1, 14, (.8, .88, 1))
area((-.5, -3.6, .5), (0, 0, .3), 1.6, 2.4, 22, (1, .97, .93))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
def shot(fn, eye, tgt, res, ortho=None, lens=85, up=-1):
    f = (Vector(tgt) - Vector(eye)).normalized(); u = Vector((0, 0, up)); r = f.cross(u).normalized(); u = r.cross(f)
    cam.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.clip_start = .01
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{out}/{fn}"
    bpy.ops.render.render(write_still=True)
L = zmax - zmin; mid = (zmin + zmax) / 2; S0 = .144
sc.render.film_transparent = False
PX = .001122                                        # m/px cua sword_crop.png -> cung ty le voi anh concept
H = 1500; axis_y = 471                              # hang anh cua goc luoi tren crop da xoay thang
cz = S0 + (H / 2 - axis_y) * PX
shot("full.png", (0, -3, cz), (0, 0, cz), (300, H), H * PX)
Hc = 480; cz = S0 + (80 + Hc / 2 - axis_y) * PX     # vung crop y 80..560, phong 4 lan
shot("hilt.png", (0, -3, cz), (0, 0, cz), (1120, 1920), Hc * PX)
shot("side.png", (3, 0, mid), (0, 0, mid), (300, H), H * PX)
shot("hilt34.png", (.45, -.95, -.10), (0, 0, .03), (1200, 1500), lens=62)
shot("pommel.png", (.30, -.45, -.30), (0, 0, -.20), (900, 900), lens=70)
