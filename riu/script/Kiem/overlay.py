import sys; sys.path[:0]=['models/riu/script','models/riu/web']; import riu_shape as sh, numpy as np
from PIL import Image, ImageDraw, ImageFilter
K=4; q=np.load('models/riu/tmp/quad.npy'); im=Image.open('models/riu/ref/concept_riu.jpg').convert('RGB'); W,H=im.size
m=Image.new('L',(W*K,H*K)); d=ImageDraw.Draw(m)
for f in q: d.polygon([((x/sh.PX+sh.CX)*K,(sh.CY-z/sh.PX)*K) for x,_,z in f],fill=255)
big=im.resize((W*K,H*K),Image.LANCZOS); g=np.asarray(big.convert('RGB')).min(2); ref=g<222
# lap lo trang ben trong (anh sang tren luoi)
from PIL import ImageDraw as D
r=Image.fromarray((ref*255).astype('uint8')); r=r.filter(ImageFilter.MaxFilter(5)); D.floodfill(r,(0,0),128); ref=np.asarray(r)!=128; ref=np.asarray(Image.fromarray((ref*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
a=np.asarray(m)>0; print('IoU %.3f'%((a&ref).sum()/(a|ref).sum()),'thua %.1f%% thieu %.1f%%'%(100*(a&~ref).sum()/ref.sum(),100*(ref&~a).sum()/ref.sum()))
e=np.asarray(m.filter(ImageFilter.MaxFilter(3)))!=np.asarray(m.filter(ImageFilter.MinFilter(3)))
o=np.asarray(big).copy(); o[e]=(255,40,90); o=Image.fromarray(o)
a1=o.crop((40*K,5*K,240*K,360*K)); b1=o.crop((95*K,380*K,215*K,750*K)); b1=b1.resize((int(b1.width*a1.height/b1.height),a1.height))
c=Image.new('RGB',(a1.width+b1.width+16,a1.height),'white'); c.paste(a1,(0,0)); c.paste(b1,(a1.width+16,0)); c.save('models/riu/web/img/02_chong_vien.png'); print(c.size)
