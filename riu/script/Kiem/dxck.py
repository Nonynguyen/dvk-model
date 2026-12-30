# so normal texture (doc kieu DX va GL) voi luoi HIGH: ban tia tu mat LOW, so huong
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, numpy as np, random, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=DVK+"/"
bpy.ops.wm.open_mainfile(filepath=R+"models/riu/tmp/Riu_High.blend"); dg=bpy.context.evaluated_depsgraph_get()
hs=[(o.name,BVHTree.FromObject(o,dg)) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('HIGH_') and any(k in o.name.lower() for k in ('wing','dia'))]; print("CK high",[h[0] for h in hs])
old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=R+"models/riu/fbx/SM_RiuVong.fbx"); o=(set(bpy.data.objects)-old).pop(); m=o.data; M=o.matrix_world; N=M.to_3x3().inverted().transposed()
im=bpy.data.images.load(R+"models/riu/textures/T_Riu_N.png"); im.colorspace_settings.name='Non-Color'; W,H=im.size; P=np.empty(W*H*4,np.float32); im.pixels.foreach_get(P); P=P.reshape(H,W,4)
m.calc_tangents(); uv=m.uv_layers[0].data; random.seed(1); acc={'DX':[],'GL':[],'phang':[]}; ps=[p for p in m.polygons if p.area>1e-6]
for p in random.choices(ps,weights=[p.area for p in ps],k=60000):
    a,b=random.random(),random.random()
    if a+b>1:a,b=1-a,1-b
    w=(1-a-b,a,b); li=list(p.loop_indices); co=sum((m.vertices[m.loops[l].vertex_index].co*k for l,k in zip(li,w)),Vector()); n=sum((m.loops[l].normal*k for l,k in zip(li,w)),Vector()).normalized(); t=sum((m.loops[l].tangent*k for l,k in zip(li,w)),Vector()); bt=n.cross(t)*m.loops[li[0]].bitangent_sign
    u=sum((uv[l].uv*k for l,k in zip(li,w)),Vector((0,0))); q=P[min(int(u.y*H),H-1),min(int(u.x*W),W-1),:3]*2-1
    if abs(q[1])<.2: continue
    c=M@co; g=(N@n).normalized(); best=None
    for _,h in hs:
        r=h.find_nearest(c,.004)
        if r[0] is not None and (best is None or r[3]<best[3]): best=r
    if best is None or best[1].dot(g)<.2: continue
    for k,s in (('DX',-1),('GL',1)): acc[k].append((N@(t*float(q[0])+bt*float(q[1]*s)+n*float(q[2]))).normalized().dot(best[1]))
    acc['phang'].append(g.dot(best[1]))
print("CK",{k:(len(v),round(float(np.mean(v)),4)) for k,v in acc.items()})
