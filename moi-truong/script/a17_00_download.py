"""Tai anh CC0 cho track Thanh (Poly Haven, ambientCG). Chi anh; zip chi lay jpg/png. Ghi sources.csv."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import urllib.request as U, json, os, csv, io, zipfile, datetime
from concurrent.futures import ThreadPoolExecutor
R=DVK;D=os.path.join(R,'models/moi-truong/nguon/Castle/download')
def get(u): return U.urlopen(U.Request(u,headers={'User-Agent':'texture-fetch/1.0'}),timeout=90).read()
PH=['rock_boulder_dry','rock_face_03','rock_08','seaside_rock','worn_rock_natural_01']
ACG=[]
def ph(n):
    d=json.loads(get(f'https://api.polyhaven.com/files/{n}'));o=os.path.join(D,n);os.makedirs(o,exist_ok=True)
    for k,t in (('Diffuse','diff'),('Displacement','disp'),('Rough','rough')):
        if k not in d: print(n,'thieu',k,list(d));continue
        f=d[k]['2k'];e=f.get('png' if t=='disp' else 'jpg') or f['jpg'];p=os.path.join(o,f'{n}_{t}.'+e['url'].rsplit('.',1)[1])
        if not os.path.exists(p): open(p,'wb').write(get(e['url']))
    return n,f'https://polyhaven.com/a/{n}'
def ac(n):
    o=os.path.join(D,n)
    if not os.path.isdir(o):
        z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n}_2K-JPG.zip')));os.makedirs(o)
        for m in z.namelist():
            b=os.path.basename(m)
            if b.lower().endswith(('.jpg','.png')): open(os.path.join(o,b),'wb').write(z.read(m))
    return n,f'https://ambientcg.com/view?id={n}'
with ThreadPoolExecutor(5) as ex: rows=list(ex.map(ph,PH))+list(ex.map(ac,ACG))
with open(os.path.join(R,'kit','reports','A17','01','sources.csv'),'w',newline='',encoding='utf8') as f:
    w=csv.writer(f);w.writerow(['ten','url','giay_phep','ngay']);[w.writerow([n,u,'CC0 1.0',datetime.date.today()]) for n,u in rows]
for r,_,fs in os.walk(D):
    for x in fs: print(os.path.relpath(os.path.join(r,x),D),os.path.getsize(os.path.join(r,x))//1024,'KB')
