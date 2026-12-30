"""a09_test.py -- so v3 (Knight_mock.blend) voi ban moi (Knight_Rig.blend) o tu the thu cuc han va tren clip.
blender -b ... Knight_Rig.blend -P a09_test.py -- poses [ten,ten] [--render] | clip <fbx> [--render] [--frames a,b,c] [--new fbx_da_chay]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, os, math, json, pickle
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
ROOT = DVK+'/'; HERE = ROOT + 'models/nhan-vat/script/'; REP = ROOT + 'kit/reports/A09/01/'; sys.path.insert(0, HERE); import a09_secondary as S
av = sys.argv[sys.argv.index('--') + 1:]; opt = lambda k: av[av.index(k) + 1] if k in av else None; TMP = opt('--tmp') or bpy.app.tempdir
D_ = bpy.data.objects; sc = bpy.context.scene; new = S.Rig(D_['Armature'], D_['SK_NuHiepSi'])
with bpy.data.libraries.load(ROOT + 'models/nhan-vat/blender/Knight_mock.blend') as (a, b): b.objects = ['Armature', 'SK_NuHiepSi']
arm3, sk3 = b.objects; [sc.collection.objects.link(o) for o in b.objects]; arm3.name = 'ARM3'; sk3.name = 'SK3'; arm3.animation_data_clear()
old = S.Rig(arm3, sk3)                                                    # gan nhan mesh cho dinh v3 theo vi tri nghi
from mathutils.kdtree import KDTree
kd = KDTree(len(new.co)); [kd.insert(p, i) for i, p in enumerate(new.co)]; kd.balance(); old.part = np.array([new.part[kd.find(p)[1]] for p in old.co]); sl = np.zeros(len(old.co), int)
for p in sk3.data.polygons:
    for v in p.vertices: sl[v] = p.material_index
nm = [m.name for m in sk3.data.materials]; old.part[np.isin(sl, [nm.index('M_Body'), nm.index('M_Head')])] = new.PN.index('body_low1'); old.PN = new.PN; old.Fp = np.array([old.part[f[0]] for f in old.F])
CLOTH = ['dress', 'armor_dress', 'khan']; LEG = S.BOOT + S.FOOT; ARMOR = ['giap_body', 'giap_xich', 'giap_canh_tay_02', 'giap_canh_tay_01', 'giap_gang_tay', 'giap_chan', 'giap_bap_chan', 'vong_co.001', 'giap_ba_vai']
def vnorm(P, F):
    n = np.zeros_like(P); f3 = np.array([f[:3] for f in F]); a = np.cross(P[f3[:, 1]] - P[f3[:, 0]], P[f3[:, 2]] - P[f3[:, 0]])
    for f, q in zip(F, a): n[list(f)] += q
    return S.nrm(n)
class Meter:
    def __init__(s, r):
        s.r = r; s.tb = S.leg_tubes(r); s.c = r.ids(CLOTH); s.cm = r.sub(CLOTH); s.lm = r.sub(LEG); s.sk = r.sub(['body_low1']); s.ar = r.sub(ARMOR); s.ad = r.sub(['armor_dress', 'dress']); s.nohand = np.abs(r.co[s.sk[0]][:, 0]) < .35; I = r.fk(np.tile(np.eye(3), (len(r.BN), 1, 1)), r.H); s.z = (r.co[s.sk[0]][:, 2] < 1.78); s.b0 = s.out(I); s.d0 = s.out(I, s.ad); s.g = (r.co[s.sk[0]][:, 2] > .55)
        s.cl0 = s.cloth(I)[0]; s.vol0 = s.vols(I)
    def cloth(s, A):
        Q = s.r.skin(A, s.c); dep = np.zeros(len(Q))
        for t in s.tb: t.at(A); dep = np.maximum(dep, t.push(Q, 0)[0])
        ov = len(BVHTree.FromPolygons(s.r.skin(A, s.cm[0]).tolist(), s.cm[1]).overlap(BVHTree.FromPolygons(s.r.skin(A, s.lm[0]).tolist(), s.lm[1]))); return dep > .001, float(dep.max() * 1000), ov, int((Q[:, 2] < -.004).sum())
    def out(s, A, ar=None):                                                       # dinh da nam NGOAI giap: di vao trong 2 cm theo phap tuyen thi gap giap
        P = s.r.skin(A, s.sk[0]); ar = ar or s.ar; N = vnorm(P, s.sk[1]); t = BVHTree.FromPolygons(s.r.skin(A, ar[0]).tolist(), ar[1]); r = np.zeros(len(P), bool)
        for i in np.where(s.z)[0]: h = t.ray_cast(V(P[i] - N[i] * .0005), V(-N[i]), .02); r[i] = h[0] is not None and h[1].dot(V(N[i])) > .2
        return r
    REG = {'vai_l': ('body', lambda c: (c[:, 0] > .12) & (c[:, 0] < .27) & (c[:, 2] > 1.38)), 'khuyu_l': ('body', lambda c: (c[:, 0] > .30) & (c[:, 0] < .48) & (c[:, 2] > 1.2)), 'co_tay_l': ('body', lambda c: (c[:, 0] > .56) & (c[:, 0] < .67) & (c[:, 2] > 1.1)), 'hong_dui': ('body', lambda c: (c[:, 2] > .72) & (c[:, 2] < 1.08) & (np.abs(c[:, 0]) < .3)), 'co': ('body', lambda c: (c[:, 2] > 1.62) & (c[:, 2] < 1.80) & (np.abs(c[:, 0]) < .1)), 'ngon_l': ('body', lambda c: (c[:, 0] > .665))}
    def vols(s, A):
        ids, F = s.sk; c = s.r.co[ids]; P = s.r.skin(A, ids); out = {}
        for k, (_, f) in s.REG.items():
            m = f(c); fs = [q for q in F if all(m[v] for v in q)]; ed = {}
            if len(fs) < 8: out[k] = None; continue
            v = 0
            for q in fs:
                for i in range(1, len(q) - 1): v += np.dot(P[q[0]], np.cross(P[q[i]], P[q[i + 1]]))
                for a, b in zip(q, q[1:] + q[:1]): ed.pop((b, a), None) or ed.__setitem__((a, b), 1)
            nx = {}; [nx.setdefault(b, []).append(a) for a, b in ed]
            while nx:                                                    # bit lo bang quat tu trong tam
                st = next(iter(nx)); lp = [st]; cur = nx[st].pop(); nx[st] or nx.pop(st)
                while cur != st and cur in nx: lp.append(cur); q = cur; cur = nx[q].pop(); nx[q] or nx.pop(q)
                g = P[lp].mean(0); v += sum(np.dot(g, np.cross(P[a], P[b])) for a, b in zip(lp, lp[1:] + lp[:1]))
            out[k] = v / 6
        return out
    def all(s, A):
        c, mx, ov, fl = s.cloth(A); o = s.out(A) & ~s.b0; vv = s.vols(A); return {'vai_trong_chan': int(c.sum()), 'sau_mm': round(mx, 1), 'cap_mat_cat': ov, 'vai_duoi_san': fl, 'da_ngoai_giap': int(o.sum()), 'da_ngoai_giap_%': round(100 * float(o.mean()), 2), 'da_ngoai_vay': int((s.out(A, s.ad) & ~s.d0 & s.nohand).sum()), 'the_tich_%': {k: round(100 * vv[k] / s.vol0[k], 1) if vv[k] and s.vol0[k] else None for k in vv}}
# ---------- tu the: dung lop Pose cua ban mock tren bo xuong v3 ----------
src = open(ROOT + 'models/ban-tho/script/mock_knight_03_anim.py', encoding='utf8').read(); src = src[:src.index('# ---------- IDLE')].replace("bpy.data.objects['Armature']", "bpy.data.objects['ARM3']").replace('bpy.data.actions.remove(a)', 'pass'); ns = {}; exec(compile(src, 'pose', 'exec'), ns)
Pose, E3, V3, H = ns['Pose'], (lambda x=0, y=0, z=0: ns['rot'](ns['Z'], z) @ ns['rot'](ns['Y'], y) @ ns['rot'](ns['X'], x)), V, ns['H']; AZ = H['foot_l'].z
def arm_(P, s, u, f, cl=(0, 0, 0), tw=0, bend=0, curl=0, hand=True):     # huong bap tay, cang tay
    g = 1 if s == '_l' else -1; u, f = V((u[0] * g, u[1], u[2])).normalized(), V((f[0] * g, f[1], f[2])).normalized(); P.loc['clavicle' + s] = E3(cl[0], cl[1] * -g, cl[2] * g); P.fk(['clavicle' + s, 'upperarm' + s]); u0 = H['lowerarm' + s] - H['upperarm' + s]; f0 = H['hand' + s] - H['lowerarm' + s]; h0 = u0.cross(f0).normalized(); h = u.cross(f); h = h.normalized() if h.length > .05 else P.D['clavicle' + s] @ h0
    P.setabs('upperarm' + s, ns['align'](u0, h0, u, h)); Df = ns['align'](f0, h0, f, h); P.setabs('lowerarm' + s, Df); ax = f0.normalized(); P.setabs('hand' + s, Df @ Matrix.Rotation(math.radians(tw * g), 3, ax) @ Matrix.Rotation(math.radians(bend), 3, h0))
    c = Matrix.Rotation(math.radians(curl), 3, (ns['FWD'].cross(ns['PALM']) if s == '_r' else -(ns['MIR'] @ ns['FWD'].cross(ns['PALM']))))
    for n in ('index', 'middle', 'ring', 'pinky'):
        for k in range(3): P.loc['%s_0%d%s' % (n, k + 1, s)] = c
def down(P): arm_(P, '_l', (.30, -.05, -.95), (.18, -.35, -.92)); arm_(P, '_r', (.30, -.05, -.95), (.18, -.35, -.92))
Q = lambda s, x, y, z: V((x if s == '_l' else -x, y, z))
def feet(P, l, r):
    for s, (x, y, z, p, yw, t) in (('_l', l), ('_r', r)): P.leg(s, Q(s, x, y, z), p, yw if s == '_r' else -yw, t, Q(s, .15, -1, 0))
def p_nghi(P): P.trunk(*[E3()] * 6, (0, 0, -.004)); feet(P, (.16, .055, AZ, 0, 0, 0), (.16, .055, AZ, 0, 0, 0)); arm_(P, '_l', H['lowerarm_l'] - H['upperarm_l'], H['hand_l'] - H['lowerarm_l']); arm_(P, '_r', (lambda v: (-v.x, v.y, v.z))(H['lowerarm_r'] - H['upperarm_r']), (lambda v: (-v.x, v.y, v.z))(H['hand_r'] - H['lowerarm_r']))
def p_gio_tay(P): P.trunk(E3(), E3(-2), E3(-4), E3(-4), E3(), E3(), (0, 0, -.006)); feet(P, (.16, .055, AZ, 0, 0, 0), (.16, .055, AZ, 0, 0, 0)); arm_(P, '_l', (.42, -.10, .90), (.10, -.15, .98), (0, 24, 0)); arm_(P, '_r', (.42, -.10, .90), (.10, -.15, .98), (0, 24, 0))
def p_gap_khuyu(P): P.trunk(*[E3()] * 6, (0, 0, -.006)); feet(P, (.16, .055, AZ, 0, 0, 0), (.16, .055, AZ, 0, 0, 0)); arm_(P, '_l', (.45, -.55, -.70), (-.28, -.30, .91), tw=40, bend=20, curl=65); arm_(P, '_r', (.45, -.55, -.70), (-.28, -.30, .91), tw=40, bend=20, curl=60)
def p_ngoi(P): P.trunk(E3(-6), E3(4), E3(4), E3(3), E3(), E3(), (0, .04, -.46)); feet(P, (.16, -.40, AZ, 0, 6, 0), (.16, -.38, AZ, 0, 6, 0)); arm_(P, '_l', (.25, -.35, -.9), (0, -.95, -.3)); arm_(P, '_r', (.25, -.35, -.9), (0, -.95, -.3))
def p_buoc_dai(P): P.trunk(E3(8), E3(2), E3(2), E3(0), E3(), E3(), (0, 0, -.24)); feet(P, (.13, -.52, AZ, 0, 4, 0), (.13, .56, AZ + .075, 42, 4, 0)); down(P)
def p_goi_cao(P): P.trunk(E3(4), E3(2), E3(2), E3(), E3(), E3(), (.03, 0, -.02)); feet(P, (.13, .04, AZ, 0, 0, 0), (.13, -.20, .62, 20, 0, 10)); down(P)
def p_xoay_hong(P): P.trunk(E3(0, 7, -18), E3(4, -6, 20), E3(5, -7, 20), E3(5, -5, 18), E3(), E3(), (.03, 0, -.03)); feet(P, (.16, .0, AZ, 0, 6, 0), (.16, .10, AZ, 0, 14, 0)); down(P)
def p_co(P): P.trunk(E3(), E3(), E3(2), E3(2), E3(10, 8, 28), E3(24, 16, 62), (0, 0, -.004)); feet(P, (.16, .055, AZ, 0, 0, 0), (.16, .055, AZ, 0, 0, 0)); down(P)
POSES = {k[2:]: f for k, f in list(globals().items()) if k.startswith('p_')}
def pose_v3(fn):
    ps = []
    for _ in range(4): P = Pose(); fn(P); ps.append(P)
    ns['cloth'](ps, True, {'cape': (1, 1, 1, 0)}, {}, 0); P = ps[0]; P.done(); return np.array([np.array(P.D[n]) for n in old.BN]), np.array([P.P[n][:] for n in old.BN])
def to_new(D, P):                                                        # 74 xuong -> bo xuong moi (F,...)
    F = len(D); nd, np_ = np.empty((F, len(new.BN), 3, 3)), np.empty((F, len(new.BN), 3))
    for i, n in enumerate(new.BN):
        if n in old.BI: nd[:, i] = D[:, old.BI[n]]; np_[:, i] = P[:, old.BI[n]]
        else: j = new.par[i]; nd[:, i] = nd[:, j]; np_[:, i] = np_[:, j] + np.einsum('fij,j->fi', nd[:, j], new.H[i] - new.H[j])
    return nd, np_
def ramp(D, P, n0=16, n1=44):                                            # tu nghi -> tu the -> giu
    I = np.tile(np.eye(3), (len(old.BN), 1, 1)); L = [np.eye(3) if p < 0 else D[p].T @ D[i] for i, p in enumerate(old.par)]; off = P[old.BI['pelvis']] - old.H[old.BI['pelvis']]; Ds, Ps = [], []
    for f in range(n0 + n1):
        t = float(S.ss(0, 1, f / n0)); d, p = np.empty_like(D), np.empty_like(P)
        for i, j in enumerate(old.par):
            if j < 0: d[i] = np.eye(3); p[i] = 0; continue
            d[i] = d[j] @ S.slerp(np.eye(3), L[i], t); p[i] = p[j] + d[j] @ (old.H[i] - old.H[j]) + (off * t if old.BN[i] == 'pelvis' else 0)
        Ds.append(d); Ps.append(p)
    return np.array(Ds), np.array(Ps)
# ---------- render ----------
def setup():
    sh = sc.display.shading; sc.render.engine = 'BLENDER_WORKBENCH'; sh.light = 'STUDIO'; sh.show_cavity = True; sh.color_type = 'MATERIAL'; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.30, .32, .35)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-4, -4, -.001), (4, -4, -.001), (4, 4, -.001), (-4, 4, -.001)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go); m = bpy.data.materials.new('gm'); m.diffuse_color = (.35, .4, .35, 1); g.materials.append(m)
    bpy.ops.import_scene.fbx(filepath=ROOT + 'models/ban-tho/xuat/Weapons/SM_KiemVong.fbx'); w = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]; [setattr(m, 'diffuse_color', (.5, .5, .55, 1)) for m in w.data.materials]; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    for a in (new.arm, arm3): a.hide_render = True
    for c in ('PARTS',): bpy.data.collections[c].hide_render = True
    return w
def freeze(r, D, P, name):                                               # luoi tinh dung ma tran skin numpy, mau vat lieu goc
    A = r.fk(D, P); o = D_.get(name)
    if not o: o = bpy.data.objects.new(name, r.sk.data.copy()); sc.collection.objects.link(o)
    o.data.vertices.foreach_set('co', r.skin(A, np.arange(len(r.co))).ravel()); o.data.update(); return o
def shot(path, vis, az, el, t, s, res, sw=None):
    for n in ('Fnew', 'Fold'): 
        if n in D_: D_[n].hide_render = n != vis
    new.sk.hide_render = sk3.hide_render = True; SWO.hide_render = sw is None
    if sw is not None: SWO.matrix_world = Matrix.LocRotScale(V(sw[1]), Matrix(sw[0]), None)
    a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c = sc.camera; c.location = V(t) + d * 7; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); c.data.ortho_scale = s; c.data.clip_end = 40; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    REN = '--render' in av; SWO = setup() if REN else None; res = {}
    if av[0] == 'poses':
        names = av[1].split(',') if len(av) > 1 and not av[1].startswith('--') else list(POSES); mo, mn = Meter(old), Meter(new); print('NGHI v3', int(mo.cl0.sum()), 'moi', int(mn.cl0.sum()), 'da ngoai giap luc nghi', int(mo.b0.sum()), int(mn.b0.sum()))
        for n in names:
            D3, P3 = pose_v3(POSES[n]); Ds, Ps = ramp(D3, P3); Dn, Pn, st = S.simulate(new, *to_new(Ds, Ps), False, 0, False); a, b = mo.all(old.fk(D3, P3)), mn.all(new.fk(Dn[-1], Pn[-1])); res[n] = {'v3': a, 'moi': b, 'mo_phong': st}
            print('TU THE', n, '\n   v3 ', json.dumps(a, ensure_ascii=False), '\n   moi', json.dumps(b, ensure_ascii=False)); pickle.dump((new.BN, D3, P3, Dn[-1], Pn[-1]), open(TMP + '/pose_%s.pkl' % n, 'wb'))
            if REN:
                freeze(old, D3, P3, 'Fold'); freeze(new, Dn[-1], Pn[-1], 'Fnew')
                for v, k in (('Fold', 'v3'), ('Fnew', 'moi')):
                    for az, q in ((25, 'q'), (-90, 's'), (155, 'b')): shot(TMP + '/%s_%s_%s.png' % (n, k, q), v, az, 6, (0, .05, .98 if n not in ('gio_tay',) else 1.12), 2.35 if n != 'gio_tay' else 2.6, (480, 600))
        json.dump(res, open(TMP + '/poses_%s.json' % ('_'.join(names) if len(names) < 4 else 'all'), 'w'), ensure_ascii=False, indent=1)
    if av[0] == 'can':                                                   # can <pose> <az,el,x,y,z,scale> <ra.png> : can canh ban moi
        
        if '@' in av[1]: c_, f_ = av[1].split('@'); bn, d, p, _ = pickle.load(open(TMP + '/clip_%s.pkl' % c_, 'rb')); d, p = d[int(f_)], p[int(f_)]
        else: bn, _, _, d, p = pickle.load(open(TMP + '/pose_%s.pkl' % av[1], 'rb'))
        assert bn == new.BN; freeze(new, d, p, 'Fnew'); q = [float(x) for x in av[2].split(',')]; shot(av[3], 'Fnew', q[0], q[1], q[2:5], q[5], (800, 800))
    if av[0] == 'clip':                                                  # clip <fbx goc> <pkl da mo phong> [--frames n]
        fbx, pk = av[1:3]; nm_ = os.path.splitext(os.path.basename(fbx))[0]; D0, P0, _ = S.read_fbx(new, fbx); bn, Dn, Pn, lp = pickle.load(open(pk, 'rb')); assert bn == new.BN and len(Dn) == len(D0), (len(Dn), len(D0)); ix = [new.BI[n] for n in old.BN]; D3, P3 = D0[:, ix], P0[:, ix]
        mo, mn = Meter(old), Meter(new); F = len(Dn) - 1; nf = int(opt('--frames') or 12); fr = sorted({round(k * F / nf) for k in range(nf if lp else nf + 1)}); agg = {'v3': [], 'moi': []}
        def swd(r, A):                                                   # dinh vai trong vong 1.2 cm quanh luoi kiem
            b = r.BI['Sword_R']; o = A[b][:, :3] @ r.H[b] + A[b][:, 3]; z = A[b][:, :3] @ r.R[b][:, 2]; Q = r.skin(A, r.ids(CLOTH)); t = np.clip((Q - o) @ z, .10, 1.274); return int((np.linalg.norm(Q - o - t[:, None] * z, axis=1) < .012).sum())
        for f in fr:
            for k, m, r, d, p in (('v3', mo, old, D3[f], P3[f]), ('moi', mn, new, Dn[f], Pn[f])): A = r.fk(d, p); a = m.all(A); a['kiem_cham_vai'] = swd(r, A); agg[k].append(a)
        out = {k: {q: round(max(x[q] for x in v), 2) for q in v[0] if q != 'the_tich_%'} for k, v in agg.items()}
        for k, v in agg.items(): out[k]['khung_co_vai_trong_chan'] = sum(x['vai_trong_chan'] > 0 for x in v); out[k]['the_tich_min_%'] = {q: min(x['the_tich_%'][q] for x in v if x['the_tich_%'][q]) for q in v[0]['the_tich_%']}
        cb = [i for i, n in enumerate(new.BN) if n.startswith(('skirt', 'cape', 'hair', 'chain', 'star'))]; T_ = Pn[:, cb] + np.einsum('fbij,bj->fbi', Dn[:, cb], new.T[cb] - new.H[cb]); v = np.diff(T_, axis=0); a = np.linalg.norm(np.diff(v, axis=0), axis=2); out['giat_gia_toc_cm_khung2'] = {'p99': round(float(np.percentile(a, 99)) * 100, 2), 'max': round(float(a.max()) * 100, 2)}
        if lp: out['moi_noi_vong'] = {'lech_vi_tri_cm': round(float(np.abs(T_[0] - T_[-1]).max()) * 100, 4), 'gia_toc_tai_moi_noi_cm': round(float(np.linalg.norm(v[0] - v[-1], axis=1).max()) * 100, 2)}
        print('CLIP', nm_, 'lap', lp, len(fr), 'khung do'); [print('  ', k, json.dumps(v, ensure_ascii=False)) for k, v in out.items()]; json.dump(out, open(TMP + '/kq_%s.json' % nm_, 'w'), ensure_ascii=False, indent=1)
        if REN:
            for j, f in enumerate([round(k * F / 6) for k in range(6)] if lp else [round(k * F / 6) for k in range(1, 7)]):
                freeze(old, D3[f], P3[f], 'Fold'); freeze(new, Dn[f], Pn[f], 'Fnew'); b = new.BI['Sword_R']; sw = (Dn[f, b] @ new.R[b], Pn[f, b]); c = Pn[f, new.BI['pelvis']]
                for vis, k in (('Fold', 'v3'), ('Fnew', 'moi')):
                    for az, q in ((-70, 's'), (150, 'b')): shot(TMP + '/%s_%s_%s%d.png' % (nm_, k, q, j), vis, az, 8, (c[0], c[1] + .1, .95), 2.5, (480, 560), sw)
