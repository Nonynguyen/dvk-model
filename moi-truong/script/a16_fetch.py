"""Tai texture CC0 (Poly Haven, ambientCG) ve models/moi-truong/nguon/Island/download/<ten>/ va ghi sources.csv. Chay: venv python a16_fetch.py"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import os, json, csv, subprocess, zipfile, datetime, concurrent.futures as cf
ROOT = DVK; D = os.path.join(ROOT, "models/moi-truong/nguon/Island/download")
PH = "jolcham_oak_bark_01 bark_willow_02 forest_leaves_03 forest_leaves_02 dry_decay_leaves leaves_forest_ground sparse_grass forrest_ground_01 withered_grass brown_mud_03 brown_mud_02 brown_mud_leaves_01 coast_sand_rocks_02 coast_sand_04 lichen_rock mossy_rock seaside_rock marble_cliff_05 rocks_ground_02 grass_path_3".split()
AC = "LeafSet012 LeafSet016 LeafSet030 Foliage001 Foliage002 Foliage003 Foliage004 Bark012 Moss001 Moss002 Moss003 Moss004 Ground037".split()
def curl(u, f=None):
    a = ["curl", "-s", "-L", "--fail", "-m", "300", "-A", "curl", u]
    if f: return subprocess.run(a+["-o", f]).returncode
    return subprocess.run(a, capture_output=True).stdout
def ph(n):
    d = os.path.join(D, n); os.makedirs(d, exist_ok=True); j = json.loads(curl("https://api.polyhaven.com/files/"+n)); out = []
    for k in ("Diffuse", "nor_dx", "Rough", "AO", "Displacement"):
        if k not in j: out.append("thieu "+k); continue
        r = j[k]["2k"]; e = r.get("png") if k in ("nor_dx", "Displacement") and "png" in r else r.get("jpg") or r.get("png"); f = os.path.join(d, k+os.path.splitext(e["url"])[1])
        if not os.path.exists(f) and curl(e["url"], f): out.append("loi "+k)
    return n, "https://polyhaven.com/a/"+n, out
def ac(n):
    d = os.path.join(D, n); os.makedirs(d, exist_ok=True); z = os.path.join(d, n+".zip"); u = "https://ambientcg.com/get?file=%s_2K-%s.zip" % (n, "PNG" if n[:4] in ("Leaf", "Foli") else "JPG"); out = []
    if not os.path.exists(z) and curl(u, z): return n, u, ["loi tai"]
    with zipfile.ZipFile(z) as Z:
        for m in Z.namelist():
            b = os.path.basename(m)
            if b.lower().endswith((".png", ".jpg")) and not os.path.exists(os.path.join(d, b)): open(os.path.join(d, b), "wb").write(Z.read(m))
    return n, "https://ambientcg.com/view?id="+n, out
with cf.ThreadPoolExecutor(6) as ex: R = list(ex.map(lambda t: t[0](t[1]), [(ph, n) for n in PH]+[(ac, n) for n in AC]))
for r in R: print(r)
json.dump(R, open(os.path.join(D, "_log.json"), "w"))
