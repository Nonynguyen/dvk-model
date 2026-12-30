"""mock_knight_07_sword.py -- moi khung cua 4 clip: do cao mui kiem, khoang cach truc luoi/chuoi toi luoi nhan vat (theo nhom xuong)."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, numpy as np, json, sys
arm = bpy.data.objects['Armature']; sk = bpy.data.objects['SK_NuHiepSi']; hair = bpy.data.objects['SM_HairTemp']; sc = bpy.context.scene
gn = [g.name for g in sk.vertex_groups]; dom = [gn[max(v.groups, key=lambda g: g.weight).group] for v in sk.data.vertices]
def grp(n):
    if n.startswith(('hand_r', 'thumb', 'index', 'middle', 'ring', 'pinky')) and n.endswith('_r'): return None
    if n == 'lowerarm_r': return 'cang_tay_phai'
    if n == 'upperarm_r' or n == 'pauldron_r': return 'bap_tay_vai_phai'
    if n in ('head', 'neck'): return 'dau_co'
    if n.startswith('skirt') : return 'vay'
    if n.startswith('cape'): return 'khan'
    if n.startswith(('thigh', 'calf', 'foot', 'ball')): return 'chan'
    return 'than'
G = {}
for i, n in enumerate(dom): G.setdefault(grp(n), []).append(i)
G.pop(None, None); G = {k: np.array(v) for k, v in G.items()}
hv = np.array([v.co[:] for v in hair.data.vertices]); hb = arm.data.bones['head'].matrix_local
def segd(P, a, b): d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1).min()
# luoi: z 0.09..1.274; chuoi/duoi: z -0.286..-0.07 (goc = diem nam)
# kiem that: dem cap tam giac giao nhau o moi khung (bo ban tay phai, tinh rieng)
from mathutils.bvhtree import BVHTree
bpy.ops.import_scene.fbx(filepath=DVK+'/models/ban-tho/xuat/Weapons/SM_KiemVong.fbx'); so = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]
sv = np.array([v.co[:] for v in so.data.vertices]); sf = [tuple(p.vertices) for p in so.data.polygons]
print('KIEM z %.4f..%.4f' % (sv[:, 2].min(), sv[:, 2].max()))
hand = {i for i, k in enumerate(dom) if grp(k) is None}; FB = [tuple(p.vertices) for p in sk.data.polygons if not any(v in hand for v in p.vertices)]; FH = [tuple(p.vertices) for p in sk.data.polygons if all(v in hand for v in p.vertices)]; hf = [tuple(p.vertices) for p in hair.data.polygons]
X = {}; rep = {}; n = len(sk.data.vertices); buf = np.empty(n * 3)
for c in ('AS_Idle', 'AS_Walk', 'AS_Run', 'AS_Slash'):
    act = bpy.data.actions[c]; arm.animation_data.action = act; r = {'mui_z_cm': [], 'duoi_z_cm': []}
    for f in range(int(act.frame_start), int(act.frame_end) + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); e = sk.evaluated_get(dg); m = e.to_mesh(); m.vertices.foreach_get('co', buf); P = buf.reshape(-1, 3).copy(); e.to_mesh_clear()
        S = np.array(arm.pose.bones['Sword_R'].matrix); z = S[:3, 2]; o = S[:3, 3]; q = lambda t: o + z * t; Hm = np.array(arm.pose.bones['head'].matrix @ hb.inverted()); hp = hv @ Hm[:3, :3].T + Hm[:3, 3]
        r['mui_z_cm'].append(q(1.274)[2] * 100); r['duoi_z_cm'].append(q(-.286)[2] * 100)
        sp = sv @ S[:3, :3].T + o; bs = BVHTree.FromPolygons(sp.tolist(), sf); pl = P.tolist(); r.setdefault('sat_san_z_cm', []).append(sp[:, 2].min() * 100)
        X.setdefault(c, []).append((len(bs.overlap(BVHTree.FromPolygons(pl, FB))), len(bs.overlap(BVHTree.FromPolygons(hp.tolist(), hf))), len(bs.overlap(BVHTree.FromPolygons(pl, FH)))))
        for k, ix in G.items(): r.setdefault('luoi-' + k, []).append(segd(P[ix], q(.09), q(1.274)) * 100); r.setdefault('chuoi-' + k, []).append(segd(P[ix], q(-.286), q(-.07)) * 100)
        r.setdefault('luoi-toc', []).append(segd(hp, q(.09), q(1.274)) * 100)
    rep[c] = {k: [round(float(min(v)), 1), int(np.argmin(v)), round(float(max(v)), 1)] for k, v in r.items()}
    print(c); x = X[c]; print('   GIAO than/vay/khan/tay: %d khung, toc: %d khung; ban tay phai (cam nam) max %d cap' % (sum(a[0] > 0 for a in x), sum(a[1] > 0 for a in x), max(a[2] for a in x)), [(i, a[0], a[1]) for i, a in enumerate(x) if a[0] or a[1]]); [print('   %-22s min %6.1f cm @khung %d' % (k, v[0], v[1]) + ('  max %.1f' % v[2] if 'mui' in k else '') + ('   <-- GAN' if v[0] < 4 and 'z_cm' not in k else '')) for k, v in rep[c].items()]
    if '--full' in sys.argv: print('   mui', [round(x) for x in r['mui_z_cm']])
json.dump({'khoang_cach_[min_cm,khung,max_cm]': rep, 'cap_tam_giac_giao_[than,toc,ban_tay]_tung_khung': X}, open(DVK+'/kit/reports/MOCK/knight/v2_sword_clearance.json', 'w'), indent=1)
