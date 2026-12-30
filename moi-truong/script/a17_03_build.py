"""A17: npz -> luoi Blender + UCX (dung lai dung bo UCX ban mock da do trong UE) -> models/moi-truong/fbx/Castle/SM_*.fbx, CastleKit.blend
   blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a17_03_build.py -- <thu muc npz>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, numpy as np, os, sys, json, math
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import a17_mat
ROOT=DVK;OUT=os.path.join(ROOT,'models/moi-truong/fbx/Castle');os.makedirs(OUT,exist_ok=True);NPZ=sys.argv[sys.argv.index('--')+1]
src=open(os.path.join(ROOT,'models/ban-tho/script/mock_castle.py'),encoding='utf8').read().rsplit('\nmain()',1)[0];mock={'__name__':'mock','__file__':os.path.join(ROOT,'models/ban-tho/script/mock_castle.py')};exec(compile(src,'mock_castle','exec'),mock)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';mats=a17_mat.materials();kc=bpy.data.collections.new('Kit');sc.collection.children.link(kc);x=0
UC={f.__name__:f().ucx for f in mock['KIT']};UC['SM_WallB']=UC['SM_WallC']=UC['SM_Wall'];SEC={'SM_Rubble':8,'SM_RubbleB':8,'SM_RubbleMound':12,'SM_MossMound':12};names=['M_Masonry','M_CastleTrim','M_Rock','M_Ivy'];rep={}
_i=np.arange(90)+.5;_a=np.pi*(1+5**.5)*_i;_z=1-1.25*_i/90;DIR=np.stack([np.cos(_a)*np.sqrt(np.maximum(0,1-_z**2)),np.sin(_a)*np.sqrt(np.maximum(0,1-_z**2)),_z],1)
def hull(bm):
    """bao loi, lap lai toi khi moi dinh nam sau moi mat (sai so 1 mm)"""
    for k in range(12):
        bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if max((v.co-f.verts[0].co).dot(f.normal) for f in bm.faces for v in bm.verts)<.001: return
        q=[v.co.copy() for v in bm.verts];bm.clear();[bm.verts.new(p+Vector(np.random.default_rng(k*999+i).uniform(-.004,.004,3))) for i,p in enumerate(q)]
def sectors(V,n):
    """UCX om sat mep luoi nhin: chia n mui quanh tam, moi mui mot bao loi (diem cuc theo 90 huong)"""
    A=V[V[:,2]>.04];t=np.arctan2(A[:,1],A[:,0])%(2*np.pi);r=np.hypot(A[:,0],A[:,1]);top=float(A[r<.5][:,2].max());o=[]
    for i in range(n):
        d=(t-(i+.5)*2*np.pi/n+np.pi)%(2*np.pi)-np.pi;P=A[(np.abs(d)<np.pi/n*1.03)&(r>.2)];P=P[np.sort(np.unique(np.round(P/.06).astype(int),axis=0,return_index=True)[1])];u=np.unique((P@DIR.T).argmax(0));Q=P[u];e=P[np.unique((P[:,:2]@DIR[:,:2].T).argmax(0))];o.append([Vector(map(float,q)) for q in np.r_[Q,np.c_[e[:,:2],np.full(len(e),-.25)],[[0,0,-.25],[0,0,top]]]])
    return o
for f in sorted(os.listdir(NPZ)):
    if not f.endswith('.npz'): continue
    n=f[:-4];d=np.load(os.path.join(NPZ,f));V,T,UV,M,C=[d[k] for k in ('V','T','UV','M','C')];UC.update({n:sectors(V,SEC[n])} if n in SEC else {});me=bpy.data.meshes.new(n);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(T.size);me.loops.foreach_set('vertex_index',T.ravel().astype(np.int32));me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype=np.int32))
    us=sorted(set(M.tolist()));[me.materials.append(mats[names[i]]) for i in us];me.polygons.foreach_set('material_index',np.searchsorted(us,M).astype(np.int32));me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV.ravel().astype(np.float32))
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',C[T.ravel()].ravel().astype(np.float32));me.color_attributes.active_color=ca;me.color_attributes.render_color_index=0
    me.update(calc_edges=True);bad=me.validate(verbose=False,clean_customdata=False);me.shade_smooth();n!='SM_Ivy' and me.set_sharp_from_angle(angle=math.radians(58));o=bpy.data.objects.new(n,me);kc.objects.link(o);sel=[o]
    for j,pts in enumerate(UC.get(n,[])):
        bm=bmesh.new();[bm.verts.new(p) for p in pts];hull(bm)
        nm=f'UCX_{n}_{j:02d}';um=bpy.data.meshes.new(nm);bm.to_mesh(um);bm.free();u=bpy.data.objects.new(nm,um);u.display_type='WIRE';u.hide_render=True;kc.objects.link(u);sel.append(u)
    bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in sel];bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,n+'.fbx'),use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',global_scale=1.0,axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE',colors_type='LINEAR',add_leaf_bones=False,bake_anim=False)
    lo,hi=V.min(0),V.max(0);rep[n]=dict(tris=len(T),min=lo.round(3).tolist(),max=hi.round(3).tolist());print('KIT',n,len(T),'ucx',len(sel)-1,lo.round(2),hi.round(2),'sua' if bad else '',flush=True)
    for q in sel: q.location=(x,60,0)
    x+=float(hi[0]-lo[0])+4
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models/moi-truong/blender/CastleKit.blend'));bpy.ops.file.make_paths_relative();bpy.ops.wm.save_mainfile()
