import bpy,numpy as np
b=set(bpy.data.objects)
for f in ['body low','clothes low','PK low','vien ngoc fix']:
    x=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f'E:/Model/Ghostblade fix new/02_GEO/Bake/Low/{f}.fbx');bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-x:
        if o.type=='MESH':print('R',f,o.name,len(o.data.vertices),[l.name for l in o.data.uv_layers],[m.name for m in o.data.materials],[round(v,3) for v in o.dimensions])
o=bpy.data.objects['body_low1'];print('R body_low1',len(o.data.vertices),[l.name for l in o.data.uv_layers],[round(v,3) for v in o.dimensions],o.modifiers[0].uv_smooth,o.modifiers[0].subdivision_type)
def uv(o):
    l=o.data.uv_layers.active.data;a=np.empty(2*len(l));l.foreach_get('uv',a);return a.reshape(-1,2)
for r in set(bpy.data.objects)-b:
    if r.type=='MESH' and 'body' in r.name.lower():
        u=uv(r);w=uv(o);print('R uv',r.name,u.min(0),u.max(0),'cur',w.min(0),w.max(0))
        from mathutils.kdtree import KDTree
        k=KDTree(len(u));[k.insert((*p,0),i) for i,p in enumerate(u)];k.balance();d=np.array([k.find((*p,0))[2] for p in w]);print('R nearest uv dist pct',np.percentile(d,[50,90,99,100]))
