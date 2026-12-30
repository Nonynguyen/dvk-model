"""mock_knight_04_render.py -- <outdir> <preset>  : anh kiem tra Workbench co kiem gia 100 cm va toc tam. Khong luu blend."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, math
from mathutils import Vector as V, Matrix
out, pre = sys.argv[sys.argv.index('--') + 1:][:2]
D = bpy.data.objects; sc = bpy.context.scene; arm = D['Armature']; hair = D['SM_HairTemp']; vl = bpy.context.view_layer
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.color_type = 'MATERIAL'; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'
sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.32, .34, .36)
arm.hide_render = True; bpy.data.collections['HAIR'].hide_viewport = False
# kiem that; giam metallic CHI trong anh kiem tra vi Workbench ve kim loai gan nhu den
bpy.ops.import_scene.fbx(filepath=DVK+'/models/ban-tho/xuat/Weapons/SM_KiemVong.fbx'); sw = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]
for m in sw.data.materials: m.diffuse_color = {'M_Gold': (.60, .36, .08, 1), 'M_Silver': (.30, .33, .38, 1)}.get(m.name.split('.')[0], (.42, .47, .55, 1)); m.metallic = .5; m.roughness = .35
for m in D['SK_NuHiepSi'].data.materials: m.metallic = min(m.metallic, .35)
g = bpy.data.meshes.new('g'); g.from_pydata([(-3, -3, -.001), (3, -3, -.001), (3, 3, -.001), (-3, 3, -.001)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
gm = bpy.data.materials.new('gm'); gm.diffuse_color = (.35, .4, .35, 1); g.materials.append(gm)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
hb = arm.data.bones['head'].matrix_local
def shot(clip, f, name, az, el, t, s, res):
    if clip: arm.data.pose_position = 'POSE'; arm.animation_data.action = bpy.data.actions[clip]; sc.frame_set(f)
    else: arm.data.pose_position = 'REST'; vl.update()
    vl.update(); pb = arm.pose.bones; sw.matrix_world = pb['Sword_R'].matrix if clip else arm.data.bones['Sword_R'].matrix_local; sw.hide_render = not clip
    hair.matrix_world = (pb['head'].matrix if clip else hb) @ hb.inverted()
    a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    t = V(t); t = pb['hand_r'].matrix.translation.copy() if t.z < 0 else t
    cam.location = t + d * 6; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = s; sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
C = (-.1, .1, 1.05); P = (460, 560); H_ = (0, 0, -1)
if pre in ('all', 'rest'):
    for n, a in (('rest_front', 0), ('rest_side', 90), ('rest_back', 180)): shot(None, 0, n, a, 0, (0, .1, 1), 2.15, (600, 600))
    for n, a in (('idle_f', -20), ('idle_s', -90), ('idle_b', 160)): shot('AS_Idle', 0, n, a, 5, C, 2.6, P)
if pre in ('all', 'hand'):
    for a, e in ((-20, 10), (-100, 10), (60, 0), (160, 10)): shot('AS_Idle', 0, 'hand_%d' % a, a, e, H_, .32, (450, 450))
if pre in ('all', 'walk'):
    for f in (0, 6, 12, 18): shot('AS_Walk', f, 'walk_%02d_s' % f, -90, 3, C, 2.6, P); shot('AS_Walk', f, 'walk_%02d_q' % f, 35, 8, C, 2.6, P); shot('AS_Walk', f, 'walk_%02d_b' % f, 160, 10, C, 2.6, P)
if pre in ('all', 'run'):
    for f in (0, 5, 10, 15): shot('AS_Run', f, 'run_%02d_s' % f, -90, 3, C, 2.6, P); shot('AS_Run', f, 'run_%02d_q' % f, 35, 8, C, 2.6, P); shot('AS_Run', f, 'run_%02d_b' % f, 160, 10, C, 2.6, P)
SL = (0, -.15, 1.25)
if pre in ('all', 'slash'):
    for f in (0, 2, 4, 6, 9, 13, 16, 18, 21, 25, 34, 37): shot('AS_Slash', f, 'slash_%02d_f' % f, -15, 5, SL, 3.9, P); shot('AS_Slash', f, 'slash_%02d_r' % f, -100, 5, SL, 3.9, P)
if pre in ('all', 'zoom'):
    Q = (700, 700)
    shot(None, 0, 'z1', -10, 8, (-.36, .02, 1.45), .55, Q); shot(None, 0, 'z2', 150, 15, (-.36, .02, 1.45), .55, Q); shot('AS_Idle', 0, 'z3', -60, 5, (-.40, -.1, 1.35), .7, Q); shot(None, 0, 'z4', 0, 0, (0, 0, 1.45), .6, Q)
    shot(None, 0, 'z5', 0, 5, (0, 0, .98), .7, Q); shot(None, 0, 'z6', 25, 15, (.1, 0, .15), .6, Q); shot('AS_Run', 0, 'z7', 80, 5, (.2, 0, 1.3), .9, Q); shot('AS_Run', 5, 'z8', -50, 5, (0, 0, .7), 1.2, Q)
if pre == 'dots':
    shot('AS_Walk', 0, 'd1', -90, 3, (-.3, .45, .35), .7, (700, 700)); shot('AS_Walk', 0, 'd2', 180, 5, (0, .1, 1.02), .5, (700, 700)); shot('AS_Idle', 0, 'd3', -90, 3, (-.3, .2, .3), .7, (700, 700)); shot(None, 0, 'd4', -90, 3, (-.3, .2, .3), .7, (700, 700))
if pre == 'idle3':
    for n, a in (('i_f', -8), ('i_s', -90), ('i_b', 160)): shot('AS_Idle', 0, n, a, 4, (-.25, 0, 1.0), 2.25, (620, 880))
    for n, a, e in (('p1', -10, 5), ('p2', -100, 10), ('p3', 170, 10), ('p4', -40, 55)): shot('AS_Idle', 0, n, a, e, (0, 0, -1), .42, (500, 500))
