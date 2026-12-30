"""a09_export.py -- Knight_Rig.blend -> models/nhan-vat/fbx/SK_NuHiepSi.fbx (cm that, scale 1), nhap lai de kiem. Khong luu blend.
-- [thu muc ra]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix
av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ROOT = DVK+'/'; OUT = (av[0].rstrip('/') + '/') if av else ROOT + 'models/nhan-vat/fbx/'; os.makedirs(OUT, exist_ok=True)
D = bpy.data.objects; sc = bpy.context.scene; vl = bpy.context.view_layer; arm, sk = D['Armature'], D['SK_NuHiepSi']; arm.animation_data_clear()
for pb in arm.pose.bones: pb.matrix_basis.identity()
def snap(sk, k=1.0):
    me = sk.data; co = np.array([v.co[:] for v in me.vertices]) * k; F = [tuple(p.vertices) for p in me.polygons]; uv = np.array([x.uv[:] for x in me.uv_layers[0].data]); n = np.array([c.vector[:] for c in me.corner_normals]); gn = {g.index: g.name for g in sk.vertex_groups}
    return co, F, uv, n, [me.materials[p.material_index].name.split('.')[0] for p in me.polygons], [{gn[g.group]: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]
src = snap(sk, 100); old = list(sc['old_bones']); S = Matrix.Scale(100, 4); arm.data.transform(S); sk.data.transform(S); sc.unit_settings.scale_length = .01; vl.update()
for x in vl.objects: x.select_set(False)
for x in (arm, sk): x.hide_set(False); x.select_set(True)
vl.objects.active = arm
bpy.ops.export_scene.fbx(filepath=OUT + 'SK_NuHiepSi.fbx', bake_anim=False, object_types={'ARMATURE', 'MESH'}, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, armature_nodetype='NULL')
def load(p):
    o0 = set(D); bpy.ops.import_scene.fbx(filepath=p, ignore_leaf_bones=False, automatic_bone_orientation=False); n = [o for o in D if o not in o0]; return next(o for o in n if o.type == 'ARMATURE'), next((o for o in n if o.type == 'MESH'), None)
a, m = load(OUT + 'SK_NuHiepSi.fbx'); a3, _ = load(ROOT + 'models/ban-tho/xuat/Character/SK_NuHiepSi.fbx'); b, b3 = a.data.bones, a3.data.bones
er = max(max(abs(b[n].matrix_local[i][j] - b3[n].matrix_local[i][j]) for i in range(3) for j in range(4)) for n in old); par = [n for n in old if (b[n].parent.name if b[n].parent else None) != (b3[n].parent.name if b3[n].parent else None)]
r = snap(m); k = np.linalg.norm(np.array(m.matrix_world)[:3, 0]); same = len(r[0]) == len(src[0]); print('SCALE nut', a.scale[:], m.scale[:], 'ty le the gioi', round(float(k), 5), 'cao', round(float(r[0][:, 2].max() - r[0][:, 2].min()), 2))
f1 = [src[1][i] == r[1][i] for i in range(min(len(src[1]), len(r[1])))]
w = max(max(abs(x.get(n, 0) - y.get(n, 0)) for n in set(x) | set(y)) for x, y in zip(src[5], r[5]))
res = {'xuong': len(b), 'xuong_cu_khop_v3_lech_max_cm': round(er, 6), 'cha_khac': par, 'dinh': [len(src[0]), len(r[0])], 'mat': [len(src[1]), len(r[1])], 'thu_tu_mat_va_dinh_giu': bool(same and all(f1) and len(src[1]) == len(r[1])), 'lech_dinh_max_cm': float(np.abs(src[0] - r[0]).max()) if same else None,
       'lech_UV_max': float(np.abs(src[2] - r[2]).max()), 'lech_phap_tuyen_max': float(np.linalg.norm(src[3] - r[3], axis=1).max()), 'goc_phap_tuyen_lech>0.02': int((np.linalg.norm(src[3] - r[3], axis=1) > .02).sum()), 'slot_dung': src[4] == r[4], 'slot': [x.name.split('.')[0] for x in m.data.materials], 'lech_trong_so_max': round(w, 5), 'max_anh_huong': max(len(x) for x in r[5]), 'tong': [round(min(sum(x.values()) for x in r[5]), 5), round(max(sum(x.values()) for x in r[5]), 5)], 'tris': sum(len(f) - 2 for f in r[1])}
json.dump(res, open(OUT + 'kiem_xuat.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('KIEM', json.dumps(res, ensure_ascii=False))
