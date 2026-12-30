# -*- coding: utf-8 -*-
"""A16: dia hinh 9 manh, da A/B/C + mom da, heightfield, placements cay/da/re va co. Luu Island.blend.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a16_island.py -- [--noexport] ; can ForestKit.blend co truoc."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a16_lib import *
from mathutils.bvhtree import BVHTree
newest = lambda n: next(p for p in (os.path.join(ROOT, "models/moi-truong/bo-tri", n), os.path.join(MOCK, n)) if os.path.exists(p))
NOEXP = "--noexport" in sys.argv; clear(); REP = {}
# ------------------------------------------------------------------ go cua thanh (do kich thuoc that tu FBX)
def castle_mounds():
    import contextlib, io
    sz = {}; out = []
    for e in json.load(open(newest("placements_castle.json"))):
        if "Mound" not in e["asset"] and "mound" not in e["group"].lower(): continue
        n = e["asset"]
        if n not in sz:
            old = set(bpy.data.objects)
            with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "models/moi-truong/fbx/Castle", n+".fbx"))
            new = [o for o in bpy.data.objects if o not in old]; o = next(x for x in new if x.type == 'MESH' and not x.name.startswith("UCX")); V = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]); sz[n] = float(np.percentile(np.hypot(V[:, 0], V[:, 1]), 97))
            for x in new: bpy.data.objects.remove(x)
        out.append((e["x"]/100, e["y"]/100, sz[n]*e["scale"]))
    return out
import a16_lib; a16_lib.MOUNDS[:] = castle_mounds(); REP["go_thanh(x,y,ban_kinh_m)"] = [[round(v, 1) for v in m] for m in a16_lib.MOUNDS]; log("go thanh", REP["go_thanh(x,y,ban_kinh_m)"])
# ------------------------------------------------------------------ luoi dia hinh: cay tu phan can bang, o nho nhat 0,25 m
G0 = .25; L0 = -304.0; NL = int(608/G0)+1
def build_terrain():
    rc = np.arange(0, NL-1, 16); I, J = [a.ravel() for a in np.meshgrid(rc, rc, indexing='ij')]; ctr = lambda I, J, s: np.column_stack([L0+(I+s/2)*G0, L0+(J+s/2)*G0]); F = fields(ctr(I, J, 16)); k = F[3] > -36; I, J = I[k], J[k]; leaves = []
    for s in (16, 8, 4, 2, 1):
        X, Y, r, c, d, g = fields(ctr(I, J, s)); gate = (np.abs(Y) < (8 if s == 8 else 11.5)) & (X < 0); ring = lambda a, b: (r > a) & (r < b) & ~gate; sh = lambda a: np.abs(c-1.5) < a
        if s == 16: sp = (c > -15) | (d < 18)
        elif s == 8: sp = (d < 7.6) | ring(46.4, 64) | sh(10)
        elif s == 4: sp = (d < 3.9) | ring(49.4, 58) | sh(5.6)
        elif s == 2: sp = d < 1.7
        else: sp = np.zeros(len(I), bool)
        leaves.append((s, I[~sp], J[~sp])); I, J = I[sp], J[sp]; q = s//2; I = np.concatenate([I, I+q, I, I+q]); J = np.concatenate([J, J, J+q, J+q])
    occ = np.zeros((NL, NL), bool)
    for s, I, J in leaves:
        for a, b in ((0, 0), (s, 0), (0, s), (s, s)): occ[I+a, J+b] = True
    T, bad = [], 0; vid = lambda a, b: a.astype(np.int64)*NL+b
    for s, I, J in leaves:
        if s == 1: T += [np.column_stack([vid(I, J), vid(I+1, J), vid(I+1, J+1)]), np.column_stack([vid(I, J), vid(I+1, J+1), vid(I, J+1)])]; continue
        q = s//2; m = [occ[I+q, J], occ[I+s, J+q], occ[I+q, J+s], occ[I, J+q]]
        if s >= 4:
            for e in range(s//4, s, s//2): bad += int((occ[I+e, J] | occ[I+s, J+e] | occ[I+e, J+s] | occ[I, J+e]).sum())
        anym = m[0] | m[1] | m[2] | m[3]; a, b = I[~anym], J[~anym]; T += [np.column_stack([vid(a, b), vid(a+s, b), vid(a+s, b+s)]), np.column_stack([vid(a, b), vid(a+s, b+s), vid(a, b+s)])]; C = [(0, 0), (s, 0), (s, s), (0, s)]; M = [(q, 0), (s, q), (q, s), (0, q)]
        for e in range(4):
            c0, c1, mm = C[e], C[(e+1) % 4], M[e]; z = anym & ~m[e]; a, b = I[z], J[z]; T.append(np.column_stack([vid(a+c0[0], b+c0[1]), vid(a+c1[0], b+c1[1]), vid(a+q, b+q)])); z = anym & m[e]; a, b = I[z], J[z]
            T.append(np.column_stack([vid(a+c0[0], b+c0[1]), vid(a+mm[0], b+mm[1]), vid(a+q, b+q)])); T.append(np.column_stack([vid(a+mm[0], b+mm[1]), vid(a+c1[0], b+c1[1]), vid(a+q, b+q)]))
    T = np.vstack(T); ids, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); P = np.column_stack([L0+(ids//NL)*G0, L0+(ids % NL)*G0]); F = fields(P); z = height(P, F); V = np.column_stack([P[:, 0], -P[:, 1], z])
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); fl = n[:, 2] < 0; T[fl] = T[fl][:, ::-1]; N = vnormals(V, T); slope = np.sqrt(1-np.clip(N[:, 2], 0, 1)**2)/np.maximum(N[:, 2], .1); W, U1 = ground_layers(P, F, slope); C = P[T].mean(1); tl = np.clip(((C+304)/(608/3)).astype(int), 0, 2); tid = tl[:, 0]*3+tl[:, 1]; objs = []; tr = []
    for t in range(9):
        u, iv = np.unique(T[tid == t], return_inverse=True); iv = iv.ravel(); nm = "SM_IslandTerrain_%02d" % t; me = mk_mesh(nm, V[u], iv.reshape(-1, 3), np.column_stack([P[u, 1], P[u, 0]])/4., ["M_Ground"], np.zeros(len(iv)//3, int), N[u], W[u], U1[u]); objs.append(add(nm, me, "Terrain")); tr.append(len(iv)//3)
    REP["terrain_tris"] = tr; REP["terrain_total"] = sum(tr); REP["quadtree_2to1_loi"] = bad; REP["z_min_max"] = [round(float(z.min()), 2), round(float(z.max()), 2)]; log("terrain", tr, sum(tr), "2:1 loi", bad, REP["z_min_max"]); return objs, V, T
TERR, TV, TT = build_terrain(); bvh = BVHTree.FromPolygons(TV.tolist(), TT.tolist(), all_triangles=True)
def mz(x, y): return bvh.ray_cast(Vector((x, -y, 60)), Vector((0, 0, -1)))[0].z
# ------------------------------------------------------------------ da: giu dang va UCX cua mock, them the nut
def make_rock(name, seed, dim, cuts, tris, strat=.0, ucx=True, uvm=2.0):
    import bmesh
    rng = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); O = V.copy(); dim = np.array(dim, float)
    if not ucx: V = V*(1+.16*fbm3(V, 1.1, seed, 2))[:, None]
    for i in range(cuts): n = norm(rng.normal(0, 1, 3)); k = rng.uniform(.52, .86); e = V@n-k; V = V-np.where(e > 0, e*.98, 0)[:, None]*n
    q = V; nz = noise(q[:, 0]+q[:, 2]*.7, q[:, 1]-q[:, 2]*.6, .55, seed)+.5*noise(q[:, 0]-q[:, 2], q[:, 1]+q[:, 2], .24, seed+1); V = V*(1+.03*nz)[:, None]*dim/2; V[:, 2] += dim[2]*.14; V = smooth(V, T, 2, .5); N = vnormals(V, T); m = float(dim.mean())
    disp = .030*m*fbm3(V, .55*m, seed+3, 3)+.012*m*fbm3(V, .10*m, seed+5, 3); ax = norm(np.array([.25, .15, 1.]) if strat else rng.normal(0, 1, 3)); h = V@ax+.10*m*fbm3(V, .7*m, seed+9, 2); st = m*(.13 if strat else .24); u = (h/st) % 1; disp -= (.022 if strat else .014)*m*np.exp(-((u-.5)/.09)**2)*(.5+.5*noise3(V, .5*m, seed+11)); 
    if strat: disp += .035*m*(noise3(np.column_stack([np.floor(h/st)*7.3, V[:, 0]*.6, V[:, 1]*.6]), 1., seed+13))
    cr = np.abs(fbm3(V, .62*m, seed+15, 2)); disp -= .030*m*np.exp(-(cr/.035)**2); V = V+N*disp[:, None]; V = smooth(V, T, 1, .3); N = vnormals(V, T); lap = ((smooth(V, T, 16)-V)*N).sum(1); cav = np.clip(lap/(.010*m), -1, 1); VH, NH = V, N; keep = V[T][:, :, 2].max(1) > -.225*dim[2]; T = T[keep]; used, iv = np.unique(T, return_inverse=True); T = iv.reshape(-1, 3); V = V[used]
    V, T = decimate(V, T, tris); ix = nearest3(V, VH); N = norm(.6*NH[ix]+.4*vnormals(V, T)); fn = vnormals(V, T); f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); a = np.abs(f).argmax(1); UV = np.empty((len(T), 3, 2)); W = V[T]/uvm
    for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))): q = a == k; UV[q] = W[q][:, :, [i, j]]+k*.37
    ns = .5*fbm3(V, .9, seed+20, 3); moss = np.clip(.95*N[:, 2]-.12+ns+.25*np.clip(cav[ix], 0, 1)-(.30 if not ucx else .2), 0, 1); me = mk_mesh(name, V, T, UV.reshape(-1, 2), ["M_Stone"], np.zeros(len(T), int), N, np.column_stack([moss, np.clip(cav[ix], 0, 1)*.8, np.clip(.5+.8*fbm3(V, 1.3, seed+30, 2), 0, 1), np.zeros(len(V))]), corner_uv=True); obs = [add(name, me)]
    if ucx: obs += [hull("UCX_%s_%02d" % (name, i), u) for i, u in enumerate(mock_ucx(name))]
    else: dirs = np.array([[math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)] for b in (-.5, 0, .4, .9) for a in np.arange(10)/10*6.283]+[[0, 0, 1]]); obs.append(hull("UCX_%s_00" % name, V[np.unique((V@dirs.T).argmax(0))]*.97))
    REP.setdefault("rocks", {})[name] = dict(tris=len(T), size=[round(float(x), 2) for x in np.ptp(V, 0)]); log(name, REP["rocks"][name]); return obs
KIT = {"SM_Rock_A": make_rock("SM_Rock_A", 3, (1.9, 1.5, 1.7), 16, 9000), "SM_Rock_B": make_rock("SM_Rock_B", 8, (3.8, 2.6, 2.9), 18, 14000), "SM_Rock_C": make_rock("SM_Rock_C", 14, (1.0, .85, .75), 13, 5000),
       "SM_Outcrop_A": make_rock("SM_Outcrop_A", 21, (7.0, 4.6, 2.6), 14, 24000, 1., False, 2.6), "SM_Outcrop_B": make_rock("SM_Outcrop_B", 33, (4.6, 3.8, 3.6), 16, 20000, 1., False, 2.6)}
# ------------------------------------------------------------------ heightfield
g = np.arange(-300, 301, 2.0); GX, GY = np.meshgrid(g, g); 
def mesh_z(P):  # lay mau dung luoi SM_IslandTerrain se xuat; ngoai luoi (bien sau) dung cong thuc
    P = np.asarray(P, float); z = np.empty(len(P)); D = Vector((0, 0, -1))
    for i, (x, y) in enumerate(P): h = bvh.ray_cast(Vector((x, -y, 60)), D)[0]; z[i] = h.z if h is not None else np.nan
    m = np.isnan(z); z[m] = height(P[m]) if m.any() else 0; return z
hf = mesh_z(np.column_stack([GX.ravel(), GY.ravel()]))
HF = dict(units="cm", axes="UE: X bac, Y dong", origin_x=-30000, origin_y=-30000, step=200, nx=len(g), ny=len(g), order="z[iy*nx+ix], x=origin_x+ix*step, y=origin_y+iy*step, noi suy song tuyen tinh", source="lay mau tu luoi SM_IslandTerrain_00..08", z=[round(v*100, 1) for v in hf.tolist()])
if not NOEXP: json.dump(HF, open(os.path.join(ROOT, "models/moi-truong/bo-tri/heightfield.json"), "w"))
g1 = np.arange(-300, 300.1, .5)
if '--hf50' in sys.argv:  # ban min 0,5 m cho vung go da va duong (numpy, tuy chon)
    A, B = np.meshgrid(g1, g1); P_ = np.column_stack([A.ravel(), B.ravel()]); Z = mesh_z(P_); np.savez_compressed(os.path.join(ROOT, "models/moi-truong/bo-tri/heightfield_50cm.npz"), z_cm=(Z*100).round(1).astype(np.float32).reshape(len(g1), -1), origin_cm=np.array([-30000, -30000]), step_cm=np.array([50]))
log("heightfield")
# ------------------------------------------------------------------ kho cay
with bpy.data.libraries.load(os.path.join(BLD, "ForestKit.blend"), link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith(("SM_", "UCX_"))]
for o in bpy.data.objects:
    if not o.users_collection: col("Kit").objects.link(o)
ME = lambda n: bpy.data.objects[n].data
_vc = {}
def verts(n):
    if n not in _vc: o = bpy.data.objects[n]; v = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get("co", v); _vc[n] = v.reshape(-1, 3)
    return _vc[n]
# ------------------------------------------------------------------ placements: giu vi tri mock, tha lai cao do
rng = np.random.default_rng(SEED+5); PL = json.load(open(os.path.join(MOCK, "placements_island.json"))); P01, P10, P14 = RP[0], RP[9], RP[13]
def ground(x, y, r=.5, sink=.05): q = np.array([[x, y], [x+r, y], [x-r, y], [x, y+r], [x, y-r]]); return float(height(q).min())-sink
# hai cay khung: cho dat chon bang a16_sight.py --search de tu P10 cong va hai thap khong bi canh, la, than che
FRAME = [("SM_Tree_A", -70.1, -53.6, 160., 1.2), ("SM_Tree_C", -76.6, -32.8, 200., 1.2)]
fr = [e for e in PL if e["group"] == "frame"]
for e, (a, x, y, w, s) in zip(fr, FRAME): e.update(asset=a, x=round(x*100, 1), y=round(y*100, 1), yaw=w, scale=s)
for e in PL:
    x, y = e["x"]/100, e["y"]/100; R = {"SM_Rock_A": 1., "SM_Rock_B": 2., "SM_Rock_C": .55}.get(e["asset"])
    e["z"] = round(100*(ground(x, y, .6*R*e["scale"], .17*R*e["scale"]) if R else ground(x, y, *(.5, .05) if "Tree" in e["asset"] else (.7, .03))), 1)
def dist_path(P): return nearest(np.atleast_2d(P), BOTH)[0]
def obst(): return np.array([[e["x"]/100, e["y"]/100, {"Tree": 1.1, "Root": .2, "Rock": 1.2, "Outc": 2.6}[e["asset"][3:7]]*e["scale"]] for e in PL])
CAS = [e for e in json.load(open(newest("placements_castle.json"))) if e["asset"] != "SM_Ivy"]; MD = np.array(a16_lib.MOUNDS+[(999, 999, 0)]); CP = np.array([[e["x"]/100, e["y"]/100] for e in CAS]); WP = np.array([[e["x"]/100, e["y"]/100] for e in json.load(open(newest("placements_weapons.json")))])
RAD = {"SM_Outcrop_A": 3.6, "SM_Outcrop_B": 2.4, "SM_Rock_A": 1., "SM_Rock_B": 2., "SM_Rock_C": .55}
def scatter(n, box, pred, grp, names, p, smin, smax, sinkf, over=.55, tries=40000):
    P = np.column_stack([rng.uniform(box[0], box[1], tries), rng.uniform(box[2], box[3], tries)]); F = fields(P); dp = dist_path(P); ok = pred(*F) & (dp > 3.6); k = 0
    for (x, y), dd in zip(P[ok], dp[ok]):
        if k >= n: break
        a = str(rng.choice(names, p=p)); s = rng.uniform(smin, smax); R = RAD[a]*s; O = obst()
        if dd < 3.3+R or math.hypot(x-P14[0], y-P14[1]) < 9+R or np.hypot(*(WP-[x, y]).T).min() < R+.5 or np.hypot(*(CP-[x, y]).T).min() < R+1.2 or (np.hypot(MD[:, 0]-x, MD[:, 1]-y) < MD[:, 2]+R+.3).any() or (np.hypot(O[:, 0]-x, O[:, 1]-y) < over*(O[:, 2]+R)).any(): continue
        PL.append(dict(asset=a, x=round(x*100, 1), y=round(y*100, 1), z=round(100*ground(x, y, .5*R, sinkf*R), 1), yaw=round(rng.uniform(0, 360), 1), pitch=0, roll=0, scale=round(s, 3), group=grp, collide=True)); k += 1
    return k
gate = lambda X, Y: (X < 0) & (np.abs(Y) < 9.5); mk = lambda X, Y, r, c, d, g: crag_mask(X, Y, r, d) > .35
n1 = scatter(34, (-66, 66, -66, 66), lambda X, Y, r, c, d, g: (r > 49.8) & (r < 58) & ~gate(X, Y) & (ridged(X+.6*Y, Y-.5*X, 7, 62) > -.1), "mound", ["SM_Outcrop_A", "SM_Outcrop_B", "SM_Rock_B"], [.40, .38, .22], .60, 1.12, .07)
n2 = scatter(110, (-66, 66, -66, 66), lambda X, Y, r, c, d, g: (r > 49) & (r < 63) & ~gate(X, Y), "mound", ["SM_Rock_A", "SM_Rock_B", "SM_Rock_C"], [.45, .25, .30], .55, 1.3, .16)
n3 = scatter(12, (-200, -130, -205, -140), lambda X, Y, r, c, d, g: (c > -7) & (c < 6) & (np.hypot(X-P01[0], Y-P01[1]) > 7), "shore", ["SM_Outcrop_A", "SM_Outcrop_B"], [.6, .4], .55, 1., .25)
n4 = scatter(46, (-262, 262, -262, 262), lambda X, Y, r, c, d, g: (c > -7) & (c < 5), "shore", ["SM_Outcrop_A", "SM_Outcrop_B", "SM_Rock_B"], [.5, .3, .2], .7, 1.35, .25)
REP["them_da"] = [n1, n2, n3, n4]; log("them da", REP["them_da"])
def M4(e): return Matrix.Translation((e["x"]/100, -e["y"]/100, e["z"]/100)) @ Matrix.Rotation(-math.radians(e["yaw"]), 4, 'Z') @ Matrix.Scale(e["scale"], 4)
def world(e, n=None): V = verts(n or e["asset"]); a = -math.radians(e["yaw"]); c, s = math.cos(a)*e["scale"], math.sin(a)*e["scale"]; return np.column_stack([V[:, 0]*c-V[:, 1]*s+e["x"]/100, V[:, 0]*s+V[:, 1]*c-e["y"]/100, V[:, 2]*e["scale"]+e["z"]/100])
# canh, la khong thap hon 2,6 m tren loi di: xoay cay truoc, het cach moi nang/thu nho
PT = np.column_stack([PATH[:, 0], PATH[:, 1]])[::2]; PZ = PATH[::2, 2]
def low_hit(e):
    V = world(e); V = V[::2]; q = np.column_stack([V[:, 0], -V[:, 1]]); m = np.abs(q-[e["x"]/100, e["y"]/100]).max(1) > 1.; q, z = q[m], V[m, 2]; near = np.hypot(*(PT-[e["x"]/100, e["y"]/100]).T) < 16
    if not near.any(): return 0
    d, j = nearest(q, PT[near]); return int(((d < 1.7) & (z < PZ[near][j]+2.65) & (z > PZ[near][j]+.06)).sum())
rot = 0; still = []
for e in PL:
    if "Tree" not in e["asset"] or dist_path([[e["x"]/100, e["y"]/100]])[0] > 12: continue
    h0 = low_hit(e); y0 = e["yaw"]
    if not h0: continue
    best = (h0, y0)
    for k in range(1, 12):
        e["yaw"] = round((y0+k*30) % 360, 1); h = low_hit(e)
        if h < best[0]: best = (h, e["yaw"])
        if h == 0: break
    e["yaw"] = best[1]; rot += 1
    if best[0]: still.append([e["asset"], e["x"], e["y"], best[0], e["group"]])
REP["cay_xoay_tranh_duong"] = rot; REP["canh_thap_con_lai"] = still; log("xoay", rot, "con canh thap", still[:12])
# ha them neu mep day (da ho day) hoac dau re/day than nho khoi dat ben doc
adj = {}
def edge_low(n):
    if n in _vc and ("low", n) in _vc: return _vc["low", n]
    V = verts(n); r = np.hypot(V[:, 0], V[:, 1])
    if "Tree" in n: m = ((r < 1.3) & (V[:, 2] < -.35)) | ((r > 1.8) & (r < 4.2) & (V[:, 2] < -.20))
    else: me = ME(n); _, T = mesh_arrays(me); e = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, ct = np.unique(e[:, 0].astype(np.int64)*len(V)+e[:, 1], return_counts=True); u = u[ct == 1]; m = np.zeros(len(V), bool); m[u//len(V)] = True; m[u % len(V)] = True
    m = m if m.any() else V[:, 2] < V[:, 2].min()+.10*np.ptp(V[:, 2]); q = V[m]; _vc["low", n] = q[::max(1, len(q)//220)]; return _vc["low", n]
E_ = [e for e in PL if e["asset"][3:7] in ("Tree", "Rock", "Outc")]; W_ = []
for e in E_: a = -math.radians(e["yaw"]); V = edge_low(e["asset"]); c, s = math.cos(a)*e["scale"], math.sin(a)*e["scale"]; W_.append(np.column_stack([V[:, 0]*c-V[:, 1]*s+e["x"]/100, V[:, 0]*s+V[:, 1]*c-e["y"]/100, V[:, 2]*e["scale"]+e["z"]/100]))
A_ = np.vstack(W_); gz_ = np.array([mz(p[0], -p[1]) if bvh.ray_cast(Vector((p[0], p[1], 60)), Vector((0, 0, -1)))[0] else -9 for p in A_]); k = 0
for e, w in zip(E_, W_):
    g_ = float((w[:, 2]-gz_[k:k+len(w)]).max()); k += len(w); t = e["asset"][3:7]
    if g_ > -.03: dz = min(g_+.03, .60 if t == "Tree" else 1.5); e["z"] = round(e["z"]-dz*100, 1); q = adj.setdefault(t, [0, 0., 0.]); q[0] += 1; q[1] = max(q[1], round(dz, 2)); q[2] = max(q[2], round(g_+.03-dz, 2))
REP["ha_them(so,max_m,con_ho_m)"] = adj; log("ha them", adj)
# ------------------------------------------------------------------ co
GR = []; OB = obst(); OB = OB[OB[:, 2] > .3]
def thin(P, s): k = np.floor(P/s).astype(int); _, u = np.unique(k[:, 0]*10007+k[:, 1], return_index=True); return np.sort(u)
def putg(Q, names, smin, smax, grp, yawf, rs=.35):
    z = np.minimum.reduce([height(Q+np.array(o)*rs) for o in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]); s = rng.uniform(smin, smax, len(Q))
    for (x, y), zz, n, sc in zip(Q, z, names, s): GR.append(dict(asset=n, x=round(x*100, 1), y=round(y*100, 1), z=round(zz*100-1.5, 1), yaw=round(float(yawf(n)) % 360, 1), pitch=0, roll=0, scale=round(float(sc), 3), group=grp, collide=False))
yawf = lambda n: rng.normal(128, 24) if n[-1] in "BC" and "Grass" in n else rng.uniform(0, 360)
P = rng.uniform(-114, 114, (260000, 2)); P = P[thin(P, .74)]; F = fields(P); X, Y, r, c, _, gg = F; d = dist_path(P); d14 = np.hypot(X-P14[0], Y-P14[1]); co = castle_out(X, Y); d10 = np.hypot(X-P10[0], Y-P10[1]); n14, n6, n25 = noise(X, Y, 14, 111), noise(X, Y, 5.5, 112), noise(X, Y, 2.5, 113); cm = crag_mask(X, Y, r, d); near = np.minimum(d, d10)
dens = (.50+.50*np.exp(-np.maximum(near-8, 0)/16))*(1-.70*cm)*np.where(r < 50, .30, 1)*np.clip(.78+.55*n6+.30*n25, .12, 1); edge = 1.45+.45*n25
O, j = nearest(P, OB[:, :2]); ok = (r < gg+3) & (co > 1.6) & (d > edge) & (d14 > 6.4) & ~((X < 0) & (np.abs(Y) < 6.5) & (r < 46)) & (O > OB[j, 2]*.85) & (rng.random(len(P)) < dens); K = np.where(ok)[0]; t = n14+.45*n6; near_p = np.minimum(d[K]-1.5, d14[K]-6.4); u = rng.random(len(K)); nm = np.where((near_p < 1.0+.7*n25[K]) | (r[K] < 50), np.where(u < .82, "SM_Grass_A", "SM_Grass_C"), np.where(t[K] > .22, np.where(u < .66, "SM_Grass_B", np.where(u < .86, "SM_Grass_C", "SM_Grass_A")), np.where(t[K] < -.22, np.where(u < .62, "SM_Grass_A", np.where(u < .86, "SM_Grass_C", "SM_Grass_B")), np.where(u < .48, "SM_Grass_C", np.where(u < .78, "SM_Grass_B", "SM_Grass_A")))))
putg(P[K], nm, np.where(near_p < 1.2, .65, .85), np.where(near_p < 1.2, .95, 1.35), "glade", yawf); nG = len(GR)
Q = rng.uniform(-240, 240, (700000, 2)); fd = dist_path(Q); q = (fd < 20); Q, fd = Q[q], fd[q]; X, Y, r, c, _, gg = fields(Q); n6, n25 = noise(X, Y, 6, 121), noise(X, Y, 2.4, 122); O, j = nearest(Q, OB[:, :2]); ok = (fd > 1.5+.4*n25) & (r > gg+1.5) & (c > 11) & (O > OB[j, 2]*.8) & (rng.random(len(Q)) < 1.5*np.exp(-np.maximum(fd-1.6, 0)/7.5)*np.clip(.62+1.0*n6+.4*n25, .05, 1)); K = np.where(ok)[0]; K = K[thin(Q[K], .62)]; u = rng.random(len(K)); nm = np.where(u < .60, "SM_Grass_A", np.where(u < .73, "SM_Grass_C", np.where(u < .93, "SM_Fern_A", "SM_Bush_A"))); putg(Q[K], nm, .7, 1.2, "forest_path", yawf); nF = len(GR)-nG
# duong xi va bui do quanh goc cay, da o bia rung va ven duong; bui thua giua dong
TR = np.array([[e["x"]/100, e["y"]/100, e["scale"]] for e in PL if "Tree" in e["asset"]]); td = dist_path(TR[:, :2]); TR = TR[td < 24]; S = []
for x, y, s in TR:
    for _ in range(int(rng.integers(3, 8))): a = rng.uniform(0, 6.283); q = rng.uniform(1.0, 3.2)*s; S.append((x+q*math.cos(a), y+q*math.sin(a)))
for x, y, _, _, s in [(f[1], f[2], 0, 0, f[4]) for f in FRAME]:
    for _ in range(16): a = rng.uniform(0, 6.283); q = rng.uniform(1.2, 3.4)*s; S.append((x+q*math.cos(a), y+q*math.sin(a)))
S = np.array(S); S = S[thin(S, .7)]; S = S[(dist_path(S) > 2.0) & (np.hypot(S[:, 0]-P14[0], S[:, 1]-P14[1]) > 7)]; u = rng.random(len(S)); putg(S, np.where(u < .62, "SM_Fern_A", "SM_Bush_A"), .65, 1.25, "tree_base", yawf); nT = len(GR)-nG-nF
B = rng.uniform(-96, 96, (3000, 2)); X, Y, r, c, _, gg = fields(B); O, j = nearest(B, OB[:, :2]); ok = (r > 51) & (r < gg) & (dist_path(B) > 3) & (np.hypot(X-P14[0], Y-P14[1]) > 8) & (noise(X, Y, 11, 131) > .35) & (O > OB[j, 2]); B = B[ok][:150]; putg(B, np.where(rng.random(len(B)) < .55, "SM_Fern_A", "SM_Bush_A"), .8, 1.5, "glade_shrub", yawf); nB = len(GR)-nG-nF-nT
A14 = rng.uniform(0, 6.283, 110); R14 = 6.3*np.sqrt(rng.uniform(.03, 1, 110)); I = np.column_stack([P14[0]+R14*np.cos(A14), P14[1]+R14*np.sin(A14)]); I = I[dist_path(I) > 1.7]; I = I[thin(I, .9)]; putg(I, np.full(len(I), "SM_Grass_A"), .45, .7, "p14_ring", yawf)
cnt = {}; [cnt.__setitem__(e["asset"], cnt.get(e["asset"], 0)+1) for e in PL+GR]; tri = lambda n: len(ME(n).polygons); REP["counts"] = cnt; REP["grass_groups"] = dict(glade=nG, forest_path=nF, tree_base=nT, glade_shrub=nB, p14=len(I)); REP["tris_unit"] = {n: [tri(n+s) if n+s in bpy.data.objects else None for s in ("", "_LOD1", "_LOD2")] for n in cnt}
REP["tris_total_LOD0"] = dict(co=sum(tri(e["asset"]) for e in GR), cay=sum(tri(e["asset"]) for e in PL if "Tree" in e["asset"]), re=sum(tri(e["asset"]) for e in PL if "Root" in e["asset"]), da=sum(tri(e["asset"]) for e in PL if e["asset"][3:7] in ("Rock", "Outc")), dia_hinh=REP["terrain_total"]); log(REP["counts"], REP["grass_groups"], REP["tris_total_LOD0"])
if not NOEXP: json.dump(PL, open(os.path.join(SRC, "a16_island_base.json"), "w"), indent=0); json.dump(PL, open(os.path.join(ROOT, "models/moi-truong/bo-tri/placements_island.json"), "w"), indent=0); json.dump(GR, open(os.path.join(SRC, "a16_grass_base.json"), "w"), indent=0); json.dump([[round(float(v), 3) for v in p] for p in BOTH[::2]], open(os.path.join(SRC, "a16_path.json"), "w")); import a16_grassclear; REP["co_ha_quanh_vu_khi"] = a16_grassclear.main()
json.dump(REP, open(os.path.join(R16, "build.json"), "w"), indent=1)
if not NOEXP:
    for n, o in KIT.items(): export(o, n)
    for o in TERR: export([o], o.name)
    log("xuat xong")
for e in PL: o = bpy.data.objects.new("i_"+e["asset"], ME(e["asset"])); o.matrix_world = M4(e); col("Placed").objects.link(o)
bpy.context.view_layer.layer_collection.children["Kit"].exclude = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLD, "Island.blend"), compress=True); log("luu Island.blend")
