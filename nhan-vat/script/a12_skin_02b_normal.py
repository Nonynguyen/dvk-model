"""a12_skin_02b_normal.py -- <thư mục tạm> : normal bake sẵn (OpenGL, tangent của lưới gốc) -> thế giới -> tangent của body_low1_fix. Ghi N_head.npy, N_body1.npy (vẫn +Y)."""
import sys,os,numpy as np;from PIL import Image
W=sys.argv[1]+'/';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from a12_skin_ras import raster
A=np.load(W+'mesh.npz');B=np.load(W+'mesh1.npz');nr=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
# chắc chắn UV trùng: mọi đỉnh UV gốc phải còn trong lưới mới
for s,i in(('head',0),('body1',1)):
    def tbn(g):
        tri=g('tri')[g('mi')==i];m,o,_=raster(g('uv'),tri,4096,dict(n=g('n'),t=g('t'),s=g('s')[:,None]));n=nr(o['n']);t=nr(o['t']-n*(o['t']*n).sum(-1,keepdims=True));return m,n,t,np.cross(n,t)*np.sign(o['s'])
    m0,n,t,b=tbn(lambda k:A['l0_'+k]);S=np.asarray(Image.open(W+f'src/{s}_normal.png').convert('RGB'),'f4')/127.5-1;w=nr(t*S[...,:1]+b*S[...,1:2]+n*S[...,2:]);del t,b,n
    m1,n,t,b=tbn(lambda k:B[k]);both=m0&m1;print(s,'phủ UV gốc/mới',round(m0.mean(),4),round(m1.mean(),4),'giao/hợp',round(both.sum()/(m0|m1).sum(),4))
    r=np.stack([(w*t).sum(-1),(w*b).sum(-1),(w*n).sum(-1)],-1);r[...,2]=np.maximum(r[...,2],.05);r=nr(r);back=nr(t*r[...,:1]+b*r[...,1:2]+n*r[...,2:]);old=nr(t*S[...,:1]+b*S[...,1:2]+n*S[...,2:]);f=lambda q:np.degrees(np.percentile(np.arccos(np.clip((q[both]*w[both]).sum(-1),-1,1)),[50,95])).round(2)
    print('  lệch hướng sáng (độ) p50/p95: dùng map cũ thẳng',f(old),'| map đã đổi',f(back));o=np.where(both[...,None],r,S);np.save(W+f'N_{s}.npy',o.astype('f2'))
