import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,collections
S={'armor_upper1':'ArmorUpper','blinn35':'ArmorUpper','blinn29':'ArmorLower','blinn34':'Cloth','blinn31':'PK'}
lo=[o for o in bpy.data.collections['LOW'].all_objects if o.type=='MESH' and o.name not in('body_low1','eyes')]
mats={v:bpy.data.materials.new(v) for v in set(S.values())}
bpy.context.view_layer.update();n=collections.Counter();out=[]
for o in lo:
    if o.animation_data:o.animation_data_clear()
    if o.name=='giap_canh_tay_02':o.location.z=.9466
bpy.context.view_layer.update()
for o in lo:
    me=o.data.copy();c=bpy.data.objects.new(o.name.replace('.','_')+'_low',me);bpy.context.scene.collection.objects.link(c);me.transform(o.matrix_world)
    names={m.name for m in o.data.materials if m};u=[o.data.materials[p.material_index].name for p in me.polygons]
    s=S[collections.Counter(u).most_common(1)[0][0]];me.materials.clear();me.materials.append(mats[s])
    me.polygons.foreach_set('material_index',[0]*len(me.polygons));l=me.uv_layers.active;keep=l.name
    for x in [x.name for x in me.uv_layers if x.name!=keep]:me.uv_layers.remove(me.uv_layers[x])
    me.uv_layers[0].name='UVMap';out.append(c);n[s]+=len(me.polygons)
bpy.ops.object.select_all(action='DESELECT')
for c in out:c.select_set(True)
print('SETS',dict(n),'z tay_02',[round(v,3) for v in max((c for c in out if 'canh_tay_02' in c.name),key=len and (lambda c:0)).bound_box[0]])
bpy.ops.export_scene.fbx(filepath=DVK+'/models/nhan-vat/fbx/Knight_paint_low.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='OFF',use_tspace=True,use_triangles=True,add_leaf_bones=False,bake_anim=False,path_mode='STRIP')
