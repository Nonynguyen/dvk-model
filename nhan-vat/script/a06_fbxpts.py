"""Lean binary FBX reader: only object names, Lcl transforms and vertex positions (everything else is skipped by offset)."""
import struct,zlib,mmap,numpy as np
def read(path,n=20000):
    f=open(path,'rb');b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);ver=struct.unpack_from('<I',b,23)[0];big=ver>=7500;hs,hf=(25,'<QQQB') if big else (13,'<IIIB')
    def props(p,k):
        o=[]
        for _ in range(k):
            t=b[p:p+1];p+=1
            if t in b'SR':l=struct.unpack_from('<I',b,p)[0];o.append(b[p+4:p+4+min(l,300)]);p+=4+l
            elif t in b'fdli':
                l,e,c=struct.unpack_from('<III',b,p);p+=12;o.append((t,l,e,p,c));p+=c if e else l*{b'f':4,b'd':8,b'l':8,b'i':4}[t]
            elif t==b'b' or t==b'c':l,e,c=struct.unpack_from('<III',b,p);p+=12+(c if e else l);o.append(None)
            else:
                k2={b'Y':'<h',b'C':'<b',b'I':'<i',b'F':'<f',b'D':'<d',b'L':'<q'}[t];o.append(struct.unpack_from(k2,b,p)[0]);p+=struct.calcsize(k2)
        return o
    def kids(p,end):
        while p<end-hs+1:
            e,k,pl,nl=struct.unpack_from(hf,b,p)
            if not e:return
            nm=b[p+hs:p+hs+nl];q=p+hs+nl;yield nm,q,k,q+pl,e;p=e
    geo={};mod={};con={};unit=1
    for nm,q,k,c,e in kids(27,len(b)):
        if nm==b'GlobalSettings':
            for a in kids(c,e):
                for x in kids(a[3],a[4]):
                    v=props(x[1],x[2])
                    if v[0]==b'UnitScaleFactor':unit=v[4]
        if nm==b'Objects':
            for a,q2,k2,c2,e2 in kids(c,e):
                if a==b'Geometry':
                    i=props(q2,k2)[0]
                    for x in kids(c2,e2):
                        if x[0]==b'Vertices':
                            t,l,en,o,cl=props(x[1],x[2])[0];raw=b[o:o+cl] if en else b[o:o+l*(8 if t==b'd' else 4)];v=np.frombuffer(zlib.decompress(raw) if en else raw,'<f8' if t==b'd' else '<f4').reshape(-1,3);geo[i]=(len(v),v[::max(1,len(v)//n)].copy());break
                elif a==b'Model':
                    p=props(q2,k2);T=dict(T=(0,0,0),R=(0,0,0),S=(1,1,1))
                    for x in kids(c2,e2):
                        if x[0]==b'Properties70':
                            for y in kids(x[3],x[4]):
                                v=props(y[1],y[2]);z={b'Lcl Translation':'T',b'Lcl Rotation':'R',b'Lcl Scaling':'S'}.get(v[0])
                                if z:T[z]=v[4:7]
                    mod[p[0]]=(p[1].split(b'\0')[0].decode('utf8','replace'),T)
        if nm==b'Connections':
            for x in kids(c,e):
                v=props(x[1],x[2])
                if v[0]==b'OO':con.setdefault(v[1],v[2])
    out=[]
    for i,(cnt,v) in geo.items():
        m=con.get(i);name=mod.get(m,('?',))[0];v=v.astype('f8')
        while m in mod:
            T=mod[m][1];r=np.radians(T['R']);cx,cy,cz=np.cos(r);sx,sy,sz=np.sin(r)
            R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);v=(v*np.array(T['S']))@R.T+np.array(T['T']);m=con.get(m)
        out.append((name,cnt,v*unit/100))
    return out
