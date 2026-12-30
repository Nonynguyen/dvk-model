# A17 kiem ban giai doan 2, phat trien tu mock_castle_check.py: nhap LAI tung FBX, dung canh TU placements_castle.json bang ma tran xoay cua UE, do, ray cast, render.
#   blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P mock_castle_check.py -- [ten goc nhin...|none]
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, math, os, sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
ROOT = DVK
FB = os.path.join(ROOT, 'models/moi-truong/fbx/Castle'); REP = os.path.join(ROOT, 'kit', 'reports', 'A17', '01')
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
PL = json.load(open(os.path.join(ROOT, 'models/moi-truong/bo-tri/placements_castle.json')))
kit = {}; out = {'kit': {}, 'checks': {}}
for f in sorted(os.listdir(FB)):
    if not f.endswith('.fbx'): continue
    n = f[:-4]; before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(FB, f), colors_type='LINEAR'); new = [o for o in bpy.data.objects if o not in before]
    vis = [o for o in new if o.name == n]; ux = [o for o in new if o.name.startswith('UCX_'+n+'_')]; assert len(vis) == 1 and len(vis)+len(ux) == len(new), (n, [o.name for o in new])
    bpy.context.view_layer.update()
    for o in new: o.data.transform(o.matrix_world); o.matrix_world = Matrix()
    me = vis[0].data; me.calc_loop_triangles(); co = [v.co for v in me.vertices]
    lo = [min(c[i] for c in co) for i in range(3)]; hi = [max(c[i] for c in co) for i in range(3)]
    conv = True
    for u in ux:                                   # loi that khong
        for p in u.data.polygons:
            c = p.center
            if any((v.co-c).dot(p.normal) > .002 for v in u.data.vertices): conv = False
    kit[n] = (me, [u.data for u in ux]); out['kit'][n] = dict(min=[round(x, 3) for x in lo], max=[round(x, 3) for x in hi], size=[round(b-a, 3) for a, b in zip(lo, hi)], tris=len(me.loop_triangles), ucx=len(ux), ucx_convex=conv, uv=len(me.uv_layers), color=[c.name for c in me.color_attributes], slots=[m.name for m in me.materials])
    print('FBX', n, out['kit'][n])
    for o in new: bpy.data.objects.remove(o)
for m in bpy.data.materials:
    m.name = m.name.split('.')[0] if m.name.split('.')[0] not in bpy.data.materials else m.name
F = Matrix.Diagonal((1, -1, 1, 1))
def ue_matrix(p):
    """FRotationMatrix cua UE -> he Blender"""
    P, Y, R = [math.radians(p[k]) for k in ('pitch', 'yaw', 'roll')]; sp, cp, sy, cy, sr, cr = math.sin(P), math.cos(P), math.sin(Y), math.cos(Y), math.sin(R), math.cos(R)
    X = (cp*cy, cp*sy, sp); Yv = (sr*sp*cy-cr*sy, sr*sp*sy+cr*cy, -sr*cp); Z = (-(cr*sp*cy+sr*sy), cy*sr-cr*sp*sy, cr*cp)
    M = Matrix((X, Yv, Z)).transposed().to_4x4(); U = Matrix.Translation(Vector((p['x'], p['y'], p['z']))/100) @ M @ Matrix.Diagonal((p['scale'],)*3+(1,))
    return F @ U @ F
def bvh(kind):
    V, T, own = [], [], []
    for i, p in enumerate(PL):
        M = ue_matrix(p)
        for me in ([kit[p['asset']][0]] if kind == 'vis' else (kit[p['asset']][1] if p['collide'] else [])):
            b = len(V); V += [M @ v.co for v in me.vertices]; T += [tuple(b+k for k in q.vertices) for q in me.polygons]; own += [i]*len(me.polygons)
    return BVHTree.FromPolygons(V, T), own, V
COL, cown, _ = bvh('ucx'); VIS, vown, VV = bvh('vis')
W = lambda x, E, h: Vector((x, -E, 12+h))                    # met: x=bac, E=dong, h tren nen 1200
rng = lambda a, b, s: [a+i*s for i in range(int(round((b-a)/s))+1)]
def seg(T, own, a, b):
    d = b-a; h = T.ray_cast(a, d.normalized(), d.length); return None if h[0] is None else (h[0], PL[own[h[2]]]['asset'], own[h[2]])
C = out['checks']
import numpy as np
HF = json.load(open(os.path.join(ROOT, 'models/ban-tho/xuat/heightfield.json'))); HZ = np.array(HF['z'], float).reshape(HF['ny'], HF['nx']); q_ = os.path.join(ROOT, 'models/moi-truong/bo-tri/heightfield.json')
if os.path.exists(q_): HZ = np.minimum(HZ, np.array(json.load(open(q_))['z'], float).reshape(HZ.shape))     # chat hon: mat thap nhat cua mock va ban Dao
def gz(x, y):                                               # met Blender -> met
    u = np.clip((x*100-HF['origin_x'])/HF['step'], 0, HF['nx']-1.001); v = np.clip((-y*100-HF['origin_y'])/HF['step'], 0, HF['ny']-1.001); i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return ((HZ[j, i]*(1-a)+HZ[j, i+1]*a)*(1-b)+(HZ[j+1, i]*(1-a)+HZ[j+1, i+1]*a)*b)/100
def comps(me):
    n = len(me.vertices); e = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); lab = np.arange(n)
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); l2 = lab.copy(); np.minimum.at(l2, e[:, 0], m); np.minimum.at(l2, e[:, 1], m); l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    return np.unique(lab, return_inverse=True)[1]
def EXTRA():
    """1) manh lo lung  2) capsule P16-P18"""
    fl = []; tot = 0; kc = {}
    allT = VIS
    for n, (me, _) in kit.items():
        if n == 'SM_Ivy': continue
        co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lab = comps(me); k = lab.max()+1; T = np.array([p.vertices[:] for p in me.polygons]); tl = lab[T[:, 0]]
        order = np.argsort(tl); cut = np.searchsorted(tl[order], np.arange(k+1)); tr = [BVHTree.FromPolygons([Vector(c) for c in co], T[order[cut[i]:cut[i+1]]].tolist()) for i in range(k)]
        lo = np.array([co[lab == i].min(0) for i in range(k)]); hi = np.array([co[lab == i].max(0) for i in range(k)]); adj = [[] for _ in range(k)]
        for i in range(k):                                   # cham nhau trong cung mo-dun
            c = np.nonzero((lo <= hi[i]+.01).all(1) & (hi >= lo[i]-.01).all(1))[0]
            for j in c[c > i]:
                if tr[i].overlap(tr[j]): adj[i].append(j); adj[j].append(i)
        kc[n] = (co, lab, k, lo, hi, adj)
    for q, p in enumerate(PL):
        if p['asset'] == 'SM_Ivy': continue
        co, lab, k, lo, hi, adj = kc[p['asset']]; M = np.array(ue_matrix(p)); w = co@M[:3, :3].T+M[:3, 3]; d = w[:, 2]-gz(w[:, 0], w[:, 1]); mn = np.full(k, 9e9); np.minimum.at(mn, lab, d); ok = mn <= .02; tot += k
        if p['asset'].startswith(('SM_Wall', 'SM_Gate', 'SM_Tower', 'SM_Steps')): ok[:] = ok | False
        st = list(np.nonzero(ok)[0])
        def flood(st):
            while st:
                for j in adj[st.pop()]:
                    if not ok[j]: ok[j] = True; st.append(j)
        flood(st)
        for i in np.nonzero(~ok)[0]:                         # tua len mo-dun khac?
            if ok[i]: continue
            c = w[lab == i]; g = Vector(c.mean(0)); hit = False
            for v in c[::max(1, len(c)//24)]:
                r = allT.find_nearest_range(Vector(v), .06)
                if any(vown[h[2]] != q for h in r): hit = True; break
            if hit: ok[i] = True; flood([i])
        for i in np.nonzero(~ok)[0]: c = w[lab == i]; fl.append((p['asset'], q, [round(float(z), 2) for z in c.mean(0)], round(float(mn[i]), 2), len(c)))
    C['floating_pieces'] = dict(pieces_checked=int(tot), floating=len(fl), by_asset={a: sum(z[0] == a for z in fl) for a in sorted(set(z[0] for z in fl))}, max_gap_m=max([z[3] for z in fl], default=0), first=sorted(fl, key=lambda z: -z[3])[:40])
    pts = [(-46, 18), (-40, 0), (-26, 0)]; col = []; vis = []; dm = 9; dv = 9                                            # capsule r 40, cao 190
    for (ax, ay), (cx, cy) in zip(pts, pts[1:]):
        L = math.hypot(cx-ax, cy-ay)
        for s in rng(0, L, .1):
            x, E = ax+(cx-ax)*s/L, ay+(cy-ay)*s/L; b = 12.0 if x > -46.0 else 11.0; z0 = float(gz(np.array([x]), np.array([-E]))[0])
            for h in rng(.45, 1.5, .15):
                P = Vector((x, -E, z0+h)); a = COL.find_nearest(P); v = VIS.find_nearest(P)
                if a[3] is not None: dm = min(dm, a[3]); a[3] < .4 and col.append((round(x, 1), round(E, 1), PL[cown[a[2]]]['asset']))
                if v[3] is not None: dv = min(dv, v[3]); v[3] < .4 and vis.append((round(x, 1), round(E, 1), PL[vown[v[2]]]['asset']))
    C['capsule_r40_h190_P16_P17_P18'] = dict(ucx_hits=len(col), visual_hits=len(vis), min_clear_ucx_m=round(dm, 2), min_clear_visual_m=round(dv, 2), first=col[:3]+vis[:3])
bad = [];  n = 0
for T, own, tag in ((COL, cown, 'ucx'), (VIS, vown, 'vis')):
    for E in rng(-1.5, 1.5, .1):
        for h in rng(.2, 2.1, .1):
            n += 1; q = seg(T, own, W(-40, E, h), W(-26, E, h)); bad += [(tag, round(E, 1), round(h, 1), q[1])] if q else []
    for x in rng(-40, -26, .1):                                  # quet ngang de bat khoi mong/khoi bao trum
        for h in (.2, .9, 1.5, 2.1): n += 1; q = seg(T, own, W(x, -1.5, h), W(x, 1.5, h)); bad += [(tag, 'x', round(x, 1), h, q[1])] if q else []
C['corridor_3m_-4000_to_-2600'] = dict(rays=n, blocked=len(bad), first=bad[:5])
def clear_poly(pts, half):
    b = []
    for (ax, ay), (cx, cy) in zip(pts, pts[1:]):
        L = math.hypot(cx-ax, cy-ay); nx, ny = -(cy-ay)/L, (cx-ax)/L
        for o in rng(-half, half, .25):
            for h in (.3, 1.0, 1.8):
                q = seg(COL, cown, W(ax+nx*o, ay+ny*o, h), W(cx+nx*o, cy+ny*o, h)); b += [q[1]] if q else []
    return len(b), sorted(set(b))
C['path_P16_P17_P18_4m'] = clear_poly([(-46, 18), (-40, 0)], 2)+clear_poly([(-40, 0), (-34, 0)], 2)
C['front_of_gate_width_m'] = min(sum((COL.ray_cast(W(x, 0, h), Vector((0, s, 0)), 60)[3] or 60) for s in (-1, 1)) for x in (-34, -35, -36, -38, -40) for h in (.3, 1, 1.8))
rad = [((COL.ray_cast(W(-26, 0, h), Vector((math.cos(a), math.sin(a), 0)), 100)[3] or 100), round(math.degrees(a)), h) for h in (.3, 1, 1.8) for a in rng(0, 2*math.pi, math.pi/90)]
C['P18_turn_radius_min_m'] = [round(min(rad)[0], 2), min(rad)[1:]]
hits = [seg(COL, cown, W(-20, E, h), W(10, E, h)) for E in rng(-11.8, 11.8, .1) for h in (.3, .8, 1.3, 1.8)]
C['court_block'] = dict(rays=len(hits), leaks=sum(q is None for q in hits), first_hit_min_ue_x=round(min(q[0].x for q in hits if q)*100), first_hit_max_ue_x=round(max(q[0].x for q in hits if q)*100))
gapv = []
for E in rng(-11.8, 8.8, .1):
    for h in (.3, .8, 1.3):
        u, v = seg(COL, cown, W(-18.5, E, h), W(10, E, h)), seg(VIS, vown, W(-18.5, E, h), W(10, E, h))
        if u and v: gapv.append((round(u[0].x-v[0].x, 2), round(E, 1), h))
gapv.sort(); C['court_block_ucx_behind_visual_m'] = dict(median=gapv[len(gapv)//2][0], p95=gapv[int(.95*len(gapv))][0], max=gapv[-1])
pre = [round(100*q) for i, p in enumerate(PL) if p['group'] == 'court_block' for q in [min((ue_matrix(p) @ v.co).x for v in kit[p['asset']][0].vertices)]]; C['court_rubble_visual_min_ue_x'] = min(pre)
# khe ho: ban tia vuong goc xuyen tuong lien tuc
def gaps(name, mk, a, b, hs, skip=lambda s: False, step=.05):
    for T, own, tag in ((VIS, vown, 'vis'), (COL, cown, 'ucx')):
        m = [(round(s, 2), h) for s in rng(a+.013, b, step) if not skip(s) for h in hs if seg(T, own, *mk(s, h)) is None]
        C[f'gaps_{name}_{tag}'] = dict(miss=len(m), first=m[:6])
low = (.25, .7, 1.2); high = (2.1, 3.1, 4.1)
gaps('south_low', lambda s, h: (W(-60, s, h), W(-28, s, h)), -33, 35.8, low, lambda s: abs(s) < 2.3)
gaps('south_high_E-17..33', lambda s, h: (W(-60, s, h), W(-28, s, h)), -17.4, 35.8, (2.1, 3.0, 3.4, 4.1), lambda s: abs(s) < 2.3)
gaps('south_top_E-17..18', lambda s, h: (W(-60, s, h), W(-28, s, h)), -17.4, 16.4, (5, 6.5, 7.4, 8.1), lambda s: abs(s) < 2.3)
gaps('east_low', lambda s, h: (W(s, 60, h), W(s, 34, h)), -31.8, 31.8, low)
gaps('east_high_x-32..9', lambda s, h: (W(s, 60, h), W(s, 34, h)), -31.8, 9, high)
gaps('west_low', lambda s, h: (W(s, -60, h), W(s, -34, h)), -25, 31.8, low)
gaps('west_high_x-17..1', lambda s, h: (W(s, -60, h), W(s, -34, h)), -17, 1, high)
def tower_gap(ty, wy):
    """khoang trong nhin chinh dien giua mep dong thap do va mep tay dau tuong vo, theo do cao tren nen"""
    def edge(a, y, x, yaw, z, h, f):
        M = np.array(ue_matrix(dict(x=x, y=y, z=z, yaw=yaw, pitch=0, roll=0, scale=1))); me = kit[a][0]; co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); w = co.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; k = np.abs(w[:, 2]-12-h) < .35; return f(-w[k, 1])
    return {h: round(float(edge('SM_WallBroken', wy, -3100, -90, 1500, h, np.min)-edge('SM_TowerBroken', ty, -2800, 101, 1200, h, np.max)), 2) for h in (5, 6, 7, 8)}
g0, g1 = tower_gap(-2950, -1350), tower_gap(*[next(p['y'] for p in PL if p['asset'] == a and p['z'] == z and p['x'] == x) for a, z, x in (('SM_TowerBroken', 1200, -2800), ('SM_WallBroken', 1500, -3100))])
C['left_tower_gap_m'] = dict(before=g0, after=g1, ratio_h6_h8=[round(g1[h]/g0[h], 2) for h in (6, 7, 8)])
MK = [p for p in json.load(open(os.path.join(ROOT, 'models/ban-tho/xuat/placements_castle.json'))) if not p['group'].startswith('rubble')]; fam = lambda a: 'SM_Wall' if a in ('SM_WallB', 'SM_WallC') else 'SM_Rubble' if a == 'SM_RubbleB' else a
have = {(fam(p['asset']), p['x'], p['y'], p['z'], p['yaw'], p['scale']) for p in PL}; miss = [p for p in MK if (p['asset'], p['x'], p['y'], p['z'], p['yaw'], p['scale']) not in have]
C['mock_transforms_kept'] = dict(kept=len(MK)-len(miss), of=len(MK), changed=[(p['asset'], p['x'], p['y'], p['group']) for p in miss])
C['wall_variants_adjacent_same'] = sum(p['asset'] == q['asset'] and math.hypot(p['x']-q['x'], p['y']-q['y']) < 450 and p['z'] == q['z'] and p['yaw'] == q['yaw'] for i, p in enumerate(PL) if p['asset'].startswith('SM_Wall') and fam(p['asset']) == 'SM_Wall' for q in PL[:i])
walls = [i for i, p in enumerate(PL) if p['group'].startswith(('wall', 'corner'))]
pts = [ue_matrix(PL[i]) @ v.co for i in walls for v in kit[PL[i]['asset']][0].vertices]; C['wall_footprint_ue_cm'] = dict(x=[round(100*min(p.x for p in pts)), round(100*max(p.x for p in pts))], y=[round(-100*max(p.y for p in pts)), round(-100*min(p.y for p in pts))])
C['all_radius_max_m'] = round(max(math.hypot(v.x, v.y) for v in VV), 1); C['scene_tris'] = sum(out['kit'][p['asset']]['tris'] for p in PL); C['placements'] = len(PL)
def trail(T, own, V):
    pts = [(-70, 28), (-54, 28), (-46, 18), (-40, 0)]; b = (99, '')
    for (ax, ay), (cx, cy) in zip(pts, pts[1:]):
        d = np.array([cx-ax, cy-ay], float); W_ = np.array([(v.x, -v.y, v.z) for v in V]); W_ = W_[W_[:, 2] > 10.9]; t = np.clip(((W_[:, :2]-[ax, ay])@d)/(d@d), 0, 1); q = np.hypot(*(W_[:, :2]-[ax, ay]-t[:, None]*d).T); k = q.argmin()
        if q[k] < b[0]: b = (round(float(q[k]), 2), [round(float(c), 1) for c in W_[k]])
    return b
C['trail_axis_x-70_to_-40_clear_m'] = dict(ucx=trail(COL, cown, bvh('ucx')[2]), visual=trail(VIS, vown, VV))
C['yaw_rule'] = 'yaw_UE = -yaw_Blender'
EXTRA()
print(json.dumps(C, indent=1)); json.dump(out, open(os.path.join(REP, 'check.json'), 'w'), indent=1)

