"""Nhap lai moi FBX cua models/ban-tho/xuat/Island va do kich thuoc, tam giac, slot, UCX, vi tri goc."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, glob, os, json, contextlib, io, bmesh
import numpy as np
D = DVK+r"/models/ban-tho/xuat/Island"; R = []
for f in sorted(glob.glob(D+r"\*.fbx")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=f)
    bpy.context.view_layer.update(); n = os.path.basename(f)[:-4]; e = {"file": n, "kb": os.path.getsize(f)//1024, "ucx": []}
    for o in bpy.context.scene.objects:
        V = np.array([o.matrix_world @ v.co for v in o.data.vertices]); lo, hi = V.min(0).round(2).tolist(), V.max(0).round(2).tolist()
        if o.name.startswith("UCX_"):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.normal_update()
            convex = all((v.co-fc.verts[0].co).dot(fc.normal) < 2e-3*max(1, o.scale[0]) for fc in bm.faces for v in bm.verts) and all(len(x.link_faces) == 2 for x in bm.edges); bm.free(); e["ucx"].append([o.name, lo, hi, "loi" if convex else "KHONG LOI"])
        else: o.data.calc_loop_triangles(); e.update(name=o.name, tris=len(o.data.loop_triangles), min=lo, max=hi, loc=[round(x, 4) for x in o.location], uv=len(o.data.uv_layers), mats=[m.name for m in o.data.materials if m], used=sorted({p.material_index for p in o.data.polygons}))
    assert e["name"] == n; R.append(e); print(json.dumps(e))
t = [e for e in R if "Terrain" in e["file"]]; print("terrain tong tam giac", sum(e["tris"] for e in t), "bao", np.min([e["min"] for e in t], 0), np.max([e["max"] for e in t], 0))
json.dump(R, open(DVK+r"/kit/reports/MOCK/island/check_fbx.json", "w"), indent=1)
# ---- do tren chinh cac tep da xuat: cao do 18 diem tu FBX dia hinh, heightfield va placements
import csv, math, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
VV, TT, off = [], [], 0
for f in sorted(glob.glob(D+r"\SM_IslandTerrain_*.fbx")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=f)
    o = bpy.context.scene.objects[0]; VV += [o.matrix_world @ v.co for v in o.data.vertices]; TT += [[i+off for i in p.vertices] for p in o.data.polygons]; off += len(o.data.vertices)
bvh = BVHTree.FromPolygons(VV, TT); M = os.path.dirname(D); hf = json.load(open(M+r"\heightfield.json"))
def mz(x, y):
    h = bvh.ray_cast(Vector((x/100, -y/100, 60)), Vector((0, 0, -1)))[0]; return h.z*100 if h else None
def hz(x, y):
    fx, fy = (x-hf["origin_x"])/hf["step"], (y-hf["origin_y"])/hf["step"]; a, b = int(fx), int(fy); u, v = fx-a, fy-b; z, n = hf["z"], hf["nx"]; return (z[b*n+a]*(1-u)+z[b*n+a+1]*u)*(1-v)+(z[(b+1)*n+a]*(1-u)+z[(b+1)*n+a+1]*u)*v
P = [(r["id"], float(r["ue_x_cm"]), float(r["ue_y_cm"]), float(r["ground_z_cm"])) for r in csv.DictReader(open(DVK+r"/kit/reference/route.csv", encoding="utf-8-sig"))]
out = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "route": [{"id": p[0], "csv": p[3], "fbx": round(mz(p[1], p[2]), 1), "heightfield": round(hz(p[1], p[2]), 1)} for p in P]}
def dp(x, y):  # khoang cach toi duong gay khuc noi 18 diem
    b = 1e9
    for p, q in zip(P, P[1:]):
        dx, dy = q[1]-p[1], q[2]-p[2]; t = max(0, min(1, ((x-p[1])*dx+(y-p[2])*dy)/(dx*dx+dy*dy))); b = min(b, math.hypot(x-p[1]-t*dx, y-p[2]-t*dy))
    return b
I = json.load(open(M+r"\placements_island.json")); G = json.load(open(M+r"\placements_grass.json")); out["n_island"], out["n_grass"] = len(I), len(G)
for k in ("Tree", "Rock", "Root"):
    E = [e for e in I if k in e["asset"]]; gap = [e["z"]-mz(e["x"], e["y"]) for e in E]
    out[k] = {"n": len(E), "min_path_cm": round(min(dp(e["x"], e["y"]) for e in E)), "min_radius_cm": round(min(math.hypot(e["x"], e["y"]) for e in E)), "z_minus_ground_cm": [round(min(gap)), round(max(gap), 1)], "scale": [min(e["scale"] for e in E), max(e["scale"] for e in E)]}
gap = [e["z"]-mz(e["x"], e["y"]) for e in G]; out["Grass"] = {"n": len(G), "min_path_cm": round(min(dp(e["x"], e["y"]) for e in G)), "min_radius_cm": round(min(math.hypot(e["x"], e["y"]) for e in G)), "z_minus_ground_cm": [round(min(gap), 1), round(max(gap), 1)]}
out["missing_fbx"] = sorted({e["asset"] for e in I+G}-{e["file"] for e in R}); json.dump(out, open(DVK+r"/kit/reports/MOCK/island/check_files.json", "w"), indent=1); print("FILES", json.dumps(out))
