"""Ghi sources.csv cho A16 va A18 tu danh sach nguon thuc dung trong a16_tex.py va a18_atlas.py."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import csv, os
R = DVK+r"/kit/reports"
U = {"A16": dict(coast_sand_rocks_02="T_Mud", grass_path_3="T_Mud", forest_leaves_03="T_GroundForest", dry_decay_leaves="T_GroundForest", forrest_ground_01="T_GroundGrass", sparse_grass="T_GroundGrass", coast_sand_04="T_GroundShore", rocks_ground_02="T_GroundShore", mossy_rock="T_Rock", marble_cliff_05="T_Rock", Moss002="T_Moss", Moss003="T_Moss"),
     "A18": dict(bark_willow_02="T_Bark", jolcham_oak_bark_01="T_Bark", LeafSet012="T_Leaves, T_Grass", LeafSet016="T_Leaves, T_Grass", Foliage002="T_Grass")}
for k, d in U.items():
    with open(os.path.join(R, k, "01", "sources.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["ten", "url", "giay_phep", "ngay_tai", "dung_cho"])
        for n, t in d.items(): ph = n[0].islower(); w.writerow([n, ("https://polyhaven.com/a/" if ph else "https://ambientcg.com/view?id=")+n, "CC0 1.0", "2026-12-23", t])
