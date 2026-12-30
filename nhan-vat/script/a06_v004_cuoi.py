"""a06_v004_cuoi.py -- Knight_Rig.blend (chi doc) -> Knight_v004_cuoi.blend: tach SK_NuHiepSi thanh tung mesh *_low, giu nguyen thu tu dinh, thu tu mat, UV, phap tuyen, slot.
blender -b --factory-startup --disable-autoexec Knight_Rig.blend --python-exit-code 1 -P a06_v004_cuoi.py -- <ra.blend>
Thuoc tinh sk_vert (dinh) va sk_face (mat) = chi so trong SK_NuHiepSi / FBX V3. Toa do: he cua rig (= FBX V3, met). sc['shift'] = do doi tu Knight_v004 sang rig."""
import bpy, sys, os, numpy as np
out = sys.argv[sys.argv.index('--') + 1]; assert not os.path.exists(out), 'da co ' + out
sc = bpy.context.scene; sk = bpy.data.objects['SK_NuHiepSi']; me = sk.data; PN = list(sc['part_names']); shift = list(sc['shift'])
def g(c, k, w=1, t='f4'): a = np.empty(len(c) * w, t); c.foreach_get(k, a); return a.reshape(-1, w) if w > 1 else a
co = g(me.vertices, 'co', 3); vi = g(me.loops, 'vertex_index', 1, 'i4'); ls = g(me.polygons, 'loop_start', 1, 'i4'); lt = g(me.polygons, 'loop_total', 1, 'i4'); mi = g(me.polygons, 'material_index', 1, 'i4'); uv = g(me.uv_layers[0].data, 'uv', 2); nr = g(me.corner_normals, 'vector', 3); part = g(me.attributes['part'].data, 'value', 1, 'i4')
mats = list(me.materials); pf = part[vi[ls]]; col = bpy.data.collections.new('LOW_v004_cuoi'); sc.collection.children.link(col); new = []; tv = tf = 0
for i, n in enumerate(PN):
    v = np.where(part == i)[0]; f = np.where(pf == i)[0]; assert len(v) and len(f) and (np.diff(v) == 1).all(), n
    F = [(vi[ls[k]:ls[k] + lt[k]] - v[0]).tolist() for k in f]; L = np.concatenate([np.arange(ls[k], ls[k] + lt[k]) for k in f]); nn = n.replace('.', '_'); nn = nn if nn.endswith('_low') else nn + '_low'
    m = bpy.data.meshes.new(nn); m.from_pydata(co[v].tolist(), [], F); u = np.unique(mi[f]); [m.materials.append(mats[k]) for k in u]; m.polygons.foreach_set('material_index', np.searchsorted(u, mi[f]).astype('i4')); m.polygons.foreach_set('use_smooth', [True] * len(F))
    m.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[L].ravel()); m.attributes.new('sk_vert', 'INT', 'POINT').data.foreach_set('value', v.astype('i4')); m.attributes.new('sk_face', 'INT', 'FACE').data.foreach_set('value', f.astype('i4')); m.update(); assert not m.validate(), nn
    m.normals_split_custom_set(nr[L].tolist()); e = np.linalg.norm(g(m.corner_normals, 'vector', 3) - nr[L], axis=1).max(); o = bpy.data.objects.new(nn, m); col.objects.link(o); new.append(o); tv += len(v); tf += len(f); o['part'] = n
    if e > .02: print('PHAP TUYEN lech', nn, round(float(e), 4))
assert tv == len(co) and tf == len(lt)
for o in list(bpy.data.objects):
    if o not in new: bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c != col: bpy.data.collections.remove(c)
for m in list(bpy.data.meshes):
    if m not in [o.data for o in new]: m.use_fake_user = False; bpy.data.meshes.remove(m)
for o in new: q = o.name.rsplit('.', 1)[0]; o.name = q; o.data.name = q; assert o.name == q == o.data.name, o.name   # ten trung voi mesh cu lam sinh duoi .001
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for a in list(bpy.data.armatures): bpy.data.armatures.remove(a)
bpy.data.orphans_purge(do_recursive=True)
for k in list(sc.keys()):
    if k not in ('part_names', 'shift'): del sc[k]
print('CUOI object', len(new), 'dinh', tv, 'mat', tf, 'tam giac', int((lt - 2).sum()), 'vat lieu', [m.name for m in bpy.data.materials]); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, check_existing=False)
