"""A13 anh kiem chung. blender -b ... "<hair test.blend>" -P a13_shots.py -- <out prefix> <old|new|both> [views] [res] [lod]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,math,sys,numpy as np
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];out,mode=a[:2];views=(a[2] if len(a)>2 else 'front,q,side,back,top').split(',');res=int(a[3]) if len(a)>3 else 700;lod=int(a[4]) if len(a)>4 else 0
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type=='LIGHT':o.hide_render=True
for c in('hair card 2','tool','hair new'):bpy.data.collections[c].hide_render=True
def mat(n,c,r,me=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me;return m
skin=mat('sk',(.80,.56,.45),.5);steel=mat('st',(.10,.11,.15),.4,1);eye=mat('ey',(.75,.78,.85),.1)
for o in bpy.data.collections['Collection'].objects:
    if o.type=='MESH':
        for s in o.material_slots:s.link='OBJECT';s.material=skin if o.name=='body_low1' else eye if o.name=='eyes' else steel
vis={o.name:o.visible_get() for o in bpy.data.collections['hair card'].all_objects}
for o in list(bpy.data.collections['hair card'].all_objects):o.hide_render=mode=='new' or not vis[o.name]
if mode=='old':
    for m in bpy.data.materials:
        if m.name.split('.')[0].endswith(('hair 001','hair 002','hair 02')) and m.node_tree:
            nt=m.node_tree;b=nt.nodes.get('Principled BSDF');m.surface_render_method='DITHERED'
            for l in list(nt.links):
                if l.to_socket==b.inputs['Alpha']:
                    g=nt.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.33;f=l.from_socket;nt.links.new(f,g.inputs[0]);nt.links.new(g.outputs[0],b.inputs['Alpha'])
else:
    n=['hair_mesh','hair_mesh_LOD1','hair_mesh_LOD2'][lod]
    with bpy.data.libraries.load(DVK+'/models/nhan-vat/blender/Knight_Hair.blend') as(s,d):d.objects=[n]
    h=d.objects[0];sc.collection.objects.link(h);h.hide_render=False
    if 'bend' in a:
        J=__import__('json').load(open(DVK+'/models/nhan-vat/fbx/Hair/hair_bones.json',encoding='utf8'))['xuong'];ang={'hair_lock_l':(-18,0,-10),'hair_lock_r':(-18,0,-10),'hair_bun':(9,0,7)}
        nm={g.index:g.name for g in h.vertex_groups}
        for v in h.data.vertices:
            for g in v.groups:
                q=J[nm[g.group]];o_=Vector(q['goc']);Rm=__import__('mathutils').Euler([math.radians(x) for x in ang[nm[g.group]]]).to_matrix();v.co=v.co.lerp(o_+Rm@(v.co-o_),g.weight)
    if 'acc' in a:
        S=Vector(sc.get('s',(-5.4277e-05,.306203,-.0027221)));BM=Matrix.Translation(-S)@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,1.765),(0,0,0,1)))
        for f,c in(('SM_Crown',(.45,.47,.52)),('SM_EarFeather',(.55,.65,.85))):
            old=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=DVK+'/models/nhan-vat/fbx/PhuKien/'+f+'.fbx')
            for o in set(bpy.data.objects)-old:
                o.matrix_world=BM@o.matrix_world
                for s in o.material_slots:s.material=mat(f,c,.3,1 if 'Cr' in f else 0)
for n,r,e in(('k',(50,0,35),3.0),('f',(60,0,-60),1.3),('b',(50,0,180),2.2)):
    d=bpy.data.lights.new(n,'SUN');d.energy=e;d.angle=.05;o=bpy.data.objects.new(n,d);o.rotation_euler=[math.radians(x) for x in r];sc.collection.objects.link(o)
cam=bpy.data.objects.new('cv',bpy.data.cameras.new('cv'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
sc.world=sc.world or bpy.data.worlds.new('w');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.30,.31,.34,1);bg.inputs[1].default_value=.7
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=32;sc.render.resolution_x=sc.render.resolution_y=res;sc.view_settings.view_transform='Standard'
C=Vector((0,-.31,1.82))
V={'front':(0,.03,.42,C),'q':(40,.08,.42,C),'side':(90,.03,.42,C),'sideR':(-90,.03,.42,C),'qR':(-50,.05,.42,C),'back':(180,.05,.42,C),'bq':(140,.15,.42,C),'top':(0,12,.36,Vector((0,-.31,1.9))),'topb':(180,1.2,.36,Vector((0,-.30,1.88))),
 'root':(0,.8,.18,Vector((0,-.42,1.92))),'ear':(75,.05,.20,Vector((.08,-.36,1.82))),'bun':(170,.1,.16,Vector((0,-.2,1.83))),'braidL':(75,.25,.26,Vector((.05,-.32,1.88))),'braidR':(-75,.25,.26,Vector((-.05,-.32,1.88))),'braidB':(150,.35,.26,Vector((.03,-.25,1.87))),'c21':(-68,.22,.36,Vector((0,-.31,1.85))),'c39':(-42,.30,.36,Vector((0,-.31,1.86))),'c58':(118,.22,.36,Vector((0,-.31,1.85))),'nape':(180,-.5,.22,Vector((0,-.23,1.79)))}
for n in views:
    an,el,s,c=V[n];an=math.radians(an);d=Vector((math.sin(an),-math.cos(an),el)).normalized()
    if n=='top':d=Vector((0,-.01,1)).normalized()
    cam.data.ortho_scale=s;cam.location=c+d*2;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
