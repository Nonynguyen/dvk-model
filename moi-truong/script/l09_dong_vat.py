# -*- coding: utf-8 -*-
"""L09: quạ, mòng biển, chuột, dơi. Lưới tĩnh, hoạt họa bằng đẩy đỉnh trong M_Fauna (l09_vat_lieu_ue.py).
blender -b --factory-startup -t 6 --python-exit-code 1 -P l09_dong_vat.py            dựng, xuất fbx/Fauna/SM_Fauna_*.fbx và luoi.json
Mặt trước là +X. Gốc: chim đậu ở bàn chân, chim bay ở tâm thân, chuột ở mặt đất, dơi treo ở chỗ bám.
Màu đỉnh (tuyến tính) và UV1 (mét, trục Y của Unreal), đọc trong M_Fauna:
  R=1: cánh. UV1 = (ngang, cao) tính từ khớp vai; G = khoảng cách vai tới cổ cánh / 50 cm.
  R=0: G = trọng số vẫy đuôi; B = trọng số quay đầu, UV1 = (dọc, ngang) tính từ cổ; A = chân: 0,5 đứng yên, 0 và 1 là hai pha bước."""
import os, sys, json, math
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
D = DVK+'/models/moi-truong/script'; sys.path.insert(0, D); sys.dont_write_bytecode = True
import numpy as np, bpy
from l09_texture import O, o_le
RA = DVK+'/models/moi-truong/fbx/Fauna'; V3 = lambda *a: np.array(a, float); dv = lambda v: v/max(np.linalg.norm(v), 1e-9); muot = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(max((x-a)/(b-a), 0), 1))

class Con:
    def __init__(s, ten, vai=(0, 0), co=0, co_dau=None): s.ten, s.V, s.F, s.U, s.C, s.W = ten, [], [], [], [], []; s.vai, s.co, s.cd = vai, co, co_dau      # vai: (y, z) khớp vai; co: vai tới cổ cánh; co_dau: (x, x đầy) cổ
    def them(s, V, F, uv, o, loai='than', w=0):
        """uv: danh sách theo góc mặt, 0..1 trong ô o. loai: than, dau, canh, duoi, chan. w: số hoặc danh sách trọng số theo đỉnh."""
        k = len(s.V); x, y, W, H = o; m = 3; w = [w]*len(V) if np.isscalar(w) else list(w)
        for p, t in zip(V, w): s.V.append(np.array(p, float)); s.W.append((loai, t))
        for f, u in zip(F, uv): s.F.append([k+i for i in f]); s.U.append([((x+m+min(max(a, 0), 1)*(W-2*m))/2048, 1-(y+m+min(max(b, 0), 1)*(H-2*m))/2048) for a, b in u])
    def ong(s, P, r, o, n=12, u=(0, 1), loai='than', w=0, kin=True, ngang=None):
        """Ống theo đường P, bán kính r = [(ngang, đứng)]. v = .5 ở lưng. kin: chụm hai đầu."""
        P = [np.array(p, float) for p in P]; r = [(q, q) if np.isscalar(q) else q for q in r]; m = len(P); dl = np.concatenate([[0], np.cumsum([np.linalg.norm(P[i+1]-P[i]) for i in range(m-1)])]); dl = dl/dl[-1]; V, F, U, wt = [], [], [], []; wl = [w]*m if np.isscalar(w) else w
        for i in range(m):
            t = dv(P[min(i+1, m-1)]-P[max(i-1, 0)]); b = np.cross(V3(0, 0, 1), t) if abs(t[2]) < .97 else np.cross(ngang if ngang is not None else V3(1, 0, 0), t); b = dv(b); up = np.cross(t, b)
            for j in range(n): a = 2*math.pi*j/n; V.append(P[i]+b*math.sin(a)*r[i][0]-up*math.cos(a)*r[i][1]); wt.append(wl[i])
        uu = lambda i: u[0]+(u[1]-u[0])*dl[i]
        for i in range(m-1):
            for j in range(n): q = (j+1) % n; F.append((i*n+j, (i+1)*n+j, (i+1)*n+q, i*n+q)); U.append([(uu(i), j/n), (uu(i+1), j/n), (uu(i+1), (j+1)/n), (uu(i), (j+1)/n)])
        if kin:
            for i, dao in ((0, 0), (m-1, 1)):
                c = len(V); V.append(P[i]+dv(P[i]-P[i+1 if i == 0 else i-1])*min(r[i])*.5); wt.append(wl[i])
                for j in range(n): q = (j+1) % n; a, b = (i*n+j, i*n+q) if not dao else (i*n+q, i*n+j); F.append((c, a, b)); U.append([(uu(i), .5), (uu(i), (j+(1 if dao else 0))/n), (uu(i), (j+(0 if dao else 1))/n)])
        s.them(V, F, U, o, loai, wt)
    def la(s, g, h, len_, len2, dai, rong, o, cong=.1, n=4, loai='canh', w=1, nhon=.35, day=.0012):
        """Lông: phiến hai mặt hình chữ V. g gốc, h hướng dọc, len_ hướng mặt trên; len2: 0..1 bắt đầu nở rộng. cong: võng xuống."""
        h = dv(np.array(h, float)); b = dv(np.cross(np.array(len_, float), h)); up = np.cross(h, b); V, F, U = [], [], []
        for m_, z in ((0, day), (1, -day)):
            for i in range(n+1):
                t = i/n; ww = rong/2*(.55+.45*muot(0, .4, t))*(1-(max(0, (t-1+nhon)/nhon)**2*.62)); c = np.array(g, float)+h*dai*t-up*cong*dai*t*t
                for q in (-1, 0, 1): V.append(c+b*ww*q+up*((z if 0 < i < n or q == 0 else 0)+(.10*ww if q == 0 else 0)))
        for m_ in (0, 1):
            k = m_*(n+1)*3
            for i in range(n):
                for q in (0, 1): f = (k+i*3+q, k+(i+1)*3+q, k+(i+1)*3+q+1, k+i*3+q+1); u = [(i/n, q/2), ((i+1)/n, q/2), ((i+1)/n, (q+1)/2), (i/n, (q+1)/2)]; F.append(f[::-1] if m_ else f); U.append(u[::-1] if m_ else u)
        # up = h x b; mặt trên phải hướng theo up
        a = np.cross(V[F[0][1]]-V[F[0][0]], V[F[0][2]]-V[F[0][0]])
        if a@up < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        s.them(V, F, U, o, loai, w)
    def cau(s, c, r, o, n=8, m=5, loai='dau', w=1, huong=(0, 1, 0)):
        """Cầu nhỏ cho mắt; v=0 ở cực theo huong."""
        h = dv(np.array(huong, float)); a = dv(np.cross(h, V3(.3, .1, 1))); b = np.cross(h, a); V, F, U = [], [], []
        for i in range(m+1):
            t = math.pi*i/m*.62
            for j in range(n): p = 2*math.pi*j/n; V.append(np.array(c)+r*(h*math.cos(t)+(a*math.cos(p)+b*math.sin(p))*math.sin(t)))
        for i in range(m):
            for j in range(n): q = (j+1) % n; F.append((i*n+j, (i+1)*n+j, (i+1)*n+q, i*n+q)); U.append([(j/n, i/m), (j/n, (i+1)/m), ((j+1)/n, (i+1)/m), ((j+1)/n, i/m)])
        s.them(V, F, U, o, loai, w)
    def tam(s, L, o, uv=None, day=.0009, loai='canh', w=1, len_=(0, 0, 1)):
        """Lưới tham số L[i][j] thành phiến hai mặt."""
        L = np.array(L, float); a, b = L.shape[:2]; up = dv(np.array(len_, float)); V = [p+up*day for p in L.reshape(-1, 3)]+[p-up*day for p in L.reshape(-1, 3)]; F, U = [], []; uv = uv or (lambda i, j, p: (j/(b-1), i/(a-1)))
        for m_ in (0, 1):
            for i in range(a-1):
                for j in range(b-1):
                    ij = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; f = [m_*a*b+x*b+y for x, y in ij]; u = [uv(x, y, L[x, y]) for x, y in ij]; n = np.cross(L[i+1, j]-L[i, j], L[i, j+1]-L[i, j])+np.cross(L[i+1, j+1]-L[i+1, j], L[i, j+1]-L[i+1, j+1])
                    if (n@up > 0) == bool(m_): f, u = f[::-1], u[::-1]
                    F.append(f); U.append(u)
        s.them(V, F, U, o, loai, w)
    def dinh(s):
        """Màu đỉnh và UV1 theo loại."""
        C, T = [], []
        for p, (l, w) in zip(s.V, s.W):
            c, t = [0, 0, 0, .5], (0., 0.)
            if l == 'canh': g = 1 if p[1] >= 0 else -1; c = [1, s.co/.5, 0, .5]; t = (-g*max(abs(p[1])-s.vai[0], 0), p[2]-s.vai[1])
            elif l == 'duoi': c[1] = w
            elif l == 'chan': c[3] = .5+.5*w
            if s.cd and (l == 'dau' or (l == 'than' and p[0] > s.cd[0])): c[2] = w if l == 'dau' else muot(s.cd[0], s.cd[1], p[0]); t = (p[0]-s.cd[0], -p[1])
            C.append(c); T.append(t)
        return C, T
    def xuat(s, mat):
        me = bpy.data.meshes.new(s.ten); me.from_pydata([tuple(p) for p in s.V], [], s.F); C, T = s.dinh(); u0, u1 = me.uv_layers.new(name='UVMap'), me.uv_layers.new(name='UV1'); u0.data.foreach_set('uv', [q for f in s.U for a in f for q in a]); vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); u1.data.foreach_set('uv', np.array(T)[vi].ravel())
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(C)[vi].ravel()); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.validate(); me.update(); me.uv_layers.active_index = 0; me.uv_layers['UVMap'].active_render = True
        o = bpy.data.objects.new(s.ten, me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=RA+'/'+s.ten+'.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False)
        A = np.array(s.V); me.calc_loop_triangles(); return dict(tam_giac=len(me.loop_triangles), dinh=len(s.V), kich_m=[round(float(v), 3) for v in np.ptp(A, 0)], thap=round(float(A[:, 2].min()), 3))

QUA = dict(than='qua_than', canh='qua_canh', long='qua_long', mo='mo_qua', chan='chan_qua', mat='mat_den', k=1., mo_dai=.056, mo_cao=.0105)
MONG = dict(than='mong_than', canh='mong_canh', long='mong_long', mo='mo_mong', chan='chan_mong', mat='mat_vang', k=1.17, mo_dai=.050, mo_cao=.0085)
def o_long(b, i): x, y, w, h = O[b['long']]; return (x, y+128*i, 512, 128)
def dau_chim(c, b, p, h, k):
    """Mỏ và mắt. p: tâm đầu, h: hướng mỏ."""
    h = dv(np.array(h, float)); g = p+h*.026*k; up = dv(np.cross(h, V3(0, 1, 0))*-1); up = up if up[2] > 0 else -up; d, r = b['mo_dai']*k, b['mo_cao']*k; o = o_le(b['mo'])
    c.ong([g+up*.002, g+h*d*.45+up*.0025, g+h*d*.8+up*.0005, g+h*d-up*.004], [(r*.95, r*1.05), (r*.72, r*.85), (r*.42, r*.5), (r*.12, r*.14)], o, 8, loai='dau', w=1); c.ong([g-up*.0055*k, g+h*d*.45-up*.005*k, g+h*d*.84-up*.0045*k], [(r*.75, r*.55), (r*.55, r*.42), (r*.14, r*.14)], o, 6, loai='dau', w=1)
    for s in (-1, 1): c.cau(p+h*.0125*k+up*.007*k+V3(0, s*.0188*k, 0), .0055*k, o_le(b['mat']), 8, 3, huong=(.25, s, .12))
def chim_dau(ten, b):
    k = b['k']; mong = b is MONG; c = Con(ten, co_dau=(.070*k, .118*k)); K = lambda *a: V3(*a)*k; ng = .020 if mong else 0      # mòng biển đứng ngang hơn
    P = [(-.150, .112+ng), (-.115, .128+ng), (-.065, .152+ng*.7), (-.010, .180+ng*.3), (.040, .208), (.078, .238), (.102, .268), (.120, .292), (.137, .304), (.156, .303), (.170, .299)]; r = [(.012, .009), (.032, .026), (.052, .048), (.062, .060), (.058, .057), (.044, .045), (.034, .036), (.029, .031), (.0265, .028), (.019, .020), (.0105, .011)]
    c.ong([K(x, 0, z) for x, z in P], [(a*k, d*k) for a, d in r], O[b['than']], 14); dau_chim(c, b, K(.141, 0, .303), (1, 0, -.10), k)
    for s in (-1, 1):      # cánh gập: mu cánh rồi chùm lông sơ cấp gác qua đuôi
        W = [(.066, .040, .222), (.040, .060, .214), (-.005, .066, .192), (-.060, .056, .162), (-.115, .036, .136), (-.165, .020, .116)]; R = [(.008, .014), (.011, .034), (.012, .046), (.011, .044), (.008, .030), (.004, .012)]
        c.ong([K(x, s*y, z+ng*.6) for x, y, z in W], [(a*k, d*k) for a, d in R], O[b['canh']], 10, u=(1, 0))
        for i in range(5): t = i/4; c.la(K(-.075-.012*i, s*(.050-.006*i), .158-.010*i+ng*.8), (-1, -s*(.18-.02*i), -.40+.03*i-(-.18 if mong else 0)), (.25, s*.8, .55), 0, (.150+.012*i)*k, .034*k, o_long(b, (0 if i > 2 else 2) if mong else i % 3), .02, 4, 'than', 0)
        for x0 in (0,):       # đùi, ống chân, ngón
            hp, go, ch = K(.004, s*.030, .148), K(-.014, s*.034, .074), K(.008, s*.036, .009); c.ong([hp, hp*.45+go*.55, go], [(.022*k, .026*k), (.013*k, .015*k), (.0052*k, .0055*k)], O[b['than']], 7, u=(.42, .52), ngang=V3(0, 1, 0)); c.ong([go, go*.5+ch*.5, ch], [.0042*k, .0034*k, .0045*k], o_le(b['chan']), 6, ngang=V3(0, 1, 0))
            for a, l in ((-28, .036), (0, .043), (28, .036), (180, .028)): q = math.radians(a+s*8); e = ch+V3(math.cos(q), math.sin(q), 0)*l*k; m = ch*.5+e*.5+V3(0, 0, .003*k); e[2] = .0025*k; c.ong([ch, m, e], [.0042*k, .0036*k, .0016*k], o_le(b['chan']), 5)
            if mong: c.them([ch]+[V3(ch[0]+math.cos(math.radians(a+s*8))*l*k, ch[1]+math.sin(math.radians(a+s*8))*l*k, .003) for a, l in ((-28, .034), (0, .040), (28, .034))], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], [[(.5, 0), (0, 1), (1, 1)]]*4, o_le('chan_mong'))
    for i in range(5): a = (i-2)*.075; c.la(K(-.120, (i-2)*.007, .124+ng-.002*abs(i-2)), (-1, a, -.42+(.22 if mong else 0)), (.4, 0, 1), 0, (.170 if not mong else .125)*k, .034*k, o_long(b, 3 if mong else i % 3), .0, 3, 'than', 0, .25)
    return c
def chim_bay(ten, b):
    mong = b is MONG; k = b['k']; vai = (.036*k, .018*k); co = .22 if not mong else .30; c = Con(ten, vai, co); K = lambda *a: V3(*a)*k
    P = [(-.135, .006), (-.100, .004), (-.050, 0), (.010, 0), (.065, .004), (.105, .012), (.135, .020), (.158, .023), (.176, .021), (.190, .018)]; r = [(.012, .008), (.032, .024), (.050, .043), (.057, .052), (.050, .047), (.037, .036), (.030, .031), (.0265, .028), (.019, .020), (.0105, .011)]
    c.ong([K(x, 0, z) for x, z in P], [(a*k, d*k) for a, d in r], O[b['than']], 12); dau_chim(c, b, K(.161, 0, .022), (1, 0, -.06), k)
    for i in range(7): a = (i-3)*(.13 if not mong else .16); c.la(K(-.100, (i-3)*.006, .008-.001*abs(i-3)), (-1, a, .0), (0, 0, 1), 0, (.155-.005*abs(i-3) if not mong else .130)*k, .050*k, o_long(b, 3 if mong else i % 3), .03, 3, 'than', 0, .25)
    for s in (-1, 1):      # chân gập sát bụng
        c.ong([K(-.03, s*.018, -.036), K(-.085, s*.014, -.030), K(-.135, s*.012, -.020)], [.008*k, .004*k, .003*k], o_le(b['chan']), 5)
    # cánh: mép trước, mép sau của tấm da cánh theo sải (y từ vai), rồi lông thứ cấp và sơ cấp
    if not mong: ys, tr, sa, so = [0, .05, .11, .17, .22, .255], [.060, .078, .092, .098, .092, .070], [-.045, -.040, -.030, -.012, .012, .036], 9
    else: ys, tr, sa, so = [0, .07, .15, .23, .30, .37], [.062, .092, .118, .128, .112, .080], [-.040, -.030, -.010, .016, .046, .052], 9
    for s in (-1, 1):
        L = []
        for y, a, d in zip(ys, tr, sa): L.append([(a+(d-a)*t, s*(vai[0]-.012+y), vai[1]+.016*math.sin(math.pi*min(t*1.25, 1)**.6)*(1-y)*(1 if t < 1 else 0)+.02*math.sin(y*7)*.4) for t in (0, .12, .3, .6, 1)])
        T = np.array(L); day = .006*(1-T[:, :, 1:2]*0)      # dày ở mép trước, mỏng về sau
        c.tam(T, O[b['canh']], lambda i, j, p: (1-j/4, i/5), .0035)
        n2 = 7 if not mong else 9; ym = ys[4]
        for i in range(n2): t = (i+.4)/n2; y = ym*t; x = np.interp(y, ys, sa); c.la(V3(x+.030, s*(vai[0]-.012+y), vai[1]+.002-.0006*i), (-1, s*(.05+.30*t), 0), (0, 0, 1), 0, (.122 if not mong else .112)-.012*t, .056, o_long(b, 2 if mong else i % 3), .05, 3, 'canh', 1, .3)
        for i in range(so):      # sơ cấp xòe từ cổ cánh ra đầu cánh
            t = i/(so-1); y = np.interp(t, [0, 1], [ys[4]-.01, ys[5]]); x = np.interp(t, [0, 1], [sa[4]+.020, tr[5]-.012]); g = math.radians(np.interp(t, [0, 1], [28, 74 if not mong else 66])); dai = np.interp(t, [0, .5, .8, 1], [.135, .185, .200, .170]) if not mong else np.interp(t, [0, .5, .85, 1], [.135, .235, .330, .335])
            c.la(V3(x, s*(vai[0]-.012+y), vai[1]+.004-.0009*(so-i)), (-math.cos(g), s*math.sin(g), .02), (0, 0, 1), 0, dai, (.044 if not mong else .046)-.012*t, o_long(b, (0 if t > .8 else 1 if t > .3 else 2) if mong else i % 4 if i > 5 else i % 3), .05, 4, 'canh', 1, .42 if not mong else .5)
    return c
def chuot(ten):
    c = Con(ten, co_dau=(.048, .080)); P = [(-.108, .026), (-.095, .030), (-.065, .036), (-.025, .041), (.015, .040), (.045, .037), (.068, .036), (.086, .036), (.103, .032), (.119, .027), (.129, .025)]; r = [(.008, .008), (.021, .021), (.032, .031), (.034, .035), (.028, .030), (.0225, .025), (.019, .0205), (.0165, .0175), (.0115, .0125), (.007, .0075), (.0035, .004)]
    c.ong([V3(x, 0, z) for x, z in P], r, O['chuot'], 14); c.cau((.129, 0, .0255), .0045, o_le('mui'), 7, 4, huong=(1, 0, .1))
    t = np.linspace(0, 1, 13); c.ong([V3(-.104-.185*a, .020*math.sin(a*4.2)*a, .024*(1-a)**3+.0045) for a in t], [.0062*(1-a)**.8+.0011 for a in t], o_le('duoi_chuot'), 7, loai='duoi', w=[float(a) for a in t])
    for s in (-1, 1):
        c.cau((.0945, s*.0128, .0405), .0040, o_le('mat_den'), 8, 3, huong=(.35, s, .35)); L = []      # tai: chén mỏng
        for i in range(5): a = i/4*math.pi; L.append([V3(.073, s*.0125, .050)+q*(V3(-.35, s*.5, 0)*.021*math.cos(a)+V3(-.20, s*.45, 1)*(.0165*math.sin(a)**.7+.002))+V3(.006, 0, 0)*(1-q*q) for q in (0, .6, 1)])
        c.tam(L, o_le('tai_chuot'), None, .0006, 'dau', 1, (1, s*.5, .1))
        for x0, z0, lx, ph, to in ((.046, .024, .012, s, .75), (-.066, .026, .016, -s, 1.15)):      # chân: đùi, bàn
            hp, go, ch = V3(x0-.004, s*.022, z0), V3(x0-.012, s*.028, .013), V3(x0-.002, s*.026, .0035); c.ong([hp, go, ch], [.0125*to, .0068*to, .0036], O['chuot'], 7, u=(.4, .5), loai='chan', w=[0, ph*.55, ph], ngang=V3(0, 1, 0)); c.ong([ch-V3(.005*to, 0, .0005), ch+V3(.006, s*.001, -.0008), ch+V3(.019*to, s*.003, -.0016)], [(.0036, .0026), (.0052, .0026), (.0028, .0014)], o_le('hong'), 6, loai='chan', w=ph)
    return c
def doi_bay(ten):
    k = 1.15; vai = (.012*k, .004); c = Con(ten, vai, .085*k); K = lambda *a: V3(*a)*k
    c.ong([K(x, 0, z) for x, z in ((-.050, -.002), (-.035, 0), (-.010, .001), (.016, .003), (.032, .006), (.046, .008), (.058, .006), (.065, .004))], [(q*k, w*k) for q, w in ((.006, .005), (.015, .012), (.020, .017), (.0195, .018), (.0135, .0135), (.0135, .0135), (.009, .0085), (.0045, .0045))], O['doi_long'], 12)
    for s in (-1, 1):
        L = []
        for i in range(5): a = i/4*math.pi; L.append([K(.044, s*.0075, .017)+k*q*(V3(-.3, s*.6, 0)*.008*math.cos(a)+V3(-.05, s*.35, 1)*.022*math.sin(a)**.8) for q in (0, .55, 1)])
        c.tam(L, o_le('tai_doi'), None, .0006, 'than', 0, (1, s*.4, 0)); c.cau(K(.056, s*.0078, .0095), .0022*k, o_le('mat_den'), 6, 2, 'than', 0, (.4, s, .3))
        Y = lambda x, y, z=0: K(x, s*(.010+y), .004+z)      # khớp: vai, khuỷu, cổ tay, đầu ngón 3 4 5, cổ chân
        vt, kh, ct, n3, n4, n5, cc, hg = Y(.018, 0), Y(-.006, .045, .006), Y(.040, .085, .004), Y(.004, .215), Y(-.058, .160), Y(-.070, .096), Y(-.062, .012), Y(-.045, -.002)
        def cong(a, b, m, kk): return a*(1-kk)+b*kk+m*math.sin(math.pi*kk)
        # ngón cong nhẹ về sau
        f3 = lambda t: cong(ct, n3, V3(.016, 0, 0), t); f4 = lambda t: cong(ct, n4, V3(.010, s*.008, 0), t); f5 = lambda t: cong(ct, n5, V3(.004, s*.006, 0), t); f0 = lambda t: vt*(1-t)+cc*t
        def mieng(A, B, vo, m=5, n=5): return [[A(t)*(1-q)+B(t)*q+(ct-(A(1)+B(1))/2)*vo*math.sin(math.pi*q)*t**3+V3(0, 0, .006)*math.sin(math.pi*q)*t for q in np.linspace(0, 1, n)] for t in np.linspace(0, 1, m)]
        uv = lambda i, j, p: (min(abs(p[1])/.27, 1), min(max((.055-p[0])/.15, 0), 1))
        c.tam(mieng(f3, f4, .20), O['doi_mang'], uv, .0006); c.tam(mieng(f4, f5, .20), O['doi_mang'], uv, .0006)
        tay = lambda t: (vt*(1-2*t)+kh*2*t) if t < .5 else (kh*(2-2*t)+ct*(2*t-1)); sau = lambda t: cong(cc, n5, V3(.018, 0, 0), t)      # màng tay giữa thân và ngón 5
        c.tam([[tay(q)*(1-t)+sau(q)*t for q in np.linspace(0, 1, 7)] for t in np.linspace(0, 1, 5)], O['doi_mang'], uv, .0006)
        c.tam([[vt*(1-q)+ct*q+V3(-.004, 0, 0)*0+(tay(q)-(vt*(1-q)+ct*q))*t+V3(.006, 0, 0)*math.sin(math.pi*q)*(1-t) for q in np.linspace(0, 1, 5)] for t in (0, 1)], O['doi_mang'], uv, .0006)
        for A, r0 in ((lambda t: tay(t), .0034), (f3, .0020), (f4, .0018), (f5, .0018)): c.ong([A(t) for t in np.linspace(0, 1, 5)], [r0*k*(1-.55*t) for t in np.linspace(0, 1, 5)], o_le('ngon_doi'), 5, loai='canh', w=1)
        c.ong([ct, ct+V3(.010, s*.003, .003)], [.0016, .0005], o_le('mong_vuot'), 4, loai='canh', w=1); c.ong([K(-.044, s*.007, -.002), cc], [.0035*k, .0018*k], o_le('ngon_doi'), 5)
        c.tam([[cc*(1-q)+V3(cc[0]-.012, 0, cc[2])*q-V3(0, 0, 0)+V3((.030)*t, 0, 0)*(1-q*.3) for q in (0, .5, 1)] for t in (0, 1)], O['doi_mang'], uv, .0005, 'than', 0)
    return c
def doi_treo(ten):
    c = Con(ten); k = 1.15; K = lambda *a: V3(*a)*k; P = [(0, -.012), (0, -.030), (0, -.055), (.001, -.078), (.003, -.094), (.005, -.106), (.009, -.117), (.014, -.124)]
    c.ong([K(x, 0, z) for x, z in P], [(q*k, w*k) for q, w in ((.006, .006), (.014, .012), (.019, .017), (.019, .017), (.013, .0135), (.0135, .0135), (.009, .009), (.0045, .0045))], O['doi_long'], 12, ngang=V3(0, -1, 0))
    for s in (-1, 1):      # cánh quấn: nếp dọc theo các ngón
        c.ong([K(-.002, s*.007, -.012), K(-.001, s*.007, -.004), K(.004, s*.0075, .001)], [.0026, .0018, .0022], o_le('ngon_doi'), 5, ngang=V3(0, 1, 0)); L = []
        for i in range(8):
            t = i/7; z = -.018-.078*t; R = .0245*math.sin(math.pi*(.16+.74*t))**.7; L.append([K(math.cos(a)*(R*(1+.11*(j % 2)))+.001, s*math.sin(a)*R*(1.05+.10*(j % 2)), z+.010*math.cos(a*1.2)*(t-.4)) for j, a in enumerate(np.linspace(.10, 2.75, 10))])
        V = np.array(L); mat = [[V[i, j] for j in range(10)] for i in range(8)]; F, U = [], []
        for i in range(7):
            for j in range(9): f = (i*10+j, (i+1)*10+j, (i+1)*10+j+1, i*10+j+1); p = V.reshape(-1, 3)[list(f)]; n = np.cross(p[1]-p[0], p[2]-p[0]); u = [(j/9, i/7), (j/9, (i+1)/7), ((j+1)/9, (i+1)/7), ((j+1)/9, i/7)]; ra = n@(p.mean(0)*V3(1, 1, 0)) > 0; F += [f if ra else f[::-1]]; U += [u if ra else u[::-1]]
        c.them(V.reshape(-1, 3), F, U, O['doi_mang'])
        T = []
        for i in range(5): a = i/4*math.pi; T.append([K(.004, s*.0075, -.114)+k*q*(V3(-.3, s*.6, 0)*.008*math.cos(a)+V3(.05, s*.45, -1)*.021*math.sin(a)**.8) for q in (0, .55, 1)])
        c.tam(T, o_le('tai_doi'), None, .0006, 'than', 0, (1, s*.4, 0))
    return c
DS = [('SM_Fauna_Qua_Dau', lambda n: chim_dau(n, QUA)), ('SM_Fauna_Qua_Bay', lambda n: chim_bay(n, QUA)), ('SM_Fauna_MongBien_Dau', lambda n: chim_dau(n, MONG)), ('SM_Fauna_MongBien_Bay', lambda n: chim_bay(n, MONG)), ('SM_Fauna_Chuot', chuot), ('SM_Fauna_Doi_Bay', doi_bay), ('SM_Fauna_Doi_Treo', doi_treo)]
def dung():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    os.makedirs(RA, exist_ok=True); m = bpy.data.materials.new('M_Fauna'); b = m.node_tree.nodes['Principled BSDF']; g = {}; T = DVK+'/models/moi-truong/textures/Village/T_Fauna_%s.png'; N, L = m.node_tree.nodes, m.node_tree.links
    for k in ('BC', 'N', 'ORM'): i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(T % k); i.image.colorspace_settings.name = 'sRGB' if k == 'BC' else 'Non-Color'; g[k] = i
    L.new(g['BC'].outputs[0], b.inputs['Base Color']); r = N.new('ShaderNodeSeparateColor'); L.new(g['ORM'].outputs[0], r.inputs[0]); L.new(r.outputs[1], b.inputs['Roughness']); x = N.new('ShaderNodeRGBCurve'); x.mapping.curves[1].points[0].location, x.mapping.curves[1].points[1].location = (0, 1), (1, 0); x.mapping.update(); nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; L.new(g['N'].outputs[0], x.inputs[1]); L.new(x.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
    kq = {n: f(n).xuat(m) for n, f in DS}
    for n, v in kq.items(): assert v['tam_giac'] < 2500, (n, v); print(n, v)
    json.dump(kq, open(RA+'/luoi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return kq
if __name__ == '__main__': dung()
