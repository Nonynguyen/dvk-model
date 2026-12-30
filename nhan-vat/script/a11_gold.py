"""Gold masks for ArmorUpper / ArmorLower from relief, limited to the areas that are gold in the concept."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np,cv2
T=DVK+'/models/nhan-vat/nguon/Armor/';N=4096;S=2048
Z=np.load(T+'uvdump.npz');keys=sorted({k.rsplit('|',1)[0] for k in Z.files})
def isl(setn,only=None,grow=0):
    m=np.zeros((N,N),'u1')
    for k in keys:
        s,o=k.split('|')
        if s==setn and (only is None or any(o.startswith(x) for x in only)):
            u=Z[k+'|u'];t=Z[k+'|t'];p=np.stack([u[:,0],1-u[:,1]],1)*N
            for a in p[t]:cv2.fillConvexPoly(m,np.round(a*16).astype('i4'),255,lineType=8,shift=4)
    return cv2.dilate(m,np.ones((grow*2+1,)*2,'u1')) if grow else m
def rel(s):return cv2.imdecode(np.fromfile(T+s+'_relief.png','u1'),-1).astype('f4')/65535*12-6
def poly(L,ox,oy,f=2.0963):
    m=np.zeros((N,N),'u1')
    for p in L:cv2.fillPoly(m,[np.round(np.array(p,'f4')*f+[ox,oy]).astype('i4')],255)
    return m
def raised(h,sig,lo,hi):
    d=h-cv2.GaussianBlur(h,(0,0),sig);return np.clip((d-lo)/(hi-lo),0,1)
def clean(a,minpx):
    b=(a>.5).astype('u1');n,l,st,_=cv2.connectedComponentsWithStats(b,8);keep=np.zeros(n,bool);keep[1:]=st[1:,4]>=minpx
    return a*cv2.dilate(keep[l].astype('u1'),np.ones((5,5),'u1'))
def save(n,a):
    a=cv2.resize(np.clip(a,0,1).astype('f4'),(S,S),interpolation=cv2.INTER_AREA);cv2.imencode('.png',(a*255).astype('u1'))[1].tofile(T+n+'.png');return a
h=rel('ArmorUpper');body=isl('ArmorUpper',['giap_body']);
A=[[(385,215),(480,200),(570,205),(650,330),(660,400),(625,425),(575,365),(530,305),(470,305),(390,262)],
 [(368,378),(450,385),(520,440),(570,440),(612,490),(612,420),(632,375),(690,372),(745,372),(765,430),(748,525),(800,590),(850,640),(832,805),(770,800),(700,760),(655,660),(585,600),(535,592),(470,522),(375,465)],
 [(690,170),(715,60),(790,60),(820,160),(818,205),(792,250),(765,325),(748,395),(700,395),(690,300)],
 [(868,398),(875,335),(900,282),(965,285),(980,340),(920,365),(895,402)],[(770,425),(775,390),(830,378),(870,392),(866,425)],
 [(62,232),(120,235),(118,312),(75,312)],[(48,308),(180,300),(182,350),(150,412),(85,412)],[(208,572),(262,572),(345,690),(338,752),(275,752),(240,650)]]
W=[[(105,480),(108,418),(195,322),(275,372),(255,445),(182,505)]]
pa=poly(A,700,1200);g=clean(raised(h,16,.35,1.0)*(pa>0)*(body>0),160)
wing=(poly(W,700,1200)>0)*(body>0)*np.clip((cv2.GaussianBlur(h,(0,0),1.5)-.25)/.6,0,1);g=np.maximum(g,clean(wing,400))
col=isl('ArmorUpper',['vong_co_001']);col[1980:2560,3230:3730]=0;inner=cv2.erode(col,np.ones((13,13),'u1'));cg=clean(raised(h,14,.5,1.3)*(inner>0),200);g=np.maximum(g,cv2.dilate(cg.astype('f4'),np.ones((7,7),'u1'))*(inner>0));
pd=isl('ArmorUpper',['giap_ba_vai']);band=poly([[(1025,560),(1006,480),(1036,400),(1072,362),(1126,368),(1098,440),(1086,520),(1102,600),(1135,645),(1080,668),(1042,622)]],700,1200)
g=np.maximum(g,clean(raised(h,9,.12,.45)*(band>0)*(pd>0),60));wr=isl('ArmorUpper',['mieng_vai_tay']);
g=np.maximum(g,clean(raised(h,12,.3,.9)*(cv2.erode(wr,np.ones((9,9),'u1'))>0),120));U=save('ArmorUpper_gold',g)
h=rel('ArmorLower');ch=isl('ArmorLower',['giap_chan']);kp=poly([[(120,90),(200,90),(232,190),(215,235),(180,300),(150,240),(118,190)],[(150,665),(215,650),(250,760),(220,800),(190,862),(170,820),(130,760)]],0,1200)
g=clean(raised(h,11,.25,.8)*(kp>0)*(ch>0),80);orn=isl('ArmorLower',['ornament_got','orrnament_mui'],6);g=np.maximum(g,(orn>0).astype('f4'));L=save('ArmorLower_gold',g)
cv2.imencode('.png',cv2.resize(wr,(S,S)))[1].tofile(T+'ArmorUpper_wrist.png')
cv2.imencode('.png',cv2.resize(isl('ArmorUpper',['giap_xich'],4),(S,S)))[1].tofile(T+'ArmorUpper_chain.png')
def ov(s,m):
    r=cv2.resize(rel(s),(S,S));b=np.clip((r+6)/12,0,1)[...,None]*np.array([200,200,200]);return (b*(1-m[...,None])+np.array([40,170,240])*m[...,None]).astype('u1')
o=np.hstack([ov('ArmorUpper',U)[500:1750,330:1980],ov('ArmorLower',L)[500:1750,0:560]]);cv2.imencode('.png',o)[1].tofile(DVK+'/kit/reports/A11/01/mask_vang.png');print(o.shape,U.mean(),L.mean())

# collar field (light antique gold between the raised bands) and dragon-scale highlights on the hip armour
h=rel('ArmorUpper');col=isl('ArmorUpper',['vong_co_001']);col[1980:2560,3230:3730]=0;c=(cv2.erode(col,np.ones((21,21),'u1'))>0).astype('f4')
save('ArmorUpper_collar',cv2.GaussianBlur(c,(0,0),3)*np.clip(.62+.10*h,.3,.85))
h=rel('ArmorLower');dr=(isl('ArmorLower',['armor_dragon'],3)>0).astype('f4');d=h-cv2.GaussianBlur(h,(0,0),26);print('dragon px',dr.mean(),np.percentile(d[dr>0],[5,50,95]))
save('ArmorLower_scale',dr*np.clip((d+.2)/1.8,0,1)*.9);save('ArmorLower_scaledark',dr*np.clip((-d-.3)/1.5,0,1)*.85)
