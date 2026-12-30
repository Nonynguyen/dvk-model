"""Kiem so tren FBX nhap lai: tam giac, kich thuoc, UV, huong mat, lo ho, vat lieu."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, json
import numpy as np
R = DVK+"/"; out = {}
for n in ("SM_GiaoVong", "SM_GiaoVong_LOD1", "SM_GiaoVong_LOD2"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=R + "models/giao/fbx/" + n + ".fbx"); o = [q for q in bpy.data.objects if q.type == 'MESH']; assert len(o) == 1; o = o[0]; me = o.data
    V = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]) * 100; uv = np.array([q.uv[:] for q in me.uv_layers[0].data]).reshape(-1, 3, 2); ar = .5 * ((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
    bm = bmesh.new(); bm.from_mesh(me); a3 = np.array([f.calc_area() for f in bm.faces]) * 1e4 * o.matrix_world.to_scale()[0] ** 2
    out[n] = dict(tam_giac=len(me.polygons), dinh=len(me.vertices), min=V.min(0).round(2).tolist(), max=V.max(0).round(2).tolist(), vat_lieu=[m.name for m in me.materials], uv_layer=len(me.uv_layers), uv=[round(float(uv.min()), 4), round(float(uv.max()), 4)], uv_lat=int((ar < -1e-10).sum()), uv_dt0=int((abs(ar) <= 1e-10).sum()), phu=round(float(abs(ar).sum()) * 100, 1), mat_dt0=int((a3 < 1e-6).sum()), canh_hon_2_mat=sum(len(e.link_faces) > 2 for e in bm.edges), dinh_le=sum(not v.link_faces for v in bm.verts), scale=[round(s, 4) for s in o.scale])
    if n == "SM_GiaoVong": d = 4096 * np.sqrt(np.abs(ar) / np.maximum(a3, 1e-9)); out[n]['px_cm_5_50_95'] = np.percentile(d[a3 > .02], [5, 50, 95]).round(1).tolist()
json.dump(out, open(R + "models/giao/tmp/kiem.json", "w"), indent=1); [print(k, v) for k, v in out.items()]
