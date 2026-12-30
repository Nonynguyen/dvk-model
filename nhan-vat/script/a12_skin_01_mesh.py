"""a12_skin_01_mesh.py -- out.npz
Chạy trong Blender headless với Knight_v003.blend. Xuất lưới body_low1 (trước và sau Subsurf 2) và eyes ra npz:
vị trí, pháp tuyến, tangent MikkTSpace theo từng góc, UV, vật liệu, cộng khoảng cách tới giáp/vải gần nhất (che)."""
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
def grab(me,M,uvn):
    me.calc_tangents(uvmap=uvn);me.calc_loop_triangles();nl=len(me.loops);nv=len(me.vertices)
    co=np.empty(3*nv,'f4');me.vertices.foreach_get('co',co);co=(co.reshape(-1,3)@M[:3,:3].T+M[:3,3]).astype('f4')
    vi=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',vi)
    n=np.empty(3*nl,'f4');me.loops.foreach_get('normal',n);t=np.empty(3*nl,'f4');me.loops.foreach_get('tangent',t);s=np.empty(nl,'f4');me.loops.foreach_get('bitangent_sign',s)
    uv=np.empty(2*nl,'f4');me.uv_layers[uvn].data.foreach_get('uv',uv)
    lt=np.empty(3*len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('loops',lt);mi=np.empty(len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('material_index',mi)
    return dict(co=co,vi=vi,n=n.reshape(-1,3),t=t.reshape(-1,3),s=s,uv=uv.reshape(-1,2),tri=lt.reshape(-1,3),mi=mi)
R={};o=bpy.data.objects['body_low1'];dg=bpy.context.evaluated_depsgraph_get();M=np.array(o.matrix_world)
o0=o.copy();o0.data=o.data.copy();bpy.context.scene.collection.objects.link(o0);o0.modifiers.clear();o0.modifiers.new('t','TRIANGULATE').keep_custom_normals=True
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m0=bpy.data.meshes.new_from_object(o0.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)  # có n-gon nên tam giác hóa trước
for k,v in grab(m0,M,'map1').items():R['l0_'+k]=v
ev=o.evaluated_get(dg);sm=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
for k,v in grab(sm,M,'map1').items():R['l2_'+k]=v
e=bpy.data.objects['eyes']
for k,v in grab(e.data,np.array(e.matrix_world),'map1').items():R['eye_'+k]=v
# che phủ: tia từ mỗi đỉnh hướng ra ngoài + khoảng cách tới giáp gần nhất
co=R['l2_co'];nv=len(co);vn=np.zeros((nv,3));np.add.at(vn,R['l2_vi'],R['l2_n']);vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-9
V=[];F=[];b=0
for a in bpy.data.collections['LOW'].objects:
    if a.type!='MESH' or a.name in('body_low1','eyes') or a.name.startswith('chain'):continue
    m=a.evaluated_get(dg).to_mesh();A=np.array(a.matrix_world);V+=[tuple(A[:3,:3]@np.array(v.co)+A[:3,3]) for v in m.vertices];F+=[tuple(i+b for i in p.vertices) for p in m.polygons];b=len(V)
T=BVHTree.FromPolygons(V,F);rng=np.random.default_rng(1);H=np.zeros(nv,'f4');D=np.zeros(nv,'f4')
rays=rng.normal(size=(24,3));rays/=np.linalg.norm(rays,axis=1)[:,None]
for i in range(nv):
    p=Vector(co[i]);nn=vn[i];D[i]=T.find_nearest(p)[3];h=w=0
    for r in rays:
        d=r+nn*1.05;l=np.linalg.norm(d)
        if l<1e-3:continue
        w+=1;h+=T.ray_cast(p-Vector(nn)*.004,Vector(d/l),.25)[0] is not None
    H[i]=h/max(w,1)
# tóc che da đầu: tia hướng ra ngoài gặp tóc trong 4 cm
V=[];F=[];b=0;SK={'hair card 2','tool','hair new'};seen=set()
for c in bpy.data.collections:
    if 'hair' not in c.name.lower() or c.name in SK:continue
    for a in c.objects:
        if a.name in seen or a.type not in('CURVE','MESH'):continue
        seen.add(a.name);m=a.evaluated_get(dg).to_mesh();A=np.array(a.matrix_world)
        if m is None or not m.polygons:continue
        V+=[tuple(A[:3,:3]@np.array(v.co)+A[:3,3]) for v in m.vertices];F+=[tuple(i+b for i in p.vertices) for p in m.polygons];b=len(V)
TH=BVHTree.FromPolygons(V,F);HC=np.zeros(nv,'f4')
for i in np.where(co[:,2]>1.72)[0]:
    p=Vector(co[i]);nn=vn[i];h=0
    for r in rays:
        d=r*.7+nn;l=np.linalg.norm(d);h+=TH.ray_cast(p+Vector(nn)*.0005,Vector(d/l),.04)[0] is not None
    HC[i]=h/len(rays)
R['l2_hair']=HC
R['l2_cover']=H;R['l2_dist']=D;np.savez(out,**R)
print('OK',{k:v.shape for k,v in R.items()})
