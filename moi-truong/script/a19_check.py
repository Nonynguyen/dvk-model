"""A19 buoc 4: nhap lai FBX, do dac, kiem bo rai, render canh. ... -P a19_check.py -- <thu muc ra> [views: P10,P14a,P14b,map] [--height f] [--place f]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, csv, math, sys, os
import numpy as np
from math import sin, cos, radians
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; REP = A[0]; views = A[1].split(",") if len(A) > 1 and not A[1].startswith("--") else []
opt = lambda k, d: A[A.index(k) + 1] if k in A else d
R0 = DVK+"/"; pick = lambda *p: next((q for q in p if os.path.exists(q)), p[-1])
HF, PL = opt("--height", pick(R0 + "models/moi-truong/bo-tri/heightfield.json", R0 + "models/ban-tho/xuat/heightfield.json")), opt("--place", R0 + "models/moi-truong/bo-tri/placements_weapons.json")
FB, TEX = R0 + "models/moi-truong/fbx/Weapons/", R0 + "models/moi-truong/textures/Weapons/T_FieldWeapons_"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
fails, rep = [], {"height": HF, "meshes": {}}
def check(c, t):
    print("OK  " if c else "FAIL", t)
    if not c: fails.append(t)
def load(p):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); return [o for o in bpy.data.objects if o not in old]
_i = bpy.data.images.load(TEX + "ORM.png"); _i.colorspace_settings.name = "Non-Color"; AOI = np.empty(2048 * 2048 * 4, np.float32); _i.pixels.foreach_get(AOI); AOI = AOI.reshape(2048, 2048, 4)[..., 0]
N = ["SM_FieldSword_A", "SM_FieldSword_B", "SM_FieldSpear_A", "SM_FieldSpear_B", "SM_FieldStake_A"]; src, vert = {}, {}
for n in N:
    tr = []
    for sfx in ("", "_LOD1", "_LOD2"):
        o = load(FB + n + sfx + ".fbx"); check(len(o) == 1 and o[0].type == 'MESH', f"{n}{sfx}: 1 mesh"); o = o[0]; me = o.data
        V = np.array([o.matrix_world @ v.co for v in me.vertices]) * 100; uv = np.array([l.uv for l in me.uv_layers[0].data]); tr.append(len(me.polygons))
        check(o.matrix_world.translation.length < 1e-6 and len(me.materials) == 1 and len(me.uv_layers) == 1 and uv.min() >= 0 and uv.max() <= 1, f"{n}{sfx}: goc 0, 1 slot {[m.name.split('.')[0] for m in me.materials]}, UV trong 0-1; z {V[:,2].min():.1f}..{V[:,2].max():.1f}")
        ca = me.color_attributes[0]; q = np.array([c.color for c in ca.data]); idx = np.arange(len(ca.data)) if ca.domain == 'POINT' else np.array([l.vertex_index for l in me.loops])
        if sfx == "": src[n], vert[n] = o, V
        px = np.clip((uv.reshape(-1, 3, 2).mean(1) * [2047, 2047]).astype(int), 0, 2047); fa = np.array([q.area for q in me.polygons]); g_ = AOI[px[:, 1], px[:, 0]]; m_ = float((g_ * fa).sum() / fa.sum())
        check(m_ > .55 and (g_ < .02).mean() < .08, f"{n}{sfx}: AO trung binh theo dien tich {m_:.2f}, mat AO gan 0: {(g_ < .02).mean():.1%}")
        if n == "SM_FieldSpear_A":
            x, z = V[idx, 0], V[idx, 2]; tie = (x > 1.2) & (x < 2.0) & (z > 142) & (z < 174) & (np.abs(V[idx, 1]) < 1.4); far = x > 40
            check(q[tie, 3].max() < .06 and q[far, 3].max() > .8, f"{n}{sfx}: gio (alpha mau dinh) cho buoc toi da {q[tie,3].max():.2f}, dau vai {q[far,3].max():.2f}")
        o.hide_render = True
    check(tr[0] <= 4000, f"{n}: tam giac {tr}, ti le {tr[1]/tr[0]:.0%} / {tr[2]/tr[0]:.0%}"); rep["meshes"][n] = dict(tris=tr, zmin=round(float(vert[n][:, 2].min()), 1), zmax=round(float(vert[n][:, 2].max()), 1))
P = json.load(open(PL, encoding="utf-8")); H = json.load(open(HF, encoding="utf-8")); Z = np.array(H["z"], float).reshape(H["ny"], H["nx"])
def ground(x, y):
    u, v = (np.asarray(x) - H["origin_x"]) / H["step"], (np.asarray(y) - H["origin_y"]) / H["step"]; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
    return (Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b
hf_ground = ground; TF = [R0 + f"models/moi-truong/fbx/Island/SM_IslandTerrain_0{i}.fbx" for i in range(9)]
if all(map(os.path.exists, TF)):                              # do theo LUOI dia hinh that, khong theo heightfield
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for f in TF:
        ob = load(f)
        for o in ob:
            if o.type == 'MESH' and not o.name.startswith("UCX"): k = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[k + a for a in q.vertices] for q in o.data.polygons]
        for o in ob: bpy.data.objects.remove(o)
    TB = BVHTree.FromPolygons(vs, fs); dn = Vector((0, 0, -1)); ground = np.vectorize(lambda x, y: TB.ray_cast(Vector((x / 100, -y / 100, 60)), dn)[0].z * 100, otypes=[float]); rep["ground"] = "luoi SM_IslandTerrain"
else: rep["ground"] = "heightfield"
print("     mat dat do theo", rep["ground"])
def rot(p):
    cy, sy, cp, sp, cr, sr = (f(radians(p[k])) for k in ("yaw", "pitch", "roll") for f in (cos, sin))
    M = Matrix(((cp * cy, cp * sy, sp), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp))).transposed(); F = Matrix.Diagonal((1, -1, 1)); return F @ M @ F
R = [(float(r["ue_x_cm"]), float(r["ue_y_cm"])) for r in csv.DictReader(open(R0 + "kit/reference/route.csv", encoding="utf-8-sig"))]
PT = [tuple(p[:2]) for p in json.load(open(R0 + "models/moi-truong/script/a19_path.json"))][::5]
def sd(X, Y, L=None):
    best = np.full(X.shape, 1e9); L = L or R + [None] + PT
    for a, b in zip(L, L[1:]):
        if a is None or b is None: continue
        d = np.subtract(b, a); t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d), 0, 1); best = np.minimum(best, np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]))
    return best
tilt, bury, tip, rd, pd, ztop = [], [], [], [], [], []
for p in P:
    M = np.array(rot(p)) * p["scale"]; W = vert[p["asset"]] @ M.T; X, Y, ZZ = p["x"] + W[:, 0], p["y"] - W[:, 1], p["z"] + W[:, 2]; dep = ground(X, Y) - ZZ
    low = vert[p["asset"]][:, 2] < vert[p["asset"]][:, 2].min() + 1.5; bury.append(float(dep[low].min())); tilt.append(math.degrees(math.acos(min(1, rot(p)[2][2]))))
    if p["asset"] == "SM_FieldSpear_B": far = vert[p["asset"]][:, 0].argmax(); tip.append(float(dep[vert[p["asset"]][:, 0] > vert[p["asset"]][far, 0] - .5].max()))
    body = (dep < 0) & (dep > -190); rd.append((p["group"], float((sd(X[body], Y[body], PT) if p["group"].startswith("tien") else sd(X[body], Y[body])).min()))); pd.append(float(np.hypot(X[body] - R[13][0], Y[body] - R[13][1]).min())); ztop.append(float(-dep.min()))
cnt = {n: sum(p["asset"] == n for p in P) for n in N}; wpn = len(P) - cnt[N[4]]; grp = {}
for p in P: grp[p["group"]] = grp.get(p["group"], 0) + 1
DO = [bool(p.get("do")) for p in P]; nam = [t for t, d in zip(tilt, DO) if d]; tilt = [t for t, d in zip(tilt, DO) if not d]; bury = [b for b, d in zip(bury, DO) if not d]
if nam: check(65 <= min(nam) and max(nam) <= 112, f"mon do nam {len(nam)}, nghieng {min(nam):.0f}..{max(nam):.0f} do")
check(40 <= wpn <= 140, f"so luong {len(P)} (vu khi {wpn}, coc {cnt[N[4]]}): {cnt}"); print("     cum", grp)
check(5 <= min(tilt) and max(tilt) <= 25, f"nghieng {min(tilt):.1f}..{max(tilt):.1f} do"); check(10 <= min(bury) and max(bury) <= 30, f"lun do o dau cam (tinh ca doc dat) {min(bury):.1f}..{max(bury):.1f} cm")
print(f"     mui giao gay guc sat than, con dinh tho go, cach dat {-max(tip):.0f}..{-min(tip):.0f} cm (theo gop y, khong cham dat)"); check(min(pd) >= 600, f"moi diem luoi cach P14 it nhat {min(pd):.0f} cm"); rn, rd = min(v for g, v in rd if g.startswith("tien")), min(v for g, v in rd if not g.startswith("tien")); check(rn >= 150, f"tien canh P10: moi diem luoi cach tim duong mon it nhat {rn:.0f} cm"); check(rd >= 250, f"mon con lai: moi diem luoi cach tim duong it nhat {rd:.0f} cm")
zd = [z for z, d in zip(ztop, DO) if d]; ztop = [z for z, d in zip(ztop, DO) if not d]; check(min(ztop) > 35, f"phan nho len it nhat {min(ztop):.0f} cm; mon do nam cao {min(zd or [0]):.0f}..{max(zd or [0]):.0f} cm"); check(not any(p["collide"] for p in P), "collide = false")
rep.update(count=len(P), weapons=wpn, by_asset=cnt, by_group=grp, tilt=[min(tilt), max(tilt)], bury=[min(bury), max(bury)], spearB_tip=[min(tip), max(tip)], min_P14=min(pd), min_route=rd, min_path_foreground=rn, tris_total=[sum(rep["meshes"][p["asset"]]["tris"][k] for p in P) for k in range(3)], fails=fails)
json.dump(rep, open(REP + "/check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("tong tam giac LOD0/1/2 theo bo rai", rep["tris_total"]); print("FAILS", fails)
if not views: sys.exit(1 if fails else 0)

# ------------------------------------------------------------------ canh
def flat(n, c, r=.9, me=0, emit=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    return m
fw = flat("fw", (1, 1, 1)); nt = fw.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); L, Nn = nt.links.new, nt.nodes.new
def tex(k, cs): t = Nn('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + k + ".png"); t.image.colorspace_settings.name = cs; return t
L(tex("BC", 'sRGB').outputs[0], b.inputs['Base Color']); s = Nn('ShaderNodeSeparateColor'); L(tex("ORM", 'Non-Color').outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
cv = Nn('ShaderNodeRGBCurve'); c = cv.mapping.curves[1].points; c[0].location, c[1].location = (0, 1), (1, 0); cv.mapping.update(); nm = Nn('ShaderNodeNormalMap'); L(tex("N", 'Non-Color').outputs[0], cv.inputs[1]); L(cv.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
for n in N: src[n].data.materials.clear(); src[n].data.materials.append(fw)
def put(data, p, z=None):
    o = bpy.data.objects.new("i", data); sc.collection.objects.link(o); o.matrix_world = Matrix.Translation((p["x"] / 100, -p["y"] / 100, (p["z"] if z is None else z) / 100)) @ rot(p).to_4x4() @ Matrix.Scale(p["scale"], 4); return o
top_only = views == ["map"]
for p in P: put(src[p["asset"]].data, p)
MC = {"M_Stone": (.20, .19, .17), "M_StoneDark": (.11, .105, .10), "M_Moss": (.06, .075, .03), "M_Bark": (.055, .045, .035), "M_Leaf": (.13, .075, .03), "M_Grass": (.10, .095, .035), "M_DryGrass": (.24, .19, .09), "M_Dirt": (.055, .042, .032), "M_Ground": (.075, .066, .032), "M_Sand": (.2, .17, .12)}
mats = {k: flat(k, v) for k, v in MC.items()}
for k, tn, al in (("M_Grass", "T_Grass", 1), ("M_Leaf", "T_Leaves", 1), ("M_Bark", "T_Bark", 0)):          # texture that cua track Dao (chi doc)
    fp = R0 + f"models/moi-truong/textures/Island/{tn}_BC.png"
    if os.path.exists(fp):
        t_ = mats[k].node_tree; i_ = t_.nodes.new('ShaderNodeTexImage'); i_.image = bpy.data.images.load(fp); b_ = next(q for q in t_.nodes if q.type == 'BSDF_PRINCIPLED'); t_.links.new(i_.outputs[0], b_.inputs['Base Color'])
        if al: t_.links.new(i_.outputs[1], b_.inputs['Alpha'])
def ctx(path):
    d = []
    for o in load(path):
        if o.type != 'MESH' or o.name.startswith("UCX"): o.hide_render = True; continue
        for i, m in enumerate(o.data.materials): o.data.materials[i] = mats.get(m.name.split(".")[0], mats["M_Stone"])
        o.hide_render = True; d.append(o)
    return d
if not top_only:
    EX, MK = R0 + "models/moi-truong/", R0 + "models/ban-tho/xuat/"; cache, gobs, terr, solid, used = {}, [], [], [], set()          # uu tien ban that cua track Dao / Thanh, thieu moi lay mock
    def fbx(sub, n):
        p = pick(f"{EX}fbx/{sub}/{n}.fbx", f"{MK}{sub}/{n}.fbx"); used.add((sub, "mock" if "/ban-tho/" in p else "that")); return ctx(p) if os.path.exists(p) else []
    for i in range(9):
        for o in fbx("Island", f"SM_IslandTerrain_0{i}"): o.hide_render = False; terr.append(o)
    GRF = opt('--grass', R0 + 'models/moi-truong/script/a16_grass_base.json')
    def scat(f, sub, near=None, path=None):
        q = json.load(open(path if path and os.path.exists(path) else pick(EX + "bo-tri/" + f, MK + f), encoding="utf-8")); q = q if isinstance(q, list) else q["instances"]
        for p in q:
            if "Terrain" in p["asset"] or (near and min(math.hypot(p["x"] + 7600, p["y"] + 3500), math.hypot(p["x"] + 7000, p["y"] - 2800)) > near): continue
            if p["asset"] not in cache: cache[p["asset"]] = fbx(sub, p["asset"])
            for o in cache[p["asset"]]:
                k_ = put(o.data, p, p["z"] if p["z"] is not None else float(ground(p["x"], p["y"])) + p.get("z_offset", 0))
                if any(k in p["asset"] for k in ("Grass", "Fern", "Bush")): gobs.append((k_, p, max(v.co.z for v in o.data.vertices) * 100 * p["scale"]))
                else: solid.append((k_, p["asset"]))
    scat("placements_castle.json", "Castle"); scat("placements_island.json", "Island"); scat("placements_grass.json", "Island", 6000, GRF)
    print("     canh dung", sorted(used), "| co", len(gobs)); rep["scene"] = [list(u) for u in sorted(used)]
    # doi chieu voi LUOI dia hinh that (heightfield buoc 200 cm co the lech luoi) va voi da / re / tuong
    def bvh(obs):
        vs, fs, own = [], [], []
        for o, n in obs:
            k = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[k + a for a in q.vertices] for q in o.data.polygons]; own += [n] * len(o.data.polygons)
        return BVHTree.FromPolygons(vs, fs), own
    bpy.context.view_layer.update()
    # LUOI vu khi giao LUOI vat dac (go cay, da, re, tuong, gach vo, go reu; bo the la) + kiem nam tron ben trong
    lech, dung, la = [], [], []; from mathutils import Euler
    def polys(o, leaf):
        me = o.data; k = {i for i, m in enumerate(me.materials) if m and m.name.startswith("M_Leaf")}; return [tuple(q.vertices) for q in me.polygons if (q.material_index in k) == leaf]
    geo = {}
    for o, n in solid:
        if n == "SM_Ivy": continue
        if o.data.name not in geo:
            V = np.array([v.co for v in o.data.vertices]); geo[o.data.name] = (V, BVHTree.FromPolygons(V.tolist(), polys(o, False)), BVHTree.FromPolygons(V.tolist(), polys(o, True)) if "Tree" in n else None, float(np.linalg.norm(V[:, :2], axis=1).max()))
    WV = {n: (np.array([v.co for v in src[n].data.vertices]), [tuple(q.vertices) for q in src[n].data.polygons]) for n in N}
    Wb = []
    for p in P:
        lech.append(float(ground(p["x"], p["y"]) - hf_ground(p["x"], p["y"]))); M_ = Matrix.Translation((p["x"] / 100, -p["y"] / 100, p["z"] / 100)) @ rot(p).to_4x4() @ Matrix.Scale(p["scale"], 4); Wb.append(M_)
        for o, n in solid:
            if o.data.name not in geo: continue
            V, B1, B2, r = geo[o.data.name]; sc_ = o.matrix_world.to_scale().x
            if math.hypot(o.matrix_world.translation.x - M_.translation.x, o.matrix_world.translation.y - M_.translation.y) > r * sc_ + 2.3: continue
            L_ = o.matrix_world.inverted() @ M_; v_, f_ = WV[p["asset"]]; w_ = v_ @ np.array(L_)[:3, :3].T + np.array(L_)[:3, 3]; bw = BVHTree.FromPolygons(w_.tolist(), f_)
            if B1.overlap(bw): dung.append((p["asset"], p["group"], n, "xuyen"))
            else:
                a = L_ @ Vector((0, 0, .5)); h = B1.ray_cast(a, Vector((0, 0, 1)))
                if h[0] is not None and h[1].z > .15 and h[3] * sc_ < 8: dung.append((p["asset"], p["group"], n, "nam trong"))
            if B2 and B2.overlap(bw): la.append((p["asset"], p["group"], n))
    print(f"     luoi dia hinh lech heightfield 2 m tai cho cam {min(lech):.1f}..{max(lech):.1f} cm; cham la cay {la}"); check(not dung, f"khong mon nao nam trong hay xuyen cay / da / re / tuong / go {dung}")
    # che cong: tia tu hai mat P10 toi SM_Gate (chi tinh vu khi; cay do track Dao do rieng)
    gate = [o for o, n in solid if n == "SM_Gate"]; GV = np.vstack([(np.array([v.co for v in o.data.vertices]) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]) for o in gate]); gf, k = [], 0
    for o in gate: gf += [tuple(k + a for a in q.vertices) for q in o.data.polygons]; k += len(o.data.vertices)
    GB = BVHTree.FromPolygons(GV.tolist(), gf); vs, fs, own = [], [], []
    for p, M_ in zip(P, Wb): v_, f_ = WV[p["asset"]]; k = len(vs); vs += (v_ @ np.array(M_)[:3, :3].T + np.array(M_)[:3, 3]).tolist(); fs += [tuple(k + a for a in q) for q in f_]; own += [p["asset"][8:] + "/" + p["group"]] * len(f_)
    WB = BVHTree.FromPolygons(vs, fs); g10 = float(ground(-8000, -5200)); a38 = radians(38); che = {}
    for ten, e in (("camera", Vector((-80 - 3.5 * cos(a38), 52 + 3.5 * sin(a38), g10 / 100 + 2))), ("mat", Vector((-80, 52, g10 / 100 + 1.65)))):
        q = GV - np.array(e); az = np.arctan2(q[:, 1], q[:, 0]); el = np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1])); tot = 0; b_ = []
        for u in np.linspace(az.min(), az.max(), 220):
            for v in np.linspace(el.min(), el.max(), 220):
                d = Vector((cos(v) * cos(u), cos(v) * sin(u), sin(v))); h = GB.ray_cast(e, d)
                if h[0] is None: continue
                tot += 1; w_ = WB.ray_cast(e, d, h[3])
                if w_[0] is not None: b_.append(own[w_[2]])
        che[ten] = round(100 * len(b_) / tot, 2); print(f"     cong tu {ten} P10: {tot} tia, vu khi che {che[ten]}% {sorted(set(b_))}")
    check(max(che.values()) < 3, f"vu khi che cong tu P10 {che} % (< 3)"); rep["gate_blocked_percent"] = che
    rep["mesh_ground"] = dict(delta=[min(lech), max(lech)], hits=dung)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 96
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.36, .39, .44, 1); bg.inputs[1].default_value = .9
l = bpy.data.lights.new("s", 'SUN'); l.energy, l.angle, l.color = 2.2, .3, (1, .90, .76); lo = bpy.data.objects.new("s", l); lo.rotation_euler = (radians(58), 0, radians(-40)); sc.collection.objects.link(lo)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.25; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 2000
W = lambda x, y, h: Vector((x / 100, -y / 100, (float(ground(x, y)) + h) / 100))
def shot(fn, eye, tgt, lens, res=(1860, 846)):
    f = (tgt - eye).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f); cam.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4(); cam.data.lens = lens; cam.data.clip_start = .1
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{REP}/{fn}.png"; bpy.ops.render.render(write_still=True)
def mask_grass():
    """ha co trong cac hinh con nhong cua grass_clear.json"""
    n = 0
    for o, p, h in gobs:
        mh = 1e9
        for c in CAP:
            dx, dy = c["bx"] - c["ax"], c["by"] - c["ay"]; t = max(0, min(1, ((p["x"] - c["ax"]) * dx + (p["y"] - c["ay"]) * dy) / max(dx * dx + dy * dy, 1e-9)))
            if math.hypot(p["x"] - c["ax"] - t * dx, p["y"] - c["ay"] - t * dy) < c["r"] + 45 * p["scale"]: mh = min(mh, c["max_h"])
        if h > mh: o.matrix_world = o.matrix_world @ Matrix.Diagonal((1, 1, mh / h, 1)); n += 1
    return n
def count_visible():
    """render ID 360 do tu mat nguoi choi doc duong (P10..P17): ti le diem anh con thay so voi khi khong co gi che"""
    Wm = [o for o in sc.collection.objects if not o.hide_render and o.data in [src[n].data for n in N]]; assert len(Wm) == len(P); rest = [o for o in sc.collection.objects if o.type == 'MESH' and o not in Wm and not o.hide_render]
    old = []                                                  # moi vat lieu thanh den / ma so, GIU alpha cat nguong 0.5 nhu vat lieu Masked cua UE
    for m in [fw] + list(mats.values()):
        t = m.node_tree; oo_ = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); bs = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); e_ = t.nodes.new('ShaderNodeEmission'); old.append((t, bs, oo_))
        if m is fw: oi = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(oi.outputs['Object Index'], e_.inputs['Strength']); e_.inputs[0].default_value = (1, 1, 1, 1)
        else: e_.inputs[0].default_value = (0, 0, 0, 1)
        if bs.inputs['Alpha'].is_linked:
            gt, tr_, mx = t.nodes.new('ShaderNodeMath'), t.nodes.new('ShaderNodeBsdfTransparent'), t.nodes.new('ShaderNodeMixShader'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .5
            t.links.new(bs.inputs['Alpha'].links[0].from_socket, gt.inputs[0]); t.links.new(gt.outputs[0], mx.inputs[0]); t.links.new(tr_.outputs[0], mx.inputs[1]); t.links.new(e_.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], oo_.inputs[0])
        else: t.links.new(e_.outputs[0], oo_.inputs[0])
    for k, o in enumerate(Wm): o.pass_index = k + 1
    for o in rest: o.pass_index = 0
    st = (sc.cycles.samples, sc.cycles.use_denoising, bg.inputs[1].default_value, sc.cycles.filter_width); sc.cycles.samples, sc.cycles.use_denoising, bg.inputs[1].default_value, sc.cycles.filter_width = 1, False, 0, .01
    cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; cam.data.latitude_min, cam.data.latitude_max = radians(-32), radians(13); cam.data.clip_start = .3
    sc.render.resolution_x, sc.render.resolution_y = 4096, 512; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; fp = os.environ.get("TEMP", "C:/Windows/Temp") + "/a19_id.exr"; sc.render.filepath = fp; sc.render.film_transparent = False
    E = [(R[9][0] - 209, R[9][1] - 136), R[13]]
    for a, b in zip(R[9:17], R[10:18]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 600)); E += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    res = np.zeros((2, len(E), len(P)))
    for q in (0, 1):
        for o in rest: o.hide_render = bool(q)
        for i, (x, y) in enumerate(E):
            cam.matrix_world = Matrix.Translation(W(x, y, 185)) @ Matrix.Rotation(radians(90), 4, 'X'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(fp); im.colorspace_settings.name = 'Non-Color'; a = np.zeros(4096 * 512 * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
            res[q, i] = np.bincount(np.round(a[::4]).astype(int).clip(0, len(P)), minlength=len(P) + 1)[1:]
    for o in rest: o.hide_render = False
    os.remove(fp); [t.links.new(bs.outputs[0], oo_.inputs[0]) for t, bs, oo_ in old]; sc.cycles.samples, sc.cycles.use_denoising, bg.inputs[1].default_value, sc.cycles.filter_width = st; cam.data.type = 'PERSP'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
    seen = (res[0] >= .4 * res[1]) & (res[0] >= 40); isw = np.array([p["asset"] != N[4] for p in P])          # it nhat 40% phan nho len va 40 px (~ 200 px tren man hinh 1920)
    print('     mon khuat:', [(P[k]['asset'][8:], P[k]['group'], int(res[0, :, k].max())) for k in np.where(~seen.any(0))[0]])
    return dict(route_weapons=int((seen.any(0) & isw).sum()), route_stakes=int((seen.any(0) & ~isw).sum()), P10_all=int(seen[0].sum()), P14_all=int(seen[1].sum()), eyes=len(E))
if "count" in views:
    CAP = json.load(open(FB + "grass_clear.json", encoding="utf-8"))["capsules"]
    r0 = count_visible(); print("     nhin thay, co that de nguyen:", r0)
    if "raw" in views: shot("canh_P14_ve_thanh_co_mock_nguyen", W(*R[13], 185), W(-3200, 600, 250), 25)
    n = mask_grass(); r1 = count_visible(); print("     nhin thay, da ha", n, "/", len(gobs), "cum co theo grass_clear.json:", r1); check(40 <= r1["route_weapons"] <= 70, "40-70 vu khi nhin thay khi di doc duong (co da ha)")
    rep["visible"] = dict(grass_as_is=r0, grass_lowered=r1, lowered=n); rep["fails"] = fails; json.dump(rep, open(REP + "/check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if "map" in views:
    for o in list(bpy.data.objects):
        if o is not cam: bpy.data.objects.remove(o)
    bg.inputs[1].default_value = 0; sc.view_settings.exposure = 0; sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = 8; import bmesh
    em = lambda n, c: flat(n, c, emit=1); B = lambda x, y, z=0: Vector((x / 100, -y / 100, z))
    def disc(c, r, m, z, n=40):
        me = bpy.data.meshes.new("d"); bm = bmesh.new(); bm.faces.new([bm.verts.new((c.x + r * cos(2 * math.pi * i / n), c.y + r * sin(2 * math.pi * i / n), z)) for i in range(n)]); bm.to_mesh(me); bm.free(); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("d", me))
    def box(c, s_, m, rz=0):
        me = bpy.data.meshes.new("b"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new("b", me); o.location, o.scale, o.rotation_euler = c, s_, (0, 0, rz); sc.collection.objects.link(o)
    def text(t, loc, size, m):
        c_ = bpy.data.curves.new("t", 'FONT'); c_.body, c_.size, c_.align_x = t, size, 'CENTER'; c_.materials.append(m); o = bpy.data.objects.new("t", c_); o.location, o.rotation_euler = loc, (0, 0, radians(-90)); sc.collection.objects.link(o)
    ink, wh, zone = em("ink", (.02, .02, .02)), em("wh", (.9, .9, .9)), em("zone", (.75, .45, .40)); col = dict(zip(N, (em("a", (.02, .12, .55)), em("b", (.1, .55, .8)), em("c_", (.65, .02, .02)), em("d_", (.8, .35, .02)), em("e_", (.16, .08, .03)))))
    box((-50, 0, -5), (400, 400, 1), em("f", (.10, .20, .12))); disc(B(0, 0), 97, em("md", (.55, .52, .28)), -4, 96); box((0, 0, -1.5), (64, 72, .1), em("cs", (.12, .13, .13))); disc(B(*R[13]), 6, zone, -2)
    for a, b_ in zip(R, R[1:]):
        a, b_ = B(*a), B(*b_); d = b_ - a
        for wd, m, z in ((5, zone, -2.5), (1.2, em("rd", (.85, .75, .5)), -1)): box((a + b_) / 2 + Vector((0, 0, z)), (d.length, wd, .05), m, math.atan2(d.y, d.x))
    for p in P: disc(B(p["x"], p["y"]), .8, col[p["asset"]], 1, 20)
    for i in (9, 12, 13, 17): text(f"P{i+1}", B(R[i][0] + 260, R[i][1] - 130, 2), 2.6, ink if i != 17 else wh)
    for i, n in enumerate(N): disc(B(-1700 - i * 450, -9100), 1, col[n], 1, 20); text(f"{n[3:]} x{cnt[n]}", B(-1800 - i * 450, -7550, 2), 2.2, ink)
    box(B(-10900, 6500, 1), (.5, 20, .1), wh); text("20 m", B(-10700, 6500, 2), 2.4, wh); text("BAC ^", B(-700, -8300, 2), 2.6, ink)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 196; cam.matrix_world = Matrix.Translation((-62, 0, 100)) @ Matrix.Rotation(radians(-90), 4, 'Z'); sc.render.resolution_x, sc.render.resolution_y = 1900, 1130; sc.render.filepath = REP + "/ban_do.png"; bpy.ops.render.render(write_still=True)
if fails: sys.exit(1)
