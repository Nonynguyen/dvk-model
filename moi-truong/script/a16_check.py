"""Kiem tren chinh cac FBX va JSON da xuat (nhap lai): kich thuoc, slot, kenh mau, UCX, cao do 18 diem, do doc so voi mock, capsule, lo lung, vung trong, heightfield."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a16_lib import *
import glob, contextlib, io, bmesh
from mathutils.bvhtree import BVHTree
OUT = {"thoi_gian": time.strftime("%Y-%m-%d %H:%M:%S")}; fail = []
def load(f):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=f)
    return list(bpy.data.objects)
def wv(o): V = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get("co", V); M = np.array(o.matrix_world); return V.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
clear(); K = {}; UC = {}; HV, HT, off = [], [], 0; LOW = {}
for f in sorted(glob.glob(FBX+r"\*.fbx")):
    n = os.path.basename(f)[:-4]; e = {"ucx": []}
    for o in load(f):
        V = wv(o)
        if o.name.startswith("UCX_"):
            bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.normal_update(); q = max((v.co-fc.verts[0].co).dot(fc.normal) for fc in bm.faces for v in bm.verts); ok = q < 4e-3 and all(len(x.link_faces) == 2 for x in bm.edges); P = np.array([[*fc.normal, fc.normal.dot(fc.verts[0].co)] for fc in bm.faces]); bm.free(); e["ucx"].append([o.name, "loi" if ok else "KHONG LOI"]); UC.setdefault(n, []).append((V, P)); ok or fail.append(n+" UCX khong loi")
        else:
            V_, T = mesh_arrays(o.data); ca = o.data.color_attributes; c = None
            if len(ca): c = np.empty(len(ca[0].data)*4, np.float32); ca[0].data.foreach_get("color", c); c = c.reshape(-1, 4)
            e.update(name=o.name, tris=len(T), min=V.min(0).round(2).tolist(), max=V.max(0).round(2).tolist(), loc=[round(x, 4) for x in o.location], uv=[u.name for u in o.data.uv_layers], mats=[m.name.split(".")[0] for m in o.data.materials], mau_min_max=None if c is None else [c.min(0).round(2).tolist(), c.max(0).round(2).tolist()]); o.name == n or fail.append("ten "+o.name)
            if "Terrain" in n: HV.append(V); HT.append(T+off); off += len(V)
            if "Tree" in n and "LOD" not in n: LOW[n] = V[::2]
    K[n] = e
OUT["fbx"] = K; log("nhap lai", len(K), "fbx")
bvh = BVHTree.FromPolygons(np.vstack(HV).tolist(), np.vstack(HT).tolist(), all_triangles=True); mz = lambda x, y: bvh.ray_cast(Vector((x, -y, 60)), Vector((0, 0, -1)))[0].z
off = 0; MV, MT = [], []
for f in sorted(glob.glob(os.path.join(MOCK, "Island", "SM_IslandTerrain_*.fbx"))):
    o = load(f)[0]; V = wv(o); _, T = mesh_arrays(o.data); MV.append(V); MT.append(T+off); off += len(V)
bm0 = BVHTree.FromPolygons(np.vstack(MV).tolist(), np.vstack(MT).tolist(), all_triangles=True); mz0 = lambda x, y: bm0.ray_cast(Vector((x, -y, 60)), Vector((0, 0, -1)))[0].z
OUT["tuyen"] = [dict(id=r[0], csv=r[3]*100, moi=round(mz(r[1], r[2])*100, 1), mock=round(mz0(r[1], r[2])*100, 1)) for r in ROUTE]; OUT["tuyen_sai_so_max_cm"] = round(max(abs(a["moi"]-a["csv"]) for a in OUT["tuyen"]), 1)
tn = norm(np.gradient(PATH[:, :2], axis=0)); sl = {"moi": [], "mock": []}; df = 0
for i in range(0, len(PATH)-5, 3):
    nn = np.array([-tn[i, 1], tn[i, 0]])
    for s in (-1.5, 0, 1.5):
        a, b = PATH[i, :2]+nn*s, PATH[i+5, :2]+nn*s; L = max(.3, np.linalg.norm(b-a)); df = max(df, abs(mz(*a)-mz0(*a)))
        for k, z in (("moi", mz), ("mock", mz0)): sl[k].append(math.degrees(math.atan(abs(z(*b)-z(*a))/L)))
OUT["do_doc_max_do"] = {k: round(max(v), 2) for k, v in sl.items()}; OUT["lech_so_mock_tren_duong_cm"] = round(df*100, 1)
th = np.radians(np.arange(0, 360, 2)); OUT["nen_thanh_lech_so_mock_max_cm_r<=48"] = round(max(abs(mz(R*math.cos(a), R*math.sin(a))-mz0(R*math.cos(a), R*math.sin(a))) for a in th for R in (5, 15, 25, 35, 42, 46, 48))*100, 1); OUT["vong_P14_r6_lech_so_mock_max_cm"] = round(max(abs(mz(RP[13, 0]+R*math.cos(a), RP[13, 1]+R*math.sin(a))-mz0(RP[13, 0]+R*math.cos(a), RP[13, 1]+R*math.sin(a))) for a in th for R in (0, 2, 4, 6))*100, 1)
H = json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/heightfield.json"))); HZ = np.array(H["z"]).reshape(H["ny"], H["nx"])/100; H0 = np.array(json.load(open(os.path.join(MOCK, "heightfield.json")))["z"]).reshape(301, 301)/100
def hf(x, y): fx, fy = (x+300)/2, (y+300)/2; a, b = int(fx), int(fy); u, v = fx-a, fy-b; return (HZ[b, a]*(1-u)+HZ[b, a+1]*u)*(1-v)+(HZ[b+1, a]*(1-u)+HZ[b+1, a+1]*u)*v
D = HZ-H0; gx = np.arange(-300, 301, 2.); X, Y = np.meshgrid(gx, gx); r = np.hypot(X, Y); F = fields(np.column_stack([X.ravel(), Y.ravel()])); c = F[3].reshape(X.shape); g = F[5].reshape(X.shape)
z_ = lambda m: [round(float(D[m].min()*100)), round(float(D[m].max()*100)), int(m.sum())]
OUT["vung_doi_cao_do_cm(min,max,so_diem)"] = {"go da r 48-66 m": z_((r >= 48) & (r < 66)), "dong co r>66 trong trang": z_((r >= 66) & (r < g)), "bo c -9..12 m": z_((c > -9) & (c < 12)), "rung c>12 ngoai trang": z_((c > 12) & (r > g+6)), "r<48": z_(r < 48)}
rs = np.random.default_rng(1); Q = rs.uniform(-200, 200, (4000, 2)); Q = Q[fields(Q)[3] > 0]; OUT["heightfield_2m_so_luoi_cm(p50,p95,max)"] = [round(float(x), 1) for x in np.percentile([abs(hf(*q)-mz(*q))*100 for q in Q], [50, 95, 100])]
WQ = [(e["x"]/100, e["y"]/100) for e in json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_weapons.json"), encoding="utf-8"))]; OUT["heightfield_so_luoi_tai_65_vu_khi_cm(min,max)"] = (lambda v: [round(min(v), 1), round(max(v), 1)])([(hf(*q)-mz(*q))*100 for q in WQ])
nd = [(ix, iy) for ix in range(0, 301, 5) for iy in range(0, 301, 5) if bvh.ray_cast(Vector((ix*2-300, 300-iy*2, 60)), Vector((0, 0, -1)))[0]]; OUT["heightfield_so_luoi_tai_nut_max_cm"] = round(max(abs(HZ[iy, ix]-mz(ix*2-300, iy*2-300)) for ix, iy in nd)*100, 2)
_n = np.load(os.path.join(ROOT, "models/moi-truong/bo-tri/heightfield_50cm.npz"))["z_cm"]/100
def h5(x, y): fx, fy = (x+300)*2, (y+300)*2; a, b = int(fx), int(fy); u, v = fx-a, fy-b; return (_n[b, a]*(1-u)+_n[b, a+1]*u)*(1-v)+(_n[b+1, a]*(1-u)+_n[b+1, a+1]*u)*v
OUT["heightfield_50cm_so_luoi_cm(p50,p95,max)"] = [round(float(x), 1) for x in np.percentile([abs(h5(*q)-mz(*q))*100 for q in Q], [50, 95, 100])]; OUT["heightfield_50cm_tai_vu_khi_cm(min,max)"] = (lambda v: [round(float(min(v)), 1), round(float(max(v)), 1)])([(h5(*q)-mz(*q))*100 for q in WQ])
PL = json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_island.json"))); GR = json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_grass.json")))
def wp(e, V): a = -math.radians(e["yaw"]); co, s = math.cos(a)*e["scale"], math.sin(a)*e["scale"]; return np.column_stack([V[:, 0]*co-V[:, 1]*s+e["x"]/100, V[:, 0]*s+V[:, 1]*co-e["y"]/100, V[:, 2]*e["scale"]+e["z"]/100])
# capsule ban kinh 40 cm, cao 190: di spline va duong gay 18 diem; khoang cach duoi = mat phang tach
PA = np.vstack([PATH[::3], np.column_stack([POLY[::2], [mz(*p) for p in POLY[::2]]])]); mn = 9.; hit = []; near = []
AX = np.stack([np.column_stack([PA[:, 0], -PA[:, 1], PA[:, 2]+.02+h]) for h in np.linspace(.40, 1.50, 7)], 1)
for e in PL:
    if not e["collide"] or e["asset"] not in UC: continue
    d = np.hypot(PA[:, 0]-e["x"]/100, PA[:, 1]-e["y"]/100)
    if d.min() > 9: continue
    I = np.where(d < 9)[0]
    for V, P in UC[e["asset"]]:
        a = -math.radians(e["yaw"]); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); N = P[:, :3]@R.T; O = P[:, 3]*e["scale"]+N@np.array([e["x"]/100, -e["y"]/100, e["z"]/100]); s = (AX[I].reshape(-1, 3)@N.T-O).max(1)-.40; m = float(s.min()); mn = min(mn, m)
        if m < 0: hit.append([e["asset"], e["group"], e["x"], e["y"], round(m, 2)])
        if m < 1.2: near.append([e["asset"], e["x"], e["y"], round(m, 2)])
OUT["capsule_r40_h190"] = {"so_diem_thu": len(PA), "khe_ho_nho_nhat_m": round(mn, 2), "cham": hit, "gan_nhat": sorted(near, key=lambda q: q[-1])[:6]}; hit and fail.append("capsule cham")
both = lambda E: nearest(np.array([[e["x"]/100, e["y"]/100] for e in E]), BOTH)[0]
for k in ("Tree", "Rock", "Root", "Outc"):
    E = [e for e in PL if e["asset"][3:7] == k]; gap = [e["z"]-mz(e["x"]/100, e["y"]/100)*100 for e in E]; OUT[k] = dict(n=len(E), cach_duong_min_cm=round(float(both(E).min()*100)), z_tru_dat_cm=[round(min(gap)), round(max(gap), 1)]); max(gap) > 1 and fail.append(k+" ho dat")
E = [e for e in PL if "Tree" in e["asset"] and e["asset"] != "SM_TreeBG_C"]; ho = 0
for e in E:  # vanh re: dinh thap (z<-0,15 cuc bo) phai nam duoi mat dat quanh goc
    V = LOW[e["asset"]]; b = V[(V[:, 2] < -.38) & (np.hypot(V[:, 0], V[:, 1]) < 1.2)]; w = wp(e, b[::9]); ho = max(ho, max(q[2]-mz(q[0], -q[1]) for q in w))
OUT["day_than_so_dat_max_cm"] = round(ho*100, 1)
gp = np.array([[e["x"]/100, e["y"]/100] for e in GR]); gap = np.array([e["z"]-mz(*p)*100 for e, p in zip(GR, gp)]); d14 = np.hypot(gp[:, 0]-RP[13, 0], gp[:, 1]-RP[13, 1]); OUT["Grass"] = dict(n=len(GR), cach_duong_min_cm=round(float(both(GR).min()*100)), z_tru_dat_cm=[round(float(gap.min()), 1), round(float(np.percentile(gap, 50)), 1), round(float(gap.max()), 1)], trong_vong_P14=sorted({e["asset"] for e, d in zip(GR, d14) if d < 6}), trong_san_thanh=int((castle_out(gp[:, 0], gp[:, 1]) < .5).sum()))
MD = json.load(open(os.path.join(R16, "build.json")))["go_thanh(x,y,ban_kinh_m)"]; RD = {"SM_Outcrop_A": 3.6, "SM_Outcrop_B": 2.4, "SM_Rock_A": 1., "SM_Rock_B": 2., "SM_Rock_C": .55}; OUT["da_chong_go_thanh"] = [[e["asset"], e["x"], e["y"], e["group"]] for e in PL if e["asset"] in RD and any(math.hypot(e["x"]/100-a, e["y"]/100-b) < R+RD[e["asset"]]*e["scale"] for a, b, R in MD)]; OUT["da_chong_go_thanh"] and fail.append("da chong go thanh")
OUT["thieu_fbx"] = sorted({e["asset"] for e in PL+GR}-set(K)); OUT["loi"] = fail; T = lambda n: K[n]["tris"]; OUT["tong_tam_giac_LOD0"] = {k: int(sum(T(e["asset"]) for e in E)) for k, E in (("cay", [e for e in PL if "SM_Tree_" in e["asset"]]), ("rung_nen", [e for e in PL if "TreeBG" in e["asset"]]), ("re", [e for e in PL if "Root" in e["asset"]]), ("da", [e for e in PL if e["asset"][3:7] in ("Rock", "Outc")]), ("co_bui", GR))}; OUT["tong_tam_giac_LOD0"]["dia_hinh"] = sum(T(n) for n in K if "Terrain" in n)
def lodsum(px, py):  # tam giac thuc te neu nhin tu mot diem, theo khoang LOD/cull de xuat (chua tinh loai ngoai khung hinh)
    s = 0
    for e in PL+GR:
        d = math.hypot(e["x"]/100-px, e["y"]/100-py); n = e["asset"]; big = "Tree" in n or "Root" in n; small = not big and e["asset"][3:7] not in ("Rock", "Outc")
        if small and d > 110: continue
        if "TreeBG" in n: s += T(n+("" if d < 110 else "_LOD1")); continue
        lv = "" if not (big or small) or d < (28 if big else 18) else "_LOD1" if d < (70 if big else 45) else "_LOD2"; s += T(n+lv)
    return s
OUT["tam_giac_theo_LOD_360do"] = {p: lodsum(*RP[i, :2]) for p, i in (("P06", 5), ("P10", 9), ("P12", 11), ("P14", 13))}
json.dump(OUT, open(os.path.join(R16, "check.json"), "w"), indent=1, ensure_ascii=False, default=float); print("KET QUA", json.dumps({k: v for k, v in OUT.items() if k != "fbx"}, ensure_ascii=False, default=float)); [print(n, e["tris"], e["min"], e["max"], e["uv"], e["mats"], e["mau_min_max"], len(e["ucx"])) for n, e in K.items()]
