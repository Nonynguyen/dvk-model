"""A07 buoc 3: bake HIGH -> LOW bang Cycles, tung nhom bo phan, o 4096 roi thu ve 2048.
blender -b ... Sword.blend -P a07_03_bake.py -- <thu muc tam> [res]"""
import bpy, sys, time
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]
T, RES = A[0], int(A[1]) if len(A) > 1 else 4096
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
try:
    pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e:
    print("GPU khong dung duoc, chay CPU:", e)
if not sc.world: sc.world = bpy.data.worlds.new("w")
sc.world.light_settings.distance = .02                  # AO trong 2 cm
bk = sc.render.bake
bk.use_selected_to_active, bk.use_cage, bk.cage_extrusion, bk.max_ray_distance = True, False, .0028, .0075
bk.margin, bk.use_clear = 0, True
bk.normal_space = 'TANGENT'; bk.normal_r, bk.normal_g, bk.normal_b = 'POS_X', 'NEG_Y', 'POS_Z'      # DirectX
for c in bpy.data.collections: c.hide_render = False
lows = {o.name[4:]: o for o in bpy.data.objects if o.name.startswith("LOW_")}
highs = {o.name[5:]: o for o in bpy.data.objects if o.name.startswith("HIGH_")}
for o in bpy.data.objects:
    if o.name.startswith("SM_"): o.hide_render = True

img = bpy.data.images.new("bk", RES, RES, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
m = bpy.data.materials["Sword"]; m.use_nodes = True
nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx
hm = bpy.data.materials.new("bakeHigh"); hm.use_nodes = True
hn = hm.node_tree; hn.nodes.clear()
out, em = hn.nodes.new('ShaderNodeOutputMaterial'), hn.nodes.new('ShaderNodeEmission')
at, geo = hn.nodes.new('ShaderNodeVertexColor'), hn.nodes.new('ShaderNodeNewGeometry')
mp = hn.nodes.new('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = (1, 1, .5); mp.inputs[2].default_value = (.5, .5, .25)
hn.links.new(geo.outputs['Position'], mp.inputs[0]); hn.links.new(em.outputs[0], out.inputs[0])
for h in highs.values(): h.data.materials.clear(); h.data.materials.append(hm)
def raster(ob):
    """Mat na UV cua tung dao (tam pixel nam trong tam giac): 0 = trong, i+1 = dao i. Dem luon pixel bi hai dao cung phu."""
    me = ob.data; n = len(me.polygons)
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(n, 3, 2).astype(float) * RES - .5
    isl = np.zeros(n, np.int32); me.attributes['island'].data.foreach_get('value', isl)
    out = np.zeros((RES, RES), np.int16); dup = 0
    for t, i in zip(uv, isl):
        lo, hi = np.ceil(t.min(0)).astype(int), np.floor(t.max(0)).astype(int)
        lo, hi = np.maximum(lo, 0), np.minimum(hi, RES - 1)
        if (hi < lo).any(): continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        a = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / d
        b = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / d
        q = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6); w = out[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        dup += int((q & (w != 0) & (w != i + 1)).sum()); w[q] = i + 1
    return out, dup


buf = np.zeros(RES * RES * 4, np.float32)
passes = ["ID", "CURV", "POS", "NORMAL", "AO"]
acc = {p: np.zeros((RES, RES, 3), np.float32) for p in passes}; mask = np.zeros((RES, RES), np.int16); over = 0; base = 0
for g, lo in lows.items():
    t0 = time.time(); hi = highs[g]
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bk.cage_extrusion, bk.max_ray_distance = (.0055, .0105) if g == "boss" else (.0028, .0075)
    isl, d = raster(lo); cov = isl > 0; over += d + int((cov & (mask > 0)).sum())
    for p in passes:
        for o in lows.values(): o.hide_render = o is not lo
        for k, o in highs.items(): o.hide_render = (p != "AO" and k != g)
        sc.cycles.samples = {"AO": 48, "NORMAL": 1}.get(p, 1)
        if p in ("ID", "CURV"):
            at.layer_name = "MatID" if p == "ID" else "Curv"; hn.links.new(at.outputs[0], em.inputs[0])
        elif p == "POS": hn.links.new(mp.outputs[0], em.inputs[0])
        bpy.ops.object.bake(type={"NORMAL": "NORMAL", "AO": "AO"}.get(p, "EMIT"))
        img.pixels.foreach_get(buf); a = buf.reshape(RES, RES, 4)
        acc[p][cov] = a[..., :3][cov]
    mask[cov] = isl[cov] + base; base = mask.max()
    print(f"BAKE {g}: {cov.mean()*100:.2f}% anh, {time.time()-t0:.1f}s", flush=True)
print("pixel UV chong nhau:", over, " phu:", round((mask > 0).mean() * 100, 1), "%")
np.savez(T + "/bake.npz", mask=mask, **{k: v.astype(np.float16) if k != "POS" else v for k, v in acc.items()})
