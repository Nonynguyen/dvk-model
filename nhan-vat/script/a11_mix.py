import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import numpy as np,cv2
T=DVK+'/models/nhan-vat/nguon/Armor/';r=lambda n:cv2.imdecode(np.fromfile(T+n+'.png','u1'),0).astype('f4')/255
w=lambda n,a:cv2.imencode('.png',(np.clip(a,0,1)*255).astype('u1'))[1].tofile(T+n+'.png')
for s in('ArmorUpper','ArmorLower','Cloth'):
    g=r(s+'_gold');s2=cv2.GaussianBlur(g,(0,0),2.2);w(s+'_goldrec',g*np.clip((1-s2)*1.1+r(s+'_dirt')*.6-.12,0,1));w(s+'_goldhi',g*np.clip(r(s+'_edge')*.9+np.clip((s2-.72)/.28,0,1)*.35*r(s+'_fine'),0,1))
g=r('Cloth_grad');u=r('Cloth_upper');w('Cloth_lilac',np.clip((g-.5)/.5,0,1)**1.4*(1-u));w('Cloth_uppale',u*np.clip((g-.45)/.55,0,1)**1.7*.8);w('Cloth_top',np.clip((.4-g)/.4,0,1)*(1-u)*.6);w('Cloth_fold',r('Cloth_dirt')*.55);w('Cloth_soft',r('Cloth_var')*.22*(1-.9*u));w('Cloth_lace2',r('Cloth_lace')*(.42+.18*(1-u)))
for s in('ArmorUpper','ArmorLower'):w(s+'_dirt2',r(s+'_dirt')*.72)
for s in('ArmorUpper','ArmorLower','PK'):w(s+'_fine2',r(s+'_fine')*.6);w(s+'_var2',r(s+'_var')*.75)
