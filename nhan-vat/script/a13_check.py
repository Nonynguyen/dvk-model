"""A13 kiem so. blender -b ... "<hair test.blend>" -P a13_check.py -- <thu muc tam>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,sys,json,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
W=sys.argv[sys.argv.index('--')+1];R=DVK+'/';sc=bpy.context.scene;out={}
S=Vector(json.load(open(R+'models/nhan-vat/script/a13_shift.json')));BM=Matrix.Translation(-S)@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,1.765),(0,0,0,1)))
with bpy.data.libraries.load(R+'models/nhan-vat/blender/Knight_Hair.blend') as(s,d):d.objects=['hair_mesh','hair_mesh_LOD1','hair_mesh_LOD2']
H=list(d.objects);[sc.collection.objects.link(o) for o in H];h=H[0];co=np.array([v.co for v in h.data.vertices])
def bvh(obs):
    V=[];F=[]
    for o in obs:
        b=len(V);V+=[o.matrix_world@v.co for v in o.data.vertices];F+=[tuple(b+i for i in f.vertices) for f in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
D=bpy.data.objects;body=bvh([D['body_low1']]);arm=bvh([D[n] for n in('vong_co.001','giap_body','giap_ba_vai')])
# xuyen
def inside(T,P,mg=.03):
    r=[]
    for p in P:
        x=T.find_nearest(Vector(p),mg)
        if x[0] is None:r.append(0);continue
        s=(Vector(p)-x[0]).dot(x[1]);r.append(-x[3]*1000 if s<0 else 0)
    return np.array(r)
E=np.array([[ (h.data.vertices[a].co+h.data.vertices[b].co)/2] for a,b in [e.vertices for e in h.data.edges]]).reshape(-1,3)
P=np.r_[co,E]
for n,T in(('than_mat_tai',body),('giap_co_nguc_vai',arm)):
    i=inside(T,P);k=i<-.5;out['xuyen_'+n]=dict(diem_kiem=len(P),lun_hon_0_5mm=int(k.sum()),lun_hon_3mm=int((i<-3).sum()),sau_nhat_mm=round(float(i.min()),1),vi_tri=np.round(P[i.argmin()],3).tolist())
    fr=k&(P[:,1]<-.36)&(P[:,2]<1.90);out['xuyen_'+n]['vung_mat']=int(fr.sum())
cu=[]
dg0=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.collections['hair card'].all_objects:
    if o.type=='CURVE' and o.visible_get():
        e=o.evaluated_get(dg0);m=e.to_mesh();cu+=[e.matrix_world@v.co for v in m.vertices];e.to_mesh_clear()
for n,T in(('than_mat_tai',body),('giap_co_nguc_vai',arm)):
    i=inside(T,cu);out['xuyen_'+n]['toc_cu_pct_lun_0_5mm']=round(100*float((i<-.5).mean()),2);out['xuyen_'+n]['toc_moi_pct']=round(100*out['xuyen_'+n]['lun_hon_0_5mm']/len(P),2)
# bim: xuyen da/tai/vanh, bam mat toc, dau ong kin
import sys;sys.dont_write_bytecode=True
uvl=h.data.uv_layers[0].data;bi=json.load(open(R+'models/nhan-vat/script/a13_braid_ranges.json'));bd={}
bv_=np.arange(bi['tu'],bi['den']);bs=set(bv_.tolist());bF=[tuple(p.vertices) for p in h.data.polygons if p.vertices[0] in bs];BT=BVHTree.FromPolygons([v.co for v in h.data.vertices],bF);HT=BVHTree.FromPolygons([v.co for v in h.data.vertices],[tuple(p.vertices) for p in h.data.polygons if p.vertices[0] not in bs and p.vertices[0]<bi['the_het']])
x=co[bv_]
def cr(f):
    old=set(D);bpy.ops.import_scene.fbx(filepath=R+'models/nhan-vat/fbx/PhuKien/'+f+'.fbx');m=[q for q in set(D)-old if q.type=='MESH'][0];r=[BM@m.matrix_world@v.co for v in m.data.vertices],[tuple(p.vertices) for p in m.data.polygons];[D.remove(q) for q in set(D)-old];return r
i=inside(body,x);bd['trong_da_tai']=dict(dinh=len(x),lun=int((i<-.2).sum()),sau_mm=round(float(-i.min()),1))
dd=[body.find_nearest(Vector(p),.05)[3] for p in x];bd['gan_da_nhat_mm']=round(min(q for q in dd if q is not None)*1000,1) if any(q is not None for q in dd) else None
ip=[(a,b) for a,b in BT.overlap(body)];bd['cap_mat_cat_da_tai']=len(ip)
bm_=D['body_low1'].data;cc=np.array([D['body_low1'].matrix_world@bm_.polygons[b].center for a_,b in ip]) if ip else np.zeros((0,3))
if len(cc):
    hh=[]
    for q in cc:                                               # diem da do co lo ra ngoai be mat bim khong (tia tu ngoai vao)
        d=(Vector(q)-Vector((0,-.31,1.86))).normalized();k=BT.ray_cast(Vector((0,-.31,1.86))+d*.3,-d,.3);hh.append(((Vector(q)-k[0]).dot(d)*1000) if k[0] else 0)
    bd['cho_cat_xyz']=[np.round(cc.min(0),3).tolist(),np.round(cc.max(0),3).tolist()];bd['da_nam_duoi_mat_ngoai_bim_mm']=[round(-max(hh),1),round(-float(np.median(hh)),1)]
    import collections;print('CAT',collections.Counter((round(abs(q[0]),2),round(q[1],2),round(q[2],2)) for q in cc).most_common(14))
def trong(T,p,d):                                             # dem giao diem le = nam trong khoi kin tung lon
    p=Vector(p);d=Vector(d);n=0
    for _ in range(40):
        k=T.ray_cast(p,d,.3)
        if not k[0]:break
        n+=1;p=k[0]+d*1e-5
    return n
for f in('SM_Crown','SM_EarFeather'):
    v,F=cr(f);AT=BVHTree.FromPolygons(v,F);bd['cap_mat_cat_'+f]=len(BT.overlap(AT));s_=0;dp=[]
    for p in v:
        k=BT.find_nearest(p,.03)
        if k[0] is not None and (p-k[0]).dot(k[1])<0 and k[3]<.02:s_+=1;dp.append(k[3]*1000)
    bd['dinh_%s_trong_bim'%f]='%d/%d, sau nhat %.1f mm'%(s_,len(v),max(dp) if dp else 0)
g=[]
O_=Vector((0,-.31,1.86))
for s0 in bi['tim']:                                           # doc duong tim: mat duoi bim so voi mat toc
    p=Vector(s0);d=(p-O_).normalized();a=HT.ray_cast(O_+d*.3,-d,.28);b=BT.ray_cast(O_+d*.3,-d,.28)
    if a[0] and b[0]:g.append(((a[3]-b[3])*1000))
bd['nho_khoi_mat_toc_doc_tim_mm']=[round(float(q),1) for q in g]
out['bim']=bd;print('BIM',json.dumps(bd,ensure_ascii=False))
# FBX nhap lai
for nm,o in zip(('SM_Hair','SM_Hair_LOD1','SM_Hair_LOD2'),H):
    old=set(D);bpy.ops.import_scene.fbx(filepath=R+'models/nhan-vat/fbx/Hair/'+nm+'.fbx');new=[x for x in set(D)-old];f=[x for x in new if x.type=='MESH'][0]
    A=np.array([BM@f.matrix_world@v.co for v in f.data.vertices]);B=np.array([v.co for v in o.data.vertices]);f.data.calc_loop_triangles()
    N1=np.array([(BM@f.matrix_world).to_3x3().normalized()@c.vector for c in f.data.corner_normals]);N0=np.array([c.vector for c in o.data.corner_normals]);col=f.data.color_attributes
    out[nm]=dict(tam_giac=len(f.data.loop_triangles),dinh=len(A),lech_vi_tri_max_mm=round(float(np.linalg.norm(A-B,axis=1).max()*1000),4),lech_phap_tuyen_max_do=round(float(np.degrees(np.arccos(np.clip((N0*N1).sum(1).min(),-1,1)))),2),uv=[u.name for u in f.data.uv_layers],slot=[m.name for m in f.data.materials],mau_dinh=[c.name for c in col],scale=[round(x,4) for x in f.matrix_world.to_scale()])
    for x in new:D.remove(x)
# UV
def uv(o,i):a=np.empty(len(o.data.loops)*2);o.data.uv_layers[i].data.foreach_get('uv',a);return a.reshape(-1,2)
u0,u1=uv(h,0),uv(h,1);out['uv0']=[u0.min(0).round(3).tolist(),u0.max(0).round(3).tolist()];out['uv1']=[u1.min(0).round(3).tolist(),u1.max(0).round(3).tolist()]
g=np.zeros((2048,2048),np.int16)
for p in h.data.polygons:
    q=u1[list(p.loop_indices)];a=q.min(0)*2048;b=q.max(0)*2048;g[int(np.ceil(a[1]-.5)):int(np.ceil(b[1]-.5)),int(np.ceil(a[0]-.5)):int(np.ceil(b[0]-.5))]+=1
out['uv1_o_chong']=int((g>1).sum());out['uv1_dung']=round(float((g>0).mean()),3)
# mat trung / suy bien
s=set();dup=deg=0
for p in h.data.polygons:
    k=tuple(sorted(tuple(np.round(co[i]*1e4).astype(int)) for i in p.vertices));dup+=k in s;s.add(k);deg+=p.area<1e-10
out['mat_trung']=dup;out['mat_suy_bien']=deg
# phap tuyen huong ra: mat hinh hoc cung phia phap tuyen dinh
cn=np.array([c.vector for c in h.data.corner_normals]);out['mat_nguoc_phap_tuyen_pct']=round(100*float(np.mean([np.dot(p.normal,cn[list(p.loop_indices)].mean(0))<0 for p in h.data.polygons])),1)
for g in h.vertex_groups:
    w=[(x.weight,i) for i,v in enumerate(h.data.vertices) for x in v.groups if x.group==g.index];a=np.array([q[0] for q in w]);out['nhom_'+g.name]=dict(dinh=len(a),min=round(float(a.min()),3),max=round(float(a.max()),3))
# phu kien
hb=BVHTree.FromPolygons([v.co for v in h.data.vertices],[tuple(p.vertices) for p in h.data.polygons]);hc=co[(co[:,2]>1.80)]
acc={}
for f in('SM_Crown','SM_EarFeather'):
    old=set(D);bpy.ops.import_scene.fbx(filepath=R+'models/nhan-vat/fbx/PhuKien/'+f+'.fbx');m=[x for x in set(D)-old if x.type=='MESH'][0];acc[f]=(np.array([BM@m.matrix_world@v.co for v in m.data.vertices]),[tuple(p.vertices) for p in m.data.polygons]);[D.remove(x) for x in set(D)-old]
v,_=acc['SM_Crown'];loc=np.array([(BM.inverted()@Vector(p)) for p in v]);cz=np.array(BM@Vector((0,.175,-.01)));print('crown bbox',v.min(0).round(3),v.max(0).round(3))
az=np.degrees(np.arctan2(v[:,0]-cz[0],-(v[:,1]-cz[1])));r=np.hypot(v[:,0]-cz[0],v[:,1]-cz[1]);zl=np.median(v[:,2]);sec={}
for a in range(-180,180,20):
    k=(np.abs(az-a-10)<10)
    if k.sum()<8:continue
    q=v[k];lo=q[q[:,2]<np.percentile(q[:,2],35)]        # vanh duoi
    gaps=[]
    for p in lo:
        d=Vector((p[0]-cz[0],p[1]-cz[1],0));rr=d.length;d.normalize();x=hb.ray_cast(Vector((cz[0],cz[1],p[2]))+d*.30,-d,.35)
        if x[0]:gaps.append((rr-(.30-x[3]))*1000)
    if gaps:sec['%d..%d'%(a,a+20)]=[round(float(z),1) for z in(np.min(gaps),np.median(gaps),np.max(gaps))]
out['vuong_mien_khe_mm(goc 0=truoc, +=trai nhan vat; min,giua,max; am=lun)']=sec
sk=[]
for p in v:
    d=Vector(p)-Vector((0,-.31,1.86));rr=d.length;d.normalize();x=hb.ray_cast(Vector((0,-.31,1.86))+d*.30,-d,.3)
    if x[0]:sk.append((rr-(.30-x[3]))*1000)
sk=np.array(sk);out['vuong_mien_dinh_chim_trong_toc']=dict(pct_chim=round(100*float((sk<0).mean()),1),pct_chim_hon_3mm=round(100*float((sk<-3).mean()),1),sau_nhat_mm=round(float(-sk.min()),1))
v,_=acc['SM_EarFeather'];k=np.argsort(-v[:,0])[:24];gx=[]
for p in v[k]:
    y=hb.ray_cast(Vector((-.30,p[1],p[2])),Vector((1,0,0)),.4)
    if y[0]:gx.append((-p[0]+y[0].x)*1000)
out['long_vu_cuong_24_dinh_trong_cung_khe_X_mm']=[round(float(z),1) for z in(np.min(gx),np.median(gx),np.max(gx))];print('cuong',v[k].mean(0).round(4))
v,_=acc['SM_EarFeather'];g0=np.array(BM@Vector((-.1035,.1215,.044)));k=np.argsort(np.linalg.norm(v-g0,axis=1))[:60]
x=[hb.find_nearest(Vector(p)) for p in v[k]];print('feather goc',g0.round(3),'gan nhat',np.linalg.norm(v-g0,axis=1).min())
gx=[]
for p in v[k]:
    y=hb.ray_cast(Vector((-.30,p[1],p[2])),Vector((1,0,0)),.4)
    if y[0]:gx.append((-p[0]+y[0].x)*1000)                 # >0: goc long nam ngoai mat toc
out['long_vu']=dict(goc_the_gioi=g0.round(4).tolist(),khoang_cach_gan_nhat_mm=[round(min(q[3] for q in x)*1000,1),round(float(np.median([q[3] for q in x])*1000),1)],khe_theo_X_mm_min_giua_max=[round(float(z),1) for z in(np.min(gx),np.median(gx),np.max(gx))])
# ho da dau: do phan vung da tung nam duoi card nen cu, dem diem anh do con thay
cur=[o for c in('hair base','hair base.002') for o in bpy.data.collections[c].objects if o.type=='CURVE' and o.visible_get()];dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in cur:
    e=o.evaluated_get(dg);m=e.to_mesh();b=len(V);V+=[e.matrix_world@v.co for v in m.vertices];F+=[tuple(b+i for i in p.vertices) for p in m.polygons];e.to_mesh_clear()
T=BVHTree.FromPolygons(V,F)
def em(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);return m
b=D['body_low1'];b.data=b.data.copy();b.data.materials.clear();b.data.materials.append(em('den',(0,0,0)));b.data.materials.append(em('do',(1,0,0)));n=0
for p in b.data.polygons:
    pts=[b.matrix_world@b.data.vertices[i].co for i in p.vertices];c=sum(pts,Vector())/len(pts);p.material_index=0
    if abs(c.x)>.086 and c.z<1.89:continue      # tai
    if c.z>1.77 and all(T.ray_cast(q-p.normal*.002,p.normal,.04)[0] for q in [c]+[c*.4+q*.6 for q in pts]):p.material_index=1;n+=1
print('mat da dau danh dau',n)
for o in list(D):
    if o.type in('MESH','CURVE','LIGHT') and o is not b:o.hide_render=True
hm=em('toc',(0,1,0));bc=bpy.data.images.load(R+'models/nhan-vat/textures/Hair/T_Hair_BC.png');nt=hm.node_tree;ti=nt.nodes.new('ShaderNodeTexImage');ti.image=bc;gt=nt.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.33;mx=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent')
nt.links.new(ti.outputs[1],gt.inputs[0]);nt.links.new(gt.outputs[0],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(nt.nodes['Emission'].outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0]);hm.surface_render_method='DITHERED'
cam=D.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.34;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=16;sc.render.resolution_x=sc.render.resolution_y=800;sc.view_settings.view_transform='Raw'
if sc.world:sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
def cnt(p):
    i=bpy.data.images.load(p);a=np.array(i.pixels[:]).reshape(800,800,4);return int((a[...,0]>.5).sum()),int((a[...,1]>.5).sum())
ho={}
for li,o in enumerate(H):
    o.data.materials.clear();o.data.materials.append(hm)
    for q in H:q.hide_render=q is not o;q.hide_set(False)
    for nm,an,el in(('truoc',0,.05),('truoc_tren',0,.8),('34',40,.1),('34_phai',-40,.1),('ben',90,.05),('ben_phai',-90,.05),('sau',180,.1),('sau_tren',180,1),('dinh',0,40),('gay',180,-.5)):
        a=math.radians(an);d=Vector((math.sin(a),-math.cos(a),el)).normalized();cam.location=Vector((0,-.31,1.84))+d*2;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{W}/ho{li}_{nm}.png';bpy.ops.render.render(write_still=True);x,y=cnt(sc.render.filepath);ho.setdefault('LOD%d'%li,{})[nm]='%d px (%.2f%%)'%(x,100*x/max(y,1))
out['da_dau_ho (px do / px toc)']=ho
json.dump(out,open(R+'kit/reports/A13/01/kiem_so.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print('KQ',json.dumps(out,ensure_ascii=False,indent=0))
