# -*- coding: utf-8 -*-
"""Kiem tam nhin P10 -> thanh: ban tia tu mat nguoi choi (165 cm) va camera (lui 3,5 m, cao 2 m) toi luoi diem tren cong, thap trai, thap phai; dem tia bi cay che
(la tinh theo alpha that cua T_Leaves, nguong 0,33). Di doc P10 den P12 moi 1 m.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a16_sight.py -- [--search]    --search: tim cho dat hai cay khung.
Dung FBX va JSON da xuat trong fbx/ va bo-tri/ (thanh moi nhat). Ghi kit/reports/A16/01/sight.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a16_lib import *
import contextlib, io, itertools
from mathutils.bvhtree import BVHTree
EXP = os.path.join(ROOT, "models/moi-truong/bo-tri")
def fbx(f):
    old = set(bpy.data.objects)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=f)
    new = [o for o in bpy.data.objects if o not in old]; o = next(x for x in new if x.type == 'MESH' and not x.name.startswith("UCX")); me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", V); M = np.array(o.matrix_world); V = V.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
    n = len(me.loop_triangles); T = np.empty(n*3, np.int32); L = np.empty(n*3, np.int32); mi = np.empty(n, np.int32); me.loop_triangles.foreach_get("vertices", T); me.loop_triangles.foreach_get("loops", L); me.loop_triangles.foreach_get("material_index", mi); uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); nm = [m.name for m in me.materials]
    for x in new: bpy.data.objects.remove(x)
    return V, T.reshape(-1, 3), uv.reshape(-1, 2)[L].reshape(-1, 3, 2), mi, nm
def alpha_of(n): a = img(n); w, h = a.size; q = np.empty(w*h*4, np.float32); a.pixels.foreach_get(q); return q.reshape(h, w, 4)[:, :, 3].copy()
ALPHA = {"M_Leaf": alpha_of("T_Leaves_BC")}
if os.path.exists(os.path.join(TEX, "T_LeavesBG_BC.png")): ALPHA["M_LeafBG"] = alpha_of("T_LeavesBG_BC")
class Tree:
    def __init__(s, n):
        V, T, UV, mi, nm = fbx(os.path.join(FBX, n+".fbx")); lf = np.array(["Leaf" in x for x in nm])[mi]; s.V = V; s.bark = BVHTree.FromPolygons(V.tolist(), T[~lf].tolist(), all_triangles=True); s.leaf = BVHTree.FromPolygons(V.tolist(), T[lf].tolist(), all_triangles=True); s.P = V[T[lf]].astype(float); s.U = UV[lf]; s.al = ALPHA[next(x.split(".")[0] for x in nm if "Leaf" in x)]; s.r = float(np.hypot(V[:, 0], V[:, 1]).max()); s.h = float(V[:, 2].max())
    def hit(s, o, d, L):  # toa do cuc bo
        if s.bark.ray_cast(o, d, L)[0] is not None: return 1
        for _ in range(14):
            p, _n, i, t = s.leaf.ray_cast(o, d, L)
            if p is None: return 0
            a, b, c = s.P[i]; v0, v1, v2 = b-a, c-a, np.array(p)-a; d00, d01, d11, d20, d21 = v0@v0, v0@v1, v1@v1, v2@v0, v2@v1; k = d00*d11-d01*d01
            if abs(k) > 1e-12:
                v = (d11*d20-d01*d21)/k; w = (d00*d21-d01*d20)/k; u = s.U[i][0]*(1-v-w)+s.U[i][1]*v+s.U[i][2]*w
                H_, W_ = s.al.shape
                if s.al[int(u[1] % 1*H_) % H_, int(u[0] % 1*W_) % W_] > .33: return 2
            o = p+d*.003; L -= t+.003
            if L <= 0: return 0
        return 0
KIT = {n: Tree(n) for n in ("SM_Tree_A", "SM_Tree_B", "SM_Tree_C", "SM_TreeBG_A", "SM_TreeBG_B", "SM_TreeBG_C") if os.path.exists(os.path.join(FBX, n+".fbx"))}
def cast(e, eye, D, L):
    """D: (n,3) huong don vi, L: do dai. Tra ve mang 0 trong, 1 go, 2 la."""
    a = math.radians(e["yaw"]); s = e["scale"]; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); t = np.array([e["x"]/100, -e["y"]/100, e["z"]/100]); K = KIT[e["asset"]]; o = Vector(R@(np.array(eye)-t)/s); DL = D@R.T; q = t-np.array(eye); dh = math.hypot(q[0], q[1]); out = np.zeros(len(D), np.int8)
    h = norm(D[:, :2]); near = np.abs(h[:, 0]*q[1]-h[:, 1]*q[0]) < K.r*s; near &= (h@q[:2] > -K.r*s); near &= (dh-K.r*s < L)
    for i in np.where(near)[0]: out[i] = K.hit(o, Vector(DL[i]), float(L[i]/s))
    return out
# ---- thanh: BVH chung de chi lay diem that su nhin thay
CPL = json.load(open(os.path.join(EXP, "placements_castle.json"))); CK = {}; V_, T_, own, off = [], [], [], 0; NAMES = ["SM_Gate", "SM_TowerBroken", "SM_TowerIntact"]; VN = {"SM_Gate": "cong", "SM_TowerBroken": "thap_trai", "SM_TowerIntact": "thap_phai"}
for e in CPL:
    n = e["asset"]
    if n == "SM_Ivy": continue
    if n not in CK: CK[n] = fbx(os.path.join(ROOT, "models/moi-truong/fbx/Castle", n+".fbx"))
    V, T = CK[n][:2]; a, b, c = -math.radians(e["yaw"]), -math.radians(e.get("pitch", 0)), math.radians(e.get("roll", 0)); from mathutils import Euler; M = np.array(Euler((c, b, a)).to_matrix())*e["scale"]; V_.append(V@M.T+[e["x"]/100, -e["y"]/100, e["z"]/100]); T_.append(T+off); off += len(V); own += [NAMES.index(n) if n in NAMES else -1]*len(T)
CV = np.vstack(V_); CB = BVHTree.FromPolygons(CV.tolist(), np.vstack(T_).tolist(), all_triangles=True); own = np.array(own); OV = {k: np.vstack([v for v, e in zip(V_, [q for q in CPL if q["asset"] != "SM_Ivy"]) if e["asset"] == k]) for k in NAMES}
def targets(eye, step=.45):
    """luoi goc deu tren tung cong trinh; giu tia cham dung cong trinh do truoc cac phan thanh khac"""
    eye = np.array(eye); out = {}
    for k in NAMES:
        q = OV[k]-eye; az = np.degrees(np.arctan2(q[:, 1], q[:, 0])); m = np.median(az); az = (az-m+180) % 360-180; el = np.degrees(np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1]))); D, L = [], []
        for u in np.arange(az.min(), az.max(), step):
            for v in np.arange(el.min(), el.max(), step):
                a, b = math.radians(u+m), math.radians(v); d = Vector((math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b))); p, _, i, t = CB.ray_cast(Vector(eye), d)
                if p is not None and own[i] == NAMES.index(k): D.append(d[:]); L.append(t)
        out[k] = (np.array(D).reshape(-1, 3), np.array(L), (m+az.min(), m+az.max()), el.max())
    return out
def gz(x, y): return float(height(np.array([[x, y]], float))[0])
def eyes(x, y, look):
    """mat 165 cm va camera lui 3,5 m theo huong nhin, cao 2 m tren mat dat cho nhan vat dung"""
    z = gz(x, y); d = norm(np.array(look, float)-[x, y]); return {"mat": (x, -y, z+1.65), "cam": (x-3.5*d[0], -(y-3.5*d[1]), z+2.0)}
MID = np.mean([(OV[k].min(0)+OV[k].max(0))/2 for k in NAMES], 0); LOOK = (MID[0], -MID[1])
def measure(PL, pts, step=.45):
    TR = [e for e in PL if e["asset"] in KIT]; R = []
    for tag, x, y in pts:
        for k, eye in eyes(x, y, LOOK).items():
            r = dict(cho=tag, tu=k, x=round(x, 1), y=round(y, 1)); who = {}
            for n, (D, L, _, _) in targets(eye, step).items():
                b = np.zeros(len(D), bool)
                for e in TR:
                    h = cast(e, eye, D, L) > 0
                    if h.any(): who["%s(%d,%d)" % (e["asset"][3:], e["x"]/100, e["y"]/100)] = who.get("%s(%d,%d)" % (e["asset"][3:], e["x"]/100, e["y"]/100), 0)+int(h.sum())
                    b |= h
                r[VN[n]] = round(100*float(b.mean()), 1) if len(b) else None; r["tia_"+VN[n]] = len(b)
            r["cay_che"] = sorted(who.items(), key=lambda q: -q[1])[:3]; R.append(r)
    return R
def walk(step=1.0):
    i0, i1 = [int(np.argmin(np.hypot(*(PATH[:, :2]-RP[i, :2]).T))) for i in (9, 11)]; s = PS[i0:i1+1]; out = []
    for t in np.arange(0, s[-1]-s[0]+.01, step): j = i0+int(np.argmin(np.abs(s-s[0]-t))); out.append(("P10+%.0fm" % t, float(PATH[j, 0]), float(PATH[j, 1])))
    return out
def main():
    PL = json.load(open(os.path.join(EXP, "placements_island.json")));
    if os.environ.get("FRAMES"):  # thu cay khung khac ma khong ghi sight.json: "SM_Tree_A,x,y,yaw,scale;..." (met)
        PL = [e for e in PL if e["group"] != "frame"]+[dict(asset=n, x=float(x)*100, y=float(y)*100, z=gz(float(x), float(y))*100-8, yaw=float(w), scale=float(k), group="frame") for n, x, y, w, k in (q.split(",") for q in os.environ["FRAMES"].split(";"))]
    OUT = {"thanh_luc": time.strftime("%H:%M", time.localtime(os.path.getmtime(os.path.join(EXP, "placements_castle.json"))))}
    OUT["P10"] = measure(PL, [("P10", *RP[9, :2])], .3); W = measure(PL, walk(), .7); OUT["doc_P10_P12"] = W
    OUT["tom_tat_doc_duong_%"] = {t: {k: dict(tb=round(float(np.mean([w[k] for w in W if w["tu"] == t])), 1), max=max(w[k] for w in W if w["tu"] == t), so_met_vuot=sum(w[k] > lim for w in W if w["tu"] == t), tren=sum(w["tu"] == t for w in W)) for k, lim in (("cong", 3), ("thap_trai", 10), ("thap_phai", 10))} for t in ("mat", "cam")}
    OUT["loi"] = [f"P10 {r['tu']} {k} {r[k]}%" for r in OUT["P10"] for k, lim in (("cong", 3), ("thap_trai", 10), ("thap_phai", 10)) if r[k] is None or r[k] >= lim]
    os.environ.get("FRAMES") or json.dump(OUT, open(os.path.join(R16, "sight.json"), "w"), indent=1, ensure_ascii=False); print("SIGHT", json.dumps({k: v for k, v in OUT.items() if k != "doc_P10_P12"}, ensure_ascii=False))
    for w in W: print("  ", w["cho"], w["tu"], w["cong"], w["thap_trai"], w["thap_phai"], w["cay_che"][:2])
def search():
    PL = json.load(open(os.path.join(EXP, "placements_island.json"))); OB = np.array([[e["x"]/100, e["y"]/100, {"Tree": 2.6, "Root": .8, "Rock": 1.4, "Outc": 3}[e["asset"][3:7]]*e["scale"]] for e in PL if e["group"] != "frame"]); WP = np.array([[e["x"]/100, e["y"]/100] for e in json.load(open(os.path.join(EXP, "placements_weapons.json")))])
    x, y = RP[9, :2]; EY = eyes(x, y, LOOK); TG = {k: targets(v, .9) for k, v in EY.items()}
    for k, t in TG.items(): print(k, {VN[n]: (len(q[0]), [round(-a, 1) for a in q[2]], round(float(q[3]), 1)) for n, q in t.items()})
    cam = EY["cam"]; az = [a for q in TG["cam"].values() for a in q[2]]; lo, hi = min(az), max(az); mid = (lo+hi)/2; f = math.tan(math.radians(37.5)); asp = 846/1860; pitch = math.radians(6.); F = np.array([math.cos(math.radians(mid))*math.cos(pitch), math.sin(math.radians(mid))*math.cos(pitch), math.sin(pitch)]); Rr = norm(np.cross(F, [0, 0, 1])); Up = np.cross(Rr, F)
    nu, nv = 44, 20; U, V = np.meshgrid((np.arange(nu)+.5)/nu, (np.arange(nv)+.5)/nv); D = norm(F+((2*U.ravel()-1)*f)[:, None]*Rr+((1-2*V.ravel())*f*asp)[:, None]*Up); U, V = U.ravel(), V.ravel(); L = np.full(len(D), 60.); print("huong nhin (do tu bac)", round(-mid, 1))
    WK = walk(3.0)[1:]; WT = [(eyes(px, py, LOOK)["cam"], targets(eyes(px, py, LOOK)["cam"], 1.6)) for _, px, py in WK]
    C = []
    for side, bs, ds in (("T", np.arange(-12, 16, 3.), (8, 10, 12, 14.5, 17)), ("P", np.arange(60, 88, 3.), (13, 15, 17, 19.5, 22, 25))):
        for b, d in itertools.product(bs, ds):
            px, py = x+d*math.cos(math.radians(b)), y+d*math.sin(math.radians(b))
            if nearest(np.array([[px, py]]), BOTH)[0][0] < 4.15 or (np.hypot(OB[:, 0]-px, OB[:, 1]-py) < OB[:, 2]+1.6).any(): continue
            z = round(100*(gz(px, py)-.08), 1)
            for a, w in itertools.product(KIT, range(0, 360, 20)):
                e = dict(asset=a, x=px*100, y=py*100, z=z, yaw=float(w), scale=1.2); bad = 0
                for k in EY:
                    for n in NAMES: q = TG[k][n]; bad = max(bad, float((cast(e, EY[k], q[0], q[1]) > 0).mean())/(.02 if n == "SM_Gate" else .06))
                    if bad > 1: break
                if bad > 1: continue
                h = cast(e, cam, D, L); hit = h > 0; m = (U < .5) if side == "T" else (U > .5); edge = (U < .15) if side == "T" else (U > .85); trunk = float((h[edge & (V > .35) & (V < .85)] == 1).mean()); mids = float(hit[(U > .19) & (U < .81) & (V > .27)].mean()); top = float(hit[m & (V < .25)].mean()); inner = float(hit[(V < .25) & ((U > .2) & (U < .5) if side == "T" else (U < .85) & (U > .55))].mean())
                sc = 2.2*min(trunk, .5)+1.6*min(top, .5)+1.4*min(inner, .4)-14*mids; C.append((sc, side, a, round(px, 1), round(py, 1), w, round(b), d, dict(than=round(trunk, 2), tren=round(top, 2), vuon=round(inner, 2), giua=round(mids, 3), che=round(bad, 2)), e))
    for side in "TP":
        S = sorted([c for c in C if c[1] == side], key=lambda c: -c[0])[:40]; R = []
        for c in S:
            o = [np.mean([float((cast(c[-1], ey, q[0], q[1]) > 0).mean()) for q in tg.values() if len(q[0])]) for ey, tg in WT]; g = [float((cast(c[-1], ey, *tg["SM_Gate"][:2]) > 0).mean()) for ey, tg in WT]; R.append((c[0]-1.2*np.mean(o)-.8*np.mean(g), round(float(np.mean(o)), 3), round(float(np.mean(g)), 3), round(float(np.hypot(*(WP-[c[3], c[4]]).T).min()), 1), c))
        print(side, len([c for c in C if c[1] == side]), "ung vien dat")
        for r in sorted(R, key=lambda r: -r[0])[:12]: print("  %.2f tb_duong %.3f cong %.3f vu_khi %.1f" % r[:4], r[4][2:9])
def skyline(verbose=True):
    """Do che duong chan troi hai ben thanh (tru goc bi thanh che, tru hai cay khung): goc 1 / 2 / 3 / 4 do tren chan troi, buoc 0,25 do, khung nhin 110 do. Bien thay duoc: dia hinh thap hon chan troi bien va khong cay."""
    PL = [e for e in json.load(open(os.path.join(EXP, "placements_island.json"))) if e["asset"] in KIT and e["group"] != "frame"]; Z5 = np.load(os.path.join(EXP, "heightfield_50cm.npz"))["z_cm"]/100; R = {}
    for tag, i in (("P10", 9), ("P12", 11), ("P14", 13)):
        x, y = RP[i, :2]; z = gz(x, y)+1.65; eye = (x, -y, z); mid = math.degrees(math.atan2(LOOK[1]-y, LOOK[0]-x)); az = np.arange(mid-55, mid+55.01, .25); els = (1., 2., 3., 4.); H = np.zeros((len(els), len(az)), bool); cas = np.zeros(len(az), bool); sea = np.zeros(len(az), bool)
        D = [[(math.cos(math.radians(e))*math.cos(math.radians(a)), -math.cos(math.radians(e))*math.sin(math.radians(a)), math.sin(math.radians(e))) for a in az] for e in els]
        for k, a in enumerate(az):
            cas[k] = any(CB.ray_cast(Vector(eye), Vector(D[j][k]))[0] is not None for j in range(3)); ds = np.arange(5, 420, 1.); px, py = x+ds*math.cos(math.radians(a)), y+ds*math.sin(math.radians(a)); m = (np.abs(px) < 299) & (np.abs(py) < 299); t = Z5[((py[m]+300)*2).astype(int), ((px[m]+300)*2).astype(int)]; sea[k] = np.degrees(np.arctan2(t-z, ds[m])).max() < -.12
        L = np.full(len(az), 400.); low = np.array([(math.cos(math.radians(a)), -math.sin(math.radians(a)), -.0012) for a in az]); lo = np.zeros(len(az), bool)
        for e in PL:
            lo |= cast(e, eye, low, L) > 0
            for j in range(len(els)): H[j] |= cast(e, eye, np.array(D[j]), L) > 0
        f = ~cas; R[tag] = {"che_%s_do" % e: round(100*float(H[j][f].mean()), 1) for j, e in enumerate(els)}; gap = f & sea & ~lo & ~H[0]; g = np.flatnonzero(np.diff(np.r_[0, gap.astype(int), 0])).reshape(-1, 2); R[tag]["khe_bien(goc tu bac, rong do)"] = [[round(float(az[p]), 1), round((q-p)*.25, 1)] for p, q in g if q-p >= 4]; R[tag]["do_do_ngoai_thanh"] = round(float(f.sum()*.25), 1)
        if verbose:
            print(tag, "tu", round(float(az[0]), 1), "buoc 0,5: # thanh, X che ca 4, + che mot phan, ~ bien, . trong; dong 2: s = dia hinh cho thay bien"); print("  ", "".join("s" if sea[k] else "-" for k in range(0, len(az), 2))); print("  ", "".join("#" if cas[k] else "X" if H[:, k].all() else "+" if H[:, k].any() else "~" if sea[k] else "." for k in range(0, len(az), 2)))
    print("SKYLINE", json.dumps(R, ensure_ascii=False)); return R
if "--skyline" in sys.argv: skyline()
elif "--search" in sys.argv: search()
else: main()
