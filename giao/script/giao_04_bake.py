"""Buoc 4: bake HIGH -> LOW (Cycles), tung nhom, 4096, khu rang cua bang dich UV nua pixel.  -- <tam> <nhom,nhom> <ten ra>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, time
import numpy as np
T, GR, OUT = sys.argv[sys.argv.index("--") + 1:][:3]; ONLYN = 'normal' in sys.argv; RES = 4096; sc = bpy.context.scene; sc.render.engine = 'CYCLES'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
pr = bpy.context.preferences.addons['cycles'].preferences
try:
    pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e: print("CPU:", e)
if not sc.world: sc.world = bpy.data.worlds.new("w")
sc.world.light_settings.distance = .02; bk = sc.render.bake; bk.use_selected_to_active, bk.use_cage, bk.margin, bk.use_clear = True, False, 0, True
bk.normal_space = 'TANGENT'; bk.normal_r, bk.normal_g, bk.normal_b = 'POS_X', 'NEG_Y', 'POS_Z'
# chi nap nhom dang bake va khoi lien ke (de AO dung), tranh het RAM
sys.path.insert(0, DVK+'/models/giao/script'); import giao_shape; NB = {k: ' '.join(v) for k, v in giao_shape.KE.items()}
need = set(GR.split(',')) | {q for g in GR.split(',') for q in NB[g].split()}
with bpy.data.libraries.load(T + '/Giao_High.blend') as (src, dst): dst.objects = ['HIGH_' + g for g in need] + ['LOW_' + g for g in GR.split(',')]
for o in dst.objects: sc.collection.objects.link(o)
lows = {o.name[4:]: o for o in dst.objects if o.name.startswith("LOW_")}; highs = {o.name[5:]: o for o in dst.objects if o.name.startswith("HIGH_")}
print('nap', len(dst.objects), round(sum(len(o.data.vertices) for o in dst.objects) / 1e6, 2), 'tr dinh', flush=True)
img = bpy.data.images.new("bk", RES, RES, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
m = bpy.data.materials["Giao"]; m.use_nodes = True; tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = img; m.node_tree.nodes.active = tx
hm = bpy.data.materials.new("bakeHigh"); hm.use_nodes = True; hn = hm.node_tree; hn.nodes.clear(); N = hn.nodes.new
out, em, at, geo, mp = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeVertexColor'), N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath')
mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = (1, 1, .3); mp.inputs[2].default_value = (.5, .5, .6); hn.links.new(geo.outputs['Position'], mp.inputs[0]); hn.links.new(em.outputs[0], out.inputs[0])
for h in highs.values(): h.data.materials.clear(); h.data.materials.append(hm)
def raster(ob):
    me = ob.data; n = len(me.polygons); uv = np.zeros(n * 6, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(n, 3, 2).astype(float) * RES - .5; isl = np.zeros(n, np.int32); me.attributes['island'].data.foreach_get('value', isl); o = np.zeros((RES, RES), np.int16)
    for t, i in zip(uv, isl):
        lo, hi = np.maximum(np.ceil(t.min(0)).astype(int), 0), np.minimum(np.floor(t.max(0)).astype(int), RES - 1)
        if (hi < lo).any(): continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        a = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / d; b = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / d
        o[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1][(a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6)] = i + 1
    return o
buf = np.zeros(RES * RES * 4, np.float32); JIT = [(-.25, -.25), (.25, .25), (-.25, .25), (.25, -.25)]; res = {}
for g in GR.split(","):
    t0 = time.time(); lo, hi = lows[g], highs[g]; isl = raster(lo); idx = np.flatnonzero(isl.ravel()); acc = {}
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    for o in lows.values(): o.hide_render = o is not lo
    bk.cage_extrusion, bk.max_ray_distance = {'mo': (.003, .006), 'mc': (.003, .006), 'chan': (.0024, .006)}.get(g, (.0028, .0075)); uvl = lo.data.uv_layers[0].data; uv0 = np.zeros(len(uvl) * 2, np.float32); uvl.foreach_get('uv', uv0)
    def bake(kind, j):
        uvl.foreach_set('uv', (uv0.reshape(-1, 2) + (np.array(j) / RES)).astype(np.float32).ravel()); lo.data.update()
        for k, o in highs.items(): o.hide_render = k != g and (kind != 'AO' or k not in NB[g].split())
        sc.cycles.samples = {'AO': 64, 'POS': 1}.get(kind, 8)
        if kind in ('MatA', 'Curv'): at.layer_name = kind; hn.links.new(at.outputs[0], em.inputs[0])
        elif kind == 'POS': hn.links.new(mp.outputs[0], em.inputs[0])
        t1 = time.time(); bpy.ops.object.bake(type={'NORMAL': 'NORMAL', 'AO': 'AO'}.get(kind, 'EMIT')); t2 = time.time(); img.pixels.foreach_get(buf); print(f'   {kind} bake {t2-t1:.1f}s doc {time.time()-t2:.1f}s', flush=True); return buf.reshape(-1, 4)[idx, :3].copy()
    print('  bat dau', g, len(idx), flush=True); hit = {}; W = 0
    for n, j in enumerate([] if ONLYN else [(0, 0)]):
        p = bake('POS', j); h = (p.sum(1) > 1e-4)[:, None].astype(np.float32); hit[n] = h; W = W + h; acc['POS'] = acc.get('POS', 0) + p * h
        for k in ('MatA', 'Curv'): acc[k] = acc.get(k, 0) + bake(k, j) * h
    for k in () if ONLYN else ('POS', 'MatA', 'Curv'): acc[k] = acc[k] / np.maximum(W, 1)
    n_ = 0
    for j in [(0, 0)]: a = bake('NORMAL', j); h = (a.sum(1) > 1e-4)[:, None]; n_ = n_ + (a * 2 - 1) * h
    acc['NORMAL'] = n_ / np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-6); 
    if ONLYN: uvl.foreach_set('uv', uv0); res[g + '_NORMAL'] = acc['NORMAL'].astype(np.float16); res[g + '_idx'] = idx.astype(np.int32); print('N', g, f'{time.time()-t0:.0f}s', flush=True); continue
    acc['AO'] = bake('AO', (0, 0))[:, :1]; uvl.foreach_set('uv', uv0)
    for k, v in acc.items(): res[f"{g}_{k}"] = v.astype(np.float32 if k == 'POS' else np.float16)
    res[g + "_idx"] = idx.astype(np.int32); res[g + "_isl"] = isl.ravel()[idx]; res[g + "_hit"] = (W[:, 0] > 0); print(f"BAKE {g}: {len(idx)} px, truot {100*(W==0).mean():.2f}%, AO tb {acc['AO'].mean():.2f}, {time.time()-t0:.0f}s", flush=True); np.savez(f'{T}/bake_{g}.npz', **res); res = {}

