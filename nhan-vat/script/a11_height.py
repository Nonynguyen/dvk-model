"""Rebuild local relief from the user's OpenGL normal maps and save it as 16-bit grey."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np,cv2,sys
M='E:/Model/Ghostblade fix new/02_GEO/Bake/Map/';O=DVK+'/models/nhan-vat/nguon/Armor/'
import os;os.makedirs(O,exist_ok=True)
def rd(p,f=cv2.IMREAD_COLOR):return cv2.imdecode(np.fromfile(p,'u1'),f)
def height(nrm,sig):
    n=nrm[...,::-1].astype('f4')/127.5-1;nz=np.clip(n[...,2],.25,1);p=np.clip(-n[...,0]/nz,-2,2);q=np.clip(n[...,1]/nz,-2,2) # image y is down
    H,W=p.shape;fx=np.fft.rfftfreq(W)*2*np.pi;fy=np.fft.fftfreq(H)[:,None]*2*np.pi
    P=np.fft.rfft2(p);Q=np.fft.rfft2(q);d=fx**2+fy**2;d[0,0]=1;Z=(-1j*fx*P-1j*fy*Q)/d;Z[0,0]=0
    h=np.fft.irfft2(Z,s=(H,W)).astype('f4');return h-cv2.GaussianBlur(h,(0,0),sig)
for k,f,s in(('ArmorUpper','Armor/Armor upper/armor_normal_normal.png',30),('ArmorLower','Armor/Armor downper/armor downper_normal.png',30),('Cloth','Clothes/clothes_normal.png',22)):
    h=height(rd(M+f),s);lo,hi=-6,6;print(k,h.shape,np.percentile(h,[1,50,99,99.9]).round(2))
    cv2.imencode('.png',(np.clip((h-lo)/(hi-lo),0,1)*65535).astype('u2'))[1].tofile(O+k+'_relief.png')
