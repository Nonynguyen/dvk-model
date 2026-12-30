# -*- coding: utf-8 -*-
"""A18: them khoi UCX cho RE LIEN THAN (goc xoe) cua SM_Tree_A/B/C; giu nguyen luoi, slot va cac khoi UCX cu.
Chay lai SAU a18_trees.py. blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 -P a18_goc_ucx.py -- <thu muc bao cao> [--thu]"""
import sys, os; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index("--")+1:]; REP = A_[0]; THU = "--thu" in A_
import a16_lib; from a16_lib import *
import io, contextlib
from mathutils.bvhtree import BVHTree
if THU: a16_lib.FBX = os.path.join(REP, "thu")
clear(); TEN = ("SM_Tree_A", "SM_Tree_B", "SM_Tree_C"); TREN, DUOI = 1.1, -.12
def nhap(f):
    old = set(bpy.data.objects)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=f)
    R = []
    for o in sorted(set(bpy.data.objects)-old, key=lambda o: o.name): M = np.array(o.matrix_world); V, T = mesh_arrays(o.data); R.append((o.name, V@M[:3, :3].T+M[:3, 3], T)); bpy.data.objects.remove(o)
    return R
CU = {n: nhap(os.path.join(REP, "truoc", n+".fbx")) for n in TEN}; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]
with bpy.data.libraries.load(os.path.join(BLD, "ForestKit.blend"), link=False) as (a, b): b.objects = [n for n in a.objects if n in TEN or n.startswith("UCX_SM_Tree") and n[4:13] in TEN]
OB = {o.name: o for o in b.objects}; [scene.collection.objects.link(o) for o in OB.values()]; KQ = {}; HU = {}
TIA = norm(np.array([[math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)] for b in (-.9, 0, .5, 1.0) for a in np.arange(8)/8*6.28318+(b > .2)*.39]+[[0, 0, 1], [0, 0, -1]]))
def mat_phang(X, Y): N = norm(np.cross(X[Y[:, 1]]-X[Y[:, 0]], X[Y[:, 2]]-X[Y[:, 0]])); return N, (N*X[Y[:, 0]]).sum(1)
def ngoai(P, HS):
    """khoang nho ra ngoai hop cua cac khoi loi (m), am la nam trong"""
    d = np.full(len(P), 9.)
    for N, O in HS: d = np.minimum(d, (P@N.T-O).max(1))
    return d
for n in TEN:
    o = OB[n]; me = o.data; V, T = mesh_arrays(me); M = np.array(o.matrix_world); V = V@M[:3, :3].T+M[:3, 3]; sl = [m.name for m in me.materials]; mi = np.array([t.material_index for t in me.loop_triangles]); vo = np.unique(T[np.isin(mi, [i for i, s in enumerate(sl) if s.startswith("M_Bark")])])
    cu = [x for x in CU[n] if x[0].startswith("UCX")]; ucu = [OB[x[0].split(".")[0]] for x in cu]; HS = [mat_phang(x[1], x[2]) for x in cu]; HS = [(N if (q := (x[1].mean(0)@N.T-O).max()) < 0 else -N, O if q < 0 else -O) for (N, O), x in zip(HS, cu)]
    B = V[vo]; B = B[(B[:, 2] > DUOI) & (B[:, 2] < TREN)]; do = B[(B[:, 2] > .12) & (B[:, 2] < .8)]; tr = ngoai(do, HS)
    # moi re la mot thuy: cat theo cuc tieu cua ban kinh ngoai o do cao 12-80 cm
    th = np.degrees(np.arctan2(do[:, 1], do[:, 0])) % 360; r = np.hypot(do[:, 0], do[:, 1]); pr = np.array([max(r[np.abs((th-a+180) % 360-180) < 5], default=0) for a in range(0, 360, 4)]); k = np.array([1, 2, 3, 2, 1])/9; ps = sum(w*np.roll(pr, j-2) for j, w in enumerate(k)); m = len(ps)
    day = [i for i in range(m) if ps[i] <= min(ps[(i+j) % m] for j in range(-4, 5)) and ps[i] < ps[(i-1) % m]+1e-9]; day = [i for j, i in enumerate(day) if j == 0 or i-day[j-1] > 3]; tb = np.degrees(np.arctan2(B[:, 1], B[:, 0])) % 360; rb = np.hypot(B[:, 0], B[:, 1]); moi = []
    for a, c in zip(day, day[1:]+[day[0]+m]):
        w = (((tb-a*4) % 360) <= (c-a)*4); R = ps[[i % m for i in range(a, c+1)]].max()
        if R < .95: continue
        moc = [.55, .55+.45*(R-.55), .55+.75*(R-.55), R+.05]
        for p, q in zip(moc, moc[1:]):
            s = w & (rb >= p-.04) & (rb <= q+.04) & (B[:, 2] < (TREN if p < 1 else .9)); s &= B[:, 2] > -.05
            if s.sum() > 15 and B[s, 2].max() > .10: moi.append(B[s])
    ux = []; X2 = []
    for i, q in enumerate(moi): h = hull("UCX_%s_%02d" % (n, len(cu)+i), q[np.unique((q@TIA.T).argmax(0))]); h.data.materials.clear(); ux.append(h); X, Y = mesh_arrays(h.data); X2.append((X, Y)); HS.append(mat_phang(X, Y))
    sa = ngoai(do, HS); HU[n] = X2
    for m_ in list(bpy.data.materials):
        if "." in m_.name and m_ not in list(me.materials): m_.name = "cu_"+m_.name
    f = os.path.join(a16_lib.FBX, n+".fbx"); export([o]+ucu+ux, n); L = nhap(f); a_, b_ = next(x for x in L if not x[0].startswith("UCX")), next(x for x in CU[n] if not x[0].startswith("UCX"))
    KQ[n] = dict(ucx_cu=len(cu), ucx_moi=len(ux), slot=sl, thuy=len(day), luoi_khong_doi=bool(len(a_[1]) == len(b_[1]) and np.abs(a_[1]-b_[1]).max() < 1e-4 and (a_[2] == b_[2]).all()), ucx_trong_fbx=sum(x[0].startswith("UCX") for x in L),
        dinh_goc_nho_ngoai_khoi_hon_8cm_pct=dict(truoc=round(100*float((tr > .08).mean()), 1), sau=round(100*float((sa > .08).mean()), 1)), nho_xa_nhat_m=dict(truoc=round(float(tr.max()), 2), sau=round(float(sa.max()), 2)), ban_kinh_khoi_moi_m=round(max(float(np.hypot(x[:, 0], x[:, 1]).max()) for x, _ in X2), 2)); log(n, KQ[n]); assert KQ[n]["luoi_khong_doi"]
PL = json.load(open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_island.json"), encoding="utf-8")); C1 = np.array(json.load(open(os.path.join(SRC, "a19_path.json"))))[::4, :2]/100; DU = np.vstack([C1]+[a[:2]+(b[:2]-a[:2])*np.linspace(0, 1, max(2, int(np.linalg.norm(b[:2]-a[:2])/.2)))[:, None] for a, b in zip(RP, RP[1:])]); G = []
for e in PL:
    if e["asset"] not in HU: continue
    a = -math.radians(e["yaw"]); c, s = math.cos(a)*e["scale"], math.sin(a)*e["scale"]; X = np.vstack([x for x, _ in HU[e["asset"]]]); W = np.column_stack([X[:, 0]*c-X[:, 1]*s+e["x"]/100, -(X[:, 0]*s+X[:, 1]*c-e["y"]/100)])
    if np.hypot(DU[:, 0]-e["x"]/100, DU[:, 1]-e["y"]/100).min() < 12: G.append((round(float(np.sqrt(((W[:, None]-DU[None])**2).sum(2)).min()), 2), e["asset"], e["x"], e["y"], e["group"]))
G.sort(); KQ["hanh_lang"] = dict(cay_gan=len(G), khoi_moi_gan_tim_duong_nhat_m=G[0][0], khe_ho_capsule_34cm_m=round(G[0][0]-.34, 2), gan_nhat=G[:6]); log(KQ["hanh_lang"]); json.dump(KQ, open(os.path.join(REP, "goc_ucx.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
