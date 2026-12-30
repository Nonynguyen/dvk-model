"""mock_knight_01_prep.py -- mo Knight_v003.blend (chi doc) -> Knight_mock.blend
Giu LOW + ban sao toc tam, bo phan con lai, bo SUBSURF, ap transform, doi tam ban chan ve (0,0,0).
blender -b --factory-startup --disable-autoexec Knight_v003.blend -P mock_knight_01_prep.py"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json
from mathutils import Matrix, Vector
OUT = DVK+'/models/nhan-vat/blender/Knight_mock.blend'
HAIR = ['hair base', 'hair base.002', 'hair base 3', 'hair bui', 'hair bui 2', 'hair bui 3']
UPPER_ARM_DZ = .9466                 # giap_canh_tay_02 = giap bap tay phai (chu du an xac nhan); tren dia v003 van co location 0
vl = bpy.context.view_layer; sc = bpy.context.scene
def unhide(lc):
    lc.exclude = False; lc.hide_viewport = False; lc.collection.hide_viewport = False; lc.collection.hide_render = False
    for c in lc.children: unhide(c)
unhide(vl.layer_collection)
for o in bpy.data.objects:
    o.hide_viewport = False; o.hide_render = False
    try: o.hide_set(False)
    except RuntimeError: pass
u = bpy.data.objects['giap_canh_tay_02']
u.animation_data_clear()               # action 'Take 001' khoa location=0, moi lan update lai keo giap ve cho cu
if abs(u.location.z) < 1e-4: u.location.z = UPPER_ARM_DZ; print('NANG giap_canh_tay_02 +%.4f' % UPPER_ARM_DZ)
vl.update()
assert u.matrix_world.translation.z > .9, 'giap bap tay chua len dung cho'
low = [o for o in bpy.data.collections['LOW'].objects if o.type == 'MESH']
hair = [o for c in HAIR for o in bpy.data.collections[c].objects if o.type == 'CURVE']
# toc -> mesh (danh gia modifier, bevel)
dg = bpy.context.evaluated_depsgraph_get()
verts, faces, sm = [], [], []
for o in hair:
    e = o.evaluated_get(dg); m = e.to_mesh(); b = len(verts); flip = e.matrix_world.determinant() < 0
    verts += [e.matrix_world @ v.co for v in m.vertices]
    for p in m.polygons:
        f = [b + i for i in p.vertices]; faces.append(f[::-1] if flip else f)
    e.to_mesh_clear()
hm = bpy.data.meshes.new('SM_HairTemp'); hm.from_pydata(verts, [], faces); hm.validate(); hm.shade_smooth()
ho = bpy.data.objects.new('SM_HairTemp', hm)
# sach transform + modifier
for o in low:
    mw = o.matrix_world.copy(); o.parent = None
    if o.data.users > 1: o.data = o.data.copy()
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.data.transform(mw)
    if mw.determinant() < 0: o.data.flip_normals()
    o.matrix_world = Matrix()
def bb(names, f=lambda p: True):
    P = [v.co for n in names for v in bpy.data.objects[n].data.vertices if f(v.co)]
    return [(min(p[i] for p in P), max(p[i] for p in P)) for i in range(3)]
s = bb(['than_cao_got', 'giap_mui_chan1', 'giap_chan'], lambda p: p.z < .08)
ank = bb(['giap_chan'], lambda p: .10 < p.z < .16)
print('SOLE', s, 'ANKLE', ank)
shift = Vector((-(s[0][0] + s[0][1]) / 2, -(s[1][0] + s[1][1]) / 2, -bb(['than_cao_got', 'giap_mui_chan1'])[2][0]))
print('SHIFT', shift)
for o in low: o.data.transform(Matrix.Translation(shift))
hm.transform(Matrix.Translation(shift))
keep = set(low) | {ho}
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
c = bpy.data.collections.new('PARTS'); sc.collection.children.link(c)
for o in low: c.objects.link(o)
c = bpy.data.collections.new('HAIR'); sc.collection.children.link(c); c.objects.link(ho)
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1; sc.render.fps = 30; sc.render.fps_base = 1
sc['shift'] = list(shift)
bpy.data.orphans_purge(do_recursive=True)
P = [v.co.z for o in low for v in o.data.vertices]
print('Z', min(P), max(P), 'parts', len(low), 'tris', sum(len(p.vertices) - 2 for o in low for p in o.data.polygons), 'hair', sum(len(p.vertices) - 2 for p in hm.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
