"""Edge, cavity, variation and scratch masks per texture set from the user's curvature/AO bakes."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np,cv2,sys
sys.path.insert(0,DVK+'/models/nhan-vat/script')
T=DVK+'/models/nhan-vat/nguon/Armor/';M='E:/Model/Ghostblade fix new/02_GEO/Bake/Map/';S=2048
Z=np.load(T+'uvdump.npz');keys=[k.rsplit('|',1)[0] for k in Z.files if k.endswith('|p')]
src=open(DVK+'/models/nhan-vat/script/a11_cloth.py',encoding='utf8').read();exec(src[src.index('def ras'):src.index('def hem')]);exec(src[src.index('def dil'):src.index('cov=(grad')])
def rd(p):return cv2.resize(cv2.imdecode(np.fromfile(M+p,'u1'),0),(S,S),interpolation=cv2.INTER_AREA).astype('f4')/255
w8=lambda n,a:cv2.imencode('.png',(np.clip(a,0,1)*255).astype('u1'))[1].tofile(T+n+'.png')
rng=np.random.default_rng(7);G=[rng.random((64,64,64),dtype='f4') for _ in range(4)]
from scipy.ndimage import map_coordinates
def noise(P,f,g):return map_coordinates(G[g],((P*f).T%63).astype('f4'),order=1,mode='wrap')
def fbm(P,f):return sum(noise(P,f*2**i,i)*.5**i for i in range(4))/1.875
F={'ArmorUpper':('Armor/Armor upper/armor_curve.png','Armor/Armor upper/armor_ao.png'),'ArmorLower':('Armor/Armor downper/armor downper_normal_curve.png','Armor/Armor downper/armor downper_normal_ao.png'),'Cloth':('Clothes/clothes_curve.png','Clothes/clothes_ao.png'),'PK':('PK/PK_curve.png','PK/PK_ao.png')}
for s,(c,a) in F.items():
    P=np.full((S,S,3),np.nan,'f4');seen=False
    for k in keys:
        if k.split('|')[0]!=s:continue
        o=k.split('|')[1]
        if o.startswith('chain'):
            if seen and o!='chains_dress_2_low' and o!='chains_dress_4_low':continue
            seen=True
        if s=='PK':
            grp={'hand_low':'glove','vong_tay_da':'glove','vien_ngoc':'gem'};
        r=ras(k);m=~np.isnan(r[...,0]);P[m]=r[m]
        if s=='PK' and any(o.startswith(x) for x in grp):
            n=grp[[x for x in grp if o.startswith(x)][0]];d=globals().setdefault('PKM',{});d[n]=d.get(n,np.zeros((S,S),'u1'))|(cv2.dilate(m.astype('u1'),np.ones((7,7),'u1')))
    m=~np.isnan(P[...,0]);cur=rd(c);cur[cur<.03]=.5;cur=np.where(cur>.985,.62,cur);ao=rd(a);Q=P[m]
    v=np.zeros((S,S),'f4');v[m]=fbm(Q,14);f=np.zeros((S,S),'f4');f[m]=fbm(Q,90);b=np.zeros((S,S),'f4');b[m]=np.clip((fbm(Q,35)-.38)/.2,0,1)
    st=np.zeros((S,S),'f4')
    for _ in range(1400):
        x,y=rng.integers(0,S,2);L=rng.uniform(8,55);t=rng.normal(1.25,.55);cv2.line(st,(int(x),int(y)),(int(x+L*np.cos(t)),int(y+L*np.sin(t))),float(rng.uniform(.25,1)),1,cv2.LINE_AA)
    e=np.clip((cur-.535)/.13,0,1);cav=np.clip((.475-cur)/.13,0,1);bl=cv2.GaussianBlur(np.clip((.49-cur)/.1,0,1),(0,0),3)
    ex=lambda q:dil(q,m.astype('f4'),14)
    w8(s+'_edge',ex(np.clip(e*(.35+.9*b),0,1)*m));w8(s+'_dirt',ex(np.clip((cav*.9+bl*.6+np.clip((.55-ao)/.5,0,1)*.35)*(.45+.8*f),0,1)*m));w8(s+'_var',ex(np.clip((v-.3)/.4,0,1)*m));w8(s+'_fine',ex(np.clip((f-.3)/.4,0,1)*m));w8(s+'_scratch',ex(st*b*m))
    print(s,'cover %.3f'%m.mean(),'ao median %.2f'%np.median(ao[m]),'edge %.3f'%(np.clip(e*(.35+.9*b),0,1)[m].mean()))
for n,d in PKM.items():w8('PK_'+n,d.astype('f4'))
