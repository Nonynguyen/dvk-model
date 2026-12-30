# -*- coding: utf-8 -*-
"""A18 buoc cuoi: khoi va cham loi UCX cho SM_Root_A/B va bat collide cho RE LON GAN LOI DI trong placements_island.json.
Chay lai SAU a18_trees.py / a16_island.py / a16_bgforest.py (cac script do ghi de FBX re va collide=false).
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a18_re_ucx.py -- <thu muc bao cao> [--thu]
Khong doi luoi nhin thay: lay SM_Root_* trong ForestKit.blend, so voi FBX cu, chi them khoi UCX. Hai mau re dung chung luoi nen va cham bat theo tung vat."""
import sys, os, re; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index("--")+1:]; REP = A_[0]; THU = "--thu" in A_; sys.argv = sys.argv[:sys.argv.index("--")]+["--", "SM_Khong", "--noexport"]
src = open(os.path.join(HERE, "a18_trees.py"), encoding="utf-8").read(); __file__ = os.path.join(HERE, "a18_trees.py")
exec(compile(src[:src.index('if want("SM_Root_A")')], "a18_trees_ham", "exec"))          # chi lay ham dung hinh
import glob, io, contextlib, a16_lib
if THU: a16_lib.FBX = os.path.join(REP, "thu")          # export() dung bien FBX cua a16_lib
from mathutils.bvhtree import BVHTree
CAO, GAN, BAN_KINH, HANH_LANG = .20, 5.0, .34, 1.5          # m: re lon = nho it nhat 20 cm; gan = mep <= 5 m tu tim duong; capsule nhan vat 34 cm; nua hanh lang
def nhap(f):
    old = set(bpy.data.objects)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=f)
    R = []
    for o in sorted(set(bpy.data.objects)-old, key=lambda o: o.name):
        M = np.array(o.matrix_world); V, T = mesh_arrays(o.data); R.append((o.name, V@M[:3, :3].T+M[:3, 3], T)); bpy.data.objects.remove(o)
    return R
FU = {n: nhap(os.path.join(REP, "truoc", n+".fbx"))[0] for n in ("SM_Root_A", "SM_Root_B")}
vs, fs = [], []
for f in sorted(glob.glob(FBX+r"\SM_IslandTerrain_*.fbx")):
    for _, V, T in nhap(f): k = len(vs); vs += V.tolist(); fs += (T+k).tolist()
DAT = BVHTree.FromPolygons(vs, fs, all_triangles=True); mz = lambda x, y: DAT.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))[0].z
TIA = norm(np.array([[math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)] for b in (-.9, 0, .5, 1.0) for a in np.arange(8)/8*6.28318+(b > .2)*.39]+[[0, 0, 1], [0, 0, -1]]))
with bpy.data.libraries.load(os.path.join(BLD, "ForestKit.blend"), link=False) as (a, b): b.objects = [n for n in a.objects if n in ("SM_Root_A", "SM_Root_B")]
OB = {o.name: o for o in b.objects}; [scene.collection.objects.link(o) for o in OB.values()]; KQ = {}; HU = {}
XUONG = {}
def bat(B, *k, **q): XUONG["B"] = B; raise StopIteration
def rebone(seed, n, L):
    """lay lai xuong cua make_root (cung seed) ma khong dung luoi"""
    global solid, lodset
    s0, l0 = solid, lodset; solid = bat; lodset = lambda name, bld, m: bld(0)
    try: make_root("x", seed, n, L)
    except StopIteration: pass
    finally: solid, lodset = s0, l0
    return XUONG["B"]
for n, k in (("SM_Root_A", (5, 6, 1.35)), ("SM_Root_B", (6, 4, 1.7))):
    B = rebone(*k); o = OB[n]; M = np.array(o.matrix_world); V, T = mesh_arrays(o.data); V = V@M[:3, :3].T+M[:3, 3]
    PT = np.vstack([b.P for b in B]); IB = np.concatenate([np.full(len(b.P), i) for i, b in enumerate(B)]); IT = np.concatenate([np.linspace(0, 1, len(b.P)) for b in B])
    g = np.concatenate([np.sqrt(((V[i:i+2000, None]-PT[None])**2).sum(2)).argmin(1) for i in range(0, len(V), 2000)]); ib, r = IB[g], np.hypot(V[:, 0], V[:, 1]); KH = []
    KH.append(V[(r < .30) & (V[:, 2] > -.12)])
    for i in range(1, len(B), 2):
        W = V[(ib == i) & (V[:, 2] > -.12)]; R = np.hypot(W[:, 0], W[:, 1]); ngoai = R[W[:, 2] > .06].max(); moc = [.18, .5*(.18+ngoai), ngoai+.02]
        for a, c in zip(moc, moc[1:]):
            q = W[(R >= a-.03) & (R <= c+.03)]
            if len(q) > 12 and q[:, 2].max() > .08: KH.append(q)
    ux = []; HU[n] = []
    for i, q in enumerate(KH): D = q@TIA.T; p = np.unique(D.argmax(0)); h = hull("UCX_%s_%02d" % (n, i), q[p]); h.data.materials.clear(); ux.append(h); X, Y = mesh_arrays(h.data); HU[n].append((X, Y))
    # do khop: chieu tu tren xuong, be mat UCX so voi be mat luoi
    tl = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); X = np.vstack([h[0] for h in HU[n]]); of = np.cumsum([0]+[len(h[0]) for h in HU[n]]); tu = BVHTree.FromPolygons(X.tolist(), np.vstack([h[1]+k0 for h, k0 in zip(HU[n], of)]).tolist(), all_triangles=True); le = []; tren = 0; ho = 0
    for x in np.arange(-1.6, 1.6, .03):
        for y in np.arange(-1.6, 1.6, .03):
            a, c = tl.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0], tu.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]; za, zc = (a.z if a else -9), (c.z if c else -9)
            if za > .10: tren += 1; ho += zc < za-.06
            if zc > .05: le.append(zc-max(za, .05))
    for m in list(bpy.data.materials):
        if m.name == "M_Bark" and m != o.data.materials[0]: m.name = "cu_M_Bark"
    o.data.materials[0].name = "M_Bark"; assert [m.name for m in o.data.materials] == ["M_Bark"]          # ten slot phai dung y nhu cu
    f = os.path.join(a16_lib.FBX, n+".fbx"); export([o]+ux, n); L = nhap(f); moi = next(x for x in L if x[0] == n or not x[0].startswith("UCX")); cu = FU[n]
    KQ[n] = dict(ucx=len(ux), dinh=[len(h[0]) for h in HU[n]], luoi_khong_doi=bool(len(moi[1]) == len(cu[1]) and np.abs(moi[1]-cu[1]).max() < 1e-4 and (moi[2] == cu[2]).all()), ucx_trong_fbx=sum(x[0].startswith("UCX") for x in L), re_nho_tren_10cm_khong_duoc_phu_pct=round(100*ho/max(tren, 1), 1), ucx_cao_hon_luoi_cm=[round(100*float(np.percentile(le, p)), 1) for p in (50, 95, 100)])
    log(n, KQ[n]); assert KQ[n]["luoi_khong_doi"], n
# ------------------------------------------------------------------ chon re, kiem hanh lang
FP = os.path.join(ROOT, "models/moi-truong/bo-tri/placements_island.json"); raw = open(FP, encoding="utf-8").read(); PL = json.loads(raw); C1 = np.array(json.load(open(os.path.join(SRC, "a19_path.json"))))[::4, :2]/100; C2 = []
for a, b in zip(RP, RP[1:]): m = max(2, int(np.linalg.norm(b[:2]-a[:2])/.2)); C2 += [a[:2]+(b[:2]-a[:2])*t for t in np.linspace(0, 1, m)]
DU = np.vstack([C1, C2]); kc = lambda P: float(np.sqrt(((P[:, None]-DU[None])**2).sum(2)).min())
def dat(e, V): a = -math.radians(e["yaw"]); c, s = math.cos(a)*e["scale"], math.sin(a)*e["scale"]; return np.column_stack([V[:, 0]*c-V[:, 1]*s+e["x"]/100, V[:, 0]*s+V[:, 1]*c-e["y"]/100, V[:, 2]*e["scale"]+e["z"]/100])
DS = []; bat_ = 0
for i, e in enumerate(PL):
    if "SM_Root" not in e["asset"]: continue
    W = dat(e, FU[e["asset"]][1])[::2]; h = np.array([w[2]-mz(w[0], w[1]) for w in W]); up = h > .10; d = kc(W[up][:, :2]*[1, -1]) if up.any() else 99.; U = np.vstack([dat(e, x) for x, _ in HU[e["asset"]]]); hu = np.array([w[2]-mz(w[0], w[1]) for w in U]); du = kc(U[:, :2]*[1, -1])
    on = bool(h.max() >= CAO and d <= GAN); e["collide"] = on; bat_ += on; DS.append(dict(i=i, mau=e["asset"], x=e["x"], y=e["y"], cao_cm=round(100*float(h.max()), 1), mep_toi_tim_duong_m=round(d, 2), ucx_cao_cm=round(100*float(hu.max()), 1), ucx_toi_tim_duong_m=round(du, 2), va_cham=on))
co = [r for r in DS if r["va_cham"]]; KQ["re"] = dict(tong=len(DS), va_cham=len(co), trang_tri=len(DS)-len(co), ucx_gan_tim_duong_nhat_m=min(r["ucx_toi_tim_duong_m"] for r in co), khe_ho_capsule_m=round(min(r["ucx_toi_tim_duong_m"] for r in co)-BAN_KINH, 2), ucx_cao_nhat_tren_dat_cm=max(r["ucx_cao_cm"] for r in co), buoc_nhay_nhan_vat_cm=45, danh_sach=DS)
log({k: v for k, v in KQ["re"].items() if k != "danh_sach"}); assert KQ["re"]["ucx_gan_tim_duong_nhat_m"] > HANH_LANG+BAN_KINH and KQ["re"]["ucx_cao_nhat_tren_dat_cm"] < 45
# than cay: re lien than nho ngoai UCX cua cay
CAY = []
for n in sorted({e["asset"] for e in PL if e["collide"] and "SM_Tree" in e["asset"]}):
    L = nhap(os.path.join(FBX, n+".fbx")); V = next(x[1] for x in L if not x[0].startswith("UCX")); HX = [x[1] for x in L if x[0].startswith("UCX")]; R = max((np.hypot(h[h[:, 2] < 1][:, 0], h[h[:, 2] < 1][:, 1]).max() for h in HX if (h[:, 2] < 1).any()), default=0); b = V[(V[:, 2] > .25) & (V[:, 2] < .6)]; CAY.append((n, len(HX), round(float(R), 2), round(float(np.percentile(np.hypot(b[:, 0], b[:, 1]), 99)), 2) if len(b) else None))
KQ["cay_ban_kinh_ucx_va_ban_kinh_goc_cao_25_60cm_m"] = CAY; log("cay", CAY)
json.dump(KQ, open(os.path.join(REP, "re_ucx.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if not THU:
    t = json.dumps(PL, ensure_ascii=False, indent=0)+("\n" if raw.endswith("\n") else "")          # dung kieu viet cua tep goc
    open(FP, "w", encoding="utf-8").write(t)
    log("ghi placements_island.json")
