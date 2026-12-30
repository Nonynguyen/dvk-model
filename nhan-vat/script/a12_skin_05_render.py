"""a12_skin_05_render.py -- texdir outprefix anh_sang(trung_tinh|am|studio) view[,view] [engine=EEVEE|CYCLES] [mode=full|normal|ao|clay] [res]
Render kiểm tra da: LUÔN đủ giáp, váy và tóc. Không lưu blend."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,sys,math,os,glob
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];tex,pre,lit,views=a[:4];eng=a[4] if len(a)>4 else 'EEVEE';mode=a[5] if len(a)>5 else 'full';res=int(a[6]) if len(a)>6 else 900
D=bpy.data;sc=bpy.context.scene;S=DVK+'/';KN=S+'models/nhan-vat/textures/Knight/'
for c in('hair card 2','tool','hair new','REJECTED','HIGH'):
    if c in D.collections:D.collections[c].hide_render=True
B1=DVK+'/models/nhan-vat/blender/Body_under.blend';HF=DVK+'/models/nhan-vat/blender/Knight_Hair.blend';NEW=set()
with D.libraries.load(B1) as(fr,to):to.objects=['body_low1_fix']
with D.libraries.load(HF) as(fr,to2):to2.objects=['hair_mesh']
b1,hm1=to.objects[0],to2.objects[0]
for o in(b1,hm1):sc.collection.objects.link(o);NEW.add(o.name)
for i,n in enumerate(('head','body1')):b1.data.materials[i]=D.materials[n]
D.objects.remove(D.objects['body_low1'])  # thân cuối thay thân gốc, tóc thật thay tóc tạm
for c in D.collections:
    if 'hair' in c.name.lower():c.hide_render=True
low={o.name for o in D.collections['LOW'].objects}
for o in D.objects:
    if o.type=='LIGHT':o.hide_render=True
    if o.name in low:o.hide_render=False
for l in(b1.name,'dress','armor_dress','giap_body'):assert not D.objects[l].hide_render
def img(p,srgb):
    i=D.images.load(p,check_existing=True);i.colorspace_settings.name='sRGB' if srgb else 'Non-Color';return i
def pbr(m,bc=None,n=None,orm=None,col=(.5,.5,.5),met=0,ro=.5,sss=None,dx=True,rad=.004,coat=0,ior=1.45):
    m.use_nodes=True;t=m.node_tree;keepn=None
    if n is None:
        for x in t.nodes:
            if x.type=='TEX_IMAGE' and x.image and 'normal' in x.image.filepath.lower():keepn=x.image
    t.nodes.clear();N=t.nodes.new;L=t.links.new;p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');L(p.outputs[0],o.inputs[0])
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=ro;p.inputs['IOR'].default_value=ior;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.04
    def ti(i):
        x=N('ShaderNodeTexImage');x.image=i;x.interpolation='Cubic';return x
    if bc:L(ti(img(bc,True)).outputs[0],p.inputs['Base Color'])
    if orm:
        s=N('ShaderNodeSeparateColor');L(ti(img(orm,False)).outputs[0],s.inputs[0]);L(s.outputs[1],p.inputs['Roughness']);L(s.outputs[2],p.inputs['Metallic'])
        if bc:
            mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.6;L(p.inputs['Base Color'].links[0].from_socket,mx.inputs[6]);L(s.outputs[0],mx.inputs[7]);L(mx.outputs[2],p.inputs['Base Color'])
    if n or keepn:
        i=img(n,False) if n else keepn;i.colorspace_settings.name='Non-Color';c=ti(i).outputs[0]
        if n and dx:
            s=N('ShaderNodeSeparateColor');k=N('ShaderNodeCombineColor');v=N('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;L(c,s.inputs[0]);L(s.outputs[0],k.inputs[0]);L(s.outputs[1],v.inputs[1]);L(v.outputs[0],k.inputs[1]);L(s.outputs[2],k.inputs[2]);c=k.outputs[0]
        nm=N('ShaderNodeNormalMap');L(c,nm.inputs[1]);L(nm.outputs[0],p.inputs['Normal'])
    if sss:
        p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(1,.36,.2);p.inputs['Subsurface Scale'].default_value=rad
    return p
LS=DVK+'/models/nhan-vat/blender/Knight_Eyelash.blend';LN=set()
if mode=='full' and os.path.exists(LS):
    with bpy.data.libraries.load(LS) as (fr,to):to.objects=['eyelash_l','eyelash_r']
    for o in to.objects:sc.collection.objects.link(o);LN.add(o.name);o.data.materials[0]=D.materials['head']
hx=lambda h:tuple(((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in(int(h[i:i+2],16)/255 for i in(0,2,4)))
LOOK={'armor_upper1':('ArmorUpper','4A4E5E',1,.38),'blinn29':('ArmorLower','565A72',1,.36),'blinn34':('Cloth','7FA3CF',0,.4),'blinn31':('PK','6E7078',1,.35),'blinn35':('ArmorUpper','2B2D33',1,.45)}
skin={'head':'Head','body1':'Body','eyes1':'Eye'};B='E:/Model/Ghostblade fix new/02_GEO/Bake/Map/Body/'
for m in D.materials:
    b=m.name.split('.')[0]
    if b in skin:
        k=skin[b];f=lambda x:f'{tex}/T_{k}_{x}.png'
        if mode=='full' and os.path.exists(f('BC')):pbr(m,f('BC'),f('N'),f('ORM'),dx=not(len(a)>7 and a[7]=='sai_kenh'),sss=0 if k=='Eye' else .55,coat=1 if k=='Eye' else 0,ior=1.4)
        elif mode=='normal' and k!='Eye':pbr(m,None,B+('body_head' if k=='Head' else 'body_body1')+'_normal.png',col=(.6,.5,.45),dx=False)
        elif mode=='ao' and k!='Eye':
            p=pbr(m);x=m.node_tree.nodes.new('ShaderNodeTexImage');x.image=img(B+('body_head' if k=='Head' else 'body_body1')+'_ao.png',False);e=m.node_tree.nodes.new('ShaderNodeEmission');m.node_tree.links.new(x.outputs[0],e.inputs[0]);m.node_tree.links.new(e.outputs[0],[q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
        else:pbr(m,col=(.7,.7,.7) if k=='Eye' else (.6,.5,.45))
    elif b in LOOK:
        n,h,me,r=LOOK[b];f=lambda x:f'{KN}T_{n}_{x}.png'
        if os.path.exists(f('BC')) and os.path.exists(f('N')) and os.path.exists(f('ORM')):pbr(m,f('BC'),f('N'),f('ORM'))
        else:pbr(m,col=hx(h),met=me,ro=r)
hm=D.materials.new('a12_hair');pbr(hm,col=hx('9A9DA6'),ro=.42)
for o in D.objects:
    if o.type in('CURVE','MESH') and o.name not in low and o.name not in LN and o.name not in NEW and o.type!='EMPTY' and o.data and hasattr(o.data,'materials'):
        o.data.materials.clear();o.data.materials.append(hm)
W=sc.world=D.worlds.new('w');W.use_nodes=True;bg=W.node_tree.nodes['Background']
def area(loc,tgt,size,e,col):
    d=D.lights.new('a','AREA');d.size=size;d.shape='DISK';d.energy=e;d.color=col;o=D.objects.new('a',d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
T=(0,-.3,1.7)
if lit=='trung_tinh':
    bg.inputs[0].default_value=(.55,.57,.6,1);bg.inputs[1].default_value=.55
    area((-1.4,-2.2,2.7),T,1.2,55,(1,1,1));area((1.8,-1.6,1.9),T,1.6,22,(1,1,1));area((.6,1.4,2.6),T,.8,35,(1,1,1))
else:
    bg.inputs[0].default_value=(.16,.13,.11,1);bg.inputs[1].default_value=.7
    area((-.4,-2.1,2.9),T,.9,65,(1,.88,.74));area((-1.8,-.6,1.5),T,.8,14,(1,.6,.36));area((1.6,.9,2.4),T,.7,40,(.62,.76,1));area((1.4,-1.8,1.6),T,1.5,8,(1,.92,.85))
V={'c758':((0,-.35,1.81),-14,-3,1.05,125),'c939':((0,-.33,1.80),-26,8,1.25,130),'c921':((0,-.31,1.80),-62,4,1.3,130),'noi_co':((-.04,-.28,1.745),-105,5,.55,100),'noi_co_t':((0,-.33,1.735),-25,-12,.6,100),'lungz':((.02,-.2,1.5),165,5,.7,85),'tayz':((.70,-.42,1.2),-10,15,.55,100),# đích, góc ngang (âm = phía phải nhân vật), góc cao, khoảng cách, tiêu cự
 'face':((0,-.39,1.825),0,0,.95,85),'q_l':((0,-.38,1.82),40,2,.95,85),'q_r':((0,-.38,1.82),-38,3,1.0,85),'eye':((0,-.42,1.835),0,0,.5,100),'lip':((0,-.43,1.77),-15,0,.45,100),'ear':((-.08,-.34,1.82),-90,0,.8,85),
 '205921':((0,-.32,1.62),-62,4,2.1,75),'205939':((0,-.32,1.58),-26,2,2.3,75),'000758':((0,-.33,1.70),-14,0,1.45,75),'full':((0,-.25,1.02),-15,2,4.6,60),'neck':((0,-.3,1.70),20,0,1.2,85),'handL':((.66,-.42,1.18),20,10,.9,75),'back':((0,-.2,1.6),160,5,1.9,75),'armL':((.35,-.3,1.45),35,5,1.9,75),'legs':((.05,-.25,.75),15,2,2.2,75)}
cam=D.objects.new('cv',D.cameras.new('cv'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01
sc.render.resolution_x=sc.render.resolution_y=res;sc.view_settings.view_transform='Standard' if mode!='full' else 'AgX';sc.view_settings.look='None' if mode!='full' else 'AgX - Medium High Contrast'
if eng=='CYCLES':
    sc.render.engine='CYCLES';sc.cycles.samples=96;sc.cycles.use_denoising=True;cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.get_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    sc.cycles.device='GPU'
    sc.cycles.texture_limit_render='4096'
else:sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=48;sc.eevee.use_raytracing=True
os.makedirs(os.path.dirname(pre) or '.',exist_ok=True)
for v in views.split(','):
    t,az,el,d,f=V[v];z,e=math.radians(az),math.radians(el);dv=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e)));cam.location=Vector(t)+dv*d;cam.rotation_euler=dv.to_track_quat('Z','Y').to_euler();cam.data.lens=f
    sc.render.resolution_y=int(res*1.45) if v in('205921','205939','full','legs') else res
    sc.render.filepath=f'{pre}_{v}.png';bpy.ops.render.render(write_still=True)
print('DONE')
