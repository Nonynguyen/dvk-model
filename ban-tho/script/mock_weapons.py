"""Track VU KHI (ban mock): dung 5 mesh, luu blend, xuat FBX, sinh placements_weapons.json.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P mock_weapons.py
Tuy chon sau dau --:  --sword-length 130  --only-sword (khong dung toi do bo hoang/json)  --out <thu muc>
Don vi dung hinh: cm (quy ra met khi tao mesh). Kiem: +Z la mui, canh chem +-X."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, csv, json, math, os, random, sys
from math import sin, cos, pi, radians

ROOT = DVK
OUT = ROOT + "/models/ban-tho/xuat/Weapons"
PLACE = ROOT + "/models/ban-tho/xuat/placements_weapons.json"
ROUTE = ROOT + "/kit/reference/route.csv"
COL = {"M_Steel": ((.62, .67, .70), 1, .28), "M_Gold": ((.57, .43, .22), 1, .36),
       "M_Silver": ((.36, .40, .52), 1, .26), "M_Leather": ((.13, .045, .025), 0, .65), "M_Rust": ((.20, .085, .04), .35, .8),
       "M_Wood": ((.17, .115, .07), 0, .85), "M_ClothRed": ((.27, .025, .025), 0, .9)}


class Part:
    """Gom hinh khoi vao mot bmesh, moi khoi mot slot vat lieu."""
    def __init__(s, name, slots):
        s.name, s.slots, s.bm = name, slots, bmesh.new()

    def face(s, vs, m):
        vs = list(dict.fromkeys(vs))
        if len(vs) > 2:
            try:
                s.bm.faces.new(vs).material_index = s.slots.index(m)
            except ValueError:
                pass

    def loft(s, rings, m, closed=True, caps=True):
        """rings: danh sach vong diem; vong 1 diem = chop nhon."""
        rr = [[s.bm.verts.new([c / 100 for c in p]) for p in r] for r in rings]
        for a, b in zip(rr, rr[1:]):
            n = max(len(a), len(b))
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                g = lambda r, k: r[0] if len(r) == 1 else r[k]
                s.face([g(a, i), g(a, j), g(b, j), g(b, i)], m)
        if closed and caps:
            for r in (rr[0], rr[-1]):
                if len(r) > 2:
                    s.face(r, m)
        return rr

    def tube(s, path, radii, m, n=8, squash=1.0, seed=None, rough=0.0):
        """Ong doc theo duong path (gan thang dung hoac bat ky), khung song song."""
        from mathutils import Vector
        rnd = random.Random(seed)
        P = [Vector(p) for p in path]
        ref = Vector((0, 1, 0))
        rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = (ref - d * ref.dot(d)).normalized()
            v = d.cross(u)
            r = radii[i] if isinstance(radii, (list, tuple)) else radii
            if r == 0:
                rings.append([p])
                continue
            rings.append([p + (v * cos(2 * pi * k / n) + u * squash * sin(2 * pi * k / n))
                          * r * (1 + rnd.uniform(-rough, rough)) for k in range(n)])
        return s.loft(rings, m)

    def ball(s, c, r, m, n=10, k=5, sc=(1, 1, 1)):
        rings = [[(c[0], c[1], c[2] - r * sc[2])]]
        for i in range(1, k):
            a = -pi / 2 + pi * i / k
            rings.append([(c[0] + r * sc[0] * cos(a) * cos(2 * pi * j / n),
                           c[1] + r * sc[1] * cos(a) * sin(2 * pi * j / n),
                           c[2] + r * sc[2] * sin(a)) for j in range(n)])
        rings.append([(c[0], c[1], c[2] + r * sc[2])])
        s.loft(rings, m)

    def helix(s, z0, z1, turns, rx, ry, width, h, m, seg=14, skip=lambda t: False):
        """Dai da quan xoan, mot mep nhinh hon de bat bong."""
        N = int(turns * seg)
        run = []
        def flush():
            if len(run) > 1:
                s.loft(run, m)
            run.clear()
        for i in range(N + 1):
            t = i / N
            if skip(t):
                flush()
                continue
            a = 2 * pi * turns * t
            zc = z0 + width / 2 + (z1 - z0 - width) * t
            ring = []
            for dz, dr in ((-.5, -.12), (-.42, h * .55), (.30, h), (.5, -.12)):
                ring.append(((rx + dr) * cos(a), (ry + dr) * sin(a), zc + dz * width))
            run.append(ring)
        flush()

    def finish(s, angle=35, reliefs=()):
        """reliefs: (mat dau, mat cuoi, dau Y) cac gan noi ho day, tu dinh huong phap tuyen ra ngoai."""
        bm = s.bm
        bm.faces.ensure_lookup_table()
        rel = [(f, sy) for a, b, sy in reliefs for f in bm.faces[a:b]]
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        cloth = s.slots.index("M_ClothRed") if "M_ClothRed" in s.slots else -1
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index != cloth])
        for f, sy in rel:
            if f.is_valid:
                f.normal_update()
                if f.normal.y * sy < 0:
                    f.normal_flip()
        bmesh.ops.triangulate(bm, faces=bm.faces)
        me = bpy.data.meshes.new(s.name)
        bm.to_mesh(me)
        bm.free()
        for m in s.slots:
            me.materials.append(mat(m))
        ob = bpy.data.objects.new(s.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=radians(angle))
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=radians(60), island_margin=.004)
        bpy.ops.object.mode_set(mode='OBJECT')
        return ob


def mat(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        c, metal, rough = COL[name]
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*c, 1)
        b.inputs['Metallic'].default_value = metal
        b.inputs['Roughness'].default_value = rough
        m.diffuse_color = (*c, 1)
    return m


def lerp_keys(keys, x):
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return keys[-1][1]


def blade_ring(z, wl, wr, T, d, fw=.34, dx=0):
    """Tiet dien thoi co ranh: T nua be day tai song, d do sau ranh, fw nua be rong ranh (ty le)."""
    def half(w):
        out = []
        for f in (.86, fw + .05, fw, fw * .55):
            y = T * (1 - f) + (T * .10 if f == .86 else 0)
            if f < fw:
                y = T * (1 - fw) - d * .75
            out.append((f * w, max(y, .02)))
        return out
    yc = T * (1 - fw * (1 if d > 0 else 0)) - d
    R, L = half(wr), half(wl)
    top = [(wr, 0)] + R + [(0, yc)] + [(-x, y) for x, y in reversed(L)] + [(-wl, 0)]
    if d <= 0:   # khong ranh: tra ve thoi thuan
        top = [(wr, 0)] + [(x, T * (1 - x / wr)) for x, _ in R] + [(0, T)] + \
              [(-x, T * (1 - x / wl)) for x, _ in reversed(L)] + [(-wl, 0)]
    pts = top + [(x, -y) for x, y in reversed(top[1:-1])]
    return [(x + dx, y, z) for x, y in pts]


# ---------------------------------------------------------------- kiem cua nu hiep si (v2, dung concept)
# Duong vien do tu anh 205900 da xoay thang (0,1122 cm/px). s = khoang cach tu goc luoi (mep duoi chan tay), + ve mui.
SWORD_LENGTH = 156.0      # cm. Doi bang: ... -P mock_weapons.py -- --sword-length 130
S0 = 14.4                 # goc luoi so voi goc toa do (diem nam) o co 156; mep tren chan tay ~ +8
GRIP_R = 1.80             # ban kinh vong bao can tai cho nam, KHONG co gian theo chieu dai


def spiral(cx, cz, r, turns, a0, sgn=1, n=15, r1=.18):
    return [(cx + (r + (r1 - r) * (i / n) ** .8) * cos(a0 + sgn * 2 * pi * turns * i / n),
             cz + (r + (r1 - r) * (i / n) ** .8) * sin(a0 + sgn * 2 * pi * turns * i / n)) for i in range(n + 1)]


def smooth(path):
    """Chaikin 1 lan: bo goc cho net khac mem hon."""
    out = [path[0]]
    for a, b in zip(path, path[1:]):
        out += [(a[0] * .72 + b[0] * .28, a[1] * .72 + b[1] * .28), (a[0] * .28 + b[0] * .72, a[1] * .28 + b[1] * .72)]
    return out[:1] + out[2:-2] + [path[-1]]


def cavity(ob, dist=.9, rays=40):
    """Mau dinh 'Cavity' (xam, tuyen tinh): 1 o go noi, toi dan trong ranh. Chi tinh cho vang va bac, thep = 1."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = ob.data
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons])
    dirs = []
    for i in range(rays * 2):
        z = 1 - (2 * i + 1) / (rays * 2)
        a = i * 2.399963
        dirs.append(Vector((math.sqrt(1 - z * z) * cos(a), math.sqrt(1 - z * z) * sin(a), z)))
    ao = []
    for v in me.vertices:
        o, hit, tot = v.co + v.normal * .0004, 0, 0
        for d in dirs:
            w = d.dot(v.normal)
            if w > .05:
                tot += w
                h = bvh.ray_cast(o, d, dist / 100)
                hit += w * (1 - h[3] / (dist / 100)) if h[0] else 0
        ao.append(max(0, 1 - 1.5 * hit / tot))
    at = me.color_attributes.new("Cavity", 'BYTE_COLOR', 'CORNER')
    for q in me.polygons:
        plain = q.material_index == 0 or (q.material_index == 2 and abs(q.center.x) > .035)   # thep va o bac phang
        for li in q.loop_indices:
            c = 1 if plain else .3 + .7 * ao[me.loops[li].vertex_index]
            at.data[li].color = (c, c, c, 1)


def kiem_vong(total=SWORD_LENGTH):
    """Dung o co 156 cm roi co gian dong dang quanh diem nam; rieng do to can giu nguyen de vua tay."""
    p = Part("SM_KiemVong", ["M_Steel", "M_Gold", "M_Silver"])
    k = total / 156
    R0 = GRIP_R / k
    f = lerp_keys
    reliefs = []

    def mark(n0, sy):
        p.bm.faces.ensure_lookup_table()
        reliefs.append((n0, len(p.bm.faces), sy))

    def relief(path, yf, w=.2, h=.24, m="M_Gold", mirror=False, taper=True):
        """Gan noi tiet dien mai nha tren hai mat +-Y; path theo (x, s); yf(x, s) la be mat nen."""
        for sx in ((1, -1) if mirror else (1,)):
            for sy in (1, -1):
                n, rows = len(path), []
                for i, (x, s) in enumerate(path):
                    a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
                    if path[0] == path[-1] and i in (0, n - 1):
                        a, b = path[-2], path[1]
                    dx, ds = b[0] - a[0], b[1] - a[1]
                    l = math.hypot(dx, ds) or 1
                    q0 = .25 if taper and i in (0, n - 1) else 1
                    nx, ns = -ds / l * w * q0, dx / l * w * q0
                    rows.append([(sx * (x + q * nx), sy * (yf(x + q * nx, s + q * ns) + e), S0 + s + q * ns)
                                 for q, e in ((-1, -.06), (0, h * q0), (1, -.06))])
                n0 = len(p.bm.faces)
                p.loft(rows, m, closed=False)
                mark(n0, sy)

    def stud(x, s, rx, rs, yf, h=.22, m="M_Gold", mirror=False):
        for sx in ((1, -1) if mirror and x else (1,)):
            for sy in (1, -1):
                n0, y = len(p.bm.faces), yf(x, s)
                p.loft([[(sx * x + rx * c * cos(pi * i / 4), sy * (y + e), S0 + s + rs * c * sin(pi * i / 4)) for i in range(8)]
                        for c, e in ((1, -.06), (.62, h * .75))] + [[(sx * x, sy * (y + h), S0 + s)]], m, caps=False)
                mark(n0, sy)

    def dot(x, s, q, yf, h=.16):
        for sy in (1, -1):
            n0, y = len(p.bm.faces), yf(x, s)
            p.loft([[(x + a * q, sy * (y - .05), S0 + s + b * q * 1.4) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], [(x, sy * (y + h), S0 + s)]], "M_Gold", caps=False)
            mark(n0, sy)

    # --- LUOI: co hep, ngac nhon loe hai ben, roi thang va thon deu toi mui
    TIP = 156 - 43
    W = [(-2, 2.5), (0, 2.6), (1.2, 2.85), (2.6, 3.65), (4.75, 5.55), (5.15, 5.55), (8.0, 3.75), (9.6, 3.25), (16, 3.02), (30, 2.72),
         (43, 2.48), (57, 2.26), (77, 1.88), (91, 1.64), (103, 1.34), (109, .78), (TIP, 0)]
    Gk = [(-2, 1.5), (0, 1.55), (1.2, 1.7), (2.6, 2.2), (4.75, 3.05), (5.15, 3.05), (8.0, 2.2), (9.6, 1.72), (16, 1.45), (30, 1.14),
          (43, 1.02), (77, .82), (103, .55), (109, .25), (TIP, .04)]
    Tk = [(-2, .62), (5, .62), (9.6, .55), (43, .46), (103, .30), (109, .2), (TIP, .05)]
    Dk = [(-2, .20), (30, .18), (43, .13), (103, .08), (109, 0), (TIP, 0)]
    def half(s):
        w, g, T, d = f(W, s), f(Gk, s), f(Tk, s), f(Dk, s)
        return [(w, 0), ((w + g) / 2, T * .56), (g, T), (g * .80, T - d)]
    def surf(x, s):                                   # do cao be mat luoi tai (x, s)
        h = half(s)
        return f([(0, h[3][1])] + [(a, b) for a, b in reversed(h)], abs(x))
    rings = []
    for s in (-2, 0, 1.2, 1.9, 2.6, 3.7, 4.75, 5.15, 6.5, 8, 9.6, 16, 23, 30, 36, 43, 57, 77, 91, 103, 106, 109, 111.4):
        h = half(s)
        top = h + [(0, h[3][1])] + [(-x, y) for x, y in reversed(h)]
        rings.append([(x, y, S0 + s) for x, y in top + [(x, -y) for x, y in reversed(top[1:-1])]])
    n0 = len(p.bm.faces)
    p.loft(rings + [[(0, 0, S0 + TIP)]], "M_Steel")
    p.bm.faces.ensure_lookup_table()
    for fc in p.bm.faces[n0:]:                        # khien o goc luoi
        c = fc.calc_center_median() * 100
        g = f(Gk, c.z - S0)                           # chi vat trong cua khien ma vang, long de thep toi cho noi hoa van
        if c.z < S0 + 9.6 and g * .82 < abs(c.x) < g * .99:
            fc.material_index = 1
    # vien vang: om khien, chay doc hai ben ranh, chum lai thanh mui nhon o ~1/3 luoi
    side = [(f(Gk, s), s) for s in (1.0, 1.9, 2.6, 3.7, 4.75, 5.15, 6.5, 8, 9.6, 16, 23, 30)] + [(.86, 34), (.5, 37.5)]
    vien = [(.0, .7)] + side + [(0, 40.4)] + [(-x, s) for x, s in reversed(side)] + [(0, .7)]
    relief(vien, surf, .3, .26, taper=False)
    # la nhon trong khien
    for sc_, w_ in ((1, .3), (.5, .17)):
        ov = []
        for i in range(17):
            t = i / 16 * 2 - 1
            ov.append((1.32 * sc_ * (1 - abs(t) ** 1.8) * (1 - .18 * t), 3.95 + 2.55 * sc_ * t))
        relief(ov, surf, w_, .28, mirror=True)
    stud(0, 3.9, .24, .95, surf, .26)
    relief([(1.35, 1.9), (2.0, 3.6), (2.12, 5.0), (1.72, 6.6), (1.1, 8.2), (.62, 10.2)], surf, .3, .24, mirror=True)
    for s, r in ((7.3, .33), (8.45, .25), (9.6, .33), (10.7, .22)):
        stud(0, s, r, r * 1.5, surf, .2, "M_Silver")
    G = [[(-.5, 1), (.55, .5), (-.45, 0), (.5, -.5), (-.35, -1)],
         [(.5, 1), (-.4, .55), (-.5, -.2), (.35, -.95)],
         [(-.5, 1), (-.1, .15), (.55, .4), (.2, -.5), (-.4, -1)],
         [(.5, .9), (.0, .5), (.4, 0), (-.5, -.15), (.1, -1)],
         [(-.4, .9), (.45, .7), (.0, .0), (.0, -1)]]
    for i in range(9):
        s = 12.4 + i * 2.55
        g = f(Gk, s) * .72
        relief(smooth([(x * g * 1.15, s - y * 1.02) for x, y in G[i % 5]]), surf, .17, .22)
        if i < 8:
            dot(0, s + 1.28, .17, surf)

    # --- CAN: ba soi bac tron phong, xoan trai, ranh sau. Cho nam (|z|<5) dung GRIP_R, hai dau phinh nhe
    g0, g1 = -28.6 + 4.3, S0 - 6.6
    prof = [(a, .51 * cos(radians(a)) + math.sqrt(.49 ** 2 - (.51 * sin(radians(a))) ** 2))   # 3 soi tron, ranh sau hon 50%
            for a in (-60, -50, -37, -22, -7, 7, 22, 37, 50)]
    nr, rings = 34, []
    for i in range(nr + 1):
        z = g0 + (g1 - g0) * i / nr
        env = f([(-24.3, 1.95 / k), (-14, 2.04 / k), (-6.5, R0), (4.5, R0), (9, 1.88 / k)], z)
        ring = []
        for q in range(3):
            for a, r in prof:
                aa = radians(a + 120 * q) - 2 * pi * z / 16
                ring.append((env * r * cos(aa), env * r * sin(aa), z))
        rings.append(ring)
    p.loft(rings, "M_Silver")

    # --- CHAN TAY: hai canh loe vuong vat, canh duoi luon, dau vat xien, vien noi quanh nen lom
    A = [  # x mep tren, s mep tren, s mep duoi, nua day, do xien, do lom
        (1.6, -6.45, -1.9, 1.15, 0, 0), (3.0, -6.45, -1.95, 1.1, 0, .2), (4.4, -6.4, -2.15, 1.0, 0, .22), (5.8, -6.38, -2.2, .95, 0, .22),
        (7.2, -6.32, -2.0, .95, .15, .22), (8.6, -6.25, -1.55, .97, .5, .22), (10.2, -6.14, -.75, 1.0, 1.1, .22),
        (11.8, -6.02, .25, 1.04, 1.8, .22), (13.0, -5.92, 1.0, 1.06, 2.3, .22), (13.55, -5.87, 1.2, 1.06, 2.5, .22),
        (13.68, -5.86, 1.24, 1.06, 2.55, 0), (14.15, -5.8, 1.32, .88, 2.7, 0)]
    for sx in (1, -1):
        rings = []
        for x, zt, zb, h, sh, d in A:
            H = zb - zt
            face = [(zt, h * .6), (zt + .22, h), (zt + .68, h), (zt + .8, h - d), (zb - .8, h - d), (zb - .68, h), (zb - .22, h), (zb, h * .6)]
            rings.append([(sx * (x - sh * ((z - zt) / H) ** 1.2), y, S0 + z) for z, y in face + [(z, -y) for z, y in reversed(face)]])
        n0 = len(p.bm.faces)
        p.loft(rings, "M_Gold")
        p.bm.faces.ensure_lookup_table()
        for fc in p.bm.faces[n0:]:
            c = fc.calc_center_median() * 100
            X = f([(q[0] - q[4] * .4, i) for i, q in enumerate(A)], min(14, abs(c.x)))
            vs = [v.co.y for v in fc.verts]
            hh = f([(i, q[3]) for i, q in enumerate(A)], X)
            if len(vs) == 4 and .5 < X < 9.8 and max(vs) - min(vs) < .0012 and abs(c.y) < hh - .15 and abs(c.y) > hh * .7:
                fc.material_index = 0
    def pan(x, s):
        x = abs(x)
        sh = f([(r[0], r[4]) for r in A], min(14, x + 1)) * max(0, min(1, (s + 6) / 7))
        return f([(r[0], r[3]) for r in A], min(13.5, x + sh)) - .22
    # o bac hinh la nam giua canh, co vien vang
    ob_ = [(4.75, -4.1), (5.3, -4.85), (6.5, -5.05), (7.8, -4.95), (8.9, -4.6), (8.35, -3.95), (8.45, -3.15), (7.3, -3.2), (6.1, -3.4), (5.2, -3.45)]
    for sx in (1, -1):
        for sy in (1, -1):
            n0 = len(p.bm.faces)
            p.face([p.bm.verts.new((sx * x / 100, sy * (pan(x, s) + .13) / 100, (S0 + s) / 100)) for x, s in ob_], "M_Silver")
            mark(n0, sy)
    relief(ob_ + [ob_[0]], pan, .22, .3, mirror=True, taper=False)
    relief(spiral(11.55, -4.25, 1.2, 1.5, radians(190), 1, 15), pan, .34, .34, mirror=True)
    relief(spiral(9.75, -4.75, .62, 1.2, radians(20), -1, 10), pan, .27, .32, mirror=True)
    relief(spiral(10.25, -1.85, 1.15, 1.45, radians(100), -1, 15), pan, .34, .34, mirror=True)
    relief([(9.0, -3.7), (9.9, -3.55), (10.9, -3.0), (11.9, -2.6), (12.45, -3.0)], pan, .34, .32, mirror=True)
    relief([(12.0, -1.9), (11.5, -.9), (10.95, .35)], pan, .38, .32, mirror=True)
    for x, s, r in ((11.55, -4.25, .3), (10.25, -1.85, .3), (12.95, -4.9, .24), (11.95, -1.1, .22), (9.1, -2.6, .24)):
        stud(x, s, r, r, pan, .3, mirror=True)
    relief(spiral(3.75, -4.35, .95, 1.35, radians(300), 1, 13), pan, .3, .34, mirror=True)
    relief([(4.7, -3.2), (4.1, -2.85), (3.4, -3.0), (2.9, -3.5)], pan, .3, .32, mirror=True)
    relief([(12.9, -5.0), (12.75, -3.9), (12.35, -2.6), (11.9, -1.3)], pan, .26, .3, mirror=True)
    relief([(9.0, -4.0), (8.75, -3.2), (9.0, -2.2), (9.35, -1.6)], pan, .26, .3, mirror=True)
    relief([(4.6, -2.9), (6.0, -2.95), (7.4, -2.75), (8.6, -2.35)], pan, .16, .26, mirror=True)
    stud(3.75, -4.35, .26, .26, pan, .3, mirror=True)
    for sx in (1, -1):                                # hai mau tron om canh duoi sat khoi giua
        p.ball((sx * 3.35, 0, S0 - 2.0), .62, "M_Gold", 10, 5, (1, 1.7, .85))

    # --- KHOI GIUA: than, hai hoc mat, dai cheo chum xuong giot noi voi khien
    BX = [(-7.6, 1.95), (-6.5, 2.6), (-4.8, 3.0), (-3, 2.85), (-1.4, 2.4), (-.2, 1.75), (.9, .75)]
    BY = [(-7.6, 1.95), (-6.5, 2.1), (-4.8, 2.0), (-3, 1.65), (-1.4, 1.25), (-.2, .92), (.9, .72)]
    p.loft([[(x * cos(2 * pi * i / 18), y * sin(2 * pi * i / 18), S0 + s) for i in range(18)] for (s, x), (_, y) in zip(BX, BY)], "M_Gold")
    def boss(x, s):
        b = f(BY, max(-7.6, s)) * math.sqrt(max(.04, 1 - (x / f(BX, max(-7.6, s))) ** 2)) - .02 if s < .85 else 0
        return max(b, surf(x, max(-2, s)))
    relief([(2.05, -7.3), (1.5, -6.0), (.85, -4.7), (.3, -3.5), (.16, -2.2), (.3, -.8), (.0, .9)], boss, .27, .34, mirror=True)
    relief([(.1, -7.4), (.75, -6.6), (1.0, -5.9), (.55, -5.0), (0, -4.4)], boss, .2, .3, mirror=True)
    relief(spiral(1.42, -1.95, .95, 1.0, radians(120), 1, 12, .85), boss, .22, .36, mirror=True)
    stud(1.42, -1.95, .5, .58, boss, .34, "M_Silver", mirror=True)
    stud(0, -5.7, .3, .75, boss, .3, "M_Silver")
    stud(0, .95, .42, .42, boss, .3)
    # sung om can: hai ben (+-X) cao, noi luon vao mep tren canh; truoc sau (+-Y) la ngan
    rg = lambda s: f([(-24.3, 1.95 / k), (-6.5, R0), (4.5, R0), (9, 1.88 / k)], S0 + s)
    for sx in (1, -1):
        rings = []
        for s, xo, yh, a in ((-5.6, 4.6, 1.0, 62), (-6.35, 4.0, .95, 60), (-7.0, 3.05, .88, 55), (-8.0, 2.45, .72, 46), (-9.2, 2.08, .5, 33), (-10.1, 1.92, .28, 18)):
            ri, xo = rg(s) * .78, max(xo, rg(s) + .16)
            c, sn = cos(radians(a)), sin(radians(a))
            rings.append([(sx * ri * c, -ri * sn, S0 + s), (sx * (rg(s) + .1) * c, -(rg(s) + .1) * sn, S0 + s), (sx * xo * .94, -yh * .7, S0 + s), (sx * xo, 0, S0 + s),
                          (sx * xo * .94, yh * .7, S0 + s), (sx * (rg(s) + .1) * c, (rg(s) + .1) * sn, S0 + s), (sx * ri * c, ri * sn, S0 + s)])
        p.loft(rings + [[(sx * (rg(-10.7) + .06), 0, S0 - 10.7)]], "M_Gold")
    for sy in (1, -1):
        rings = []
        for s, a, e in ((-6.4, 40, .42), (-7.2, 30, .34), (-8.0, 17, .25)):
            r = rg(s)
            rings.append([(q * r_ * sin(radians(a)) if q else 0, sy * r_ * (cos(radians(a)) if q else 1), S0 + s)
                          for q, r_ in ((-1, r * .7), (-1, r + e * .6), (0, r + e), (1, r + e * .6), (1, r * .7))])
        p.loft(rings + [[(0, sy * (rg(-8.9) + .08), S0 - 8.9)]], "M_Gold")

    # --- DUOI KIEM: khoi cau det, mui la cham noi quy tu ve co, vong co
    n, rows, RX, RZ, cz = 40, 9, 3.05, 2.4, -28.6 + 2.4
    rings = [[(0, 0, -28.6)]]
    for j in range(1, rows):
        b = -pi / 2 + pi * j / rows
        ring = []
        for i in range(n):
            a = 2 * pi * i / n
            lob = abs(cos(5 * a + .35 * sin(2 * b))) ** .7      # 10 mui la, ranh sac
            r = RX * (.78 + .22 * lob * min(1, 1.6 * cos(b)))
            ring.append((r * cos(b) ** .85 * cos(a), r * cos(b) ** .85 * sin(a), cz + RZ * sin(b)))
        rings.append(ring)
    p.loft(rings + [[(0, 0, cz + RZ)]], "M_Gold")
    rc = 1.95 / k
    p.loft([[(r * cos(2 * pi * i / 20), r * sin(2 * pi * i / 20), z) for i in range(20)]
            for z, r in ((-24.6, rc), (-24.3, rc + .3), (-23.95, rc + .3), (-23.7, rc + .12), (-23.4, rc + .2), (-23.1, rc - .1))], "M_Gold")

    bmesh.ops.scale(p.bm, vec=(k, k, k), verts=p.bm.verts)
    ob = p.finish(38, reliefs)
    cavity(ob)
    return ob


# ---------------------------------------------------------------- do bo hoang
def field_blade(p, tip, top, w0, T, chips, seed, bend=0.0):
    """Luoi cam mui xuong dat. chips: (z, ben, sau, cao)."""
    rnd = random.Random(seed)
    zs = {top - (top - tip) * i / 11 for i in range(11)} | {tip + 3, tip + 8}
    for z, _, _, h in chips:
        zs |= {z - h, z - h * .15, z + h * .7}
    rings = [[(0, 0, tip)]]
    for z in sorted(zs):
        s = (z - tip) / (top - tip)
        w = w0 * lerp_keys([(0, .1), (.05, .42), (.13, .68), (1, 1)], s)
        wl, wr = w * rnd.uniform(.94, 1), w * rnd.uniform(.94, 1)
        for cz, side, dep, h in chips:
            if abs(z - (cz - h * .15)) < 1e-6:
                if side > 0: wr -= dep
                else: wl -= dep
        rings.append(blade_ring(z, wl, wr, T, .11 if s > .3 else .001, .30, dx=bend * max(0, z) ** 2 / 1000))
    p.loft(rings, "M_Rust")


def field_sword_a():
    p = Part("SM_FieldSword_A", ["M_Rust", "M_Leather"])
    G = 62
    field_blade(p, -22, G, 2.9, .38, [(31, 1, .6, 1.5), (45, -1, .45, 1.2)], 3)
    # chan tay thang, hai dau tron: khac han canh chim cua kiem dang cam
    p.loft([[(x, .9 * k * cos(2 * pi * i / 8 + pi / 8), G + .6 + 1.0 * k * sin(2 * pi * i / 8 + pi / 8) + dz) for i in range(8)]
            for x, k, dz in ((-10.5, .72, -.7), (-5, .85, -.2), (-1.8, 1.25, 0), (1.8, 1.25, 0), (5, .85, -.2), (10.5, .72, -.7))], "M_Rust")
    for sx in (1, -1):
        p.ball((sx * 11, 0, G - .15), 1.45, "M_Rust", 7, 4)
    p.tube([(0, 0, G + 1), (0, 0, G + 8), (0, 0, G + 17)], [1.45, 1.6, 1.3], "M_Leather", 10, .85)
    p.helix(G + 2, G + 16.5, 6, 1.5, 1.28, 2.0, .2, "M_Leather", 8)
    p.ball((0, 0, G + 19), 2.7, "M_Rust", 10, 5, (1, .8, 1))
    return p.finish()


def field_sword_b():
    """Sut lon hai ben, cong nhe, gay mot tay chan, lo chuoi thep, mat duoi kiem."""
    p = Part("SM_FieldSword_B", ["M_Rust", "M_Leather"])
    G = 47
    b = .75
    field_blade(p, -16, G, 3.2, .36, [(12, 1, 1.5, 2.6), (22, -1, 1.1, 2.0), (28, 1, .9, 1.6), (37, 1, 1.9, 3.0)], 8, bend=b)
    dx = b * G * G / 1000
    p.loft([[(dx + x, .85 * k * cos(2 * pi * i / 8 + pi / 8), G + .5 + 1.0 * k * sin(2 * pi * i / 8 + pi / 8) + dz) for i in range(8)]
            for x, k, dz in ((-10.8, .9, 2.6), (-8, .85, 1.0), (-4, .95, .1), (-1.5, 1.25, 0), (1.8, 1.25, 0), (3.2, .95, .1))]
           + [[(dx + 4.6, .1, G + 1.1)]], "M_Rust")
    # chuoi thep dep lo ra, dau gay xien
    tang = [[(dx + x + s, y, z + (x * .7 if i == 3 else 0)) for x, y in ((-w, -.32), (w, -.32), (w, .32), (-w, .32))]
            for i, (z, w, s) in enumerate(((G + 1, 1.0, 0), (G + 8, .85, .1), (G + 13, .75, .25), (G + 17.5, .62, .45)))]
    p.loft(tang, "M_Rust")
    # con nua duoi lop da, mot dai tuot
    p.tube([(dx, 0, G + 1), (dx + .05, 0, G + 5), (dx + .1, 0, G + 8.8)], [1.5, 1.6, 1.25], "M_Leather", 9, .85, 5, .06)
    n = len(p.bm.verts)
    p.helix(G + 1.6, G + 9, 3.2, 1.55, 1.32, 2.0, .22, "M_Leather", 10)
    p.bm.verts.ensure_lookup_table()
    for v in p.bm.verts[n:]:
        v.co.x += dx / 100
    p.loft([[(dx + 1.5 + a, y, z) for a, y in ((0, -.7), (.18, -.7), (.18, .7), (0, .7))] if w else [(dx + 3.4, .5, z)]
            for z, a0, w in ((G + 9, 0, 1), (G + 6, 0, 1))] +
           [[(dx + 2.3 + a, y, G + 1.5) for a, y in ((0, -.55), (.18, -.55), (.18, .6), (0, .6))], [(dx + 2.9, .3, G - 4)]], "M_Leather")
    return p.finish()


def spear_head(p, base, d, L=26, w=2.9):
    """Mui giao la, song giua; base la diem hong tra can, d la huong."""
    from mathutils import Vector
    B, d = Vector(base), Vector(d).normalized()
    y = Vector((0, 1, 0))
    x = y.cross(d).normalized()
    p.tube([B - d * 7, B - d * 1, B + d * 2], [2.05, 1.75, 1.0], "M_Rust", 8)
    rings = []
    for s, k in ((.02, .30), (.14, .62), (.30, 1.0), (.5, .84), (.75, .47), (.92, .18)):
        ww, t = w * k, .85 * (1 - .75 * s)
        rings.append([B + d * L * s + x * a + y * b for a, b in ((ww, 0), (ww * .3, t * .55), (0, t), (-ww * .3, t * .55), (-ww, 0), (-ww * .3, -t * .55), (0, -t), (ww * .3, -t * .55))])
    rings.append([B + d * L])
    p.loft(rings, "M_Rust")


def cloth(p, ztop, H, L, seed):
    """Dai vai rach, buoc doc than giao, ru uot va tua thanh 4 luoi. Hai lop nguoc phap tuyen."""
    rnd = random.Random(seed)
    def pt(u, v, side):
        x = 1.6 + L * (u - .16 * u * u) * .80
        z = ztop - v * H * (1 - .18 * u) - L * (.30 * u + .52 * u * u)
        y = 3.6 * sin(5.2 * u + 1.5 * v) * u ** .7 + 1.4 * sin(9 * u + 4 * v) * u + side * .12
        return (x, y, z)
    nv, nu, cut = 8, 6, .42
    tong = [(1.0, .30), (.70, .62), (.90, .45), (.58, .70)]
    jit = {(i, j): (rnd.uniform(-.022, .022), rnd.uniform(-.045, .045)) if 0 < i < nu and 0 < j < nv else (0, 0)
           for i in range(nu + 1) for j in range(nv + 1)}
    for side in (1, -1):
        def quad(f):
            vs = [p.bm.verts.new([c / 100 for c in q]) for q in f]
            p.face(vs if side > 0 else vs[::-1], "M_ClothRed")
        for i in range(nu):
            for j in range(nv):
                c = [pt(cut * a / nu + jit[a, b][0], b / nv + jit[a, b][1], side)
                     for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
                if (i, j) in ((3, 5), (4, 2)):       # lo thung meo: chi giu mot goc tam giac
                    c = [c[0], c[1], c[3]] if i == 3 else [c[1], c[2], c[3]]
                quad(c)
        for k, (ln, bias) in enumerate(tong):
            a, b, m = k / 4, (k + 1) / 4, 5
            for i in range(m):
                def edge(t):
                    u = cut + (ln - cut) * t
                    c = a + (b - a) * (.5 + (bias - .5) * t)
                    hw = (b - a) / 2 * (1 - t) ** .75 * (1 + .22 * sin(11 * t + k * 2) * (t > 0))
                    return pt(u, c - hw, side), pt(u, c + hw, side)
                (a0, b0), (a1, b1) = edge(i / m), edge((i + 1) / m)
                quad([a0, b0, b1, a1] if i < m - 1 else [a0, b0, a1])


def field_spear_a():
    p = Part("SM_FieldSpear_A", ["M_Rust", "M_Wood", "M_Leather", "M_ClothRed"])
    TOP = 184                      # hong tra can; mui o 210, day -20: tong 230 cm
    path = [(0, 0, -20), (0, 0, 0), (.5, .2, 35), (.9, .1, 75), (.6, -.3, 115), (.1, -.1, 150), (0, 0, TOP)]
    p.tube(path, [1.2, 1.75, 1.75, 1.7, 1.65, 1.6, 1.5], "M_Wood", 8, 1, 4, .06)
    spear_head(p, (0, 0, TOP), (0, 0, 1))
    for z in (174, 148):            # day da buoc vai
        p.helix(z - 3, z + 3.5, 3, 1.75, 1.75, 2.0, .3, "M_Leather", 8)
    cloth(p, 175, 28, 74, 2)
    return p.finish(40)


def field_spear_b():
    """Can giao gay gap: goc con cam dat, dau tua gam, nua tren con dinh vai tho go va gap xuong."""
    from mathutils import Vector
    p = Part("SM_FieldSpear_B", ["M_Rust", "M_Wood", "M_Leather"])
    K = 104
    p.tube([(0, 0, -20), (0, 0, 0), (-.5, .2, 40), (-.3, 0, 75), (0, 0, K)], [1.2, 1.9, 1.85, 1.8, 1.75], "M_Wood", 8, 1, 6, .07)
    rnd = random.Random(12)
    for i in range(7):              # dam go tua o vet gay
        a = 2 * pi * i / 7 + .3
        r, h = 1.05, (17, 6, 11, 4, 13, 7, 9)[i]
        c = Vector((r * cos(a), r * sin(a), K - 3))
        t = Vector((cos(a + pi / 2), sin(a + pi / 2), 0)) * .62
        n = Vector((cos(a), sin(a), 0)) * .55
        p.loft([[c - t - n, c + t - n, c + t + n, c - t + n],
                [c + (q * .75) + Vector((0, 0, h * .5)) for q in (-t - n, t - n, t + n, -t + n)],
                [c + n * rnd.uniform(-.5, 1.6) + Vector((0, 0, h + 3))]], "M_Wood")
    d = Vector((sin(radians(152)), .10, cos(radians(152)))).normalized()   # gap xuong
    s = Vector((2.4, .3, K + 1.5))
    p.tube([s - d * 7, s, s + d * 25, s + d * 52, s + d * 70], [0, 1.45, 1.7, 1.6, 1.5], "M_Wood", 8, 1, 9, .07)
    for oy in (-.7, .5):            # tho go noi hai nua
        p.tube([(.6, oy, K - 7), (1.6, oy * 1.3, K + 2.2), (3.4, oy * 1.2, K + .6), s + d * 9 + Vector((0, oy, 0))], [.5, .55, .5, .2], "M_Wood", 4)
    spear_head(p, s + d * 70, d, 24, 2.7)
    p.helix(52, 64, 5, 1.95, 1.95, 2.3, .25, "M_Leather", 8)
    return p.finish(40)


# ---------------------------------------------------------------- rai
P14 = (-7000., 2800.)
def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def placements():
    rnd = random.Random(1914)
    with open(ROUTE, encoding="utf-8-sig") as f:
        R = [(float(r["ue_x_cm"]), float(r["ue_y_cm"])) for r in csv.DictReader(f)]
    def ok(x, y):    # them bien an toan nho so voi vung cam
        return (math.hypot(x - P14[0], y - P14[1]) > 640 and not (abs(x) < 3800 and abs(y) < 4200)
                and min(seg_dist((x, y), a, b) for a, b in zip(R, R[1:])) > 290
                and math.hypot(x, y) < 9550)
    A, B, SA, SB = "SM_FieldSword_A", "SM_FieldSword_B", "SM_FieldSpear_A", "SM_FieldSpear_B"
    # ten, tam, (sigma doc, ngang, goc), danh sach mon (thu tu co dinh)
    clusters = [
        ("mep_nam_P14", (-8650, 3150), (330, 170, 60), [A, SA, B, A, SB, A, SA, B]),
        ("mep_dong_nam", (-7650, 4950), (420, 210, 125), [SA, A, A, B, SB, A, SA, B, A]),
        ("mep_dong", (-5750, 6900), (380, 220, 140), [A, SA, SB, B, A, A]),
        ("mep_tay_nam", (-9150, -600), (380, 130, 95), [A, B, SA, A, SB, B]),
        ("tien_canh_P10_phai", (-7450, -5150), (230, 170, 30), [A, SA, B, A, SB]),
        ("tien_canh_P10_trai", (-8480, -4350), (190, 90, 90), [A, SB, A]),
        ("giua_dong", (-7250, 350), (330, 210, 20), [B, A, SA, A, B, SB]),
        # vet thua dan ve cong: moi diem mot mon, khoang cach co y khong deu
        ("dan_cong", None, None, [((-6350, -350), SA), ((-6050, 620), A), ((-5480, -260), B), ((-5300, 720), A),
                                  ((-4900, -1150), SB), ((-4520, -620), A), ((-4350, -1750), SA), ((-4250, 2750), A)]),
        ("ria_P14", None, None, [((-7750, 3400), A), ((-6750, 3720), B), ((-6050, 3550), SA), ((-6500, 1900), A)]),
        ("dong_bac_P15", (-5150, 4250), (260, 150, 40), [A, B, SA]),
    ]
    out = []
    for name, c, s, items in clusters:
        for it in items:
            for _ in range(5000):
                if c is None:
                    (bx, by), asset = it
                    x, y = bx + rnd.uniform(-130, 130), by + rnd.uniform(-130, 130)
                else:
                    asset, g = it, radians(s[2])
                    u, v = rnd.gauss(0, s[0]), rnd.gauss(0, s[1])
                    x, y = c[0] + u * cos(g) - v * sin(g), c[1] + u * sin(g) + v * cos(g)
                gap = 170 if asset in (SA, SB) else 95
                if ok(x, y) and all(math.hypot(x - o["x"], y - o["y"]) > gap for o in out):
                    break
            else:
                raise RuntimeError("khong dat duoc " + name)
            th = radians(rnd.uniform(5, 15) if asset == SA else rnd.uniform(6, 24.5))
            ph = rnd.uniform(0, 2 * pi)
            ux, uy, uz = sin(th) * cos(ph), sin(th) * sin(ph), cos(th)
            # UE: truc Z cua FRotationMatrix (yaw=0) = (-CR*SP, SR, CR*CP)
            out.append({"asset": asset, "x": round(x, 1), "y": round(y, 1), "z": None,
                        "yaw": round(rnd.uniform(-180, 180), 1),
                        "pitch": round(math.degrees(math.atan2(-ux, uz)), 2),
                        "roll": round(math.degrees(math.asin(uy)), 2),
                        "scale": round(rnd.uniform(.94, 1.07), 3), "group": name, "collide": False,
                        "z_offset": -round(rnd.uniform(5, 15), 1) if rnd.random() < .35 else 0})
    with open(PLACE, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n]\n")
    print("PLACEMENTS", len(out))


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = lambda k, d: av[av.index(k) + 1] if k in av else d
    length, only, OUT = float(opt("--sword-length", SWORD_LENGTH)), "--only-sword" in av, opt("--out", OUT)
    official = OUT.endswith("models/ban-tho/xuat/Weapons")     # xuat thu ra noi khac thi khong ghi de blend
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system, sc.unit_settings.scale_length = 'METRIC', 1
    os.makedirs(OUT, exist_ok=True)
    obs = [f() for f in (lambda: kiem_vong(length), field_sword_a, field_sword_b, field_spear_a, field_spear_b)]
    for ob in obs[:1] if only else obs:
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/{ob.name}.fbx", use_selection=True, apply_unit_scale=True,
                                 apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y',
                                 mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, colors_type='LINEAR')
        print("TRIS", ob.name, len(ob.data.polygons))
    if not only:
        placements()
    # Moi vat giu nguyen goc (0,0,0) nhu khi xuat; moi mon mot collection cho de xem
    for ob in obs:
        c = bpy.data.collections.new(ob.name)
        sc.collection.children.link(c)
        c.objects.link(ob)
        sc.collection.objects.unlink(ob)
    bpy.context.preferences.filepaths.save_version = 0
    if official:
        bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/models/ban-tho/blender/Weapons_mock.blend")
