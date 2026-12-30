"""A17 bo tri: giu vi tri chinh cua mock, thay do nat bang go + da vun cham dat -> models/moi-truong/bo-tri/placements_castle.json"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import json, math, os, random
R=DVK;HS=[json.load(open(q)) for q in (os.path.join(R,'models/ban-tho/xuat/heightfield.json'),os.path.join(R,'models/moi-truong/bo-tri/heightfield.json')) if os.path.exists(q)]          # lay mat thap hon cua mock va ban Dao moi
def gz(x,y): return min(gz1(x,y,H) for H in HS)
def gz1(x,y,H):
    """cm UE"""
    u=(x-H['origin_x'])/H['step'];v=(y-H['origin_y'])/H['step'];i,j=int(u),int(v);a,b=u-i,v-j;z=H['z'];n=H['nx'];return (z[j*n+i]*(1-a)+z[j*n+i+1]*a)*(1-b)+(z[(j+1)*n+i]*(1-a)+z[(j+1)*n+i+1]*a)*b
SHIFT=(60,147)                                                # (hang sau, hang truoc) cm, dat theo do UCX
PL=[p for p in json.load(open(os.path.join(R,'models/ban-tho/xuat/placements_castle.json'))) if not p['group'].startswith('rubble')]
# ---- luot cuoi: thap trai va doan tuong tay nam doi ve phia cong (bo vi tri mock CHI cho 3 vat nay), them 1 Wall noi dai
def mv(a,x0,y0,**k):
    q=[p for p in PL if p['asset']==a and abs(p['x']-x0)<1 and abs(p['y']-y0)<1];assert len(q)==1,(a,len(q));q[0].update(k);return q[0]
mv('SM_TowerBroken',-2800,-2950,y=-2350.0)
mv('SM_WallBroken',-3100,-1350,y=-1750.0)                                          # dau tuong vo: E -21,5..-17,5
mv('SM_WallBroken',-3100,-2150,y=-2900.0,z=1030.0)                                 # doan sot thap phia tay thap
for p in PL:                                                                       # da goc chan thap phai: lun vao go phu reu, chi nho mom
    if p['asset']=='SM_Rock' and 1400<p['y']<3300 and p['x']<-3300: p['z']-=round(75*p['scale'],1)
PL.append(dict(mv('SM_Wall',-3200,-1350),y=-1750.0))                               # lap E -17,5..-13,5
i=0
for p in PL:
    if p['asset']=='SM_Rubble': p['asset']=('SM_Rubble','SM_RubbleB')[i%2];i+=1
    if p['group']=='court_block' and p['asset'].startswith('SM_Rubble'): p['x']+=SHIFT[p['x']<-900]
# tron 3 bien the tuong: khong canh nhau cung loai, khong thanh chu ky
rv=random.Random(8);W_=[p for p in PL if p['asset']=='SM_Wall'];cnt={'SM_Wall':0,'SM_WallB':0,'SM_WallC':0};done=[]
for p in sorted(W_,key=lambda p:(p['group'],p['z'],p['x'],p['y'])):
    nb=[q['asset'] for q in done if math.hypot(q['x']-p['x'],q['y']-p['y'])<450];c=[a for a in cnt if a not in nb] or list(cnt);m=min(cnt[a] for a in c);p['asset']=rv.choice([a for a in c if cnt[a]<=m+1]);cnt[p['asset']]+=1;done.append(p)
PATH=[(-70,28),(-54,28),(-46,18),(-40,0),(-26,0)];RAD={'SM_RubbleMound':8.0,'SM_MossMound':9.2,'SM_Rock':3.6,'SM_Rubble':4.0,'SM_RubbleB':4.0,'SM_Boulder':1.1};ELL={'SM_RubbleMound':(7.8,6.8),'SM_MossMound':(9.3,6.0)}
GATE=9.25                                                    # vung cong: khong vat va cham nao trong |E|<9,25 truoc cong
def edge(a,x,E,s,yaw):
    X,Y=ELL.get(a,(RAD.get(a,0),)*2);y=math.radians(yaw);return [(x+s*(X*math.cos(t)*math.cos(y)-Y*math.sin(t)*math.sin(y)),E+s*(X*math.cos(t)*math.sin(y)+Y*math.sin(t)*math.cos(y))) for t in [k*math.pi/18 for k in range(36)]]
def pdist(x,E):
    b=1e9
    for (ax,ay),(cx,cy) in zip(PATH,PATH[1:]): dx,dy=cx-ax,cy-ay;t=max(0,min(1,((x-ax)*dx+(E-ay)*dy)/(dx*dx+dy*dy)));b=min(b,math.hypot(x-ax-t*dx,E-ay-t*dy))
    return b
r=random.Random(41);bo=[]
def low(x,E,rr): return min(gz((x+math.cos(q)*rr*k)*100,(E+math.sin(q)*rr*k)*100) for q in [i*math.pi/6 for i in range(12)] for k in (0,.6,1))
def put(a,x,E,s=1.0,yaw=None,group='rubble',sink=0.0,collide=None,z=None):
    """x bac, E dong (m)"""
    yw=r.uniform(-180,180) if yaw is None else yaw;hit=(not(a=='SM_Boulder' and s<.6)) if collide is None else collide;ed=edge(a,x,E,s,yw)
    if min(pdist(*q) for q in ed+[(x,E)])<2.8 or math.hypot(x,E)>47.5 or (hit and any(-46<u<-32 and abs(v)<GATE for u,v in ed)): bo.append((a,round(x,1),round(E,1)));return
    PL.append(dict(asset=a,x=round(x*100,1),y=round(E*100,1),z=round((low(x,E,RAD.get(a,0)*s*.8) if z is None else z)-sink*s,1),yaw=round(yw,2),pitch=0,roll=0,scale=round(s,3),group=group,collide=hit))
# do nat: duoi thap, noi lien thap voi dau tuong vo, duoi thoai ve cong va ve tay
for x,E,s,y in ((-34.4,-25.2,1.05,272),(-34.4,-17.8,.90,90),(-30.2,-20.0,1.08,95),(-32.8,-32.8,.80,88),(-26.6,-37.2,.8,8),(-25.2,-29.8,.75,60)): put('SM_RubbleMound',x,E,s,y,'rubble_west',2)
W=((-38.6,-20.4,1.1),(-40.0,-25.4,.85),(-38.2,-15.4,.85),(-34.6,-13.2,.62),(-36.6,-29.6,.62),(-41.4,-22.0,.55),(-41.0,-17.2,.5),(-28.6,-37.6,.55),(-22,-39.2,.6),(-19.2,-36.9,.72),(-22.4,-24.6,.9),(-37.4,-12.2,.42))
for k,(x,E,s) in enumerate(W): put(('SM_Rubble','SM_RubbleB')[k%2],x,E,s,group='rubble_west',sink=2)
for k,(x,E,s) in enumerate(((-34.5,13.0,.55),(14.5,36.7,.8),(19.5,-36.7,.8),(3.5,-36.7,.7),(31.5,19,1.0),(31.5,-3,1.1),(31.5,-9,1.0),(31.5,-27,.9))): put(('SM_RubbleB','SM_Rubble')[k%2],x,E,s,group='rubble',sink=2)
# go da phu reu thoai ra tu chan thap phai va tuong dong nam (truc dai song song tuong)
for x,E,s,y in ((-36.6,22.6,1.0,86),(-33.6,33.0,1.06,262),(-27.6,37.6,.86,2)): put('SM_MossMound',x,E,s,y,'mound_east',12)
for x,E,s,y in ((-40.9,18.6,.55,20),(-40.2,25.0,.8,140),(-37.8,28.6,.6,250),(-36.6,30.0,.8,60),(-28.2,38.0,1.0,200),(-34.6,15.6,.8,75),(-36.8,14.3,.42,10)): put('SM_Rock',x,E,s,y,'mound_east',10)
k=0
while k<95:                                                  # tang roi: lon gan chan, nho ra xa
    a=r.uniform(math.radians(105),math.radians(322));d=7+abs(r.gauss(0,6.5));x=-31+math.cos(a)*d;E=-20.5+math.sin(a)*d*1.35
    if E>-6.8 or (x>-34 and E>-37.5): continue
    s=max(.22,1.5-.085*d)*r.uniform(.6,1.25);s=min(s,.5) if E>-10.5 else s;k+=1;put('SM_Boulder',x,E,s,group='rubble_west',sink=9)
for _ in range(64): E=r.uniform(6.8,41);x=-34.8-(5.4 if E>14.5 else 0)-abs(r.gauss(0,2.6));put('SM_Boulder',x,E,min(.5 if E<10.5 else 2,max(.22,1.0-.13*(-34.6-x)+(.5 if E>14.5 else 0))*r.uniform(.45,1.1)),group='rubble_east',sink=9)
for _ in range(26):                                          # vun ven san, sat chan tuong
    sd=r.choice((-1,1));put('SM_Boulder',r.uniform(-28.5,-16),sd*r.uniform(10.9,11.6),r.uniform(.16,.30),group='court_bits',sink=9,collide=False)
if os.path.exists(os.path.join(R,'models/moi-truong/fbx/Castle/SM_Ivy.fbx')):
    # z 1200: mat truoc WallBase (cao 3 m -> ti le <=.78); z 1495: mat Wall lui vao 50 cm; hai ben tru cong, chan thap phai day nhat
    B,U=-3252,-3202
    IV=[(B,sd*q,1200,90,k) for sd in (1,-1) for q,k in ((715,.78),(800,.76),(905,.70),(1010,.6))]+[(U,sd*q,1492,90,k) for sd in (1,-1) for q,k in ((705,1.0),(790,.8),(930,.62))]
    IV+=[(-3302,sd*q,1200,90,k) for sd in (1,-1) for q,k in ((540,1.05),(425,.62))]                          # mat tru cong
    IV+=[(-3376,q,1200,90,k) for q,k in ((1665,1.15),(1790,1.45),(1930,1.1),(2090,1.35),(2260,1.0),(2420,1.3))]+[(-2700,1573,1200,0,.0)][:0]
    IV+=[(-3202,2720,1200,90,1.1),(-3202,2880,1200,90,1.35),(-3202,3080,1200,90,1.0),(-3202,3300,1200,90,1.2),(B,1300,1200,90,.78),(B,1450,1200,90,.78),(U,1420,1492,90,1.0),(B,-1330,1200,90,.75),(U,-1260,1492,90,.7),(-2700,-1187,1200,0,.8),(-2100,1187,1200,180,.9),(-2450,1187,1200,180,1.15),(-2330,-1187,1200,0,1.1)]
    for x,y,z,yaw,s in IV: PL.append(dict(asset='SM_Ivy',x=x,y=y,z=z,yaw=yaw,pitch=0,roll=0,scale=s,group='ivy',collide=False))
json.dump(PL,open(os.path.join(R,'models/moi-truong/bo-tri/placements_castle.json'),'w'),indent=1);from collections import Counter;print(len(PL),Counter(p['asset'] for p in PL),'bo',len(bo),bo[:8])
