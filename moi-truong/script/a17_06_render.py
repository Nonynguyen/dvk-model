"""Render nhanh tu CastleKit.blend + placements. blender -b ... CastleKit.blend -P a17_06_render.py -- <thu muc ra> [ten goc...]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, json, math, os, sys, numpy as np
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import a17_mat
ROOT=DVK;a=sys.argv[sys.argv.index('--')+1:];OUT=a[0];NM=a[1:];sc=bpy.context.scene;a17_mat.materials()
PL=json.load(open(os.path.join(ROOT,'models/moi-truong/bo-tri/placements_castle.json')));kit={o.name:o.data for o in bpy.data.objects if o.name.startswith('SM_')}
for o in list(bpy.data.objects): o.hide_render=True
if not NM or NM[0]!='KIT':
    for i,p in enumerate(PL):
        o=bpy.data.objects.new(f'{i:03d}',kit[p['asset']]);o.location=(p['x']/100,-p['y']/100,p['z']/100);o.rotation_euler[2]=-math.radians(p['yaw']);o.scale=[p['scale']]*3;sc.collection.objects.link(o)
H=json.load(open(os.path.join(ROOT,'models/ban-tho/xuat/heightfield.json')));n=H['nx'];z=np.array(H['z'],np.float32).reshape(H['ny'],n);gx=(H['origin_x']+np.arange(n)*H['step'])/100;gy=(H['origin_y']+np.arange(H['ny'])*H['step'])/100
V=np.stack([np.tile(gx,H['ny']),-np.repeat(gy,n),z.ravel()/100],1);q=(np.arange(H['ny']-1)[:,None]*n+np.arange(n-1)[None]).ravel();F=np.stack([q,q+n,q+n+1,q+1],1)
me=bpy.data.meshes.new('g');me.from_pydata(V.tolist(),[],F.tolist());me.shade_smooth();m=bpy.data.materials.new('gr');g=a17_mat.G(m);geo=g.n('NewGeometry').outputs['Position'];nn=g.n('TexNoise');nn.inputs['Scale'].default_value=.5;nn.inputs['Detail'].default_value=8;nn.inputs['Roughness'].default_value=.75;g.l(geo,nn.inputs['Vector']);b=g.n('BsdfPrincipled');b.inputs['Roughness'].default_value=.95;g.l(g.mix(g.ss(.35,.65,nn.outputs[0]),(.050,.050,.020,1),(.17,.135,.06,1)),b.inputs['Base Color']);bp=g.n('Bump');bp.inputs['Strength'].default_value=.8;bp.inputs['Distance'].default_value=.4;g.l(nn.outputs[0],bp.inputs['Height']);g.l(bp.outputs[0],b.inputs['Normal']);o=g.n('OutputMaterial');g.l(b.outputs[0],o.inputs[0]);me.materials.append(m);go=bpy.data.objects.new('g',me);sc.collection.objects.link(go)
w=bpy.data.worlds.new('w');sc.world=w;g=a17_mat.G(w);tc=g.n('TexCoord').outputs['Generated'];mp=g.n('Mapping');mp.inputs['Scale'].default_value=(1,1,3.2);g.l(tc,mp.inputs[0]);nn=g.n('TexNoise');nn.inputs['Scale'].default_value=2.2;nn.inputs['Detail'].default_value=7;nn.inputs['Roughness'].default_value=.55;g.l(mp.outputs[0],nn.inputs['Vector']);bg=g.n('Background');g.l(g.mix(g.ss(.32,.72,nn.outputs[0]),(.17,.19,.225,1),(.58,.58,.58,1)),bg.inputs[0]);bg.inputs[1].default_value=.85;o=g.n('OutputWorld');g.l(bg.outputs[0],o.inputs[0])
L=bpy.data.lights.new('sun','SUN');L.energy=4.6;L.angle=.10;L.color=(1,.86,.68);lo=bpy.data.objects.new('sun',L);lo.rotation_euler=Vector((.30,.80,-.40)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(lo)
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=48;sc.eevee.use_raytracing=True;sc.eevee.use_shadows=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.15
try: sc.eevee.fast_gi_distance=3;sc.eevee.ray_tracing_method='SCREEN'
except Exception as e: print(e)
def ue(x,y,z): return Vector((x/100,-y/100,z/100))
VW={'P10':(ue(-8000,-5200,1070),ue(0,0,2000),62,(1600,760)),'concept':(ue(-11500,0,1370),ue(-3000,0,2050),50,(1600,728)),'gan_cong':(ue(-4500,250,1370),ue(-3200,-20,1640),72,(1400,900)),'P17':(ue(-4000,0,1370),ue(-3200,0,1640),85,(1400,900)),'P18_ra':(ue(-1900,150,1370),ue(-3200,-60,1500),90,(1400,850)),'P18_vao':(ue(-2900,0,1370),ue(-1400,0,1480),90,(1400,850)),
 'tren_cao':(ue(-7500,-4500,5500),ue(-400,0,1200),60,(1400,900)),'can_2m':(ue(-3465,1130,1350),ue(-3250,1100,1345),65,(1400,900)),'can_tru':(ue(-3500,-330,1360),ue(-3300,-430,1380),62,(1400,900)),'thap_trai':(ue(-5300,-4600,1300),ue(-2900,-2800,1750),58,(1400,950)),'thap_trai2':(ue(-4600,-1500,1370),ue(-3000,-2700,1700),62,(1400,950)),'thap_phai':(ue(-5400,2900,1300),ue(-2900,2100,2200),55,(1100,1200)),'dinh_thap':(ue(-4200,900,3300),ue(-2900,2050,2900),55,(1300,900)),'chan_go':(ue(-4650,-1700,1350),ue(-3500,-2300,1330),60,(1400,850))}
def shot(n,e,t,fov,res):
    c=bpy.data.cameras.new(n);c.clip_end=2000;c.clip_start=.05;o=bpy.data.objects.new(n,c);sc.collection.objects.link(o);o.location=e;o.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();c.angle=math.radians(fov);sc.camera=o;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=os.path.join(OUT,n+'.png');bpy.ops.render.render(write_still=True);print('RENDER',n,flush=True)
if NM and NM[0]=='KIT':
    for k in NM[1:]:
        o=bpy.data.objects.new(k,kit[k]);o.location=(0,0,30);sc.collection.objects.link(o);bpy.context.view_layer.update();go.hide_render=True;P=[Vector(c)+o.location for c in o.bound_box];c=sum(P,Vector())/8;r=max((q-c).length for q in P);shot('kit_'+k,c+Vector((.75,-1.35,.55)).normalized()*r*2.9,c,42,(1200,1000));o.hide_render=True
else:
    for n in NM or ['P10']: shot(n,*VW[n])
