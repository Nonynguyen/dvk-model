# Kiem track THANH: nhap LAI tung FBX, dung canh TU placements_castle.json bang ma tran xoay cua UE, do, ray cast, render.
#   blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P mock_castle_check.py -- [ten goc nhin...|none]
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, math, os, sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
ROOT = DVK
FB = os.path.join(ROOT, 'models/ban-tho/xuat/Castle'); REP = os.path.join(ROOT, 'kit', 'reports', 'MOCK', 'castle')
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
PL = json.load(open(os.path.join(ROOT, 'models/ban-tho/xuat/placements_castle.json')))
kit = {}; out = {'kit': {}, 'checks': {}}
for f in sorted(os.listdir(FB)):
    if not f.endswith('.fbx'): continue
    n = f[:-4]; before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(FB, f)); new = [o for o in bpy.data.objects if o not in before]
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
    kit[n] = (me, [u.data for u in ux]); out['kit'][n] = dict(min=[round(x, 3) for x in lo], max=[round(x, 3) for x in hi], size=[round(b-a, 3) for a, b in zip(lo, hi)], tris=len(me.loop_triangles), ucx=len(ux), ucx_convex=conv, slots=[m.name for m in me.materials])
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
gaps('south_high_E-14..33', lambda s, h: (W(-60, s, h), W(-28, s, h)), -13.5, 35.8, (2.1, 3.0, 3.4, 4.1), lambda s: abs(s) < 2.3)
gaps('south_top_E-14..18', lambda s, h: (W(-60, s, h), W(-28, s, h)), -13.5, 16.4, (5, 6.5, 7.4, 8.1), lambda s: abs(s) < 2.3)
gaps('east_low', lambda s, h: (W(s, 60, h), W(s, 34, h)), -31.8, 31.8, low)
gaps('east_high_x-32..9', lambda s, h: (W(s, 60, h), W(s, 34, h)), -31.8, 9, high)
gaps('west_low', lambda s, h: (W(s, -60, h), W(s, -34, h)), -25, 31.8, low)
gaps('west_high_x-17..1', lambda s, h: (W(s, -60, h), W(s, -34, h)), -17, 1, high)
walls = [i for i, p in enumerate(PL) if p['group'].startswith(('wall', 'corner'))]
pts = [ue_matrix(PL[i]) @ v.co for i in walls for v in kit[PL[i]['asset']][0].vertices]; C['wall_footprint_ue_cm'] = dict(x=[round(100*min(p.x for p in pts)), round(100*max(p.x for p in pts))], y=[round(-100*max(p.y for p in pts)), round(-100*min(p.y for p in pts))])
C['all_radius_max_m'] = round(max(math.hypot(v.x, v.y) for v in VV), 1); C['scene_tris'] = sum(out['kit'][p['asset']]['tris'] for p in PL); C['placements'] = len(PL)
C['yaw_rule'] = 'yaw_UE = -yaw_Blender'
print(json.dumps(C, indent=1)); json.dump(out, open(os.path.join(REP, 'check.json'), 'w'), indent=1)
if args == ['none']: sys.exit(0)
# ---------------- render
def mat(n, c):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = .95; return m
CC = {'M_Stone': (.30, .28, .24, 1), 'M_StoneDark': (.15, .14, .13, 1), 'M_Moss': (.10, .125, .04, 1)}
for m in list(bpy.data.materials): mat(m.name, CC[m.name.split('.')[0]])
for i, p in enumerate(PL): o = bpy.data.objects.new(f'{i:03d}_'+p['asset'], kit[p['asset']][0]); o.matrix_world = ue_matrix(p); sc.collection.objects.link(o)
def gz(r): return 12 if r < 48 else 12-3*min(1, (r-48)/47) if r < 95 else 9-.03*(r-95)
V, Q = [], []; R = list(range(0, 260, 4)); N = 96
for r in R: V += [(r*math.cos(2*math.pi*k/N), r*math.sin(2*math.pi*k/N), gz(r)) for k in range(N)]
for i in range(len(R)-1):
    for k in range(N): Q.append((i*N+k, (i+1)*N+k, (i+1)*N+(k+1) % N, i*N+(k+1) % N))
gm = bpy.data.meshes.new('ground'); gm.from_pydata(V, [], Q); gm.materials.append(mat('grass', (.17, .15, .07, 1))); sc.collection.objects.link(bpy.data.objects.new('ground', gm))
b = Vector((-46+6, 0, 12))                                   # hinh nguoi 1,97 m tai P17 de so ty le
pm = bpy.data.meshes.new('man'); s = .25; pm.from_pydata([(x*s, y*s, z) for z in (0, 1.97) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); pm.materials.append(mat('man', (.5, .05, .03, 1)))
o = bpy.data.objects.new('man', pm); o.location = b; sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .47, .55, 1); bg.inputs[1].default_value = .75
L = bpy.data.lights.new('sun', 'SUN'); L.energy = 3.2; L.angle = .08; L.color = (1, .87, .7); lo = bpy.data.objects.new('sun', L); lo.rotation_euler = Vector((.62, -.42, -.55)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(lo)
sun = Vector((.55, .62, -.5)); lo.rotation_euler = sun.to_track_quat('-Z', 'Y').to_euler()   # nang thap tu dong nam
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'AgX'
try: sc.eevee.taa_render_samples = 32; sc.eevee.use_shadows = True; sc.eevee.use_raytracing = True
except Exception as e: print('eevee opt', e)
def ue(x, y, z): return Vector((x/100, -y/100, z/100))
VIEWS = {'P10': (ue(-8000, -5200, 900+170), ue(0, 0, 2000), 62, (1600, 760)), 'P16': (ue(-4600, 1800, 1100+170), ue(-3250, 0, 1650), 80, (1500, 850)), 'P14': (ue(-7000, 2800, 1000+170), ue(-3000, 0, 2000), 75, (1500, 800)),
 'P17': (ue(-4700, 0, 1200+170), ue(-3200, 0, 1650), 85, (1200, 850)), 'P18_in': (ue(-2900, 0, 1370), ue(-1400, 0, 1400), 90, (1200, 750)), 'P18_out': (ue(-1800, 0, 1370), ue(-3200, 0, 1500), 90, (1200, 750)),
 'concept': (ue(-11500, 0, 1370), ue(-3000, 0, 2050), 56, (1600, 700)), 'aerial': (ue(-7500, -4500, 5500), ue(-400, 0, 1200), 60, (1400, 900)), 'top': (ue(0, 0, 12000), ue(0, 0, 0), 0, (1200, 1200)),
 'kit_tower': (ue(-5300, -5400, 1500), ue(-2900, -3000, 1800), 55, (1100, 900))}
for n in (args or ['P10', 'P16', 'top']):
    e, t, fov, res = VIEWS[n]; c = bpy.data.cameras.new(n); c.clip_end = 2000; o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); o.location = e
    if n == 'top': c.type = 'ORTHO'; c.ortho_scale = 104; o.rotation_euler = (0, 0, -math.pi/2)     # bac o tren (dong nam ben phai)
    else: o.rotation_euler = (t-e).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fov)
    sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.join(REP, n+'.png'); bpy.ops.render.render(write_still=True); print('RENDER', n)
