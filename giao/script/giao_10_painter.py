# -*- coding: utf-8 -*-
"""Dung Giao.spp trong cua so Painter RIENG (mo bang mo_painter_giao.ps1, cong 60055). Khong bao gio noi toi cong 60041.
<python cua SubstancePainterMCP> -B models/giao/script/giao_10_painter.py tao|map|lop|luu|xuat:<thu muc>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, time, os
os.environ['SP_MCP_PORT'] = '60055'; os.environ['SP_MCP_HOST'] = '127.0.0.1'
sys.path.insert(0, DVK+'/pipeline'); import sp91, sp91_layers as L
sp91.R.headers = {**sp91.R.headers, 'X-Giao': '1'}; assert sp91.R.config.port == 60055
R = DVK+'/'; P = R + 'models/giao/painter/'; SPP = P + 'Giao.spp'
KH = dict(thep=(.76, 1.14), den=(.50, 1.25), da=(.75, 1.25), nen=(.75, 1.25), vang=(.90, 1.10))      # khop voi giao_09_mask.py
def m(h, f):
    o = ''
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255; c = c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4; c = min(1, c * f); c = c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055; o += '%02X' % round(c * 255)
    return o
LOP = [('Thep nen', m('53555F', KH['thep'][1]), 1, .36, None), ('Thep loang toi', m('53555F', KH['thep'][0]), 1, .36, 'thep_toi'), ('Thep anh lanh', '33343C', 1, .36, 'thep_lanh'), ('Thep canh mai', 'A9AEBB', 1, .28, 'thep_canh'), ('Thep xuoc', 'B9BDC8', 1, .40, 'thep_xuoc'),
 ('Than den', m('38332F', KH['den'][1]), .75, .46, 'den'), ('Than den loang', m('38332F', KH['den'][0]), .75, .46, 'den_toi'), ('Than den mon canh', '7A6F62', .75, .46, 'den_mon'),
 ('Da quan tay cam', m('2B2322', KH['da'][1]), .05, .66, 'da'), ('Da loang toi', m('2B2322', KH['da'][0]), .05, .66, 'da_toi'), ('Da mon canh', '6A5A50', .05, .66, 'da_mon'),
 ('Nen toi hoa van', m('654A2B', KH['nen'][1]), .85, .62, 'nen'), ('Nen hoa van loang', m('654A2B', KH['nen'][0]), .85, .62, 'nen_toi'),
 ('Vang co', m('C7AF81', KH['vang'][1]), 1, .37, 'vang'), ('Vang loang toi', m('C7AF81', KH['vang'][0]), 1, .29, 'vang_toi'), ('Vang toi trong ranh', '523F27', 1, .63, 'vang_ranh'), ('Vang sang o go', 'E0CDA4', 1, .27, 'vang_go'), ('Vang am', '9A7440', 1, .33, 'vang_loang'),
 ('Gi', '4A2E1B', .25, .78, 'gi'), ('Gi sang', '7A4A28', .25, .78, 'gi_sang'), ('Ban trong khe', '1C1712', .65, .75, 'ban')]
imp = "import substance_painter.textureset as t, substance_painter.resource as r, substance_painter.project as p\n"
dung = lambda: (lambda b: b['path'] and os.path.normcase(os.path.abspath(b['path'])) == os.path.normcase(os.path.abspath(SPP)))(sp91.busy())
def luu(): print('luu', sp91.py(imp + "p.save_as(params['f'],p.ProjectSaveMode.Full)\nresult=[p.file_path(),p.needs_saving()]", f=SPP))
def tao():
    b = sp91.busy(); assert not b['open'], b; assert not os.path.exists(SPP), 'da co Giao.spp'
    sp91.create(R + 'models/giao/fbx/SM_GiaoVong.fbx', 4096); L.wait(lambda: (lambda b: b['open'] and b['edit'] and not b['busy'])(sp91.busy()), 120)
    sp91.py(imp + "s=t.TextureSet.from_name('Giao'); s.set_resolution(t.Resolution(4096,4096)); k=s.get_stack()\nif not k.has_channel(t.ChannelType.AO): k.add_channel(t.ChannelType.AO,t.ChannelFormat.L8)"); print(sp91.sets())
    f = [P + 'mask/m_%s.png' % k for *_, k in LOP if k]; print(len(f), sp91.py(imp + "result=len([r.import_project_resource(x,r.Usage.TEXTURE,name=x.split('/')[-1][:-4]) for x in params['f']])", f=f)); luu()
def mp(v='1'):
    assert dung(); print(sp91.py(imp + """s=t.TextureSet.from_name('Giao'); out={}
for u,f in params['d'].items():
    x=r.import_project_resource(params['p']+f+'.png',r.Usage.TEXTURE,name=f+'_'+params['v']); s.set_mesh_map_resource(getattr(t.MeshMapUsage,u),x.identifier()); out[u]=str(s.get_mesh_map_resource(getattr(t.MeshMapUsage,u)))
result=out""", d=dict(Normal='Giao_N', AO='Giao_AO', Curvature='Giao_Curv', Position='Giao_Pos', ID='Giao_ID'), p=P + 'mesh/', v=v)); luu()
def lop():
    assert dung(); L.edition(); L.use_set('Giao')
    for n, c, me, ro, k in LOP:
        o = [x for x in L.layers('Giao') if x['name'] == n]
        if o and (not k or o[0]['hasMask']): continue
        t = time.time()
        if not o: L.layer(n, c, me, ro)
        assert L.selected()['name'] == n, L.selected()['name']
        for _ in range(4 if k else 0):
            if L.selected()['hasMask']: break
            try: L._menu('addMask', 'Add bitmap mask'); L._pick('m_' + k); L.wait(lambda: L.selected()['hasMask']); break
            except Exception as e: print('  thu lai', n, type(e).__name__, e, flush=True); L.close_popup(); L.idle()
        print(n, round(time.time() - t, 1), flush=True)
    ls = L.layers('Giao'); have = {x['name']: x for x in ls}; bad = [n for n, *_, k in LOP if n not in have or (k and not have[n]['hasMask'])]; print('thieu', bad, 'tong', len(ls), 'thu tu', [x['name'] for x in ls]); luu(); assert not bad
def xuat(d='models/giao/tmp/xuat_sp'):
    assert dung(); os.makedirs(R + d, exist_ok=True); print(sp91.export(R + d + '/', ['Giao'], 12))
if __name__ == '__main__':
    print('PID', sp91.py("import os\nresult=os.getpid()"))
    for a in sys.argv[1:]: (lambda q: {'tao': tao, 'map': mp, 'lop': lop, 'xuat': xuat, 'luu': luu}[q[0]](*q[1:]))(a.split(':')); print(a, sp91.busy(), flush=True)
