"""mock_knight_05_export.py -- Knight_mock.blend -> models/ban-tho/xuat/Character/*.fbx + socket.json. Khong luu blend.
Nhan vat xuat theo cm that (nhan du lieu 100 lan, don vi canh 0.01) nen moi node va xuong co scale 1, khong dinh loi 100x."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, os
from mathutils import Matrix, Vector as V
OUT = DVK+'/models/ban-tho/xuat/Character/'; os.makedirs(OUT, exist_ok=True)
D = bpy.data.objects; sc = bpy.context.scene; arm = D['Armature']; sk = D['SK_NuHiepSi']; hair = D['SM_HairTemp']; vl = bpy.context.view_layer
R3 = lambda v, n=3: [round(x, n) for x in v]; ue = lambda v: R3((v.x * 100, -v.y * 100, v.z * 100), 2); ued = lambda v: R3((v.x, -v.y, v.z), 4)
def sel(*o):
    for x in vl.objects: x.select_set(False)
    for x in o: x.hide_set(False); x.hide_viewport = False; x.select_set(True)
    vl.objects.active = o[0]
def fcs(a): return [f for l in a.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]
CLIPS = ['AS_Idle', 'AS_Walk', 'AS_Run', 'AS_Slash']
# moc so doi chieu cho track UE
chk = {}
for c, f in [('AS_Idle', 0), ('AS_Walk', 0), ('AS_Run', 0), ('AS_Idle', 45), ('AS_Slash', 0), ('AS_Slash', 16), ('AS_Slash', 21), ('AS_Slash', 25)]:
    arm.animation_data.action = bpy.data.actions[c]; sc.frame_set(f); vl.update(); m = arm.pose.bones['Sword_R'].matrix; h = arm.pose.bones['head'].matrix
    chk[f'{c}@{f}'] = {'Sword_R_pos_cm': ue(m.translation), 'mui_kiem_huong(+Z)': ued(m.col[2].xyz), 'canh_chem_huong(+X)': ued(m.col[0].xyz), 'head_pos_cm': ue(h.translation)}
hb = arm.data.bones['head'].matrix_local.copy(); swb = arm.data.bones['Sword_R'].matrix_local.copy(); hrb = arm.data.bones['hand_r'].matrix_local.copy()
ST = dict(use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False)
# toc: dua ve he truc cuc bo cua xuong head
hm = hair.data.copy(); ho = bpy.data.objects.new('SM_HairTemp_x', hm); sc.collection.objects.link(ho); hair.name = 'hair_src'; ho.name = 'SM_HairTemp'; hm.name = 'SM_HairTemp'
hm.transform(hb.inverted()); hm.uv_layers.new(name='UVMap') if not hm.uv_layers else None
sel(ho); bpy.ops.export_scene.fbx(filepath=OUT + 'SM_HairTemp.fbx', bake_anim=False, object_types={'MESH'}, **ST)
nh = sum(len(p.vertices) - 2 for p in hm.polygons)
# nhan vat: sang cm
S = Matrix.Scale(100, 4); arm.data.pose_position = 'POSE'; arm.data.transform(S); sk.data.transform(S)
for c in CLIPS:
    for f in fcs(bpy.data.actions[c]):
        if f.data_path.endswith('location'):
            for k in f.keyframe_points: k.co.y *= 100; k.handle_left.y *= 100; k.handle_right.y *= 100
sc.unit_settings.scale_length = .01
AR = dict(primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, armature_nodetype='NULL')
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
vl.update(); sel(arm, sk); bpy.ops.export_scene.fbx(filepath=OUT + 'SK_NuHiepSi.fbx', bake_anim=False, object_types={'ARMATURE', 'MESH'}, **ST, **AR)
info = {}
for c in CLIPS:
    a = bpy.data.actions[c]; arm.animation_data.action = a; sc.frame_start, sc.frame_end = int(a.frame_start), int(a.frame_end); sc.frame_set(0); sel(arm)
    bpy.ops.export_scene.fbx(filepath=OUT + c + '.fbx', object_types={'ARMATURE'}, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_use_all_bones=True, bake_anim_force_startend_keying=True, bake_anim_step=1, bake_anim_simplify_factor=0, **ST, **AR)
    info[c] = {'fps': 30, 'khung': [0, sc.frame_end], 'giay': round(sc.frame_end / 30, 4), 'lap': c != 'AS_Slash'}
info['AS_Walk']['toc_do_cm_s'] = 180; info['AS_Run']['toc_do_cm_s'] = 420; nf = int(sc['slash_nhanh_nhat']); info['AS_Slash'].update(notify_khung=nf, notify_giay=round(nf / 30, 4), moc={'tay_tren_duoi_kiem': [0, 2], 'tay_nam_can': [7, 32], 'lay_da': 16, 'bo_xuong': 18, 'luoi_nhanh_nhat': nf, 'theo_da': 25, 'tay_ve_duoi_kiem': 40})
BASEM = {'M_Head': 'head', 'M_Body': 'body1', 'M_Eye': 'eyes1', 'M_ArmorUpper': 'armor_upper1', 'M_ArmorLower': 'blinn29', 'M_Chainmail': 'blinn35', 'M_Cloth': 'blinn34', 'M_Silver': 'blinn31', 'M_ClothUpper': 'blinn34', 'M_Glove': 'blinn31', 'M_LeatherBlue': 'armor_upper1', 'M_Gem': 'blinn31', 'M_Gold': 'hon hop: ornament giay = UV blinn29, vien vay/khan = UV blinn34, vien vong co tay trai = UV armor_upper1 (khong gan normal map chung)'}
def zr(n): i = [m.name for m in sk.data.materials].index(n); z = [sk.data.vertices[v].co.z for p in sk.data.polygons if p.material_index == i for v in p.vertices]; return [round(min(z), 1), round(max(z), 1)]                              # du lieu da la cm o buoc nay
GRAD = {'ghi_chu': 'dung Pre-Skinned Local Position Z (cm) lam alpha; mau sRGB uoc luong bang mat tu anh concept', 'M_ClothUpper': {'z_cm_thap_cao': zr('M_ClothUpper'), 'mau_duoi': '8FA6CC', 'mau_tren': '3E4664'}, 'M_Cloth': {'z_cm_thap_cao': zr('M_Cloth'), 'mau_duoi': 'A3A6D0', 'mau_tren': '8FB0D8'}}
SLOTS = {m.name: {'bo_texture_goc': BASEM[m.name], 'mau_tuyen_tinh': R3(m.diffuse_color, 4), 'metal': round(m.metallic, 2), 'rough': round(m.roughness, 2)} for m in sk.data.materials}
json.dump({
    'socket_kiem': {'xuong': 'Sword_R', 'cha': 'hand_r', 'la_xuong_that_trong_skeleton': True,
        'cach_gan': 'Gan Static Mesh Component SM_KiemVong vao Mesh cua nhan vat tai ten Sword_R, SnapToTarget vi tri va goc, relative location (0,0,0), rotation (0,0,0), scale 1. Khong can xoay bu.',
        'truc': {'+Z xuong': 'mui kiem (+Z kiem)', '+X xuong': 'canh chem huong ra ngoai khop ngon (+X kiem; kiem doi xung +-X)', 'Y xuong': 'phap tuyen long ban tay (be mat phang luoi)', 'goc xuong': 'giua can kiem (goc file FBX kiem)'},
        'ly_do': 'Truc xuong trong Blender trung truc cuc bo cua kiem; UE lat Y cho ca xuong lan static mesh nhu nhau nen gan identity la khop.',
        'kiem_da_thu_m': {'mui_z': 1.274, 'duoi_z': -.286, 'mep_tren_chan_tay_z': .081, 'be_ngang_chan_tay': .283}, 'can_kiem_toi_da': 'duong kinh can khoang 3.2 cm, phan nam dai khoang 10 cm quanh goc',
        'rest_blender_m': {'pos': R3(swb.translation, 5), 'X': R3(swb.col[0].xyz, 5), 'Y': R3(swb.col[1].xyz, 5), 'Z': R3(swb.col[2].xyz, 5)},
        'offset_so_voi_hand_r_trong_truc_hand_r_m': R3((hrb.inverted() @ swb).translation, 5)},
    'toc_tam': {'mesh': 'SM_HairTemp', 'gan_vao_xuong': 'head', 'cach_gan': 'SnapToTarget, relative transform identity, scale 1',
        'luu_y': 'Pivot = goc xuong head va luoi DA duoc quay san sang he truc cuc bo cua xuong head, nen xem rieng asset se thay nam nghieng; gan identity vao xuong head thi dung.',
        'goc_xuong_head_rest_ue_cm': ue(hb.translation), 'goc_xuong_head_rest_blender_m': R3(hb.translation, 5), 'offset': [0, 0, 0], 'tam_giac': nh},
    'phien_ban': 3, 'xuong_Sword_R_co_key_vi_tri': 'Idle va hai dau Slash: kiem truot trong ban tay (tay dat tren duoi kiem). Giu Translation Retargeting cua Sword_R = Animation', 'slot_vat_lieu': SLOTS, 'vai_chuyen_mau': GRAD,
    'huong_nhan_vat': 'Mat nhin -Y Blender = +Y UE; xoay Mesh component yaw -90 de nhin +X. root o san, giua hai chan.',
    'clip': info, 'moc_doi_chieu_component_space_UE': chk}, open(OUT + 'socket.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('XONG', nh)
