"""Render the knight with exported textures. Args: outdir views(comma) [res]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=a[0];views=a[1].split(',');res=int(a[2]) if len(a)>2 else 1000
T=DVK+'/models/nhan-vat/textures/'
bpy.ops.wm.open_mainfile(filepath=DVK+'/models/nhan-vat/blender/Knight_v003.blend')
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name not in('body_low1','eyes'):bpy.data.objects.remove(o)
b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=DVK+'/models/nhan-vat/fbx/Knight_paint_low.fbx');new=set(bpy.data.objects)-b
for n in ('body_low1','eyes'):
    o=bpy.data.objects[n]
    for c in list(o.users_collection):c.objects.unlink(o)
    sc.collection.objects.link(o);o.hide_render=False
def mat(m,p,s,two=False):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;bs=N('ShaderNodeBsdfPrincipled');L(bs.outputs[0],N('ShaderNodeOutputMaterial').inputs[0])
    def im(k,cs):
        i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{T}{p}/T_{s}_{k}.png',check_existing=True);i.image.colorspace_settings.name=cs;return i
    L(im('BC','sRGB').outputs[0],bs.inputs['Base Color']);o=N('ShaderNodeSeparateColor');L(im('ORM','Non-Color').outputs[0],o.inputs[0]);L(o.outputs[1],bs.inputs['Roughness']);L(o.outputs[2],bs.inputs['Metallic'])
    f=N('ShaderNodeSeparateColor');L(im('N','Non-Color').outputs[0],f.inputs[0]);inv=N('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L(f.outputs[1],inv.inputs[1]);c=N('ShaderNodeCombineColor');L(f.outputs[0],c.inputs[0]);L(inv.outputs[0],c.inputs[1]);L(f.outputs[2],c.inputs[2])
    nm=N('ShaderNodeNormalMap');nm.inputs[0].default_value=0 if (len(a)>3 and a[3]==s) else 1;L(c.outputs[0],nm.inputs[1]);L(nm.outputs[0],bs.inputs['Normal'])
for s in('ArmorUpper','ArmorLower','Cloth','PK'):
    if os.path.exists(f'{T}Knight/T_{s}_BC.png'):mat(bpy.data.materials[s],'Knight',s)
for m,s,c in(('head','Head',(.84,.62,.51)),('body1','Body',(.84,.62,.51)),('eyes1','Eye',(.07,.14,.46))):
    if all(os.path.exists(f'{T}Skin/T_{s}_{k}.png') for k in('BC','N','ORM')):mat(bpy.data.materials[m],'Skin',s)
    else:
        q=bpy.data.materials[m].node_tree.nodes['Principled BSDF'];[bpy.data.materials[m].node_tree.links.remove(l) for l in list(q.inputs['Base Color'].links)];q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.45
b=set(bpy.data.objects);hf=DVK+'/models/ban-tho/xuat/Character/SM_HairTemp.fbx'
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];env=sc.world.node_tree.nodes.new('ShaderNodeTexEnvironment')
import glob
h=glob.glob('C:/Program Files/Blender Foundation/Blender 5.2/5.2/datafiles/studiolights/world/*.exr');env.image=bpy.data.images.load([x for x in h if 'studio' in x or 'interior' in x][0]);sc.world.node_tree.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.7
nt=sc.world.node_tree;lp=nt.nodes.new('ShaderNodeLightPath');b2=nt.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(.03,.032,.04,1);mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);nt.links.new(bg.outputs[0],mx.inputs[1]);nt.links.new(b2.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
for r,e,c in(((48,0,35),3.2,(1,.93,.84)),((55,0,-70),1.0,(.8,.88,1)),((60,0,165),2.4,(1,.95,.9))):
    d=bpy.data.lights.new('l','SUN');d.energy=e;d.color=c;d.angle=.1;o=bpy.data.objects.new('l',d);o.rotation_euler=[math.radians(x) for x in r];sc.collection.objects.link(o)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=32;sc.render.film_transparent=False;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
opt=dict(x.split('=',1) for x in a[4:])
if 'noshadow' in opt:
    for l in bpy.data.lights:l.use_shadow=False
if 'khan' in opt:
    old=bpy.data.objects['khan_low']
    with bpy.data.libraries.load(opt['khan']) as (f,t):t.objects=['khan_v2']
    k=t.objects[0];sc.collection.objects.link(k);k.data.materials.append(bpy.data.materials['Cloth']);old.hide_render=True
V={'front':((0,0,.98),0,2.1),'back':((0,0,.98),180,2.1),'chest':((0,0,1.32),-12,.72),'backup':((0,0,1.35),165,.8),'knee':((0,0,.42),8,.9),'side':((0,0,.98),90,2.1),'pauld':((-.28,0,1.42),-40,.55),'front2':((0,0,1.15),-20,1.15),'khanf':((-.33,0,1.0),0,.55),'khan':((-.3,.1,.75),200,.8),'skirt':((0,0,.75),180,1.2)}
for v in views:
    p,az,sz=V[v];az=math.radians(az);d=Vector((math.sin(az),-math.cos(az),.06)).normalized();cam.location=Vector(p)+d*4;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=sz;tall=v in('front','back','side');sc.render.resolution_x=int(res*.75) if tall else res;sc.render.resolution_y=res;sc.render.filepath=f'{out}/{v}.png';bpy.ops.render.render(write_still=True)
print('LOOK ok')
