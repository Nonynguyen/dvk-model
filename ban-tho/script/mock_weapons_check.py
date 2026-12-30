"""Kiem tra ban mock vu khi: nhap lai FBX vao canh trong, do, kiem vung cam, render anh."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, csv, json, math, os, sys
from math import radians, sin, cos
from mathutils import Vector, Matrix
ROOT = DVK
OUT = ROOT + "/models/ban-tho/xuat/Weapons"
REP = ROOT + "/kit/reports/MOCK/weapons"
os.makedirs(REP, exist_ok=True)
NAMES = ["SM_KiemVong", "SM_FieldSword_A", "SM_FieldSword_B", "SM_FieldSpear_A", "SM_FieldSpear_B"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
fails, rep, src = [], {}, {}
def check(c, msg):
    print("OK  " if c else "FAIL", msg)
    if not c: fails.append(msg)

for n in NAMES:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f"{OUT}/{n}.fbx")
    new = [o for o in bpy.data.objects if o not in before]
    check(len(new) == 1 and new[0].type == 'MESH', f"{n}: dung 1 mesh trong FBX")
    o = new[0]
    V = [o.matrix_world @ v.co * 100 for v in o.data.vertices]
    lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    slots = [m.name.split(".")[0] for m in o.data.materials]
    used = {p.material_index for p in o.data.polygons}
    loc = o.matrix_world.translation * 100
    edges = {}
    for p in o.data.polygons:
        for e in p.edge_keys: edges[e] = edges.get(e, 0) + 1
    rep[n] = dict(tris=tris, min_cm=[round(x, 2) for x in lo], max_cm=[round(x, 2) for x in hi], slots=slots,
                  uv=len(o.data.uv_layers), degenerate=sum(p.area < 1e-10 for p in o.data.polygons), open_edges=sum(c == 1 for c in edges.values()))
    print(n, rep[n])
    check(loc.length < .01, f"{n}: goc o (0,0,0)")
    check(len(used) == len(slots), f"{n}: moi slot deu co mat")
    check(len(o.data.uv_layers) == 1, f"{n}: co UV")
    if n == "SM_KiemVong":
        check(abs(hi[2] - lo[2] - 156) <= 1, f"kiem dai {hi[2]-lo[2]:.2f} cm")
        gold = [V[i] for p in o.data.polygons if slots[p.material_index] == "M_Gold" for i in p.vertices]
        top = min(v.z for v in gold if 6 < abs(v.x) < 8); low = max(v.z for v in gold if abs(v.x) > 9)
        check(abs(top - 8) < .5, f"mep tren chan tay z={top:.2f}; goc duoi canh z={low:.2f}; be ngang {hi[0]-lo[0]:.1f} cm")
        check(abs(hi[2] - 14.4 - 113) < .5, f"luoi {hi[2]-14.4:.1f} cm tinh tu z=14.4")
        g = [v for v in V if abs(v.z) < 3.4]
        rad = max(math.hypot(v.x, v.y) for v in g)
        rep[n]["grip_diameter_cm"] = round(2 * rad, 2); rep[n]["guard_top_z"] = round(top, 2); rep[n]["guard_low_z"] = round(low, 2)
        cal = [max(v.x * cos(a) + v.y * sin(a) for v in sl) - min(v.x * cos(a) + v.y * sin(a) for v in sl)
               for zc in range(-3, 4) for sl in [[v for v in V if abs(v.z - zc) < .6]] for a in [radians(q * 10) for q in range(18)]]
        rep[n]["grip_caliper_cm"] = [round(min(cal), 2), round(max(cal), 2)]
        print("thuoc kep can quanh goc", rep[n]["grip_caliper_cm"], "mau dinh", [a.name for a in o.data.color_attributes])
        check(2.8 <= 2 * rad <= 3.65, f"duong kinh vong bao can tai cho nam {2*rad:.2f} cm")
        b = [v for v in V if v.z > 26]
        check(max(abs(v.x) for v in b) > 3 * max(abs(v.y) for v in b), "canh chem theo X")
        check(sorted(slots) == ["M_Gold", "M_Silver", "M_Steel"], f"slot {slots}")
        check(tris <= 9500, f"{n}: {tris} tam giac")
    else:
        check(tris < 1500, f"{n}: {tris} tam giac")
        check(-25 <= lo[2] <= -10, f"{n}: chim {-lo[2]:.1f} cm")
    src[n] = o

P = json.load(open(ROOT + "/models/ban-tho/xuat/placements_weapons.json", encoding="utf-8"))
R = [(float(r["ue_x_cm"]), float(r["ue_y_cm"])) for r in csv.DictReader(open(ROOT + "/kit/reference/route.csv", encoding="utf-8-sig"))]
def sd(x, y, a, b):
    best = 1e9   # do doc lap: lay mau day tren doan
    for i in range(401):
        t = i / 400
        best = min(best, math.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])))
    return best
dP = min(math.hypot(p["x"] + 7000, p["y"] - 2800) for p in P)
dR = min(sd(p["x"], p["y"], a, b) for p in P for a, b in zip(R, R[1:]))
def up(p):
    cp, spp, cr, sr = cos(radians(p["pitch"])), sin(radians(p["pitch"])), cos(radians(p["roll"])), sin(radians(p["roll"]))
    return Vector((-cr * spp, sr, cr * cp))
tilt = [math.degrees(math.acos(up(p).z)) for p in P]
cnt = {}
for p in P: cnt[p["asset"]] = cnt.get(p["asset"], 0) + 1
grp = {}
for p in P: grp[p["group"]] = grp.get(p["group"], 0) + 1
nn = [min(math.hypot(p["x"] - q["x"], p["y"] - q["y"]) for q in P if q is not p) for p in P]
edge = sum(math.hypot(p["x"], p["y"]) >= 8000 for p in P)
check(48 <= len(P) <= 60, f"so luong {len(P)}"); check(len(grp) >= 6, f"cum {grp}")
check(dP >= 600, f"gan P14 nhat {dP:.0f} cm"); check(dR >= 250, f"gan duong nhat {dR:.0f} cm")
check(not any(abs(p["x"]) < 3700 and abs(p["y"]) < 4100 for p in P), "khong mon nao trong hinh chu nhat thanh")
check(5 <= min(tilt) and max(tilt) <= 25, f"nghieng {min(tilt):.1f}-{max(tilt):.1f} do")
check(all(p["z"] is None and p["collide"] is False for p in P), "z=null, collide=false")
low = [p["z_offset"] for p in P if p["z_offset"]]
check(all(-15 <= z <= -5 for z in low), f"{len(low)} mon ha thap 5-15 cm")
check(set(cnt) == set(NAMES[1:]), f"mau {cnt}")
print(f"mep dong (r>=80m): {edge}/{len(P)}; lang gieng gan nhat {min(nn):.0f}-{max(nn):.0f} cm")
rep["placements"] = dict(count=len(P), by_asset=cnt, by_group=grp, min_P14_cm=round(dP), min_route_cm=round(dR), edge=edge, tilt=[round(min(tilt), 1), round(max(tilt), 1)], lowered=len(low))
rep["fails"] = fails
json.dump(rep, open(REP + "/check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ------------------------------------------------------------- render
COL = {"M_Steel": ((.20, .22, .27), 1, .30), "M_Silver": ((.36, .40, .54), 1, .24), "M_Gold": ((.57, .43, .22), 1, .36), "M_Leather": ((.13, .045, .025), 0, .65),
       "M_Rust": ((.20, .085, .04), .35, .8), "M_Wood": ((.17, .115, .07), 0, .85), "M_ClothRed": ((.27, .025, .025), 0, .9)}
def flat(name, c, metal=0, rough=.8, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    return m
for m in list(bpy.data.materials):
    k = m.name.split(".")[0]
    if k in COL:
        nm = flat("v_" + m.name, *COL[k])
        for o in src.values():
            for i, s in enumerate(o.material_slots):
                if s.material == m: o.data.materials[i] = nm
sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} or e == "BLENDER_EEVEE")
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (.30, .35, .40, 1); bg.inputs[1].default_value = .45
def add(data, mw=None):
    o = bpy.data.objects.new("x", data); sc.collection.objects.link(o)
    if mw is not None: o.matrix_world = mw
    return o
def light(rot, e, ang=5):
    l = bpy.data.lights.new("s", 'SUN'); l.energy = e; l.angle = radians(ang)
    add(l, Matrix.Rotation(radians(rot[1]), 4, 'Z') @ Matrix.Rotation(radians(rot[0]), 4, 'X'))
light((55, 35), 3.5); light((60, 200), 1.6)
cam = add(bpy.data.cameras.new("c")); sc.camera = cam
def shot(fn, loc, tgt, res, ortho=None, lens=50):
    d = Vector(tgt) - Vector(loc)
    cam.matrix_world = Matrix.Translation(loc) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens; cam.data.clip_end = 2000; cam.data.clip_start = .01
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = f"{REP}/{fn}"
    bpy.ops.render.render(write_still=True)
def box(c, s, m):
    import bmesh
    me = bpy.data.meshes.new("b"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.materials.append(m); o = add(me); o.location = c; o.scale = s; return o
def text(t, loc, size, m, rot):
    c = bpy.data.curves.new("t", 'FONT'); c.body = t; c.size = size; c.align_x = 'CENTER'; c.materials.append(m)
    o = add(c); o.location = loc; o.rotation_euler = rot; return o
white, dark, red = flat("white", (.8, .8, .8), emit=.6), flat("dark", (.03, .04, .04)), flat("redm", (.8, .1, .05), emit=.5)
tmp = []
def clear():
    for o in tmp: bpy.data.objects.remove(o)
    tmp.clear()
for o in src.values(): o.hide_render = True

# 1. kiem + thuoc 1 m tung 10 cm (nhin tu -Y, kiem nam ngang)
lay = Matrix.Rotation(radians(90), 4, 'Y'); x0 = -.78; xg = x0 + .286
tmp.append(add(src["SM_KiemVong"].data, Matrix.Translation((xg, 0, .16)) @ lay))
tmp.append(add(src["SM_KiemVong"].data, Matrix.Translation((xg, 0, -.06)) @ lay @ Matrix.Rotation(radians(90), 4, 'Z')))
for i in range(10): tmp.append(box((x0 + .05 + i * .1, 0, -.20), (.1, .01, .016), white if i % 2 else dark))
for t, x in (("0", x0), ("100 cm", x0 + 1), ("156", x0 + 1.56)):
    tmp.append(box((x, 0, -.195), (.003, .012, .06), red)); tmp.append(text(t, (x, 0, -.26), .032, white, (radians(90), 0, 0)))
tmp.append(box((xg, 0, .24), (.003, .002, .06), red)); tmp.append(text("goc (0,0,0)", (xg, 0, .28), .03, white, (radians(90), 0, 0)))
shot("v2_sword_ruler.png", (0, -4, 0), (0, 0, 0), (2000, 760), 1.72)
clear()
# 3. bon mau canh nhau tren mat dat (kem kiem dang cam de so)
g = box((0, 0, -.5), (8, 8, 1), flat("gnd", (.16, .15, .09)))
g.location.z = -.5; tmp.append(g)
for i, n in enumerate(NAMES):
    x = -1.35 + i * .68
    tmp.append(add(src[n].data, Matrix.Translation((x, 0, .30 if i == 0 else 0))))
for i in range(5): tmp.append(box((-1.75, 0, .1 + i * .2), (.03, .03, .2), white if i % 2 else dark))
shot("v2_field_four.png", (.2, -6, 1.3), (.2, 0, 1.0), (1800, 1200), lens=60)
clear()
# 4. canh rai: ground phang, thanh la hop, goc nhin P10 va P13 va P14
gnd = box((-60, 0, -.5), (300, 300, 1), flat("gnd2", (.20, .18, .09)))
path = flat("path", (.10, .08, .06)); stone = flat("stone", (.25, .25, .24)); tree = flat("tree", (.04, .06, .035))
B = lambda x, y, z=0: Vector((x / 100, -y / 100, z))
box((0, 0, 5), (64, 72, 10), stone); box((-32.2, 0, 3), (.3, 5, 6), dark)
for a, b in zip(R, R[1:]):
    a, b = B(*a), B(*b); d = b - a
    o = box((a + b) / 2, (d.length + 2, 3.5, .03), path); o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
for p in P:
    # ma tran UE -> Blender: M_b = F * M_ue * F, F = diag(1,-1,1)
    cy, sy = cos(radians(p["yaw"])), sin(radians(p["yaw"])); cp, sp = cos(radians(p["pitch"])), sin(radians(p["pitch"])); cr, sr = cos(radians(p["roll"])), sin(radians(p["roll"]))
    X = (cp * cy, cp * sy, sp); Y = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp); Z = (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)
    M = Matrix((X, Y, Z)).transposed(); F = Matrix.Diagonal((1, -1, 1))
    add(src[p["asset"]].data, Matrix.Translation(B(p["x"], p["y"], p["z_offset"] / 100)) @ (F @ M @ F).to_4x4() @ Matrix.Scale(p["scale"], 4))
eye = lambda x, y: B(x, y, 2.3)
shot("view_P10_to_gate.png", eye(-8450, -5500), B(-4200, -900, 1.2), (1700, 850), lens=30)
shot("view_P13_field.png", eye(-8950, 700), B(-5500, 2200, 1.0), (1700, 850), lens=28)
shot("view_P14_edge.png", eye(-6300, 2500), B(-8100, 4300, .8), (1700, 850), lens=28)
# 5. ban do nhin tu tren (bac = +X len tren, dong = phai), ky hieu phong to
for o in list(bpy.data.objects):
    if o is not cam: bpy.data.objects.remove(o)
sc.view_settings.view_transform = 'Standard'
bg.inputs[1].default_value = 0
def em(n, c): return flat(n, c, emit=1)
import bmesh
def disc(c, r, m, z, n=48, inner=None):
    me = bpy.data.meshes.new("d"); bm = bmesh.new()
    pts = [(cos(2 * math.pi * i / n), sin(2 * math.pi * i / n)) for i in range(n)]
    if inner is None: bm.faces.new([bm.verts.new((c.x + r * a, c.y + r * b, z)) for a, b in pts])
    else:
        a = [bm.verts.new((c.x + r * u, c.y + r * v, z)) for u, v in pts]; b = [bm.verts.new((c.x + inner * u, c.y + inner * v, z)) for u, v in pts]
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.to_mesh(me); bm.free(); me.materials.append(m); add(me)
C = {"SM_FieldSword_A": em("m1", (.02, .12, .55)), "SM_FieldSword_B": em("m2", (.10, .55, .80)),
     "SM_FieldSpear_A": em("m3", (.65, .02, .02)), "SM_FieldSpear_B": em("m4", (.80, .35, .02))}
ink, zone = em("ink", (.02, .02, .02)), em("zone", (.75, .45, .40))
box((-50, 0, -5), (400, 400, 1), em("forest", (.10, .20, .12)))
disc(B(0, 0), 97, em("meadow", (.55, .52, .28)), -4, 96)
box((0, 0, -2), (74, 82, .1), zone); box((0, 0, -1.5), (64, 72, .1), em("castle", (.12, .13, .13))); box((-31, 0, -1), (3, 5, .1), em("gate", (.9, .8, .4)))
disc(B(-7000, 2800), 6, zone, -2)
road = em("road", (.85, .75, .50))
for a, b in zip(R, R[1:]):
    a, b = B(*a), B(*b); d = b - a
    for wd, m, z in ((5, zone, -2.5), (1.2, road, -1)):
        o = box((a + b) / 2 + Vector((0, 0, z)), (d.length, wd, .05), m); o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    disc(a, 2.5, zone, -2.5); disc(b, 2.5, zone, -2.5)
for p in P: disc(B(p["x"], p["y"]), .75, C[p["asset"]], 1, 20)
R90 = (0, 0, radians(-90))
for i, (x, y) in enumerate(R):
    if i in (9, 12, 13, 17): text(f"P{i+1}", B(x + 260, y - 130, 2), 2.6, ink if i != 17 else white, R90)
for i, (n, m) in enumerate(C.items()):
    disc(B(-1700 - i * 450, -9100), 1, m, 1, 20); text(f"{n[3:]} x{cnt[n]}", B(-1800 - i * 450, -7650, 2), 2.2, ink, R90)
box(B(-10900, 6500, 1), (.5, 20, .1), white); text("20 m", B(-10700, 6500, 2), 2.4, white, R90)
text("BAC ^", B(-700, -8300, 2), 2.6, ink, R90)
cam.data.type, cam.data.ortho_scale, cam.data.clip_end = 'ORTHO', 196, 500
cam.matrix_world = Matrix.Translation((-62, 0, 100)) @ Matrix.Rotation(radians(-90), 4, 'Z')
sc.render.resolution_x, sc.render.resolution_y = 1900, 1130
sc.render.filepath = REP + "/map_top.png"; bpy.ops.render.render(write_still=True)
print("FAILS", fails)
if fails: sys.exit(1)
