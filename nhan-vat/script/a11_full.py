"""Whole knight: Knight_v004 + painted textures + new hair + lashes + crown + feather. Args: outdir views res [skin_tex_dir]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,sys,math,os,glob
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];out,views,res=a[0],a[1].split(','),int(a[2]);R=DVK+'/';T=R+'models/nhan-vat/textures/';SK=a[3]+'/' if len(a)>3 else T+'Skin/'
bpy.ops.wm.open_mainfile(filepath=R+'models/nhan-vat/blender/Knight_v004.blend');sc=bpy.context.scene;col=bpy.data.collections['LOW_v004']
for o in list(bpy.data.objects):
    if o.name not in col.objects:bpy.data.objects.remove(o)
def hx(h):return tuple(((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in(int(h[i:i+2],16)/255 for i in(0,2,4)))
def pbr(m,p=None,s=None,col=(.6,.5,.45),met=0,ro=.4,sss=0,alpha=False):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;b=N('ShaderNodeBsdfPrincipled');L(b.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.36,.2);b.inputs['Subsurface Scale'].default_value=.006
    f=lambda k:f'{p}T_{s}_{k}.png'
    if not s or not os.path.exists(f('BC')):
        if s:print('MISSING',s)
        return
    def im(k,cs):i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(f(k),check_existing=True);i.image.colorspace_settings.name=cs;return i
    c=im('BC','sRGB');L(c.outputs[0],b.inputs['Base Color'])
    if os.path.exists(f('ORM')):o=N('ShaderNodeSeparateColor');L(im('ORM','Non-Color').outputs[0],o.inputs[0]);L(o.outputs[1],b.inputs['Roughness']);L(o.outputs[2],b.inputs['Metallic'])
    if os.path.exists(f('N')):
        x=N('ShaderNodeSeparateColor');L(im('N','Non-Color').outputs[0],x.inputs[0]);v=N('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;L(x.outputs[1],v.inputs[1]);y=N('ShaderNodeCombineColor');L(x.outputs[0],y.inputs[0]);L(v.outputs[0],y.inputs[1]);L(x.outputs[2],y.inputs[2]);n=N('ShaderNodeNormalMap');L(y.outputs[0],n.inputs[1]);L(n.outputs[0],b.inputs['Normal'])
D=bpy.data.materials
if 'oldbody' not in a:
    with bpy.data.libraries.load(R+'models/nhan-vat/blender/Body_under.blend') as(f,t):t.objects=['body_low1_fix']
    o=t.objects[0];sc.collection.objects.link(o);old=bpy.data.objects['body_low1_low'];nm=[{'head':'M_Head','body1':'M_Body'}.get((m.name if m else '').split('.')[0]) for m in o.data.materials]
    print('BODYMAT',nm)
    for i,x in enumerate(nm):o.data.materials[i]=D[x]
    bpy.data.objects.remove(old)
for s in('ArmorUpper','ArmorLower','Cloth','PK'):pbr(D['M_'+s],T+'Knight/',s)
for s in('Head','Body'):pbr(D['M_'+s],SK,s,col=(.80,.60,.50),sss=.4)
pbr(D['M_Eye'],SK,'Eye',col=(.25,.35,.5),ro=.1)
with bpy.data.libraries.load(R+'models/nhan-vat/blender/'+('Knight_Hair_v1_khong_bim.blend' if os.path.exists(R+'models/nhan-vat/blender/Knight_Hair_v1_khong_bim.blend') and 'nobraid' in a else 'Knight_Hair.blend')) as(f,t):t.objects=['hair_mesh']
h=t.objects[0];sc.collection.objects.link(h);h.hide_render=False
with bpy.data.libraries.load(R+'models/nhan-vat/blender/Knight_Eyelash.blend') as(f,t):t.objects=['eyelash_l','eyelash_r']
for o in t.objects:sc.collection.objects.link(o);o.data.materials.clear();o.data.materials.append(D['M_Head'])
S=Vector((-5.4277e-05,.306203,-.0027221));BM=Matrix.Translation(-S)@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,1.765),(0,0,0,1)))
M={'Silver':('B9BDC6',1,.25),'Gem':('0E5C8F',0,.06),'Feather':('A9BEDD',0,.55)}
for f in('SM_Crown','SM_EarFeather'):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=R+f'models/nhan-vat/fbx/PhuKien/{f}.fbx')
    for o in set(bpy.data.objects)-b:
        o.matrix_world=BM@o.matrix_world
        for s in o.material_slots:
            k=[x for x in M if x in s.material.name]
            if k:c,m,r=M[k[0]];pbr(s.material,col=hx(c),met=m,ro=r)
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;nt=sc.world.node_tree;bg=nt.nodes['Background'];env=nt.nodes.new('ShaderNodeTexEnvironment');g=glob.glob('C:/Program Files/Blender Foundation/Blender 5.2/5.2/datafiles/studiolights/world/*.exr');env.image=bpy.data.images.load([x for x in g if 'studio' in x or 'interior' in x][0]);nt.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.65
lp=nt.nodes.new('ShaderNodeLightPath');b2=nt.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(.022,.022,.026,1);mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);nt.links.new(bg.outputs[0],mx.inputs[1]);nt.links.new(b2.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
for r,e,c in(((48,0,35),3,(1,.92,.82)),((55,0,-70),.9,(.8,.88,1)),((60,0,165),2.6,(1,.93,.85))):
    d=bpy.data.lights.new('l','SUN');d.energy=e;d.color=c;d.angle=.08;o=bpy.data.objects.new('l',d);o.rotation_euler=[math.radians(x) for x in r];sc.collection.objects.link(o)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=85;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=48;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
V={'front':((0,-.1,1.0),-12,2.25,.75),'back':((0,-.1,1.0),160,2.25,.75),'left':((0,-.1,1.0),55,2.25,.75),'bust':((0,-.3,1.62),-20,.78,1),'waist':((0,-.25,1.1),-15,.95,1),'collar':((0,-.3,1.68),-15,.32,1),'head34':((0,-.28,1.86),-50,.5,1),'headb':((0,-.25,1.86),140,.5,1),'hip':((.2,-.2,.85),60,.7,1),'face':((0,-.35,1.8),-18,.42,1)}
for v in views:
    p,az,sz,asp=V[v];az=math.radians(az);d=Vector((math.sin(az),-math.cos(az),.05)).normalized();cam.location=Vector(p)+d*(sz*85/36);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;sc.render.resolution_x=int(res*asp);sc.render.resolution_y=res;sc.render.filepath=f'{out}/{v}.png';bpy.ops.render.render(write_still=True)
print('FULL ok',os.path.basename(env.image.filepath))
