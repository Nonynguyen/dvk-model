# -*- coding: utf-8 -*-
"""L13: ảnh so sánh cũ (trái) và mới (phải), cùng đèn, cùng máy ảnh. blender -b --factory-startup -t 6 -P l13_xem.py -- <món ...>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ARG = sys.argv[sys.argv.index('--')+1:]; sys.argv = sys.argv[:sys.argv.index('--')+1]+['x']
import l13_bo as B, l08_xem as X
from l08_xem import *
TX_ = X.TX
def nhap2(f, hero):
    cu = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); r = None
    for o in [o for o in bpy.data.objects if o not in cu]:
        if o.type == 'MESH' and not o.name.startswith('UCX') and r is None: me = o.data; me.transform(o.matrix_world); r = me
        bpy.data.objects.remove(o)
    r.color_attributes[0].name = 'Col'
    for i, m in enumerate(r.materials): r.materials[i] = X.vat_lieu(m.name.split('.')[0])
    return r
def canh(m, f, w=1700, h=1000):
    don(); troi(1.1, 4.2, (52, 0, 118)); mat_phang(40, 0 if m not in ('BienHieu',) else -1.2, 'M_LangBunTro'); cu = nhap2(B.MT+'fbx/VillageProps/%s.fbx' % B.ten(m), 0); moi = nhap2(B.FBX+B.ten(m)+'.fbx', 1); V = np.array([v.co for v in cu.vertices]); lo, hi = V.min(0), V.max(0); c = (lo+hi)/2; R = np.linalg.norm(hi-lo)/2; q = {'BienHieu': 60, 'Thuyen': 40, 'YenNgua': 50, 'KhienVo': 20, 'GheNguyen': 35, 'BanTho': 25, 'De': 40}.get(m, 32); sp = R*1.02
    for i, me in enumerate((cu, moi)): o = bpy.data.objects.new('o%d' % i, me); bpy.context.scene.collection.objects.link(o); a = math.radians(q); o.rotation_euler = (0, 0, a); C = np.array([c[0]*math.cos(a)-c[1]*math.sin(a), c[0]*math.sin(a)+c[1]*math.cos(a)]); o.location = (-C[0], (-sp if i == 0 else sp)-C[1], 0)
    k = {'KhienVo': 1.5, 'Ban': .8, 'GheNguyen': .7}.get(m, .55); d = R*4.6; may((d*math.cos(k*.8), 0, c[2]+d*math.sin(k*.8)), (0, 0, c[2]), 50); den((R*3, -R*3, c[2]+R*3), 25*R*R, R*2); chup(f, w, h, 48)
def tong(bo):
    """ảnh tổng một bộ: bản mới đứng thành hàng"""
    don(); troi(1.1, 4.2, (52, 0, 118)); mat_phang(60, 0, 'M_LangBunTro'); y = 0; cao = 0; goc = {'BienHieu': 65, 'Thuyen': 205, 'YenNgua': 50, 'KhienVo': 20, 'BanTho': 20, 'De': 40}
    for m in B.BO[bo]:
        me = nhap2(B.FBX+B.ten(m)+'.fbx', 1); o = bpy.data.objects.new(m, me); bpy.context.scene.collection.objects.link(o); a = math.radians(goc.get(m, 32)); V = np.array([v.co for v in me.vertices])@xoay(0, 55 if m == 'KhienVo' else 0, 0).T@xoay(0, 0, math.degrees(a)).T; o.rotation_euler = Matrix((xoay(0, 0, math.degrees(a))@xoay(0, 55 if m == 'KhienVo' else 0, 0)).tolist()).to_euler(); lo, hi = V.min(0), V.max(0); o.location = (-(lo[0]+hi[0])/2, y-lo[1], -lo[2] if m in ('BienHieu', 'KhienVo') else 0); y += hi[1]-lo[1]+.22; cao = max(cao, hi[2]-lo[2])
    y -= .22; d = y*(1.45 if bo != 'Thuyen' else 1.75); may((d*.93, y/2, cao*.4+d*.36), (0, y/2, cao*.38), 50); den((3, y*.2, 3.5), 90*max(1, y/3)**2, 2.5); chup(B.BC+'anh/bo_%s.jpg' % bo, 2000, 1000, 48)
for m in ARG: tong(m) if m in B.BO else canh(m, B.BC+'anh/%s.jpg' % m)
