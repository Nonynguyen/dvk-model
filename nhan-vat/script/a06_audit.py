import bpy,bmesh,json,sys,collections
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
res=[]
for o in sorted(bpy.data.collections['LOW'].all_objects,key=lambda o:o.name):
    if o.type!='MESH':continue
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    mats=collections.Counter((me.materials[p.material_index].name if p.material_index<len(me.materials) and me.materials[p.material_index] else None) for p in me.polygons)
    uv={}
    for l in me.uv_layers:
        n=len(l.data)
        if not n:continue
        a=[0.0]*(2*n);l.data.foreach_get('uv',a);u=a[::2];v=a[1::2]
        uv[l.name]=[round(x,3) for x in (min(u),max(u),min(v),max(v))]
    vol=bm.calc_volume(signed=True)
    keys=collections.Counter(tuple(sorted(v.index for v in f.verts)) for f in bm.faces)
    res.append(dict(name=o.name,verts=len(me.vertices),tris=sum(len(p.vertices)-2 for p in me.polygons),mats=dict(mats),uv=uv,active=me.uv_layers.active.name if me.uv_layers.active else None,render=[l.name for l in me.uv_layers if l.active_render],
     boundary=sum(e.is_boundary for e in bm.edges),nonman=sum(len(e.link_faces)>2 for e in bm.edges),flip=sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous),loose=sum(not v.link_faces for v in bm.verts),dup=sum(c-1 for c in keys.values()),zero=sum(f.calc_area()<1e-12 for f in bm.faces),vol=vol,det=o.matrix_world.determinant(),mods=[m.type for m in o.modifiers],parent=o.parent.name if o.parent else None))
    bm.free()
json.dump(res,open(out,'w',encoding='utf8'),indent=1,ensure_ascii=False)
for r in res:print('ROW',r['name'],r['tris'],r['mats'],r['uv'],r['active'],r['render'],'b',r['boundary'],'nm',r['nonman'],'fl',r['flip'],'lo',r['loose'],'dup',r['dup'],'z',r['zero'],'V%.1e'%r['vol'],'det%.2f'%r['det'],r['mods'])
hi=[(o.name,len(o.data.polygons)) for o in bpy.data.collections['HIGH'].all_objects if o.type=='MESH'];print('HIGH',len(hi),hi)
for m in bpy.data.materials:
    if m.node_tree and m.users:print('MAT',m.name,m.users,[(n.image.name,tuple(n.image.size)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image])
