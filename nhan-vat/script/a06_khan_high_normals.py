"""Pull vertices, polygon indices and UVs of the high veil only."""
import struct,zlib,mmap,numpy as np
f=open('E:/Model/Ghostblade fix new/02_GEO/Bake/High/clothes/clothes.fbx','rb');b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);v7=struct.unpack_from('<I',b,23)[0]>=7500;hs,hf=(25,'<QQQB') if v7 else (13,'<IIIB')
def kids(p,end):
    while p<end-hs+1:
        e,k,pl,nl=struct.unpack_from(hf,b,p)
        if not e:return
        yield b[p+hs:p+hs+nl],p+hs+nl,p+hs+nl+pl,e;p=e
def arr(q):
    t=b[q:q+1];l,en,c=struct.unpack_from('<III',b,q+1);d={b'd':'<f8',b'f':'<f4',b'i':'<i4'}[t];r=b[q+13:q+13+(c if en else l*int(d[-1]))];return np.frombuffer(zlib.decompress(r) if en else r,d)
def s(q):l=struct.unpack_from('<I',b,q+1)[0];return b[q+5:q+5+l]
for n,q,c,e in kids(27,len(b)):
    if n!=b'Objects':continue
    for a,q2,c2,e2 in kids(c,e):
        if a!=b'Geometry':continue
        D={x[0]:x for x in kids(c2,e2)};V=arr(D[b'Vertices'][1]).reshape(-1,3)
        if len(V)!=1584642:continue
        I0=arr(D[b'PolygonVertexIndex'][1]);en=np.where(I0<0)[0];st=np.r_[0,en[:-1]+1];I=I0;I=np.where(I<0,-I-1,I)
        T=np.c_[I[st],I[st+1],I[st+2]];fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);N=np.zeros_like(V)
        for j in range(3):
            for c0 in range(3):N[:,c0]+=np.bincount(T[:,j],fn[:,c0],len(V))
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);np.savez(r'%s/khn.npz'%__import__('os').path.dirname(__file__),n=np.c_[N[:,0],-N[:,2],N[:,1]]);print('faces',len(st));break
        for x in kids(c2,e2):
            if x[0]==b'LayerElementUV':
                U={y[0]:y for y in kids(x[2],x[3])};print('UV',s(U[b'Name'][1]),s(U[b'MappingInformationType'][1]),s(U[b'ReferenceInformationType'][1]));uv=arr(U[b'UV'][1]).reshape(-1,2);ui=arr(U[b'UVIndex'][1]) if b'UVIndex' in U else np.arange(len(I));uv=uv[ui]
                fi=np.full(len(V),-1);fi[I]=np.arange(len(I));ok=fi>=0;np.savez(r'%s/khigh.npz'%__import__('os').path.dirname(__file__),p=V[ok],u=uv[fi[ok]]);print('n',ok.sum(),uv.min(0),uv.max(0))
                if uv.max()>0:break
