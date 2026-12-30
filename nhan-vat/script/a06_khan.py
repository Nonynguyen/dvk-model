"""Finer veil: subdivide the LOW veil, pull it onto the user's high veil, keep UVs and the old shading normals so the existing bake still fits.
Args: cuts high_points.npz high_normals.npz out.npz"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import barycentric_transform
a=sys.argv[sys.argv.index('--')+1:];lv=int(a[0]);H=np.load(a[1])['hp'];HN=np.load(a[2])['n'];assert len(H)==len(HN)
o=bpy.data.objects['khan'];bpy.context.view_layer.update();me=o.data.copy();me.transform(o.matrix_world)
def hits(bm):
    bm.faces.ensure_lookup_table();t=BVHTree.FromBMesh(bm);return sum(1 for i,j in t.overlap(t) if i<j and not {v.index for v in bm.faces[i].verts}&{v.index for v in bm.faces[j].verts})
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);bm.verts.index_update();h0=hits(bm);bm.normal_update()
old=BVHTree.FromBMesh(bm);bm.faces.ensure_lookup_table();F=[([v.co.copy() for v in f.verts],[v.normal.copy() for v in f.verts]) for f in bm.faces]
sm=bmesh.new();sm.from_mesh(me);bmesh.ops.subdivide_edges(sm,edges=sm.edges,cuts=lv,use_grid_fill=True);sm.verts.index_update();sm.normal_update();n=len(sm.verts)
P=np.array([v.co for v in sm.verts]);N=[]
for v in sm.verts:
    q,_,i,_=old.find_nearest(v.co);c,m=F[i];N.append(barycentric_transform(q,*c,*m).normalized())
N=np.array(N);st=max(1,len(H)//500000);H,HN=H[::st],HN[::st]
s=np.sign(np.median([np.dot(HN[k],N[i]) for i,k in ((i,int(np.argmin(((H-P[i])**2).sum(1)))) for i in range(0,n,max(1,n//40)))]));HN=HN*(s or 1)
kd=KDTree(len(H));[kd.insert(p,i) for i,p in enumerate(H)];kd.balance();D=np.zeros((n,3));ok=np.zeros(n)
for i in range(n):
    c=[(d,k) for _,k,d in kd.find_n(P[i],40) if d<.012 and HN[k]@N[i]>.3]
    if not c:
        c=[(d,k) for _,k,d in kd.find_range(P[i],.012) if HN[k]@N[i]>.3];c.sort()
    if c:D[i]=H[c[0][1]]-P[i];ok[i]=1
nb=[[e.other_vert(v).index for e in v.link_edges] for v in sm.verts]
for _ in range(3):D=np.array([.5*D[i]+.5*np.mean([D[j] for j in nb[i]],0) if nb[i] else D[i] for i in range(n)])
for v in sm.verts:v.co=P[v.index]+D[v.index]
h1=hits(sm);tri=sum(len(f.verts)-2 for f in sm.faces);print('KHAN cuts',lv,'tris',len(F),'->',tri,'tu cat',h0,'->',h1,'co diem high %.3f'%ok.mean(),'dich mm median %.2f max %.2f'%(np.median(np.linalg.norm(D,axis=1))*1000,np.linalg.norm(D,axis=1).max()*1000))
nm=bpy.data.meshes.new('khan_v2');sm.to_mesh(nm);nm.normals_split_custom_set_from_vertices([tuple(x) for x in N]);nm.materials.clear()
c=bpy.data.objects.new('khan_v2',nm);bpy.data.libraries.write(a[3],{c},fake_user=True)
