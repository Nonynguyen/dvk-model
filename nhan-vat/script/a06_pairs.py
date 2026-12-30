"""bake_pairs.csv: each LOW mesh -> its baked low -> the HIGH object whose vertices are closest (same space, mm in the 1.7 m character)."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys,glob,os,csv,json,collections,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0,DVK+'/models/nhan-vat/script');import a06_fbxpts as F
B='E:/Model/Ghostblade fix new/02_GEO/Bake/';O=DVK+'/kit/reports/A06/01/'
cmp=json.load(open(O+'uv_verify.json',encoding='utf8'))['baked_low'];sets={r['object_v003']:r['set'] for r in csv.DictReader(open(O+'uv_slots.csv',encoding='utf-8-sig'))}
low={(os.path.basename(f),n):v for f in glob.glob(B+'Low/*.fbx') for n,c,v in F.read(f,10**9)}
fs=[f for f in glob.glob(B+'High/**/*.fbx',recursive=True) if 'body.fbx' not in f and 'nail' not in f and os.path.basename(f)!='body high.fbx'];H=[]
with ThreadPoolExecutor(3) as ex:
    for f,r in zip(fs,ex.map(lambda f:F.read(f,250000),fs)):H+=[(os.path.relpath(f,B+'High').replace('\\','/'),n,c,cKDTree(v),v.min(0),v.max(0)) for n,c,v in r]
print('HIGH objects',len(H));rows=[];by={os.path.splitext(k[0])[0]+'/'+k[1]:k for k in low}
def one(q):
    q=q[::max(1,len(q)//800)];best=[]
    for f,n,c,t,a,b in H:
        if (np.median(q,0)>b+.002).any() or (np.median(q,0)<a-.002).any():continue
        d=t.query(q)[0]*1e4;best.append((float(np.median(d)),float(np.percentile(d,95)),f,n,c))
    return sorted(best)[:2]
names=[(r[0],(r[3],r[4])) for r in cmp]
for n,k in names+[(x,None) for x in sets if x.startswith('chain')]:
    if n in('body_low1','eyes'):rows.append([n,sets[n],'','','','','','','A12 kiem rieng (UV khac ban low da bake)']);continue
    if k is None:
        c=[x for x in low if x[0].startswith('PK') and x[1].replace('.','_').lower()==n.lower()];k=c[0] if c else None
    if k and k not in low:
        import re
        z=(k[0],re.sub(r'\.\d{3}$','',k[1]));k=z if z in low else k
    if k and k not in low:print('NO LOW',n,k)
    r=one(low[k]) if k in low else []
    if n=='giap_xich':how='normal van xich tao bang a11_chain_normal.py'
    elif r and r[0][0]<3:how='dung lai bake co san'
    elif n.startswith('chain'):how='bake PK co san dung chung (UV xich lap co y)'
    else:how='NGOAI LE: khong thay high sat be mat, dung bake co san, xem bang mat'
    rows.append([n,sets[n],'/'.join(k) if k else '',*( [r[0][2],r[0][3],r[0][4],round(r[0][0],2),round(r[0][1],2)] if r else ['']*5),how])
with open(O+'bake_pairs.csv','w',newline='',encoding='utf-8-sig') as h:csv.writer(h).writerows([['low','set','low_da_bake','file_high','object_high','dinh_high','lech_mm_median','lech_mm_p95','nguon_bake']]+rows)
for r in rows:print(' | '.join(map(str,[r[0],r[1],r[4],r[5],r[6],r[7],r[8][:28]])))
