"""a12_skin_00_src.py : thu map bake 8K về 4096 vào src/ (chạy trong thư mục tạm)"""
from PIL import Image;import numpy as np;Image.MAX_IMAGE_PIXELS=None
B='E:/Model/Ghostblade fix new/02_GEO/Bake/Map/Body/'
import os;os.makedirs("src",exist_ok=True)
for s in('head','body1'):
    for k in('normal','ao','curve','thickness','position','normalobj','objid'):
        im=Image.open(f'{B}body_{s}_{k}.png');print(s,k,im.size,im.mode,flush=True)
        if im.size[0]!=4096:
            im=im.convert('RGB') if im.mode in('RGBA','P') else im
            im=im.resize((4096,4096),Image.BOX)
        im.save(f'src/{s}_{k}.png',compress_level=1)
