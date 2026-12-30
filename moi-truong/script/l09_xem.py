# -*- coding: utf-8 -*-
"""L09: render xem thử. blender -b --factory-startup -t 6 --python-exit-code 1 -P l09_xem.py -- <tên lưới hoặc 'dap'> ...
Chờ khi pipeline/ue_final/khoa có 'canh' hoặc 'BUILD' trước TỪNG ảnh. 'dap': áp lại công thức đẩy đỉnh của M_Fauna bằng Python lên FBX vừa xuất."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np, l09_dong_vat as L
from mathutils import Vector
BC = L.DVK+'/kit/reports/LANG/L09'; KH = L.DVK+'/pipeline/ue_final/khoa'; os.makedirs(BC, exist_ok=True)
def cho():
    t = time.time()
    while any(os.path.exists(KH+'/'+k) for k in ('canh', 'BUILD')):
        if time.time()-t > 540: print('CHUA RENDER: khóa vẫn giữ'); sys.exit(3)
        time.sleep(3)
def canh():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.42, .47, .55, 1); bg.inputs[1].default_value = .75
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    for r, e, s in (((math.radians(48), 0, math.radians(-50)), 3.2, .1), ((math.radians(60), 0, math.radians(130)), 1.0, .4)): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.angle = s; o = bpy.data.objects.new('l', l); o.rotation_euler = r; sc.collection.objects.link(o)
    return sc
def nap(n):
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=L.RA+'/'+n+'.fbx', colors_type='LINEAR'); o = next(x for x in bpy.data.objects if x not in a); o.data.materials.clear(); o.data.materials.append(MAT); return o
def may(sc, tam, xa, goc, cao, tieu=70):
    c = bpy.data.cameras.new('c'); c.lens = tieu; c.clip_start = .01; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); a, b = math.radians(goc), math.radians(cao); o.location = Vector(tam)+Vector((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)))*xa; o.rotation_euler = (Vector(tam)-o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
def nen(sc, z):
    me = bpy.data.meshes.new('n'); me.from_pydata([(-9, -9, z), (9, -9, z), (9, 9, z), (-9, 9, z)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('n', me); sc.collection.objects.link(o); m = bpy.data.materials.new('n'); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .15, .13, 1); me.materials.append(m)
def dap(o, pha, bien):
    """Phần cánh của HLSL trong l09_vat_lieu_ue.py, cùng hằng số."""
    me = o.data; n = len(me.vertices); co = np.zeros(n*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); M = np.array(o.matrix_world); W = co@M[:3, :3].T+M[:3, 3]; vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi)
    ca = me.color_attributes[0]; C = np.zeros(len(me.loops)*4); ca.data.foreach_get('color', C); U = np.zeros(len(me.loops)*2); me.uv_layers[1].data.foreach_get('uv', U); c, u = np.zeros((n, 4)), np.zeros((n, 2)); c[vi] = C.reshape(-1, 4); u[vi] = U.reshape(-1, 2)
    x, h = u[:, 0], u[:, 1]; y = abs(x); K = c[:, 1]*.5; a1 = .16+bien*.78*math.sin(pha); a2 = -.10*(1-bien)+bien*(.55*math.sin(pha-1.15)-.12); d = np.maximum(y-K, 0)
    y2, h2 = np.where(y > K, K+d*math.cos(a2)-h*math.sin(a2), y), np.where(y > K, d*math.sin(a2)+h*math.cos(a2), h); y3, h3 = y2*math.cos(a1)-h2*math.sin(a1), y2*math.sin(a1)+h2*math.cos(a1); w = c[:, 0] > .5
    W[:, 1] += np.where(w, -np.sign(x)*(y3-y), 0); W[:, 2] += np.where(w, h3-h, 0); W[:, 0] -= np.where(w, d*bien*.22*max(math.cos(pha), 0), 0); I = np.linalg.inv(M); me.vertices.foreach_set('co', (W@I[:3, :3].T+I[:3, 3]).ravel()); me.update()
def chup(sc, n): cho(); sc.render.filepath = BC+'/'+n+'.png'; bpy.ops.render.render(write_still=True); print('ANH', n, flush=True)
L.dung(); MAT = bpy.data.materials['M_Fauna']
G = dict(SM_Fauna_Qua_Dau=(.17, 1.05, 0), SM_Fauna_MongBien_Dau=(.20, 1.25, 0), SM_Fauna_Chuot=(.03, .62, 0), SM_Fauna_Qua_Bay=(0, 2.0, None), SM_Fauna_MongBien_Bay=(0, 2.9, None), SM_Fauna_Doi_Bay=(0, 1.15, None), SM_Fauna_Doi_Treo=(-.07, .5, None))
for n in sys.argv[sys.argv.index('--')+1:]:
    sc = canh()
    if n == 'dap':
        for i, (ten, y0, tl) in enumerate((('SM_Fauna_Qua_Bay', .75, 1), ('SM_Fauna_MongBien_Bay', -.15, .72), ('SM_Fauna_Doi_Bay', -.95, 1.5))):
            for j in range(6): o = nap(ten); dap(o, j*math.pi/3, 1.); o.location = Vector(((j-2.5)*-0.0, (2.5-j)*1.15, y0)); o.scale = [q*tl for q in o.scale]
        may(sc, (0, 0, -.05), 10.5, 14, 8, 46)
    else:
        z, xa, dat = G[n]
        for dx, g in (((0, .30*xa), 20), ((0, -.30*xa), 200)): o = nap(n); o.location = (dx[0], dx[1], 0); o.rotation_mode = 'XYZ'; o.rotation_euler[2] += math.radians(g-(0 if g == 20 else 35))
        if dat is not None: nen(sc, dat)
        may(sc, (0, 0, z), xa*2.0, 62 if 'Bay' not in n else 25, 16 if 'Bay' not in n else 38, 62)
    chup(sc, n.replace('SM_Fauna_', '').lower())
