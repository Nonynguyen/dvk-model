import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,numpy as np,json
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=DVK+'/models/nhan-vat/fbx/Knight_paint_low.fbx');bpy.context.view_layer.update()
D={}
for o in bpy.data.objects:
    if o.type!='MESH':continue
    me=o.data;me.calc_loop_triangles();M=np.array(o.matrix_world);co=np.empty(3*len(me.vertices));me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    n=len(me.loops);vi=np.empty(n,'i4');me.loops.foreach_get('vertex_index',vi);uv=np.empty(2*n);me.uv_layers.active.data.foreach_get('uv',uv);t=np.empty(3*len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('loops',t)
    k=me.materials[0].name+'|'+o.name;D[k+'|p']=co[vi].astype('f4');D[k+'|u']=uv.reshape(-1,2).astype('f4');D[k+'|t']=t.reshape(-1,3);D[k+'|v']=vi
np.savez_compressed(DVK+'/models/nhan-vat/nguon/Armor/uvdump.npz',**D);print('OBJ',len(D)//4)
