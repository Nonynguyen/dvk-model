import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, numpy as np
o=bpy.data.objects["RIU_quad"]; me=o.data
V=np.array([v.co for v in me.vertices])*100
np.save(DVK+"/models/riu/tmp/quad.npy",np.array([[list(V[i]) for i in (list(p.vertices)+[p.vertices[-1]])[:4]] for p in me.polygons]))
print("ok")
