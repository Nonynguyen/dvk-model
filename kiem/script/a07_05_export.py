"""A07 buoc 5: gan texture vao vat lieu Sword, xuat FBX LOD0-2, nhap lai do dac, kiem kenh xanh normal, ghi READY.txt.
blender -b ... Sword.blend -P a07_05_export.py -- <thu muc tam>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
OUT = DVK+"/models/kiem/fbx/Sword/"; TEX = DVK+"/models/kiem/textures/Sword/T_Sword_"
REP = DVK+"/kit/reports/A07/01/"
NAMES = ["SM_KiemVong", "SM_KiemVong_LOD1", "SM_KiemVong_LOD2"]
fails, res = [], {}
def check(c, t):
    print("OK  " if c else "FAIL", t)
    if not c: fails.append(t)
# --- vat lieu xem trong Sword.blend
m = bpy.data.materials["Sword"]; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
o_, b = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfPrincipled'); L(b.outputs[0], o_.inputs[0])
def tex(k, cs):
    im = bpy.data.images.load(TEX + k + ".png", check_existing=True); im.colorspace_settings.name = cs
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; return t
L(tex("BC", 'sRGB').outputs[0], b.inputs['Base Color'])
sp = nt.nodes.new('ShaderNodeSeparateColor'); L(tex("ORM", 'Non-Color').outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic'])
cv = nt.nodes.new('ShaderNodeRGBCurve'); c = cv.mapping.curves[1].points; c[0].location, c[1].location = (0, 1), (1, 0); cv.mapping.update()   # DirectX -> OpenGL
nm = nt.nodes.new('ShaderNodeNormalMap'); L(tex("N", 'Non-Color').outputs[0], cv.inputs[1]); L(cv.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])

for c in bpy.data.collections: c.hide_viewport = False
bpy.context.view_layer.update()
# --- kiem kenh xanh: giai ma normal theo DirectX roi so voi phap tuyen that cua HIGH (ban tia doc lap voi bake)
im = bpy.data.images[TEX.split("/")[-1] + "N.png"]; W = im.size[0]; px = np.zeros(W * W * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(W, W, 4)
dg = bpy.context.evaluated_depsgraph_get(); rg = np.random.default_rng(1); tot = {}
for grp in ("arm", "blade", "grip", "boss", "pommel"):
    lo, hi = bpy.data.objects["LOW_" + grp], bpy.data.objects["HIGH_" + grp]; me = lo.data; me.calc_tangents(); uv = me.uv_layers[0].data
    ar = np.array([p.area for p in me.polygons]); e = {"DX": [], "GL": [], "flat": []}
    for pi in rg.choice(len(ar), 1500, p=ar / ar.sum()):
        p = me.polygons[pi]; w = rg.dirichlet((1, 1, 1)); ls = list(p.loop_indices)
        co = sum((me.vertices[me.loops[l].vertex_index].co * k for l, k in zip(ls, w)), Vector()); u = sum((uv[l].uv * k for l, k in zip(ls, w)), Vector((0, 0)))
        n = sum((me.loops[l].normal * k for l, k in zip(ls, w)), Vector()); t = sum((me.loops[l].tangent * k for l, k in zip(ls, w)), Vector()); sg = me.loops[ls[0]].bitangent_sign
        ok, _, hn, _ = hi.ray_cast(co + n.normalized() * .0028, -n.normalized(), distance=.0075)
        if not ok: continue
        q = px[min(W - 1, int(u.y * W)), min(W - 1, int(u.x * W)), :3] * 2 - 1; bt = n.cross(t) * sg
        for key, g in (("DX", -q[1]), ("GL", q[1])): e[key].append(math.degrees((t * float(q[0]) + bt * float(g) + n * float(q[2])).angle(hn, 0)))
        e["flat"].append(math.degrees(n.angle(hn, 0)))
    tot[grp] = {k: round(float(np.mean(v)), 2) for k, v in e.items()}
    check(tot[grp]["DX"] < tot[grp]["GL"] and tot[grp]["DX"] < tot[grp]["flat"], f"normal {grp}: lech TB so voi HIGH (do) {tot[grp]}")
res["normal_check_deg"] = tot

for n in NAMES:
    o = bpy.data.objects[n]; o.hide_render = False; o.hide_set(False)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if "island" in o.data.attributes: o.data.attributes.remove(o.data.attributes["island"])
    bpy.ops.export_scene.fbx(filepath=OUT + n + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                             axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False)
bpy.context.preferences.filepaths.save_version = 0
for c in bpy.data.collections: c.hide_viewport = c.name != "SWORD_LOW"
for n in NAMES[1:]: bpy.data.objects[n].hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
for n in NAMES:
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=OUT + n + ".fbx"); new = [o for o in bpy.data.objects if o not in old]
    o = new[0]; me = o.data; V = np.array([o.matrix_world @ v.co for v in me.vertices]) * 100; lo, hi = V.min(0), V.max(0)
    uv = np.array([l.uv for l in me.uv_layers[0].data]); r = np.hypot(*V[np.abs(V[:, 2]) < 3][:, :2].T).max() if (np.abs(V[:, 2]) < 3).any() else 0
    tri = sum(len(p.vertices) - 2 for p in me.polygons)
    res[n] = dict(tris=tri, min=lo.round(2).tolist(), max=hi.round(2).tolist(), slots=[x.name.split(".")[0] for x in me.materials], uv_layers=len(me.uv_layers), uv_min=uv.min(0).round(4).tolist(), uv_max=uv.max(0).round(4).tolist(), grip_d=round(2 * r, 2))
    print(n, res[n])
    check(len(new) == 1 and o.matrix_world.translation.length < 1e-6, f"{n}: 1 mesh, goc (0,0,0)")
    check(abs(lo[2] + 28.6) < .15 and abs(hi[2] - 127.4) < .15, f"{n}: z {lo[2]:.2f} .. {hi[2]:.2f}")
    check(res[n]["slots"] == ["Sword"] and len(me.uv_layers) == 1 and uv.min() >= 0 and uv.max() <= 1, f"{n}: 1 slot Sword, 1 UV trong 0-1")
check(res[NAMES[0]]["tris"] <= 8200, f"LOD0 {res[NAMES[0]]['tris']} tam giac")
check(abs(res[NAMES[0]]["grip_d"] - 3.6) < .1, f"duong kinh vong bao can {res[NAMES[0]]['grip_d']} cm (v2: 3.57)")
res["fails"] = fails; json.dump(res, open(REP + "check.json", "w"), indent=1, default=float)
a = res[NAMES[0]]
open(OUT + "READY.txt", "w", encoding="utf-8").write(f"""SM_KiemVong - ban hoan thien A07 (do sau khi nhap lai FBX vao canh trong; cm; truc cuc bo Blender)
Goc (0,0,0) = diem nam, mui +Z, canh chem +-X. Giong v2: gan Sword_R transform 0.
z_min = {a['min'][2]}  z_max = {a['max'][2]}  be ngang chan tay = {a['max'][0]-a['min'][0]:.1f}  day lon nhat (Y) = {a['max'][1]-a['min'][1]:.2f}
goc luoi z = +14.4 ; duong kinh vong bao can quanh diem nam = {a['grip_d']} (v2: 3.57)
Tam giac: LOD0 {a['tris']} / LOD1 {res[NAMES[1]]['tris']} / LOD2 {res[NAMES[2]]['tris']}  (3 file FBX rieng, cung UV0, cung texture)
Slot vat lieu: Sword (1 slot)
Texture 2048: models/kiem/textures/Sword/T_Sword_BC (sRGB), T_Sword_N (DirectX, khong can Flip Green), T_Sword_ORM (tat sRGB; R=AO, G=Roughness, B=Metallic)
UE: import normals (Import Normals), MikkTSpace; khong can Two Sided.
Da kiem trong Blender 5.2. CHUA thu trong UE.
""")
print("FAILS", fails)
if fails: sys.exit(1)
