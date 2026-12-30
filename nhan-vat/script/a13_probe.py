import bpy,collections
def walk(c,d=0):
    ob=list(c.objects);t=collections.Counter(o.type for o in ob)
    print('C','  '*d+c.name,dict(t),'hide_vp',c.hide_viewport,'hide_r',c.hide_render)
    for k in c.children:walk(k,d+1)
walk(bpy.context.scene.collection)
def lcs(l,d=0):
    if l.exclude or l.hide_viewport:print('LC',l.name,'exclude',l.exclude,'hide',l.hide_viewport)
    for k in l.children:lcs(k,d+1)
lcs(bpy.context.view_layer.layer_collection)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for c in bpy.data.collections:
    if 'new' in c.name.lower():
        print('== ',c.name)
        for o in sorted(c.all_objects,key=lambda o:o.name):
            r=[o.name,o.type,'vis',o.visible_get(),'par',o.parent.name if o.parent else None,[round(x,3) for x in o.matrix_world.translation],[round(x,3) for x in o.dimensions],[(m.type,m.name,getattr(getattr(m,'node_group',None),'name',None)) for m in o.modifiers],[s.material.name if s.material else None for s in o.material_slots]]
            if o.type=='MESH':r+=[len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons),[l.name for l in o.data.uv_layers]]
            if o.type=='CURVE':r+=[len(o.data.splines),o.data.bevel_mode,o.data.bevel_depth,o.data.bevel_object.name if o.data.bevel_object else None,o.data.taper_object.name if o.data.taper_object else None]
            print('O',r)
for i in bpy.data.images:print('IMG',i.name,tuple(i.size),i.filepath,i.colorspace_settings.name,'users',i.users,bool(i.packed_file))
for m in bpy.data.materials:
    if 'hair' in m.name.lower() and m.node_tree:print('M',m.name,m.users,[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])
