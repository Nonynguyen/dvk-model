"""Xuat FBX LOD0-2 (thong so nhu kiem). Chay trong Blender dang mo Riu_Low hoac qua MCP."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy
O = DVK+"/models/giao/fbx/"
for n in ("SM_GiaoVong", "SM_GiaoVong_LOD1", "SM_GiaoVong_LOD2"):
    o = bpy.data.objects[n]; h = o.hide_get(); o.hide_set(False)
    for q in bpy.context.view_layer.objects:
        if q: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=O + n + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, use_custom_props=False)
    o.hide_set(h); print("xuat", n)
