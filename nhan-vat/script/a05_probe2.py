import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,os,math,numpy as np
from mathutils import Vector
C=bpy.data.collections['Collection'];bpy.context.view_layer.update()
import bmesh
for n in('chains_4','chain_dress_3','chains_tay_2'):
    bm=bmesh.new();bm.from_mesh(bpy.data.objects[n].data);bm.verts.ensure_lookup_table()
    def loop(e):
        s=e;v=e.verts[1];k=1
        while True:
            nx=[x for x in v.link_edges if not set(x.link_faces)&set(e.link_faces)]
            if len(nx)!=1:return 'val%d'%len(v.link_edges)
            e=nx[0];v=e.other_vert(v)
            if e==s:return k
            k+=1
    print('GRID',n,[loop(e) for e in bm.verts[0].link_edges],[round(e.calc_length()*1000,2) for e in bm.verts[0].link_edges])
    uv=bm.loops.layers.uv.active;a=[l[uv].uv for f in bm.faces for l in f.loops];print(' UV',[round(min(u[i] for u in a),3) for i in(0,1)],[round(max(u[i] for u in a),3) for i in(0,1)])
def bb(o):
    v=[o.matrix_world@x.co for x in o.data.vertices];return [round(min(p[i] for p in v),3) for i in range(3)],[round(max(p[i] for p in v),3) for i in range(3)],len(v)
P=r'E:\Model\Ghostblade fix new\02_GEO'
for f in(P+r'\Bake\High\Armor\armor upper\giap canh tay 02 high.fbx',P+r'\Bake\High\Armor\armor upper\giap canh tay 01 high.fbx',P+r'\Export\Armor\Righ arm\Armor_ cang tay.fbx',P+r'\Export\Armor\Righ arm\Armor_ giap canh tay.fbx',P+r'\Export\Armor\Righ arm\Armor_ bap tay.fbx'):
    old=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f);bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-old:
        if o.type=='MESH':print('REF',os.path.basename(f),o.name,bb(o))
        o.hide_render=True
sc=bpy.context.scene
for o in bpy.data.objects:o.hide_render=o.name not in C.objects
names=('giap_canh_tay_01','giap_canh_tay_02','giap_bao_ve_khuy_tay','giap_gang_tay','mieng_vai_tay')
for n in names:
    m=bpy.data.materials.new(n);m.diffuse_color={'giap_canh_tay_02':(1,.1,.05,1),'giap_canh_tay_01':(.1,.5,1,1),'giap_bao_ve_khuy_tay':(.2,.9,.2,1),'giap_gang_tay':(.9,.8,.1,1),'mieng_vai_tay':(.8,.2,.9,1)}[n]
    for s in C.objects[n].material_slots:s.material=m
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True;sc.render.resolution_x=sc.render.resolution_y=800
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.3
for i,a in enumerate((-20,200)):
    r=math.radians(a);cam.location=Vector((-.4,-.3,.95))+Vector((5*math.sin(r),-5*math.cos(r),0));cam.rotation_euler=(math.pi/2,0,r);sc.render.filepath=DVK+f'/kit/reports/A05/01/arm_{i}.png';bpy.ops.render.render(write_still=True)
