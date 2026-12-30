"""a12_skin_04_compose.py -- <thư mục tạm> <thư mục ra> [head|body|noi|eye|sss ...]
Ghép mask + skin_params.json thành T_Head/T_Body/T_Eye _BC (sRGB) _N (DirectX) _ORM, và T_Skin_SSS."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys,json,os,numpy as np;from PIL import Image;import scipy.ndimage as nd
W=sys.argv[1]+'/';OUT=sys.argv[2]+'/';what=sys.argv[3:] or['head','body','noi','eye','sss'];MS=DVK+'/models/nhan-vat/nguon/Skin/';J=json.load(open(MS+'skin_params.json',encoding='utf8'));os.makedirs(OUT,exist_ok=True)
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],'f4');mk=lambda n:np.asarray(Image.open(MS+n+'.png'),'f4')/255
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def out(n,a,m=None):
    if m is not None:
        i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);a=a[i[0],i[1]]
    Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(OUT+n+'.png',compress_level=4);print('  ra',n,a.shape,flush=True)
def skin(s):
    K='Head' if s=='head' else 'Body';src=lambda k:np.asarray(Image.open(W+f'src/{"head" if s=="head" else "body1"}_{k}.png').convert('RGB'),'f4')/255
    M=lambda n:mk(f'{K}_{n}');m=M('00_vung_uv')>.5;c=J['chung'];C=np.empty((*m.shape,3),'f4');C[:]=hx(J['nen']);hid=mk('Body_90_vung_che_tron') if s=='body' else None;vis=1 if hid is None else 1-hid
    r=(M('10_loang_do')-.5)*2*vis;C+=r[...,None]*np.array([.15,-1,-.8],'f4')*c['loang_do'];y=(M('11_loang_vang')-.5)*2*vis;C+=y[...,None]*np.array([.1,.0,-1],'f4')*c['loang_vang']
    thin=np.clip((src('thickness')[...,0]-.78)/.2,0,1)*vis;C+=(hx('#E2A08E')-C)*(thin*c['da_mong_hong'])[...,None]
    for n,h,a in J[s]:
        k=mk(n)*a;C+=(hx(h)-C)*k[...,None]
    # AO ấm rất nhẹ, không phải bóng đổ
    ed=ss(2,26,nd.distance_transform_edt(m))*vis;ao=M('13_ao')*vis;C*=1-(ao*c['ao_mau'])[...,None]*np.array([.22,.42,.46],'f4');C*=1-(M('14_lom')*ed*c['lom'])[...,None]*np.array([.5,.9,1],'f4');C+=(1-C)*(M('15_loi')*ed*c['loi'])[...,None]
    C+=((M('12_hat_min')-.5)*2*c['hat_min']*vis)[...,None];out(f'T_{K}_BC',C,m);mean=C[m].mean(0,dtype='f8');del C
    q=J['nham'];R=np.full(m.shape,q['nen'],'f4');L=lambda n,v:R.__iadd__((v-R)*mk(n))
    if s=='head':
        for n,v in(('Head_35_bong_nhan_chu_T',q['chu_T']),('Head_31_choi_mui',q['choi_mui']),('Head_30_ma',q['ma']),('Head_42_phan_mat',q['mi_mat']),('Head_45_ke_mat',q['ke_mat']),('Head_34_chan_toc',q['chan_toc']),('Head_60_moi',q['moi']),('Head_65_bong_moi_duoi',q['bong_moi_duoi']),('Head_63_khe_mieng',.7)):L(n,v)
    R+=(M('10_loang_do')-.5)*2*q['loang']*vis+M('14_lom')*q['lo_chan_long']*vis
    out(f'T_{K}_ORM',np.stack([1-M('13_ao')*J['ao']['cuong_do']*vis,np.clip(R,.05,1),np.zeros_like(R)],-1),m);del R
    # normal: nguồn OpenGL (+Y), đã đổi sang tangent của body_low1_fix ở 02b; lật kênh xanh đúng MỘT lần sang DirectX
    n=np.load(W+f'N_{"head" if s=="head" else "body1"}.npy').astype('f4');z=J['normal'];k=np.full(m.shape,z['cuong_do'],'f4')
    if s=='head':
        k+=(z['moi']-1)*mk('Head_60_moi');g=nd.gaussian_filter(mk('Head_64_ranh_moi'),.8);gx=nd.sobel(g,axis=1)*z['ranh_moi']*4;n[...,0]+=gx
    k*=vis;n[...,0]*=k;n[...,1]*=k;n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;n[...,1]*=-1;out(f'T_{K}_N',n*.5+.5)
    print(K,'màu trung bình sRGB',(mean*255).round(1),'roughness nền',q['nen'])
def eye():
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from a12_skin_ras import raster
    D=np.load(W+'mesh.npz');N=1024;vi=D['eye_vi'];x=D['eye_co'][vi];tri=D['eye_tri'];tri=tri[x[tri[:,0],0]>0];m,o,_=raster(D['eye_uv'],tri,N,dict(P=x))
    E=J.get('eye',{});cen=np.array([.03296468,-.40283457,1.83307478]);r=.019908;i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);P=o['P'][i[0],i[1]]
    d=(P-cen)/r;d/=np.linalg.norm(d,axis=-1,keepdims=True)+1e-9;til=np.radians(E.get('nhin_xuong_do',3.5));f=np.array([0,-np.cos(til),-np.sin(til)]);up=np.array([0,-np.sin(til),np.cos(til)])
    a=np.arccos(np.clip(d@f,-1,1));px=d[...,0];py=d@up;th=np.arctan2(py,px);Ri=np.radians(E.get('ban_kinh_mong_do',21.0));q=a/Ri;rp=E.get('dong_tu',.36);rg=np.random.default_rng(8)
    sm=lambda n,s:(lambda g:g/g.std())(nd.gaussian_filter1d(rg.standard_normal(n),s,mode='wrap'))
    ang=((th/(2*np.pi))%1)*2048;w=lambda t,sh=0:np.interp((ang+sh)%2048,np.arange(2048),t)
    fib=w(sm(2048,2.2),q*9)*.5+w(sm(2048,5),-q*14)*.5+w(sm(2048,14))*.45;crypt=w(sm(2048,9))
    ir=hx(E.get('mong','#4A68B5'));deep=hx('#222F42');lite=hx(E.get('mong_sang','#A3BACD'));mid=ss(rp+.02,rp+.30,q)*(1-ss(.66,.98,q));I=ir+(lite-ir)*(mid*(.34+.22*fib))[...,None].clip(0,1);I+=(deep-I)*(.62*(1-ss(rp-.02,rp+.20+.03*crypt,q)))[...,None]
    I*=(1+.10*fib*ss(rp,.6,q))[...,None];I*=(1-.30*ss(-.1,.9,py/np.sin(Ri)))[...,None];I+=(lite-I)*(.30*ss(.05,.95,-py/np.sin(Ri))*mid)[...,None]
    I+=(hx('#111722')-I)*(.88*ss(.80,.985,q))[...,None];I+=(hx('#07080C')-I)*(1-ss(rp-.035,rp+.035,q+.008*crypt))[...,None]
    sc=np.empty_like(P,'f4');sc[:]=hx(E.get('long_trang','#D3CFCB'));far=ss(Ri*1.15,np.radians(62),a);sc+=(hx('#E2B0A8')-sc)*(far*.75)[...,None]
    v=nd.gaussian_filter(rg.standard_normal((N,N)),6);v/=v.std();u=nd.gaussian_filter(rg.standard_normal((N,N)),18);u/=u.std();vein=np.exp(-((v+.6*u)/.07)**2)*far;sc+=(hx('#C46A62')-sc)*(vein*.28)[...,None]
    L=np.load(W+'mi.npz');X=-P[...,0]  # mí đo ở mắt x<0, mắt này x>0
    zu=np.interp(X,L['up'][:,0],L['up'][:,2]);zl=np.interp(X,L['lo'][:,0],L['lo'][:,2]);occ=1-np.clip((ss(-.0005,.0052,zu-P[...,2])*.62+.38)*(ss(-.0004,.0022,P[...,2]-zl)*.25+.75),0,1);occ=nd.gaussian_filter(occ,5)
    k=ss(.955,1.045,q)[...,None];C=I*(1-k)+sc*k;C+=(hx('#8A8F98')-C)*(.35*np.exp(-((q-1.05)/.05)**2))[...,None];C*=1-(occ*E.get('ao_mi',.55))[...,None]*np.array([.62,.72,.70]);out('T_Eye_BC',C)
    R=np.where(q<1,.06,.10);out('T_Eye_ORM',np.stack([1-occ*.7,R,np.zeros_like(R)],-1));n=np.zeros((N,N,3));n[...,2]=1;out('T_Eye_N',n*.5+.5);print('Mắt: góc tâm mống tại pixel sáng nhất ok; đồng tử tại uv',[float(z) for z in np.array(np.unravel_index(a.argmin(),a.shape)[::-1])/N])
def sss():
    ch=[]
    for s,K in(('head','Head'),('body1','Body')):
        t=np.asarray(Image.open(W+f'src/{s}_thickness.png').convert('L'),'f4')/255;m=mk(f'{K}_00_vung_uv')>.5;lo,hi=np.percentile(t[m],[2,99.7]);t=np.clip((t-lo)/(hi-lo),0,1)
        if K=='Head':t=np.maximum(t,mk('Head_33_tai')*.85)
        else:t*=1-mk('Body_90_vung_che_tron')
        print(K,'thickness p2/p99.7',lo.round(3),hi.round(3));i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);t=t[i[0],i[1]];ch.append(np.asarray(Image.fromarray((t*255).astype('u1')).resize((2048,2048),Image.BOX)))
    Image.fromarray(np.stack([ch[0],ch[1],np.zeros_like(ch[0])],-1)).save(OUT+'T_Skin_SSS.png');print('  ra T_Skin_SSS')
def noi():
    # khử lệch màu/nhám còn lại ở đường nối head/body trên cổ: chia đôi độ lệch, tan dần trong 30 mm
    from scipy.spatial import cKDTree as KT
    D=np.load(W+'mesh.npz');vi,uv,tri,mi=(D['l2_'+k] for k in('vi','uv','tri','mi'));A,B={},{}
    for q,d in((0,A),(1,B)):
        for l in np.unique(tri[mi==q]):d.setdefault(vi[l],uv[l])
    S=sorted(set(A)&set(B));sp=D['l2_co'][S];T=KT(sp);px=lambda M,u:M[np.clip(((1-u[:,1])*M.shape[0]).astype(int),0,M.shape[0]-1),np.clip((u[:,0]*M.shape[1]).astype(int),0,M.shape[1]-1)]
    ua=np.array([A[k] for k in S]);ub=np.array([B[k] for k in S]);w=np.exp(-(np.linalg.norm(sp[:,None]-sp[None],axis=-1)/.006)**2);w/=w.sum(1,keepdims=True);pix={}
    for s,i,sg in(('head','Head',-1),('body1','Body',1)):
        z=np.load(W+f'uv_{s}.npz');m,P=z['m'],z['P'];y,x=np.where(m);p=P[y,x];d,_=T.query(p,distance_upper_bound=.03);k=np.isfinite(d);y,x,p=y[k],x[k],p[k];d,j=T.query(p,k=4);q=1/(d+1e-4)**2;q/=q.sum(1,keepdims=True);pix[i]=(m,y,x,q,j,1-ss(0,.03,d[:,0]),sg)
    for t in('BC','ORM'):
        im={i:np.asarray(Image.open(OUT+f'T_{i}_{t}.png').convert('RGB')).copy() for i in pix};sm={i:np.asarray(Image.fromarray(im[i]).resize((1024,1024),Image.BOX),'f4') for i in pix};dl=w@(px(sm['Head'],ua)-px(sm['Body'],ub));print(t,'lệch nối trước khi khử: TB',np.abs(dl).mean().round(2),'max',np.abs(dl).max().round(1))
        for i,(m,y,x,q,j,f,sg) in pix.items():
            c=(dl[j]*q[...,None]).sum(1)*f[:,None]*.5*sg;a=im[i].astype('f4');a[y,x]+=c;out(f'T_{i}_{t}',a/255,m)
for w in what:{'head':lambda:skin('head'),'body':lambda:skin('body'),'eye':eye,'sss':sss,'noi':noi}[w]()
