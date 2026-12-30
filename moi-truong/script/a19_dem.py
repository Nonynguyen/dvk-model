"""A19: dem vu khi KHAC NHAU nhin thay khi di P11-P15, theo bo rai va co CUOI CUNG (placements_grass.json da ha co), CPU.
blender -b --factory-startup --disable-autoexec -P a19_dem.py -- <thu muc ra> [--place f] [--grass f]
Hai phep dem: (1) mat 185 cm, nhin quanh 360 do; (2) camera choi (cao 0,6 m tren tam than, lui 3 m, FOV ngang 75) huong theo loi di va +-60 do."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os, json, math; sys.dont_write_bytecode = True
A0 = sys.argv[sys.argv.index("--")+1:]; OUT = A0[0]; HERE = DVK+"/models/moi-truong/script/"
g_ = A0[A0.index("--grass")+1] if "--grass" in A0 else DVK+"/models/moi-truong/bo-tri/placements_grass.json"
sys.argv = sys.argv[:sys.argv.index("--")]+["--", OUT, "canh", "--grass", g_]+(["--place", A0[A0.index("--place")+1]] if "--place" in A0 else [])
MA_ = open(HERE+"a19_check.py", encoding="utf-8").read(); MA_ = MA_[:MA_.index("if \"count\" in views:")]
exec(compile(MA_, "a19_check", "exec"))
sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.render.use_persistent_data = True
def dem():
    # nhu count_visible() cua a19_check nhung mat dat theo P11..P15 va tra ve ca phuong vi
    global E_, res, PX
    src_ = MA_[MA_.index("def count_visible():"):MA_.index('    seen = (res[0]')]
    a = src_.index("    E = [(R[9][0]"); b_ = src_.index("    res = np.zeros"); src_ = src_[:a]+"    E = EE\n"+src_[b_:]+"    return res\n"
    d = dict(globals()); exec(compile(src_, "dem", "exec"), d); return d["count_visible"]()
EE = []; doan = []
for i, (a, b2) in enumerate(zip(R[10:14], R[11:15])):
    n = max(1, round(math.hypot(b2[0]-a[0], b2[1]-a[1])/300)); EE += [(a[0]+(b2[0]-a[0])*k/n, a[1]+(b2[1]-a[1])*k/n) for k in range(n)]; doan += [(i, math.degrees(math.atan2(b2[1]-a[1], b2[0]-a[0])))]*n
EE.append(R[14]); doan.append((3, doan[-1][1])); r = dem()
seen = (r[0] >= .4*r[1]) & (r[0] >= 40); vk = np.array([p["asset"] != N[4] for p in P]); az = np.array([[math.degrees(math.atan2(p["y"]-y, p["x"]-x)) for p in P] for x, y in EE]); kc = np.array([[math.hypot(p["y"]-y, p["x"]-x)/100 for p in P] for x, y in EE])
lech = np.abs((az-np.array([q[1] for q in doan])[:, None]+180) % 360-180); T = seen & (lech <= 37.5); T60 = seen & (lech <= 97.5); gan = seen & (kc <= 40)
def quat(i, f=75, gh=None):
    m = seen[i] & vk & ((kc[i] <= gh) if gh else True); return max(((int((m & (np.abs((az[i]-y+180) % 360-180) <= f/2)).sum()), y) for y in range(0, 360, 5)))
iP = {"P11": 0}; [iP.setdefault("P%d" % (11+q[0]), i) for i, q in enumerate(doan)]; iP["P15"] = len(EE)-1
K_ = dict(so_mat=len(EE), vu_khi_tong=int(vk.sum()), coc_tong=int((~vk).sum()), khac_nhau_360=int((seen.any(0) & vk).sum()), khac_nhau_360_trong_40m=int((gan.any(0) & vk).sum()), khac_nhau_huong_di_FOV75=int((T.any(0) & vk).sum()), khac_nhau_huong_di_quay_dau_60=int((T60.any(0) & vk).sum()), coc_khac_nhau_360=int((seen.any(0) & ~vk).sum()),
    tai_diem={k: dict(quanh_360=int((seen[i] & vk).sum()), quanh_360_trong_40m=int((gan[i] & vk).sum()), khung_75_tot_nhat=quat(i), khung_75_trong_40m=quat(i, 75, 40)) for k, i in iP.items()},
    khong_thay=[(k, P[k]["asset"][8:], P[k]["group"], P[k]["x"], P[k]["y"], int(r[0, :, k].max()), round(float((r[0, :, k]/np.maximum(r[1, :, k], 1)).max()), 2), round(float(kc[:, k].min()), 1)) for k in np.where(~seen.any(0))[0]],
    gan_nhat_m_theo_mon={k: round(float(kc[:, k].min()), 1) for k in range(len(P))}, tung_mat=[(round(x), round(y), int((seen[i] & vk).sum())) for i, (x, y) in enumerate(EE)])
np.save(OUT+"/dem_px.npy", r); K_ = json.loads(json.dumps(K_, default=lambda v: v.item()))
json.dump(K_, open(OUT+"/dem_P11_P15.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); np.save(OUT+"/dem_px.npy", r); print("DEM", json.dumps({k: v for k, v in K_.items() if k != "gan_nhat_m_theo_mon"}, ensure_ascii=False))
