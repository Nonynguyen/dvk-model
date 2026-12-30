"""A13 bim tet ba lon quanh dau. a13_build.py goi make(...) -> danh sach khoi luoi (hang x cot) cho tung LOD.
So do tu concept (chieu cao dau cam->dinh toc = 0,25 m): be rong hai hang mat 33-39 mm, mat cung hang cach nhau 22-30 mm, bat dau duoi mai ngay duoi vanh, di tren dinh tai, vao suon tren cua bui."""
import math,random,numpy as np
from mathutils import Vector
WAY=[(-.419,1.918,-.005),(-.407,1.917,-.003),(-.391,1.914,.000),(-.368,1.907,.003),(-.345,1.8985,.003),(-.320,1.8898,.003),(-.295,1.8838,.003),(-.272,1.8785,.003),(-.252,1.874,.003),(-.238,1.864,.001),(-.229,1.855,-.001),(-.222,1.847,-.004)]   # y, z, do nho so voi mat toc
WIDTH,LAM,TH=.041,.084,.0064        # be rong toan bim; chu ky (3 mat moi hang = 28 mm); nua day mot lon
DENSE=[(.034,.104),(.114,.190),(.06,.13),(.114,.190),(.034,.104),(.12,.19)]
def bspline(P,n):
    P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for t in np.linspace(0,len(P)-3-1e-9,n):
        i=int(t);u=t-i;b=np.array([(1-u)**3,3*u**3-6*u*u+4,-3*u**3+3*u*u+3*u+1,u**3])/6;o.append(b@P[i:i+4])
    return np.array(o)
def prof(t):return np.interp(t,[0,.10,.28,.75,1],[.55,.78,1,.96,.66])
def frame(surf,nproxy,side):
    pts=[]
    for y,z,off in WAY:
        xs=[]
        for dy in(-.008,0,.008):
            for dz in(-.010,-.005,0,.005,.010):
                for sg in(1,-1):
                    h=surf.ray_cast(Vector((sg*.3,y+dy,z+dz)),Vector((-sg,0,0)))
                    if h[0] and h[0].x*sg>.01:xs.append(h[0].x*sg)
        p=np.array([np.percentile(xs,60) if xs else .03,y,z]);n=nproxy(p);pts.append(p+n*off)
    c=bspline(pts,400);L=np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1).cumsum()]
    n=np.array([nproxy(p) for p in c]);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n-=t*(n*t).sum(1)[:,None];n/=np.linalg.norm(n,axis=1)[:,None]
    a=np.cross(n,t);m=np.array([side,1,1]);return c*m,n*m,a*m,L
def strands(fr,step):
    c,n,a,L=fr;q=np.arange(0,L[-1],.0005);I=lambda X:np.stack([np.interp(q,L,X[:,i]) for i in range(3)],1)
    c,n,a=I(c),I(n),I(a);pr=prof(q/L[-1]);ph=np.cumsum(2*math.pi/(LAM*(.35+.65*pr)))*.0005;out=[]
    A=WIDTH*.285;W=WIDTH*.265
    for k in range(3):
        f=ph+k*2*math.pi/3
        x=A*pr*(np.sin(f)+.06*np.sin(3*f));z=.0050*pr*np.sin(2*f+.25)
        p=c+a*x[:,None]+n*z[:,None];top=.5+.5*np.sin(2*f+.25)
        out.append(dict(p=p,n=n,w=W*pr*(.80+.27*top),h=TH*pr*(.86+.22*top),q=q/L[-1],f=f))
    return out
def tube(st,win,step,ns,flip,cid):
    p=st['p'];s=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()];m=max(4,int(round(s[-1]/step)))+1;t=np.linspace(0,s[-1],m);J=lambda X:np.interp(t,s,X)
    P=np.stack([J(p[:,i]) for i in range(3)],1);N=np.stack([J(st['n'][:,i]) for i in range(3)],1);d=np.gradient(p,s,axis=0);T=np.stack([J(d[:,i]) for i in range(3)],1);T/=np.linalg.norm(T,axis=1)[:,None]
    N-=T*(N*T).sum(1)[:,None];N/=np.linalg.norm(N,axis=1)[:,None];S=np.cross(T,N);w,h=J(st['w']),J(st['h']);e=np.clip(np.minimum(t,s[-1]-t)/.010,.35,1);w=w*e;h=h*e
    G=np.zeros((m,ns+1,3));Q=G.copy();U=np.zeros((m,ns+1,2));u0,u1=win
    for j in range(ns+1):
        th=2*math.pi*j/ns-math.pi/2+(math.pi/ns if ns==5 else 0);co,si=math.cos(th),math.sin(th)
        G[:,j]=P+S*(w*co)[:,None]+N*(h*si)[:,None];g=S*(co/w)[:,None]+N*(si/h)[:,None];Q[:,j]=g/np.linalg.norm(g,axis=1)[:,None]
        k=j/ns;k=1-abs(2*k-1);U[:,j,0]=u0+(u1-u0)*(k if not flip else 1-k);U[:,j,1]=.972-(t/.250)*.56      # guong hai nua: khong lo duong noi
    return dict(P=G,N=Q,UV=U,L=float(s[-1]),W=float(2*math.pi*np.sqrt((w.max()**2+h.max()**2)/2)),s=t/s[-1],cid=cid,kind='bim')
def fuzz(fr,sts,nm,rnd,nproxy):
    out=[];M=len(sts[0]['p'])
    for i in range(nm):
        st=sts[i%3];a=int(rnd.uniform(.12,.80)*M);ln=rnd.uniform(.022,.042);b=min(M-1,a+int(ln/.0005));idx=np.linspace(a,b,5).astype(int);p=st['p'][idx].copy();n=st['n'][idx];d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];sd=np.cross(d,n)
        u=np.linspace(0,1,5);p=p+n*(st['h'][idx]*.96+.0045*rnd.uniform(.4,1)*u**1.5)[:,None]+sd*(rnd.uniform(-.6,.6)*st['w'][idx]+rnd.uniform(-.006,.006)*u**2)[:,None]
        w=rnd.uniform(.0018,.0032);x0=rnd.uniform(.803,.93);isl=(x0,.050,x0+.05,.330) if i%2 else (.722,.40,.794,.985)
        G=np.stack([p-sd*w,p+sd*w],1);U=np.zeros((5,2,2));U[:,0,0],U[:,1,0]=isl[0],isl[2];U[:,:,1]=(isl[3]+(isl[1]-isl[3])*u)[:,None];Q=np.stack([n-sd*.3,n+sd*.3],1);Q/=np.linalg.norm(Q,axis=2,keepdims=True)
        out.append(dict(P=G,N=Q,UV=U,L=float(ln),W=float(2*w),s=u,cid=rnd.random(),kind='xu'))
    return out
O=np.array([0,-.31,1.86])
COVER=[(.003,-.400,1.940),(.034,-.414,1.929),(.062,-.411,1.911),(.081,-.395,1.891),(.092,-.372,1.877),(.098,-.348,1.872),(.100,-.322,1.873),(.097,-.294,1.866),(.085,-.264,1.852),(.066,-.246,1.842)]   # mai phu len dau bim: tu duong ngoi xuong thai duong
def cover(surf,tubes,nproxy,side,rnd):
    from mathutils.bvhtree import BVHTree
    V=[];F=[]
    for t in tubes:
        b=len(V);nr,nc=t['P'].shape[:2];V+=[Vector(v) for v in t['P'].reshape(-1,3)];F+=[(b+i*nc+j,b+i*nc+j+1,b+i*nc+nc+j+1,b+i*nc+nc+j) for i in range(nr-1) for j in range(nc-1)]
    T=BVHTree.FromPolygons(V,F)
    def lift(p):
        d=p-O;d/=np.linalg.norm(d);r=0
        q=np.cross(d,[0,0,1.]);q/=np.linalg.norm(q);z=np.cross(q,d)
        for B,g in((surf,[(0,0)]),(T,[(x*.0035,y*.0035) for x in(-2,-1,0,1,2) for y in(-2,-1,0,1,2)])):
            for x,y in g:
                e=p+q*x+z*y-O;e/=np.linalg.norm(e);h=B.ray_cast(Vector(O+e*.3),Vector(-e),.25)
                if h[0]:r=max(r,.3-h[3]+(.0008 if B is T else 0))
        return d,(r if r>.04 else np.linalg.norm(p-O))
    out=[]
    for i,(back,wd) in enumerate(((-.004,.017),(.006,.018),(.015,.018),(.024,.017),(.010,.010))):
        w=np.array(COVER)+np.array([0,back,-back*.10])*np.array([1,1,1]);k_=np.linspace(0,1,len(w));w[:,1]-=back*np.clip((k_-.35)/.3,0,1);w[:,2]+=np.clip((k_-.25)/.4,0,1)*(i-2)*-.0032;w[:,0]*=side;c=bspline(w,17);n=np.array([nproxy(p) for p in c]);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];sd=np.cross(t,n);sd/=np.linalg.norm(sd,axis=1)[:,None]
        u=np.linspace(0,1,17);hw=wd/2*np.interp(u,[0,.12,.45,.8,1],[.55,.9,1,.7,.3]);G=np.zeros((17,3,3));R_=np.zeros((17,3));Dn=np.zeros((17,3,3))
        for j,k in enumerate((-1,0,1)):
            for a in range(17):Dn[a,j],R_[a,j]=lift(c[a]+sd[a]*hw[a]*k)
        for _ in range(3):
            e=np.pad(R_,((1,1),(0,0)),mode='edge');R_=np.maximum(R_,(e[:-2]+2*R_+e[2:])/4)
        e=np.pad(R_,((1,1),(0,0)),mode='edge');R_=(e[:-2]+2*R_+e[2:])/4;R_[:,1]=np.maximum(R_[:,1],R_[:,[0,2]].mean(1)+.0008)
        off=np.interp(u,[0,.12,.8,1],[-.0008,.0012,.0010,-.0015])+.0006*i;G=O+Dn*(R_+off[:,None])[:,:,None]
        Q=np.array([[nproxy(x) for x in r] for r in G]);u0=rnd.uniform(.034,.055) if i%2 else rnd.uniform(.112,.128);u1=u0+wd*3.7;U=np.zeros((17,3,2));U[:,:,0]=[u0,(u0+u1)/2,u1];U[:,:,1]=(.975-.762*u**.9)[:,None]
        if rnd.random()<.5:U[:,:,0]=U[:,::-1,0]
        L=float(np.linalg.norm(np.diff(G[:,1],axis=0),axis=1).sum());out.append(dict(P=G,N=Q,UV=U,L=L,W=wd,s=u,cid=rnd.uniform(.05,.5),kind='phu'))
    return out
def half(q):
    i=list(range(0,17,2));return dict(q,P=q['P'][i],N=q['N'][i],UV=q['UV'][i],s=q['s'][i])
def make(surf,nproxy):
    rnd=random.Random(7);res=[[],[],[]];info={}
    for si,side in enumerate((1,-1)):
        fr=frame(surf,nproxy,side);sts=strands(fr,0);info['dai_mm']=round(float(fr[3][-1]*1000),1);cid=[rnd.uniform(.25,.75) for _ in range(3)];fz=fuzz(fr,sts,26,rnd,nproxy)
        info['mat_moi_hang']=round(float((sts[0]['f'][-1]-sts[0]['f'][0])/(2*math.pi)*3),1);info['tim_'+('l' if side>0 else 'r')]=[[round(float(v),4) for v in fr[0][i]] for i in range(0,400,21)]
        for lod,(step,ns) in enumerate(((.0066,8),(.0092,6),(.0145,6))):
            for k,st in enumerate(sts):res[lod].append(tube(st,DENSE[(si*3+k)%6],step,ns,(k+si)%2,cid[k]))
        cv=cover(surf,res[0][-3:],nproxy,side,rnd);res[0]+=cv;res[1]+=cv;res[2]+=[half(q) for q in cv]
        res[0]+=fz;res[1]+=fz[::2]
    return res,info
