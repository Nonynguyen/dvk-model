"""Knight_v004: LOW copy with one paint material per object; writes uv_slots.csv and the checker renders."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,csv,collections,math,numpy as np
from mathutils import Vector
R=DVK+'/';O=R+'kit/reports/A06/01/'
S={'armor_upper1':'ArmorUpper','blinn35':'ArmorUpper','blinn29':'ArmorLower','blinn34':'Cloth','blinn31':'PK','head':'Head','body1':'Body','eyes1':'Eye'}
sc=bpy.context.scene;lo=[o for o in bpy.data.collections['LOW'].all_objects if o.type=='MESH']
for o in lo:
    if o.animation_data:o.animation_data_clear()
    if o.name=='giap_canh_tay_02':o.location.z=.9466
bpy.context.view_layer.update();col=bpy.data.collections.new('LOW_v004');sc.collection.children.link(col);mats={v:bpy.data.materials.new('M_'+v) for v in dict.fromkeys(S.values())};rows=[];new=[]
with bpy.data.libraries.load(R+'models/nhan-vat/blender/Khan_v2.blend') as (f,t):t.objects=['khan_v2']
KH=t.objects[0].data
for o in sorted(lo,key=lambda o:o.name):
    if o.name=='khan':  # finer veil, already in world space
        KH.materials.clear();[KH.materials.append(m) for m in o.data.materials];o.data=KH;o.matrix_world=__import__('mathutils').Matrix()
    me=o.data.copy();n=o.name.replace('.','_');n=n if n.endswith('_low') else n+'_low';c=bpy.data.objects.new(n,me);col.objects.link(c);me.transform(o.matrix_world);new.append(c)
    old=[o.data.materials[p.material_index].name for p in me.polygons];want=[S.get(m,m) for m in old]
    if o.name not in('body_low1','eyes'):want=[collections.Counter(want).most_common(1)[0][0]]*len(want)
    us=list(dict.fromkeys(want));me.materials.clear();[me.materials.append(mats[u]) for u in us];me.polygons.foreach_set('material_index',[us.index(w) for w in want])
    keep=me.uv_layers.active.name
    for x in [x.name for x in me.uv_layers if x.name!=keep]:me.uv_layers.remove(me.uv_layers[x])
    me.uv_layers[0].name='UVMap';uv=np.empty(2*len(me.loops));me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    li=np.repeat(np.arange(len(me.polygons)),[p.loop_total for p in me.polygons])
    for i,u in enumerate(us):
        f=[k for k,w in enumerate(want) if w==u];q=uv[np.isin(li,f)]
        rows.append([o.name,n,i,u,'|'.join(f'{a}:{b}' for a,b in collections.Counter(old[k] for k in f).items()),keep,len(me.vertices),len(f),sum(me.polygons[k].loop_total-2 for k in f),*np.round([*q.min(0),*q.max(0)],4),'yes' if q.min()>=-1e-4 and q.max()<=1.0001 else 'NO'])
src=bpy.data.objects['orrnament_mui_chan_low'];me=src.data.copy();c=bpy.data.objects.new('orrnament_mui_chan_L_mirror_low',me);col.objects.link(c);new.append(c)
from mathutils import Matrix
me.transform(Matrix.Scale(-1,4,(1,0,0)));me.flip_normals();rows.append(['(ban doi xung cua orrnament_mui_chan)',c.name]+[x for x in next(r for r in rows if r[1]==src.name)[2:]])
with open(O+'uv_slots.csv','w',newline='',encoding='utf-8-sig') as h:csv.writer(h).writerows([['object_v003','object_v004','slot','set','old_material:faces','old_uv','verts','faces','tris','umin','vmin','umax','vmax','in_0_1']]+rows)
print('SETS',{s:sum(r[7] for r in rows if r[3]==s) for s in mats},'outside',[r[1] for r in rows if r[-1]=='NO'])
bpy.ops.wm.save_as_mainfile(filepath=R+'models/nhan-vat/blender/Knight_v004.blend',copy=True)
im=bpy.data.images.new('chk',2048,2048);im.generated_type='COLOR_GRID'
for m in mats.values():
    m.use_nodes=True;t=m.node_tree;x=t.nodes.new('ShaderNodeTexImage');x.image=im;b=t.nodes['Principled BSDF'];t.links.new(x.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.8
for o in bpy.data.objects:o.hide_render=o not in new
for l in bpy.context.view_layer.layer_collection.children:l.exclude=l.name!='LOW_v004'
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.55,1)
d=bpy.data.lights.new('l','SUN');d.energy=2.5;l=bpy.data.objects.new('l',d);l.rotation_euler=(.8,0,.5);sc.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=8;sc.view_settings.view_transform='Standard'
for v,p,a,z,w,h in(('truoc',(0,0,.95),0,2.0,750,1000),('sau',(0,0,.95),180,2.0,750,1000),('mat_vai',(0,0,1.5),-15,.6,1000,1000),('giay',(0,0,.1),0,.6,1000,1000)):
    a=math.radians(a);e=Vector((math.sin(a),-math.cos(a),.05)).normalized();cam.location=Vector(p)+e*4;cam.rotation_euler=(-e).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=z;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=O+'chk_'+v+'.png';bpy.ops.render.render(write_still=True)
print('V004 ok')
