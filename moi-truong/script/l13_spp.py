# -*- coding: utf-8 -*-
"""L13: dựng dự án Painter 9.1.1 cho một bộ, bằng cách điều khiển giao diện của Painter (API Python bản này không có lớp).
DVK_TAM=<tạm> <python của SubstancePainterMCP> -B l13_spp.py <bộ> <tao|bake|lop|xuat|dong>
tao : tạo dự án từ <TAM>/<bộ>_low.fbx, bake từ <bộ>_high.fbx theo tên mảnh, lưu painter/Lang_Hero<bộ>.spp (không đè tệp có sẵn)
lop : dựng các lớp trong bảng LOP; xuat: ghi T_LangHero<bộ>_BC/_N/_ORM"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import l13_bo as B
sys.path.insert(0, B.DVK+'/pipeline'); import sp91, sp91_layers as L
from substance_painter_mcp.client import PainterConnectionError as MAT_NOI
BO, VIEC = sys.argv[1:3]; TS = 'LangHero'+BO; SPP = B.MT+'painter/Lang_Hero%s.spp' % BO; KE = B.TAM+'kenh/'+BO+'_'
def tt(): return sp91.busy()
def cho(t=240): L.wait(lambda: (lambda b: b['open'] and b['edit'] and not b['busy'])(tt()), t)
# ------------------------------------------------------------ thao tác giao diện còn thiếu trong sp91_layers
DS = """p=QtWidgets.QApplication.activePopupWidget()
c=[(v,v.model().index(i,0,v.rootIndex())) for v in (p.findChildren(QtWidgets.QListView) if p else []) if v.model() for i in range(v.model().rowCount(v.rootIndex())) if str(v.model().index(i,0,v.rootIndex()).data())==params["n"]]
"""
def chon(n):
    L.wait(lambda: L.q('p=QtWidgets.QApplication.activePopupWidget()\nresult=bool(p and p.findChildren(QtWidgets.QLineEdit))')); L.q('p=QtWidgets.QApplication.activePopupWidget();e=p.findChildren(QtWidgets.QLineEdit)[0]\nbase=" ".join(x for x in e.text().split() if x.startswith("u:"));e.setText((base+" "+params["n"]).strip()+" ")', n=n)
    L.wait(lambda: L.q(DS+'result=bool(c)', n=n)); L.fire(DS+'v,i=c[0];v.scrollTo(i);r=v.visualRect(i).center();vp=v.viewport()\nlater(lambda:press(vp,r))', n=n); time.sleep(.5); L.idle()
def o_anh(khung, tieu, res):
    """đặt ảnh vào một ô tài nguyên: khung = SourceParametersView (kênh của lớp fill) hoặc GeneratorView (ảnh vào của generator)"""
    L.fire('''for z in [x for x in dock("Tool").findChildren(QtWidgets.QWidget) if x.metaObject().className()=="Alg::DropZoneWidget" and x.objectName()=="source" and x.isVisible()]:
    q=z.parent();ok=False
    while q is not None and q is not dock("Tool"):
        if q.objectName()==params["g"] or q.metaObject().className().endswith(params["g"]): ok=True
        q=q.parent()
    t=[l.text().replace("<b>","").replace("</b>","") for l in A("dropzone_title",z)]
    if ok and t and t[0]==params["k"]: later(lambda z=z:press(z,QtCore.QPoint(120,z.height()//2)));break''', g=khung, k=tieu); chon(res)
def thu(f, *a, lan=3):
    """hộp chọn của Painter thỉnh thoảng tự đóng khi mất tiêu điểm: đóng hẳn rồi mở lại"""
    for i in range(lan):
        try: return f(*a)
        except (TimeoutError, MAT_NOI):
            if i == lan-1: raise
            L.close_popup(); time.sleep(1); print('    thu lai', a, flush=True)
def fill_anh(kenh):
    for k, r in kenh.items(): thu(o_anh, 'SourceParametersView', k, r)
def gen(ten, so, anh=None):
    """thêm generator vào mask đang chọn rồi đặt tham số theo id; đọc lại để chắc đã ăn"""
    L.add_effect('Add generator'); time.sleep(.3); thu(L.pick_generator, ten); time.sleep(.3)
    for k, r in (anh or {}).items(): thu(o_anh, 'GeneratorView', k, r)
    r = L.q('''g=A("GeneratorView",dock("Tool"))[0];out={}
for n,v in params["v"].items():
    s=[x for x in A(n,g) if x.metaObject().className().startswith("Alg::")]
    if not s: out[n]=None;continue
    s=s[0];c=s.metaObject().className()
    if c=="Alg::Slider": e=A("value",s)[0];e.setFocus();e.setText(str(v));e.editingFinished.emit();e.returnPressed.emit();out[n]=e.text()
    elif c=="Alg::BoolWidget":
        b=s.findChildren(QtWidgets.QToolButton)[0]
        if (b.text()=="True")!=bool(v): b.click()
        out[n]=b.text()
    elif c=="Alg::EnumComboBox": i=s.findText(v);s.setCurrentIndex(i);s.activated[int].emit(i);out[n]=s.currentText()
    else: out[n]=c
result=out''', v=so); L.idle(); sai = [(k, so[k], r.get(k)) for k in so if r.get(k) is None or (isinstance(so[k], (int, float)) and not isinstance(so[k], bool) and abs(float(r[k])-so[k]) > .011) or (isinstance(so[k], str) and r[k] != so[k]) or (isinstance(so[k], bool) and r[k] != str(so[k]))]
    if sai: raise RuntimeError(sai)
NUT = '''s=[x for x in dock("LayersStackView").findChildren(QtWidgets.QWidget) if x.isVisible() and x.metaObject().className()=="%s"]
def goc(b,k):
    p=b
    while p is not None:
        if p.metaObject().className()==k: return p
        p=p.parent()
'''
def nut_tren(loai, ten):
    """nút blendingMode|opacity của lớp trên cùng (lop) hoặc của hiệu ứng mask đầu tiên (hieu_ung). Lớp mới luôn nằm trên cùng."""
    return '''B_=[b for b in A("%s",dock("LayersStackView")) if b.isVisible()]
def trong(b):
    p=b.parent()
    while p is not None:
        if p.objectName()=="actionsFrame": return True
        if p.objectName()=="LayerView": return False
        p=p.parent()
    return False
B_=sorted([b for b in B_ if trong(b)==%s],key=lambda b:b.mapToGlobal(QtCore.QPoint(0,0)).y());b=B_[0]
''' % (ten, loai == 'hieu_ung')
def tron(loai, kieu):
    ngan = L.q(nut_tren(loai, 'blendingMode')+'m=b.menu();m.aboutToShow.emit();a=[x for x in m.actions() if x.text()==params["t"]][0];later(a.trigger);result=b.text()', t=kieu); time.sleep(.4); L.idle(); r = L.q(nut_tren(loai, 'blendingMode')+'result=b.text()')
    if r == ngan and kieu != 'Normal': raise RuntimeError(('blend', kieu, r))
def mo_do(loai, v):
    L.q(nut_tren(loai, 'opacity')+'m=b.menu();m.aboutToShow.emit();e=[x for x in m.findChildren(QtWidgets.QLineEdit) if x.objectName()=="value"][0];e.setFocus();e.setText(str(params["v"]));e.editingFinished.emit();e.returnPressed.emit();result=e.text()', v=v); time.sleep(.3); L.idle(); r = L.q(nut_tren(loai, 'opacity')+'result=b.text()')
    if abs(float(r)-v) > 1.1: raise RuntimeError(('opacity', v, r))
def tat_kenh(ds):
    """tắt kênh không dùng của lớp fill đang chọn (nút tên kênh ở khung Material)"""
    r = L.q('''t=dock("Tool");out=[]
for b in t.findChildren(QtWidgets.QAbstractButton):
    if b.isCheckable() and b.isVisible() and b.text().lower() in params["d"] and b.isChecked(): b.click();out.append(b.text().lower())
result=out''', d=ds); L.idle(); return r
def lop(ten, mau=None, metal=None, ro=None, cao=None, anh=None, mask=None, g=None, mo=100, kieu=None, gkieu='Multiply'):
    """một lớp fill: màu hoặc ảnh; mask ảnh (vùng) nhân với generator của Painter"""
    while B.khoa(): time.sleep(3)      # đang đo tốc độ: Painter cũng dùng card, nên chờ
    t = time.time(); L.add_fill(); tat = [k for k, v in (('metal', metal), ('rough', ro), ('height', cao)) if v is None and not (anh and {'metal': 'Metallic', 'rough': 'Roughness', 'height': 'Height'}[k] in anh)]+([] if anh and 'Normal' in anh else ['nrm'])+([] if mau or (anh and 'Base color' in anh) else ['color']); tat_kenh(tat); v = {k: x for k, x in (('Metallic', metal), ('Roughness', ro), ('Height', cao)) if x is not None}
    if v: L.set_values(v)
    if mau: L.set_base_color(mau)
    if anh: fill_anh(anh)
    L.rename(ten)
    if mask: L._menu('addMask', 'Add bitmap mask'); thu(chon, mask, lan=1); L.wait(lambda: L.selected()['hasMask'])
    elif g: L.add_mask('white')
    for i, (gt, so, ga) in enumerate(g or []):
        gen(gt, so, ga); tron('hieu_ung', gkieu if i == 0 else 'Multiply')
    if kieu: tron('lop', kieu)
    if mo != 100: mo_do('lop', mo)
    print('  lop %-22s %.1fs tat %s' % (ten, time.time()-t, ','.join(tat)), flush=True)
def tao():
    if os.path.exists(SPP): sys.exit('da co '+SPP)
    b = tt()
    if b['open']: sys.exit('DUNG, Painter dang mo du an: %s' % b)
    sp91.create(B.TAM+BO+'_low.fbx', 2048); cho(); print(sp91.sets()); print('luu', sp91.save_as(SPP)); bake()
def bake():
    # khoảng cách tia tính theo đường chéo hộp bao cả cảnh
    import numpy as np
    Z = np.load(B.TAM+BO+'.npz'); V = Z['V']; n = len(B.BO[BO]); k = np.ptp(V, axis=0); k[1] += 3.2*(n-1); d = float(np.linalg.norm(k)); r = {'Thuyen': .03}.get(BO, .014)/d; t = time.time()
    print('bake', sp91.bake(TS, B.TAM+BO+'_high.fbx', 11, maps=('Normal', 'WorldSpaceNormal', 'AO', 'Curvature', 'Position'), match_by_name=True, front=r, rear=r, timeout=900), 'tia %.5f' % r, round(time.time()-t), 's'); cho(); print('luu', sp91.save_as(SPP))
def nhap():
    f = [KE+x[len(BO)+1:] for x in sorted(os.listdir(B.TAM+'kenh')) if x.startswith(BO+'_') and x.endswith('.png') and ('_m_' in x or '_nen_' in x or '_than_' in x)]
    # mỗi lần nhập một hậu tố mới, để hộp chọn không lấy nhầm ảnh cũ cùng tên
    co = sp91.py("import substance_painter.resource as r\nresult=[x.identifier().name for x in r.search(params['b'])]", b=BO+'_'); v = '_v%d' % (max([int(x.rsplit('_v', 1)[1]) for x in co if '_v' in x and x.rsplit('_v', 1)[1].isdigit()], default=0)+1)
    r = sp91.py('''import substance_painter.resource as r
result=[r.import_project_resource(p,r.Usage.TEXTURE,name=p.split('/')[-1][:-4]+params['v']).identifier().name for p in params['f']]''', f=f, v=v); print('nhap', len(r), v); return {x[len(BO)+1:-len(v)]: x for x in r}
def xoa():
    """xóa các lớp do chính script này dựng (dự án của L13), để dựng lại"""
    while True:
        n = L._count()
        if n <= 1: break
        L.fire('later(A("deleteLayer")[0].click)')
        try: L.wait(lambda: L._count() < n, 6)
        except TimeoutError: chon_lop_tren()
        L.idle()
def chon_lop_tren(): L.fire('''z=sorted([x for x in A("name",dock("LayersStackView")) if x.isVisible()],key=lambda b:b.mapToGlobal(QtCore.QPoint(0,0)).y())[0]
later(lambda:press(z,z.rect().center()))'''); time.sleep(.5)
def xuat(out=None):
    out = out or B.MT+'textures/Village'; print(sp91.export(out, [TS]))
if __name__ == '__main__':
    if VIEC == 'tao': tao()
    elif VIEC == 'bake': bake()
    elif VIEC == 'mo': sp91.py("import substance_painter.project as p\nassert not p.is_open()\np.open(params['p'])", p=SPP); cho()
    elif VIEC == 'dong':
        b = tt()
        if b['open'] and b['path'] != SPP: sys.exit('khong phai du an cua minh: %s' % b)
        if b['dirty']: sys.exit('chua luu')
        sp91.py('import substance_painter.project as p\np.close()')
    elif VIEC == 'lop':
        assert tt()['path'] == SPP, tt(); import l13_lop; co = nhap(); L.edition(); L.use_set(TS); xoa(); l13_lop.dung(BO, co, lop); print('luu', sp91.save_as(SPP))
    if VIEC in ('xuat', 'lop'): xuat()
    print(tt())
