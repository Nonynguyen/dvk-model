import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np,cv2
T=DVK+'/models/nhan-vat/nguon/Armor/';M='E:/Model/Ghostblade fix new/02_GEO/Bake/Map/Armor/Armor upper/'
rd=lambda p,f=cv2.IMREAD_COLOR:cv2.imdecode(np.fromfile(p,'u1'),f)
n=rd(M+'armor_normal_normal.png');h=cv2.resize(rd(T+'ArmorUpper_chain_height.png',0),(4096,4096),interpolation=cv2.INTER_CUBIC).astype('f4')/255;m=cv2.resize(rd(T+'ArmorUpper_chain.png',0),(4096,4096))>127
h=cv2.GaussianBlur(h,(0,0),1.2);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8;k=14
v=np.dstack([-gx*k,gy*k,np.ones_like(h)]);v/=np.linalg.norm(v,axis=2,keepdims=True);n[m]=(((v+1)*127.5)[...,::-1])[m].astype('u1')
cv2.imencode('.png',n)[1].tofile(T+'ArmorUpper_normal_chain.png')
c=rd(M+'armor_curve.png',0);c[m]=(255*np.clip(.35+h*.4,0,1))[m].astype('u1');cv2.imencode('.png',c)[1].tofile(T+'ArmorUpper_curve_chain.png')
a=rd(M+'armor_ao.png',0);a[m]=(255*np.clip(.45+h*.8,0,1))[m].astype('u1');cv2.imencode('.png',a)[1].tofile(T+'ArmorUpper_ao_chain.png');print('ok',m.mean())
