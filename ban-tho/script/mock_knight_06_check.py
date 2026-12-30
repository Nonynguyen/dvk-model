"""mock_knight_06_check.py -- nhap lai tung FBX vao canh trong, do va so voi Knight_mock.blend/socket.json"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, sys, os
from mathutils import Vector as V, Matrix
sys.path.insert(0, bpy.utils.system_resource('SCRIPTS')); O = DVK+'/models/ban-tho/xuat/Character/'; J = json.load(open(O + 'socket.json', encoding='utf8')); res = {}
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.fbx(filepath=O + f, automatic_bone_orientation=False, ignore_leaf_bones=False); bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o.type == 'ARMATURE'], [o for o in bpy.data.objects if o.type == 'MESH']
from io_scene_fbx import parse_fbx
def scales(f):                        # Lcl Scaling cua moi Model trong FBX tho
    el, _ = parse_fbx.parse(O + f); s = {}; u = None
    for e in el.elems:
        if e.id == b'GlobalSettings':
            for p in e.elems:
                if p.id == b'Properties70': u = [q.props[-1] for q in p.elems if q.props[0] == b'UnitScaleFactor']
        if e.id == b'Objects':
            for m in e.elems:
                if m.id == b'Model':
                    v = (1, 1, 1)
                    for p in m.elems:
                        if p.id == b'Properties70':
                            for q in p.elems:
                                if q.props[0] == b'Lcl Scaling': v = q.props[-3:]
                    s[m.props[1].split(b'\0')[0].decode()] = tuple(round(x, 4) for x in v)
    return u, {k: v for k, v in s.items() if any(abs(x - 1) > 1e-3 for x in v)}, len(s)
A, M = load('SK_NuHiepSi.fbx'); a, m = A[0], M[0]; me = m.data
P = [m.matrix_world @ v.co for v in me.vertices]; w = [[g.weight for g in v.groups if g.weight > 1e-4] for v in me.vertices]
res['SK'] = dict(arm=len(A), mesh=len(M), cao_m=round(max(p.z for p in P) - min(p.z for p in P), 4), zmin=round(min(p.z for p in P), 4), xuong=len(a.data.bones), root=[b.name for b in a.data.bones if not b.parent], slot=[s.name for s in me.materials],
    uv=[u.name for u in me.uv_layers], tam_giac=sum(len(p.vertices) - 2 for p in me.polygons), max_anh_huong=max(map(len, w)), trong=sum(not x for x in w), tong=(round(min(map(sum, w)), 4), round(max(map(sum, w)), 4)), scale_khac_1=scales('SK_NuHiepSi.fbx'))
sm = (a.matrix_world @ a.data.bones['Sword_R'].matrix_local).to_3x3().normalized(); r = J['socket_kiem']['rest_blender_m']; res['SK']['lech_truc_Sword_R'] = [round((sm.col[i] - V(r[k])).length, 5) for i, k in enumerate('XYZ')]
bones = {b.name: (b.parent.name if b.parent else None) for b in a.data.bones}; me_ = min(P, key=lambda p: p.y)
for c, inf in J['clip'].items():
    A, M = load(c + '.fbx'); a = A[0]; act = a.animation_data.action; sc = bpy.context.scene; f0, f1 = act.frame_range; W = a.matrix_world
    def snap(f): sc.frame_set(int(f)); bpy.context.view_layer.update(); return {b.name: (W @ b.matrix).copy() for b in a.pose.bones}
    s0, s1 = snap(f0), snap(f1); d = max((s0[b].translation - s1[b].translation).length for b in s0); rt = max((snap(f)['root'].translation).length for f in range(int(f0), int(f1) + 1))
    e = []
    for k, v in J['moc_doi_chieu_component_space_UE'].items():
        if k.startswith(c + '@'):
            x = snap(f0 + int(k.split('@')[1]))['Sword_R']; t = x.translation; z = x.to_3x3().normalized().col[2]
            e.append((k, round((V((t.x * 100, -t.y * 100, t.z * 100)) - V(v['Sword_R_pos_cm'])).length, 3), round((V((z.x, -z.y, z.z)) - V(v['mui_kiem_huong(+Z)'])).length, 4)))
    res[c] = dict(mesh=len(M), khung=(f0, f1), giay=round((f1 - f0) / 30, 3), cung_cay_xuong={b.name: (b.parent.name if b.parent else None) for b in a.data.bones} == bones, dau_cuoi_lech_m=round(d, 6), root_dich_m=round(rt, 6), scale_khac_1=scales(c + '.fbx')[:2], kiem_lech_cm_va_huong=e)
_, M = load('SM_HairTemp.fbx'); h = M[0]; Q = [h.matrix_world @ v.co for v in h.data.vertices]
hp = V(J['toc_tam']['goc_xuong_head_rest_blender_m']); res['HAIR'] = dict(tam_giac=sum(len(p.vertices) - 2 for p in h.data.polygons), slot=[s.name for s in h.data.materials], bb_local=[[round(f(p[i] for p in Q), 3) for i in range(3)] for f in (min, max)])
load('AS_Idle.fbx'); a = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); bpy.context.scene.frame_set(1); i0 = {b.name: (a.matrix_world @ b.matrix).translation.copy() for b in a.pose.bones}
load('AS_Slash.fbx'); a = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); bpy.context.scene.frame_set(1); res['Slash0_vs_Idle0_m'] = round(max(((a.matrix_world @ b.matrix).translation - i0[b.name]).length for b in a.pose.bones), 5)
print(json.dumps(res, ensure_ascii=False))
