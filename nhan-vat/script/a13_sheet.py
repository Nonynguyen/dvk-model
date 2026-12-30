import sys
from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1];rows=[r.split('|') for r in sys.argv[2:]]   # nhan|anh|anh...
F=ImageFont.truetype('arial.ttf',22);s=560;S=Image.new('RGB',(s*max(len(r)-1 for r in rows),(s+30)*len(rows)),(25,25,28));d=ImageDraw.Draw(S)
for i,r in enumerate(rows):
    d.text((8,i*(s+30)+3),r[0],font=F,fill=(255,255,255))
    for j,p in enumerate(r[1:]):
        im=Image.open(p).convert('RGB');im.thumbnail((s,s));S.paste(im,(j*s+(s-im.width)//2,i*(s+30)+30))
S.save(out)
