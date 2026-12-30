"""A17: T_Ivy (4 la, alpha trong BC) va SM_Ivy.npz (day leo thua, bam mat -Y, 3 x 4 m). <venv python> a17_01b_ivy.py <thu muc npz>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np, cv2, os, sys, math
R=DVK;OUT=os.path.join(R,'models/moi-truong/textures/Castle');g=np.random.default_rng(5);N=1024;M=N//2
BC=np.zeros((N,N,3),np.float32);A=np.zeros((N,N),np.float32);HH=np.zeros((N,N),np.float32)
def leaf(k):
    S=M*2;im=np.zeros((S,S),np.float32);cx=S/2;r0=S*.44
    tips=[(-90,1.0),(-28,.74),(-152,.74),(22,.52),(158,.52)];pts=[]                      # goc (do), dai; huong len = -90 (anh)
    seq=sorted(tips,key=lambda t:(t[0]-90)%360);j=g.normal(0,.05,(5,2));base=np.array([cx,S*.70])
    for i,(a,l) in enumerate(seq):
        a=math.radians(a+j[i,0]*60);l=l*(1+j[i,1]);pts.append(base+np.array([math.cos(a),math.sin(a)])*l*r0*1.3)
        if i<4: a2=math.radians((seq[i][0]+((seq[i+1][0]-seq[i][0])%360)/2));pts.append(base+np.array([math.cos(a2),math.sin(a2)])*r0*(.50+.04*g.normal()))
        else: pts.append(base+np.array([0,r0*.10]))
    P=np.array(pts);n=len(P);Q=[]
    for i in range(n):                                          # Catmull-Rom bo tron
        a,b,c,d=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n];t=np.linspace(0,1,14,endpoint=False)[:,None];Q.append(.5*((2*b)+(c-a)*t*.7+(2*a-5*b+4*c-d)*t**2*.7+(3*b-a-3*c+d)*t**3*.7+0*(b-a))*1.0 if False else b*(1-t)+c*t)
    cv2.fillPoly(im,[np.concatenate(Q).astype(np.int32)],1.0);im=cv2.GaussianBlur(im,(0,0),S*.018);im=(im>.5).astype(np.float32);v=np.zeros((S,S),np.float32)
    for a,l in tips: a=math.radians(a);e=base+np.array([math.cos(a),math.sin(a)])*l*r0*1.15;cv2.line(v,tuple(int(q) for q in base),tuple(int(q) for q in e),1.0,7)
    for a,l in tips:
        a=math.radians(a)
        for f in (.35,.55,.75):
            p=base+np.array([math.cos(a),math.sin(a)])*l*r0*1.15*f
            for s in (-.7,.7): q=p+np.array([math.cos(a+s),math.sin(a+s)])*r0*.22;cv2.line(v,tuple(int(z) for z in p),tuple(int(z) for z in q),.6,3)
    v=cv2.GaussianBlur(v,(0,0),2.2);nz=cv2.GaussianBlur(g.standard_normal((S,S)).astype(np.float32),(0,0),14);nz/=nz.std();ed=cv2.GaussianBlur(im,(0,0),20)
    c=np.array([[52,66,26],[62,72,28],[74,70,30],[44,58,27]][k],np.float32)/255;col=c*(1+.10*nz[...,None])*(1.0+.55*v[...,None])*(.72+.35*ed[...,None]);h=ed*.6-v*.35+nz*.03
    return [cv2.resize(x,(M,M),interpolation=cv2.INTER_AREA) for x in (col.astype(np.float32),im,h.astype(np.float32))]
for k in range(4): c,a,h=leaf(k);y,x=(k//2)*M,(k%2)*M;BC[y:y+M,x:x+M]=c;A[y:y+M,x:x+M]=a;HH[y:y+M,x:x+M]=h
BC[-18:,:18]=np.array([58,47,34],np.float32)/255;A[-18:,:18]=1                       # o vo than
cv2.imwrite(os.path.join(OUT,'T_Ivy_BC.png'),np.dstack([np.clip(BC[...,::-1]*255,0,255),A*255]).astype(np.uint8));gy,gx=np.gradient(cv2.GaussianBlur(HH,(0,0),1.5)*22);n=np.dstack([-gx,-gy,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=-1,keepdims=True);cv2.imwrite(os.path.join(OUT,'T_Ivy_N.png'),((n*.5+.5)*255).astype(np.uint8)[...,::-1])
o=np.zeros((N,N,3),np.uint8);o[...,2]=235;o[...,1]=np.clip(150+HH*30,0,255);cv2.imwrite(os.path.join(OUT,'T_Ivy_ORM.png'),o)
# ---- luoi
V=[];T=[];UV=[];C=[]
def add(v,t,uv,c): T.extend([[i+len(V) for i in q] for q in t]);UV.extend(uv);C.extend(c);V.extend(v)
def lf(p,s,ang,tilt,dep):
    k=int(g.integers(4));u0,v0=(k%2)*.5,(1-k//2)*.5;up=np.array([math.sin(ang),0,math.cos(ang)]);rt=np.array([math.cos(ang),0,-math.sin(ang)]);out=np.array([0,-1,0]);up2=up*math.cos(tilt)+out*math.sin(tilt)*-1*-1;nn=np.cross(rt,up2)
    b=np.asarray(p)-up2*s*.15;a=[b-rt*s*.5+out*.0+out*s*.10,b+out*0,b+rt*s*.5+out*s*.10,b-rt*s*.5+up2*s+out*s*.10,b+up2*s,b+rt*s*.5+up2*s+out*s*.10];q=[(.02,.02),(.25,.02),(.48,.02),(.02,.48),(.25,.48),(.48,.48)];q=[(u0+x,v0+y) for x,y in q];t=[(0,1,4),(0,4,3),(1,2,5),(1,5,4)]
    t=[(i,k2,j) for i,j,k2 in t] if np.cross(a[1]-a[0],a[4]-a[0])[1]>0 else t;b_=float(np.clip(.5+dep+g.normal(0,.16),0,1));add(a,t,[[q[i] for i in f] for f in t],[(0,.2,b_,.3)]*6)
def grow(x,z,a,L,w,lv=0):
    p=np.array([x,-.035,z]);n=int(L/.11);prev=None
    for i in range(n):
        a+=g.normal(0,.20);a=np.clip(a,-1.15,1.15);p=p+np.array([math.sin(a)*.11,0,math.cos(a)*.11]);p[1]=-.035-.02*math.sin(i*.9+x*7);r=w*(1-.75*i/n)
        if p[2]>4.05 or abs(p[0])>1.5: break
        ring=[p+np.array([math.cos(q)*r,math.sin(q)*r,0]) for q in (0,2.09,4.19)]
        if prev is not None: add(prev+ring,[(j,(j+1)%3,3+(j+1)%3) for j in range(3)]+[(j,3+(j+1)%3,3+j) for j in range(3)],[[(.005,.005)]*3]*6,[(0,.6,.1,.3)]*6)
        prev=ring;dens=5.2 if lv else 3.8
        for _ in range(g.poisson(dens*(1.25-.5*p[2]/4))): lf(p+np.array([g.normal(0,.07),-g.uniform(.0,.07),g.normal(0,.05)]),g.uniform(.08,.17),g.uniform(-2.6,2.6)*.8+math.pi,g.uniform(.15,.8),-.1*p[2]/4)
        if lv<2 and g.random()<.19: grow(p[0],p[2],a+g.choice([-1,1])*g.uniform(.5,1.0),L*(1-i/n)*g.uniform(.35,.8),r*.7,lv+1)
for x,L in ((-.55,3.9),(-.1,4.2),(.35,3.1),(.75,2.2),(-.95,2.3)): grow(x,-.1,g.uniform(-.2,.2),L,.022)
T=np.array(T);C=np.array(C,np.float32);uv=np.array(UV,np.float32);bad=uv.max((1,2))<.02;A_=np.arange(1)
np.savez(os.path.join(sys.argv[1],'SM_Ivy.npz'),V=np.array(V,np.float32),T=T,UV=uv,M=np.full(len(T),3,np.int8),C=C);print('SM_Ivy',len(T))
