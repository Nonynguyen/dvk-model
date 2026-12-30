"""A13: hair test.blend (chi doc) -> card mesh dung atlas 'hair new' -> Knight_Hair.blend, SM_Hair*.fbx, hair_bones.json
blender -b --factory-startup --disable-autoexec "<hair test.blend>" --python-exit-code 1 -P a13_build.py -- [work|final]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy,sys,json,random,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=DVK+'/';random.seed(13)
SRC=bpy.data.filepath
SHIFT=Vector(json.load(open(R+'models/nhan-vat/script/a13_shift.json')))      # Knight_mock.blend sc['shift']: goc the gioi -> khung rig (chan ve 0)
HEAD=Vector((0,0,1.765))                                              # goc xuong head trong khung rig
CB=np.array([0,-.212,1.830])                                          # tam bui
CH=np.array([0,-.315,1.862])                                          # tam so
# ---------------------------------------------------------------- 1. curve -> luoi hang x 4 -> x 3, ap mirror
root=bpy.data.collections['hair card'];src=[]
for ch in root.children_recursive:
    for o in ch.objects:
        if o.type!='CURVE' or ch.name=='hair card 2':continue
        src.append((o.name,ch.name,o.visible_get(),any(m.type=='MIRROR' for m in o.modifiers),o.material_slots[0].material.name if o.material_slots else ''))
        for m in o.modifiers:m.show_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
C=[];skip=[]
for n,col,vis,mir,mat in src:
    if not vis:skip.append(n+' (dang an)');continue
    o=bpy.data.objects[n];e=o.evaluated_get(dg);m=e.to_mesh();co=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',co);M=np.array(o.matrix_world)
    p=(co.reshape(-1,3)@M[:3,:3].T+M[:3,3]).reshape(-1,4,3);e.to_mesh_clear()
    mid=(p[:,1]+p[:,2])/2;mid+=(mid-(p[:,0]+p[:,3])/2)*.12;p=np.stack([p[:,0],mid,p[:,3]],1)   # tiet dien 4 dinh -> 3 dinh, giu do vong
    p=p[::-1]                                                         # hang 0 = CHAN toc (u=1 cu), hang cuoi = NGON
    for side in((0,1) if mir else (0,)):
        q=p*np.array([-1,1,1]) if side else p.copy();C.append(dict(n=n+('_R' if side else ''),col=col,mat=mat,p=q))
def L(p):return np.linalg.norm(np.diff(p[:,1],axis=0),axis=1).sum()
def resample(p,k):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,1],axis=0),axis=1))];t=np.linspace(0,s[-1],k);return np.stack([[np.interp(t,s,p[:,j,a]) for a in range(3)] for j in range(3)],0).transpose(2,0,1)
D=[]
for c in C:
    r=resample(c['p'],12);dup=[d for d in D if np.abs(resample(d['p'],12)[:,1]-r[:,1]).max()<.0006]
    if dup:skip.append(c['n']+' trung '+dup[0]['n'])
    else:D.append(c)
C=D;print('CARD',len(C),'BO',skip)
# ---------------------------------------------------------------- 2. phan loai, chieu, dao UV
DENSE=[(.032,.105),(.112,.193),(.032,.193),(.06,.16)];V1=.978
ISL={'vua':[(.209,.206,.367,.985),(.376,.206,.535,.985)],'manh':[(.540,.206,.621,.985),(.647,.206,.728,.985)],'manh3':[(.722,.290,.794,.985)],
 'ngan':[(.794,.690,.985,.985),(.798,.360,.989,.660)],'ngan3':[(.801,.030,.992,.334)],'con':[(.015,.020,.270,.183)],'con2':[(.276,.020,.531,.183),(.541,.020,.796,.183)]}
cnt={}
def pick(k):cnt[k]=cnt.get(k,-1)+1;return ISL[k][cnt[k]%len(ISL[k])]
for c in C:
    p=c['p'];c['L']=L(p);c['W']=np.linalg.norm(np.diff(p,axis=1),axis=2).sum(1).max()
    bun=c['col'].startswith('hair bui');fly=c['col']=='hair base 3'
    if fly:   # soi bay quanh bui: chan la dau gan loi bui / da dau hon
        d=lambda q:np.linalg.norm((q-np.array([0,-.228,1.832])))
        if p[0,1,1]>-.245 and p[-1,1,1]>-.25 and d(p[0,1])>d(p[-1,1]):c['p']=p=p[::-1].copy();c['rev']=1
    big='large' in c['mat'];W=c['W'];Ln=c['L']
    tip=p[-1,1];lock=(not bun) and tip[2]<1.79 and tip[1]<-.33 and abs(tip[0])>.03
    c['lock']=0 if not lock else (1 if tip[0]>0 else -1);c['bun']=bun
    front=(c['col']=='hair card long bet' and W>=.0075) or (lock and W>=.0085) or (not bun and p[0,1,1]<-.398 and W>=.010 and not(fly and 'mid' in c['mat']))
    c['front']=front
    if front or ((big or (c['col']=='hair base' and W>.011)) and W>.0085):
        k='day';w=min(.161,max(.055,W*3.6));u0=random.uniform(.032,.193-w);c['uv']=(u0,.215 if front and (lock or c['col']=='hair card long bet') else .40 if not bun else .33,u0+w,V1)
    elif fly and 'mid' in c['mat'] and not lock and W>=.0045 and p[0,1,1]<-.39:k='manh3' if W<.012 else 'manh'
    elif lock and W>=.012:k='vua'
    elif lock:k='manh'
    elif W>=.0125:k='vua'
    elif Ln<.10 and W<.007:k='con2' if W<.004 else 'con'
    elif Ln<.145 and W>=.007:k='ngan'
    elif Ln<.145:k='ngan3'
    elif W<.0045:k='manh3'
    else:k='manh'
    if k!='day':
        u0,v0,u1,v1=pick(k)
        if k in('ngan','ngan3','con','con2'):
            w=min(u1-u0,max(.05,W*9));a=random.uniform(u0,u1-w);u0,u1=a,a+w
        elif bun or (not lock and c['col']=='hair base.002'):v0+=.12  # ngon chui vao bui: cat doan soi thua
        c['uv']=(u0,v0,u1,v1)
    c['k']=k;c['fl']=random.random()<.5
# ---------------------------------------------------------------- 3. da dau: lop lot toc
body=bpy.data.objects['body_low1'];bm=body.data;bv=[body.matrix_world@v.co for v in bm.vertices];bf=[tuple(f.vertices) for f in bm.polygons]
B=BVHTree.FromPolygons(bv,bf)
def tris_of(cs):
    V=[];F=[]
    for c in cs:
        b=len(V);p=c['p'];V+=[Vector(x) for x in p.reshape(-1,3)]
        for i in range(len(p)-1):
            for j in range(2):F.append((b+i*3+j,b+i*3+j+1,b+i*3+j+4,b+i*3+j+3))
    return BVHTree.FromPolygons(V,F)
base=tris_of([c for c in C if c['W']>.009 and not c['bun'] and not c['lock']])
c0=Vector((0,-.310,1.850));pole=(Vector((0,-.215,1.835))-c0).normalized();ex=Vector((1,0,0));ey=pole.cross(ex).normalized()
NA,NP=72,35;PMAX=math.radians(168);rad=np.zeros((NP,NA));cov=np.zeros((NP,NA))
def dirv(i,j):
    a=2*math.pi*j/NA;t=math.radians(4)+(PMAX-math.radians(4))*i/(NP-1);return pole*math.cos(t)+(ex*math.cos(a)+ey*math.sin(a))*math.sin(t)
for i in range(NP):
    for j in range(NA):
        d=dirv(i,j);h=B.ray_cast(c0,d,.3);r=h[3] if h[0] else np.nan;rad[i,j]=r
        if h[0]:
            hh=base.ray_cast(c0+d*(r-.004),d,.05);cov[i,j]=1 if hh[0] else 0
            if (c0+d*r).z<1.765:cov[i,j]=0
def nb(a,f):
    x=a.copy()
    for di in(-1,0,1):
        for dj in(-1,0,1):x=f(x,np.roll(a,dj,1)[np.clip(np.arange(NP)+di,0,NP-1)])
    return x
cov=nb(nb(cov,np.maximum),np.minimum)     # lap lo nho (closing)
cov[:3]=1;keep=nb(cov,np.minimum)          # co mep vao trong mot o
for i in range(NP):                        # rieng dau duong ngoi: khong co mep
    for j in range(NA):
        q=c0+dirv(i,j)*(rad[i,j] if rad[i,j]==rad[i,j] else .1)
        if cov[i,j] and abs(q.x)<.040 and q.z>1.913:keep[i,j]=1
gV=lambda p:p.z-(1.9165-.55*abs(p.x))      # >0: phia tren duong chan toc chu V o tran
def skin(i,j):
    d=dirv(i,j);h=B.ray_cast(c0,d,.3);return c0+d*(h[3] if h[0] else .1)
FR={}                                      # cot j -> i thuc tai y=YF, chi vung ngoi truoc
for j in range(NA):
    for i in range(NP//2,NP-1):
        a,b=skin(i,j),skin(i+1,j)
        if abs(a.x)<.055 and a.y<-.36 and a.z>1.87 and gV(a)>=0>gV(b):
            lo,hi=float(i),float(i+1)
            for _ in range(20):
                m=(lo+hi)/2
                if gV(skin(m,j))>=0:lo=m
                else:hi=m
            FR[j]=lo;break
for i in range(NP):
    for j in range(NA):
        p=skin(i,j)
        if p.y<-.36 and gV(p)<0:keep[i,j]=0
for j,f in FR.items():
    if abs(skin(f,j).x)<.030:keep[NP//2:int(f)+2,j]=1
    elif keep[int(f),j]:keep[int(f)+1,j]=1
print('NGOI TRUOC',{j:round(f,2) for j,f in FR.items()})
rs=np.nan_to_num(rad,nan=.1)
for _ in range(2):                         # lam min nhung khong thap hon da
    sm=sum(np.roll(rs,dj,1)[np.clip(np.arange(NP)+di,0,NP-1)] for di in(-1,0,1) for dj in(-1,0,1))/9;rs=np.maximum(rs,sm)
lim=np.full((NP,NA),9.);allB=tris_of([c for c in C if c['W']>.006 and not c['bun'] and not c['lock']])
for i in range(NP):
    for j in range(NA):
        d=dirv(i,j);h=allB.ray_cast(c0+d*(rad[i,j]-.003 if rad[i,j]==rad[i,j] else .08),d,.05)
        if h[0]:lim[i,j]=(h[0]-c0).length-.0012
lim=nb(lim,np.minimum);rc=np.maximum(np.minimum(rs+.0016,lim),np.nan_to_num(rad,nan=.1)+.0006)     # nam duoi moi card, tren da
PU=(.7246,.7959);PV=(.2803,.1963);capV=[];capUV=[];capF=[];TILE=4
for i in range(NP):
    for j in range(NA+1):
        capV.append(np.array(c0+dirv(i,j%NA)*rc[i,j%NA]));t=(j/TILE)%2;t=t if t<=1 else 2-t
        capUV.append((PU[0]+.004+(PU[1]-PU[0]-.008)*t,PV[1]+.004+(PV[0]-PV[1]-.008)*(.05+.9*min(1,i/(NP*.8)))))
for i in range(NP-1):
    for j in range(NA):
        if keep[i,j] and keep[i+1,j] and keep[i,(j+1)%NA] and keep[i+1,(j+1)%NA]:a=i*(NA+1)+j;capF.append((a,a+1,a+NA+2,a+NA+1))
def fixcap(V,F,mg=.0007):
    # nang dinh lot cho toi khi tam o va giua canh deu nam tren da
    V={k:np.array(v,float) for k,v in V.items()};top=0
    for _ in range(12):
        up={}
        for f in F:
            q=[V[z] for z in f];smp=[(sum(q)/4,f)]+[((q[i]+q[(i+1)%4])/2,(f[i],f[(i+1)%4])) for i in range(4)]
            for x,ids in smp:
                d=Vector(x-np.array(c0));r=d.length;d.normalize();h=B.ray_cast(c0,d,.3)
                if h[0] and r-h[3]<mg:
                    for z in ids:up[z]=max(up.get(z,0),mg-(r-h[3]))
        if not up:break
        for z,u in up.items():
            d=V[z]-np.array(c0);V[z]=V[z]+d/np.linalg.norm(d)*u;top=max(top,u)
    print('FIXCAP vong',_,'nang max mm',round(top*1000,2));return V
_u=sorted({z for f in capF for z in f})
for z,v in fixcap({z:capV[z] for z in _u},capF).items():capV[z]=v
for j_,f_ in FR.items():
    p_=skin(f_,j_);d_=(p_-c0).normalized()
    for i_ in(int(f_)+1,int(f_)+2):
        for jj in((j_,NA) if j_==0 else (j_,)):
            if i_<NP:capV[i_*(NA+1)+jj]=np.array(p_+d_*(.0010 if i_==int(f_)+1 else .0008))
print('LOT',len(capF),'o, phu',cov.mean().round(3))
capB=BVHTree.FromPolygons([Vector(v) for v in capV],capF)
# ---------------------------------------------------------------- 4. day card ra khoi da (mat, tai, so) va giap co
arm=[o for o in bpy.data.objects if o.name in('vong_co.001','giap_body','giap_ba_vai')];av=[];af=[]
for o in arm:
    b=len(av);av+=[o.matrix_world@v.co for v in o.data.vertices];af+=[tuple(b+i for i in f.vertices) for f in o.data.polygons]
AB=BVHTree.FromPolygons(av,af)
def sd(T,x):
    h=T.find_nearest(Vector(x),.03)
    if h[0] is None:return 1,None
    d=Vector(x)-h[0];s=d.dot(h[1]);return (d.length if s>=0 else -d.length),h
st=dict(pushed=0,maxd=0,deep=0)
for c in C:
    p=c['p'];o0=p.copy()
    if c['bun']:continue
    for i in range(len(p)):
        for j in range(3):
            for T,mg in((B,.0022),(AB,.002)):
                d,h=sd(T,p[i,j])
                if d<mg and h:
                    if d<-.012:st['deep']+=1;continue
                    p[i,j]=np.array(h[0]+h[1]*mg)
    dl=p-o0
    for _ in range(2):dl=np.where(np.abs(dl)>0,dl,0);k=np.pad(dl,((1,1),(0,0),(0,0)),mode='edge');dl=np.maximum(np.abs(dl),0)*np.sign(dl)+(np.linalg.norm(dl,axis=2,keepdims=True)<1e-9)*(k[:-2]+k[2:])*.35
    c['p']=o0+dl;m=np.linalg.norm(dl,axis=2);st['pushed']+=int((m>1e-5).sum());st['maxd']=max(st['maxd'],m.max())
print('DAY RA',st)
# ---------------------------------------------------------------- 5. phap tuyen khoi min
RH=np.array([.108,.128,.120]);bp=np.concatenate([c['p'].reshape(-1,3) for c in C if c['bun']]);bc=(bp.min(0)+bp.max(0))/2;rb=(bp.max(0)-bp.min(0))/2;print('BUI tam',bc.round(4),'ban kinh',rb.round(4))
def nproxy(x,bun):
    if bun:d=(x-(bc+np.array([0,-.012,0])))/rb**2;d[1]=max(d[1],-2)
    else:
        d=(x-CH)/RH**2
        if x[2]<CH[2]-.02:d[2]*=max(0.,1-(CH[2]-.02-x[2])/.06)
    return d/np.linalg.norm(d)
def gnorm(p):
    t=np.gradient(p,axis=0);s=np.gradient(p,axis=1);n=np.cross(s,t);return n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-12)
# card gan trung mat (< 1,6 mm suot chieu dai): nang card sau 0,9 mm ra ngoai
near=0;Q=[resample(c['p'],12) for c in C]
for i,c in enumerate(C):
    k=sum(np.linalg.norm(Q[i][:,1]-Q[j][:,1],axis=1).max()<.0016 for j in range(i))
    if k:c['p']=c['p']+np.array([[nproxy(x,c['bun']) for x in r] for r in c['p']])*.0009*k;near+=1
print('GAN TRUNG da tach',near)
# ---------------------------------------------------------------- 5b. bim tet
sys.path.insert(0,R+'models/nhan-vat/script');sys.dont_write_bytecode=True;import a13_braid
BRAID,binfo=a13_braid.make(tris_of([c for c in C if c['W']>.009 and not c['lock'] and not c['bun'] and c['col']!='hair base 3']),lambda x:nproxy(x,False));print('BIM',binfo)
# ---------------------------------------------------------------- 6. giam hang theo do cong
def simplify(p,tol):
    P=p.reshape(len(p),9);keep=[0,len(p)-1];st=[(0,len(p)-1)]
    while st:
        a,b=st.pop()
        if b-a<2:continue
        s=np.linalg.norm(np.diff(p[a:b+1,1],axis=0),axis=1).cumsum();t=(np.r_[0,s]/s[-1])[:,None];e=np.linalg.norm((P[a:b+1]-(P[a]*(1-t)+P[b]*t)).reshape(-1,3,3),axis=2).max(1);k=int(e.argmax())
        if e[k]>tol:keep.append(a+k);st+=[(a,a+k),(a+k,b)]
    return sorted(set(keep))
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
ZL=1.800
def weights(x,c):
    w={}
    if c is None or not c['lock']:
        if x[1]>-.245 and abs(x[0])<.075 and 1.745<x[2]<1.925:
            v=float(smooth(-.232,-.180,x[1]));
            if v>.004:w['hair_bun']=v
    if c is not None and c['lock']:
        v=float(np.clip((ZL-x[2])/(ZL-1.652),0,1))**1.15
        if v>.004:w['hair_lock_l' if c['lock']>0 else 'hair_lock_r']=v
    return w
RNG={}
def build(name,lod):
    tol=[.00022,.0009,.0016][lod];V=[];N=[];F=[];UV=[];W=[];rects=[];stat={}
    order=sorted(C,key=lambda c:(c['bun'],-c['W']));wmin=[0,.0034,.0075][lod]
    for ci,c in enumerate(order):
        if c['W']<wmin and not (c['lock'] and c['W']>.004):continue
        p=c['p'];gn=gnorm(p);px=np.array([[nproxy(x,c['bun']) for x in r] for r in p])
        if (gn*px).sum(2).mean()<0:p=p[:,::-1];gn=-gn[:,::-1];px=px[:,::-1]     # mat truoc huong ra ngoai
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,1],axis=0),axis=1))];s/=s[-1]
        idx=simplify(p,tol*(1.0 if c['W']>.006 else 1.6));cols=[0,1,2] if c['W']>[.0045,.012,.03][lod] else [0,2]
        nn=px*.82+gn*np.sign((gn*px).sum(2,keepdims=True)+1e-9)*.18;nn/=np.linalg.norm(nn,axis=2,keepdims=True)
        u0,v0,u1,v1=c['uv'];u0,u1=(u1,u0) if c['fl'] else (u0,u1);wd=1+[0,.12,.35][lod]*(c['W']>.006)
        b=len(V);nc=len(cols)
        for i in idx:
            for j in cols:
                q=p[i,1]+(p[i,j]-p[i,1])*wd;V.append(q);N.append(nn[i,j]);UV.append((u0+(u1-u0)*j/2,v1+(v0-v1)*s[i]));W.append(weights(p[i,j],c))
        for a in range(len(idx)-1):
            for j in range(nc-1):x=b+a*nc+j;F.append((x,x+1,x+nc+1,x+nc))
        rects.append((b,len(idx),nc,c['L'],c['W'],s[idx]));k=stat.setdefault(c['k'],[0,0]);k[0]+=1;k[1]+=(len(idx)-1)*(nc-1)*2
    if lod==0:RNG.update(the_het=len(V),tu=len(V),tim=binfo['tim_l']+binfo['tim_r'])
    for q in sorted(BRAID[lod],key=lambda q:q['kind']!='bim'):
        if q['kind']!='bim' and lod==0 and 'den' not in RNG:RNG['den']=len(V)
        nr,nc=q['P'].shape[:2];b=len(V)
        for i in range(nr):
            for j in range(nc):V.append(q['P'][i,j]);N.append(q['N'][i,j]);UV.append(tuple(q['UV'][i,j]));W.append(weights(q['P'][i,j],None))
        e1=q['P'][0,min(1,nc-1)]-q['P'][0,0];mi=nr//2;fl_=np.dot(np.cross(q['P'][mi,1]-q['P'][mi,0],q['P'][mi+1,0]-q['P'][mi,0]),q['N'][mi,0]+q['N'][mi,1])<0
        for a in range(nr-1):
            for j in range(nc-1):x=b+a*nc+j;f_=(x,x+1,x+nc+1,x+nc);F.append(f_[::-1] if fl_ else f_)
        rects.append((b,nr,nc,q['L'],q['W'],q['s'],q['cid']));k=stat.setdefault(q['kind'],[0,0]);k[0]+=1;k[1]+=(nr-1)*(nc-1)*2
    # lop lot: LOD1/2 thua bot
    cid=[];cs_=[];
    for q_,r_ in enumerate(rects):
        g_=random.random() if len(r_)<7 else r_[6];cid+=[g_]*(r_[1]*r_[2]);cs_+=[float(z) for z in np.repeat(r_[5],r_[2])]
    st_=[1,2,2][lod];b=len(V);mp={}
    if st_==1:fs=capF
    else:
        fs=[];ok=set(f[0] for f in capF)
        for i in range(0,NP-2,2):
            for j in range(0,NA,2):
                a=i*(NA+1)+j;sub=[a,a+1,a+NA+1,a+NA+2]
                if sum(z in ok for z in sub)>=3 or (any(z in ok for z in sub) and j in FR and (j+2)%NA in FR and i>NP//2):fs.append((a,a+2,a+2*(NA+1)+2,a+2*(NA+1)))
    CV={z:capV[z] for f in fs for z in f};CV=fixcap(CV,fs) if lod else CV
    cl=[]
    for f in fs:
        g=[]
        for z in f:
            if z not in mp:mp[z]=len(V);V.append(CV[z]);N.append(nproxy(CV[z],False));UV.append(capUV[z]);W.append(weights(capV[z],None));cl.append(z)
            g.append(mp[z])
        F.append(tuple(g))
    stat['lot']=[1,len(fs)*2]
    # huong mat lop lot
    f=F[-1];a_,b_,c_=[np.array(V[z]) for z in f[:3]]
    if np.dot(np.cross(b_-a_,c_-a_),N[f[0]])<0:F[-len(fs):]=[g[::-1] for g in F[-len(fs):]]
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],F)
    uv0=me.uv_layers.new(name='UVMap');uv1=me.uv_layers.new(name='UV1')
    # UV1: xep ke khong chong
    U1=np.zeros((len(V),2));sc=.98/1.0;items=sorted(rects,key=lambda r:-r[3])
    def pack(S):
        x=y=.004;h=0
        for b,nr,nc,Ln,Wd,s,*_ in items:
            w=max(Wd*S,.0015);l=Ln*S
            if x+l>.996:x=.004;y+=h+.0015;h=0
            if y+w>.80 or l>.99:return False
            for i in range(nr):
                for j in range(nc):U1[b+i*nc+j]=(x+l*s[i],y+w*j/(nc-1))
            x+=l+.002;h=max(h,w)
        return True
    S=3.
    while not pack(S):S*=.97
    for z in cl:U1[mp[z]]=(.01+.98*(z%(NA+1))/NA,.81+.185*(z//(NA+1))/(NP-1))
    lv=np.array([l.vertex_index for l in me.loops]);uv0.data.foreach_set('uv',np.array(UV)[lv].ravel());uv1.data.foreach_set('uv',U1[lv].ravel())
    # mau dinh: R=AO tuyen tinh, G=ngau nhien theo card, B=chan->ngon
    cid+=[.35]*(len(V)-len(cid));cs_+=[.5]*(len(V)-len(cs_));fr=sum(r[1]*r[2] for r in rects)
    Vb=[Vector(map(float,v)) for v in V];T=BVHTree.FromPolygons(Vb+bv,F+[tuple(len(V)+i for i in f) for f in bf]);ao=np.ones(len(V))
    for i in range(len(V)):
        n=Vector(N[i]).normalized();h=0;t=n.orthogonal().normalized();q=n.cross(t)
        for z in range(28):
            ct=math.sqrt(1-(z+.5)/28);sn=math.sqrt((z+.5)/28);f=z*2.399963+i;d=n*ct+(t*math.cos(f)+q*math.sin(f))*sn;k_=T.ray_cast(Vb[i]+n*.0025,d,.045)
            if k_[0]:h+=(1-k_[3]/.045)**.6
        ao[i]=1-h/28
    ao=np.clip((ao-.15)/.75,0,1);ao[fr:]=np.maximum(ao[fr:],.62)      # lop lot khong qua toi: khe nho khong thanh vet den
    for _ in range(2):
        a2=ao.copy()
        for b,nr,nc,*_x in rects:
            g=ao[b:b+nr*nc].reshape(nr,nc);k_=np.pad(g,((1,1),(0,0)),mode='edge');a2[b:b+nr*nc]=((k_[:-2]+2*g+k_[2:])/4).ravel()
        ao=a2
    col=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER');col.data.foreach_set('color',np.stack([ao,np.array(cid),np.array(cs_),np.ones(len(V))],1)[lv].ravel().astype(np.float32));print('AO tb',ao.mean().round(3))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices([tuple(map(float,n/np.linalg.norm(n))) for n in N])
    ob=bpy.data.objects.new(name,me)
    for g in('hair_lock_l','hair_lock_r','hair_bun'):
        vg=ob.vertex_groups.new(name=g)
        for i,w in enumerate(W):
            if g in w:vg.add([i],w[g],'REPLACE')
    tri=sum(len(f)-2 for f in F);print('LOD',lod,name,'tam giac',tri,'dinh',len(V),{k:tuple(v) for k,v in stat.items()});return ob,tri
# ---------------------------------------------------------------- 7. vat lieu, luu, xuat
def material():
    m=bpy.data.materials.new('M_Hair');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;b=n['Principled BSDF'];T=R+'models/nhan-vat/textures/Hair/T_Hair_'
    def img(x,nc):i=n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+x+'.png');i.image.colorspace_settings.name='Non-Color' if nc else 'sRGB';i.image.alpha_mode='CHANNEL_PACKED';return i
    c=img('BC',0);o=img('ORM',1);nn=img('N',1);g=n.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.33
    vc=n.new('ShaderNodeVertexColor');vc.layer_name='Col';sv=n.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs[0],sv.inputs[0])
    def mth(op,x,y,z=0):
        k=n.new('ShaderNodeMath');k.operation=op
        for i,q in enumerate((x,y,z)):
            if isinstance(q,(int,float)):k.inputs[i].default_value=q
            else:nt.links.new(q,k.inputs[i])
        return k.outputs[0]
    f=mth('MULTIPLY',mth('MULTIPLY_ADD',sv.outputs[0],.55,.45),mth('MULTIPLY_ADD',sv.outputs[1],.36,.84));vm=n.new('ShaderNodeVectorMath');vm.operation='SCALE'
    nt.links.new(c.outputs[0],vm.inputs[0]);nt.links.new(f,vm.inputs['Scale']);nt.links.new(vm.outputs[0],b.inputs['Base Color']);nt.links.new(c.outputs[1],g.inputs[0]);nt.links.new(g.outputs[0],b.inputs['Alpha'])
    s=n.new('ShaderNodeSeparateColor');nt.links.new(o.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],b.inputs['Roughness'])
    s2=n.new('ShaderNodeSeparateColor');iv=n.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;cb=n.new('ShaderNodeCombineColor');nt.links.new(nn.outputs[0],s2.inputs[0])
    nt.links.new(s2.outputs[0],cb.inputs[0]);nt.links.new(s2.outputs[1],iv.inputs[1]);nt.links.new(iv.outputs[0],cb.inputs[1]);nt.links.new(s2.outputs[2],cb.inputs[2])   # DirectX -> OpenGL cho Blender
    nm=n.new('ShaderNodeNormalMap');nm.uv_map='UVMap';nm.inputs[0].default_value=.6;nt.links.new(cb.outputs[0],nm.inputs[1]);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    m.surface_render_method='DITHERED';m.use_backface_culling=False;return m
mat=material();obs=[];tri=[]
for l in range(3):
    ob,t=build(['hair_mesh','hair_mesh_LOD1','hair_mesh_LOD2'][l],l);ob.data.materials.append(mat);obs.append(ob);tri.append(t)
def line(sign):
    cs=[c for c in C if c['lock']==sign and c['p'][-1,1,2]<1.70 and c['W']>.008];pts=[]
    for z in(ZL,(ZL+1.652)/2,1.655):
        q=[];
        for c in cs:
            m=c['p'][:,1];k=np.abs(m[:,2]-z)
            if k.min()<.012 and m[k.argmin(),1]>-.45:q.append(m[k.argmin()])
        pts.append(np.mean(q,0))
    return pts,[c['n'] for c in cs]
bones={};inv=lambda x:[round(float(v),5) for v in x]
for g,s in(('hair_lock_l',1),('hair_lock_r',-1)):
    pts,ns=line(s);bones[g]=dict(cha='head',goc=inv(pts[0]),giua=inv(pts[1]),ngon=inv(pts[2]),card=ns)
bones['hair_bun']=dict(cha='head',goc=inv((0,-.232,1.832)),giua=inv((0,-.206,1.829)),ngon=inv((0,bp[:,1].max(),1.827)))
for g in bones.values():
    for k in('goc','giua','ngon'):g[k+'_khung_rig']=inv(Vector(g[k])+SHIFT)
json.dump(dict(don_vi='m, truc Blender',khung='goc/giua/ngon = toa do the gioi goc (Knight_v003.blend, hair test.blend). *_khung_rig = da cong shift, khop xuong SK_NuHiepSi (head o 0,0,1.765)',shift=inv(SHIFT),
 trong_so={'hair_lock_*':'0 o z=1.800, 1 o ngon z=1.652; phan con lai cua dinh thuoc head','hair_bun':'0 o y=-0.232 (mat sau dau), 1 o y=-0.180; phan con lai thuoc head'},xuong=bones),open(R+'models/nhan-vat/fbx/Hair/hair_bones.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print('BONES',json.dumps(bones))
keepo=set(obs)
bpy.data.collections.new('x')
for o in list(bpy.data.objects):
    if o not in keepo:bpy.data.objects.remove(o)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
sc=bpy.context.scene;hc=bpy.data.collections.new('HAIR');sc.collection.children.link(hc)
for i,o in enumerate(obs):hc.objects.link(o);o.hide_render=i>0;o.hide_set(i>0)
sc['shift']=list(SHIFT);sc['ghi_chu']='hair_mesh o toa do the gioi goc (nhu Knight_v003). Khung rig = + shift. head rest (0,0,1.765)'
# xuat: he truc cuc bo xuong head (nhu SM_HairTemp)
BM=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,1.765),(0,0,0,1)));X=BM.inverted()@Matrix.Translation(SHIFT)
for i,o in enumerate(obs):
    e=o.copy();e.data=o.data.copy();nm='SM_Hair'+('' if i==0 else '_LOD%d'%i);e.vertex_groups.clear()
    old=bpy.data.objects.get(nm);sc.collection.objects.link(e);e.name=nm;e.data.name=nm;e.hide_set(False);e.hide_render=False
    ns=[X.to_3x3()@l.normal for l in e.data.corner_normals and [type('n',(),{'normal':c.vector.copy()}) for c in e.data.corner_normals]]
    e.data.transform(X);e.data.normals_split_custom_set([tuple(n) for n in ns])
    bpy.ops.object.select_all(action='DESELECT');e.select_set(True);bpy.context.view_layer.objects.active=e
    bpy.ops.export_scene.fbx(filepath=R+'models/nhan-vat/fbx/Hair/'+nm+'.fbx',use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',global_scale=1.0,axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,path_mode='STRIP',colors_type='LINEAR')
    bpy.data.objects.remove(e)
bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=R+'models/nhan-vat/blender/Knight_Hair.blend',compress=True)
json.dump(RNG,open(R+'models/nhan-vat/script/a13_braid_ranges.json','w'));json.dump(binfo,open(R+'kit/reports/A13/01/bim_so_do.json','w'),indent=1);print('XONG',tri)
