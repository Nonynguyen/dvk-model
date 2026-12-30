import bpy,os,json,numpy as np
from collections import Counter
C=bpy.data.collections['Collection']; bpy.context.view_layer.update()
def islands(me):
    n=len(me.vertices);p=np.arange(n);e=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(p[e[:,0]],p[e[:,1]]);q=p.copy();np.minimum.at(q,e[:,0],m);np.minimum.at(q,e[:,1],m);q=q[q]
        if (q==p).all():return p
        p=q
def co(o):
    v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);return v@M[:3,:3].T+M[:3,3]
for o in sorted(C.objects,key=lambda o:o.name):
    if o.type=='MESH' and o.name.startswith(('chain_','chains_')):
        L=islands(o.data);v=co(o);ids,cn=np.unique(L,return_counts=True);d=[]
        for i in ids[:200]:
            p=v[L==i];s=np.linalg.svd(p-p.mean(0),full_matrices=False);q=(p-p.mean(0))@s[2].T;d.append(np.ptp(q,axis=0)*1000)
        print('CH',o.name,'links',len(ids),'verts/link',Counter(cn.tolist()).most_common(3),'mm',np.round(np.median(d,0),2),'mods',[m.type for m in o.modifiers],'uv',[u.name for u in o.data.uv_layers])
def bb(o):v=co(o);return np.round(v.min(0),3).tolist(),np.round(v.max(0),3).tolist(),len(v)
for n in('mong_tay','giap_canh_tay_02','giap_canh_tay_01','hand_low','giap_gang_tay','eyes','body_low1'):
    o=bpy.data.objects[n];print('BB',n,bb(o),'islands',len(np.unique(islands(o.data))),'hidden',o.hide_viewport,o.hide_get())
B=r'E:\Model\Ghostblade fix new\02_GEO\Bake\Low'
for f in('armor upper low.fbx','body low.fbx','PK low.fbx'):
    old=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=os.path.join(B,f));bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-old:
        if o.type=='MESH' and any(k in o.name.lower() for k in('canh_tay','mong','nail','body','hand')):print('REF',f,o.name,bb(o))
