"""a12_skin_02_maps.py -- thư mục tạm (có mesh.npz, src/*.png 4096 thu từ map bake 8K)
Rasterize lưới vào UV ở 4096: vị trí 3D, pháp tuyến, tangent; chuyển normalobj thành normal tangent đúng cho lưới. Python thường (numpy, PIL, scipy)."""
import sys,os,numpy as np;from PIL import Image;import scipy.ndimage as nd
W=sys.argv[1]+'/';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from a12_skin_ras import raster
D=np.load(W+'mesh.npz');N=4096;nr=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
for i,s in enumerate(('head','body1')):
    g=lambda k:D['l2_'+k];vi=g('vi');tri=g('tri')[g('mi')==i]
    m,o,_=raster(g('uv'),tri,N,dict(P=g('co')[vi],n=g('n'),c=np.c_[g('cover'),g('dist'),g('hair')][vi]))
    np.savez(W+f'uv_{s}.npz',m=m,P=o['P'].astype('f4'),n=nr(o['n']).astype('f4'),c=o['c'].astype('f4'));print(s,m.mean(),flush=True)
