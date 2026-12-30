import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, numpy as np
for n in ("","_LOD1","_LOD2"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=DVK+"/models/riu/fbx/SM_RiuVong%s.fbx"%n)
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        m=o.data; m.calc_loop_triangles(); V=np.array([o.matrix_world@v.co for v in m.vertices])*100; uv=np.array([l.uv for l in m.uv_layers[0].data])
        print("CK",o.name,"tri",len(m.loop_triangles),"cm",(V.max(0)-V.min(0)).round(1),"z",V[:,2].min().round(1),V[:,2].max().round(1),"slot",[s.name for s in o.material_slots],"uvset",len(m.uv_layers),uv.min().round(4),uv.max().round(4),"cn",m.has_custom_normals)
