"""A19 buoc 1: dung LOD0-2 cho 5 mau, UV atlas, mau dinh, bake AO, luu WeaponsField.blend, xuat FBX.
blender -b ... -P a19_build.py -- <thu muc tam> [--no-ao]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, sys, os, math
import numpy as np
D = DVK+"/models/moi-truong/script"; sys.path.insert(0, D); sys.dont_write_bytecode = True
import a19_shape as sh
A = sys.argv[sys.argv.index("--") + 1:]; T = A[0]
OUT = DVK+"/models/moi-truong/fbx/Weapons/"; TEX = DVK+"/models/moi-truong/textures/Weapons/T_FieldWeapons_"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system, sc.unit_settings.scale_length = 'METRIC', 1
AS, extra = sh.assets(); at, k, _ = sh.atlas(AS, extra); RES = 2048
mat = bpy.data.materials.new("FieldWeapons"); mat.use_nodes = True
# he so rut mau theo truc cho LOD1, LOD2 (chinh de ra ~35% va ~10%)
F = {"SM_FieldSword_A": (.62, .34), "SM_FieldSword_B": (.60, .33), "SM_FieldSpear_A": (.60, .30), "SM_FieldSpear_B": (.60, .30), "SM_FieldStake_A": (.60, .32)}


def build(name, lod):
    V, FC, UV, COL, part = [], [], [], [], []; rg = np.random.default_rng(5)
    f = (1, *F[name])[lod]
    for gi, g in enumerate(AS[name]):
        if lod > g.lodmax: continue
        u, v = g.samples(lod, f, f); U, W = np.meshgrid(u, v)
        P = g.fn(U, W); n0 = len(V); nu = len(u)
        V += (P / 100).reshape(-1, 3).tolist()
        x, y, w, h = at[g.rect]; a, b = g.uv(U, W) if g.uv else (U, W)
        uv = np.stack([(x + a * w) / RES, (y + b * h) / RES], -1).reshape(-1, 2)
        wind = g.wind(U, W) if g.wind else 0 * U
        wood = g.mat == "wood"
        moss = np.clip((38 - P[..., 2]) / 50, 0, 1) * (1 if wood else .45) * (.5 + sh.fbm(P, .15, 3, 2)); wet = np.clip((14 - P[..., 2]) / 14, 0, 1) * .5
        dirt = np.clip((16 - P[..., 2]) / 22, 0, 1) * .8 + (.45 * np.clip(1 - np.abs(W - .5) * 2, 0, 1) if g.tag == "broken" else 0)
        c = np.stack([np.clip(moss + wet, 0, 1), np.clip(dirt, 0, 1), np.full(U.shape, rg.random()), np.clip(wind, 0, 1)], -1).reshape(-1, 4)
        uvl = uv; COL += c.tolist(); UV += uvl.tolist()
        for j in range(len(v) - 1):
            for i in range(nu - 1):
                if lod == 0 and (j, i) in g.drop: continue
                q = [n0 + j * nu + i, n0 + j * nu + i + 1, n0 + (j + 1) * nu + i + 1, n0 + (j + 1) * nu + i]
                FC.append(q[::-1] if g.flip else q); part.append(gi)
    nm = name + ("" if lod == 0 else f"_LOD{lod}")
    me = bpy.data.meshes.new(nm); bm = bmesh.new(); vs = [bm.verts.new(p) for p in V]
    uvL = bm.loops.layers.uv.new("UV0"); cl = bm.loops.layers.float_color.new("Col"); pt = bm.faces.layers.int.new("part")
    for q, p in zip(FC, part):
        fc = bm.faces.new([vs[i] for i in q]); fc[pt] = p; fc.smooth = True
        for l, i in zip(fc.loops, q): l[uvL].uv = UV[i]; l[cl] = COL[i]
    cloth = {i for i, g in enumerate(AS[name]) if g.mat == "cloth"}
    # han dinh theo tung bo phan (khong dinh hai mat vai voi nhau)
    for p in set(part):
        bmesh.ops.remove_doubles(bm, verts=list({v for f_ in bm.faces if f_[pt] == p for v in f_.verts}), dist=2e-5)
    bl = [i for i, g in enumerate(AS[name]) if g.tag == "blade"] + [i for i, g in enumerate(AS[name]) if g.name in ("SB_low_out", "SB_low_in", "ST_out", "ST_in", "SB_up", "SB_upcap")]
    for grp in ([i for i in bl if AS[name][i].name.rstrip("FB").endswith(("blade", "head"))], [i for i in bl if AS[name][i].name.startswith(("SB_low", "ST_"))], [i for i in bl if AS[name][i].name.startswith("SB_up")]):
        bmesh.ops.remove_doubles(bm, verts=list({v for f_ in bm.faces if f_[pt] in grp for v in f_.verts}), dist=2e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE')
    bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.calc_area() < 1e-10], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update()
    for e in bm.edges:
        if len(e.link_faces) == 2 and (e.calc_face_angle(0) > math.radians(48 if lod == 0 else 62) or e.link_faces[0][pt] != e.link_faces[1][pt]): e.smooth = False
    bm.to_mesh(me); bm.free(); me.materials.append(mat); ob = bpy.data.objects.new(nm, me); me.color_attributes.active_color = me.color_attributes["Col"]; return ob


obs = {}
for i, n in enumerate(AS):
    col = bpy.data.collections.new(n); sc.collection.children.link(col); t = []
    for lod in range(3):
        o = build(n, lod); col.objects.link(o); obs[n, lod] = o; t.append(len(o.data.polygons))
    print("TRIS", n, t, [round(x / t[0], 3) for x in t[1:]])
if "--no-ao" not in A:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 48
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
        for d in pr.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
    except Exception as e: print("CPU", e)
    sc.world = bpy.data.worlds.new("w"); sc.world.light_settings.distance = .06
    img = bpy.data.images.new("ao", RES, RES, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = img; mat.node_tree.nodes.active = tx
    sc.render.bake.margin, sc.render.bake.use_clear = 0, False; buf = np.full(RES * RES * 4, -1, np.float32); img.pixels.foreach_set(buf); img.update()      # -1 = chua bake; KHONG xoa giua cac mau, neu xoa thi mau sau ghi 0 de len mau truoc
    for n in AS:
        for o in obs.values(): o.hide_render = o is not obs[n, 0]
        bpy.ops.object.select_all(action='DESELECT'); o = obs[n, 0]; o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='AO'); img.pixels.foreach_get(buf); print('AO', n, 'texel', int((buf[::4] >= 0).sum()), 'tb %.2f' % buf[::4][buf[::4] >= 0].mean())
    ao = buf.reshape(RES, RES, 4)[..., 0].copy(); ao[ao < 0] = 1
    np.save(T + "/ao.npy", ao); mat.node_tree.nodes.remove(tx); bpy.data.images.remove(img)
    for o in obs.values(): o.hide_render = False
# vat lieu xem
nt = mat.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new
o_, b = N('ShaderNodeOutputMaterial'), N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], o_.inputs[0])
if os.path.exists(TEX + "BC.png"):
    def tex(k_, cs):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + k_ + ".png", check_existing=True); t.image.colorspace_settings.name = cs; return t
    L(tex("BC", 'sRGB').outputs[0], b.inputs['Base Color']); s = N('ShaderNodeSeparateColor'); L(tex("ORM", 'Non-Color').outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    cv = N('ShaderNodeRGBCurve'); c = cv.mapping.curves[1].points; c[0].location, c[1].location = (0, 1), (1, 0); cv.mapping.update()
    nm = N('ShaderNodeNormalMap'); L(tex("N", 'Non-Color').outputs[0], cv.inputs[1]); L(cv.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
for (n, lod), o in obs.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if "part" in o.data.attributes: o.data.attributes.remove(o.data.attributes["part"])
    bpy.ops.export_scene.fbx(filepath=OUT + o.name + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                             axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, colors_type='LINEAR')
for (n, lod), o in obs.items():
    if lod: o.hide_set(True); o.hide_render = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=D + "/WeaponsField.blend", compress=True)
