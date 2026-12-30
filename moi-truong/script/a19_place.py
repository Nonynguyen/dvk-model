"""A19 buoc 3: rai vu khi va coc go. Chay lai duoc voi heightfield moi:
python a19_place.py [--height <heightfield.json>] [--obstacles <placements_island.json>] [--grass <placements_grass.json>] [--out <placements_weapons.json>] [--seed 1914]
Mac dinh: models/moi-truong/bo-tri/heightfield.json neu co, khong thi ban Mock. z = cao do mat dat - do ha them (da cong san), don vi cm, truc UE."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import json, math, os, random, sys, csv
from math import sin, cos, radians, hypot, degrees, atan2, asin
R0 = DVK+"/"
opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
pick = lambda *p: next((q for q in p if os.path.exists(q)), p[-1])
HF = opt("--height", pick(R0 + "models/moi-truong/bo-tri/heightfield.json", R0 + "models/ban-tho/xuat/heightfield.json"))
OB = opt("--obstacles", pick(R0 + "models/moi-truong/bo-tri/placements_island.json", R0 + "models/ban-tho/xuat/placements_island.json"))
OUT, SEED = opt("--out", R0 + "models/moi-truong/bo-tri/placements_weapons.json"), int(opt("--seed", 1914))
GR = opt("--grass", pick(R0 + "models/moi-truong/script/a16_grass_base.json", R0 + "models/moi-truong/bo-tri/placements_grass.json", R0 + "models/ban-tho/xuat/placements_grass.json"))      # co GOC, chua ha theo vu khi
H = json.load(open(HF, encoding="utf-8"))
GH = {"SM_Grass_A": 32, "SM_Grass_B": 86, "SM_Grass_C": 59, "SM_Fern_A": 35, "SM_Bush_A": 58}          # chieu cao cum co do tu models/moi-truong/fbx/Island (cm); ten la khong co thi coi nhu 60
CLEAR = 110                                                          # ban kinh nen bo/thu thap co cao quanh moi mon (cm)
_g = json.load(open(GR, encoding="utf-8")) if os.path.exists(GR) else []; _g = _g if isinstance(_g, list) else _g.get("instances", [])
CELL = {}
for _p in _g:
    CELL.setdefault((int(_p["x"] // 200), int(_p["y"] // 200)), []).append((_p["x"], _p["y"], GH.get(_p["asset"], 60) * _p.get("scale", 1)))


def grass(x, y):
    """do che cua co quanh diem (x, y): cang cao cang gan cang lon"""
    a, b = int(x // 200), int(y // 200)
    return sum(h * math.exp(-((x - u) ** 2 + (y - v) ** 2) / 110 ** 2) for i in (a - 1, a, a + 1) for j in (b - 1, b, b + 1) for u, v, h in CELL.get((i, j), ()))


H50 = opt("--height50", R0 + "models/moi-truong/bo-tri/heightfield_50cm.npz")               # ban min 0,5 m (z_cm[iy, ix]); khong co thi dung heightfield.json
if os.path.exists(H50):
    import numpy as np
    _q = np.load(H50); _z, _s, _o0 = _q["z_cm"], float(_q["step_cm"][0]), [float(v) for v in _q["origin_cm"]]
    H = dict(origin_x=_o0[0], origin_y=_o0[1], step=_s, nx=_z.shape[1], z=_z.ravel().tolist()); HF = H50


def ground(x, y):
    u, v = (x - H["origin_x"]) / H["step"], (y - H["origin_y"]) / H["step"]; i, j = int(u), int(v); a, b = u - i, v - j
    z = lambda i, j: H["z"][j * H["nx"] + i]
    return (z(i, j) * (1 - a) + z(i + 1, j) * a) * (1 - b) + (z(i, j + 1) * (1 - a) + z(i + 1, j + 1) * a) * b


def hidden(x, y, top):
    """so cum co cao cat ngang tia nhin (mat 185 cm tren duong) toi giua phan nho len cua mon"""
    e = P14 if hypot(x - P14[0], y - P14[1]) < 2400 else CAM if hypot(x - P10[0], y - P10[1]) < 2000 else min(((a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for a, b in zip(ROUTE[9:], ROUTE[10:]) for t in range(8)), key=lambda q: hypot(q[0] - x, q[1] - y))
    L = hypot(x - e[0], y - e[1]); n = max(2, int(L / 60)); s = 0
    for k in range(1, n):
        t = k / n; u, v = e[0] + (x - e[0]) * t, e[1] + (y - e[1]) * t; line = 185 + (top * .55 - 185) * t
        if L * (1 - t) < CLEAR: break                       # sat vat: co cao se duoc tia
        s += sum(max(0, h - line) * math.exp(-((u - a) ** 2 + (v - b) ** 2) / 70 ** 2) for a, b, h in CELL.get((int(u // 200), int(v // 200)), ()))
    return s


ROUTE = [(float(r["ue_x_cm"]), float(r["ue_y_cm"])) for r in csv.DictReader(open(R0 + "kit/reference/route.csv", encoding="utf-8-sig"))]
P10, P14 = ROUTE[9], ROUTE[13]
PATH = [(p[0], p[1]) for p in json.load(open(R0 + "models/moi-truong/script/a19_path.json"))][::5]          # tim duong mon that (duong cong cua track Dao)
AZ = radians(38); CAM = (P10[0] - 350 * cos(AZ), P10[1] - 350 * sin(AZ))                  # camera P10 cua track Dao: lui 3,5 m, cao 2 m, nhin phuong vi 38 do
_o = json.load(open(OB, encoding="utf-8")); _o = _o if isinstance(_o, list) else _o.get("instances", [])
RAD = {"Tree": 300, "Rock_A": 135, "Rock_B": 210, "Rock_C": 85, "Rock": 130, "Outcrop": 400, "Root": 150, "Oak": 150}        # ban kinh tranh (cm) theo hop bao FBX
OBST = [(o["x"], o["y"], next(r for k, r in RAD.items() if k in o["asset"]) * o.get("scale", 1)) for o in _o if any(k in o["asset"] for k in RAD)]
CA = opt("--castle", pick(R0 + "models/moi-truong/bo-tri/placements_castle.json", R0 + "models/ban-tho/xuat/placements_castle.json")); _c = json.load(open(CA, encoding="utf-8")); _c = _c if isinstance(_c, list) else _c.get("instances", [])
OBST += [(o["x"], o["y"], {"SM_Boulder": 130, "SM_Rock": 350, "SM_Rubble": 400, "SM_RubbleB": 410, "SM_RubbleMound": 780}[o["asset"]] * o.get("scale", 1)) for o in _c if o["asset"] in ("SM_Boulder", "SM_Rock", "SM_Rubble", "SM_RubbleB", "SM_RubbleMound")]
A, B, SA, SB, ST = "SM_FieldSword_A", "SM_FieldSword_B", "SM_FieldSpear_A", "SM_FieldSpear_B", "SM_FieldStake_A"
BURY = {A: 22, B: 16, SA: 20, SB: 20, ST: 35}        # phan luoi nam duoi goc z = 0 cua mesh (cm)
WIND = 90                                             # yaw de vai bay ve +Y (dong), giong anh concept nhin ve thanh


def seg(p, a, b):
    d = (b[0] - a[0], b[1] - a[1]); t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (d[0]**2 + d[1]**2)))
    return hypot(p[0] - a[0] - t * d[0], p[1] - a[1] - t * d[1])
path_d = lambda x, y: min(seg((x, y), a, b) for a, b in zip(PATH, PATH[1:]))
route_d = lambda x, y: min(min(seg((x, y), a, b) for a, b in zip(ROUTE, ROUTE[1:])), min(seg((x, y), a, b) for a, b in zip(PATH, PATH[1:])))


GATE = [(-3300, y) for y in (-1050, 1050)]                                         # rong hon SM_Gate moi ben mot chut
def che_cong(x, y, top):
    """mon nay co the chan tia nhin tu P10 (camera hoac mat) toi cong khong"""
    for ex, ey, ez in ((*CAM, ground(*P10) + 200), (*P10, ground(*P10) + 165)):
        a0, a1 = sorted(atan2(gy - ey, gx - ex) for gx, gy in GATE); d = hypot(x - ex, y - ey); m = atan2(110, d)
        if d < 7300 and a0 - m < atan2(y - ey, x - ex) < a1 + m and (ground(x, y) + top - ez) / d > (1200 - ez) / 6900 - .002: return True
    return False


def ok(x, y, asset, near):
    """near = tien canh P10: cach tim duong 170 cm (diem luoi >= 150); con lai 290 cm. Vai co bay ve +Y 115 cm nen xet ca duoi co."""
    pts = [(x, y), (x, y + 60), (x, y + 115)] if asset == SA else [(x, y)]
    return (hypot(x, y) < 9550 and not (abs(x) < 3800 and abs(y) < 4200) and all(hypot(x - a, y - b) > r for a, b, r in OBST) and all(hypot(u - P14[0], v - P14[1]) > 660 for u, v in pts)
            and (path_d(x, y) > (166 if x < -8000 else 222) if near else route_d(x, y) > 310) and all((path_d(u, v) > 215) if near else route_d(u, v) > 280 for u, v in pts[1:]) and not che_cong(x, y, TOPZ[asset]))


TOPZ = {A: 85, B: 70, SA: 208, SB: 135, ST: 125}
def V10(deg, w):
    """cho dung theo khung hinh camera P10: lech deg do sang phai truc nhin, sau w met"""
    d = w * 100 / cos(radians(deg)); return CAM[0] + d * cos(AZ + radians(deg)), CAM[1] + d * sin(AZ + radians(deg))
CL = [
    # tien canh: mon lon sat hai mep khung, giua khung de trong cho cong va duong mon
    ("tien_canh_P10", None, None, [(V10(-24.5, 6.1), A, 0), (V10(-33.5, 4.5), SA, 0), (V10(-31, 7.4), ST, 0), (V10(-15, 7.6), A, 0), (V10(-21.5, 9.0), B, 0), (V10(-13.5, 12), SA, 0),
                                   (V10(35, 5.1), A, 0), (V10(31.5, 11.5), SA, 0), (V10(25, 11.2), A, 0), (V10(21, 13.5), SB, 0), (V10(17, 12.5), B, 0), (V10(28.5, 13.5), ST, 0)]),
    ("ria_P14", None, None, [((-6390, 2400), A, 30), ((-6180, 2130), SA, 40), ((-6560, 2060), ST, 40), ((-6250, 1330), B, 60), ((-5820, 1560), A, 60), ((-6680, 1480), A, 60),
                             ((-7760, 3330), A, 40), ((-7960, 3640), ST, 60), ((-8060, 3180), SA, 60), ((-7430, 3780), B, 60), ((-7080, 3620), A, 40), ((-7650, 4060), SB, 60), ((-6500, 3700), SA, 80)]),
    ("dan_cong", None, None, [((-6250, 1950), SA, 90), ((-5450, 1950), A, 90), ((-5200, 1500), B, 90), ((-4950, 1150), A, 90), ((-4900, 700), SB, 90), ((-4700, 250), A, 90), ((-4350, -1750), SA, 130), ((-4250, 2450), A, 60)]),
]
# cum ven duong P11-P15: (met tinh tu P11 doc tim duong, ben: 1 = phai huong di, -1 = trai), tam cach tim duong 4,3 m
_i = min(range(len(PATH)), key=lambda i: hypot(PATH[i][0] - ROUTE[10][0], PATH[i][1] - ROUTE[10][1]))
def ven(m, ben, xa=430):
    i, d = _i, 0
    while d > m * 100: i -= 1; d -= hypot(PATH[i + 1][0] - PATH[i][0], PATH[i + 1][1] - PATH[i][1])          # m am: phia P10
    while d < m * 100: d += hypot(PATH[i + 1][0] - PATH[i][0], PATH[i + 1][1] - PATH[i][1]); i += 1
    t = atan2(PATH[i + 1][1] - PATH[i - 1][1], PATH[i + 1][0] - PATH[i - 1][0]); return PATH[i], (PATH[i][0] - ben * xa * sin(t), PATH[i][1] + ben * xa * cos(t)), degrees(t)
VEN, NHIN = {}, {}
BO = [[SA, A, A, B, SB, A, "A do"], [A, SA, B, A, SA, "B do"], [SA, A, SB, A, B, A, "A do"], [A, A, SA, B, SB, "A do"]]
_c = [0]                                                     # do dai doc tim duong tinh tu P11 (cm)
for i in range(_i, len(PATH) - 1): _c.append(_c[-1] + hypot(PATH[i + 1][0] - PATH[i][0], PATH[i + 1][1] - PATH[i][1]))
S14 = _c[min(range(len(_c)), key=lambda k: hypot(PATH[_i + k][0] - P14[0], PATH[_i + k][1] - P14[1]))] / 100
S12, S13 = (_c[min(range(len(_c)), key=lambda k: hypot(PATH[_i + k][0] - ROUTE[n][0], PATH[_i + k][1] - ROUTE[n][1]))] / 100 for n in (11, 12))
# (met, ben): moi diem P11-P15 co mot cum gan va mot cum tiep theo, hai ben duong, ca chieu di lan chieu ve
_m = [(-6.5, 1), (5, 1), (8.5, -1), (S12 - 6, 1), (S12 + 6, -1), (S12 + 9, 1), (S13 - 14, -1), (S13 - 9, 1), (S13 - 5.5, -1), (S13 + 6, -1), (S13 + 9, 1), (S14 - 11, 1), (S14 - 9.5, -1), (S14 + 9.2, 1), (S14 + 11.5, -1), (S14 + 21, 1), (S14 + 27, -1)]
print("tuyen", round(S12, 1), round(S13, 1), round(S14, 1))
for k, (m, ben) in enumerate(_m):
    g, c, t = ven(m, ben, 375); VEN["ven_%03d" % round(m * 1)] = (g, c); CL.append(("ven_%03d" % round(m), c, (100, 48, t), BO[k % 4][:7 if k % 2 else 6] if k % 4 != 1 else BO[1]))
    NHIN["ven_%03d" % round(m)] = [ven(m - 7, 1)[0], ven(m + 7, 1)[0]]
rnd = random.Random(SEED); out = []
for name, c, s, items in CL:
    for it in items:
        best, hit = None, 0
        for tr in range(12000):
            if c is None:
                (bx, by), asset, j = it; j = j + tr * .12       # noi dan ban kinh neu vuong vat can
                x, y = bx + rnd.uniform(-j, j), by + rnd.uniform(-j, j)
            else:
                asset, g = {'A do': A, 'B do': B}.get(it, it), radians(s[2]); no = 1 + tr / 1500; u, v = rnd.gauss(0, s[0] * no), rnd.gauss(0, s[1] * no); x, y = c[0] + u * cos(g) - v * sin(g), c[1] + u * sin(g) + v * cos(g)
            gap = 75 if name.startswith('tien') else 58 if name.startswith('ven') else 170 if asset in (SA, SB) else 140 if asset == ST else 95
            if ok(x, y, asset, name.startswith('tien')) and all(hypot(x - o["x"], y - o["y"]) > gap for o in out):
                q = (hidden(x, y, TOPZ[asset]) + .15 * grass(x, y), x, y); best = min(best, q) if best else q; hit += 1
                if hit >= (6 if name.startswith('tien') else 24): break      # nhieu cho hop le, lay cho it bi co che nhat
        if best is None: raise RuntimeError("khong dat duoc " + name + " " + asset)
        gs, x, y = best
        th = radians(rnd.uniform(5, 13) if asset in (SA, ST) else rnd.uniform(6, 24.5)); ph = rnd.uniform(0, 2 * math.pi); yaw = rnd.uniform(-180, 180)
        if asset == SA: yaw = WIND + (rnd.uniform(4, 18) if name.startswith('tien') else -rnd.uniform(4, 18) if name == 'ria_P14' else rnd.uniform(-16, 16))      # lech nhe quanh huong gio de tu P10, P14 thay vai bay ngang                             # moi dai vai cung chieu gio
        if asset == SB:                                                               # nua gap nam phia +X cuc bo: nghieng ve phia do hoac ngang cho hop trong luc
            yaw = degrees(ph) + rnd.uniform(-35, 35); th = radians(rnd.uniform(5, 13))
        if name.startswith("tien_canh") and asset in (A, B): 
            yaw = degrees(AZ) + 90 + rnd.uniform(-22, 22); phai = (x - CAM[0]) * -sin(AZ) + (y - CAM[1]) * cos(AZ) > 0          # ban kiem quay mat ve camera, dinh nga ra mep khung nhu concept
            ph = AZ + (math.pi / 2 if phai else -math.pi / 2) + rnd.uniform(-.4, .4); th = radians(rnd.uniform(8, 16))
        do = c is not None and it.endswith(' do')
        if do:                                                                        # mon do nam: ban luoi ap dat, than theo doc dat, chuoi huong ra duong
            e = VEN[name][0]; ph = next(q for q in (atan2(e[1] - y, e[0] - x) + rnd.choice((-1, 1)) * rnd.uniform(.6, 2.4) for _ in range(999)) if all(route_d(x + v * cos(q), y + v * sin(q)) > 285 for v in (60, 110))); yaw = degrees(ph) + rnd.choice((-90, 90)) + rnd.uniform(-4, 4)
            th = radians(88) - math.atan((ground(x + 85 * cos(ph), y + 85 * sin(ph)) - ground(x - 25 * cos(ph), y - 25 * sin(ph))) / 110)
        elif c is not None:
            for _ in range(200):
                if route_d(x + TOPZ[asset] * 1.3 * sin(th) * cos(ph), y + TOPZ[asset] * 1.3 * sin(th) * sin(ph)) > 285: break
                ph = rnd.uniform(0, 2 * math.pi)
            if asset == SB: yaw = degrees(ph) + rnd.uniform(-35, 35)
        # do nghieng ap truoc, roi yaw quanh truc dung: UE FRotator(pitch, yaw, roll) nen quy huong nghieng ve he sau yaw
        q = ph - radians(yaw); ux, uy, uz = sin(th) * cos(q), sin(th) * sin(q), cos(th)
        sc, gz = (rnd.uniform(.96, 1.0) if name.startswith('tien') else rnd.uniform(1.18, 1.3)) if asset in (A, B) else rnd.uniform(.94, 1.0), ground(x, y)
        off = rnd.uniform(2, 10) if asset == A else rnd.uniform(-2, 5) if asset in (B, SA) else rnd.uniform(-8, 0)      # kiem lun vua du de chuoi nho khoi co
        if asset == A and name.startswith('tien'): off = 9.5                          # tien canh: chi lun ~12 cm cho luoi lo nhieu
        if asset == ST: off = rnd.uniform(6, 14)                                      # coc: phan than duoi dat 35 cm, nho bot len
        bury = BURY[asset] * sc * cos(th) - off
        if do: off, bury = 5, 0
        elif bury < 11: off -= 11 - bury; bury = 11
        out.append({"asset": asset, "x": round(x, 1), "y": round(y, 1), "z": round(gz + off, 1), "yaw": round((yaw + 180) % 360 - 180, 1), "pitch": round(degrees(atan2(-ux, uz)), 2), "roll": round(degrees(asin(uy)), 2),
                    "scale": round(sc, 3), "group": name, "collide": False, "z_offset": 0, "ground_z": round(gz, 1), "bury_cm": round(bury, 1), "grass_clear_cm": CLEAR, **({"do": True, "huong": [round(cos(ph), 3), round(sin(ph), 3)]} if do else {})})
txt = "[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n]\n"
with open(OUT, "w", encoding="utf-8") as f: f.write(txt)
MASK = R0 + "models/moi-truong/fbx/Weapons/grass_clear.json"
if OUT == R0 + "models/moi-truong/bo-tri/placements_weapons.json":
    cap = [{"ax": round(o["x"], 1), "ay": round(o["y"], 1), "bx": round(o["x"], 1), "by": round(o["y"], 1), "r": CLEAR, "max_h": 32} for o in out]
    for e, g_ in ((P14, "ria_P14"), (CAM, "tien_canh_P10")):                 # khe nhin tu cho dung toi cac mon sat vanh
        cap += [{"ax": e[0], "ay": e[1], "bx": o["x"], "by": o["y"], "r": 90, "max_h": 38} for o in out if o["group"] == g_]
    for n, (g, c) in VEN.items():                                             # co thap tu mep duong toi het cum
        k = [o for o in out if o["group"] == n]; cx, cy = (sum(o[a] for o in k) / len(k) for a in "xy")
        cap += [{"ax": round(g[0], 1), "ay": round(g[1], 1), "bx": round(cx, 1), "by": round(cy, 1), "r": 270, "max_h": 24}] + [{"ax": round(e[0], 1), "ay": round(e[1], 1), "bx": round(cx, 1), "by": round(cy, 1), "r": 130, "max_h": 26} for e in NHIN[n]]       # them khe nhin cheo tu tren duong, 7 m truoc va sau
    cap += [{"ax": round(o["x"] - 25 * o["huong"][0], 1), "ay": round(o["y"] - 25 * o["huong"][1], 1), "bx": round(o["x"] + 100 * o["huong"][0], 1), "by": round(o["y"] + 100 * o["huong"][1], 1), "r": 40, "max_h": 7} for o in out if o.get("do")]
    json.dump({"units": "cm UE", "note": "Trong hinh con nhong (doan a-b, ban kinh r) co khong cao qua max_h", "capsules": cap}, open(MASK, "w", encoding="utf-8"), indent=0)
print("co", GR, len(_g)); print("heightfield", HF); print("obstacles", OB, len(OBST)); print("mon", len(out), "vu khi", sum(o["asset"] != ST for o in out))
