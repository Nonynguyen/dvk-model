"""a12_skin_06_lash.py -- mi.npz out.blend : dựng eyelash_l/r (sợi dẹt vuốt nhọn), dùng chung vật liệu head, UV nằm trong vệt kẻ mắt tối của T_Head."""
import bpy,sys,numpy as np
mi,out=sys.argv[sys.argv.index('--')+1:];up=np.load(mi)['up'];bpy.ops.wm.read_factory_settings(use_empty=True)
mat=bpy.data.materials.new('head');L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(up,axis=0),axis=1))];T=L/L[-1]   # up chạy từ khóe trong ra đuôi, phía x<0
rng=np.random.default_rng(21);C=np.array([-.03296,-.40283,1.83307]);NS=4;V=[];F=[]
n=78
for i in range(n):
    t=np.clip((i+.5)/n+rng.normal(0,.003),0.02,1);g=np.array([np.interp(t,T,up[:,k]) for k in range(3)]);o=g-C;o/=np.linalg.norm(o)
    ln=np.interp(t,[0,.25,.7,.92,1],[.0026,.0042,.0066,.0076,.0066])*rng.uniform(.82,1.1);sw=np.interp(t,[0,.3,.7,1],[.25,-.10,-.75,-1.25])+rng.normal(0,.07)
    d=np.array([sw,-1.0,.05]);d/=np.linalg.norm(d);w0=.00021*rng.uniform(.8,1.15);p=g+o*.0001;pts=[p]
    for s in range(NS):
        a=(s+.5)/NS;dd=d+np.array([0,0,-.30+1.35*a]);dd/=np.linalg.norm(dd);p=p+dd*ln/NS;pts.append(p)
    pts=np.array(pts);b=len(V);sd=np.cross(d,[0,0,1.]);sd/=np.linalg.norm(sd);sd=sd*.85+np.array([0,0,.5])*rng.choice([-1,1])
    for s in range(NS):w=w0*(1-s/NS*.75);V+=[pts[s]-sd*w,pts[s]+sd*w]
    V.append(pts[-1]);F+=[(b+2*s,b+2*s+1,b+2*s+3,b+2*s+2) for s in range(NS-1)]+[(b+2*NS-2,b+2*NS-1,b+2*NS)]
V=np.array(V);tot=0
for nm,sg in(('eyelash_r',1),('eyelash_l',-1)):
    me=bpy.data.meshes.new(nm);v=V*[sg,1,1];me.from_pydata(v.tolist(),[],[f if sg==1 else f[::-1] for f in F]);me.materials.append(mat);uv=me.uv_layers.new(name='map1')
    c=np.array([(2060+(1655-1500)*.0117-462*1)/4096,1-(1652/4096)])   # tâm vệt kẻ mắt, vùng tối đều
    for l in uv.data:l.uv=c
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(ob);vg=ob.vertex_groups.new(name='head');vg.add(range(len(v)),1,'REPLACE');me.calc_loop_triangles();tot+=len(me.loop_triangles);print(nm,'tam giác',len(me.loop_triangles))
assert tot<1500;bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);print('LASH',tot)
