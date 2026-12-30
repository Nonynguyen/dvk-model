"""a09_hair.py -- xuat toc co trong so SK_Hair (LOD0-2) cung bo xuong SK_NuHiepSi (Leader Pose Component). Khong luu blend.
blender -b --factory-startup --disable-autoexec Knight_Rig.blend --python-exit-code 1 -P a09_hair.py -- [thu muc ra]
Luoi lay nguyen tu Knight_Hair.blend (hair_mesh, _LOD1, _LOD2): vi tri, UV, phap tuyen, mau dinh khong doi. Trong so:
  lon toc hai ben mat -> hair_lock_l / hair_lock_r (trong so cua A13); toc sat gay -> chep trong so head/neck cua da gan nhat; bui, bim va phan con lai -> head."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, os, json
import numpy as np
from mathutils import Matrix, Vector as V
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import a09_secondary as S
av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ROOT = DVK+'/'; OUT = (av[0].rstrip('/') + '/') if av else ROOT + 'models/nhan-vat/fbx/Hair_xuong/'
D = bpy.data.objects; sc = bpy.context.scene; vl = bpy.context.view_layer; arm, sk = D['Armature'], D['SK_NuHiepSi']; arm.animation_data_clear()
for pb in arm.pose.bones: pb.matrix_basis.identity()
rig = S.Rig(arm, sk); BI = rig.BI
with bpy.data.libraries.load(S.HAIR) as (f, t): t.objects = ['hair_mesh', 'hair_mesh_LOD1', 'hair_mesh_LOD2']
H = list(t.objects)
co = lambda o: np.array([v.co for v in o.data.vertices]) + S.HAIR_SHIFT
# ---- trong so LOD0
h = H[0]; C = co(h); n = len(C); gn = {g.index: g.name for g in h.vertex_groups}; W = {k: np.zeros(n) for k in ('hair_lock_l', 'hair_lock_r', 'neck')}
for v in h.data.vertices:
    for g in v.groups:
        if gn[g.group] in W: W[gn[g.group]][v.index] = g.weight
ids, F = rig.sub(['body_low1']); t_ = BVHTree.FromPolygons(rig.co[ids].tolist(), F); nk = ((rig.wi[ids] == BI['neck']) * rig.wv[ids]).sum(1); below = ((rig.wi[ids] != BI['head']) * rig.wv[ids]).sum(1); lock = W['hair_lock_l'] + W['hair_lock_r']; par = list(range(n))
def fd(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for p in h.data.polygons:
    for a in p.vertices[1:]: par[fd(a)] = fd(p.vertices[0])
isl = np.array([fd(i) for i in range(n)]); lk = set(isl[lock > .02])
for i in range(n):
    if C[i, 2] > 1.83 or isl[i] in lk: continue
    x = t_.find_nearest(V(C[i]))
    if x[3] < .045: f = F[x[2]]; d = 1 / (np.linalg.norm(rig.co[ids[list(f)]] - np.array(x[0]), axis=1) + 1e-5); W['neck'][i] = min(1, 1.5 * float((below[list(f)] * d).sum() / d.sum())) * float(1 - S.ss(.02, .045, x[3]))
E_ = np.array([e.vertices[:] for e in h.data.edges])                    # lam muot nhe doc soi de khong gay
for _ in range(4): a = np.zeros(n); c = np.zeros(n); w = W['neck']; np.add.at(a, E_[:, 0], w[E_[:, 1]]); np.add.at(a, E_[:, 1], w[E_[:, 0]]); np.add.at(c, E_.ravel(), 1); W['neck'] = .5 * w + .5 * a / np.maximum(c, 1)
br = json.load(open(HERE + '/a13_braid_ranges.json')); bun = np.array([sum(g.weight for g in v.groups if gn[g.group] == 'hair_bun') for v in h.data.vertices]); W['neck'][br['tu']:br['den']] = 0; W['neck'][bun > .02] = 0       # bim va bui bam head tuyet doi
W['neck'][W['neck'] < .01] = 0; print('TOC neck: so dinh', int((W['neck'] > 0).sum()), 'max', round(float(W['neck'].max()), 2), 'dinh lon', int((lock > 0).sum()))
if '--luu_trong_so' in av: np.savez(av[av.index('--luu_trong_so') + 1], **W)
kd = KDTree(n); [kd.insert(p, i) for i, p in enumerate(C)]; kd.balance(); WL = [W]
for o in H[1:]:                                                          # LOD1/2: lon toc dung trong so co san cua A13; phan gay noi suy tu 3 dinh LOD0 gan nhat
    c = co(o); g1 = {g.index: g.name for g in o.vertex_groups}; q = {k: np.zeros(len(c)) for k in W}; far = 0
    for v in o.data.vertices:
        for g in v.groups:
            if g1[g.group] in q: q[g1[g.group]][v.index] = g.weight
        k = kd.find_n(V(c[v.index]), 3); d = np.array([1 / (x[2] + 1e-5) for x in k]); far = max(far, k[0][2]); q['neck'][v.index] = sum(a * W['neck'][x[1]] for a, x in zip(d / d.sum(), k)) if q['hair_lock_l'][v.index] + q['hair_lock_r'][v.index] < .01 else 0
    WL.append(q); print('TOC', o.name, 'diem nguon xa nhat mm', round(far * 1000, 1))
# ---- xuat
ref = json.loads(json.dumps([[*map(float, b.head_local * 100)] for b in arm.data.bones])); S100 = Matrix.Scale(100, 4); arm.data.transform(S100); sc.unit_settings.scale_length = .01; sk.hide_set(True); res = {}
def imp(p): o0 = set(D); bpy.ops.import_scene.fbx(filepath=p, ignore_leaf_bones=False, automatic_bone_orientation=False); n = [o for o in D if o not in o0]; return next((o for o in n if o.type == 'ARMATURE'), None), next((o for o in n if o.type == 'MESH'), None), n
def snap(o, k=1.):
    m = o.data; return np.array([v.co for v in m.vertices]) * k, [tuple(p.vertices) for p in m.polygons], {u.name: np.array([x.uv[:] for x in u.data]) for u in m.uv_layers}, np.array([c.vector[:] for c in m.corner_normals]), np.array([c.color[:] for c in m.color_attributes[0].data])
nt = [b.name for b in arm.data.bones]; mb = np.array([b.matrix_local for b in arm.data.bones])
for l, (o, w) in enumerate(zip(H, WL)):
    nm = 'SK_Hair' + ('' if l == 0 else '_LOD%d' % l); sc.collection.objects.link(o); o.hide_viewport = o.hide_render = False; o.hide_set(False); o.name = nm; o.data.name = nm; o.vertex_groups.clear(); o.data.transform(S100 @ Matrix.Translation(V(S.HAIR_SHIFT))); src = snap(o); tot = sum(w.values()); w = dict(w); w = {k: x / np.maximum(1, tot) for k, x in w.items()}; w['head'] = 1 - sum(w.values()); want = [{k: float(x[i]) for k, x in w.items() if x[i] > 1e-4} for i in range(len(tot))]
    for k in w: o.vertex_groups.new(name=k)
    for i, x in enumerate(want):
        for k, y in x.items(): o.vertex_groups[k].add([i], y, 'REPLACE')
    o.parent = arm; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    for x in vl.objects: x.select_set(False)
    arm.select_set(True); o.select_set(True); vl.objects.active = arm; vl.update()
    bpy.ops.export_scene.fbx(filepath=OUT + nm + '.fbx', bake_anim=False, object_types={'ARMATURE', 'MESH'}, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, armature_nodetype='NULL', path_mode='STRIP', colors_type='LINEAR')
    o.select_set(False); o.hide_set(True); an = arm.name; a, m, new = imp(OUT + nm + '.fbx'); r = snap(m); g = {x.index: x.name for x in m.vertex_groups}; got = [{g[y.group]: y.weight for y in v.groups if y.weight > 1e-4} for v in m.data.vertices]; k0 = np.linalg.norm(np.array(m.matrix_world)[:3, 0]); a2, _, n2 = imp(ROOT + 'models/nhan-vat/fbx/Hair_xuong/SK_NuHiepSi.fbx'); b2 = a2.data.bones; ba = a.data.bones
    s0, sm, n3 = imp(ROOT + 'models/nhan-vat/fbx/Hair/SM_Hair%s.fbx' % ('' if l == 0 else '_LOD%d' % l)); hb = b2['head'].matrix_local; q = np.array([hb @ (sm.matrix_world @ v.co) for v in sm.data.vertices]); rn = snap(sm); rq = np.array((hb @ sm.matrix_world).to_3x3().normalized()); rN = rn[3] @ rq.T
    res[nm] = {'xuong': len(ba), 'cung_ten_cha_voi_SK_NuHiepSi': [(b.name, b.parent.name if b.parent else None) for b in ba] == [(b.name, b.parent.name if b.parent else None) for b in b2], 'lech_tu_the_nghi_max_cm': float(max(np.abs(np.array(ba[b.name].matrix_local) - np.array(b.matrix_local)).max() for b in b2)), 'ty_le': round(float(k0), 5), 'dinh': len(r[0]), 'tris': sum(len(f) - 2 for f in r[1]), 'thu_tu_mat_giu': r[1] == src[1], 'lech_dinh_max_cm': float(np.abs(r[0] - src[0]).max()), 'lech_voi_SM_Hair_gan_head_cm': float(np.abs(q - r[0]).max()) if len(q) == len(r[0]) else 'khac so dinh', 'lech_UV_max': {k: float(np.abs(r[2][k] - src[2][k]).max()) for k in src[2]}, 'lech_phap_tuyen_max': float(np.linalg.norm(r[3] - src[3], axis=1).max()), 'lech_phap_tuyen_SM_Hair_max': float(np.linalg.norm(r[3] - rN, axis=1).max()) if len(rn[3]) == len(r[3]) else None, 'lech_mau_dinh_voi_SM_Hair_max': float(np.abs(r[4] - rn[4]).max()) if r[4].shape == rn[4].shape else str((r[4].shape, rn[4].shape)), 'slot': [x.name.split('.')[0] for x in m.data.materials], 'lech_trong_so_max': round(max(abs(x.get(k, 0) - y.get(k, 0)) for x, y in zip(want, got) for k in set(x) | set(y)), 5), 'max_anh_huong': max(map(len, got)), 'dinh_theo_xuong': {k: sum(k in x for x in got) for k in w}, 'tong_nho_nhat': round(min(sum(x.values()) for x in got), 5)}
    print('KIEM', nm, json.dumps(res[nm], ensure_ascii=False))
    for x in new + n2 + n3: D.remove(x)
json.dump(res, open(OUT + 'kiem_xuat_toc.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('HET_TOC')
