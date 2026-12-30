"""Buoc retopo + UV. Chay trong Blender (MCP hoac nen), scene hien hanh phai la GIAO."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, json, math, importlib, os
import numpy as np
R = DVK+"/"; sys.path.insert(0, R + "models/giao/script")
import giao_shape, giao_low; importlib.reload(giao_shape); importlib.reload(giao_low); L = giao_low
def main():
    assert bpy.context.scene.name == 'GIAO'; g0 = L.grids(0); C = L.collection("GIAO_LOW"); tmp = L.low_mesh("tmp", g0, C); vl = bpy.context.view_layer; vl.update()
    for o in vl.objects:
        if o: o.select_set(False)
    vl.objects.active = tmp; tmp.select_set(True); me = tmp.data; nl = len(me.loops); isl = np.array([q.value for q in me.attributes["island"].data]); u0 = np.zeros(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u0)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    try: bpy.ops.uv.select_all(action='SELECT')
    except Exception: pass
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=12 / 4096, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT'); me = tmp.data; u1 = np.zeros(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u1); u0, u1 = u0.reshape(-1, 2).astype(float), u1.reshape(-1, 2).astype(float); li = np.repeat(isl, 3); xf, err = {}, 0
    names = list(dict.fromkeys(g.isl for g in g0))
    for i, n in enumerate(names):
        a, b = u0[li == i] - L.OFF * i, u1[li == i]; Q = np.c_[a, np.ones(len(a))]; M, *_ = np.linalg.lstsq(Q, b, rcond=None); err = max(err, np.abs(Q @ M - b).max()); xf[n] = (M[:2].tolist(), M[2].tolist())
    bpy.data.objects.remove(tmp); K = R + "models/giao/script/uv_khoa.json"
    if os.path.exists(K): xf = json.load(open(K))
    else: json.dump(xf, open(K, "w"))
    d = {}
    for g in g0: d.setdefault(g.group, []).append(4096 * g.dens * math.sqrt(abs(np.linalg.det(np.array(xf[g.isl][0])))))
    print("sai so dong goi", err, "px/cm", {k: round(float(np.mean(v)), 1) for k, v in d.items()}, "dao", len(names))
    for lod, n in enumerate(("SM_GiaoVong", "SM_GiaoVong_LOD1", "SM_GiaoVong_LOD2")):
        o = L.low_mesh(n, g0 if lod == 0 else L.grids(lod), C, xf); print(n, len(o.data.polygons), "tam giac", [round(v * 100, 1) for v in o.dimensions]); o.hide_set(lod > 0)
    P = L.collection("GIAO_PARTS")
    for c in "ABCDEFG": L.low_mesh("LOW_" + c, [g for g in g0 if giao_shape.CUM[g.group] == c], P, xf)
    q = L.low_mesh("GIAO_quad", g0, L.collection("GIAO_QUAD"), xf, tri=False, mat="Khoi_Giao"); n = np.array([len(p.vertices) for p in q.data.polygons]); print("quad", (n == 4).sum(), "tri", (n == 3).sum(), "ngon", (n > 4).sum(), "ti le", round((n == 4).mean() * 100, 1)); q.hide_set(True)
    me = bpy.data.objects["SM_GiaoVong"].data; uv = np.array([q.uv[:] for q in me.uv_layers[0].data]).reshape(-1, 3, 2); ar = .5 * ((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
    isl = np.array([q.value for q in me.attributes["island"].data]); print("uv lat", int((ar < -1e-10).sum()), "uv dt 0", int((abs(ar) <= 1e-10).sum()), "phu", round(float(abs(ar).sum()) * 100, 1), uv.min().round(4), uv.max().round(4), "lat o", sorted({names[i] for i in isl[ar < -1e-10]}))
    np.savez(R + "models/giao/tmp/uvtri.npz", uv=uv, isl=isl, names=names); vl.layer_collection.children["GIAO_PARTS"].hide_viewport = True
    bpy.data.libraries.write(R + "models/giao/blender/Giao_Low.blend", {bpy.context.scene}, fake_user=True)
main()
