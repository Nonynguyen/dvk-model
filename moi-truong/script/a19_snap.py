"""A19 buoc 3b: ha z cua placements_weapons.json theo LUOI dia hinh that (heightfield buoc 200 cm lech luoi toi vai cm).
blender -b --factory-startup --python-exit-code 1 -P a19_snap.py [-- <placements.json> <thu muc SM_IslandTerrain_*.fbx>]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, sys, glob
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R0 = DVK+"/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PL, DIR = (A + [R0 + "models/moi-truong/bo-tri/placements_weapons.json", R0 + "models/moi-truong/fbx/Island"][len(A):])[:2]
bpy.ops.wm.read_factory_settings(use_empty=True); vs, fs = [], []
F = [f for f in sorted(glob.glob(DIR + "/SM_IslandTerrain_*.fbx")) if "_LOD" not in f]; assert len(F) == 9, F
for f in F:
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f)
    for o in set(bpy.data.objects) - old:
        if o.type == 'MESH' and not o.name.startswith("UCX"): k = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[k + a for a in p.vertices] for p in o.data.polygons]
T = BVHTree.FromPolygons(vs, fs); P = json.load(open(PL, encoding="utf-8")); D = []
for p in P:
    h = T.ray_cast(Vector((p["x"] / 100, -p["y"] / 100, 60)), Vector((0, 0, -1)))[0]; assert h is not None, p
    d = h.z * 100 - p["ground_z"]; D.append(d); p["z"] = round(p["z"] + d, 1); p["ground_z"] = round(p["ground_z"] + d, 1); p["ground"] = "mesh"
with open(PL, "w", encoding="utf-8") as f: f.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in P) + "\n]\n")
print(f"SNAP {len(P)} mon, dich {min(D):.1f}..{max(D):.1f} cm")
