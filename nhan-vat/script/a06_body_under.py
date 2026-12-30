"""Push the skin under armour and skirt inwards so it never pokes through. Topology, UV and vertex order are unchanged.
Writes Body_under.blend (body_low1_fix) and prints before/after counts. Needs Knight_v004.blend open."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
R=DVK+'/';D=bpy.data.objects;src=bpy.data.objects['body_low1_low'];C=bpy.data.collections['LOW_v004'].objects
cov=[o for o in C if o.data.materials[0].name in('M_ArmorUpper','M_ArmorLower','M_Cloth','M_PK') and not o.name.startswith(('chain','khan','moc','star','Ornament','vien','vong_co_low','Sphere'))]
V=[];F=[];k=0
for o in cov:
    V+=[v.co.copy() for v in o.data.vertices];F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons];k+=len(o.data.vertices)
T=BVHTree.FromPolygons(V,F)
with bpy.data.libraries.load(R+'models/nhan-vat/blender/Knight_v003.blend') as(f,t):t.objects=['body_low1']
q=t.objects[0];bpy.context.scene.collection.objects.link(q);[setattr(m,'levels',1) for m in q.modifiers];bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(q.matrix_world);print('BODY cap 1:',len(me.vertices),'dinh',len(me.polygons),'mat; UV',[l.name for l in me.uv_layers],'mat goc',len(q.data.polygons))
co=np.array([v.co for v in me.vertices]);no=np.array([v.normal for v in me.vertices]);nb=[[] for _ in co]
for e in me.edges:a,b=e.vertices;nb[a].append(b);nb[b].append(a)
from mathutils import Vector
def pts(c):  # vertices, edge middles, face centres with their vertices
    for i in range(len(c)):yield c[i],no[i],(i,)
    for e in me.edges:a,b=e.vertices;yield (c[a]+c[b])/2,no[a]+no[b],(a,b)
    for p in me.polygons:q=list(p.vertices);yield c[q].mean(0),no[q].sum(0),tuple(q)
def poke(c,lim=.012):
    """distance the skin sits OUTSIDE a garment that covers it: garment hit when looking inwards, none close outwards"""
    r=[]
    for p,n,q in pts(c):
        n=Vector(n).normalized();h=T.ray_cast(Vector(p),-n,lim)
        if h[0] is None:continue
        r.append((h[3],q,h[1].dot(n)))
    return r
b=poke(co);b=[x for x in b if abs(x[2])>.5];print('BODY verts',len(co),'xuyen truoc: diem',len(b),'max mm %.1f'%(max([x[0] for x in b],default=0)*1000))
off=np.zeros(len(co));c=co.copy()
for it in range(6):
    need=np.zeros(len(co))
    for d,q,_ in [x for x in poke(c) if abs(x[2])>.5]:
        for i in q:need[i]=max(need[i],d+.0025)
    if not need.any():break
    off=np.minimum(off+need,.018);s=off.copy()
    for _ in range(2):s=np.array([max(off[i],.6*np.mean(s[nb[i]])) if nb[i] else s[i] for i in range(len(s))])
    # keep skin that is openly visible where it is: no garment within 25 mm either way
    vis=np.array([off[i]==0 and T.find_nearest(Vector(co[i]))[3]>.025 for i in range(len(co))]);s[vis]=0;c=co-no*s[:,None]
a=[x for x in poke(c) if abs(x[2])>.5];m=np.linalg.norm(c-co,axis=1)*1000;print('BODY xuyen sau: diem',len(a),'max mm %.1f'%(max([x[0] for x in a],default=0)*1000),'dinh dich',int((m>.1).sum()),'max dich mm %.1f'%m.max())
n=me.copy();n.name='body_low1_fix'
for v,p in zip(n.vertices,c):v.co=p
o=bpy.data.objects.new('body_low1_fix',n);bpy.data.libraries.write(R+'models/nhan-vat/blender/Body_under.blend',{o},fake_user=True)
