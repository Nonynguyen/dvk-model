# -*- coding: utf-8 -*-
"""Dung Riu.spp trong Painter 9.1.1 dang mo (--enable-remote-scripting). Dung lai cau noi sp91 cua du an kiem.
<python cua SubstancePainterMCP> -B riu_07_painter.py tao|lop|map|xuat"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, time, os
sys.path.insert(0, DVK+'/pipeline'); import sp91, sp91_layers as L
R = DVK+'/'; P = R + 'models/riu/painter/'; SPP = P + 'Riu.spp'
LOP = [('Thep nen', '94805E', 1, .27, None), ('Thep loang toi', '837052', 1, .33, 'thep_toi'), ('Thep anh lam', '93897A', 1, .25, 'thep_lanh'), ('Thep xuoc', 'A8956F', 1, .24, 'xuoc'), ('Thep canh mai', 'E6D6B2', 1, .20, 'canh_sang'),
 ('Vang co', 'C7AF81', 1, .33, 'vang'), ('Vang loang', '9A7440', 1, .40, 'vang_loang'), ('Vang toi trong ranh', '523F27', 1, .62, 'vang_ranh'), ('Vang sang o go', 'E4D2A8', 1, .26, 'vang_go'), ('Nen toi hoa van', '2E231A', .85, .62, 'nen'),
 ('Men lam', '1F2A78', .6, .25, 'lam'), ('Men lam sang', '3F50AE', .65, .22, 'lam_sang'), ('Men lam toi', '10143A', .5, .38, 'lam_toi'),
 ('Son den', '0E0F15', .3, .28, 'den'), ('Da quan can', '111016', 0, .58, 'da_can'), ('Van chim', '292B37', .6, .30, 'van_chim'), ('Son den mon canh', '4A4D5C', .7, .32, 'den_mon'),
 ('Ngoc luc', '1F7F70', .4, .24, 'ngoc'), ('Ngoc luc toi', '0C3A36', .3, .42, 'ngoc_toi'), ('Kham bac lam', 'CDD6EE', .8, .26, 'kham_bac'), ('Kham bac toi', '4A5680', .7, .42, 'kham_toi'),
 ('Da quy', '0B179C', .1, .05, 'da_quy'), ('Da quy sang', '6C8CFF', .1, .05, 'da_quy_sang'), ('Gi nhe', '5A3820', .25, .78, 'gi'), ('Ban trong khe', '1C1712', .5, .75, 'ban')]
imp = "import substance_painter.textureset as t, substance_painter.resource as r, substance_painter.project as p\n"
def luu(): print('luu', sp91.py(imp + "p.save_as(params['f'],p.ProjectSaveMode.Full)\nresult=p.file_path()", f=SPP))
def tao():
    b = sp91.busy(); assert not b['open'], b; assert not os.path.exists(SPP), 'da co Riu.spp'
    sp91.create(R + 'models/riu/fbx/SM_RiuVong.fbx', 4096); L.wait(lambda: (lambda b: b['open'] and b['edit'] and not b['busy'])(sp91.busy()), 120)
    print(sp91.sets()); sp91.py(imp + "s=t.TextureSet.from_name('Riu'); s.set_resolution(t.Resolution(4096,4096)); k=s.get_stack()\nif not k.has_channel(t.ChannelType.AO): k.add_channel(t.ChannelType.AO,t.ChannelFormat.L8)")
    f = [P + 'mask/m_%s.png' % m for *_, m in LOP if m]; print(len(f), sp91.py(imp + "result=len([r.import_project_resource(x,r.Usage.TEXTURE,name=x.split('/')[-1][:-4]) for x in params['f']])", f=f)); luu()
def lop():
    assert sp91.busy()['path'] == SPP; L.edition(); L.use_set('Riu')
    for n, c, m, r, k in LOP:
        o = [x for x in L.layers('Riu') if x['name'] == n]
        if o and (not k or o[0]['hasMask']): continue
        t = time.time()
        if not o: L.layer(n, c, m, r)
        assert L.selected()['name'] == n, L.selected()['name']
        for lan in range(4 if k else 0):                 # hop chon tai nguyen doi khi bat cham mot nhip
            if L.selected()['hasMask']: break
            try: L._menu('addMask', 'Add bitmap mask'); L._pick('m_' + k); L.wait(lambda: L.selected()['hasMask']); break
            except Exception as e: print('  thu lai', n, type(e).__name__, flush=True); L.close_popup(); L.idle()
        print(n, round(time.time() - t, 1), flush=True)
    have = {x['name']: x for x in L.layers('Riu')}; bad = [n for n, *_, k in LOP if n not in have or (k and not have[n]['hasMask'])]; print('thieu', bad, 'tong', len(have)); luu(); sys.exit(bool(bad))
def mp(v='1'):
    print(sp91.py(imp + """s=t.TextureSet.from_name('Riu'); out={}
for u,f in params['d'].items():
    x=r.import_project_resource(params['p']+f+'.png',r.Usage.TEXTURE,name=f+'_'+params['v']); s.set_mesh_map_resource(getattr(t.MeshMapUsage,u),x.identifier()); out[u]=str(s.get_mesh_map_resource(getattr(t.MeshMapUsage,u)))
result=out""", d=dict(Normal='Riu_N', AO='Riu_AO', Curvature='Riu_Curv', Position='Riu_Pos', ID='Riu_ID'), p=P + 'mesh/', v=v)); luu()
def xuat():
    assert sp91.busy()['path'] == SPP; print(sp91.export(R + 'models/riu/textures/', ['Riu'], 12))
if __name__ == '__main__':
    for a in sys.argv[1:]: (lambda q: {'tao': tao, 'lop': lop, 'map': mp, 'xuat': xuat}[q[0]](*q[1:]))(a.split(':')); print(a, sp91.busy(), flush=True)
