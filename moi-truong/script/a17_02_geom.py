"""A17 hinh hoc: SDF tuong da + vien da roi -> npz (dinh, tam giac, UV, vat lieu, mau dinh).
   <venv python> a17_02_geom.py <thu muc tam> [SM_...]   (chay song song theo mau)
   Mat tuong lay do nhap nho va nhan vien da tu masonry_layout.npz nen hinh khoi KHOP T_Masonry (u = m/4, v = z/4).
   Cho vo: tung vien da op bi bo theo tam vien, loi tuong bi cat theo nhieu -> mep vo giat theo vien da that."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np, sys, os, math, time
from scipy import ndimage as nd
from skimage import measure
import fast_simplification as fs
R0=DVK
A=np.load(os.path.join(R0,'models/moi-truong/nguon/Castle/masonry_layout.npz'));CELL=A['cells'];LAB=A['label'].astype(np.int32);NL=LAB.shape[0]
HM=nd.gaussian_filter(A['height'],4,mode='wrap')
MAS,TRIM,ROCK=0,1,2; MATN=['M_Masonry','M_CastleTrim','M_Rock']
CORE,DRESS,BRK=(.03,1.47),(1.53,2.72),(2.78,3.97)            # dai trong T_CastleTrim (m tu duoi len)
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------------------------------------------------------------- nhieu 3D
def _vol():
    r=np.random.default_rng(3).standard_normal((64,64,64));f=np.fft.fftfreq(64)*64;q=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+f[None,None,:]**2);w=np.fft.ifftn(np.fft.fftn(r)*np.exp(-((q-8)/3.0)**2)).real;return (w/w.std()).astype(np.float32)
VOL=_vol()
def noise(p,lam,seed=0):
    """p (...,3) met, buoc song lam -> N(0,1)"""
    p=np.asarray(p,np.float32);o=np.random.default_rng(seed+91).uniform(0,64,3);lam=np.broadcast_to(np.asarray(lam,np.float32),(3,));return nd.map_coordinates(VOL,[p[...,i]/lam[i]*8+o[i] for i in range(3)],order=1,mode='grid-wrap')
RT=np.random.default_rng(77).random((8,65536)).astype(np.float32)
def stone(u,v,side):
    """(u,v) met tren mat -> nhan vien, tam vien, ma ngau nhien"""
    fu,fv=np.floor(u/4),np.floor(v/4);uu,vv=u-fu*4,v-fv*4;l=LAB[np.minimum((vv/4*NL).astype(int),NL-1),np.minimum((uu/4*NL).astype(int),NL-1)]
    ok=l>=0;c=CELL[np.maximum(l,0)];wrap=(uu<c[...,0]-.12)&(c[...,1]>4);fu=fu-wrap
    return l,(c[...,0]+c[...,1])/2+fu*4,(c[...,2]+c[...,3])/2+fv*4,fu,((np.maximum(l,0)*131+(fu.astype(int)*7919)+(fv.astype(int)*4001)+side*911)%65536).astype(int)
SEAM=(CELL[:,0]<=.03)|(CELL[:,1]>=3.97)
def vuid(l,uid,var): return uid if not var else np.where((l>=0)&~SEAM[np.maximum(l,0)],(uid+var*977)%65536,uid)      # doi vien khuyet/thut, giu nguyen vien o moi noi
def hsamp(u,v): return nd.map_coordinates(HM,[v/4*NL-.5,u/4*NL-.5],order=1,mode='grid-wrap')
def fold(t,b): w=b[1]-b[0];t=np.mod(t,2*w);return b[0]+np.where(t>w,2*w-t,t)
# ---------------------------------------------------------------- gom luoi
class Mesh:
    def __init__(s): s.V=[];s.T=[];s.UV=[];s.M=[];s.C=[];s.n=0;s.S=[]
    def add(s,v,t,uv,m,c): s.V.append(np.asarray(v,np.float32));s.T.append(np.asarray(t)+s.n);s.UV.append(np.asarray(uv,np.float32));s.M.append(np.broadcast_to(m,len(t)).astype(np.int8));s.C.append(np.clip(c,0,1).astype(np.float32));s.n+=len(v)
    def tris(s): return sum(map(len,s.T))
    def save(s,p): np.savez(p,V=np.concatenate(s.V),T=np.concatenate(s.T),UV=np.concatenate(s.UV),M=np.concatenate(s.M),C=np.concatenate(s.C))
def vnorm(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n=np.zeros_like(v)
    for i in range(3): np.add.at(n,t[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9),f/np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12)
class Look:
    """mau dinh: R reu, G ban/hoc, B bien thien, A uot/vet nuoc. Tinh tren toa do CUOI cua mo-dun"""
    def __init__(s,foot=1.2,amt=1.0,ledges=(),zfoot=0,seed=0,up=.6,fk=.72,per=False,off=(0,0,0),top=None,extra=None): s.foot,s.amt,s.ledges,s.zf,s.seed,s.up,s.fk,s.per,s.off,s.top,s.extra=foot,amt,ledges,zfoot,seed,up,fk,per,np.array(off,np.float32),top,extra
    def nz(s,p,lam,k):
        """per: gan x=0/4 chuyen dan sang mot nhieu chung (doi xung) -> reu lien qua moi noi giua moi mo-dun tuong"""
        q=np.asarray(p,np.float32)+s.off;a=noise(q,lam,s.seed+k)
        if not s.per: return a
        d=np.clip(np.minimum(q[:,0],4-q[:,0]),0,2);c=noise(np.stack([d,q[:,1],q[:,2]],1),lam,500+k);w=smooth(0,.95,d);return (a*w+c*(1-w))/np.sqrt(w*w+(1-w)**2)
    def __call__(s,p,n,cav,rnd=0.0):
        z=p[:,2]-s.zf;up=np.clip(n[:,2],0,1);n1=s.nz(p,1.7,0);n2=s.nz(p,.4,1);n3=s.nz(p,3.2,2);ft=np.exp(-np.maximum(z,0)/s.foot)
        if s.top: ft=np.maximum(ft,.85*np.exp(-np.maximum(s.top[0]-z,0)/s.top[1]))
        st=s.nz(p,(.32,.32,3.6),3);wet=np.zeros(len(p),np.float32)
        for zl,ln in s.ledges: e=zl-z+.20*n1+.10*n2-.12;wet=np.maximum(wet,smooth(-.30,.30,e)*np.exp(-np.maximum(e,0)/ln)*smooth(-.1,1.5,st+.35*n3))      # chan tren rang cua, khong thanh vach thang
        side=1-up
        r=up**1.5*(s.up+.10+.30*n1)+cav*(.45+.25*n1)+ft*(s.fk*1.45*smooth(-1.0,.9,n1+.45*n3)+.18*n1+.14*n2)+wet*side*(.38+.30*n1)+.15*n1+.08*n2-.06
        if s.extra is not None: r=r+s.extra(p)*(1+.5*n1+.3*n2)
        g=cav*.75+np.clip(-n[:,2],0,1)*.35+wet*side*.62+ft*.28+.08*n2
        return np.stack([np.clip(r*s.amt,0,1),np.clip(g,0,1),np.clip(.5+.17*n3+.09*n1+rnd,0,1),np.clip(wet*.9+ft*.35+cav*.25,0,1)],1)
# ---------------------------------------------------------------- vien da roi
def block(ms,look,c,size,rot=None,seed=0,res=.16,r=.035,amp=.010,chips=1,cd=.10,band=DRESS,mat=TRIM,fn=None,cav=.12,xf=None,lam=.35,uvs=1.0,lo=False,dec=1.0):
    g=np.random.default_rng(seed);h=np.array(size)/2;r=min(r,.42*h.min());ax=[]
    for k in range(3):
        a=h[k];i=max(1,int(round((2*a-2*r)/res)));m=np.linspace(-(a-r),a-r,i+1);ax.append(np.r_[-a,m,a] if lo else np.r_[-a,-a+.33*r,m,a-.33*r,a])
    n=[len(a) for a in ax];I=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);on=((I==0)|(I==np.array(n)-1)).any(1);idx=np.full(len(I),-1);idx[on]=np.arange(on.sum());idx=idx.reshape(n);I=I[on]
    p=np.stack([ax[k][I[:,k]] for k in range(3)],1);T=[]
    for k in range(3):
        for e in (0,-1):
            f=np.take(idx,e if e==0 else n[k]-1,axis=k);a,b,cc,d=f[:-1,:-1],f[1:,:-1],f[1:,1:],f[:-1,1:];q=np.stack([a,b,cc,d],-1).reshape(-1,4)
            if (e==0)!=(k==1): q=q[:,::-1]
            alt=(np.arange(len(q))%2==0);T+=[np.where(alt[:,None],q[:,[0,1,2]],q[:,[0,1,3]]),np.where(alt[:,None],q[:,[0,2,3]],q[:,[1,2,3]])]
    T=np.concatenate(T);q=np.clip(p,-(h-r),h-r);d=p-q;nn=d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9);p=q+nn*r;off=g.uniform(0,40,3)
    for _ in range(chips):
        w=g.uniform(.35,1,3)*g.choice([-1,1],3)
        if band is DRESS:                                    # me goc/canh, khong cat cheo mat da
            w=w/h
            if g.random()<.55: w[g.integers(3)]*=.03
            w/=np.linalg.norm(w);sp_=np.abs(w*h).sum();cc=sp_-min(g.uniform(.3,1)*cd,sp_*.30)
        else:
            if g.random()<.5: w[g.integers(3)]*=.12
            w/=np.linalg.norm(w);cc=np.abs(w*h).sum()-g.uniform(.25,1)*cd;o=p@w-cc;p=p-w*np.maximum(o,0)[:,None]*.96
    p=p+nn*(noise(p+off,lam,1)*amp+noise(p+off,lam*.4,2)*amp*.45)[:,None]
    if dec<1:
        p2,T2=fs.simplify(p.astype(np.float32),T.astype(np.int32),target_count=max(26,int(len(T)*dec)),agg=5)
        if len(T2)>=12: p,T=p2.astype(float),T2.astype(int)
    _,fn0=vnorm(p,T);k=np.abs(fn0/np.array([1,1,1])).argmax(1);P=p[T]+np.array([g.uniform(0,4),g.uniform(0,4),0]) ;uo,vo=g.uniform(0,4),g.uniform(0,2)
    a=np.where(k[:,None]==0,P[...,1],P[...,0]);b=np.where(k[:,None]==2,P[...,1],P[...,2]);
    if size[2]>max(size[0],size[1])*1.3: a,b=np.where(k[:,None]==2,a,b),np.where(k[:,None]==2,b,a)
    w=(band[1]-band[0]);b0=(b-b.min())*uvs+min(vo,1)*max(0,w-(b.max()-b.min())*uvs);uv=np.stack([(a*uvs+uo)/4,fold(b0,band)*1/4],-1) if mat!=ROCK else np.stack([a/3+uo,b/3+vo],-1)
    if fn is not None: p=fn(p)
    if rot is not None: p=p@np.asarray(rot).T
    p=p+np.asarray(c)
    if xf is not None: p=p@xf[:3,:3].T+xf[:3,3]
    if (np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]])*(p[T].mean(1)-p.mean(0))).sum()<0: T=T[:,::-1];uv=uv[:,::-1]
    N,_=vnorm(p,T);cv=np.full(len(p),cav)+np.clip(-N[:,2],0,1)*.15;ms.add(p,T,uv,mat,look(p,N,cv,g.normal(0,.10)))
def Rz(d): a=math.radians(d);return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
def Rx(d): a=math.radians(d);return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
def Ry(d): a=math.radians(d);return np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
def Reul(g,a): return Rz(g.uniform(0,360))@Rx(math.degrees(g.uniform(-a,a)))@Ry(math.degrees(g.uniform(-a,a)))
def H4(R=np.eye(3),t=(0,0,0)): M=np.eye(4);M[:3,:3]=R;M[:3,3]=t;return M
# ---------------------------------------------------------------- SDF
class Arch:                                                  # vom nhon deu canh, e = lui ra dong tam
    def __init__(s,c,base,spring,hw): s.c,s.base,s.spring,s.hw=c,base,spring,hw
    def sd(s,x,z,e=0):
        R=2*s.hw+e;a=np.maximum(np.hypot(x-s.c-s.hw,z-s.spring),np.hypot(x-s.c+s.hw,z-s.spring))-R
        return np.maximum(np.where(z>s.spring,a,np.abs(x-s.c)-s.hw-e),s.base-z)
class Sdf:
    def __init__(s,lo,hi,h):
        s.h=h;s.lo=np.array(lo,float);n=np.ceil((np.array(hi)-lo)/h).astype(int)+1;s.ax=[(lo[i]+np.arange(n[i])*h).astype(np.float32) for i in range(3)];s.d=np.full(n,9,np.float32)
        s.X,s.Y,s.Z=s.ax[0][:,None,None],s.ax[1][None,:,None],s.ax[2][None,None,:]
    def sl(s,x0,x1,y0,y1,z0,z1,p=.6):
        o=[]
        for a,(u,v) in zip(s.ax,((x0,x1),(y0,y1),(z0,z1))): i,j=np.searchsorted(a,[u-p,v+p]);o.append(slice(i,max(j,i+1)))
        return tuple(o)
    def bx(s,q,x0,x1,y0,y1,z0,z1): X,Y,Z=s.X[q[0]],s.Y[:,q[1]],s.Z[:,:,q[2]];return np.maximum(np.maximum(np.abs(X-(x0+x1)/2)-(x1-x0)/2,np.abs(Y-(y0+y1)/2)-(y1-y0)/2),np.abs(Z-(z0+z1)/2)-(z1-z0)/2)
    def add(s,*b): q=s.sl(*b);s.d[q]=np.minimum(s.d[q],s.bx(q,*b))
    def cut(s,*b): q=s.sl(*b);s.d[q]=np.maximum(s.d[q],-s.bx(q,*b))
    def cutarch(s,A,e,t0,t1,axis='y'):
        """axis = truc xuyen qua vom"""
        S,TT=(s.X,s.Y) if axis=='y' else (s.Y,s.X);a=np.maximum(A.sd(S,s.Z,e),np.abs(TT-(t0+t1)/2)-(t1-t0)/2);s.d=np.maximum(s.d,-a)
def wallmesh(ms,look,S,target,keep=None,off=None,noside=(),xf=None,missing=.006,rough=1.0,wav=0.0,period=False,seed=0,corekeep=None,lump=1.0,var=0,topdress=True,masz=0.0,islands=True):
    """S.d ket cau -> luoi da xay. keep(x,y,z)>0 = con lai"""
    t0=time.time();h=S.h;d0=S.d;off=off or {};band=(d0<.14)&(d0>-.42);ix=np.nonzero(band);g=[np.gradient(d0,h,axis=a)[ix] for a in range(3)]
    p=np.stack([S.ax[a][ix[a]] for a in range(3)],1);n=np.stack(g,1);del g
    for q_ in noside: n[:,q_]*=1e-3
    an=np.abs(n);k=an.argmax(1);sgn=(n[np.arange(len(k)),k]>0).astype(int);side=k*2+sgn
    u=np.where(k==0,p[:,1],p[:,0]);v=p[:,2]-masz;ou=np.zeros(6);ov=np.zeros(6)
    for q,(a,b) in off.items(): ou[q],ov[q]=a,b
    u=u+ou[side];v=v+ov[side];l,cu,cv,fu,uid=stone(u,v,side);
    if period: uid=(np.maximum(l,0)*131+side*911)%65536
    uid=vuid(l,uid,var)
    isf=(k!=2)&~np.isin(k,noside);r0,r1,r2,r3=RT[seed%3,uid],RT[3,uid],RT[4,uid],RT[5,uid]
    dep=.17+.17*r1;so=np.where(r2<.035,-.04,0)+(r0-.62)*.040*rough;disp=np.where(isf,hsamp(u,v)-.034+np.where(l>=0,so,0),np.where(k==2,noise(p,.5,seed+9)*.012-.008,0))
    if wav: disp=disp+np.where(isf,noise(p,3.0,seed+4)*wav,0)
    D=d0.copy();D[ix]=d0[ix]-disp;dv=d0[ix];face=isf&(dv>-dep)
    if keep is not None or missing:
        kp=np.ones(d0.shape,bool);
        if keep is not None:
            q=np.nonzero(d0<.14);pp=np.stack([S.ax[a][q[a]] for a in range(3)],1);kk=(corekeep or keep)(pp[:,0],pp[:,1],pp[:,2]);nr=np.abs(kk)<1.2;w=np.zeros(len(pp),np.float32);w[nr]=(noise(pp[nr],.75,seed+5)*.13+noise(pp[nr],.3,seed+6)*.075)*lump;kp[q]=kk+w>.10
            x=np.where((k==1)&isf,cu-ou[side],p[:,0]);y=np.where((k==0)&isf,cu-ou[side],p[:,1]);z=np.where(isf,cv-ov[side]+masz,p[:,2]);kf=keep(x,y,z)+(r3-.5)*.42;kf=np.where(l<0,keep(p[:,0],p[:,1],p[:,2]),kf);m=face|((dv>-.0)&isf);a=kp[ix];a[m]=kf[m]>0
            loose=m&(kf<.7)&(r1*1.0<.10)&(l>=0);a[loose]=False;kp[ix]=a
        if missing: a=kp[ix];a[isf&(dv>-dep*.8)&(r2>1-missing)&(l>=0)]=False;kp[ix]=a
        if keep is not None: kp=nd.binary_opening(np.pad(kp,3,mode='edge'),nd.generate_binary_structure(3,1),iterations=2 if h<.035 else 1)[3:-3,3:-3,3:-3]
        sd=nd.distance_transform_edt(kp)-nd.distance_transform_edt(~kp);sd=nd.gaussian_filter(sd.astype(np.float32),.75)*h;D=np.maximum(D,-sd)
    if islands:                                              # bo manh lo lung
        lb,nn=nd.label(D<0)
        if nn>1: cn=np.bincount(lb.ravel());cn[0]=0;D[(lb!=cn.argmax())&(D<0)]=h*.5
        P1=np.pad(D,1,constant_values=1);lb,nn=nd.label(P1>=0)                         # lap bong kin trong long tuong
        if nn>1: m=((lb!=lb[0,0,0])&(P1>=0))[1:-1,1:-1,1:-1];D[m]=-h*.5
    S.D=D;ms.S.append((S,xf))
    D=np.pad(D,1,constant_values=1);v,t,_,_=measure.marching_cubes(D,0,spacing=(h,)*3,gradient_direction='ascent');v=v+S.lo-h;raw=len(t)
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=target,agg=4) if target<len(t) else (v,t)
    N,F=vnorm(v,t);occ=nd.gaussian_filter((D<0).astype(np.float32),max(1,.16/h));at=lambda a,q,o=0:nd.map_coordinates(a,[(q[:,i]-S.lo[i])/h+o for i in range(3)],order=1,mode='nearest')
    cav=np.clip((at(occ,v+N*.10,1)-.20)*2.6,0,1);c=v[t].mean(1);e=h*1.0
    dc=at(d0,c-F*.0);gn=np.stack([at(d0,c+np.eye(3)[a]*e)-at(d0,c-np.eye(3)[a]*e) for a in range(3)],1);
    for q_ in noside: gn[:,q_]=np.where(np.abs(F[:,q_])<.85,0,gn[:,q_])
    k=np.abs(gn).argmax(1);sg=(gn[np.arange(len(k)),k]>0).astype(int);side=k*2+sg;fk=np.abs(F).argmax(1)
    surf=dc>-.085;isf=(k!=2)&surf&(np.abs(F[np.arange(len(k)),k])>.42)&~np.isin(k,noside)&~((fk==2)&(np.abs(F[:,2])>.93)&(dc<-.05));P=v[t]
    U=np.where((k==0)[:,None],P[...,1],P[...,0])+ou[side][:,None];W=P[...,2]-masz+ov[side][:,None];uv=np.stack([U/4,W/4],-1);mat=np.where(isf,MAS,TRIM)
    a=np.where((fk==0)[:,None],P[...,1],P[...,0]);b=np.where((fk==2)[:,None],P[...,1],P[...,2]);bd=np.where(((k==2)&surf)[:,None],fold(b,DRESS),np.where((dc>-.27)[:,None],fold(b+.4,BRK),fold(b,CORE)));uv=np.where(isf[:,None,None],uv,np.stack([(a+.37)/4,bd/4],-1))
    vk=np.abs(N).argmax(1);uu=np.where(vk==0,v[:,1],v[:,0])+0;lu,_,_,_,ui=stone(uu+ou[vk*2+(N[np.arange(len(vk)),vk]>0)],v[:,2]-masz+ov[vk*2+(N[np.arange(len(vk)),vk]>0)],0);ui=vuid(lu,ui,var);rnd=np.where(vk==2,0,(RT[6,ui]-.5)*.34)
    if xf is not None: v=v@xf[:3,:3].T+xf[:3,3];N=N@xf[:3,:3].T
    ms.add(v,t,uv,mat,look(v,N,cav,rnd));print(f'  {len(S.d.ravel())/1e6:.1f}M voxel, tho {raw}, con {len(t)}, {time.time()-t0:.0f}s',flush=True)
# ---------------------------------------------------------------- chi tiet
DEC=dict(SM_TowerIntact=.155,SM_Gate=.25,SM_TowerBroken=.5,SM_WallCorner=.55,SM_Steps=.5,SM_Wall=.8,SM_WallBase=.6,SM_WallBroken=.7,SM_Rubble=.8,SM_RubbleB=.8,SM_RubbleMound=.5,SM_Rock=.5,SM_Boulder=.6)
class Kit:
    def __init__(s,name,look,seed,xf=None,keep=None): s.ms=Mesh();s.look=look;s.seed=seed*1000;s.name=name;s.g=np.random.default_rng(seed);s.xf=xf;s.keep=keep;s.dec=DEC.get(name,1.0)
    def b(s,c,size,**k):
        s.seed+=1
        if s.keep is not None and s.keep(*[np.array([q]) for q in c])[0]<0: return
        k.setdefault('xf',s.xf);k.setdefault('dec',min(1,s.dec*(1.7 if c[2]<3.4 and s.name in ('SM_Gate','SM_TowerIntact') and 'fn' not in k else 1)));block(s.ms,s.look,c,size,seed=s.seed,**k)
    def bx(s,x0,x1,y0,y1,z0,z1,**k): s.b(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),**k)
    def row(s,a0,a1,mk,ln=1.0,gap=.006,**k):
        """hang da dai a0..a1; mk(a,b)->hop"""
        n=max(1,round((a1-a0)/ln));w=np.ones(n)+(s.g.uniform(-.22,.22,n) if n>1 else 0);x=a0+np.r_[0,np.cumsum(w)/w.sum()]*(a1-a0)
        for a,b in zip(x,x[1:]): s.bx(*mk(a+gap*(a>a0),b-gap*(b<a1)),**k)
    def ring(s,A,e,th,fr,dp,n=9,jamb=.42,axis='y',sgn=1,at=0,res=.15,crown=True,**k):
        """vien vom: e lui, th be rong mat vom, fr mat ngoai, dp chieu sau"""
        def put(p):                                          # p: (s, sau, z)
            return p if axis=='y' else p[:,[1,0,2]]
        nj=max(1,round((A.spring-A.base)/jamb));h=(A.spring-A.base)/nj;R=2*A.hw+e
        for sd in (-1,1):
            for i in range(nj):
                w=th+(.12 if i%2 else 0);c=(A.c+sd*(A.hw+e+w/2),fr+dp/2,A.base+(i+.5)*h);sz=(w,dp,h-.012)
                if axis!='y': c,sz=(c[1],c[0],c[2]),(sz[1],sz[0],sz[2])
                s.b(c,sz,res=res,**k)
            am=math.acos(min(1,A.hw/R))
            for i in range(n):
                a0,a1=am*i/n,am*(i+1)/n;m=(a0+a1)/2;w=th+(.08 if i%2 else 0);arc=(a1-a0)*(R+w/2)-.012;cx=A.c-sd*A.hw
                def fn(p,m=m,w=w,cx=cx,sd=sd): ang=m+p[:,2]/(R+w/2);r=R+w/2+p[:,0];q=np.stack([cx+sd*r*np.cos(ang),p[:,1]+fr+dp/2,A.spring+r*np.sin(ang)],1);return put(q)
                s.b((0,0,0),(w,dp,arc),fn=fn,res=res,**k) if s.keep is None else s.b((0,0,0),(w,dp,arc),fn=fn,res=res,**k)
        if crown:
            zt=A.spring+math.sqrt(R*R-A.hw**2);c=(A.c,fr+dp/2-.02,zt+th*.62);sz=(th*.8,dp+.04,th*1.15)
            if axis!='y': c,sz=(c[1],c[0],c[2]),(sz[1],sz[0],sz[2])
            s.b(c,sz,res=res,**k)
    def merlon(s,S,x0,x1,y0,y1,z0,z1,low=False,cap=True,ch=.17):
        """mieng tuong (SDF) + da mu"""
        g=s.g;zt=z1-ch if cap else z1
        if low: zt=z0+(z1-z0)*g.uniform(.35,.6)
        S.add(x0+.03,x1-.03,y0+.03,y1-.03,z0-.4,zt)
        if cap and not low:
            L=max(x1-x0,y1-y0);n=2 if L>.95 else 1
            for i in range(n):
                if n==2 and g.random()<.12: continue
                if x1-x0>=y1-y0: a=x0-.03+(x1-x0+.06)*i/n;s.bx(a+.004,a+(x1-x0+.06)/n-.004,y0-.0,y1+.0,z1-ch-.03,z1,chips=2,cd=.10,r=.045)
                else: a=y0-.03+(y1-y0+.06)*i/n;s.bx(x0,x1,a+.004,a+(y1-y0+.06)/n-.004,z1-ch-.03,z1,chips=2,cd=.10,r=.045)
    def slit(s,S,c,z,axis,sgn,face,h=1.3,w=.17,dp=.7):
        """lo ban ten: khe + khung da"""
        t0,t1=sorted((face-sgn*-.3,face-sgn*dp))
        if axis=='y': S.cut(c-w/2,c+w/2,t0,t1,z,z+h)
        else: S.cut(t0,t1,c-w/2,c+w/2,z,z+h)
        def bb(a0,a1,z0,z1,o=.05,d=.3):
            q=sorted((face+sgn*o,face-sgn*d));s.bx(*((a0,a1,*q,z0,z1) if axis=='y' else (*q,a0,a1,z0,z1)),r=.022,res=.2)
        for sd in (-1,1):
            for i in range(3): a=sorted((c+sd*w/2,c+sd*(w/2+(.30 if i%2 else .19))));bb(*a,z+i*h/3+.004,z+(i+1)*h/3-.004)
        bb(c-w/2-.27,c+w/2+.27,z+h,z+h+.24,.06);bb(c-w/2-.24,c+w/2+.24,z-.15,z,.07)
    def quoin(s,cx,cy,z0,z1,h=.36,L=.62,W=.36,pr=.014,start=0,res=.26):
        n=round((z1-z0)/h);h=(z1-z0)/n;sx,sy=np.sign(cx-s.qc[0]),np.sign(cy-s.qc[1])
        for i in range(n):
            a,b=(L,W) if (i+start)%2 else (W,L);a*=s.g.uniform(.85,1.12);b*=s.g.uniform(.85,1.12);x=sorted((cx+sx*pr,cx-sx*a));y=sorted((cy+sy*pr,cy-sy*b));s.bx(*x,*y,z0+i*h+.005,z0+(i+1)*h-.005,res=res,r=.05,amp=.014,chips=s.g.integers(1,3),cd=.09)
    def prune(s,S,xf=None,keep=0):
        """bo da roi khong cham vao khoi tuong (SDF S.D)"""
        ms=s.ms;off=np.r_[0,np.cumsum([len(v) for v in ms.V])];ok=[]
        for i,v in enumerate(ms.V):
            if len(v)>1500: ok.append(True);continue
            p=(v-xf[:3,3])@xf[:3,:3] if xf is not None else v;q=[(p[:,a]-S.lo[a])/S.h for a in range(3)];d=nd.map_coordinates(S.D,q,order=1,mode='constant',cval=1.0);ok.append((d<.0).sum()>=max(2,.12*len(v)))
        n=0;T=[];
        for i,k in enumerate(ok):
            if k: T.append(ms.T[i]-off[i]+n);n+=len(ms.V[i])
        for a in ('V','UV','M','C'): setattr(ms,a,[x for x,k in zip(getattr(ms,a),ok) if k])
        ms.T=T;ms.n=n;print('  bo da khong co cho tua:',len(ok)-sum(ok))
    def hide(s):
        """bo tam giac cua da roi nam sau trong long tuong"""
        n=0
        for i,v in enumerate(s.ms.V):
            if len(v)>1500: continue
            ins=np.zeros(len(v),bool)
            for S,xf in s.ms.S:
                p=(v-xf[:3,3])@xf[:3,:3] if xf is not None else v;ins|=nd.map_coordinates(S.D,[(p[:,a]-S.lo[a])/S.h for a in range(3)],order=1,mode='constant',cval=1.0)<-.022
            k=~ins[s.ms.T[i]-s._off(i)].all(1)
            if k.all(): continue
            n+=(~k).sum()
            for a in ('T','UV','M'): getattr(s.ms,a)[i]=getattr(s.ms,a)[i][k]
        # bo dinh thua
        V=[];T=[];C=[];o=0
        for i,v in enumerate(s.ms.V):
            t=s.ms.T[i]-s._off(i)
            if len(t)==0: V.append(v[:0]);C.append(s.ms.C[i][:0]);T.append(t);continue
            u,t2=np.unique(t,return_inverse=True);V.append(v[u]);C.append(s.ms.C[i][u]);T.append(t2.reshape(-1,3)+o);o+=len(u)
        s.ms.V,s.ms.T,s.ms.C,s.ms.n=V,T,C,o;print('  bo tam giac an:',n)
    def _off(s,i):
        if getattr(s,'_c',None) is None or len(s._c)!=len(s.ms.V)+1: s._c=np.r_[0,np.cumsum([len(v) for v in s.ms.V])]
        return s._c[i]
    def finish(s,out): s._c=None;s.hide();s.ms.save(os.path.join(out,s.name+'.npz'));print(s.name,'tam giac',s.ms.tris(),'dinh',s.ms.n,flush=True)
def lerp_tab(z,tab): t=np.array(tab,float);return np.interp(z,t[:,0],t[:,1])
# ================================================================ MO-DUN
def parapet_wall(K,S,x0,x1,skip=lambda x:False,ends=True):
    K.row(max(x0,0),min(x1,4),lambda a,b:(a,b,0.0,.42,4.5,4.72),.8,res=.2);K.row(max(x0,0),min(x1,4),lambda a,b:(a,b,.62,1.0,4.52,4.72),.9,res=.25)
    S.add(x0,x1,.05,.55,4.4,5.22)
def wall(name,out,seed,var=0,slit=2.0,low=None):
    K=Kit(name,Look(1.1,ledges=[(4.5,1.6),(2.0,.8)],seed=seed,up=.85,per=True),seed);S=Sdf((-.12,-.12,-.12),(4.12,1.12,6.05),.025);S.add(-.05,4.05,.045,.955,-.05,4.62);parapet_wall(K,S,-.05,4.05)
    for i,a in enumerate((.45,2.45)): K.merlon(S,a,a+1.1,.05,.55,5.22,6.0,low=low==i)
    if slit: K.slit(S,slit,2.0,'y',-1,.045,h=1.05)
    wallmesh(K.ms,K.look,S,24000,noside=(0,),period=True,seed=1,var=var,missing=.006 if not var else .010);K.finish(out)
def SM_Wall(out): wall('SM_Wall',out,11)
def SM_WallB(out): wall('SM_WallB',out,12,var=1,slit=None)
def SM_WallC(out): wall('SM_WallC',out,14,var=2,slit=1.15,low=1)
def SM_WallBroken(out):
    K=Kit('SM_WallBroken',Look(1.1,ledges=[(4.5,1.3)],seed=23,up=.95,per=True),23);e=[(0,4.25),(1.5,4.15),(1.8,3.55),(2.6,3.15),(3.1,2.5),(3.6,2.2),(4.1,1.55),(4.7,1.25),(5.15,.7),(5.3,.6),(5.42,-1),(6,-2)]
    kp=lambda x,y,z:lerp_tab(z,e)+.16*np.sin(z*5+y*2.4)-x
    S=Sdf((-.12,-.12,-.12),(4.12,1.12,6.05),.025);S.add(-.05,4.05,.045,.955,-.05,5.1);S.add(-.05,4.05,.05,.55,4.4,5.75);wallmesh(K.ms,K.look,S,32000,keep=kp,noside=(0,),period=True,seed=1,missing=.03)
    K.bx(0,.93,0,.42,4.5,4.72,res=.2,chips=3)
    g=K.g
    for i in range(16):                                      # da long nam tren bac vo
        z=g.uniform(1.6,5);x=float(lerp_tab(z,e))-g.uniform(.05,.4);s=g.uniform(.16,.34)
        zz=np.linspace(0,5.7,60);top=zz[np.nonzero(kp(np.full(60,x),.5,zz)>0)[0].max()]
        if top<5: K.b((x,g.uniform(.25,.75),top+s*.12),(s*1.4,s,s*.8),rot=Reul(g,.35),chips=4,cd=.14,band=BRK,res=.12)
    K.finish(out)
def SM_WallBase(out):
    K=Kit('SM_WallBase',Look(1.5,1.1,ledges=[(2.5,1.2)],seed=31,up=.72,per=True,off=(0,-.5,-3),top=(3.0,.8)),31);S=Sdf((-.12,-.12,-.12),(4.12,1.62,3.05),.028);S.add(-.05,4.05,.045,1.455,-.05,2.6);S.add(-.05,4.05,.62,1.455,2.4,2.93);wallmesh(K.ms,K.look,S,14000,noside=(0,),period=True,seed=2,rough=1.2)
    n=4
    for i in range(n): K.b((i+.5,.31,2.70),(1-.012,.80,.24),rot=Rx(42),res=.14,chips=1,r=.04)
    K.row(0,4,lambda a,b:(a,b,.52,1.46,2.84,3.0),1.0,res=.3);K.finish(out)
def SM_WallCorner(out):
    K=Kit('SM_WallCorner',Look(1.1,ledges=[(6,1.8)],seed=41),41);K.qc=(1.5,1.5);S=Sdf((-.12,-.12,-.12),(3.12,3.12,7.55),.032);S.add(.05,2.95,.05,2.95,-.05,6.1)
    for q in ((.05,2.95,.05,.55),(.05,2.95,2.45,2.95),(.05,.55,.05,2.95),(2.45,2.95,.05,2.95)): S.add(*q,6,6.75)
    for a in (0,2.0):
        for b in (0,2.0):
            if (a,b)!=(2.0,2.0): K.merlon(S,a+.03,a+.97,b+.03,b+.97,6.75,7.5,ch=.18)
    for z in (6.0,):
        for q in range(4):
            o={0:lambda a,b:(a,b,0,.4,z,z+.25),1:lambda a,b:(a,b,2.6,3,z,z+.25),2:lambda a,b:(0,.4,a,b,z,z+.25),3:lambda a,b:(2.6,3,a,b,z,z+.25)}[q];K.row(0 if q<2 else .4,3 if q<2 else 2.6,o,.85,res=.24)
    K.slit(S,1.5,3,'y',-1,.05,h=1.1);K.slit(S,1.5,3,'x',1,2.95,h=1.1)
    wallmesh(K.ms,K.look,S,26000,off={0:(.7,0),1:(2.1,0),2:(1.3,0),3:(3.1,0)},seed=2);[K.quoin(x,y,0,6,L=.50,W=.30) for x in (.05,2.95) for y in (.05,2.95)];K.finish(out)
def SM_Gate(out):
    K=Kit('SM_Gate',Look(1.7,ledges=[(9.5,1.8),(7.0,1.3),(3.5,1.0)],seed=53,up=.95,fk=.95,extra=lambda p:.42*np.exp(-np.maximum(p[:,2],0)/3.6)*(smooth(1.5,0,np.abs(p[:,0]))+smooth(1.5,0,np.abs(p[:,0]-12)))),53);S=Sdf((-.12,-.12,-.12),(12.12,3.12,11.05),.04);c=6.0;A=Arch(c,-1,2.2,2.2);AJ=Arch(c,0,2.2,2.2)
    S.add(.5,11.5,.85,2.90,-.05,8.95);S.add(-.02,.6,.65,2.1,-.05,9.4);S.add(11.4,12.02,.65,2.1,-.05,9.4)
    S.cutarch(A,.03,1.4,3.6);S.cutarch(A,.36,1.13,1.52);S.cutarch(A,.69,.2,1.17)
    for x0 in (0,9.4):
        a,b=x0+.05,x0+2.55;S.add(a,b,.05,2.95,-.05,9.6)
        for q in ((a,b,.05,.5),(a,b,2.5,2.95),(a,a+.45,.05,2.95),(b-.45,b,.05,2.95)): S.add(*q,9.5,10.2)
        for i,mx in enumerate((x0,x0+1.65)):
            for j,my in enumerate((0,1.05,2.1)):
                if j==1 or (i,j,x0)==(1,2,0): 
                    if j==1: S.add(*((a,a+.45) if i==0 else (b-.45,b)),1.1,1.9,10,10.3)
                    continue
                K.merlon(S,mx+.02,mx+.93,my+.02,my+.88,10.2,11.0,ch=.2)
        for zz,pr in ((9.5,.0),(3.5,.0)):
            hh=.25 if zz>9 else .2
            K.row(x0,x0+2.6,lambda p,q:(p,q,0,.4,zz,zz+hh),.85,res=.22);K.row(.4,2.6,lambda p,q:(x0,x0+.4,p,q,zz,zz+hh),.9,res=.25) if x0>0 or zz>9 else None;K.row(.4,2.6,lambda p,q:(x0+2.2,x0+2.6,p,q,zz,zz+hh),.9,res=.25) if x0==0 or zz>9 else None
        K.row(x0,x0+2.6,lambda p,q:(p,q,2.6,3.0,9.5,9.75),.9,res=.25)
        K.slit(S,x0+1.3,5.0,'y',-1,.05,h=1.25);K.qc=(x0+1.3,1.5)
        for x in (a,b):
            for y in (.05,2.95): K.quoin(x,y,0,9.5,start=int(x>5)+int(y>1),L=.56,W=.32,res=.3) if y<1 or True else None
    # con son + lan can
    n=9
    for i in range(n):
        x=2.95+(9.05-2.95)*i/(n-1);K.bx(x-.15,x+.15,.45,1.0,6.86,7.12,r=.05,res=.2);K.bx(x-.17,x+.17,.24,1.0,7.12,7.42,r=.05,res=.2)
    K.row(2.56,9.44,lambda a,b:(a,b,.2,.95,7.42,7.66),.95,res=.22);S.add(2.5,9.5,.30,.85,7.6,9.15);S.add(2.5,9.5,2.5,2.95,8.9,9.35)
    for i in range(5): K.merlon(S,2.72+i*1.36,2.72+i*1.36+.98,.27,.87,9.15,10.0,low=i==3)
    for i in range(5):
        if i!=1: K.merlon(S,2.72+i*1.36,2.72+i*1.36+.95,2.48,2.96,9.3,9.95,low=i==4)
    K.row(2.6,9.4,lambda a,b:(a,b,.85,2.6,8.9,9.02),1.2,res=.5)
    wallmesh(K.ms,K.look,S,41500,off={0:(.9,.0),1:(2.6,0),2:(0,0),3:(1.7,0)},seed=0,wav=.012);z=dict(chips=1,cd=.07)
    K.ring(AJ,0,.42,1.5,.55,9,**z);K.ring(AJ,.33,.42,1.13,.45,9,**z);K.ring(AJ,.66,.50,.78,.45,10,**z);K.ring(AJ,0,.45,2.5,.5,9,res=.25,**z)
    B=Arch(c,2.0,2.2,2.2);K.ring(B,1.20,.17,.66,.3,12,jamb=.5,res=.2,crown=False,r=.05,chips=0)
    for x in (2.67,9.33): K.bx(x-.2,x+.2,.6,.95,1.82,2.05,r=.06)
    K.finish(out)
def SM_TowerIntact(out):
    K=Kit('SM_TowerIntact',Look(4.6,1.3,ledges=[(12.35,3.2),(19.4,2.4),(13.0,.4)],seed=67,up=.9,fk=.88),67);S=Sdf((-5.1,-5.1,-.1),(5.1,5.1,22.02),.05);w=4.74;T=1.2;A=Arch(0,13,15.3,1.75);AC=Arch(0,13.0,15.3,1.75);K.qc=(0,0)
    S.add(-w,w,-w,w,-.05,19.7);S.add(-4.95,4.95,-4.95,4.95,-.05,.95);S.cut(-w+T,w-T,-w+T,w-T,12.98,30)
    for ax in 'xy':
        for sg in (-1,1): t=sorted((sg*(w-T-.5),sg*(w+.6)));S.cutarch(A,.03,*t,axis=ax)
    for q in range(2):
        for sg in (-1,1):
            t=sorted((sg*4.93,sg*4.40));S.add(*((-4.93,4.93,*t) if q else (*t,-4.93,4.93)),19.4,20.6)
    for i in range(4):                                       # lo chau mai + thap con goc
        for sg in (-1,1):
            for q in range(2):
                a=-3.4+i*1.83
                if (i,sg,q) in ((2,-1,1),(0,1,0)): continue
                low=(i,sg,q) in ((1,1,1),(2,-1,0));t=sorted((sg*4.95,sg*4.38));K.merlon(S,*((a,a+1.3,*t) if q else (*t,a,a+1.3)),20.6,21.6,low=low)
    for x in (-1,1):
        for y in (-1,1): a,b=sorted((x*4.97,x*3.85));e,f=sorted((y*4.97,y*3.85));K.merlon(S,a,b,e,f,20.6,22.0 if (x,y)!=(-1,1) else 21.7,ch=.24)
    for q in range(4):
        ax='y' if q%2==0 else 'x';sg=[-1,1,1,-1][q]
        for c,z in {0:((-1.5,4.55),(1.6,9.1)),1:((0,7.8),),2:((0,9.1),),3:((.9,6.5),(-1.3,9.75))}[q]: K.slit(S,c,z,ax,sg,sg*w,h=1.35,w=.2)
        t=sorted((sg*4.95,sg*4.3));mk=(lambda z0,z1:(lambda a,b:(a,b,*t,z0,z1))) if ax=='y' else (lambda z0,z1:(lambda a,b:(*t,a,b,z0,z1)));e=4.95 if ax=='y' else 4.3;K.row(-e,e,mk(12.4,12.72),1.15,res=.3)
        t=sorted((sg*4.86,sg*4.3));K.row(-min(e,4.86),min(e,4.86),mk(12.72,13.0),1.0,res=.3);t=sorted((sg*5.0,sg*3.7));e=5.0 if ax=='y' else 3.7;K.row(-e,e,mk(19.52,19.85),1.15,res=.35)
        for i in range(12):                                  # con son
            a=-4.4+i*.8;t2=sorted((sg*4.96,sg*4.6));K.bx(*((a-.14,a+.14,*t2,19.12,19.52) if ax=='y' else (*t2,a-.14,a+.14,19.12,19.52)),r=.06,res=.3)
        fr=sg*w;dp=T+.02;f0=fr-.06 if sg<0 else fr-.42;K.ring(AC,0,.40,f0,.48,8,axis=ax,res=.24,chips=1,cd=.08);B=Arch(0,15.0,15.3,1.75);K.ring(B,.42,.16,sg*w-.12 if sg<0 else sg*w-.18,.3,9,axis=ax,crown=False,res=.3,r=.05,chips=0)
        f1=sorted((sg*(w-T)-.03*sg,sg*(w-T)+.35*sg))[0];K.ring(AC,0,.36,f1,.38,8,axis=ax,res=.35,chips=1)
        # tracery con sot: tru giua gay + hai nhanh
        ht=[2.7,1.2,3.3,2.0][q];m=sg*(w-.55)
        def P(s,z): return (s,m,z) if ax=='y' else (m,s,z)
        sz=(.17,.24) if ax=='y' else (.24,.17)
        zz=13.1
        while zz<13.1+ht: K.b(P(0,zz+.29),(*sz,.64),r=.03,res=.25,chips=1,cd=.05);zz+=.6
        if ht>2.5:
            for sd in (-1,1):
                for i in range(3+(sd>0)): an=math.radians(12+i*17);K.b(P(sd*(.95-.93*math.cos(an)),15.75+.93*math.sin(an)*1.2),(*sz,.42),rot=(Ry(sd*(8+i*17)) if ax=='y' else Rx(-sd*(8+i*17))),r=.03,res=.3,chips=0)
        t=sorted((sg*5.0,sg*4.55));e=5.0 if ax=='y' else 4.55;K.row(-e,e,mk(.82,1.10),1.25,res=.3,r=.07);K.row(-1.95,1.95,(lambda a,b:(a,b,*sorted((sg*4.9,sg*3.55)),12.92,13.1)) if ax=='y' else (lambda a,b:(*sorted((sg*4.9,sg*3.55)),a,b,12.92,13.1)),.95,res=.35)
    wallmesh(K.ms,K.look,S,42000,off={0:(.9,.6),1:(2.6,1.9),2:(0,0),3:(1.7,2.8)},seed=0,wav=.018)
    for x in (-w,w):
        for y in (-w,w): K.quoin(x,y,1.1,12.4,h=.42,L=.78,W=.42,start=int(x>0)+int(y>0),res=.4);K.quoin(x,y,13,19.5,h=.42,L=.74,W=.40,start=int(x>0),res=.4)
    K.finish(out)
TILT=20
def SM_TowerBroken(out):
    X=H4(Ry(-TILT));w=4.40;T=1.15;top=10.4
    fb=[(-2.2,1.0),(0,1.7),(1.5,2.6),(3,3.3),(5,3.75),(6.5,3.6),(8,2.9),(9.3,2.0),(10.4,1.5),(12.2,1.8)];bb=[(-2.2,.6),(0,1.1),(2,2.0),(4,3.4),(6,4.6),(8,4.2),(10,2.9),(12.2,2.7)]
    def rag(z): return .42*np.sin(z*1.75+.6)+.22*np.sin(z*4.3+1.2)
    def kp(x,y,z):
        a=smooth(-3,3.2,y);b=lerp_tab(z,fb)*(1-a)+lerp_tab(z,bb)*a+rag(z+y*.35);k=(w-b)-x
        cr=np.where((y<-2.9)&(z>4.9)&(z<9.4),np.abs(x-(-.25+.27*(z-6)+.32*np.sin(z*2.3)))-.13+.12*np.abs(z-7.4)/2.2,9)          # khe nut mat truoc
        lw=z+1.4+.35*np.sin(x*2.1+y)+.2*np.sin(y*3.3);hole=np.hypot((x+4.4)*.5,np.hypot(y-1.2,(z-8.2)*.8))-.75
        fl=np.where((np.abs(y)<3.15)&(z>5.8)&(z<6.75)&(x>-3.15),-1.5+.55*np.sin(y*2.1+.5)+.28*np.sin(y*5.7)-x,9)            # san tang gay lom chom
        return np.minimum(np.minimum(np.minimum(np.minimum(k,cr),lw),hole),fl)
    L=Look(1.0,.85,ledges=[(9.6,2.2)],seed=79,up=.7);K=Kit('SM_TowerBroken',L,79,xf=X,keep=kp);K.qc=(0,0);S=Sdf((-4.75,-4.75,-2.2),(4.75,4.75,12.65),.05)
    S.add(-w,w,-w,w,-2.1,top+.1);S.cut(-w+T,w-T,-w+T,w-T,-3,13);S.add(-w+T-.1,-.7,-w+T-.1,w-T+.1,6.0,6.6);z=top+.3
    for q in range(2):
        for sg in (-1,1): t=sorted((sg*4.55,sg*4.05));S.add(*((-4.55,4.55,*t) if q else (*t,-4.55,4.55)),top-.2,z+.65)
    for i in range(5):
        for q,sg in ((1,-1),(1,1),(0,-1)):
            a=-4.55+i*1.95;t=sorted((sg*4.57,sg*4.02));c=(a+.6,sg*4.3) if q else (sg*4.3,a+.6)
            if (i,q)==(3,0) or kp(np.array([c[0]+.45*q]),np.array([c[1]]),np.array([z+1]))[0]<0: continue
            K.merlon(S,*((a,min(a+1.2,4.57),*t) if q else (*t,a,min(a+1.2,4.57))),z+.65,z+1.62,low=(i,q,sg) in ((4,1,-1),(1,1,1)))
    for c,zz,ax,sg in ((-2.0,7.15,'y',-1),(-1.1,3.25,'y',-1),(1.0,6.5,'x',-1),(-1.4,2.6,'x',-1)): K.slit(S,c,zz,ax,sg,sg*w,h=1.35,w=.2)
    for q in range(3):
        ax='y' if q<2 else 'x';sg=[-1,1,-1][q];t=sorted((sg*4.6,sg*3.4));e=4.6 if ax=='y' else 3.4;K.row(-e,e,(lambda a,b:(a,b,*t,top,top+.3)) if ax=='y' else (lambda a,b:(*t,a,b,top,top+.3)),1.05,res=.25,chips=2)
        for i in range(11):
            a=-4.1+i*.8;t2=sorted((sg*4.58,sg*4.2));K.bx(*((a-.13,a+.13,*t2,top-.36,top) if ax=='y' else (*t2,a-.13,a+.13,top-.36,top)),r=.06,res=.3)
    for y in (-w,w): K.quoin(-w,y,-1.3,top-.02,h=.42,L=.76,W=.42,res=.36)
    wallmesh(K.ms,L,S,37000,keep=kp,xf=X,off={0:(.9,.6),1:(2.6,1.9),2:(0,.4),3:(1.7,2.8)},seed=1,missing=.03,wav=.02,rough=1.3,lump=1.15)
    K.prune(S,X)
    # goc thap con dung phia +X
    K.xf=None;K.keep=None;pr=[(0,4.2),(1.1,3.6),(1.8,2.7),(2.6,1.9),(3.4,1.4),(4.4,.75),(5,.3)]
    k2=lambda x,y,z:np.where(x>3.1,lerp_tab(z,pr)+.25*np.sin(z*4+x)-np.abs(y+.25)*1.0,np.minimum(x-1.4-lerp_tab(z,[(0,0),(.8,.4),(1.6,1.2),(2.5,2.0),(3,2.4)]),2.75-z+.2*np.sin(x*4)))
    S=Sdf((1.2,-4.6,-.15),(5.15,4.6,4.9),.045);S.add(3.65,4.95,-4.4,4.4,-.1,4.7);S.add(1.5,4.95,-4.4,-3.2,-.1,2.7);S.add(1.5,4.95,3.2,4.4,-.1,2.7);wallmesh(K.ms,Look(1.2,ledges=(),seed=80,up=.8),S,12000,keep=k2,off={0:(.9,0),1:(2.6,0),2:(.6,0),3:(1.7,0)},seed=2,missing=.04,rough=1.4)
    n0=len(K.ms.V);mound(K,2.9,3.5,1.55,c=(.9,0),seed=8,lk=Look(3,1.2,seed=8,up=.85));mv=K.ms.V[n0]
    from scipy.interpolate import LinearNDInterpolator
    sf=LinearNDInterpolator(mv[:,:2],mv[:,2],fill_value=-.05);g=K.g
    for i in range(46):                                      # da ket trong long thap, tua tren go
        s=g.uniform(.3,1.0)*(1.2 if i<12 else .7);x=g.uniform(-2.2,3.6);y=g.uniform(-3.4,3.4);z=max(-.05,float(sf(x,y)))
        K.b((x,y,z),(s*1.3,s,s*.75),rot=Reul(g,.5),chips=5,cd=.3*s,band=BRK if g.random()<.6 else DRESS,res=.2,r=.05)
    K.finish(out)
def mound(K,X,Y,Z,c=(0,0),seed=0,lk=None,nr=16,na=44,lob=.14):
    """go vun da va dat, chan chim 25 cm"""
    r=np.linspace(0,1,nr+1)[1:];a=np.arange(na)*2*np.pi/na;R,Q=np.meshgrid(r,a,indexing='ij');P=np.stack([np.cos(Q)*R,np.sin(Q)*R,Q*0],-1);w=1+lob*noise(np.stack([np.cos(Q),np.sin(Q),R*0+seed],-1),1.6,seed);x,y=P[...,0]*X*w,P[...,1]*Y*w;q=R
    z=Z*(1-q)**.92*(1+.0*q)-.0;p=np.stack([x,y,z],-1).reshape(-1,3);nn=noise(p+seed*3.1,1.2,seed)*.16+noise(p+seed,.45,seed+1)*.08;p[:,2]+=nn*np.repeat(np.clip((1-r)*4,0,1),na)-(1.1 if X>5 else .35)*np.repeat(np.clip((r-.95)/.05,0,1),na)-.02
    v=np.r_[[[0,0,Z]],p]+np.array([c[0],c[1],0]);T=[(0,1+i,1+(i+1)%na) for i in range(na)]
    for j in range(nr-1):
        for i in range(na): a0,a1,b0,b1=1+j*na+i,1+j*na+(i+1)%na,1+(j+1)*na+i,1+(j+1)*na+(i+1)%na;T+=[(a0,b0,b1),(a0,b1,a1)]
    T=np.array(T);N,_=vnorm(v,T);P=v[T];_,F=vnorm(v,T);k=np.abs(F*np.array([1,1,.8])).argmax(1)[:,None];uv=np.stack([np.where(k==0,P[...,1],P[...,0])/4,fold(np.where(k==2,P[...,1],P[...,2]),CORE)/4],-1);C=(lk or K.look)(v,N,np.full(len(v),.3));C[:,1]=np.maximum(C[:,1],.45);K.ms.add(v,T,uv,TRIM,C)
def rubble(name,out,seed,X=3.2,Y=2.7,Z=1.95,big=16,mid=62,small=150,lob=.14):
    K=Kit(name,Look(.9,.85,seed=seed,up=.42),seed);g=K.g;mound(K,X*1.02,Y*1.02,Z,seed=seed,lob=lob,nr=16 if X<5 else 26,na=44 if X<5 else 72,lk=Look(2,1.1,seed=seed,up=.85))
    pp_=[];mv=K.ms.V[0]
    from scipy.interpolate import LinearNDInterpolator
    sf=LinearNDInterpolator(mv[:,:2],mv[:,2],fill_value=-.05)                      # do cao go that, de vien da lun vao go
    def surf(x,y): return max(-.05,float(sf(x,y)))
    for i in range(big+mid+small):
        t=0 if i<big else 1 if i<big+mid else 2;cd_=[]
        for _ in range(7):                                   # rai deu: chon diem xa cac vien da co nhat
            a=g.uniform(0,6.283);q=math.sqrt(g.uniform(0,(.66,.97,1.18)[t]));p_=(math.cos(a)*X*q,math.sin(a)*Y*q);cd_.append((min([math.hypot(p_[0]-c[0],p_[1]-c[1])-c[2] for c in pp_],default=1),*p_,q))
        _,x,y,q=max(cd_) if t<2 else cd_[0];s=(g.uniform(.72,1.2),g.uniform(.34,.68),g.uniform(.12,.30))[t]*(1.1-.25*q);sz=(s*g.uniform(1.05,1.5),s*g.uniform(.75,1.05),s*g.uniform(.5,.8))
        built=g.random()<(.42,.55,.5)[t];pp_.append((x,y,s*.45))                                    # da xay vuong vuc xen da vo
        K.b((x,y,surf(x,y)+sz[2]*(.03,.06,-.02)[t]),sz,rot=Reul(g,(.5,.6,.9)[t]),chips=(3 if built else 7,2 if built else 6,3)[t],cd=(.16 if built else .55)*s,band=DRESS if built and t<2 else BRK,lo=t>0,res=(.2,.2,.5)[t],r=(.05,.035,.05*s+.01)[t],amp=(.022,.013,.012)[t]*(1 if built else 1.6),cav=.24)
    K.finish(out)
def SM_Rubble(out): rubble('SM_Rubble',out,97)
def SM_RubbleB(out): rubble('SM_RubbleB',out,98,big=9,mid=78,small=150)
def SM_RubbleMound(out):
    """go do nat 15 x 12 x 4 m, da xay va da vo nhieu co, tam o chan tuong"""
    rubble('SM_RubbleMound',out,99,X=7.2,Y=5.6,Z=3.9,big=52,mid=270,small=330,lob=.10)
def SM_Boulder(out):
    K=Kit('SM_Boulder',Look(.35,.9,seed=5,up=.45),103);g=K.g;K.b((0,0,.26),(1.25,.95,.80),rot=Rz(12)@Rx(9)@Ry(-6),chips=5,cd=.30,res=.085,r=.05,amp=.022,band=DRESS);K.b((.72,.38,.06),(.5,.42,.36),rot=Reul(g,.4),chips=5,cd=.2,res=.1,band=BRK);K.b((-.6,-.52,.05),(.38,.42,.3),rot=Reul(g,.4),chips=5,cd=.18,res=.1,band=BRK);K.finish(out)
def SM_Steps(out):
    K=Kit('SM_Steps',Look(.5,.9,seed=83,up=.32),83);g=K.g
    for i in range(6):
        cuts=np.r_[0,np.array([1.3,2.7] if i%2 else [.8,2.0,3.2])+g.uniform(-.2,.2,2 if i%2 else 3),4]
        for a,b in zip(cuts,cuts[1:]): K.bx(a+.006,b-.006,i*.5+(g.uniform(0,.05) if i else 0),3 if i==5 else (i+1)*.5+.3,(i*.25-.03) if i else -.06,(i+1)*.25-g.uniform(0,.012),res=.13,r=.045,chips=2,cd=.12,amp=.009)
    S=Sdf((-.1,.3,-.1),(4.1,3.1,1.55),.03);[S.add(.04,3.96,(i+1)*.5+.1,2.96,-.05,(i+1)*.25-.06) for i in range(5)];wallmesh(K.ms,K.look,S,3500,seed=1);K.finish(out)
def SM_Rock(out):
    K=Kit('SM_Rock',Look(.8,1.0,seed=101,up=.62),101);g=K.g
    for c,R in (((0,0,.42),(3.9,3.1,2.4)),((-1.5,.6,.15),(2.6,2.7,2.2)),((1.6,-.5,.12),(2.4,2.5,2.1)),((.5,1.3,-.05),(2.9,1.8,1.7)),((-.7,-1.3,-.05),(2.7,1.8,1.6)),((2.2,.8,-.15),(1.6,1.4,1.3)),((-2.3,-.6,-.15),(1.4,1.6,1.4))):
        K.b(c,R,rot=Rz(g.uniform(0,360))@Rx(g.uniform(-14,14))@Ry(g.uniform(-14,14)),chips=13,cd=.62*min(R),res=.14,r=.22,amp=.05,lam=1.0,mat=ROCK,cav=.05)
    for i in range(10): a=g.uniform(0,6.28);s=g.uniform(.25,.6);K.b((math.cos(a)*2.7,math.sin(a)*2.1,.05),(s*1.3,s,s*.7),rot=Reul(g,.4),chips=6,cd=.4*s,res=.15,mat=ROCK,amp=.02)
    K.finish(out)
def SM_MossMound(out):
    """go da 17 x 10 x 3 m: bac da nut o suon, mat tren thoai phu reu"""
    lk=Look(1.0,1.4,seed=121,up=1.15,fk=.3);K=Kit('SM_MossMound',lk,121);g=K.g;X,Y,Z=8.4,5.2,3.7;h=.09;S=Sdf((-9.6,-6.4,-1.35),(9.6,6.4,4.9),h);P=np.stack(np.broadcast_arrays(S.X,S.Y,S.Z),-1).reshape(-1,3).astype(np.float32);x,y,z=P.T
    c2=np.stack([x,y,x*0],1);q=np.hypot(x/X,y/Y)*(1+.10*noise(c2,5.0,4));H=Z*(1-np.clip(q,0,1.6)**1.45)*(1+.14*noise(c2,6.0,6));H=np.where(q>1,(1-q)*6.5,H)+.14*noise(c2,2.2,8)
    ck=smooth(-.1,.75,.55*noise(c2,4.2,12)+2.6*(q-.70));w=.85+.12*noise(c2,3.0,14);t=H/w;fr=t-np.floor(t);Ht=w*(np.floor(t)+smooth(.36,.62,fr)+.16*(fr-.5));H=H*(1-ck)+Ht*ck                    # bac da
    a=noise(P,1.5,15);b=noise(P*np.array([1,1,1.7],np.float32),.7,16);f=z-H-ck*(.24*(1-np.abs(a)*1.3)+.07*b);D=np.clip(f*.7,-1,1).reshape(S.d.shape);D=np.maximum(D,-(S.Z+1.25));lb,nn=nd.label(D<0);cn=np.bincount(lb.ravel());cn[0]=0;D[(lb!=cn.argmax())&(D<0)]=h*.5
    S.D=D.astype(np.float32);K.ms.S.append((S,None));v,t,_,_=measure.marching_cubes(np.pad(S.D,1,constant_values=1),0,spacing=(h,)*3,gradient_direction='ascent');v=v+S.lo-h
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    t=t[(v[t][...,2]>-1.2).any(1)];u,t=np.unique(t,return_inverse=True);v=v[u];t=t.reshape(-1,3);v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=34000,agg=4)
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc_;_,lb=cc_(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(v),)*2),False);t=t[lb[t[:,0]]==np.bincount(lb).argmax()];u,t=np.unique(t,return_inverse=True);v=v[u];t=t.reshape(-1,3)
    N,F=vnorm(v,t);k=np.abs(F).argmax(1)[:,None];p=v[t];uv=np.stack([np.where(k==0,p[...,1],p[...,0])/3,np.where(k==2,p[...,1],p[...,2])/3],-1);occ=nd.gaussian_filter((S.D<0).astype(np.float32),.18/h);cv=np.clip((nd.map_coordinates(occ,[((v+N*.12)[:,i]-S.lo[i])/h for i in range(3)],order=1,mode='nearest')-.22)*2.4,0,1);K.ms.add(v,t,uv,ROCK,lk(v,N,cv))
    top=lambda a,b:(lambda q:float(np.percentile(q[q>-.5],30)) if (q>-.5).any() else -.4)(v[np.hypot(v[:,0]-a,v[:,1]-b)<.3][:,2])
    for i in range(34):
        s=g.uniform(.9,1.9) if i<11 else g.uniform(.3,.75);a=g.uniform(0,6.283);r=g.uniform(.45,.94) if i<11 else g.uniform(.5,.96);x0,y0=math.cos(a)*X*r,math.sin(a)*Y*r;K.b((x0,y0,top(x0,y0)-s*(.2 if i<11 else .42)),(s*1.35,s,s*.8),rot=Reul(g,.35),chips=11,cd=.55*s,res=.16,r=.12*s,amp=.035,lam=.8,mat=ROCK,cav=.05,dec=.6)
    K.finish(out)
ALL=[SM_WallB,SM_WallC,SM_MossMound,SM_TowerIntact,SM_TowerBroken,SM_Gate,SM_WallCorner,SM_Wall,SM_WallBroken,SM_WallBase,SM_Steps,SM_Rubble,SM_RubbleB,SM_RubbleMound,SM_Rock,SM_Boulder]
def run(a): globals()[a[0]](a[1])
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1];os.makedirs(out,exist_ok=True);nm=sys.argv[2:] or [f.__name__ for f in ALL]
    with Pool(min(4,len(nm))) as p: p.map(run,[(n,out) for n in nm],chunksize=1)
