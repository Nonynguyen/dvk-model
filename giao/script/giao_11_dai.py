"""Keo dai giao 247 -> 285 cm (ti le nhu video mau): chi gian doan than den tron, UV va texture giu nguyen. Chay SAU cung, tu Giao_Mau.blend -> Giao_285.blend + models/giao/fbx.  blender -b -P giao_11_dai.py"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, numpy as np
R = DVK+'/'; T, B, THEM = -.278, -1.059, .381      # m: dau, cuoi doan than tron, phan them
bpy.ops.wm.open_mainfile(filepath=R + 'models/giao/blender/Giao_Mau.blend')
for me in {o.data for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith(('SM_Giao', 'LOW_')) or o.name == 'GIAO_quad')}:
    a = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); a[:, 2] -= np.clip((T - a[:, 2]) / (T - B), 0, 1) * THEM; me.vertices.foreach_set('co', a.ravel()); me.update()
bpy.ops.wm.save_as_mainfile(filepath=R + 'models/giao/blender/Giao_285.blend'); exec(open(R + 'models/giao/script/giao_06_export.py', encoding='utf-8').read())
