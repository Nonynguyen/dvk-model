"""Co ngan day quanh vu khi theo models/moi-truong/fbx/Weapons/grass_clear.json (track A19) va trong vong P14.
python a16_grassclear.py   : doc a16_grass_base.json (co goc) -> ghi models/moi-truong/bo-tri/placements_grass.json. Chay lai moi khi vu khi rai lai; khong can dung lai dia hinh.
Trong hinh con nhong (ban kinh r): bo co goc, phu co ngan 15-25 cm day. Vanh chuyen 0..90 cm ngoai hinh: tran chieu cao tang dan 25 -> 70 cm, chen them co ngan thua dan.
Can: a16_path.json (duong), heightfield_50cm.npz, placements_island.json (tranh goc cay, da). Can numpy."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import json, math, os
import numpy as np
ROOT = DVK; SRC = os.path.join(ROOT, "models/moi-truong/script"); EXP = os.path.join(ROOT, "models/moi-truong/bo-tri"); BASE = os.path.join(SRC, "a16_grass_base.json"); OUTF = os.path.join(EXP, "placements_grass.json"); CLR = os.path.join(ROOT, "models/moi-truong/fbx/Weapons/grass_clear.json")
HGT = {"SM_Grass_A": 32., "SM_Grass_B": 86., "SM_Grass_C": 59., "SM_Fern_A": 35., "SM_Bush_A": 58.}   # cao cua mau, cm
RING = 90.; P14 = (-7000., 2800.); R14 = 620.
def dist(P, C):
    """khoang cach (cm) tu P (n,2) toi mep hinh con nhong gan nhat; am la nam trong"""
    d = np.full(len(P), 1e9); H = np.full(len(P), 1e9)
    for c in C:
        a, b = np.array([c["ax"], c["ay"]]), np.array([c["bx"], c["by"]]); v = b-a; L = float(v@v); t = np.clip(((P-a)@v)/L, 0, 1) if L > 1e-6 else np.zeros(len(P)); q = np.hypot(*(P-a-t[:, None]*v).T)-c["r"]; H = np.where((q < 0) & (d < 0), np.minimum(H, c["max_h"]), np.where(q < d, c["max_h"], H)); d = np.minimum(d, q)
    return d, H
def main():
    rng = np.random.default_rng(1914); G = json.load(open(BASE)); C = json.load(open(CLR, encoding="utf-8"))["capsules"] if os.path.exists(CLR) else []; P = np.array([[g["x"], g["y"]] for g in G]); d, _ = dist(P, C); out = []; bo = thap = 0
    for g, q in zip(G, d):
        g = dict(g); in14 = math.hypot(g["x"]-P14[0], g["y"]-P14[1]) < R14
        if q < 0 or in14: bo += 1; continue
        if q < RING:
            cap = 25+45*(q/RING)**1.3; h = HGT[g["asset"]]*g["scale"]
            if h > cap: g["scale"] = round(max(cap/HGT[g["asset"]], .32), 3); thap += 1
        out.append(g)
    # luoi rung buoc 42 cm, chung cho moi hinh de khong chong lop
    st = 42.; cells = set()
    for c in C:
        R = c["r"]+RING
        for i in range(int((min(c["ax"], c["bx"])-R)//st), int((max(c["ax"], c["bx"])+R)//st)+1):
            for j in range(int((min(c["ay"], c["by"])-R)//st), int((max(c["ay"], c["by"])+R)//st)+1): cells.add((i, j))
    n = int(R14//st)+1; cells |= {(int(P14[0]//st)+i, int(P14[1]//st)+j) for i in range(-n, n+1) for j in range(-n, n+1)}
    Q = (np.array(sorted(cells))+.5+rng.uniform(-.46, .46, (len(cells), 2)))*st; d, H = dist(Q, C); d14 = np.hypot(Q[:, 0]-P14[0], Q[:, 1]-P14[1]); in14 = d14 < R14; PA = np.array(json.load(open(os.path.join(SRC, "a16_path.json"))))*100
    dp = np.concatenate([np.sqrt(((Q[i:i+2000, None]-PA[None])**2).sum(2).min(1)) for i in range(0, len(Q), 2000)]); near = np.exp(-np.maximum(d, 0)/45.); keep = np.where(in14 & (d > 0), .72, near); ok = (d < RING) | in14; ok &= (dp > 125+rng.uniform(0, 45, len(Q))) & (rng.random(len(Q)) < keep)
    OB = np.array([[e["x"], e["y"], {"Tree": 95., "Root": 25., "Rock": 85., "Outc": 210.}[e["asset"][3:7]]*e["scale"]] for e in json.load(open(os.path.join(EXP, "placements_island.json"))) if e["group"] != "forest_bg"]); W = np.array([[c["ax"], c["ay"]] for c in C]).reshape(-1, 2)
    Z = np.load(os.path.join(EXP, "heightfield_50cm.npz"))["z_cm"]
    def gz(x, y): u, v = (x+30000)/50, (y+30000)/50; i, j = int(u), int(v); a, b = u-i, v-j; return (Z[j, i]*(1-a)+Z[j, i+1]*a)*(1-b)+(Z[j+1, i]*(1-a)+Z[j+1, i+1]*a)*b
    them = 0
    for (x, y), q, h_ in zip(Q[ok], d[ok], H[ok]):
        if (np.hypot(OB[:, 0]-x, OB[:, 1]-y) < OB[:, 2]).any(): continue
        a = str(rng.choice(["SM_Grass_A", "SM_Grass_C", "SM_Grass_B"], p=[.50, .32, .18])); h = min(rng.uniform(15, 25)+(12*min(max(q, 0)/RING, 1)*rng.random() if q < 1e8 else 0), h_); z = min(gz(x+dx, y+dy) for dx, dy in ((0, 0), (20, 0), (-20, 0), (0, 20), (0, -20)))
        yaw = rng.normal(128, 30) if a[-1] in "BC" else rng.uniform(0, 360); out.append(dict(asset=a, x=round(float(x), 1), y=round(float(y), 1), z=round(z-1.0, 1), yaw=round(float(yaw) % 360, 1), pitch=0, roll=0, scale=round(h/HGT[a], 3), group="short", collide=False)); them += 1
    json.dump(out, open(OUTF, "w"), indent=0); rep = dict(so_hinh=len(C), bo_co_goc=bo, ha_thap_o_vanh=thap, them_co_ngan=them, tong=len(out)); print("GRASSCLEAR", rep); return rep
if __name__ == "__main__": main()
