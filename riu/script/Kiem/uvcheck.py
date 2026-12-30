import numpy as np, sys; sys.path[:0]=['web']
from PIL import Image, ImageDraw
R=4096; d=np.load('models/riu/tmp/uvtri.npz'); uv,isl,grp=d['uv'].astype(float),d['isl'],d['groups']; T=uv*R-.5; own=np.zeros((R,R),np.int16); dup=0
for t,i in zip(T,isl):
    lo=np.maximum(np.ceil(t.min(0)).astype(int),0); hi=np.minimum(np.floor(t.max(0)).astype(int),R-1)
    if (hi<lo).any(): continue
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); D=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
    if abs(D)<1e-9: continue
    a=((X-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(Y-t[0,1]))/D; b=((t[1,0]-t[0,0])*(Y-t[0,1])-(X-t[0,0])*(t[1,1]-t[0,1]))/D
    q=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1+1e-6); w=own[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; dup+=int((q&(w!=0)&(w!=i+1)).sum()); w[q]=i+1
g=own.copy(); gap=None
for k in range(1,16):
    h=g.copy()
    for ax,s in ((0,1),(0,-1),(1,1),(1,-1)):
        r=np.roll(g,s,ax); 
        if gap is None and ((g>0)&(r>0)&(g!=r)).any(): gap=2*(k-1)
        q=(h==0)&(r>0); h[q]=r[q]
    g=h
    if gap is not None: break
S=(uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,2,0]-uv[:,0,0])*(uv[:,1,1]-uv[:,0,1])
print('pixel chong',dup,'phu %.1f%%'%(100*(own>0).mean()),'khe nho nhat ~',gap,'px; tam giac UV dien tich 0:',int((abs(S)*R*R/2<.02).sum()),'lat:',int((S<0).sum()))
pal={'blade':(199,175,129),'wing':(70,86,160),'dia':(130,150,215),'hub':(150,110,60),'gem':(60,70,220),'spear':(168,174,190),'lathe':(92,100,120),'keys':(214,180,110),'lip':(60,140,125)}
im=Image.new('RGB',(2048,2048),(24,26,33)); D=ImageDraw.Draw(im)
for t,i in zip(uv,isl): D.polygon([(x*2048,2048-y*2048) for x,y in t],fill=pal[str(grp[i])],outline=(18,20,26))
im.save('models/riu/web/img/06_uv.png')
nm=d['names']
from collections import Counter
print('dien tich0',Counter(str(nm[i]) for i in isl[abs(S)*R*R/2<.02])); print('lat',Counter(str(nm[i]) for i in isl[S<0]))
c=Counter()
for ax,s in ((0,1),(1,1)):
    r=np.roll(own,s,ax); q=(own>0)&(r>0)&(own!=r)
    for a,b in zip(own[q],r[q]): c[(str(nm[a-1]),str(nm[b-1]))]+=1
print('cham',c.most_common(12))
