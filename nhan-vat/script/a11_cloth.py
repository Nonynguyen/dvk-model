"""Cloth masks (gold trim by 3D distance to the hem, lace, height gradient) and a chainmail tile projected on giap_xich."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np,cv2
from scipy.spatial import cKDTree
T=DVK+'/models/nhan-vat/nguon/Armor/';S=2048
Z=np.load(T+'uvdump.npz');keys=[k.rsplit('|',1)[0] for k in Z.files if k.endswith('|p')]
def ras(k,S=S):
    u=Z[k+'|u'];t=Z[k+'|t'];p=Z[k+'|p'];P=np.stack([u[:,0],1-u[:,1]],1)*S;out=np.full((S,S,3),np.nan,'f4')
    for a in t:
        q=P[a];lo=np.maximum(np.floor(q.min(0)-1),0).astype(int);hi=np.minimum(np.ceil(q.max(0)+1),S).astype(int)
        if (hi<=lo).any():continue
        x,y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if abs(d)<1e-9:continue
        b=((x-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(y-q[0,1]))/d;c=((q[1,0]-q[0,0])*(y-q[0,1])-(x-q[0,0])*(q[1,1]-q[0,1]))/d;m=(b>-.03)&(c>-.03)&(b+c<1.03)
        v=p[a];r=v[0]+b[...,None]*(v[1]-v[0])+c[...,None]*(v[2]-v[0]);out[lo[1]:hi[1],lo[0]:hi[0]][m]=r[m]
    return out
def hem(k,zmax):
    u=np.round(Z[k+'|u'],5);t=Z[k+'|t'];p=Z[k+'|p'];v=Z[k+'|v'];e={};op=k.split('|')[1] in('dress_low','khan_low')
    for a in t:
        for i in range(3):
            x,y=a[i],a[(i+1)%3];q=tuple(sorted((int(v[x]),int(v[y])))) if op else tuple(sorted((tuple(u[x]),tuple(u[y]))));e.setdefault(q,[]).append((x,y))
    fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12);pos={};R=lambda x:tuple(np.round(p[x],5))
    for f,a in enumerate(t):
        for i in range(3):pos.setdefault(frozenset((R(a[i]),R(a[(i+1)%3]))),[]).append(f)
    def seam(a,b):  # both sides face the same way: a UV seam on the surface, not a hem fold
        f=pos[frozenset((R(a),R(b)))];return len(f)==2 and fn[f[0]]@fn[f[1]]>.3
    pts=[]
    for q,l in e.items():
        if len(l)==1 and not seam(*l[0]):
            a,b=p[l[0][0]],p[l[0][1]]
            if (a[2]+b[2])/2<zmax:pts+=[a+(b-a)*f for f in np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.003)))]
    return np.array(pts)
gold=np.zeros((S,S),'f4');grad=np.zeros((S,S),'f4');up=np.zeros((S,S),'f4');near=np.zeros((S,S),'f4')
for k in keys:
    if not k.startswith('Cloth|'):continue
    P=ras(k);m=~np.isnan(P[...,0]);p=Z[k+'|p'];zt=p[:,2].max();zb=p[:,2].min();name=k.split('|')[1]
    lim,w={'armor_dress_low':(zt-.09,.0085),'dress_low':(zt-.05,.008),'khan_low':(zt-.05,.007)}[name]
    H=hem(k,lim);d=cKDTree(H).query(P[m])[0];g=np.zeros((S,S),'f4');g[m]=np.clip((w-d)/.0012+.5,0,1);g*=cv2.distanceTransform(cv2.copyMakeBorder(m.astype('u1'),1,1,1,1,cv2.BORDER_CONSTANT,value=0),cv2.DIST_L2,5)[1:-1,1:-1]<16;gold=np.maximum(gold,g);h=np.zeros((S,S),'f4');h[m]=(zt-P[m][:,2])/(zt-zb);grad=np.where(m,h,grad)
    if name=='armor_dress_low':up=np.maximum(up,m.astype('f4'));near[m]=np.clip((.055-d)/.01,0,1)
    print(name,'z %.2f..%.2f'%(zb,zt),'hem pts',len(H),'gold share %.3f'%(g[m].mean()))
def dil(a,m,it=12):
    a=a.copy();m=m.copy()
    for _ in range(it):
        b=cv2.blur(a*m,(3,3));c=cv2.blur(m.astype('f4'),(3,3));n=(m==0)&(c>0);a[n]=(b/np.maximum(c,1e-6))[n];m[n]=1
    return a
cov=(grad>0).astype('f4');w8=lambda n,a:cv2.imencode('.png',(np.clip(a,0,1)*255).astype('u1'))[1].tofile(T+n+'.png')
w8('Cloth_gold',gold);w8('Cloth_grad',dil(grad,cov));w8('Cloth_upper',cv2.dilate(up,np.ones((9,9))))
r=cv2.resize(cv2.imdecode(np.fromfile(T+'Cloth_relief.png','u1'),-1).astype('f4')/65535*12-6,(S,S),interpolation=cv2.INTER_AREA)
d=r-cv2.GaussianBlur(r,(0,0),7);lace=np.clip((d-.12)/.4,0,1);area=np.zeros((S,S),'u1')
cur=cv2.resize(cv2.imdecode(np.fromfile('E:/Model/Ghostblade fix new/02_GEO/Bake/Map/Clothes/clothes_curve.png','u1'),0),(S,S),interpolation=cv2.INTER_AREA).astype('f4')/255
den=cv2.GaussianBlur(np.abs(cur-.5),(0,0),14);area=(den>.055)&(cov>0)&(cv2.erode(cov,np.ones((25,25)))>0);area=cv2.GaussianBlur(cv2.dilate(area.astype('f4'),np.ones((15,15))),(0,0),4)
mot=np.zeros((S,S),'u1')
for q in ([(470,455),(484,540),(445,620),(365,692),(348,688),(385,560)],[(538,478),(572,550),(562,640),(490,738),(472,722),(474,560)],[(648,488),(678,560),(674,650),(600,758),(583,748),(592,570)],[(730,488),(772,560),(768,660),(742,772),(690,665),(682,560)],[(825,503),(872,570),(868,650),(866,757),(852,768),(780,650),(778,565)],[(920,483),(970,550),(977,640),(997,742),(983,748),(898,640),(888,560)]):cv2.fillPoly(mot,[np.array(q)*2],255)
lace=lace*np.maximum((mot>0).astype('f4'),near*area)*(1-gold);w8('Cloth_lace',lace)
# chainmail: 4-in-1 weave height in metres around the arm axis, then a tangent normal in UV space
k=[x for x in keys if 'giap_xich' in x][0];P=ras(k);m=~np.isnan(P[...,0]);X=P[m];c=X.mean(0);ax=np.linalg.svd(X[::50]-c,full_matrices=False)[2][0];a=(X-c)@ax
e1=np.cross(ax,[0,0,1]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);th=np.arctan2((X-c)@e2,(X-c)@e1);R=np.hypot((X-c)@e1,(X-c)@e2);n=int(round(2*np.pi*np.median(R)/.0095));L=2*np.pi*np.median(R)/n
U=th/(2*np.pi)*n;V=a/(L*.62);best=np.zeros(len(U))
for row in (0,1):
    for du in (-1,0,1):
        for dv in(-1,0,1):
            j=np.floor(V/2)*2+row+2*dv;i=np.floor(U-.5*row)+.5+.5*row+du;x=(U-i)*1.0;y=(V-j)*.62;s=1 if row else -1
            r0=np.hypot(x,y);ring=np.exp(-((r0-.42)/.095)**2)*(1+.45*s*np.sign(1)*x/.42);best=np.maximum(best,ring)
H=np.zeros((S,S),'f4');H[m]=best;w8('ArmorUpper_chain_height',dil(H,m.astype('f4'),6)/1.5);print('chain rings round',n,'ring mm %.1f'%(L*1000))
o=np.hstack([np.dstack([cur*180]*3)*(1-gold[...,None])*(1-lace[...,None]*.7)+np.array([40,170,240])*gold[...,None]+np.array([255,230,190])*lace[...,None]*.7,np.dstack([dil(grad,cov)*255]*3)]);cv2.imencode('.jpg',cv2.resize(o,(2048,1024),interpolation=cv2.INTER_AREA))[1].tofile(DVK+'/kit/reports/A11/01/mask_vai.jpg')
y,x=np.where(m);cv2.imencode('.png',cv2.resize((H[y.min():y.min()+260,x.min():x.min()+260]*170).clip(0,255).astype('u1'),None,fx=3,fy=3))[1].tofile(DVK+'/kit/reports/A11/01/van_giap_xich.png')
