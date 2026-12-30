import sys; sys.path.insert(0,'models/riu/script'); import numpy as np, riu_shape as sh
cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
def test(G,cor,rows,show=False):
    sh.WG=np.array(G,float); W=sh.WG; sh.WU=np.r_[0,np.cumsum(np.hypot(*np.diff(W[:,:2],axis=0).T))]; sh.WU/=sh.WU[-1]
    spl=sh.spl
    def wing(u,v):
        a,b=spl(u,sh.WU,W[:,:2]),spl(u,sh.WU,W[:,2:],cor); w=np.hypot(*(b-a).T)*sh.PX
        return a[:,None]*(1-v[...,None])+b[:,None]*v[...,None],w
    U=np.r_[np.concatenate([np.linspace(sh.WU[i],sh.WU[i+1],(2 if i in rows else 1)+1)[:-1] for i in range(len(W)-1)]),1.]
    a,b=spl(U,sh.WU,W[:,:2]),spl(U,sh.WU,W[:,2:],cor); w=np.hypot(*(b-a).T)*sh.PX; r=np.minimum(.36/np.maximum(w,1e-6),.5)[:,None]; o=np.ones_like(r); P,_=wing(U,np.concatenate([0*o,r,.5*o,1-r,o],1))
    n=0
    for i in range(len(U)-1):
        for j in range(4):
            q=[P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]]; c=[cr(q[(k+1)%4]-q[k],q[(k+2)%4]-q[(k+1)%4]) for k in range(4)]; bad=sum(x>1e-6 for x in c) if np.median(c)<0 else sum(x<-1e-6 for x in c)
            if bad: n+=1; show and print('hang',i,'cot',j,[tuple(x.round(1)) for x in q],np.round(c,1))
    return n
if __name__=='__main__': print(test(sh.WG.tolist(),(5,8),(0,1,2,9,10,11,12),True))
