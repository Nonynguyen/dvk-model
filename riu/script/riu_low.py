"""RIU - luoi LOW: tu giac chay theo dang, LOD0-2, UV0 rieng tung dao. Chay duoc ca trong Blender song (MCP) lan chay nen."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, bmesh, math, json, sys
import numpy as np
sys.path.insert(0, DVK+"/models/riu/script")
import riu_shape as sh
pi = np.pi


class Grid:
    """luoi (n,m,3) cm, uv (n,m,2) cm; ref = huong ra ngoai (vector hoac truong vector)"""
    def __init__(g, name, group, P, UV, ref, dens=1., **attr):
        g.name, g.group, g.dens = name, group, dens
        g.P = np.stack(np.broadcast_arrays(*P), -1).astype(float); g.UV = None if UV is None else np.stack(np.broadcast_arrays(*UV), -1).astype(float)
        N = np.cross(np.gradient(g.P, axis=0), np.gradient(g.P, axis=1)); g.flip = np.sum(N * np.asarray(ref, float)) < 0
        attr = {k: np.broadcast_to(v, g.P.shape[:2]) for k, v in attr.items()}
        if g.flip:
            g.P = g.P[:, ::-1]; g.UV = None if g.UV is None else g.UV[:, ::-1]; attr = {k: v[:, ::-1] for k, v in attr.items()}
        g.attr = attr
        if g.UV is not None:
            u, v = np.gradient(g.UV, axis=0), np.gradient(g.UV, axis=1)
            g.mir = np.sum(u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]) < 0
            if g.mir: g.UV = g.UV * [-1, 1]

    def faces(g, off):
        n, m = g.P.shape[:2]; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel() + off
        return np.stack([i, i + m, i + m + 1, i + 1], 1)


arc = lambda *c: np.r_[0, np.cumsum(np.sqrt(sum(np.diff(a) ** 2 for a in c)))]
def arc_at(f, u, u0=0, u1=1):
    """do dai cung lien tuc de ba LOD chung UV"""
    d = np.linspace(u0, u1, 900); x, z = f(d); return np.interp(u, d, arc(x, z))


def tri_d(P):
    return P


def low_grids(lod):
    G = []; add = lambda *a, **k: G.append(Grid(*a, **k)); CU, PT, PB = sh.CU, sh.PT, sh.PB
    # --- luoi liem
    mid = lambda i, k: np.linspace(CU[i], CU[i + 1], k + 1)[:-1]
    ref = {0: 2, 1: 1, 2: 1}[lod]; U = np.r_[np.concatenate([mid(i, ref) for i in range(len(CU) - 1)]), 1.]
    if lod == 2: U = CU[[0, 2, 5, 8, 11, 14, 17]]
    if lod == 0: U = np.unique(np.r_[U])
    va = [0, .38, 1] if lod < 2 else [0, 1]; Ub = U[(U >= CU[PT] - 1e-9) & (U <= CU[PB] + 1e-9)]; vb = [[0, .33, .67, 1], [0, .5, 1], [0, 1]][lod]
    for sy, s in ((-1, 'F'), (1, 'B')):
        x, y, z = sh.blade_a(U, np.array(va)); add('ba' + s, 'blade', (x, sy * y, z), (x, z), (0, sy, 0))
        x, y, z = sh.blade_b(Ub, np.array(vb)); add('bb' + s, 'blade', (x, sy * y, z), (x, z), (0, sy, 0), dens=1.12)
    x, t, z = sh.blade_inner(U); L = arc_at(lambda d: sh.blade_inner(d)[::2], U)
    add('bw', 'blade', (x[:, None], t[:, None] * [[-1, 1]], z[:, None]), (L[:, None], t[:, None] * [[-1, 1]]), (1, 0, 0), dens=.8)
    # --- canh buom
    U = np.r_[np.concatenate([np.linspace(sh.WU[i], sh.WU[i + 1], (2 if lod == 0 and i in (0, 1, 2, 9, 10, 11, 12) else 1) + 1)[:-1] for i in range(len(sh.WU) - 1)]), 1.]
    if lod == 2: U = sh.WU[[0, 2, 5, 8, 11, 13]]
    w = sh.wing_w(U); r = np.minimum(sh.WRIM / np.maximum(w, 1e-6), .5)[:, None]; o = np.ones_like(r)
    v = np.concatenate([0 * o, r, .5 * o, 1 - r, o], 1) if lod == 0 else np.concatenate([0 * o, r, 1 - r, o], 1) if lod == 1 else np.concatenate([0 * o, o], 1)
    x, y, z = sh.wing(U, v)
    if lod == 2: y = y * 0 + sh.WY1 * .9
    for sx in (1, -1):
        for sy, s in ((-1, 'F'), (1, 'B')): add(f'w{sx}{s}', 'wing', (sx * x, sy * y, z), (x, z), (0, sy, 0), dens=1.05)
        for k, c in (('o', 0), ('i', -1)):
            f = lambda d, c=c: tuple(q[:, c] for q in sh.wing(d, np.array([0, 1.]))[::2]); L = arc_at(f, U)
            nr = np.stack([np.gradient(z[:, c]), 0 * L, -np.gradient(x[:, c])], -1); nr *= np.sign(nr[len(L) // 2, 0]) * (1 if c == 0 else -1); nr[:, 0] *= sx
            add(f'ww{sx}{k}', 'wing', (sx * x[:, c:c + 1 or None], y[:, c:c + 1 or None] * [[-1, 1]], z[:, c:c + 1 or None]), (L[:, None], y[:, c:c + 1 or None] * [[-1, 1]]), nr[:, None], dens=.8)
    # --- tam thoi
    dx = {0: [75.2, 64.5, 54, 43.5, 33.4, 24.5, 15.7, 9.5, 5.5], 1: [75.2, 54, 33.4, 15.7, 9.5, 5.5], 2: [75.2, 33.4, 15.7, 5.5]}[lod]
    h = sh.dia_h(dx)[:, None] * sh.PX * .91; r = np.where(h > .01, np.maximum(1 - sh.DRIM / np.maximum(h, 1e-6), 0), 0); o = np.ones_like(r)
    v = np.concatenate([-o, -r, 0 * o, r, o], 1) if lod == 0 else np.concatenate([-o, 0 * o, o], 1) if lod == 1 else np.concatenate([-o, o], 1)
    x, y, z = sh.dia(np.array(dx), v)
    if lod: y = y * 0 + sh.DY1 * .95
    for sx in (1, -1):
        for sy, s in ((-1, 'F'), (1, 'B')): add(f'd{sx}{s}', 'dia', (sx * x, sy * y, z), (x, z), (0, sy, 0), dens=1.35)
        for k, c in (('t', 0), ('b', -1)):
            f = lambda d, c=c: tuple(q[:, c] for q in sh.dia(-d, np.array([-1., 1.]))[::2]); L = arc_at(f, -np.array(dx), -75.2, -5.5)
            add(f'dw{sx}{k}', 'dia', (sx * x[:, c][:, None], y[:, c][:, None] * [[-1, 1]], z[:, c][:, None]), (L[:, None], y[:, c][:, None] * [[-1, 1]]), (0, 0, 1 if k == 't' else -1), dens=.8)
    # --- khoi giua
    zz = sh.wz(np.linspace(*sh.HUBZ, {0: 5, 1: 2, 2: 2}[lod])); a = sh.HUBL if lod < 2 else sh.HUBL[[0, 2, 4, 6]]; px, py = sh.hub(a)
    if lod < 2: a, px, py = np.delete(a, 3), np.delete(px, 3), np.delete(py, 3)
    for sy, s in ((-1, 'F'), (1, 'B')): add('h' + s, 'hub', (px[None], sy * py[None], zz[:, None]), (a[None], zz[:, None]), np.stack([px, sy * py, 0 * px], -1)[None], dens=1.35)
    # --- da quy
    t = np.linspace(0, 2 * pi, [13, 9, 5][lod]); gx, gz = sh.gem_out(t); rr, hh = ([0, .55, 1], [1, .86, 0]) if lod < 2 else ([0, 1], [1, 0]); rr, hh = np.array(rr)[:, None], np.array(hh)[:, None]
    for sy, s in ((-1, 'F'), (1, 'B')): add('g' + s, 'gem', (rr * gx, sy * (sh.GEMY - .1 + hh * sh.GEMD), sh.GEMC + rr * gz), (rr * gx, rr * gz), (0, sy, 0), dens=1.5)
    # --- mui giao
    sy_ = {0: [10.5, 20, 32, 44, 56, 68, 80, 92, 98, 104, 108, 110.8], 1: [10.5, 32, 56, 80, 98, 110.8], 2: [10.5, 56, 98, 110.8]}[lod]; vv = [[-1, -.5, 0, .5, 1], [-1, -.5, 0, .5, 1], [-1, 0, 1]][lod]
    x, y, z = sh.spear(np.array(sy_), np.array(vv))
    for sy, s in ((-1, 'F'), (1, 'B')): add('s' + s, 'spear', (x, sy * y, z), (x * 1.08, z), (0, sy, 0), dens=1.1)
    add('scap', 'spear', (np.stack([x[-1]] * 3), np.array([-1, 0, 1])[:, None] * y[-1][None], z[-1:] * np.ones((3, 1))), (np.stack([x[-1]] * 3), np.array([-1, 0, 1])[:, None] * y[-1][None]), (0, 0, -1), dens=.6)
    # --- truc tron xoay
    nt = [16, 10, 6][lod]; th = np.linspace(0, 2 * pi, nt + 1) + pi / 2          # duong noi UV nam mat sau (+Y)
    for isl in dict.fromkeys(s[0] for s in sh.SEG):
        S = [s for s in sh.SEG if s[0] == isl]; rows = []
        for s in S:
            for q in sh.seg_rows(s, lod):
                if not rows or abs(rows[-1][0] - q[0]) + abs(rows[-1][1] - q[1]) > 1e-6: rows.append(q)
        y, r = np.array(rows).T; r = r * sh.PX; z = sh.wz(y)
        P = (r[:, None] * np.cos(th), r[:, None] * np.sin(th), z[:, None]); rf = np.stack([np.cos(th), np.sin(th), 0 * th], -1)[None]
        yy = np.linspace(S[0][2], S[-1][3], 3000); Rh = lath_r(S, yy); La = arc(Rh, sh.wz(yy)); L = np.interp(y, yy, La)
        if S[0][7] == 'cone':
            f = math.sin(math.atan2(8.4, 49.4)); rad = (La[-1] - L)[:, None]; an = (th - th[0]) * f; add('l' + isl, 'lathe', P, (rad * np.cos(an), rad * np.sin(an)), rf, dens=1.0)
        else:
            rm = np.mean(Rh); add('l' + isl, 'lathe', P, ((th[None] - th[0]) * rm, L[:, None]), rf, dens={'I': .85, 'J': .85, 'N': .85}.get(isl, 1.12))
    # --- phim sao, nut, thanh
    for n, o, ax, prof in sh.REV:
        if lod == 2 and n[0] in 'wk': continue
        P, uv, rf = rev(n, o, ax, prof, *[(8, None), (6, 4), (4, 3)][lod]); add('r' + n, 'keys', P, uv, rf, dens=.95 if n[0] in 'kb' else .8)
    # --- mieng thoi
    a, t = np.meshgrid(np.linspace(-1, 1, [7, 4, 2][lod]), np.linspace(-1, 1, [9, 5, 3][lod])); x, y, z = sh.lip(a, t); add('lip', 'lip', (x, y, z), (1.75 * a, z), (1, 0, 0), dens=1.2)
    return G


def lath_r(S, y):
    r = np.zeros(len(y))
    for s in S: m = (y >= s[2] - 1e-9) & (y <= s[3] + 1e-9); r[m] = sh.seg_r(s, y[m]) * sh.PX
    return r


def rev(n, o, ax, prof, nt, nr=None, dense=0):
    """vat tron xoay quanh truc ax tai o; uv cuc tinh tu dinh (nap) ra"""
    p = np.array(prof, float); La = arc(p[:, 0], p[:, 1]); line = n in ('rod', 'wire')
    if dense: t = np.linspace(0, La[-1], dense); q = np.stack([np.interp(t, La, p[:, i]) for i in (0, 1)], 1)
    elif nr:
        k = np.unique(np.r_[0, np.argmax(p[:, 1]), np.linspace(0, len(p) - 1, nr).round().astype(int), len(p) - 1]); q, t = p[k], La[k]
    else:
        k = [i for i in range(len(p)) if not (n[0] in 'k' and n[1] == 'e' and i in (3,))]; q, t = p[k], La[k]
    ax = np.array(ax, float); e1 = np.array([0, 0, 1.]) if abs(ax[2]) < .5 else np.array([1., 0, 0]); e2 = np.cross(ax, e1); th = np.linspace(0, 2 * pi, nt + 1) + pi
    D = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2; P = np.array(o) + q[:, :1, None] * ax + q[:, 1:2, None] * D[None]
    if line: uv = ((th[None] - th[0]) * p[:, 1].max(), t[:, None])
    else: rad = (La[-1] - t)[:, None]; uv = (rad * np.cos(th), rad * np.sin(th))
    rf = D[None] + .8 * ax * (1 if not line else 0)
    return tuple(P[..., i] for i in range(3)), uv, np.broadcast_to(rf, P.shape)


def weld(P, g):
    """chap dinh trung trong cung nhom (0,02 mm)"""
    k = np.c_[np.round(P / .002).astype(np.int64), g]; _, a, b = np.unique(k, axis=0, return_index=True, return_inverse=True); return a, b.ravel()


OFF = np.array([1.37, .61])
def low_mesh(name, grids, coll, xf=None, tri=True, mat="Riu"):
    V, F, U, GI, IS, off = [], [], [], [], [], 0; gid = {g: i for i, g in enumerate(dict.fromkeys(q.group for q in grids))}
    for gi, g in enumerate(grids):
        F.append(g.faces(off)); V.append(g.P.reshape(-1, 3)); uv = g.UV.reshape(-1, 2) * g.dens + (0 if xf else OFF * gi)
        if xf: uv = uv @ np.array(xf[g.name][0]) + np.array(xf[g.name][1])
        U.append(uv); IS += [gi] * len(F[-1])
        # phim, truc, da: moi vat mot khoi rieng, khong dinh sang nhau
        GI += [gid[g.group] * 1000 + (gi if g.group in ('keys', 'gem', 'hub') else (1 if g.name.split('B')[0] in () else 0))] * len(V[-1]); off += len(V[-1])
    V, F, U = map(np.concatenate, (V, F, U)); a, b = weld(V, np.array(GI)); V2 = V[a] / 100
    faces, uvs, isl = [], [], []
    for f, i in zip(F, IS):
        w = b[f]; keep = [k for k in range(4) if w[k] != w[k - 1]]
        if len({w[k] for k in keep}) < 3: continue
        if len(keep) == 4 and len({w[k] for k in keep}) < 4: continue
        if tri and len(keep) == 4:
            p = V2[w]; sp = [[0, 1, 2], [0, 2, 3]] if np.linalg.norm(p[0] - p[2]) <= np.linalg.norm(p[1] - p[3]) * (1 + 1e-6) else [[0, 1, 3], [1, 2, 3]]
            q = U[f]; ar = lambda t: (q[t[1], 0] - q[t[0], 0]) * (q[t[2], 1] - q[t[0], 1]) - (q[t[2], 0] - q[t[0], 0]) * (q[t[1], 1] - q[t[0], 1])
            if ar(sp[0]) * ar(sp[1]) <= 0: sp = [[0, 1, 3], [1, 2, 3]] if sp[0] == [0, 1, 2] else [[0, 1, 2], [0, 2, 3]]      # tu giac lom: doi duong cheo de khong lat
        else: sp = [keep]
        for s in sp: faces.append([int(w[k]) for k in s]); uvs += [U[f[k]] for k in s]; isl.append(i)
    used = np.unique(np.concatenate([np.array(f) for f in faces])); mp = -np.ones(len(V2), int); mp[used] = range(len(used)); V2 = V2[used]; faces = [[int(mp[k]) for k in f] for f in faces]
    me = bpy.data.meshes.new(name); me.from_pydata(V2.tolist(), [], faces); l = me.uv_layers.new(name="UV0"); l.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    at = me.attributes.new("island", 'INT', 'FACE'); at.data.foreach_set("value", np.array(isl, np.int32))
    bm = bmesh.new(); bm.from_mesh(me); il = bm.faces.layers.int["island"]; gem = {i for i, g in enumerate(grids) if g.group == 'gem'}
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2: an = e.calc_face_angle(0); p, q = e.link_faces; e.smooth = not (an > math.radians(58) or (p[il] != q[il] and an > math.radians(26)))
    bm.to_mesh(me); bm.free(); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    if tri:                                              # phap tuyen theo trong so dien tich: mat phang giu phang, vien vat nhan phan cong
        w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp, w.weight, w.mode = True, 80, 'FACE_AREA'; bpy.context.view_layer.update()
        me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me2; bpy.data.meshes.remove(me); me2.name = name
        face = {i: (1 if g.name.endswith('B') else -1, sh.WY1 if g.group == 'wing' else sh.DY1) for i, g in enumerate(grids) if g.group in ('wing', 'dia') and g.name[-1] in 'FB'}      # long canh buom, tam thoi: phap tuyen phang tuyet doi
        cn = np.array([c.vector[:] for c in me2.corner_normals]); il = me2.attributes['island'].data
        for p in me2.polygons:
            q = face.get(il[p.index].value)
            if q:
                for l in p.loop_indices:
                    if abs(me2.vertices[me2.loops[l].vertex_index].co.y) * 100 > q[1] * .97: cn[l] = (0, q[0], 0)
        me2.normals_split_custom_set(cn.tolist())
    return ob


def collection(n):
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o)
    else: c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
