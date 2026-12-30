"""Buoc 2: LOW LOD0-2 + dong goi UV. Chay trong Blender (MCP hoac nen): exec tep nay."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, json, math, importlib
import numpy as np
R = DVK+"/"; sys.path.insert(0, R + "models/riu/script")
import riu_shape, riu_low; importlib.reload(riu_shape); importlib.reload(riu_low); L = riu_low
def main():
    g0 = L.low_grids(0); C = L.collection("RIU_LOW"); tmp = L.low_mesh("tmp", g0, C)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        if o: o.select_set(False)
    bpy.context.view_layer.objects.active = tmp; tmp.select_set(True); me = tmp.data
    isl = np.zeros(len(me.polygons), np.int32); me.attributes["island"].data.foreach_get("value", isl); nl = len(me.loops); u0 = np.zeros(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u0)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    try: bpy.ops.uv.select_all(action='SELECT')
    except Exception: pass
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=14 / 4096, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT'); me = tmp.data; u1 = np.zeros(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u1)
    u0, u1 = u0.reshape(-1, 2).astype(float), u1.reshape(-1, 2).astype(float); li = np.repeat(isl, 3); xf, err = {}, 0
    for i, g in enumerate(g0):
        a, b = u0[li == i] - L.OFF * i, u1[li == i]; A = np.c_[a, np.ones(len(a))]; M, *_ = np.linalg.lstsq(A, b, rcond=None); err = max(err, np.abs(A @ M - b).max()); xf[g.name] = (M[:2].tolist(), M[2].tolist())
    import os
    if os.path.exists(R + "models/riu/script/uv_khoa.json"): xf = json.load(open(R + "models/riu/script/uv_khoa.json"))      # bo cuc da bake: giu nguyen, xoa tep nay neu muon dong goi lai
    else: json.dump(xf, open(R + "models/riu/script/uv_khoa.json", "w"))
    d = {}
    for g in g0: d.setdefault(g.group, []).append(4096 * g.dens * math.sqrt(abs(np.linalg.det(np.array(xf[g.name][0])))))
    print("sai so dong dang", err, "px/cm", {k: round(float(np.mean(v)), 1) for k, v in d.items()}, "dao", len(g0)); json.dump(xf, open(R + "models/riu/tmp/uv_xf.json", "w")); bpy.data.objects.remove(tmp)
    for lod, n in enumerate(("SM_RiuVong", "SM_RiuVong_LOD1", "SM_RiuVong_LOD2")):
        o = L.low_mesh(n, g0 if lod == 0 else L.low_grids(lod), C, xf); u = np.array([q.uv[:] for q in o.data.uv_layers[0].data]); print(n, len(o.data.polygons), "tam giac; uv", u.min().round(4), u.max().round(4)); o.location.x = 0; o.hide_set(lod > 0)
    P = L.collection("RIU_PARTS")
    for grp in dict.fromkeys(g.group for g in g0): L.low_mesh("LOW_" + grp, [g for g in g0 if g.group == grp], P, xf)
    Q = L.collection("RIU_QUAD"); L.low_mesh("RIU_quad", g0, Q, xf, tri=False, mat="Khoi")
    np.savez(R + "models/riu/tmp/uvtri.npz", uv=np.array([q.uv[:] for q in bpy.data.objects["SM_RiuVong"].data.uv_layers[0].data]).reshape(-1, 3, 2), isl=np.array([q.value for q in bpy.data.objects["SM_RiuVong"].data.attributes["island"].data]), names=[g.name for g in g0], groups=[g.group for g in g0])
    bpy.data.collections["RIU_PARTS"].hide_viewport = True
    bpy.ops.wm.save_as_mainfile(filepath=R + "models/riu/blender/Riu_Low.blend", copy=True)
main()
