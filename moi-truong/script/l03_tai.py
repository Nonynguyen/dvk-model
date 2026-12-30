# -*- coding: utf-8 -*-
"""L03: tải ảnh nguồn CC0 (Poly Haven, ambientCG) cho 12 bộ vật liệu làng. python -I l03_tai.py
Chỉ lấy ảnh, mỗi nguồn một thư mục trong models/moi-truong/nguon/Village/download. Ghi NGUON.md."""
import os, io, json, zipfile, datetime, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
D = DVK+'/models/moi-truong/nguon/Village/download'
# nguồn: bộ dùng tới
PH = dict(rustic_stone_wall='Da', medieval_red_brick='Gach', clay_plaster='Vach', rough_wood='GoDam, GoChay', weathered_planks='VanGo', thatch_roof_angled='Rom', rusty_metal_04='Sat', rust_coarse_01='Sat, Ngoi',
          cobblestone_floor_08='DaLat', burned_ground_01='BunTro', brown_mud_dry='BunTro, DaLat, Vach')
AC = dict(ThatchedRoof001A='Rom')
def get(u): return U.urlopen(U.Request(u, headers={'User-Agent': 'texture-fetch/1.0'}), timeout=120).read()
def ph(n):
    o = D+'/'+n; os.makedirs(o, exist_ok=True); d = json.loads(get('https://api.polyhaven.com/files/'+n))
    for k, t in (('Diffuse', 'diff'), ('nor_dx', 'nor_dx'), ('Rough', 'rough'), ('AO', 'ao'), ('Displacement', 'disp')):
        if k not in d: print(n, 'thiếu', k, list(d)); continue
        f = d[k]['2k']; e = (f.get('png') if t == 'disp' else None) or f.get('jpg') or f['png']; p = '%s/%s_%s.%s' % (o, n, t, e['url'].rsplit('.', 1)[1])
        if not os.path.exists(p):
            b = get(e['url']); open(p, 'wb').write(b)
    return n, 'https://polyhaven.com/a/'+n, PH[n]
def ac(n):
    o = D+'/'+n
    if not os.path.isdir(o):
        z = zipfile.ZipFile(io.BytesIO(get('https://ambientcg.com/get?file=%s_2K-JPG.zip' % n))); os.makedirs(o)
        for m in z.namelist():
            b = os.path.basename(m)
            if b.lower().endswith(('.jpg', '.png')): open(o+'/'+b, 'wb').write(z.read(m))
    return n, 'https://ambientcg.com/view?id='+n, AC[n]
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as ex: r = list(ex.map(ph, PH))+list(ex.map(ac, AC))
    with open(DVK+'/models/moi-truong/nguon/Village/NGUON.md', 'w', encoding='utf-8') as f:
        f.write('# Nguồn ảnh của 12 bộ vật liệu làng\n\nTất cả CC0 1.0. Tải %s bằng `models/moi-truong/script/l03_tai.py`, bản 2K.\n\n| Tên | Địa chỉ | Giấy phép | Dùng cho |\n|---|---|---|---|\n' % datetime.date.today())
        for n, u, b in r: f.write('| %s | %s | CC0 1.0 | %s |\n' % (n, u, b))
        f.write('| worn_rock_natural_01, seaside_rock | https://polyhaven.com/a/worn_rock_natural_01, https://polyhaven.com/a/seaside_rock | CC0 1.0 | Ngoi, NgoiDa (dùng lại ảnh đã tải ở nguon/Castle/download) |\n')
    for q, _, fs in os.walk(D):
        for x in fs: print(os.path.relpath(q+'/'+x, D), os.path.getsize(q+'/'+x)//1024, 'KB')
