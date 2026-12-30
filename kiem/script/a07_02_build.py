"""A07 buoc 2: dung LOW (LOD0-2, UV0 rieng) va HIGH (luoi day dich theo hoa van), luu Sword.blend.
blender -b ... -P a07_02_build.py -- <thu muc tam>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, sys, os, json, math
import numpy as np
sys.path.insert(0, DVK+"/models/kiem/script")
import a07_shape as sh
from a07_shape import S0
T = sys.argv[sys.argv.index("--") + 1]
BLEND = DVK+"/models/kiem/blender/Sword.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
pi = np.pi


def collection(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C_LOW, C_PART, C_HIGH = collection("SWORD_LOW"), collection("SWORD_LOW_PARTS"), collection("SWORD_HIGH")


class Grid:
    """Luoi (n,m,3) cm + uv cuc bo (n,m,2) cm; tam huong ra ngoai: center (vector hoac None = truc z)."""
    def __init__(g, name, group, X, Y, Z, U=None, V=None, center=None, dens=1.0, **attr):
        X, Y, Z = np.broadcast_arrays(X, Y, Z)
        g.name, g.group, g.dens = name, group, dens
        g.P = np.stack([X, Y, Z], -1).astype(np.float64)
        g.UV = None if U is None else np.stack(np.broadcast_arrays(U, V), -1).astype(np.float64)
        c = np.stack([0 * X, 0 * X, Z], -1) if center is None else np.asarray(center, float)
        a, b = np.gradient(g.P, axis=0), np.gradient(g.P, axis=1)
        N = np.cross(a, b)
        g.flip = np.sum(N * (g.P - c)) < 0             # N huong vao trong -> dao cot
        if g.flip:
            g.P = g.P[:, ::-1]; g.UV = None if g.UV is None else g.UV[:, ::-1]
            attr = {k: v[:, ::-1] for k, v in attr.items()}
        g.attr = attr
        if g.UV is not None:                           # khong de dao uv bi lat guong
            u, v = np.gradient(g.UV, axis=0), np.gradient(g.UV, axis=1)
            if np.sum(u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]) < 0:
                g.UV[..., 0] *= -1

    def faces(g, off):
        n, m = g.P.shape[:2]
        i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel() + off
        return np.stack([i, i + m, i + m + 1, i + 1], 1)


# ------------------------------------------------------------------ LOW
SB = {0: [-2, 0, 1.2, 1.9, 2.6, 3.7, 4.75, 5.15, 6.5, 8, 9.6, 16, 23, 30, 37, 44], 1: [-2, 0, 1.2, 2.6, 4.75, 5.15, 8, 9.6, 23, 44], 2: [-2, 0, 2.6, 4.95, 9.6, 44]}
SL = {0: [44, 50.5, 57, 67, 77, 84, 91, 97, 103, 106, 109, 111.4, 113], 1: [44, 57, 77, 91, 103, 109, 113], 2: [44, 77, 103, 113]}


def low_grids(lod):
    G = []
    cb = {0: [4, 3, 2, 1, 0], 1: [4, 2, 1, 0], 2: [4, 2]}[lod]
    for tag, rows, dn in (("bladeU", SB[lod], 1.15), ("bladeL", SL[lod], .80)):
        kx, ky = sh.blade_knots(rows)
        x = np.concatenate([-kx[:, cb], kx[:, cb[::-1]][:, (1 if cb[-1] == 0 else 0):]], 1)
        y = np.concatenate([ky[:, cb], ky[:, cb[::-1]][:, (1 if cb[-1] == 0 else 0):]], 1)
        s = np.array(rows)[:, None]
        for sg in (1, -1):
            G.append(Grid(f"{tag}{'F' if sg > 0 else 'B'}", "blade", sg * x, sg * y, S0 + s, x, s, dens=dn))
    xr = {0: sh.ARM_ROWS, 1: [1.6, 5.8, 8.6, 10.6, 12.2, 13.55, 14.15], 2: [1.6, 8.0, 11.2, 14.15]}[lod]
    c = {0: range(8), 1: [0, 2, 5, 7], 2: [0, 7]}[lod]
    X, S, Y = sh.arm(xr, np.array(list(c), float))
    if lod == 2: Y = Y / .6 * .95
    for sx in (1, -1):
        for sy in (1, -1):
            G.append(Grid(f"arm{sx}{sy}", "arm", sx * X, sy * Y, S0 + S, X, S, dens=1.3))
        cen = np.array([sx * 8, 0, S0 - 3.8])
        for nm, px, ps, py in (("top", X[:, 0], S[:, 0], Y[:, 0]), ("bot", X[:, -1], S[:, -1], Y[:, -1]), ("cap", X[-1], S[-1], Y[-1])):
            L = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(ps)))]
            yy = np.stack([py, -py], 1)
            G.append(Grid(f"wall{nm}{sx}", "arm", sx * px[:, None], yy, S0 + ps[:, None], L[:, None], yy, center=cen, dens=.75))
    sb = {0: [-7.6, -7.1, -6.4, -5.6, -4.8, -4.0, -3.3, -2.6, -2.0, -1.7, -1.4, -1.12, -.84, -.55, -.25, .15, .55, .9], 1: [-7.6, -6.4, -4.8, -3.3, -1.9, -1.12, -.3, .9], 2: [-7.6, -4.8, -2, .9]}[lod]
    nt = {0: 13, 1: 7, 2: 5}[lod]
    for k, sg in ((0, 'F'), (1, 'B')):
        # goc dat theo x deu hon de bat hoc tron
        q = np.linspace(-1, 1, nt); th = pi / 2 + np.sign(q) * (np.abs(q) ** 1.0) * pi / 2 + k * pi
        x, y, s = sh.boss(th, np.array(sb))
        d = np.sqrt(np.diff(x, axis=1) ** 2 + np.diff(y, axis=1) ** 2)
        a = np.concatenate([np.zeros((len(sb), 1)), np.cumsum(d, 1)], 1); a -= a[:, -1:] / 2
        G.append(Grid(f"boss{sg}", "boss", x, y, S0 + s, a, s * 1.03, dens=1.2))
    for sx in (1, -1):
        r = {0: range(7), 1: [0, 1.5, 3, 6], 2: [0, 2, 6]}[lod]; c = {0: range(7), 1: [0, 1, 3, 5, 6], 2: [0, 3, 6]}[lod]
        x, y, s = sh.horn(np.array(list(r), float), np.array(list(c), float))
        X6, Y6, _ = sh.horn(np.array(list(r), float), np.arange(7.))
        a = np.concatenate([np.zeros((len(x), 1)), np.cumsum(np.hypot(np.diff(X6, axis=1), np.diff(Y6, axis=1)), 1)], 1)
        a = np.stack([np.interp(list(c), range(7), q - q[3]) for q in a]); vx, vs = x[:, len(x[0]) // 2], s[:, 0]
        v = np.r_[0, np.cumsum(np.hypot(np.diff(X6[:, 3]), np.diff(vs)))]
        G.append(Grid(f"horn{sx}", "horn", sx * x, y, S0 + s, a, v[:, None], dens=1.0))
    if lod < 2:
        for sy in (1, -1):
            c = {0: range(5), 1: [0, 2, 4]}[lod]
            x, y, s = sh.leaf(np.arange(5.), np.array(list(c), float))
            G.append(Grid(f"leaf{sy}", "leaf", x, sy * y, S0 + s, x * 1.2, s, dens=1.0))
    nz = {0: 58, 1: 26, 2: 11}[lod]
    z = np.linspace(*sh.GRIP_Z, nz)
    lc = np.array({0: [-60, -50, -37, -22, -7, 7, 22, 37, 50, 60], 1: [-60, -37, 0, 37, 60], 2: [-60, 0, 60]}[lod], float)
    RM = 1.62; al = math.atan(2 * pi * RM / sh.PITCH); ca, sa = math.cos(al), math.sin(al)
    for q in range(3):
        a = np.radians(lc)[None] + 2 * pi * q / 3 - 2 * pi * z[:, None] / sh.PITCH
        r = sh.env(z)[:, None] * sh.strand(lc)[None]
        ux, uz = RM * 1.22 * np.radians(lc)[None], z[:, None]
        G.append(Grid(f"grip{q}", "grip", r * np.cos(a), r * np.sin(a), z[:, None], ux * ca, uz / ca + ux * sa, dens=.98))
    na, nb = {0: (40, 4), 1: (20, 3), 2: (10, 2)}[lod]
    for nm, b0, b1 in (("A", -pi / 2, -.12), ("B", -.12, pi / 2 * .72)):
        b = np.linspace(b0, b1, nb + 1); a = np.linspace(0, 2 * pi, na + 1)
        x, y, zz, _ = sh.pommel(a[None], b[:, None])
        rad = (b - b0 if nm == "A" else b1 + .45 - b)[:, None] * 2.75
        G.append(Grid(f"pommel{nm}", "pommel", x, y, zz, rad * np.cos(a), rad * np.sin(a), center=(0, 0, sh.PC), dens=.95))
    cz = np.array(sh.COLLAR)[{0: slice(None), 1: [0, 1, 2, 4, 5], 2: [0, 2, 5]}[lod]]
    a = np.linspace(0, 2 * pi, {0: 20, 1: 12, 2: 8}[lod] + 1)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(cz, axis=0).T))]
    G.append(Grid("collar", "collar", cz[:, 1:] * np.cos(a), cz[:, 1:] * np.sin(a), cz[:, :1], a * 2.05, L[:, None], dens=.85))
    if lod < 2:
        for sx in (1, -1):
            a, b = np.linspace(0, 2 * pi, (10 if lod == 0 else 6) + 1), np.linspace(-pi / 2, pi / 2, 6 if lod == 0 else 4)
            G.append(Grid(f"lump{sx}", "lump", sx * 3.35 + .62 * np.cos(b)[:, None] * np.cos(a), 1.05 * np.cos(b)[:, None] * np.sin(a), S0 - 2.0 + .53 * np.sin(b)[:, None],
                          a * .85, (b * .56)[:, None], center=(sx * 3.35, 0, S0 - 2), dens=.7))
    return G


def low_mesh(name, grids, coll, xf=None):
    V, F, U, off, isl = [], [], [], 0, []
    for gi, g in enumerate(grids):
        q = g.faces(off)
        tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        V.append(g.P.reshape(-1, 3) / 100); F.append(tri)
        uv = g.UV.reshape(-1, 2) * g.dens
        if xf: uv = uv @ np.array(xf[g.name][0]) + np.array(xf[g.name][1])
        U.append(uv); isl += [gi] * len(tri); off += len(V[-1])
    V, F, U = np.concatenate(V), np.concatenate(F), np.concatenate(U)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist())
    l = me.uv_layers.new(name="UV0"); l.data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel())
    a = me.attributes.new("island", 'INT', 'FACE'); a.data.foreach_set("value", np.array(isl, np.int32))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-6)
    uvl = bm.loops.layers.uv[0]
    for e in bm.edges:                                 # sac: goc lon, hoac duong noi UV co goc vua
        if len(e.link_faces) == 2:
            ang = e.calc_face_angle(0)
            f1, f2 = e.link_faces
            isle = bm.faces.layers.int["island"]
            e.smooth = not (ang > math.radians(62) or (f1[isle] != f2[isle] and ang > math.radians(28)))
    for fc in bm.faces: fc.smooth = True
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.get("Sword") or bpy.data.materials.new("Sword")
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    return ob


g0 = low_grids(0)
tmp = low_mesh("tmp", g0, C_LOW)
bpy.context.view_layer.objects.active = tmp; tmp.select_set(True)
isl = np.zeros(len(tmp.data.polygons), np.int32); tmp.data.attributes["island"].data.foreach_get("value", isl)
nl = len(tmp.data.loops); u0 = np.zeros(nl * 2, np.float32); tmp.data.uv_layers[0].data.foreach_get("uv", u0)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False,
                        margin_method='FRACTION', margin=16.5 / 2048, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
u1 = np.zeros(nl * 2, np.float32); tmp.data.uv_layers[0].data.foreach_get("uv", u1)
u0, u1 = u0.reshape(-1, 2).astype(float), u1.reshape(-1, 2).astype(float)
li = np.repeat(isl, 3)
xf, err = {}, 0
for i, g in enumerate(g0):                             # bien doi dong dang cua tung dao -> dung lai cho LOD1/2
    a, b = u0[li == i], u1[li == i]
    M, *_ = np.linalg.lstsq(np.c_[a, np.ones(len(a))], b, rcond=None)
    err = max(err, np.abs(np.c_[a, np.ones(len(a))] @ M - b).max())
    xf[g.name] = (M[:2].tolist(), M[2].tolist())
print("UV pack sai so", err, "ti le px/cm", {g.name: round(2048 * g.dens * math.sqrt(abs(np.linalg.det(np.array(xf[g.name][0])))), 1) for g in g0})
bpy.data.objects.remove(tmp)
json.dump(xf, open(T + "/uv_xf.json", "w"))
for lod, nm in enumerate(("SM_KiemVong", "SM_KiemVong_LOD1", "SM_KiemVong_LOD2")):
    o = low_mesh(nm, g0 if lod == 0 else low_grids(lod), C_LOW, xf); print("TRIS", nm, len(o.data.polygons))
for grp in dict.fromkeys(g.group for g in g0):
    low_mesh("LOW_" + grp, [g for g in g0 if g.group == grp], C_PART, xf)

if "--low" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=T + "/low_test.blend"); raise SystemExit


# ------------------------------------------------------------------ HIGH
class Orn:
    def __init__(o, name):
        o.d = dict(np.load(f"{T}/orn_{name}.npz")); o.x0, o.s0, o.p = float(o.d['x0']), float(o.d['s0']), float(o.d['ppc'])

    def __call__(o, key, X, S):
        a = o.d[key]; u, v = (X - o.x0) * o.p, (S - o.s0) * o.p
        u, v = np.clip(u, 0, a.shape[1] - 1.001), np.clip(v, 0, a.shape[0] - 1.001)
        i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j
        return (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv


def disp(X, Y, Z, H):
    """Dich theo phap tuyen luoi (huong ra ngoai truc)."""
    P = np.stack(np.broadcast_arrays(X, Y, Z), -1).astype(float)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)
    c = P.copy(); c[..., :2] = 0
    if np.sum(N * (P - c)) < 0: N = -N
    P = P + N * H[..., None]
    return P[..., 0], P[..., 1], P[..., 2]


HG = []
one = lambda a: np.ones_like(a)
zer = lambda a: np.zeros_like(a)
def add(name, grp, X, Y, Z, gold, silver, ground, scr=None, center=None):
    X = np.broadcast_to(X, np.broadcast(X, Y, Z).shape)
    full = lambda a: np.broadcast_to(a, X.shape)
    HG.append(Grid(name, grp, X, Y, Z, center=center, gold=full(gold), silver=full(silver), ground=full(ground), scr=full(zer(X) if scr is None else scr)))

ob_, os_ = Orn("blade"), (Orn("steelF"), Orn("steelB"))
for tag, s, n in (("U", np.arange(-2, 44.001, .026), 330), ("L", np.r_[np.arange(44, 112.6, .036), 112.8, 113], 170)):
    u = np.linspace(-1, 1, n)
    x = u[None] * sh.f(sh.W, s)[:, None]; S = np.repeat(s[:, None], n, 1); y = sh.blade_y(x, s)
    for k, sg in ((0, 1), (1, -1)):
        go, gr = (ob_("gold", x, S), ob_("ground", x, S)) if tag == "U" else (zer(x), zer(x))
        st = np.clip(1 - go - gr, 0, 1); e = os_[k]
        H = (ob_("H", x, S) if tag == "U" else 0) + st * (e("dent", x, S) - .006 * e("scr", x, S))
        g = sh.f(sh.Gk, s)[:, None] * .8                 # hai chi khac doc long luoi, noi tiep mui khung
        H = H - .03 * np.exp(-((np.abs(x) - g * .72) / .035) ** 2) * np.clip((S - 41) / 1.5, 0, 1) * np.clip((101 - S) / 6, 0, 1)
        yy = np.maximum(y + H, 0) if True else y
        add(f"hb{tag}{k}", "blade", sg * x, sg * yy, S0 + S, go, zer(x), gr, e("scr", x, S) * st)
oa = Orn("arm")
xr = np.unique(np.r_[np.arange(1.6, 13.5, .024), np.linspace(13.5, 13.72, 16), np.linspace(13.72, 14.15, 20)])
c = np.concatenate([np.linspace(0, 1, 9)[:-1], np.linspace(1, 2, 20)[:-1], np.linspace(2, 3, 8)[:-1], np.linspace(3, 4, 230)[:-1], np.linspace(4, 5, 8)[:-1], np.linspace(5, 6, 20)[:-1], np.linspace(6, 7, 9)])
X, S, Y = sh.arm(xr, c)
def blur(a, k, ax):
    for _ in range(k):
        b = a.copy(); s1 = [slice(None)] * 2; s2 = list(s1); s0_ = list(s1); s1[ax], s2[ax], s0_[ax] = slice(2, None), slice(None, -2), slice(1, -1)
        b[tuple(s0_)] = .25 * a[tuple(s1)] + .25 * a[tuple(s2)] + .5 * a[tuple(s0_)]; a = b
    return a
Y = blur(blur(Y, 3, 1), 2, 0)
H = oa("H", X, S); go, si, gr = oa("gold", X, S), oa("silver", X, S), oa("ground", X, S)
for sx in (1, -1):
    for sy in (1, -1):
        add(f"ha{sx}{sy}", "arm", sx * X, sy * (Y + H), S0 + S, go, si, gr)
    X0, S_0, Y0 = sh.arm(xr, np.array([0., 7.])); Xc, Sc, Yc = sh.arm(np.array([14.15]), np.linspace(0, 7, 260))
    t = np.linspace(-1, 1, 60)
    for nm, px, ps, py in (("t", X0[:, 0], S_0[:, 0], Y0[:, 0]), ("b", X0[:, 1], S_0[:, 1], Y0[:, 1]), ("c", Xc[0], Sc[0], Yc[0])):
        L = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(ps)))]
        n2 = np.stack([-np.gradient(ps), np.gradient(px)], 1); n2 /= np.linalg.norm(n2, axis=1, keepdims=True)
        if np.sum(n2 * np.stack([px - 8, ps + 3.8], 1)) < 0: n2 = -n2
        lat = np.abs(t)[None]
        H2 = -.05 * np.exp(-((lat - .62) / .07) ** 2) + .05 * np.sqrt(np.clip(1 - ((lat * .55) / .16) ** 2, 0, 1)) * (.55 + .45 * np.cos(L[:, None] * 9))
        add(f"hw{nm}{sx}", "arm", sx * (px[:, None] + n2[:, :1] * H2), py[:, None] * t[None], S0 + ps[:, None] + n2[:, 1:] * H2,
            np.ones(H2.shape), zer(H2), zer(H2), center=(sx * 8, 0, S0 - 3.8))
oo = Orn("boss")
s = np.linspace(-7.6, .9, 430)
for k in (0, 1):
    x, y, S = sh.boss(np.linspace(0, pi, 420) + k * pi, s)
    fade = np.clip(np.abs(y) / .5, 0, 1)
    H = oo("H", x, S) * fade
    hole = np.clip((.66 - np.hypot(np.abs(x) - sh.HOLE[0], S - sh.HOLE[1])) * 25, 0, 1)
    px, py, pz = disp(x, y, S0 + S, H)
    go, si = oo("gold", x, S), oo("silver", x, S)
    # nen khoi giua la vang toi, chi hoc tron la nen den
    add(f"hs{k}", "boss", px, py, pz, np.clip(np.maximum(go, .55) * (1 - si) * (1 - hole) + go * hole, 0, 1), si, np.maximum(hole * (1 - si), (1 - go) * .45 * (1 - si)))
for sx in (1, -1):
    x, y, S = sh.horn(np.linspace(0, 6, 300), np.linspace(0, 6, 240))
    cc = np.linspace(0, 6, 240)[None] - 3; row = np.linspace(0, 6, 300)[:, None]
    y = blur(y, 4, 1); x = blur(x, 4, 1)
    H = -.055 * (np.exp(-((np.abs(cc) - .55) / .13) ** 2) + np.exp(-((np.abs(cc) - 1.25) / .13) ** 2)) + .05 * np.exp(-(cc / .16) ** 2) + .03 * np.cos(row * 6 - np.abs(cc) * 3) * (np.abs(cc) > .65) * (np.abs(cc) < 1.2)
    px, py, pz = disp(x, y, S0 + S, H * np.clip((6 - row) / 1.2, 0, 1)); add(f"hh{sx}", "horn", sx * px, py, pz, one(px), zer(px), zer(px))
for sy in (1, -1):
    x, y, S = sh.leaf(np.linspace(0, 4, 160), np.linspace(0, 4, 160)); cc = np.linspace(-2, 2, 160)[None]; row = np.linspace(0, 4, 160)[:, None]
    H = .05 * np.exp(-(cc / .12) ** 2) - .04 * np.exp(-((np.abs(cc) - .3) / .1) ** 2) + .02 * np.cos(row * 14 - np.abs(cc) * 5) * (np.abs(cc) > .4) * (np.abs(cc) < 1)
    px, py, pz = disp(x, y, S0 + S, H * np.clip(4 - row, 0, 1)); add(f"hl{sy}", "leaf", px, sy * py, pz, one(px), zer(px), zer(px))
z = np.linspace(*sh.GRIP_Z, 1150); lc = np.linspace(-60, 60, 150)
rgn = np.random.default_rng(5)
for q in range(3):
    a = np.radians(lc)[None] + 2 * pi * q / 3 - 2 * pi * z[:, None] / sh.PITCH
    al = np.abs(lc)[None]
    r = sh.strand(lc)[None] - .024 * np.exp(-((al - 34) / 2.4) ** 2)
    r = np.maximum(r, .49 + .085 * np.sqrt(np.clip(1 - ((60 - al) / 7.5) ** 2, 0, 1)) * (.80 + .20 * np.cos(z[:, None] * 17 + al * .25)))      # day xoan nho trong ranh
    ph = rgn.uniform(0, 6, 4)
    r = r + .004 * np.sin(z[:, None] * 2.1 + ph[0] + lc[None] * .05) + .003 * np.sin(z[:, None] * 5.3 + ph[1] - lc[None] * .09)
    r = r * sh.env(z)[:, None]
    add(f"hg{q}", "grip", r * np.cos(a), r * np.sin(a), z[:, None], zer(r), one(r), zer(r))
a = np.linspace(0, 2 * pi, 641)[None]; b = np.linspace(-pi / 2, pi / 2 * .72, 330)[:, None]
x, y, zz, q = sh.pommel(a, b); q = np.broadcast_to(q, x.shape); aq = np.abs(q); fd = np.clip(np.cos(b) * 2 - .25, 0, 1)
H = fd * (.07 * np.exp(-(q / .10) ** 2) - .10 * np.exp(-((1 - aq) / .10) ** 2) + .035 * np.cos(b * 26 - aq * 7) * np.clip(aq * 5 - .7, 0, 1) * np.clip((.85 - aq) * 6, 0, 1) - .04 * np.exp(-((aq - .85) / .05) ** 2))
pol = b + pi / 2                                       # hoa thi o day duoi kiem
H = H + np.where(pol < .48, .05 * np.cos(a * 8) * np.sin(np.clip(pol / .48, 0, 1) * pi) - .10 * np.exp(-((pol - .48) / .05) ** 2) + .10 * np.sqrt(np.clip(1 - (pol / .16) ** 2, 0, 1)), 0)
P = np.stack(np.broadcast_arrays(x, y, zz), -1); N = P - [0, 0, sh.PC]; N = N / np.linalg.norm(N, axis=-1, keepdims=True); P = P + N * H[..., None]
add("hp", "pommel", P[..., 0], P[..., 1], P[..., 2], one(H), zer(H), zer(H), center=(0, 0, sh.PC))
cz = np.array(sh.COLLAR); t = np.linspace(0, 5, 110); a = np.linspace(0, 2 * pi, 700)[None]
rr = np.interp(t, range(6), cz[:, 1])[:, None] + .05 * np.exp(-((t[:, None] - 1.5) / .28) ** 2) * np.cos(a * 48); zc = np.interp(t, range(6), cz[:, 0])[:, None]
add("hc", "collar", rr * np.cos(a), rr * np.sin(a), zc, np.ones(rr.shape), zer(rr), zer(rr))
for sx in (1, -1):
    a, b = np.linspace(0, 2 * pi, 180)[None], np.linspace(-pi / 2, pi / 2, 100)[:, None]
    k = 1 + .10 * np.cos(4 * a + b * 4) * np.cos(b)
    add(f"hu{sx}", "lump", sx * 3.35 + .62 * k * np.cos(b) * np.cos(a), 1.05 * k * np.cos(b) * np.sin(a), S0 - 2 + .53 * k * np.sin(b), one(k), zer(k), zer(k), center=(sx * 3.35, 0, S0 - 2))


def curvature(P, step):
    """Do cong trung binh co dau (loi +, lom -), chuan hoa theo buoc luoi thuc."""
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)
    out = 0
    for ax in (0, 1):
        d = np.linalg.norm(np.gradient(P, axis=ax), axis=-1); k = max(1, int(round(step / max(np.median(d), 1e-6))))
        idx = np.arange(P.shape[ax]); lo, hi = np.clip(idx - k, 0, None), np.clip(idx + k, None, len(idx) - 1)
        A, B_ = np.take(P, lo, ax), np.take(P, hi, ax)
        L = np.linalg.norm(A - P, axis=-1) * np.linalg.norm(B_ - P, axis=-1)
        edge = np.ones(P.shape[ax]); edge[:k] = edge[-k:] = 0
        out = out - np.sum((A + B_ - 2 * P) * N, -1) / np.maximum(L, 1e-9) * (edge[:, None] if ax == 0 else edge[None])
    return out                                          # 1/cm


nv = 0
for grp in dict.fromkeys(g.group for g in HG):
    gs = [g for g in HG if g.group == grp]
    V = np.concatenate([g.P.reshape(-1, 3) for g in gs]) / 100
    off = np.cumsum([0] + [g.P.shape[0] * g.P.shape[1] for g in gs])
    F = np.concatenate([g.faces(o) for g, o in zip(gs, off)])
    me = bpy.data.meshes.new("HIGH_" + grp)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    def attr(n, arrs):
        at = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT')
        at.data.foreach_set("color", np.concatenate([np.stack([x.reshape(-1) for x in q] + [np.ones(q[0].size)], 1) for q in arrs]).astype(np.float32).ravel())
    attr("MatID", [(g.attr["gold"], g.attr["silver"], g.attr["ground"]) for g in gs])
    cur = []
    for g in gs:
        c1, c2 = curvature(g.P, .035), curvature(g.P, .10)
        cur.append((np.clip(c1 / 24 + .5, 0, 1), np.clip(c2 / 12 + .5, 0, 1), g.attr["scr"]))
    attr("Curv", cur)
    C_HIGH.objects.link(bpy.data.objects.new("HIGH_" + grp, me)); nv += len(V)
    print("HIGH", grp, len(V), "dinh")
print("HIGH tong dinh", nv)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
