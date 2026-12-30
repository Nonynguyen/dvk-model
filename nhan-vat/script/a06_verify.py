import bpy,sys,json,numpy as np,glob,os,collections
out=sys.argv[sys.argv.index('--')+1]
def data(o):
    me=o.data;me.calc_loop_triangles();n=len(me.vertices);co=np.empty(3*n,'f8');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M=np.array(o.matrix_world);co=co@M[:3,:3].T+M[:3,3]
    L=me.uv_layers.active.data;uv=np.empty(2*len(L),'f8');L.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    li=np.empty(3*len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('loops',li);vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi)
    mi=np.empty(len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('material_index',mi)
    return co[vi],uv,li.reshape(-1,3),[me.materials[i].name for i in mi]
low=[o for o in bpy.data.collections['LOW'].all_objects if o.type=='MESH'];bpy.context.view_layer.update()
D={o.name:data(o) for o in low}
print('SUBSURF',[(m.levels,m.render_levels) for m in bpy.data.objects['body_low1'].modifiers])
# 1 raster UV
N=1024
def ras(uv,tri):
    c=np.zeros((N,N),'i4')
    for t in tri:
        p=uv[t]*N;a=np.floor(p.min(0)).astype(int).clip(0,N-1);b=np.ceil(p.max(0)).astype(int).clip(0,N)
        if (b<=a).any():continue
        x,y=np.meshgrid(np.arange(a[0],b[0])+.5,np.arange(a[1],b[1])+.5)
        d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-9:continue
        u=((x-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(y-p[0,1]))/d;v=((p[1,0]-p[0,0])*(y-p[0,1])-(x-p[0,0])*(p[1,1]-p[0,1]))/d
        c[a[1]:b[1],a[0]:b[0]]+=(u>1e-6)&(v>1e-6)&(u+v<1-1e-6)
    return c
sets=collections.defaultdict(dict)
for n,(co,uv,tri,mt) in D.items():
    mt=np.array(mt)
    for m in set(mt):sets[m][n]=ras(uv,tri[mt==m])
rep={}
for m,d in sorted(sets.items()):
    r={'self':{},'pairs':[],'fill':round(float((sum(d.values())>0).mean()),3)}
    for n,c in d.items():
        k=int((c>1).sum())
        if k>20:r['self'][n]=[k,int((c>0).sum())]
    ns=list(d)
    for i in range(len(ns)):
        for j in range(i):
            k=int(((d[ns[i]]>0)&(d[ns[j]]>0)).sum())
            if k>20:r['pairs'].append([ns[j],ns[i],k,int(min((d[ns[i]]>0).sum(),(d[ns[j]]>0).sum()))])
    rep[m]=r;print('SET',m,'fill',r['fill'],'\n  self',r['self'],'\n  pairs',r['pairs'])
au=sum(sets['armor_upper1'].values())>0;gx=sets['blinn35']['giap_xich']>0;print('giap_xich vs armor_upper1',int((au&gx).sum()),int(gx.sum()))
for m in sets:
    c=sum(sets[m].values())>0;print('giap_xich vs',m,int((c&gx).sum()))
# 2 compare with baked low
import re
ref=[]
for f in glob.glob('E:/Model/Ghostblade fix new/02_GEO/Bake/Low/*.fbx'):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f);bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-b:
        if o.type=='MESH' and o.data.uv_layers.active:
            c,uv,tri,mt=data(o);ref.append((os.path.basename(f),o.name,uv,tri,c))
print('REF',[(a,b,len(t)) for a,b,_,t,_ in ref])
def ukey(uv):return set(map(tuple,np.round(uv,4)))
from mathutils.kdtree import KDTree
allu={}
cmp=[]
for n,(co,uv,tri,mt) in D.items():
    if n.startswith('chain'):continue
    k=ukey(uv);best=max(((len(k&allu.setdefault((a,b),ukey(u)))/len(k),a,b,len(t)) for a,b,u,t,_ in ref),default=None)
    cmp.append((n,len(tri),*best));print('CMP',n,len(tri),'uv trung %.3f'%best[0],best[1:])
json.dump({'overlap':rep,'baked_low':cmp},open(out,'w',encoding='utf8'),indent=1,ensure_ascii=False)
