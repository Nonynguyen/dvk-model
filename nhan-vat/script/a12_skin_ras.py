"""ras.py -- rasterize UV"""
import numpy as np
def raster(uv,tri,N,attrs):
    """uv (L,2) v-up, tri (T,3) loop idx, attrs dict name->(L,C). Trả về mask, dict ảnh (hàng 0 = v=1)."""
    out={k:np.zeros((N,N,a.shape[1]),'f4') for k,a in attrs.items()};m=np.zeros((N,N),bool);tid=np.full((N,N),-1,'i4')
    P=np.stack([uv[:,0]*N,(1-uv[:,1])*N],1).astype('f8')
    for ti,t in enumerate(tri):
        p=P[t];a=np.floor(p.min(0)-.5).astype(int).clip(0,N);b=np.ceil(p.max(0)+.5).astype(int).clip(0,N)
        if (b<=a).any():continue
        d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-9:continue
        x,y=np.meshgrid(np.arange(a[0],b[0])+.5,np.arange(a[1],b[1])+.5)
        u=((x-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(y-p[0,1]))/d;v=((p[1,0]-p[0,0])*(y-p[0,1])-(x-p[0,0])*(p[1,1]-p[0,1]))/d
        k=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1+1e-4)
        if not k.any():continue
        yy=(y[k]-.5).astype(int);xx=(x[k]-.5).astype(int);w=np.stack([1-u[k]-v[k],u[k],v[k]],1)
        m[yy,xx]=True;tid[yy,xx]=ti
        for n,at in attrs.items():out[n][yy,xx]=(w@at[t]).astype('f4')
    return m,out,tid
