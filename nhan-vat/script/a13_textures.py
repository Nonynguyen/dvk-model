"""A13: bo HairTexture_* (hair new) -> T_Hair_BC/N/ORM/Mask xam bac. python a13_textures.py <2K PNG dir> <out dir>"""
import sys,numpy as np
from PIL import Image
D,OUT=sys.argv[1:3]
def load(n):
    a=np.asarray(Image.open(f'{D}/HairTexture_{n}.png')).astype(np.float32);return a/255.
al=load('alpha');H,W=al.shape
blond=load('colorBlond')[...,:3];ao=load('ambientOcclusion');N=load('normal')[...,:3];dep=load('depth');idm=load('id')
# ---- kiem huong kenh xanh, hai cach
nx,ny=N[...,0]*2-1,N[...,1]*2-1
dy,dx=np.gradient(dep);m=(al>.95)&(np.hypot(dx,dy)<.05)&(np.hypot(dx,dy)>.002)
c1=np.corrcoef(ny[m],dy[m])[0,1]
gy,gx=np.gradient(al);m2=(np.hypot(gx,gy)>.15)&(np.abs(nx)>.1)&(np.abs(ny)>.02)
c2=np.mean(np.sign(nx*ny)[m2]==np.sign(gx*gy)[m2])
print('G vs dDepth/dhang (am=DirectX): %.3f | dau nx*ny trung dau gradient bien soi (>0.5=DirectX): %.3f n=%d'%(c1,c2,m2.sum()))
FLIP=(c1>0) and (c2<.5)
assert (c1<0)==(c2>.5),'hai phep kiem trai nhau'
print('ban goc la','OpenGL -> dao G' if FLIP else 'DirectX -> giu nguyen')
if FLIP:N[...,1]=1-N[...,1]
# ---- dao: chan->ngon (v cao -> v thap)
ISL=[(.0,.206,.63,.993),(.63,.206,.722,.993),(.722,.286,.794,.993),(.794,.679,1,.993),(.794,.352,1,.666),(.80,.026,1,.340),(0,.017,.80,.189)]
rt=np.full((H,W),.5,np.float32);v=1-(np.arange(H)+.5)/H;u=(np.arange(W)+.5)/W
for u0,v0,u1,v1 in ISL:
    r=(v>=v0-.008)&(v<=v1+.004);c=(u>=u0)&(u<u1);rt[np.ix_(r,c)]=np.clip((v1-v[r])/(v1-v0),0,1)[:,None]
def blur(a,s):
    fy=np.fft.fftfreq(H)[:,None];fx=np.fft.rfftfreq(W)[None];return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(np.pi*s)**2*(fy**2+fx**2)),s=a.shape)
def fill(a,w):
    """push-pull: gian mau soi ra nen"""
    P=[(a*w[...,None],w)]
    while P[-1][1].shape[0]>1:
        x,k=P[-1];x=(x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2])/4;k=(k[::2,::2]+k[1::2,::2]+k[::2,1::2]+k[1::2,1::2])/4;P.append((x,k))
    x,k=P[-1];cur=x/np.maximum(k,1e-9)[...,None]
    for x,k in P[-2::-1]:
        up=cur.repeat(2,0).repeat(2,1);t=np.clip(k*4,0,1)[...,None];cur=np.where(k[...,None]>1e-6,x/np.maximum(k,1e-9)[...,None],0)*t+up*(1-t)
    return cur
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
L=lin(blond)@np.array([.2126,.7152,.0722]);w=np.clip((al-.55)/.35,0,1).astype(np.float64)
loc=blur(L*w,45)/np.maximum(blur(w,45),1e-4);glob=(L*w).sum()/w.sum();loc=np.maximum(loc,1e-5)**.45*glob**.55;det=np.clip(L/loc,.25,2.4)**.8   # chi tiet soi cua ban goc
root=.52+.55*np.clip(rt/.38,0,1)**.8+.16*np.clip((rt-.55)/.45,0,1)
val=det*root*(.45+.55*ao)
TGT=lin(np.array([0x9A,0x9D,0xA6])/255)
val*=1/((val*w).sum()/w.sum())*1.0
hue=np.stack([np.interp(rt,[0,.4,1],[a,1,b]) for a,b in((.93,1.02),(.95,1.01),(1.02,1.0))],-1)       # chan hoi lanh, ngon hoi am
bc=np.clip(val[...,None]*TGT*hue,0,.86)
bc=fill(bc,w)
nr=.44+.10*(idm-.35)+.06*(1-ao)
orm=fill(np.stack([ao,nr,np.zeros_like(ao)],-1).astype(np.float64),w)
nf=N.astype(np.float64)
mask=fill(np.stack([dep,idm,rt],-1).astype(np.float64),w);mask[...,2]=rt
A=al.astype(np.float64).copy()
# ---- o DAC cho lop lot da dau: lay cua so day nhat cua lon day, dat vao vung trong u .7246-.7959, v .1963-.2803
X0,X1,Y0,Y1=1484,1630,1474,1646;pw,ph=X1-X0,Y1-Y0
assert al[Y0-6:Y1+6,X0-6:X1+4].max()<.02
rows=slice(int(.03*H),int(.55*H));cov=al[rows].mean(0);k=max(range(30,400-pw),key=lambda i:cov[i:i+pw].mean());print('cua so dac cot',k,'phu',cov[k:k+pw].mean().round(3))
ri=np.linspace(.12*H,.12*H+300,ph).astype(int)
def patch(a):return a[ri][:,k:k+pw]
for arr in(bc,orm,mask,nf):
    p=patch(arr);arr[Y0-6:Y1+6,X0-6:X1+6]=np.pad(p,((6,6),(6,6),(0,0)),mode='edge')
bc[Y0-6:Y1+6,X0-6:X1+6]*=.80;A[Y0-6:Y1+6,X0-6:X1+6]=1;mask[Y0-6:Y1+6,X0-6:X1+6,2]=np.pad(np.repeat(np.linspace(0,1,ph)[:,None],pw,1),6,mode='edge')
q=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
Image.fromarray(np.dstack([q(srgb(bc)),q(A)])).save(OUT+'/T_Hair_BC.png')
Image.fromarray(q(nf)).save(OUT+'/T_Hair_N.png');Image.fromarray(q(orm)).save(OUT+'/T_Hair_ORM.png');Image.fromarray(q(mask)).save(OUT+'/T_Hair_Mask.png')
s=q(srgb(bc));o=al>.9;print('BC tb vung dac',s[o].mean(0).round(1),'chan',s[o&(rt<.12)].mean(0).round(0),'ngon',s[o&(rt>.8)].mean(0).round(0),'nen min',s[al<.02].min(),'dich 154 157 166')
