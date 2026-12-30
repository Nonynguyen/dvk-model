"""mock_accessories_02_check.py -- <thu_muc_ban_sao co SK_NuHiepSi.fbx, SM_HairTemp.fbx, AS_Idle.fbx> <outdir_anh> <bo: all|head|none> [cam.json]
Canh trong: nhap lai FBX, gan vao xuong voi transform trong attach.json (hoac 0), do luoi + khe ho voi toc/da, render."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT, SET = A[:3]; CAM = json.load(open(A[3])) if len(A) > 3 else None
ACC = DVK+'/models/nhan-vat/fbx/PhuKien/'; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; vl = bpy.context.view_layer; D = bpy.data.objects
def imp(p):
    b = set(D); bpy.ops.import_scene.fbx(filepath=p, automatic_bone_orientation=False, ignore_leaf_bones=False); vl.update(); return [o for o in D if o not in b]
sk = imp(SRC + '/SK_NuHiepSi.fbx'); arm = next(o for o in sk if o.type == 'ARMATURE'); body = next(o for o in sk if o.type == 'MESH')
hair = imp(SRC + '/SM_HairTemp.fbx')[0]; J = json.load(open(ACC + 'attach.json', encoding='utf8')) if os.path.exists(ACC + 'attach.json') else None
P = {n: imp(ACC + n + '.fbx')[0] for n in ('SM_Crown', 'SM_EarFeather', 'SM_Lotus')}
BONE = {'SM_HairTemp': 'head', 'SM_Crown': 'head', 'SM_EarFeather': 'head', 'SM_Lotus': 'hand_l'}
LOC = {n: V((0, 0, 0)) for n in BONE}
if J:
    for it in J['items']: BONE[it['mesh']] = it['bone']; l = it['transform']['location_cm']; LOC[it['mesh']] = V((l[0], -l[1], l[2])) / 100      # UE -> Blender
W0 = {o.name: o.matrix_world.copy() for o in [hair, *P.values()]}
def bmat(n, rest):
    m = arm.matrix_world @ (arm.data.bones[n].matrix_local if rest else arm.pose.bones[n].matrix); l, r, _ = m.decompose(); return Matrix.LocRotScale(l, r, V((1, 1, 1)))
def attach(rest):
    for o in [hair, *P.values()]: n = o.name; o.matrix_world = bmat(BONE[n], rest) @ Matrix.Translation(LOC[n]) @ W0[n]
    vl.update()
arm.data.pose_position = 'REST'; vl.update(); attach(True)
# ---- do luoi
rep = {'bones': [b for b in ('head', 'hand_l') if b in arm.data.bones], 'head_rest': [[round(x, 4) for x in r] for r in bmat('head', True)]}
bvh = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
dg = vl.depsgraph; eb = body.evaluated_get(dg); bs = BVHTree.FromPolygons([body.matrix_world @ v.co for v in eb.data.vertices], [p.vertices for p in eb.data.polygons]); bh = bvh(hair)
def islands(me):
    par = list(range(len(me.vertices)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges: par[fd(e.vertices[0])] = fd(e.vertices[1])
    d = {}
    for p in me.polygons: d.setdefault(fd(p.vertices[0]), []).append(p.index)
    return list(d.values())
for n, o in P.items():
    me = o.data; me.calc_loop_triangles(); co = [o.matrix_world @ v.co for v in me.vertices]; ec = {}
    for p in me.polygons:
        for k in p.edge_keys: ec[k] = ec.get(k, 0) + 1
    neg = 0
    for g in islands(me):
        c = co[me.polygons[g[0]].vertices[0]]; neg += sum((co[me.polygons[i].vertices[0]] - c).dot((co[me.polygons[i].vertices[1]] - c).cross(co[me.polygons[i].vertices[2]] - c)) for i in g) <= 0
    cen = {}; dup = 0
    for p in me.polygons: k = tuple(round(x, 5) for x in o.matrix_world @ p.center); dup += k in cen; cen[k] = 1
    # huong canh lien ke phai nguoc nhau (khong co mat lat cuc bo)
    he = {}; bad = 0
    for p in me.polygons:
        vs = list(p.vertices)
        for i in range(len(vs)): k = (vs[i], vs[(i + 1) % len(vs)]); bad += k in he; he[k] = 1
    rep[n] = {'tris': len(me.loop_triangles), 'slots': [m.name for m in me.materials], 'uv': [u.name for u in me.uv_layers], 'scale': [round(x, 4) for x in o.scale], 'canh_ho': sum(v == 1 for v in ec.values()), 'canh_>2mat': sum(v > 2 for v in ec.values()), 'khoi': len(islands(me)), 'khoi_lat': int(neg), 'canh_lat': bad, 'mat_trung': dup, 'dien_tich_0': sum(p.area < 1e-10 for p in me.polygons),
              'bb_cm': [[round(f(c[i] for c in co) * 100, 1) for i in range(3)] for f in (min, max)]}
    cn = me.corner_normals; rep[n]['mau_dinh'] = [c.name for c in me.color_attributes]; dt = [cn[li].vector.dot(p.normal) for p in me.polygons for li in p.loop_indices]; rep[n]['phap_tuyen_goc'] = {'nguoc_mat': sum(x <= 0 for x in dt), 'min_dot': round(min(dt), 3), 'dai_sai': sum(abs(c.vector.length - 1) > .01 for c in cn)}
    ul = me.uv_layers[0].data; rep[n]['uv_dien_tich_0'] = sum(abs(sum(ul[a].uv.cross(ul[b].uv) for a, b in zip(p.loop_indices, list(p.loop_indices)[1:] + [p.loop_indices[0]]))) < 1e-9 for p in me.polygons)
    if n != 'SM_Lotus':
        ax = V((0, .01, 0)); hh, ss = [], []
        for c in co:
            d = V((c.x, c.y - .01, 0)); r = d.length; d.normalize(); s = V((0, .01, c.z)); a = bs.ray_cast(s + d * .25, -d, .25); ss.append((r - (.25 - a[3])) * 1000 if a[0] else None)
            # toc: trung vi 9 tia quanh do de bo soi bay
            q = []
            for da in (-2, 0, 2):
                for dz in (-.002, 0, .002): e = Matrix.Rotation(math.radians(da), 3, 'Z') @ d; h = bh.ray_cast(s + V((0, 0, dz)) + e * .25, -e, .25); q.append(.25 - h[3] if h[0] else 0)
            hh.append((r - float(np.median(q))) * 1000)
        ss = [x for x in ss if x is not None]; z = np.array([c.z for c in co]); hh = np.array(hh)
        rep[n]['cach_da_mm_min'] = round(min(ss), 1); rep[n]['cach_toc_mm_p0_5_50_95'] = [round(float(x), 1) for x in np.percentile(hh, (0, 5, 50, 95))]; rep[n]['%dinh_lun_toc'] = round(float((hh < 0).mean() * 100), 1)
        if n == 'SM_Crown':                     # rieng thanh vanh: khoi lon nhat, mat trong
            g = max(islands(me), key=len); vi = sorted({v for i in g for v in me.polygons[i].vertices}); tb = {}
            for i in vi: c = co[i]; a = round(math.degrees(math.atan2(c.x, -(c.y - .01))) / 15) * 15; tb.setdefault(a, []).append(hh[i])
            rep[n]['vanh_khe_toc_mm_theo_azimut(min,max)'] = {a: (round(min(v), 1), round(max(v), 1)) for a, v in sorted(tb.items())}
print('REP ' + json.dumps(rep, ensure_ascii=False)); json.dump(rep, open(OUT + '/do_luoi.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if SET == 'none': sys.exit()
# ---- vat lieu render (theo spec), khong anh huong FBX
COL = {'M_Head': ('#EBCDBE', 0, .45), 'M_Body': ('#EBCDBE', 0, .45), 'M_ArmorUpper': ('#4A4E5E', 1, .4), 'M_ArmorLower': ('#565A72', 1, .35), 'M_Chainmail': ('#2B2D33', 1, .45), 'M_Cloth': ('#7FA3CF', 0, .3), 'M_LeatherBlue': ('#8FAAC6', 0, .5), 'M_Silver': ('#B9BDC6', 1, .25), 'M_Gem': ('#0E5C8F', 0, .08), 'M_Feather': ('#B4C6E4', 0, .55), 'M_Petal': ('#9CCBEC', 0, .45), 'M_Stem': ('#5E6B32', 0, .5), 'M_HairTemp': ('#9A9DA6', 0, .45), 'M_Skin': ('#EBCDBE', 0, .45), 'M_Eye': ('#4A68B5', 0, .08), 'M_Armor': ('#4A4E5E', 1, .4), 'M_ClothLeather': ('#7FA3CF', 0, .4), 'M_Gold': ('#B8862F', 1, .3)}
if J:
    for it in J['items']:
        for s, q in it['slots'].items(): COL[s] = (q['color'], q['metallic'], q['roughness'])
for m in body.data.materials:
    if m.name.split('.')[0] == 'M_Silver': m.name = 'M_ChainSilver'
COL['M_ChainSilver'] = ('#6E7078', 1, .35)
lin = lambda c: [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))]
for m in bpy.data.materials:
    q = COL.get(m.name.split('.')[0])
    if q: m.use_nodes = True; m.node_tree.nodes.clear(); b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); o = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b.outputs[0], o.inputs[0]); b.inputs['Base Color'].default_value = (*lin(q[0]), 1); b.inputs['Metallic'].default_value = q[1]; b.inputs['Roughness'].default_value = q[2]
    if q and m.name.startswith('M_Feather'): vc = m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = P['SM_EarFeather'].data.color_attributes[0].name; m.node_tree.links.new(vc.outputs[0], b.inputs['Base Color'])
    m.use_backface_culling = True                # nhu UE, de mat lat lo ra
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new
tc = N('ShaderNodeTexCoord'); wv = N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 2.2; rp = N('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .42; rp.color_ramp.elements[0].color = (.012, .013, .018, 1); rp.color_ramp.elements[1].position = .66; rp.color_ramp.elements[1].color = (1.1, 1.1, 1.2, 1)
bg = N('ShaderNodeBackground'); b2 = N('ShaderNodeBackground'); b2.inputs[0].default_value = (.06, .055, .05, 1); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); wo = N('ShaderNodeOutputWorld'); L = nt.links.new
L(tc.outputs['Generated'], wv.inputs['Vector']); L(wv.outputs['Fac'] if 'Fac' in wv.outputs else wv.outputs[0], rp.inputs[0]); L(rp.outputs[0], bg.inputs[0]); L(lp.outputs['Is Camera Ray'], mx.inputs[0]); L(bg.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], wo.inputs[0])
for loc, e, s in (((-1.6, -2.2, 3.4), 60, 1.2), ((2.2, -1.2, 2.2), 25, 1.5), ((.6, 2.4, 3), 45, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = s; o = D.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(loc) - V((0, 0, 1.85))).to_track_quat('Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'Standard'
try: sc.eevee.use_raytracing = True
except Exception: pass
cam = D.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; arm.hide_render = True
def shot(n, az, el, t, s, res):
    a, e = map(math.radians, (az, el)); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.location = V(t) + d * 3; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = s; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
def shotq(n, q):                                # camera khop anh concept: q = pitch,yaw,roll,px/mm,tx,ty (cua so 1300x1300)
    cz, sz = math.cos(q[1]), math.sin(q[1]); cp, sp = math.cos(q[0]), math.sin(q[0]); cr_, sr = math.cos(q[2]), math.sin(q[2])
    X = Matrix(((cr_, -sr, 0), (sr, cr_, 0), (0, 0, 1))) @ Matrix(((1, 0, 0), (0, cp, -sp), (0, sp, cp))) @ Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))) @ Matrix(((cz, -sz, 0), (sz, cz, 0), (0, 0, 1)))
    k = q[3] * 1000; u = (650 - q[4] * 100) / k; v = -(650 - q[5] * 100) / k; Ri = X.transposed(); c = V((0, -.03, 1.85)) + Ri @ V((u, v, 2)); cam.matrix_world = Matrix.Translation(c) @ Ri.to_4x4(); cam.data.ortho_scale = 1300 / k
    sc.render.resolution_x, sc.render.resolution_y = 1300, 1300; sc.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
if CAM: shotq('c39', CAM['q39']); shotq('c21', CAM['q21'])
Hd = (0, 0, 1.89); R = (800, 800)
for n, a, e in (('head_front', 0, 3), ('head_right', -90, 3), ('head_left', 90, 3), ('head_back', 180, 10), ('head_top', 0, 80), ('head_l34', 140, 20), ('head_205958', 108, 10), ('head_210509', 128, 2)): shot(n, a, e, Hd, .34, R)
for n, a, e in (('fe_ngoai', -90, 5), ('fe_sau', 170, 5), ('fe_trong', 95, 5), ('fe_34', -140, 10)):   # can canh long vu, an dau de thay mat trong
    hid = [body, hair, P['SM_Crown']] if n == 'fe_trong' else []
    for o in hid: o.hide_render = True
    shot(n, a, e, (-.125, -.005, 1.935), .16, (900, 900))
    for o in hid: o.hide_render = False
if SET == 'all':
    arm.data.pose_position = 'POSE'; b = set(D); bpy.ops.import_scene.fbx(filepath=SRC + '/AS_Idle.fbx', automatic_bone_orientation=False, ignore_leaf_bones=False); a2 = next(o for o in D if o not in b and o.type == 'ARMATURE'); act = a2.animation_data.action
    
    for pb in arm.pose.bones:                    # AS_*.fbx nhap rieng co rest khac -> chep pose theo the gioi
        c = pb.constraints.new('COPY_TRANSFORMS'); c.target = a2; c.subtarget = pb.name
    a2.hide_render = True; sc.frame_set(int(act.frame_range[0])); vl.update(); attach(False)
    for n, a in (('full_front', 0), ('full_side', -90), ('full_back', 180)): shot(n, a, 3, (0, .05, 1.02), 2.2, (700, 1000))
    shot('full_205900', -28, 3, (0, .05, 1.02), 2.2, (700, 1000))
    h = bmat('hand_l', False).translation; shot('lotus_hand', 20, 5, h + V((.05, 0, 0)), .5, (700, 900)); shot('lotus_hand_side', 95, 5, h + V((.05, 0, 0)), .5, (700, 900)); shot('lotus_hand_34', -40, 12, h + V((.03, 0, 0)), .5, (700, 900)); fl = P['SM_Lotus'].matrix_world; tp = max((fl @ v.co for v in P['SM_Lotus'].data.vertices), key=lambda c: c.z); shot('lotus_flower', -25, 25, tp - V((0, 0, .02)), .13, (900, 900))
    dgl = vl.depsgraph; eb = body.evaluated_get(dgl); bi = BVHTree.FromPolygons([body.matrix_world @ v.co for v in eb.data.vertices], [p.vertices for p in eb.data.polygons]); print('REP2 sen cach than/tay/giap o Idle khung 0, mm:', round(min(bi.find_nearest(fl @ v.co)[3] for v in P['SM_Lotus'].data.vertices) * 1000, 1), 'giao cat:', len(bi.overlap(bvh(P['SM_Lotus']))))
    # va cham voi than trong ca 4 clip (4 khung mot lan): dem tam giac giao cat
    for c in ('AS_Idle', 'AS_Walk', 'AS_Run', 'AS_Slash'):
        if not os.path.exists(f'{SRC}/{c}.fbx'): continue
        b = set(D); bpy.ops.import_scene.fbx(filepath=f'{SRC}/{c}.fbx', automatic_bone_orientation=False, ignore_leaf_bones=False); a3 = next(o for o in D if o not in b and o.type == 'ARMATURE')
        for pb in arm.pose.bones: pb.constraints[0].target = a3
        f0, f1 = map(int, a3.animation_data.action.frame_range); r = {}
        for f in range(f0, f1 + 1, 4):
            sc.frame_set(f); vl.update(); attach(False); eb = body.evaluated_get(vl.depsgraph); bi = BVHTree.FromPolygons([body.matrix_world @ v.co for v in eb.data.vertices], [p.vertices for p in eb.data.polygons])
            for n in P: r[n] = max(r.get(n, 0), len(bi.overlap(bvh(P[n]))))
        print('REP2', c, (f0, f1), r)
