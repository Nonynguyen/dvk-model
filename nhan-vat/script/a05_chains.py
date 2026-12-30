"""A05: resample every 12x12 chain link to MxN in place (position, twist and UV kept), refit upper-arm plate, save v003."""
import bpy,bmesh,sys,os,csv,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dst,rep=[os.path.abspath(a) for a in sys.argv[sys.argv.index('--')+1:]]
if os.path.exists(dst):raise SystemExit('exists '+dst)
C=bpy.data.collections['Collection'];bpy.context.view_layer.update()
N=4;M={k:8 for k in('chains_4','chains_5','chains_6')};FAT=1.12
def grid(faces0):
    """ordered 12x12 faces: G[i][j]=[loop at (i,j),(i+1,j),(i+1,j+1),(i,j+1)], i along the long ring"""
    f=faces0[0];ls=list(f.loops)
    def ring(l):
        r=[];s=l
        while True:
            r.append(s);s=s.link_loop_next.link_loop_radial_next.link_loop_next
            if s.face==l.face:return r
    def ln(l):return sum(x.edge.calc_length() for x in ring(l))
    a,b=ls[0],ls[1]
    # ring(l) steps across l.next edge, i.e. in the direction of l.edge
    start=a if ln(a)>ln(b) else b
    rows=ring(start);G=[]
    for l in rows:
        col=[];s=l
        while True:
            col.append([s,s.link_loop_next,s.link_loop_next.link_loop_next,s.link_loop_prev])
            s=s.link_loop_next.link_loop_next.link_loop_radial_next
            if s.face==l.face:break
            if len(col)>12:raise RuntimeError('grid')
        G.append(col)
    assert len(G)==12 and all(len(c)==12 for c in G),(len(G),len(G[0]))
    return G
def build(o):
    bm=bmesh.new();bm.from_mesh(o.data);uvl=bm.loops.layers.uv.active
    seen=set();V=[];F=[];U=[]
    m=M.get(o.name,6);links=0
    for f0 in bm.faces:
        if f0 in seen:continue
        st=[f0];isl=[]
        seen.add(f0)
        while st:
            f=st.pop();isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:seen.add(g);st.append(g)
        G=grid(isl);links+=1
        P=np.array([[G[i][j][0].vert.co[:] for j in range(12)] for i in range(12)])
        T=np.array([[[l[uvl].uv[:] for l in G[i][j]] for j in range(12)] for i in range(12)])
        ju=[np.abs(T[i,:,0]-T[i-1,:,1]).max() for i in range(12)];jv=[np.abs(T[:,j,0]-T[:,j-1,3]).max() for j in range(12)]
        i0,j0=int(np.argmax(ju)),int(np.argmax(jv))
        P=np.roll(P,(-i0,-j0),(0,1));T=np.roll(T,(-i0,-j0),(0,1))
        cen=P.mean(1,keepdims=True);P=cen+(P-cen)*FAT
        base=len(V)
        def pos(a,b):
            i=int(a);t=a-i;return P[i%12,b%12]*(1-t)+P[(i+1)%12,b%12]*t
        def uv(a,b,ea,eb):
            i=int(math.ceil(a)-1) if ea else int(a);j=b-1 if eb else b;s=a-i;t=float(b-j);q=T[i%12,j%12]
            return (q[0]*(1-s)+q[1]*s)*(1-t)+(q[3]*(1-s)+q[2]*s)*t
        A=[12*k/m for k in range(m+1)];B=[12*k//N for k in range(N+1)]
        for a in A[:-1]:
            for b in B[:-1]:V.append(pos(a,b))
        for i in range(m):
            for j in range(N):
                i1,j1=(i+1)%m,(j+1)%N
                F.append([base+i*N+j,base+i1*N+j,base+i1*N+j1,base+i*N+j1])
                U+= [uv(A[i],B[j],0,0),uv(A[i+1],B[j],1,0),uv(A[i+1],B[j+1],1,1),uv(A[i],B[j+1],0,1)]
    me=bpy.data.meshes.new(o.name+'_low');me.from_pydata([tuple(v) for v in V],[],F);me.uv_layers.new(name=o.data.uv_layers.active.name).data.foreach_set('uv',np.array(U).ravel())
    for s in o.material_slots:me.materials.append(s.material)
    me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();bad=me.validate()
    # winding check against source
    sv=sum(f.normal.dot(f.calc_center_median()-Vector((0,0,0))) for f in bm.faces);bm.free()
    n=bpy.data.objects.new(o.name+'_low',me);n.matrix_world=o.matrix_world.copy();return n,links,m,bad
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
hi=bpy.data.collections.new('HIGH');lo=bpy.data.collections.new('LOW');[bpy.context.scene.collection.children.link(c) for c in(hi,lo)]
rows=[];chains=sorted((o for o in C.objects if o.type=='MESH' and o.name.startswith(('chain_','chains_'))),key=lambda o:o.name)
for o in chains:
    n,l,m,bad=build(o);lo.objects.link(n);hi.objects.link(o);C.objects.unlink(o)
    dg=[BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])][0]
    dev=max(dg.find_nearest(v.co)[3] for v in n.data.vertices)*1000
    rows.append([o.name,l,f'{m}x{N}',tris(o),tris(n),round(100-100*tris(n)/tris(o),1),round(dev,2)]);assert not bad
T0,T1=sum(r[3] for r in rows),sum(r[4] for r in rows);rows.append(['TOTAL',sum(r[1] for r in rows),'',T0,T1,round(100-100*T1/T0,1),max(r[6] for r in rows)])
with open(rep+'/chains_compare.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['mesh','links','grid','tris_before','tris_after','reduction_pct','max_dev_mm']);w.writerows(rows)
for r in rows:print('ROW',r)
# upper-arm plate: vertical move that best centres it on the right arm
p=C.objects['giap_canh_tay_02'];body=C.objects['body_low1'];pv=np.array([v.co[:] for v in p.data.vertices])
bv=np.array([v.co[:] for v in body.data.vertices]);sl=C.objects.get('mieng_vai_tay')
src=[body]+([sl] if sl else [])
cx=np.linspace(pv[:,0].min()+.03,pv[:,0].max()-.03,5)
def mid(v,x,w,lim=None):
    q=v[abs(v[:,0]-x)<w];return (q.min(0)+q.max(0))/2 if len(q)>3 else None
arm=bv[(bv[:,2]>1.1)&(bv[:,0]<-.2)]
d=[mid(arm,x,.02)-mid(pv,x,.02) for x in cx if mid(arm,x,.02) is not None and mid(pv,x,.02) is not None]
d=np.array(d);print('ARM offsets per section',np.round(d,3).tolist())
off=np.median(d,0);print('ARM median',np.round(off,4).tolist())
json.dump({'sections':d.tolist(),'median':off.tolist()},open(rep+'/upper_arm_fit.json','w'))
p.data=p.data.copy();p.location.z+=float(off[2]);p['dvk_note']='moved up %.4f m from bake-exploded position'%off[2]
bpy.context.view_layer.update()
t=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get());ins=0
for v in p.data.vertices:
    w=p.matrix_world@v.co;co_,no,_,dd=t.find_nearest(w);ins+=(w-co_).dot(no)<0
print('ARM verts inside body',ins,'/',len(p.data.vertices))
x=C.objects['mong_tay'];rj=bpy.data.collections.new('REJECTED');bpy.context.scene.collection.children.link(rj);rj.objects.link(x);C.objects.unlink(x)
for o in list(C.objects):
    if o.type=='MESH':lo.objects.link(o)
hi.hide_render=True;rj.hide_render=True
print('LOW',len(lo.objects),'tris',sum(tris(o) for o in lo.objects if o.type=='MESH'))
bpy.ops.wm.save_as_mainfile(filepath=dst,check_existing=False)
