"""A17 texture: T_Masonry, T_CastleTrim (2K); da goc va reu dung T_Rock, T_Moss cua track Dao. Chay bang python co numpy, opencv, scipy.
   o lap = 4 x 4 m, 512 px/m. Truc y cua mang = huong LEN (hang 0 la v=0), luc luu moi lat doc.
   Xuat them models/moi-truong/nguon/Castle/masonry_layout.npz (nhan vien da, chieu cao) cho hinh hoc dung chung."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np, cv2, os, sys
from numpy.fft import rfft2, irfft2
R=DVK;SRC=os.path.join(R,'models/moi-truong/nguon/Castle/download')
OUT=os.path.join(R,'models/moi-truong/textures/Castle');os.makedirs(OUT,exist_ok=True)
SS=2;OUTN=2048;N=OUTN*SS;L=4.0;PX=N/L;rg=np.random.default_rng(1717)
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def blur(a,m):
    s=m*PX;a=a.astype(np.float32)
    if s>12:
        k=4 if s<40 else 8;b=cv2.resize(a,(N//k,N//k),interpolation=cv2.INTER_AREA);q=s/k;p=int(3*q)+2;return cv2.resize(cv2.copyMakeBorder(cv2.GaussianBlur(cv2.copyMakeBorder(b,p,p,p,p,cv2.BORDER_WRAP),(0,0),q)[p:-p,p:-p],1,1,1,1,cv2.BORDER_WRAP),None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)[k:-k,k:-k]
    return cv2.GaussianBlur(cv2.copyMakeBorder(a.astype(np.float32),*[int(3*s)+1]*4,cv2.BORDER_WRAP),(0,0),s)[int(3*s)+1:-int(3*s)-1,int(3*s)+1:-int(3*s)-1]
def fft_noise(lo,hi,seed,slope=1.0,ax=1.0,ay=1.0,n=N):
    """nhieu lap duoc, buoc song tu lo den hi (m), do lech chuan 1"""
    r=np.random.default_rng(seed);w=rfft2(r.standard_normal((n,n)).astype(np.float32));fy=np.fft.fftfreq(n)[:,None]*n/L*ay;fx=np.fft.rfftfreq(n)[None]*n/L*ax
    f=np.sqrt(fx*fx+fy*fy);m=np.where((f>=1/hi)&(f<=1/lo),1/np.maximum(f,1e-6)**slope,0);o=irfft2(w*m,s=(n,n));return ((o-o.mean())/o.std()).astype(np.float32)
def load(n,dim):
    """nguon anh -> (ty le sang, sac do, chieu cao chi tiet chuan hoa) o dung mat do that"""
    d=os.path.join(SRC,n);c=cv2.imread(os.path.join(d,n+'_diff.jpg')).astype(np.float32)[...,::-1]/255;h=cv2.imread(os.path.join(d,n+'_disp.png'),-1).astype(np.float32)
    if h.ndim==3:h=h[...,0]
    k=int(dim*PX);it=cv2.INTER_AREA if k<c.shape[0] else cv2.INTER_CUBIC;c=cv2.resize(c,(k,k),interpolation=it);h=cv2.resize(h,(k,k),interpolation=it)
    lum=c@np.array([.3,.59,.11],np.float32)
    def bl(a,m):
        g=cv2.resize(a,(k//8,k//8),interpolation=cv2.INTER_AREA);s=m*PX/8;p=int(2.5*s);return cv2.resize(cv2.GaussianBlur(cv2.copyMakeBorder(g,p,p,p,p,cv2.BORDER_WRAP),(0,0),s)[p:-p,p:-p],(k,k),interpolation=cv2.INTER_LINEAR)
    ratio=lum/np.maximum(bl(lum,.22),.02);chroma=c/np.maximum(lum[...,None],.02);chroma=chroma/chroma.mean((0,1));hd=h-bl(h,.16);hd/=hd.std()
    return np.clip(ratio,.35,1.9),np.clip(chroma,.8,1.25),np.clip(hd,-3,3)
S={n:load(n,d) for n,d in (('rock_boulder_dry',1.8),('rock_face_03',2.7),('rock_08',1.5),('seaside_rock',2.0),('worn_rock_natural_01',2.0))}
def patch(name,H,W,r):
    a=[x for x in S[name]];n=a[0].shape[0];iy=(r.integers(n)+np.arange(H))%n;ix=(r.integers(n)+np.arange(W))%n;f=r.integers(8);o=[]
    if f&1:iy=iy[::-1]
    if f&2:ix=ix[::-1]
    for x in a:
        if f&4:x=np.swapaxes(x,0,1)
        o.append(x[np.ix_(iy,ix)])
    return o
def sdbox(x,y,x0,x1,y0,y1,r):
    qx=np.abs(x-(x0+x1)/2)-(x1-x0)/2+r;qy=np.abs(y-(y0+y1)/2)-(y1-y0)/2+r
    return -(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)      # duong o trong
PAL=np.array([[134,127,113],[124,119,109],[129,119,102],[116,112,104],[138,129,112],[121,113,98],[112,109,104],[143,136,122]],np.float32)/255
PAL=PAL*1.05;PAL=PAL*.8+PAL.mean(1,keepdims=True)*.2
# ---------------------------------------------------------------- xep da
def layout():
    hs=[]
    while sum(hs)<4.0-.18: hs.append(rg.choice([.21,.25,.28,.31,.35,.40],p=[.12,.2,.24,.22,.14,.08])*rg.uniform(.94,1.06))
    hs=np.array(hs)*4/sum(hs);y=0;cells=[];prev=np.array([])
    for i,h in enumerate(hs):
        for _ in range(60):
            ws=[]
            while sum(ws)<4-.2: ws.append(h*rg.choice([.85,1.1,1.4,1.8,2.3],p=[.14,.25,.28,.22,.11])*rg.uniform(.85,1.15))
            ws=np.array(ws)*4/sum(ws);x=np.cumsum(np.r_[rg.uniform(0,.5),ws]);j=x[:-1]%4
            if len(prev)==0 or min(min(abs(a-prev).min(),4-abs(a-prev).max()) for a in j)>.055: break
        for a,b in zip(x,x[1:]):
            if h>.3 and rg.random()<.17:                                              # chen hai vien mong
                m=y+h*rg.uniform(.42,.58);cells+= [(a,b,y,m),(a,b,m,y+h)]
            elif h>.27 and b-a>.42 and rg.random()<.12:
                m=a+(b-a)*rg.uniform(.3,.7);k=y+h*rg.uniform(.4,.6);cells+=[(a,m,y,y+h),(m,b,y,k),(m,b,k,y+h)]
            else: cells.append((a,b,y,y+h))
        prev=j;y+=h
    return np.array(cells),hs
def masonry():
    cells,hs=layout();print('hang',len(hs),'vien',len(cells))
    yy=(np.arange(N)+.5)/PX;H=np.zeros((N,N),np.float32);D=np.full((N,N),-1,np.float32);LAB=np.full((N,N),-1,np.int16);C=np.zeros((N,N,3),np.float32);DT=np.zeros((N,N),np.float32)
    e1=fft_noise(.02,.12,1,1.8);e2=fft_noise(.05,.4,2);wx=fft_noise(.25,1.5,3)*.006;wy=fft_noise(.25,1.5,4)*.007
    names=['rock_boulder_dry','rock_face_03','rock_08','seaside_rock','worn_rock_natural_01'];tone=fft_noise(.6,3,5)
    for i,(x0,x1,y0,y1) in enumerate(cells):
        p=.04;ix=np.arange(int((x0-p)*PX),int((x1+p)*PX));iy=np.arange(int((y0-p)*PX),int((y1+p)*PX));I=np.ix_(iy%N,ix%N);X=((ix+.5)/PX)[None]+wx[I];Y=((iy+.5)/PX)[:,None]+wy[I]
        cx,cy=(x0+x1)/2,(y0+y1)/2;t=rg.normal(0,.012);Xr=X+(Y-cy)*t;Yr=Y-(X-cx)*t*.6
        g=rg.uniform(.004,.011,4);d=sdbox(Xr,Yr,x0+g[0],x1-g[1],y0+g[2],y1-g[3],rg.uniform(.018,.05))
        rough=rg.uniform(.6,1.5);d=d-(np.maximum(e1[I],0)*.0030+np.maximum(e2[I],0)*.0055)*rough
        for _ in range(rg.poisson(.7)):                                               # goc me
            qx,qy=rg.choice([x0,x1]),rg.choice([y0,y1]);d=np.minimum(d,np.hypot(X-qx,Y-qy)-rg.uniform(.03,.085)+e1[I]*.006)
        nm=rg.choice(names,p=[.27,.25,.2,.15,.13]);rat,chr_,hd=patch(nm,len(iy),len(ix),rg);rat=rat/rat.mean();chr_=chr_/chr_.mean((0,1))
        bev=rg.uniform(.016,.034);u=np.clip(d/bev,0,1);prof=np.sqrt(np.maximum(1-(1-u)**2,0))
        top=rg.uniform(.017,.034);tilt=(X-cx)*rg.normal(0,.022)+(Y-cy)*rg.normal(0,.03)
        h=prof*(top+tilt+.004*np.clip(1-((X-cx)/(x1-x0)*2)**2,0,1))+hd*.0021*rough*(.35+.65*u)
        m=d>D[I]
        base=(PAL[rg.integers(len(PAL))]*.6+PAL.mean(0)*.4)*rg.normal(1,.05)*(1+.045*tone[I][...,None]);col=base*(rat[...,None]**1.05)*(1+(chr_-1)*.3)
        s=smooth(-.001,.003,d);sub=H[I];H[I]=np.where(m,np.where(d>0,h,sub),sub);sub=LAB[I];LAB[I]=np.where(m,i,sub);c=C[I];C[I]=np.where(m[...,None],col,c);D[I]=np.maximum(D[I],d)
    st=smooth(-.0005,.004,D)
    # vua: cat soi, moi mon sau khac nhau
    wear=fft_noise(.15,1.2,8);grit=fft_noise(.004,.02,9);md=.004+.006*smooth(-.8,1.4,wear);mh=md*1.0+grit*.0009+fft_noise(.02,.08,10)*.0012;lack=smooth(.75,1.5,wear*-1+fft_noise(.04,.2,11)*.5);mh=mh-lack*.022
    mc=np.array([126,118,102],np.float32)/255*(1+grit[...,None]*.07+fft_noise(.03,.3,12)[...,None]*.06)*(1-.62*lack[...,None])
    H=np.where(st>0,H*st+mh*(1-st),mh);col=C*st[...,None]+mc*(1-st[...,None])
    # vua tray len mat da
    sm=smooth(1.0,1.9,fft_noise(.05,.5,13)+(1-smooth(0,.035,D))*.9)*(1-lack)*.55;col=col*(1-sm[...,None])+mc*sm[...,None];H=H+sm*.0015
    return cells,H,D,LAB,col,st,lack
def finish(name,H,col,rough0,lich=1.0,seed=50,aok=1.0,wrap=True):
    ao=np.ones_like(H)
    for s,k in ((.008,16),(.022,13),(.06,8)): ao*=1-np.clip((blur(H,s)-H)*k*aok,0,.62)
    ao=np.clip(ao,.06,1);cur=blur(H,.006)-H
    dirt=smooth(-.2,1.8,fft_noise(.1,1.4,seed))*.5+.5;col=col*(1-(1-ao[...,None])*np.array([.5,.54,.6])*dirt[...,None])       # ban trong hoc, am hon
    col=col*(1-np.clip(cur*60,-.10,.16)[...,None])
    if lich:
        a=fft_noise(.006,.12,seed+1,.75);b=fft_noise(.25,1.6,seed+2);top=smooth(.45,.8,ao);l1=smooth(.9,2.6,a*.8+b*.8)*top*.55*lich;l2=smooth(1.5,3.0,a*.9+fft_noise(.3,1.3,seed+3)*.85)*top*.4*lich;l3=smooth(1.1,2.5,fft_noise(.02,.2,seed+4,.6)*.8+fft_noise(.3,2,seed+5)*.8)*top*.45*lich
        for l,c in ((l1,(158,157,142)),(l2,(141,128,84)),(l3,(78,76,68))): col=col*(1-l[...,None])+np.array(c,np.float32)/255*(.8+.2*ao[...,None])*l[...,None]
    gy,gx=np.gradient(np.pad(H,1,mode='wrap'));gx=gx[1:-1,1:-1]*PX;gy=gy[1:-1,1:-1]*PX
    n=np.stack([-gx,gy,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)                                        # DirectX: G = +dh/dy_len
    damp=smooth(-.3,1.6,fft_noise(.3,2.5,seed+6));ro=np.clip(rough0+fft_noise(.004,.05,seed+7)*.03-damp*.20-(1-ao)*.12,.38,.97)
    def dn(a): return cv2.resize(a.astype(np.float32),(OUTN,OUTN),interpolation=cv2.INTER_AREA)
    BC=dn(np.clip(col,0,1));NN=dn(n);NN/=np.linalg.norm(NN,axis=-1,keepdims=True);AO=dn(ao);RO=dn(ro)
    def sv(k,a): cv2.imwrite(os.path.join(OUT,f'{name}_{k}.png'),np.clip(a[::-1,:,::-1]*255+.5,0,255).astype(np.uint8))
    sv('BC',BC);sv('N',NN*.5+.5);sv('ORM',np.stack([AO,RO,AO*0],-1));print(name,'BC tb sRGB',(BC.mean((0,1))*255).round(),'rough',RO.min().round(2),RO.mean().round(2),RO.max().round(2),'cao',H.min().round(3),H.max().round(3),flush=True)
# ---------------------------------------------------------------- trim: 0-1.5 loi tuong | 1.5-2.75 da got | 2.75-4 mat da vo
def trim():
    yy=((np.arange(N)+.5)/PX)[:,None];xx=((np.arange(N)+.5)/PX)[None];H=np.zeros((N,N),np.float32);C=np.zeros((N,N,3),np.float32)
    # loi: da hoc trong vua
    hh=int(1.5*PX);pts=[];cand=rg.uniform((0,0),(4,1.5),(9000,2));rad=[]
    for R0,num in ((.13,60),(.085,150),(.05,420),(.03,700)):
        c=0
        for q in rg.uniform((0,0),(4,1.5),(num*14,2)):
            if c>=num: break
            if pts:
                P=np.array(pts);dx=np.abs(P[:,0]-q[0]);dx=np.minimum(dx,4-dx);dist=np.hypot(dx,P[:,1]-q[1])
                if (dist<(np.array(rad)+R0)*.86).any(): continue
            pts.append(q);rad.append(R0*rg.uniform(.85,1.1));c+=1
    wob=fft_noise(.03,.25,21)*.008;e=fft_noise(.02,.1,22);mor=fft_noise(.05,.5,23)*.009+fft_noise(.004,.03,24)*.0022;h=mor.copy();mc=np.array([143,131,109],np.float32)/255*(1+fft_noise(.004,.05,25)[...,None]*.07+fft_noise(.1,.8,26)[...,None]*.07);col=mc.copy();names=list(S)
    for (qx,qy),r0 in zip(pts,rad):
        p=r0*1.6;ix=np.arange(int((qx-p)*PX),int((qx+p)*PX));iy=np.arange(max(0,int((qy-p)*PX)),min(N,int((qy+p)*PX)));I=np.ix_(iy,ix%N);X=(ix+.5)[None]/PX-qx;Y=(iy+.5)[:,None]/PX-qy
        a=rg.uniform(0,6.28);u=X*np.cos(a)+Y*np.sin(a);v=(-X*np.sin(a)+Y*np.cos(a))*rg.uniform(1.0,1.5);k=6;ang=np.sort(rg.uniform(0,6.283,k));d=np.full(u.shape,9.0)
        for q in np.linspace(0,6.283,k,endpoint=False)+rg.uniform(-.35,.35,k): d=np.minimum(d,r0*rg.uniform(.85,1.08)-(u*np.cos(q)+v*np.sin(q)))
        d=d+wob[I]-np.maximum(e[I],0)*.004;rat,ch,hd=patch(names[rg.integers(5)],len(iy),len(ix),rg);rat=rat/rat.mean();ch=ch/ch.mean((0,1));t=np.clip(d/(r0*.42),0,1);hs=np.sqrt(1-(1-t)**2)*r0*rg.uniform(.22,.48)+hd*.0028+(u*rg.normal(0,.12)+v*rg.normal(0,.12))
        m=(d>0)&(hs>h[I]);sub=h[I];h[I]=np.where(m,hs,sub);c=col[I];b=PAL[rg.integers(len(PAL))]*rg.normal(1.02,.08);col[I]=np.where(m[...,None],b*rat[...,None]*(1+(ch-1)*.3),c)
    # da got: mat phang mon, vet duc cheo
    def sheet(nm,seed,amp):
        r=np.random.default_rng(seed);rat,ch,hd=patch(nm,N,N,r);k=int(.25*PX);w=np.ones(N,np.float32);w[-k:]=np.linspace(1,0,k)          # noi mep ngang
        f=lambda a:(a*(w[None,:,None] if a.ndim==3 else w[None])+np.roll(a,k,1)*(1-(w[None,:,None] if a.ndim==3 else w[None])));return f(rat),f(ch),f(hd)*amp
    r1,c1,h1=sheet('rock_boulder_dry',31,.0019);r2,c2,h2=sheet('worn_rock_natural_01',32,.0019);k=smooth(-.4,.6,fft_noise(.2,1,33));rat=r1*k+r2*(1-k);ch=c1*k[...,None]+c2*(1-k[...,None])
    _,_,h3b=sheet('rock_face_03',47,1.0)
    q=(xx*2+yy*2+fft_noise(.3,2,34)*.02);tool=np.sin(q*2*np.pi*11+fft_noise(.03,.3,39)*.9)*.0004*smooth(-.2,.9,fft_noise(.1,.6,35));pit=-smooth(1.9,3.2,fft_noise(.006,.05,36,.8))*.0022
    hB=h1*k+h2*(1-k)+tool+pit+fft_noise(.1,.8,37)*.0024+h3b*.0016*smooth(-.3,.8,fft_noise(.12,.8,40));cB=np.array([137,130,115],np.float32)/255*(1+.05*fft_noise(.3,2,38)[...,None])*rat[...,None]**.9*(1+(ch-1)*.25)
    r3,c3,h3=sheet('rock_face_03',41,.0052);r4,c4,h4=sheet('rock_08',42,.004);k=smooth(-.3,.4,fft_noise(.25,1.2,43));hC=h3*k+h4*(1-k)+fft_noise(.06,.5,44)*.006;cC=np.array([136,128,113],np.float32)/255*(1+.06*fft_noise(.2,1.5,45)[...,None])*(r3*k+r4*(1-k))[...,None]*(1+((c3*k[...,None]+c4*(1-k[...,None]))-1)*.18)
    a=smooth(1.49,1.51,yy);b=smooth(2.74,2.76,yy);H=h*(1-a)+hB*a*(1-b)+hC*b;C=col*(1-a[...,None])+cB*(a*(1-b))[...,None]+cC*b[...,None];return H.astype(np.float32),C
if __name__=='__main__':
    if 'trim' in sys.argv: H,C=trim();finish('T_CastleTrim',H,C,.91,lich=.6,seed=80);sys.exit()
    cells,H,D,LAB,col,st,lack=masonry();finish('T_Masonry',H,col,.90)
    sm=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
    os.makedirs(os.path.join(R,'models/moi-truong/nguon/Castle'),exist_ok=True)
    np.savez_compressed(os.path.join(R,'models/moi-truong/nguon/Castle/masonry_layout.npz'),cells=cells,height=sm(H),dist=sm(D),label=LAB[::SS*2,::SS*2])
    H,C=trim();finish('T_CastleTrim',H,C,.91,lich=.6,seed=80)
