"""a12_skin_03_masks.py -- <thư mục tạm> [head|body|eye ...]
Sinh mask từng lớp (PNG 8 bit, 4096) vào models/nhan-vat/nguon/Skin/. Mask đặt theo vị trí 3D của lưới và theo đường mí/môi đọc từ map curvature.
Tọa độ mặt: U = |u - trục giữa| (px 4096, đối xứng hai bên), V = hàng px. Màu và cường độ nằm ở skin_params.json, không nằm ở đây."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys,json,os,numpy as np;from PIL import Image;import scipy.ndimage as nd
from scipy.interpolate import PchipInterpolator as PC
W=sys.argv[1]+'/';what=sys.argv[2:] or['head','body'];OUT=DVK+'/models/nhan-vat/nguon/Skin/';N=4096
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(n,a):Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(OUT+n+'.png',compress_level=3);print('  mask',n,round(float(a.mean()),4),flush=True)
def noise(P,scale,seed):
    L=np.random.default_rng(seed).random((48,48,48)).astype('f4');q=(P/scale+7.3).astype('f4');f=np.floor(q);q=f+(lambda t:t*t*(3-2*t))(q-f)
    return nd.map_coordinates(L,q.reshape(-1,3).T%48,order=1,mode='grid-wrap').reshape(P.shape[:-1])
def fbm(P,s,seed,o=3):
    r=sum(noise(P,s/2**i,seed+i)*.55**i for i in range(o));return (r-r.mean())/(r.std()+1e-6)
ball=lambda P,c,r:np.exp(-((P-np.array(c,'f4'))**2/np.array(r,'f4')**2).sum(-1))
def common(s):
    D=np.load(W+f'uv_{s}.npz');m,P,n,c=(D[k] for k in('m','P','n','c'));p=P[m]
    def full(v,bg=0):a=np.full((N,N),bg,'f4');a[m]=v;return a
    rd=lambda k:np.asarray(Image.open(W+f'src/{s}_{k}.png').convert('L'),'f4')/255
    k='Head' if s=='head' else 'Body'
    # loang màu da theo nhiễu 3D nên liền mạch qua đường nối head/body
    save(f'{k}_00_vung_uv',m.astype('f4'))
    save(f'{k}_10_loang_do',full(.5+.17*(fbm(p,.05,3)*.6+fbm(p,.011,11,2)*.8),.5))
    save(f'{k}_11_loang_vang',full(.5+.17*fbm(p,.032,29),.5))
    save(f'{k}_12_hat_min',full(.5+.17*fbm(p,.0021,41,2),.5))
    ao=rd('ao');save(f'{k}_13_ao',1-ao)
    cu=rd('curve')-128/255;save(f'{k}_14_lom',np.clip(-cu*2.2,0,1));save(f'{k}_15_loi',np.clip(cu*2.2,0,1))
    return m,P,n,c,p,full,rd
def stroke(can,pts,w,a):
    """vẽ một sợi: pts (k,2) px, w bán kính, a độ đậm theo dọc sợi"""
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))];q=np.arange(0,L[-1],.6)
    if len(q)<2:return
    X=np.interp(q,L,pts[:,0]);Y=np.interp(q,L,pts[:,1]);t=q/L[-1];Wd=np.interp(t,np.linspace(0,1,len(w)),w);A=np.interp(t,np.linspace(0,1,len(a)),a)
    x0,x1=int(X.min())-4,int(X.max())+5;y0,y1=int(Y.min())-4,int(Y.max())+5
    if x0<0 or y0<0 or x1>can.shape[1] or y1>can.shape[0]:return
    buf=np.zeros((y1-y0,x1-x0),'f4')
    for x,y,r,al in zip(X,Y,Wd,A):
        i,j=int(x)-x0,int(y)-y0;ys,xs=np.mgrid[max(j-3,0):j+4,max(i-3,0):i+4];d=np.hypot(xs+x0+.5-x,ys+y0+.5-y);v=al*np.clip(r+.5-d,0,1);sl=buf[max(j-3,0):j+4,max(i-3,0):i+4];np.maximum(sl,v[:sl.shape[0],:sl.shape[1]],out=sl)
    s=can[y0:y1,x0:x1];s+=(1-s)*buf
def head():
    m,P,n,c,p,full,rd=common('head');v=np.arange(N,dtype='f4')[:,None];ax=2060+(v-1500)*.0117;u=np.arange(N,dtype='f4')[None];S=np.where(u<ax,-1,1).astype('f4');U=np.abs(u-ax);V=np.broadcast_to(v,U.shape)
    main=(V<3290)&m;X,Y,Z=p.T;aX=np.abs(X)
    # vùng màu lớn
    front=ss(-.33,-.39,Y)
    save('Head_20_tran_vang',full(ss(1.846,1.872,Z)*front));save('Head_21_giua_mat_hong',full(np.exp(-((Z-1.812)/.022)**2)*front*(1-.3*ss(.02,.0,aX))))
    save('Head_22_cam_mat',full(np.exp(-((Z-1.752)/.016)**2)*front))
    wob=1+.18*full(fbm(p,.02,77,2))
    save('Head_30_ma',full(np.exp(-(((aX-.056)/.021)**2+((Z-1.803)/.0155)**2))*ss(-.34,-.385,Y))*wob)
    save('Head_31_choi_mui',full(np.exp(-((X/.0125)**2+((Z-1.7965)/.0095)**2+((Y+.449)/.013)**2)))+.55*full(np.exp(-(((aX-.0165)/.007)**2+((Z-1.793)/.008)**2))*ss(-.41,-.43,Y)))
    save('Head_32_cam_hong',full(np.exp(-((X/.017)**2+((Z-1.737)/.009)**2))*front))
    ear=full(ss(.079,.09,aX)*(Y>-.375));earisl=(V>3400)&((u<800)|(u>3280))&m
    save('Head_33_tai',np.maximum(ear*full(ss(1.80,1.87,Z)),earisl*full(.45+.55*ss(1.80,1.862,Z))))
    hc=nd.gaussian_filter(full(c[m][:,2]),14)
    scalp=ss(.5,.92,hc)*np.maximum(full(ss(1.868,1.892,Z)),full(ss(-.365,-.325,Y)*ss(1.80,1.83,Z))*(~earisl))
    save('Head_34_chan_toc',nd.gaussian_filter(scalp,10))
    save('Head_35_bong_nhan_chu_T',full(np.maximum(np.exp(-((X/.026)**2+((Z-1.866)/.02)**2)),np.exp(-((X/.0085)**2+((Z-1.815)/.03)**2)))*front))
    # ---- mắt
    y0,y1=1250,2000;sU,sV=U[y0:y1],V[y0:y1];sS=np.broadcast_to(S[y0:y1],sU.shape);mx,my=.104,.145
    up=PC([247,262,287,322,362,412,462,522,565,620,680],[1722,1703,1676,1655,1647,1649,1658,1678,1700,1700,1690]);lo=PC([247,272,312,362,412,462,522,565,600],[1722,1718,1727,1734,1738,1737,1725,1703,1700]);cr=PC([247,279,312,362,462,554,640],[1712,1682,1645,1620,1638,1691,1700])
    q=np.clip(sU,247,680);dU=(up(q)-sV)*my;dL=(sV-lo(np.clip(sU,247,600)))*my;dC=(cr(np.clip(sU,247,640))-sV)*my;IN=ss(250,262,sU)*(1-ss(560,568,sU))
    def put(n,a):
        o=np.zeros((N,N),'f4');o[y0:y1]=a;save(n,o*m)
    inside=IN*ss(-.15,.15,-dU)*ss(-.15,.15,-dL);put('Head_40_trong_mi',nd.gaussian_filter(inside,1.2))
    put('Head_41_khoe_mat',np.exp(-(((sU-258)*mx/2.2)**2+((sV-1718)*my/2.0)**2)))
    # phấn mắt: hồng trên bầu mí, đậm về đuôi mắt, tan lên trên
    t=np.clip((sU-250)/(565-250),0,1.35);h=3.2+5.6*ss(0,1,t);end=1-ss(560,730,sU)
    sh=np.clip(1-np.clip(dU,0,None)/h,0,1)**1.35*(dU>-.8)*(.42+.58*ss(.15,.95,t))*ss(205,285,sU)*end;put('Head_42_phan_mat',nd.gaussian_filter(sh,7))
    cs=np.exp(-(dC/1.15)**2)*(.35+.65*ss(.3,.95,t))*ss(262,330,sU)*(1-ss(590,680,sU));put('Head_43_nep_mi',nd.gaussian_filter(cs,4))
    dl=np.clip(dL,0,None);lw=np.exp(-(dl/1.9)**2)*(dL>-.5)*ss(300,470,sU)*(1-ss(575,665,sU));put('Head_44_phan_mi_duoi',nd.gaussian_filter(lw,5))
    put('Head_47_duoi_mat',np.exp(-(((sU-585)*mx/7.0)**2+((sV-1708)*my/5.5)**2))*(1-inside))
    # kẻ mắt: bám mép mí trên, dày dần về đuôi rồi vuốt ra ngoài
    th=np.interp(sU,[247,300,362,462,540,570,592,612],[.3,.85,1.3,1.6,1.8,1.5,.5,.0]);lnr=ss(-3.4,-2.2,dU)*(1-ss(th-.5,th+.5,dU))*ss(250,285,sU)*(1-ss(585,615,sU))
    lnr*=np.where(sU>560,ss(-.35,-.05,dU),1)*ss(-.1,.5,-dL+(sU>560)*9);put('Head_45_ke_mat',nd.gaussian_filter(lnr,2.6))
    np.savez(W+'mi.npz',up=np.array([[P[int(up(a))-1,int(round(2060+(up(a)-1500)*.0117-a))]] for a in range(252,566,3)])[:,0],lo=np.array([[P[int(lo(a))+1,int(round(2060+(lo(a)-1500)*.0117-a))]] for a in range(252,566,3)])[:,0])  # mép mí 3D cho lông mi và AO mắt
    # nốt ruồi: thấy rõ dưới đuôi hai mắt trong ảnh 000758
    PP=P[1600:2150];mo=0
    for sx,(mxx,mz,r) in{-1:(.0475,1.8198,.00046),1:(.0468,1.8203,.00042)}.items():mo=mo+1-ss(r*.7,r*1.75,np.hypot(PP[...,0]-sx*mxx,(PP[...,2]-mz)))
    o=np.zeros((N,N),'f4');o[1600:2150]=np.clip(mo,0,1)*(PP[...,1]<-.38);save('Head_46_not_ruoi',o)
    # ---- mày, sợi thật từng sợi
    rng=np.random.default_rng(12);bx,by=.110,.066;brow=np.zeros((N,N),'f4');lash=np.zeros((N,N),'f4');soft=np.zeros((N,N),'f4')
    J=json.load(open(OUT+'skin_params.json',encoding='utf8'))['hinh']['may'];q=P[1200:1750,1300:2060];pt=[]
    for x,z in zip(J['x_mm'],J['z_mm']):
        i=np.unravel_index((np.where(q[...,1]<-.33,(q[...,0]*1000+x)**2+(q[...,2]*1000-z)**2,9e9)).argmin(),q.shape[:2]);pt.append((2060+(i[0]-300)*.0117-1300-i[1],i[0]+1200))
    print('  mày tại (U,V)',np.round(pt).tolist());Um=np.array([a for a,_ in pt]);cen=PC(Um,[b for _,b in pt]);wid=PC(Um,J['be_day_mm'])
    sB=slice(1200,1750);uu,vv=U[sB],V[sB];qq=np.clip(uu,Um[0],Um[-1]);dd=(vv-cen(qq))*by/np.maximum(wid(qq)/2,.3);soft[sB]=np.exp(-np.abs(dd)**2.4*.9)*ss(Um[0]-35,Um[0]+130,uu)*(1-ss(Um[-1]-70,Um[-1]+4,uu));soft=nd.gaussian_filter(soft,5)
    for sg in(-1,1):
        for i in range(760):
            t=rng.beta(1.05,1.15);uc=Um[0]+t*(Um[-1]-Um[0]);e=rng.normal(0,.40);e=np.clip(e,-.95,.95);vc=cen(uc)+e*wid(uc)/2/by
            ang=np.interp(t,[0,.12,.35,.7,1],[66,44,20,4,-14])+rng.normal(0,7)-e*np.interp(t,[0,.3,1],[-4,-20,-16]);ln=np.interp(t,[0,.2,.7,1],[3.4,4.6,4.4,2.8])*rng.uniform(.7,1.1);k=np.linspace(0,1,7);bend=rng.uniform(8,20)
            a=np.radians(ang-bend*k);px=np.r_[0,np.cumsum(np.cos(a[:-1])*ln/6)];py=np.r_[0,np.cumsum(np.sin(a[:-1])*ln/6)];uu_=uc+(px-ln*.35*np.cos(a[3]))/bx;vv_=vc-(py-ln*.35*np.sin(a[3]))/by
            if uu_.min()<Um[0]-25:continue
            ed=1-.55*abs(e)**2;fa=np.interp(t,[0,.12,.85,1],[.18,.62,.9,.55])*ed*rng.uniform(.45,.95);axx=2060+(vv_-1500)*.0117
            stroke(brow,np.c_[axx+sg*uu_,vv_],[.75,1.0,.7,.25],[.35*fa,fa,.85*fa,.1*fa])
        # mi dưới vẽ trên da, thành cụm như ảnh tượng
        for uc in np.linspace(325,572,26)+rng.normal(0,2.5,26):
            t=(uc-325)/250;L=np.interp(t,[0,.6,1],[1.3,2.5,2.2])*rng.uniform(.8,1.12);dr=np.interp(t,[0,.5,1],[-8,14,38])+rng.normal(0,4)
            for j in range(rng.integers(1,4)):
                k=np.linspace(0,1,6);d=np.radians(dr+rng.normal(0,5)+k*10);uu_=uc+rng.normal(0,1.4)*(1-k)+np.sin(d)*L*k/mx;vv_=lo(np.clip(uc,247,600))+2+np.cos(d)*L*k/my;axx=2060+(vv_-1500)*.0117;stroke(lash,np.c_[axx+sg*uu_,vv_],[1.1,.9,.3],[.75,.7,.15])
    save('Head_50_may_nen',soft*m);save('Head_51_may_soi',brow*m);save('Head_52_mi_duoi',lash*m)
    # ---- môi
    upL=PC([0,34,73,131,178,214,250,272],[2281,2276,2273,2316,2359,2408,2438,2450]);loL=PC([0,80,138,182,225,255,272],[2617,2599,2566,2533,2489,2462,2450]);y0,y1=2150,2750;sU,sV=U[y0:y1],V[y0:y1];q=np.clip(sU,0,272);mv=.15
    a=(sV-upL(q))*mv;b=(loL(q)-sV)*mv;off=np.clip(sU-262,0,None)*.078;d=np.minimum(a,b)-off
    put('Head_60_moi',nd.gaussian_filter(ss(-.9,1.7,d),4));put('Head_61_moi_quang',ss(-3.0,.8,d))
    put('Head_65_bong_moi_duoi',np.exp(-((sU*.078/6.5)**2+((sV-2597)*mv/1.9)**2))*ss(0,1,d))
    # lòng môi đậm hơn viền: khoảng cách tới khe miệng
    upI=PC([0,60,130,180,221],[2338,2352,2391,2432,2470]);loI=PC([0,65,130,190,221],[2588,2573,2545,2505,2470]);qi=np.clip(sU,0,221);sl=np.maximum(upI(qi)-sV,sV-loI(qi))*mv;put('Head_62_moi_long',np.exp(-np.clip(sl,0,None)/2.0)*ss(-.3,1.2,d)*(1-.55*ss(120,262,sU)))
    put('Head_63_khe_mieng',nd.gaussian_filter(np.exp(-(np.abs(sl)/.35)**2)*(sU<224)+(1-ss(-.5,.3,sl)),1.5)*ss(-.3,.3,d)+.8*np.exp(-(((sU-240)*.078/1.6)**2+((sV-2462)*.1/.55)**2)))
    r=np.random.default_rng(5);g=nd.gaussian_filter1d(r.standard_normal(700).astype('f4'),2.2);g+=.8*nd.gaussian_filter1d(r.standard_normal(700).astype('f4'),1.1);g/=g.std();wu=U[y0:y1]*S[y0:y1];gv=np.interp(wu*(1+.0006*np.abs(sV-2470))+nd.gaussian_filter(r.standard_normal(sU.shape).astype('f4'),14)*60,np.arange(-350,350),g)
    put('Head_64_ranh_moi',np.clip(gv*.33,0,1)*ss(.3,1.6,d)*(sl>.3))
def body():
    m,P,n,c,p,full,rd=common('body1');B=json.load(open(W+'bones.json'));o=np.array([0,-.3062,.0027]);J=lambda b,i=0:np.array(B[b][i])+o
    kn=tp=0;el=sh=0
    for s in('l','r'):
        for f in('index','middle','ring','pinky','thumb'):
            a,b,q=(J(f'{f}_0{i}_{s}') for i in(1,2,3));e=J(f'{f}_03_{s}',1);r=.0085 if f!='thumb' else .0095
            kn=np.maximum(kn,np.maximum(.9*ball(p,a,[r*1.25]*3),np.maximum(ball(p,b,[r]*3),.8*ball(p,q,[r*.85]*3))));tp=np.maximum(tp,ball(p,e,[.012]*3))
        el=np.maximum(el,ball(p,J(f'lowerarm_{s}')+[0,.02,-.02],[.04]*3));sh=np.maximum(sh,ball(p,J(f'upperarm_{s}')+[.02 if s=='l' else -.02,0,.035],[.055]*3))
        el=np.maximum(el,.8*ball(p,J(f'calf_{s}')+[0,-.05,0],[.05]*3))
    save('Body_30_khop_ngon',full(kn));save('Body_31_dau_ngon',full(tp));save('Body_32_khuyu_goi',full(el));save('Body_33_vai',full(sh))
    pl=ball(p,J('hand_l')+[.05,0,-.03],[.05]*3)+ball(p,J('hand_r')+[-.05,0,-.03],[.05]*3)
    ax=(J('hand_l')-J('lowerarm_l'));ax/=np.linalg.norm(ax);q=p.copy();q[:,0]=np.abs(q[:,0]);q=q-(q@ax)[:,None]*ax*.72
    vn=np.exp(-((noise(q,.017,91)-.5)/.028)**2)*ss(.35,.65,noise(p,.04,92));arm=ss(.44,.52,np.abs(p[:,0]))*(1-ss(.70,.72,np.abs(p[:,0])))
    save('Body_34_gan_nhe',nd.gaussian_filter(full(vn*arm),2.5))
    # vùng nằm dưới giáp/váy trên thân: bỏ chi tiết normal, AO, loang (không bao giờ lộ, giữ bề mặt trơn trung tính)
    X,Y,Z=p.T;tr=ss(.80,.86,Z)*(1-ss(1.53,1.56,Z))*(1-ss(.2,.24,np.abs(X)));hid=np.maximum(ss(.35,.65,nd.gaussian_filter(full(c[m][:,0]),6)[m]),np.exp(-(c[m][:,1]/.009)**2));save('Body_90_vung_che_tron',nd.gaussian_filter(full(tr*hid),6))
for w in what:print(w);{'head':head,'body':body}[w]()
