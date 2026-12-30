"""a08_rig.py -- Knight_v003.blend (chi doc) -> Knight_Rig.blend: PARTS (LOW, da dua ve goc) + Armature = 74 xuong v3 giu nguyen + xuong them.
blender -b --factory-startup --disable-autoexec Knight_v003.blend --python-exit-code 1 -P a08_rig.py"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, math, os, csv
import numpy as np
from mathutils import Matrix, Vector as V
ROOT = DVK+'/'; OUT = os.environ.get('A09_OUT') or ROOT + 'models/nhan-vat/blender/Knight_Rig.blend'; MOCK = ROOT + 'models/nhan-vat/blender/Knight_mock.blend'; HB = ROOT + 'models/nhan-vat/fbx/Hair/hair_bones.json'
vl = bpy.context.view_layer; sc = bpy.context.scene; D = bpy.data.objects
def unhide(lc):
    lc.exclude = False; lc.hide_viewport = False; lc.collection.hide_viewport = False; lc.collection.hide_render = False
    for c in lc.children: unhide(c)
unhide(vl.layer_collection)
for o in D:
    o.hide_viewport = False; o.hide_render = False
    try: o.hide_set(False)
    except RuntimeError: pass
u = D['giap_canh_tay_02']; u.animation_data_clear()                      # action 'Take 001' khoa location = 0
if abs(u.location.z) < 1e-4: u.location.z = .9466
vl.update(); low = [o for o in bpy.data.collections['LOW'].objects if o.type == 'MESH']; keep = set(low)
for o in low:                                                            # transform() giu phap tuyen tuy chinh; chi co tinh tien
    mw = o.matrix_world.copy(); assert (mw.to_3x3() - Matrix.Identity(3)).median_scale < 1e-5 if False else all(abs(mw[i][j] - (i == j)) < 1e-5 for i in range(3) for j in range(3)), o.name
    o.parent = None; o.animation_data_clear()
    if o.data.users > 1: o.data = o.data.copy()
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.data.transform(mw); o.matrix_world = Matrix()
# ---- khan: thay bang khan_v2 (da o toa do the gioi v003, UV va phap tuyen rieng giu nguyen); luoi cu giu lam datablock 'khan_cu' de doi chieu trong so
kc = D['khan']
with bpy.data.libraries.load(ROOT + 'models/nhan-vat/blender/Khan_v2.blend') as (a, b): b.objects = ['khan_v2']
kn = b.objects[0]; assert all(abs(kn.matrix_basis[i][j] - (i == j)) < 1e-6 for i in range(4) for j in range(4)) and kn.data.has_custom_normals; mt = kc.data.materials[0]; i = low.index(kc); kc.data.name = 'khan_cu'; kc.data.use_fake_user = True; KC = kc.data; keep.discard(kc); D.remove(kc)
kn.data.materials.clear(); kn.data.materials.append(mt); kn.name = 'khan'; low[i] = kn; keep.add(kn); print('KHAN moi dinh', len(kn.data.vertices), 'mat', len(kn.data.polygons))
# ---- long mi: gop vao than nhan vat, slot head, theo xuong head
with bpy.data.libraries.load(ROOT + 'models/nhan-vat/blender/Knight_Eyelash.blend') as (a, b): b.objects = ['eyelash_l', 'eyelash_r']
hm = next(m for m in D['body_low1'].data.materials if m.name.split('.')[0] == 'head')
for q in b.objects:
    assert all(abs(q.matrix_basis[i][j] - (i == j)) < 1e-6 for i in range(4) for j in range(4)) and q.parent is None and len(q.data.materials) == 1, q.name
    q.data.materials[0] = hm; low.append(q); keep.add(q); print('LONG MI', q.name, len(q.data.vertices), len(q.data.polygons), 'phap tuyen rieng', q.data.has_custom_normals)
# ---- than: thay bang body_low1_fix (= SUBSURF cap 1 cua body_low1 + ep da duoi giap); luoi tho giu lam 'body_tho' de tinh trong so roi noi suy len
bo = D['body_low1']
with bpy.data.libraries.load(ROOT + 'models/nhan-vat/blender/Body_under.blend') as (a, b): b.objects = ['body_low1_fix']
bf = b.objects[0]; assert all(abs(bf.matrix_basis[i][j] - (i == j)) < 1e-6 for i in range(4) for j in range(4)) and len(bf.data.vertices) == 13847
for i, m in enumerate(bf.data.materials): bf.data.materials[i] = next(x for x in bo.data.materials if x.name.split('.')[0] == m.name.split('.')[0])
BT = bo.data; BT.name = 'body_tho'; BT.use_fake_user = True; bo.data = bf.data; D.remove(bf); print('THAN moi dinh', len(bo.data.vertices), 'mat', len(bo.data.polygons))
for o in list(D):
    if o not in keep: D.remove(o)
for q in low: q.vertex_groups.clear()
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
pc = bpy.data.collections.new('PARTS'); rc = bpy.data.collections.new('RIG'); sc.collection.children.link(pc); sc.collection.children.link(rc)
for o in low: pc.objects.link(o)
# ---- lay nguyen Armature v3
with bpy.data.libraries.load(MOCK) as (a, b): b.objects = ['Armature']; b.scenes = []
arm = b.objects[0]; rc.objects.link(arm); arm.animation_data_clear(); ad = arm.data
for pb in arm.pose.bones: pb.matrix_basis.identity()
with bpy.data.libraries.load(MOCK) as (a, b): b.meshes = ['SK_NuHiepSi']
ref = b.meshes[0]
z0 = {n: D[n].data.vertices[0].co.copy() for n in ('head_dummy',) if n in D}
# do lech goc: so dinh 'eyes' voi luoi v3 (mock da dich ve goc giua hai chan)
with bpy.data.libraries.load(MOCK) as (a, b): b.objects = ['eyes']
e = b.objects[0]; shift = e.data.vertices[0].co - D['eyes'].data.vertices[0].co; D.remove(e); bpy.data.meshes.remove(ref); print('SHIFT', shift[:])
for o in low: o.data.transform(Matrix.Translation(shift))
KC.transform(Matrix.Translation(shift)); BT.transform(Matrix.Translation(shift))
# ---- hoa van mui giay: file goc chi co o mot chan (+X); them ban doi xung qua X=0 goc, giu thu tu dinh, UV, material, dao chieu mat, phap tuyen soi guong
def mirror_x(name, new):
    o = D[name]; me = o.data; cn = [c.vector.copy() for c in me.corner_normals]; F = [[p.loop_indices[0]] + list(p.loop_indices[:0:-1]) for p in me.polygons]
    m = bpy.data.meshes.new(new); m.from_pydata([(2 * shift.x - v.co.x, v.co.y, v.co.z) for v in me.vertices], [], [[me.loops[l].vertex_index for l in f] for f in F]); L = [l for f in F for l in f]
    for u in me.uv_layers: m.uv_layers.new(name=u.name).data.foreach_set('uv', [x for l in L for x in u.data[l].uv])
    for t in me.materials: m.materials.append(t)
    m.polygons.foreach_set('material_index', [p.material_index for p in me.polygons]); m.polygons.foreach_set('use_smooth', [True] * len(F)); m.update(); assert not m.validate()
    m.normals_split_custom_set([(-cn[l].x, cn[l].y, cn[l].z) for l in L]); q = bpy.data.objects.new(new, m); pc.objects.link(q); low.append(q)
    print('GUONG', new, 'dinh', len(m.vertices), 'mat', len(F), 'x %.3f..%.3f' % (min(v.co.x for v in m.vertices), max(v.co.x for v in m.vertices)), 'mat nguoc phap tuyen', sum(p.normal.dot(sum((m.corner_normals[l].vector for l in p.loop_indices), V())) < 0 for p in m.polygons), 'goc', sum(p.normal.dot(sum((cn[l] for l in p.loop_indices), V())) < 0 for p in me.polygons), 'vat lieu', [t.name for t in m.materials])
    from mathutils.bvhtree import BVHTree
    g = D['giap_mui_chan1'].data; t = BVHTree.FromPolygons([v.co for v in g.vertices], [tuple(p.vertices) for p in g.polygons])
    for k, x in (('goc', me), ('guong', m)): d = np.array([t.find_nearest(v.co)[3] for v in x.vertices]) * 1000; print('  cach mui giay mm', k, 'tb %.2f max %.2f' % (d.mean(), d.max()))
mirror_x('orrnament_mui_chan', 'orrnament_mui_chan_L_mirror')
OLD = {b.name: (b.parent.name if b.parent else None, b.matrix_local.copy(), b.length) for b in ad.bones}; assert len(OLD) == 74
H = {b.name: b.head_local.copy() for b in ad.bones}; T = {b.name: b.tail_local.copy() for b in ad.bones}
co = lambda n: np.array([v.co[:] for v in D[n].data.vertices])
def islands(me):
    p = list(range(len(me.vertices)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for e in me.edges: p[f(e.vertices[0])] = f(e.vertices[1])
    g = {}
    for i in range(len(p)): g.setdefault(f(i), []).append(i)
    return list(g.values())
B = []                                                                   # ten, cha, dau, duoi, roll_theo (xuong lay huong) hoac None
def add(n, p, h, t, like=None): B.append((n, p, V(h), V(t), like))
# ---- xuong xoan
for s in ('_l', '_r'):
    a, c = H['upperarm' + s], H['lowerarm' + s]; add('upperarm_twist_01' + s, 'upperarm' + s, a, a.lerp(c, .5), 'upperarm' + s)
    a, c = H['lowerarm' + s], H['hand' + s]; add('lowerarm_twist_01' + s, 'lowerarm' + s, a.lerp(c, .5), c, 'lowerarm' + s)
    a, c = H['thigh' + s], H['calf' + s]; add('thigh_twist_01' + s, 'thigh' + s, a, a.lerp(c, .5), 'thigh' + s)
# ---- xuong nua goc (giu the tich khi gap sau): quay bang nua goc khop, dat tai khop
for s in ('_l', '_r'):
    for n, p, like in (('lowerarm_half', 'upperarm', 'lowerarm'), ('calf_half', 'thigh', 'calf'), ('thigh_half', 'pelvis', 'thigh')): add(n + s, p + s if p != 'pelvis' else p, H[like + s], H[like + s].lerp(T[like + s], .3), like + s)
# ---- vay: _04 _05 bam gau nam tren san; them hai chuoi bl/br. Goc nhin tu tren, 0 do = truoc
dr = co('dress'); ang = np.degrees(np.arctan2(dr[:, 0], -(dr[:, 1] - .02))) % 360; rad = np.hypot(dr[:, 0], dr[:, 1] - .02)
def surf(a, z, dz=.05, da=16):
    da_ = np.abs((ang - a + 180) % 360 - 180); w = np.exp(-(da_ / da) ** 2 - ((dr[:, 2] - z) / dz) ** 2); return float((w * rad).sum() / w.sum())
pt = lambda a, r, z: V((math.sin(math.radians(a)) * r, .02 - math.cos(math.radians(a)) * r, z))
SKA = {'skirt_fl': (42, 62), 'skirt_l': (100, 96), 'skirt_bl': (140, 138), 'skirt_b': (180, 180), 'skirt_br': (220, 222), 'skirt_r': (260, 264), 'skirt_fr': (318, 298)}
for n, (a, ah) in SKA.items():
    hem = dr[(np.abs((ang - ah + 180) % 360 - 180) < 20) & (dr[:, 2] < .05)]; rmax = np.percentile(np.hypot(hem[:, 0], hem[:, 1] - .02), 80) if len(hem) else .45
    r4, r5 = surf(ah, .14, .04), max(surf(ah, .05, .025), surf(ah, .14, .04) + .05); rt = max(r5 + .08, rmax)
    J = [pt(ah, r4, .15), pt(ah, r5, .045), pt(ah, rt, .012)]
    if n in ('skirt_bl', 'skirt_br'):
        K = [pt(a, surf(a, z, .08), z) for z in (1.08, .74, .42)] + J
        for k in range(5): add('%s_0%d' % (n, k + 1), 'pelvis' if k == 0 else '%s_0%d' % (n, k), K[k], K[k + 1])
    else:
        add(n + '_04', n + '_03', J[0], J[1]); add(n + '_05', n + '_04', J[1], J[2])
    print('VAY', n, 'r4 %.2f r5 %.2f rt %.2f' % (r4, r5, rt))
# ---- khan vai: cape_05 + hai chuoi mep truoc / sau
kh = co('khan'); lowk = kh[kh[:, 2] < .7][:, :2]; cv = np.cov((lowk - lowk.mean(0)).T); ax = np.linalg.eigh(cv)[1][:, 1]; ax = ax if ax[1] > 0 else -ax
sc['khan_ax'] = [float(x) for x in ax]
add('cape_05', 'cape_04', (H['cape_04'] + T['cape_04']) / 2, T['cape_04'])
Z = [1.53, 1.23, .93, .63, .33, .03]
for nm, q in (('cape_f', 12), ('cape_b', 88)):
    J = []
    for z in Z:
        k = kh[np.abs(kh[:, 2] - z) < .07]; s = k[:, :2] @ ax; c = np.percentile(s, q); g = k[np.abs(s - c) < .035]; J.append(V((*g[:, :2].mean(0), z)))
    for k in range(5): add('%s_0%d' % (nm, k + 1), 'clavicle_r' if k == 0 else '%s_0%d' % (nm, k), J[k], J[k + 1])
# ---- xich dai sau lung: vong treo hai dau, moi ben 5 xuong; day chuyen giua; thanh gia
def strand(n):
    C = co(n); c = np.array([C[k].mean(0) for k in islands(D[n].data)]); d = np.linalg.norm(c[:, None] - c[None], axis=2); np.fill_diagonal(d, 9); st = np.median(d.min(1)); path = [int(np.argmax([(np.sort(r)[1] / st) for r in d]))]; left = set(range(len(c))) - set(path)
    while left: j = min(left, key=lambda j: d[path[-1], j]); path.append(j); left.discard(j)
    return c[path]
S = strand('chains_4_low'); back = S[S[:, 1] > .03]; lo = int(np.argmin(S[:, 2])); sc['back_low'] = S[lo].tolist()
def resample(P, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return [V([np.interp(x, s, P[:, i]) for i in range(3)]) for x in np.linspace(0, s[-1], n + 1)]
top = lambda P: int(np.argmax(P[:, 2]))
ha, hb_ = S[:lo + 1], S[lo:][::-1]; ha = ha[top(ha):]; hb_ = hb_[top(hb_):]
for h in (ha, hb_):
    s = 'l' if h[0][0] > 0 else 'r'; J = resample(h, 5); print('XICH LUNG', s, [tuple(round(x, 3) for x in j) for j in J])
    for k in range(5): add('chain_back_%s_0%d' % (s, k + 1), 'chest' if k == 0 else 'chain_back_%s_0%d' % (s, k), J[k], J[k + 1])
cr = co('Sphere_003'); ctop = cr[cr[:, 2] > cr[:, 2].max() - .006].mean(0); cbot = cr[cr[:, 2] < cr[:, 2].min() + .006].mean(0)
rs = 'r' if S[lo][0] < 0 else 'l'; add('chain_cross_01', 'chain_back_r_05', ctop, cbot)
G5 = strand('chains_5_low'); b5 = G5[G5[:, 1] > .03]; mt = (b5[b5[:, 2] > 1.66].mean(0)); add('chain_back_m_01', 'chest', mt, b5[np.argmin(b5[:, 2])])
# ---- xich truoc vay: moi vong la mot con lac quay quanh truc noi hai moc
for n, bn in (('chains_dress_1_low', 'chain_front_c'), ('chains_dress_4_low', 'chain_front_l'), ('chain_dress_3_low', 'chain_front_r'), ('chains_dress_2_low', 'chain_front_r2')):
    P = strand(n); m = (P[0] + P[-1]) / 2; add(bn + '_01', 'pelvis', m, P[np.argmin(P[:, 2])]); sc['hinge_' + bn] = (P[0] - P[-1]).tolist(); sc['ends_' + bn] = P[0].tolist() + P[-1].tolist()
P = strand('chains_dress_5_low'); P = P if P[0][2] > P[-1][2] else P[::-1]; J = resample(P, 3)
for k in range(3): add('chain_side_l_0%d' % (k + 1), 'pelvis' if k == 0 else 'chain_side_l_0%d' % k, J[k], J[k + 1])
for n, bn in (('star', 'c'), ('star1', 'l'), ('star2', 'r')):
    P = co(n); add('star_%s_01' % bn, 'chain_front_%s_01' % bn, P[P[:, 2] > P[:, 2].max() - .004].mean(0), P[P[:, 2] < P[:, 2].min() + .004].mean(0))
# ---- toc: ten va vi tri do track Toc cap
if os.path.exists(HB):
    J = json.load(open(HB, encoding='utf8')); sc['hair_bones'] = json.dumps(J)
    for n, x in J['xuong'].items(): add(n, x['cha'], x['goc_khung_rig'], x['ngon_khung_rig'])
else: print('HAIR_BONES chua co')
vl.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = ad.edit_bones
for n, p, h, t, like in B:
    assert n not in OLD, n; e = eb.new(n); e.head = h; e.tail = t; e.parent = eb[p]; e.use_connect = False; e.use_deform = True
    if like: e.roll = eb[like].roll; e.align_roll(eb[like].z_axis)
    else: d = (t - h).normalized(); e.align_roll(V((0, -1, 0)) if abs(d.y) < .9 else V((0, 0, 1)))
bpy.ops.object.mode_set(mode='OBJECT')
bad = [n for n, (p, m, L) in OLD.items() if ad.bones[n].parent != (ad.bones[p] if p else None) or max(abs(ad.bones[n].matrix_local[i][j] - m[i][j]) for i in range(4) for j in range(4)) > 1e-6]
for n in OLD: ad.bones[n].use_deform = n not in ('root', 'Sword_R')
print('XUONG tong', len(ad.bones), 'them', len(B), '74 cu bi doi:', bad); assert not bad
sc['old_bones'] = list(OLD); sc['shift'] = list(shift)
os.makedirs(ROOT + 'kit/reports/A09/01', exist_ok=True)
with open(ROOT + 'kit/reports/A09/01/bones.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f); w.writerow(['ten', 'cha', 'bien_dang', 'moi', 'dau_x_m', 'dau_y_m', 'dau_z_m', 'dai_m'])
    for b in ad.bones: w.writerow([b.name, b.parent.name if b.parent else '', int(b.use_deform), int(b.name not in OLD), *[round(x, 4) for x in b.head_local], round(b.length, 4)])
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1; sc.render.fps = 30; sc.render.fps_base = 1
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
