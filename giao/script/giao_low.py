"""GIAO - luoi LOW: tu giac chay theo dang, LOD0-2, UV0. Khung Grid/weld lay tu riu_low."""
import bpy, bmesh, math
import numpy as np
import giao_shape as sh
pi = np.pi; PX = sh.PX


class Grid:
    """luoi (n,m,3) cm, uv (n,m,2) cm; ref = huong ra ngoai; isl = ten dao UV (nhieu Grid chung dao neu lien nhau)"""
    def __init__(g, name, group, P, UV, ref, dens=1., isl=None, **attr):
        g.name, g.group, g.dens, g.isl = name, group, dens, isl or name
        g.P = np.stack(np.broadcast_arrays(*P), -1).astype(float); g.UV = None if UV is None else np.stack(np.broadcast_arrays(*UV), -1).astype(float)
        N = np.cross(np.gradient(g.P, axis=0), np.gradient(g.P, axis=1)); g.flip = np.sum(N * np.asarray(ref, float)) < 0
        attr = {k: np.broadcast_to(v, g.P.shape[:2]) for k, v in attr.items()}
        if g.flip: g.P = g.P[:, ::-1]; g.UV = None if g.UV is None else g.UV[:, ::-1]; attr = {k: v[:, ::-1] for k, v in attr.items()}
        g.attr = attr
        if g.UV is not None:
            u, v = np.gradient(g.UV, axis=0), np.gradient(g.UV, axis=1)
            if np.sum(u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]) < 0: g.UV = g.UV * [-1, 1]
    def faces(g, off):
        n, m = g.P.shape[:2]; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel() + off; return np.stack([i, i + m, i + m + 1, i + 1], 1)


arc = lambda *c: np.r_[0, np.cumsum(np.sqrt(sum(np.diff(a) ** 2 for a in c)))]
def wall(add, n, grp, f, u, dens=.9, L=None):
    """vach noi mat truoc va mat sau doc theo mep f(u)->x,y,z ; huong ra ngoai tinh theo chieu cho san"""
    x, y, z, r = f(u); D = np.linspace(u[0], u[-1], 1200); X, _, Z, _ = f(D); L = np.interp(u, D, arc(X, Z)); add(n, grp, (x[:, None], y[:, None] * [[-1, 1]], z[:, None]), (L[:, None], y[:, None] * [[-1, 1]]), r[:, None], dens=dens)
def edge_f(fn, c, sgn):
    """mep cot c cua be mat fn(u, c); phap tuyen = ra xa cot ben canh * sgn"""
    def f(u):
        x, y, z = fn(u, np.array([c, abs(c - .5)])); d = np.stack([x[:, 0] - x[:, 1], 0 * x[:, 0], z[:, 0] - z[:, 1]], -1) * sgn; return x[:, 0], y[:, 0], z[:, 0], d
    return f


def grids(lod, hi=False):
    G = []; add = lambda *a, **k: G.append(Grid(*a, **k)); K5 = np.arange(5.) if lod == 0 else np.array([0, 1, 3, 4.]) if lod == 1 else np.array([0, 1., 4])
    s17 = 1 / 17.; UH = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13.99, 14.01, 15, 16, 17] if lod < 2 else [0, 2, 3, 5, 8, 11, 12, 13.99, 14.01, 17]
    UH = np.array(UH) * s17; UH[UH * 17 == 13.99] = 13 * s17; UH = np.unique(np.round(np.where(np.abs(UH * 17 - 14.01) < .001, 14 * s17, UH), 9))
    if lod == 0: UH = np.unique(np.r_[UH, np.array([4.5, 5.5, 6.5, 7.5, 8.5]) * s17])
    R = lambda u, c: sh.blade(u, c); LA = lambda u, c: sh.blade(u, c, -1, 'A'); LB = lambda u, c: sh.blade(u, c, -1, 'B')
    uA, uB = np.r_[UH[UH < sh.UA - 1e-6], sh.UA], np.r_[sh.UB, UH[UH > sh.UB + 1e-6]]
    for sy, s in ((-1, 'F'), (1, 'B')):
        for n, f, u in (('R', R, UH), ('A', LA, uA), ('L', LB, uB)): x, y, z = f(u, K5); add('b' + n + s, 'luoi', (x, sy * y, z), (x, z), (0, sy, 0), isl='luoi' + s)
    h0, h1 = 8 * s17, 12 * s17
    for n, f, a, b in (('R', R, h0, h1), ('A', LA, h0, sh.UA), ('L', LB, sh.UB, h1)): u = np.unique(np.r_[UH[(UH >= a - 1e-6) & (UH <= b + 1e-6)], a, b]); wall(add, 'h' + n, 'luoi', edge_f(f, 4., 1), u)
    for n, f, u0, sg in (('A', LA, sh.UA, -1), ('L', LB, sh.UB, 1)):                    # hai mat vet nut
        def g(c, f=f, u0=u0, sg=sg): x, y, z = f(np.array([u0]), c); return x[0], y[0], z[0], np.tile([0, 0, sg], (len(c), 1)).astype(float)
        wall(add, 'n' + n, 'luoi', g, K5)
    # --- mui chan
    U = np.arange(10) / 9. if lod < 2 else np.array([0, 2, 3, 7, 8, 9]) / 9.
    if lod == 0: U = np.unique(np.r_[U, np.array([4.5, 5.5, 6.5]) / 9])
    for sy, s in ((-1, 'F'), (1, 'B')):
        for sd in (1, -1): x, y, z = sh.foot(U, K5, sd); add(f'f{sd}{s}', 'chan', (x, sy * y, z), (x, z), (0, sy, 0), isl='chan' + s, dens=1.15)
    for sd in (1, -1):
        f = lambda u, c, sd=sd: sh.foot(u, c, sd); wall(add, f'fi{sd}', 'chan', edge_f(f, 4., 1), U[(U >= 2 / 9 - 1e-6) & (U <= 8 / 9 + 1e-6)]); wall(add, f'fo{sd}', 'chan', edge_f(f, 0., 1), U)
    # --- canh, vay
    for nm, T, grp, dn in (('w', sh.WING, 'canh', 1.35), ('v', sh.FWING, 'canhchan', 1.35), ('t', sh.FIN, 'vay', 1.1)):
        n = len(T); U = np.arange(n) / (n - 1.) if lod < 2 else np.unique(np.round(np.linspace(0, n - 1, 5))) / (n - 1.); c = np.arange(4.) if lod == 0 else np.array([0, 1.5, 3]) if lod == 1 else np.array([0, 3.])
        for sd in (1, -1):
            f = lambda u, c, T=T, sd=sd: sh.plate(T, u, c, sd)
            for sy, s in ((-1, 'F'), (1, 'B')): x, y, z = f(U, c); add(f'{nm}{sd}{s}', grp, (x, sy * y, z), (x, z), (0, sy, 0), dens=dn)
            for k, q in (('u', 0.), ('d', 3.)):
                if nm != 't' or k == 'u': wall(add, f'{nm}{sd}{k}', grp, edge_f(f, q, 1), U)
    # --- khoi dau, khoi chan (elip), noi UV o hai ben hong: hai dao truoc/sau
    for nm, T, grp, k in (('kd', sh.BODY, 'khoi', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]), ('kc', sh.FBODY, 'khoichan', [0, 1, 2, 3, 4, 5, 6, 7])):
        y = T[k if lod == 0 else k[::2] + ([k[-1]] if k[::2][-1] != k[-1] else []) if lod == 1 else k[::3] + ([k[-1]] if k[::3][-1] != k[-1] else []), 0]
        e = sh.ell(T, y); th = np.linspace(0, pi, [9, 7, 4][lod]); z = sh.wz(y); YY = np.linspace(y[0], y[-1], 800); EE = sh.ell(T, YY)[:, 1]; L = np.interp(y, YY, arc(EE, sh.wz(YY))); L = L - L[-1]
        for sy, s in ((-1, 'F'), (1, 'B')):
            X, Y = e[:, :1] * PX * np.cos(th), sy * e[:, 1:] * np.sin(th); TT = np.linspace(0, pi, 721); w = np.stack([np.interp(th, TT, arc(a * PX * np.cos(TT), b * np.sin(TT))) for a, b in e]); w = w - w[:, -1:] / 2
            add(nm + s, grp, (X, Y, z[:, None]), (w, L[:, None]), np.stack([np.cos(th), sy * np.sin(th), 0 * th], -1)[None], dens=1.2)
    # --- dai vang, mo
    for sy, s in ((-1, 'F'), (1, 'B')):
        for nm, T, ft, n in (('s1', sh.ST1, 0, 20), ('s2', sh.ST2, 0, 20), ('qR', sh.FS, 1, 9), ('qL', sh.FS, 1, 9)):
            t = np.linspace(0, 1, [n, n // 2, n // 4 + 1][lod]); a = [np.array([-1, -.62, 0, .62, 1]), np.array([-1, 0, 1.]), np.array([-1, 0, 1.])][lod]; sd = -1 if nm == 'qL' else 1; x, y, z = sh.strand(T, t, a, sd, bool(ft))
            TT = np.linspace(0, 1, 800); q = sh.strand(T, TT, np.array([0.]), sd, bool(ft)); L = np.interp(t, TT, arc(*[v[:, 0] for v in q])); wd = sh.spl(t, np.linspace(0, 1, len(T)), T)[:, 2:3] * PX * 1.35
            add(nm + s, nm, (x, sy * y, z), (L[:, None], wd * a), (0, sy, 0), dens=1.25)
        for nm, T, ft in (('mo', sh.BEAK, False), ('mc', sh.FBEAK, True)):
            y = T[:, 0] if lod < 2 else T[[0, 2, 4], 0]; v = np.array([-1, -.5, 0, .5, 1]) if lod == 0 else np.array([-1, 0, 1.]); x, d, z = sh.beak(T, y, v, ft); add(nm + s, nm, (x, sy * d, z), (x * 1.25, z), (0, sy, 0), dens=1.2)
    # --- truc
    nt = [16, 10, 6][lod]; th = np.linspace(0, 2 * pi, nt + 1) + pi / 2
    for n, kind, T in sh.LATHE:
        T = np.array(T, float); k = list(range(len(T))) if lod == 0 else [0] + [i for i in range(1, len(T) - 1) if kind in ('vong', 'num') and i % (2 if lod == 1 else 4) == 0] + [len(T) - 1]
        y, r = T[k, 0], T[k, 1] * PX; yy = np.linspace(T[0, 0], T[-1, 0], 3000); rr = sh.lat_r(T, yy) * PX; L = np.interp(y, yy, arc(rr, sh.wz(yy)))
        add('l' + n, 'truc', (r[:, None] * np.cos(th), r[:, None] * np.sin(th), sh.wz(y)[:, None]), ((th[None] - th[0]) * rr.mean(), L[:, None]), np.stack([np.cos(th), np.sin(th), 0 * th], -1)[None], dens=.85 if kind == 'than' else 1.12)
    return G


def weld(P, g):
    k = np.c_[np.round(P / .002).astype(np.int64), g]; _, a, b = np.unique(k, axis=0, return_index=True, return_inverse=True); return a, b.ravel()
OFF = np.array([1.37, .61]) * 40
def low_mesh(name, gs, coll, xf=None, tri=True, mat="Giao"):
    V, F, U, GI, IS, off = [], [], [], [], [], 0; gid = {g: i for i, g in enumerate(dict.fromkeys(q.group for q in gs))}; names = list(dict.fromkeys(g.isl for g in gs))
    for gi, g in enumerate(gs):
        F.append(g.faces(off)); V.append(g.P.reshape(-1, 3)); i = names.index(g.isl); uv = g.UV.reshape(-1, 2) * g.dens + (0 if xf else OFF * i)
        if xf: uv = uv @ np.array(xf[g.isl][0]) + np.array(xf[g.isl][1])
        U.append(uv); IS += [i] * len(F[-1]); GI += [gid[g.group]] * len(V[-1]) if g.group[0] not in 'sqm' and g.group != 'canh' and g.group != 'canhchan' and g.group != 'vay' else [100 + gid[g.group] * 10 + (('1F' in g.name or g.name.endswith('F')) if g.group[0] in 'sqm' else ('-' in g.name))] * len(V[-1]); off += len(V[-1])
    V, F, U = map(np.concatenate, (V, F, U)); a, b = weld(V, np.array(GI)); V2 = V[a] / 100; faces, uvs, isl = [], [], []
    for f, i in zip(F, IS):
        w = b[f]; keep = [k for k in range(4) if w[k] != w[k - 1]]
        if len({w[k] for k in keep}) < 3 or (len(keep) == 4 and len({w[k] for k in keep}) < 4): continue
        if tri and len(keep) == 4:
            p = V2[w]; sp = [[0, 1, 2], [0, 2, 3]] if np.linalg.norm(p[0] - p[2]) <= np.linalg.norm(p[1] - p[3]) * (1 + 1e-6) else [[0, 1, 3], [1, 2, 3]]; q = U[f]
            ar = lambda t: (q[t[1], 0] - q[t[0], 0]) * (q[t[2], 1] - q[t[0], 1]) - (q[t[2], 0] - q[t[0], 0]) * (q[t[1], 1] - q[t[0], 1])
            if ar(sp[0]) * ar(sp[1]) <= 0: sp = [[0, 1, 3], [1, 2, 3]] if sp[0] == [0, 1, 2] else [[0, 1, 2], [0, 2, 3]]
        else: sp = [keep]
        for s in sp: faces.append([int(w[k]) for k in s]); uvs += [U[f[k]] for k in s]; isl.append(i)
    used = np.unique(np.concatenate([np.array(f) for f in faces])); mp = -np.ones(len(V2), int); mp[used] = range(len(used)); V2 = V2[used]; faces = [[int(mp[k]) for k in f] for f in faces]
    me = bpy.data.meshes.new(name); me.from_pydata(V2.tolist(), [], faces); l = me.uv_layers.new(name="UV0"); l.data.foreach_set("uv", np.array(uvs, np.float32).ravel()); at = me.attributes.new("island", 'INT', 'FACE'); at.data.foreach_set("value", np.array(isl, np.int32))
    bm = bmesh.new(); bm.from_mesh(me); il = bm.faces.layers.int["island"]
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2: an = e.calc_face_angle(0); p, q = e.link_faces; e.smooth = not (an > math.radians(58) or (p[il] != q[il] and an > math.radians(26)))
    bm.to_mesh(me); bm.free(); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m); ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    if tri:
        w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp, w.weight, w.mode = True, 80, 'FACE_AREA'; bpy.context.view_layer.update()
        me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me2; bpy.data.meshes.remove(me); me2.name = name
    return ob


def collection(n):
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o)
    else: c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
