# -*- coding: utf-8 -*-
"""Thu vien chung track Dao va rung (A16, A18): bo cuc, cao do goc cua ban mock, dung luoi, vat lieu xem thu, xuat FBX.
Toa do bo cuc (X,Y) met theo truc UE; Blender: bx=X, by=-Y."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, csv, json, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix
ROOT = DVK; FBX = os.path.join(ROOT, "models/moi-truong/fbx/Island"); TEX = os.path.join(ROOT, "models/moi-truong/textures/Island"); MOCK = os.path.join(ROOT, "models/ban-tho/xuat")
R16 = os.path.join(ROOT, "kit", "reports", "A16", "01"); R18 = os.path.join(ROOT, "kit", "reports", "A18", "01"); SRC = os.path.join(ROOT, "models/moi-truong/script"); BLD = os.path.join(ROOT, "models/moi-truong/blender"); SEED = 20261; T0 = time.time()
def log(*a): print("[%6.1fs]" % (time.time()-T0), *a, flush=True)
scene = bpy.context.scene
# ------------------------------------------------------------------ route
with open(os.path.join(ROOT, "kit", "reference", "route.csv"), encoding="utf-8-sig") as f:
    ROUTE = [(r["id"], float(r["ue_x_cm"])/100, float(r["ue_y_cm"])/100, float(r["ground_z_cm"])/100) for r in csv.DictReader(f)]
RP = np.array([r[1:] for r in ROUTE])

def catmull(P, step=0.2):
    """Centripetal Catmull-Rom cho XY, PCHIP don dieu cho Z (khong vuot da)."""
    Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    t = np.concatenate([[0], np.cumsum(np.sqrt(np.linalg.norm(np.diff(Q[:, :2], axis=0), axis=1)))])
    XY, seg = [], []
    for i in range(1, len(Q)-2):
        n = max(4, int(np.linalg.norm(Q[i+1, :2]-Q[i, :2])/step))
        u = np.linspace(t[i], t[i+1], n, endpoint=False)[:, None]
        p0, p1, p2, p3 = Q[i-1, :2], Q[i, :2], Q[i+1, :2], Q[i+2, :2]
        t0, t1, t2, t3 = t[i-1:i+3]
        A1 = (t1-u)/(t1-t0)*p0+(u-t0)/(t1-t0)*p1; A2 = (t2-u)/(t2-t1)*p1+(u-t1)/(t2-t1)*p2
        A3 = (t3-u)/(t3-t2)*p2+(u-t2)/(t3-t2)*p3
        B1 = (t2-u)/(t2-t0)*A1+(u-t0)/(t2-t0)*A2; B2 = (t3-u)/(t3-t1)*A2+(u-t1)/(t3-t1)*A3
        XY.append((t2-u)/(t2-t1)*B1+(u-t1)/(t2-t1)*B2); seg += [i-1]*n
    XY = np.vstack(XY+[Q[-2:-1, :2]]); seg.append(len(P)-2); seg = np.array(seg)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(XY, axis=0), axis=1))])
    knots = np.array([s[np.argmax(seg == i)] for i in range(len(P)-1)]+[s[-1]])
    h = np.diff(knots); dl = np.diff(P[:, 2])/h; m = np.zeros(len(P))
    for i in range(1, len(P)-1):
        if dl[i-1]*dl[i] > 0:
            w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/dl[i-1]+w2/dl[i])
    m[0], m[-1] = dl[0], dl[-1]
    k = np.clip(np.searchsorted(knots, s, side='right')-1, 0, len(h)-1); u = (s-knots[k])/h[k]
    z = ((1+2*u)*(1-u)**2)*P[k, 2]+u*(1-u)**2*h[k]*m[k]+u*u*(3-2*u)*P[k+1, 2]+u*u*(u-1)*h[k]*m[k+1]
    return np.column_stack([XY, z]), s, knots
PATH, PS, KN = catmull(RP)
# duong gay khuc thang noi 18 diem, dung them khi do khoang cach tranh duong
POLY = np.vstack([np.linspace(RP[i, :2], RP[i+1, :2], int(np.linalg.norm(RP[i+1, :2]-RP[i, :2])/0.25), endpoint=False) for i in range(17)]+[RP[-1:, :2]])
BOTH = np.vstack([PATH[:, :2], POLY])

def nearest(P, S, chunk=20000):
    P = np.asarray(P, np.float32); S = np.asarray(S, np.float32); out = np.empty(len(P), np.float32); idx = np.empty(len(P), np.int32)
    ss = (S**2).sum(1)
    for i in range(0, len(P), chunk):
        q = P[i:i+chunk]; d = (q**2).sum(1)[:, None]+ss-2*q@S.T
        j = d.argmin(1); idx[i:i+chunk] = j; out[i:i+chunk] = np.linalg.norm(q-S[j], axis=1)
    return out, idx
# ------------------------------------------------------------------ coast + glade outline from map.png (2 px/m)
img = bpy.data.images.load(os.path.join(ROOT, "kit", "reference", "images", "map.png"))
W, H = img.size; px = np.empty(W*H*4, np.float32); img.pixels.foreach_get(px)
px = (px.reshape(H, W, 4)[::-1, :, :3]*255); bpy.data.images.remove(img)
ANG = np.radians(np.arange(0, 360, 1.0))
def scan(rs, test, mk):
    out = np.full(360, np.nan)
    for i, a in enumerate(ANG):
        X, Y = rs*math.cos(a), rs*math.sin(a)
        c = px[np.clip(np.round(607-2*X).astype(int), 0, H-1), np.clip(np.round(589+2*Y).astype(int), 0, W-1)]
        # bo tia di qua cac dau tron danh so (ban kinh 17 m)
        hit = np.where(test(c))[0]
        if len(hit):
            p = np.array([X[hit[0]], Y[hit[0]]])
            u = np.array([math.cos(a), math.sin(a)]); near = [abs(u[0]*RP[k, 1]-u[1]*RP[k, 0]) for k in mk if u@RP[k, :2] > 0]
            if min(near+[99]) > 18.5: out[i] = rs[hit[0]]
    ok = ~np.isnan(out); out = np.interp(np.arange(360), np.where(ok)[0], out[ok], period=360)
    k = np.exp(-0.5*(np.arange(-4, 5)/1.6)**2); k /= k.sum()
    return np.convolve(np.r_[out[-4:], out, out[:4]], k, 'valid'), int((~ok).sum())
RC, bad1 = scan(np.arange(300, 150, -0.25), lambda c: (c[:, 0] > 150) & (c[:, 1] > 135) & (c[:, 0]-c[:, 2] > 35), (0,))
RG, bad2 = scan(np.arange(125, 78, -0.25), lambda c: (np.abs(c-np.array([174, 171, 113])).max(1) < 16), (9, 13))
RG = np.clip(RG, 92, 112)
def rad(tab, th): return np.interp(np.degrees(th) % 360, np.arange(361), np.r_[tab, tab[0]])
fa = np.radians(np.arange(0, 360, 0.2)); COAST = np.column_stack([rad(RC, fa)*np.cos(fa), rad(RC, fa)*np.sin(fa)])
log("coast r min/max", RC.min(), RC.max(), "NS", np.ptp(COAST[:, 0]), "EW", np.ptp(COAST[:, 1]), "interp", bad1, bad2)

# ------------------------------------------------------------------ height function
_tab = np.random.default_rng(SEED).random((256, 256)).astype(np.float32)*2-1
def noise(X, Y, wl, o=0):
    x = X/wl+37.3*o+500; y = Y/wl+91.7*o+500; i = np.floor(x).astype(int); j = np.floor(y).astype(int)
    u = x-i; v = y-j; u = u*u*u*(u*(6*u-15)+10); v = v*v*v*(v*(6*v-15)+10); a = i & 255; b = j & 255; a1 = (i+1) & 255; b1 = (j+1) & 255
    return (_tab[a, b]*(1-u)+_tab[a1, b]*u)*(1-v)+(_tab[a, b1]*(1-u)+_tab[a1, b1]*u)*v
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
PSUB = PATH[::2].astype(np.float32)
def path_z(P, chunk=20000):
    P = np.asarray(P, np.float32); o = np.empty(len(P))
    for i in range(0, len(P), chunk):
        q = P[i:i+chunk]; d = (q**2).sum(1)[:, None]+(PSUB[:, :2]**2).sum(1)-2*q@PSUB[:, :2].T
        w = 1/(np.maximum(d, 0)+0.12)**3; o[i:i+chunk] = (w@PSUB[:, 2])/w.sum(1)
    return o
def fields(P):
    P = np.asarray(P, float); X, Y = P[:, 0], P[:, 1]; r = np.hypot(X, Y); th = np.arctan2(Y, X)
    dc, _ = nearest(P, COAST); c = np.where(r < rad(RC, th), dc, -dc); d, _ = nearest(P, PATH[:, :2])
    return X, Y, r, c, d, rad(RG, th)
SEA = ((RP[9], -18., 60), (RP[13], 75., 60))  # (goc nhin, huong do tu bac, bat dau)
def frm(X, Y, ox, oy, deg):  # toa do doc/ngang so voi mot tia nhin
    a = math.radians(deg); dx, dy = X-ox, Y-oy; return dx*math.cos(a)+dy*math.sin(a), -dx*math.sin(a)+dy*math.cos(a)
def sea_w(X, Y):
    w = np.zeros(np.shape(X))
    for o, deg, f0 in SEA: f, q = frm(X, Y, o[0], o[1], deg); h = 7+.045*f; w = np.maximum(w, (f > f0)*(1-ss(h, h+12, np.abs(q))))
    return w
def height0(P, F=None):
    X, Y, r, c, d, g = F or fields(P)
    hg = 12-2.65*ss(48, 63, r)-0.45*ss(63, 92, r)+0.16*noise(X, Y, 13, 1)*ss(50, 58, r)+0.05*noise(X, Y, 4, 2)*ss(50, 58, r)
    u = np.clip(c/np.maximum(c+np.maximum(r-g, 0), 1e-3), 0, 1); ci = np.maximum(c, 0)
    A = ss(8, 34, c)*ss(0, 22, r-g)
    sw = sea_w(X, Y)*ss(0, 18, r-g); A = A*(1-sw)
    beach = 7+3*noise(X, Y, 45, 6)
    hf = 1.6*(1-np.exp(-ci/beach))+7.3*(0.55*u+0.45*u*u*(3-2*u))+A*(1.15*noise(X, Y, 31, 3)+0.55*noise(X, Y, 12, 4)+0.2*noise(X, Y, 5, 5))
    hf = hf-sw*1.8*ss(15, 45, c)
    t = np.clip(-c/32, 0, 1); hs = -6*(1-(1-t)**2)
    w = ss(-6, 4, g-r)
    h = np.where(c < 0, hs, hf*(1-w)+hg*w)
    P14 = RP[13]; w14 = 1-ss(8, 22, np.hypot(X-P14[0], Y-P14[1])); h = h+w14*(P14[2]-h)
    outer = 5+9*ss(50, 60, r)
    wp = 1-ss(2.6, outer, d); h = h+wp*(path_z(P)-h)
    return h
def hz(x, y): return float(height0(np.array([[x, y]]))[0])
def norm(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
_h3 = np.random.default_rng(7).random(65536).astype(np.float32)*2-1
def noise3(P, wl, o=0):
    P = np.asarray(P, float)/wl+o*17.31+300; I = np.floor(P).astype(np.int64); f = P-I; f = f*f*(3-2*f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): h = _h3[((I[:, 0]+a)*73856093 ^ (I[:, 1]+b)*19349663 ^ (I[:, 2]+c)*83492791) & 65535]; r = r+h*(f[:, 0] if a else 1-f[:, 0])*(f[:, 1] if b else 1-f[:, 1])*(f[:, 2] if c else 1-f[:, 2])
    return r
def fbm3(P, wl, o=0, k=3): return sum(noise3(P, wl/2**i, o+i)*.5**i for i in range(k))
def clear():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.collections, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for x in list(c): c.remove(x)
    scene.unit_settings.system = 'METRIC'

# ------------------------------------------------------------------ vat lieu xem thu, dung dung cong thuc ghi trong READY.txt
def img(n, data=False):
    k = n+".png"; im = bpy.data.images.get(k) or bpy.data.images.load(os.path.join(TEX, k)); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.alpha_mode = 'CHANNEL_PACKED'; return im
class NT:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear()
    def n(s, ty, **k):
        x = s.t.nodes.new(ty); [setattr(x, a, b) for a, b in k.items()]; return x
    def l(s, a, b): s.t.links.new(a, b)
    def m(s, op, *a, clamp=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate(a): s.l(v, x.inputs[i]) if hasattr(v, 'is_output') else setattr(x.inputs[i], 'default_value', v)
        return x.outputs[0]
    def mix(s, f, a, b, blend='MIX', vec=False):
        x = s.n('ShaderNodeMix', data_type='VECTOR' if vec else 'RGBA'); q = 1 if vec else 2
        if not vec: x.blend_type = blend
        fi, ia, ib = x.inputs[0], (x.inputs[4], x.inputs[6])[not vec], (x.inputs[5], x.inputs[7])[not vec]
        for v, i in ((f, fi), (a, ia), (b, ib)): s.l(v, i) if hasattr(v, 'is_output') else setattr(i, 'default_value', v)
        return x.outputs[1 if vec else 2]
    def tex(s, name, uv, orm=True):
        b = s.n('ShaderNodeTexImage', image=img(name+"_BC")); n = s.n('ShaderNodeTexImage', image=img(name+"_N", True)); o = s.n('ShaderNodeTexImage', image=img(name+"_ORM", True))
        for x in (b, n, o):
            if uv is not None: s.l(uv, x.inputs[0])
        so = s.n('ShaderNodeSeparateColor'); s.l(o.outputs[0], so.inputs[0]); return dict(c=b.outputs[0], a=b.outputs[1], n=n.outputs[0], ao=so.outputs[0], r=so.outputs[1])
    def nrm(s, col, k=1.):  # DirectX -> Blender
        q = s.n('ShaderNodeSeparateColor'); s.l(col, q.inputs[0]); c = s.n('ShaderNodeCombineColor'); s.l(q.outputs[0], c.inputs[0]); s.l(s.m('SUBTRACT', 1., q.outputs[1]), c.inputs[1]); s.l(q.outputs[2], c.inputs[2]); x = s.n('ShaderNodeNormalMap'); x.inputs[0].default_value = k; s.l(c.outputs[0], x.inputs[1]); return x.outputs[0]
    def uv(s, sc=1., name="UVMap"):
        u = s.n('ShaderNodeUVMap', uv_map=name); m = s.n('ShaderNodeMapping'); s.l(u.outputs[0], m.inputs[0]); m.inputs[3].default_value = (sc, sc, 1) if not isinstance(sc, tuple) else (*sc, 1); return m.outputs[0]
    def vc(s): a = s.n('ShaderNodeVertexColor', layer_name="Col"); q = s.n('ShaderNodeSeparateColor'); s.l(a.outputs[0], q.inputs[0]); return q.outputs[0], q.outputs[1], q.outputs[2], a.outputs[1]
    def gray(s, v): c = s.n('ShaderNodeCombineColor'); [s.l(v, c.inputs[i]) for i in range(3)]; return c.outputs[0]
    def out(s, col, rough, nor, alpha=None, trans=0.):
        b = s.n('ShaderNodeBsdfPrincipled'); s.l(col, b.inputs['Base Color']); s.l(rough, b.inputs['Roughness']) if hasattr(rough, 'is_output') else setattr(b.inputs['Roughness'], 'default_value', rough); s.l(nor, b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .35 if trans == 0 else .08; sh = b.outputs[0]
        if trans: t = s.n('ShaderNodeBsdfTranslucent'); s.l(col, t.inputs[0]); s.l(nor, t.inputs['Normal']); x = s.n('ShaderNodeMixShader'); x.inputs[0].default_value = trans; s.l(sh, x.inputs[1]); s.l(t.outputs[0], x.inputs[2]); sh = x.outputs[0]
        if alpha is not None: t = s.n('ShaderNodeBsdfTransparent'); x = s.n('ShaderNodeMixShader'); s.l(alpha, x.inputs[0]); s.l(t.outputs[0], x.inputs[1]); s.l(sh, x.inputs[2]); sh = x.outputs[0]
        s.l(sh, s.n('ShaderNodeOutputMaterial').inputs[0])
def moss_mix(t, base, R, G, B, mu, k=.45):
    """moss = smoothstep(.5-.18, .5+.18, R + (h_moss - h_nen)*k) ; hoc: BC*(1-.65G) ; bien thien BC*(.75+.5B)."""
    mo = t.tex("T_Moss", mu); w = t.m('SMOOTHSTEP', t.m('ADD', R, t.m('MULTIPLY', t.m('SUBTRACT', mo['a'], base['a']), k)), .32, .68) if False else None
    x = t.m('ADD', R, t.m('MULTIPLY', t.m('SUBTRACT', mo['a'], base['a']), k)); mr = t.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); t.l(x, mr.inputs[0]); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .70; w = mr.outputs[0]
    c = t.mix(w, base['c'], mo['c']); f = t.m('MULTIPLY', t.m('SUBTRACT', 1., t.m('MULTIPLY', G, .65)), t.m('ADD', .75, t.m('MULTIPLY', B, .5))); f = t.m('MULTIPLY', f, t.m('ADD', .4, t.m('MULTIPLY', base['ao'], .6)))
    c = t.mix(1., c, t.gray(f), 'MULTIPLY'); r = t.m('ADD', t.m('MULTIPLY', base['r'], t.m('SUBTRACT', 1., w)), t.m('MULTIPLY', mo['r'], w)); n = t.mix(w, base['n'], mo['n']); return c, r, n
def mat(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); t = NT(m)
    if n == "M_Bark": R, G, B, A = t.vc(); c, r, nn = moss_mix(t, t.tex("T_Bark", t.uv(1.)), R, G, B, t.uv(1.6)); t.out(c, r, t.nrm(nn, 1.0))
    elif n == "M_Stone": R, G, B, A = t.vc(); c, r, nn = moss_mix(t, t.tex("T_Rock", t.uv(1.)), R, G, B, t.uv(1.7)); t.out(c, r, t.nrm(nn, 1.0))
    elif n in ("M_Leaf", "M_LeafBG", "M_Grass"):
        R, G, B, A = t.vc(); x = t.tex({"M_Leaf": "T_Leaves", "M_LeafBG": "T_LeavesBG"}.get(n, "T_Grass"), t.uv(1.)); f = t.m('MULTIPLY', t.m('SUBTRACT', 1., t.m('MULTIPLY', G, .6)), t.m('ADD', .7, t.m('MULTIPLY', B, .6))); c = t.mix(1., x['c'], t.gray(f), 'MULTIPLY'); al = t.m('GREATER_THAN', x['a'], .33); t.out(c, x['r'], t.nrm(x['n'], .7), al, .35)
    m.use_backface_culling = False; return m

def mk_mesh(name, V, T, uv, mats, mi, N=None, col=None, uv1=None, corner_uv=False):
    """V nx3, T mx3; uv theo dinh hoac theo goc (3m x2); col nx4 tuyen tinh; uv1 theo dinh."""
    V = np.asarray(V, np.float32); T = np.asarray(T, np.int32); me = bpy.data.meshes.new(name); tr = T.ravel()
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(T.size); me.loops.foreach_set("vertex_index", tr)
    me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.arange(0, T.size, 3, dtype=np.int32)); me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    for m in mats: me.materials.append(mat(m))
    me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); uv = np.asarray(uv, np.float32); u.data.foreach_set("uv", (uv if corner_uv else uv[tr]).ravel())
    if uv1 is not None: u = me.uv_layers.new(name="UV1"); u.data.foreach_set("uv", np.asarray(uv1, np.float32)[tr].ravel())
    if col is not None: ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set("color", np.clip(np.asarray(col, np.float32), 0, 1)[tr].ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    me.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    if N is not None: me.normals_split_custom_set_from_vertices(np.asarray(N, float).tolist())
    if me.validate(): log("WARN validate sua", name)
    return me
COLS = {}
def col(n):
    if n not in COLS: COLS[n] = bpy.data.collections.get(n) or bpy.data.collections.new(n); COLS[n].name in scene.collection.children or scene.collection.children.link(COLS[n])
    return COLS[n]
def add(name, me, c="Kit"): o = bpy.data.objects.new(name, me); col(c).objects.link(o); return o
def hull(name, V, c="Kit"):
    import bmesh
    bm = bmesh.new(); [bm.verts.new(v) for v in np.asarray(V, float).tolist()]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"]+r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, c); o.hide_render = True; return o
def ucx_cyl(name, ax, ra, rb):
    th = np.arange(8)/8*6.28318; c = np.column_stack([np.cos(th), np.sin(th), 0*th]); return hull(name, np.vstack([ax[0]+c*ra, ax[1]+c*rb]))
def mesh_arrays(me):
    me.calc_loop_triangles(); V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", V); T = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", T); return V.reshape(-1, 3).astype(float), T.reshape(-1, 3)
def decimate(V, T, target):
    me = bpy.data.meshes.new("dec"); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new("dec", me); scene.collection.objects.link(o); m = o.modifiers.new("d", 'DECIMATE'); m.ratio = min(1, target/len(T)); bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = ev.to_mesh(); r = mesh_arrays(q); r = (r[0].copy(), r[1].copy()); ev.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r
def vnormals(V, T):
    N = np.zeros_like(V); n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    for k in range(3): np.add.at(N, T[:, k], n)
    return norm(N)
def smooth(V, T, it, lam=.5, w=None):
    e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); c = np.maximum(np.bincount(e[:, 0], minlength=len(V)), 1)[:, None]
    for _ in range(it):
        S = np.column_stack([np.bincount(e[:, 0], V[e[:, 1], k], len(V)) for k in range(3)])/c; V = V+lam*(S-V)*(1 if w is None else w[:, None])
    return V
def nearest3(P, S):
    from mathutils.kdtree import KDTree
    k = KDTree(len(S)); [k.insert(p, i) for i, p in enumerate(S.tolist())]; k.balance(); return np.array([k.find(p)[1] for p in P.tolist()])
def export(objs, name):
    import contextlib, io
    os.makedirs(FBX, exist_ok=True); bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.export_scene.fbx(filepath=os.path.join(FBX, name+".fbx"), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, colors_type='LINEAR', use_tspace=False)
def mock_ucx(name):
    """UCX lay nguyen tu FBX ban mock (da di thu trong UE)."""
    import contextlib, io
    old = set(bpy.data.objects); om = set(bpy.data.materials)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=os.path.join(MOCK, "Island", name+".fbx"))
    R = []
    for o in sorted(set(bpy.data.objects)-old, key=lambda o: o.name):
        if o.name.startswith("UCX"): R.append(np.array([o.matrix_world @ v.co for v in o.data.vertices]))
        bpy.data.objects.remove(o)
    [bpy.data.materials.remove(m) for m in set(bpy.data.materials)-om]
    return R

# ------------------------------------------------------------------ dia hinh ban 2 (A16)
def castle_out(X, Y):
    """Khoang cach ra ngoai chan tuong thanh 72 (dong tay) x 64 (bac nam)."""
    a = np.abs(X)-33.5; b = np.abs(Y)-37.5; return np.where((a > 0) & (b > 0), np.hypot(a, b), np.maximum(a, b))
MOUNDS = []   # (x, y, ban kinh) go cua thanh, a16_island.py dien tu placements_castle.json: go tu nhien khong chong len
def mound_free(X, Y):
    w = np.ones(np.shape(X))
    for a, b, R in MOUNDS: w = w*ss(R, R+4., np.hypot(X-a, Y-b))
    return w
def crag_mask(X, Y, r, d):
    g = 1-(1-ss(9, 15, np.abs(Y)))*(X < 0); return mound_free(X, Y)*ss(48.6, 51.5, r)*(1-ss(57, 66, r))*ss(5, 10, d)*g*(1-(1-ss(20, 26, np.hypot(X-RP[13, 0], Y-RP[13, 1]))))
def ridged(X, Y, wl, o): n = noise(X, Y, wl, o); return 1-np.abs(n)*2
def terrace(h, st, k=.72): q = h/st; f = np.floor(q); u = q-f; return st*(f+ss(k-.5, k+.28, u))
def crag(X, Y):
    b = .55*noise(X, Y, 15, 61)+.45*ridged(X+.6*Y, Y-.5*X, 7, 62)+.18*noise(X, Y, 2.6, 63); return terrace(np.clip(1.25*b+.55, -.3, 2.2), .55)
def height(P, F=None):
    """Cao do goc cua ban mock + go da quanh thanh, mep bo da, goi co. Khong doi trong 5 m quanh duong, nen thanh r<48,6 m va vong P14."""
    F = F or fields(P); X, Y, r, c, d, g = F; h = height0(P, F); db = d; m = crag_mask(X, Y, r, db); h = h+m*crag(X, Y)*(.90+.45*noise(X, Y, 22, 64))
    e = ss(5, 10, db)*ss(20, 27, np.hypot(X-RP[13, 0], Y-RP[13, 1])); sh = ss(-9, -2, c)*(1-ss(5, 12, c))*e; h = h+sh*(terrace(np.clip(.9*ridged(X, Y, 8, 71)+.35*noise(X, Y, 3, 72), 0, 1.6), .45)-.25)
    md = ss(60, 68, r)*(1-ss(-6, 2, r-g))*e; return h+md*(.11*noise(X, Y, 7, 81)+.05*noise(X, Y, 2.8, 82))
def ground_layers(P, F, slope):
    """Trong so lop dat theo dinh: R co, G bun duong mon, B cat da bo, A da goc. UV1 = (vung nuoc, bien thien rong)."""
    X, Y, r, c, d, g = F; n1, n2, n3 = noise(X, Y, 2.6, 91), noise(X, Y, 1.05, 92), noise(X, Y, 7, 93); s0 = np.hypot(X-RP[0, 0], Y-RP[0, 1])
    mud = 1-ss(.75, 2.45, d+.75*n1+.40*n2); grass = 1-ss(-4, 5, r-g+3.2*n3+1.2*n1); side_ = (1-grass)*(1-ss(2.0, 6.5, d+1.2*n1))*ss(.05, .5, n3+.35)*.75*(c > 18); grass = np.maximum(grass, side_)
    shore = 1-ss(7, 15, c+3.*n3+1.6*n1-12*(1-ss(9, 30, s0))); rock = np.maximum(ss(.50, .95, slope+.12*n2), crag_mask(X, Y, r, d)*ss(.15, .7, ridged(X+.6*Y, Y-.5*X, 7, 62)+.35*n1)*.9); rock = np.maximum(rock, ss(-9, -2, c)*(1-ss(4, 11, c+2*n1))*ss(.2, .75, ridged(X, Y, 8, 71)+.25*n2)*.85); rock = rock*(1-ss(.2, .6, mud)); tr = 1-ss(0, 2.5, castle_out(X, Y)); grass = np.maximum(grass*(1-np.clip(.50+.45*n3+.30*n1, .05, .95)*tr*(1-mud)), 0)
    ctr = np.clip(d/1.5, 0, 1); pud = ss(.28, .58, noise(X, Y, 1.25, 95)+.5*noise(X, Y, .5, 96)-.02)*(1-ss(.45, .95, ctr))*ss(.6, .9, mud)*(r > 38); pud = np.maximum(pud, ss(.42, .62, noise(X, Y, 4.5, 97))*(1-ss(4, 11, np.abs(c-3)))*.5*(shore > .5)); mac = .5+.5*(.6*noise(X, Y, 23, 98)+.4*n3)
    return np.column_stack([grass, mud, shore, rock]), np.column_stack([pud, np.clip(mac, 0, 1)])
GUV = dict(forest=1.5, grass=1.25, shore=1.1, rock=.8, moss=1.6, mud=1.0)   # UV0 = met/4; moi lop nhan them he so nay
def ground_mat():
    m = bpy.data.materials.get("M_Ground") or bpy.data.materials.new("M_Ground"); t = NT(m); R, G, B, A = t.vc(); u1 = t.n('ShaderNodeSeparateXYZ'); t.l(t.uv(1., "UV1"), u1.inputs[0]); pud, mac = u1.outputs[0], u1.outputs[1]
    b = t.tex("T_GroundForest", t.uv(GUV["forest"]))
    def lay(b, name, w, sc):
        x = t.tex(name, t.uv(sc)); k = t.m('MULTIPLY', t.m('MINIMUM', w, t.m('SUBTRACT', 1., w)), 1.6); q = t.m('ADD', w, t.m('MULTIPLY', t.m('SUBTRACT', x['a'], b['a']), k)); mr = t.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); t.l(q, mr.inputs[0]); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .70; f = mr.outputs[0]; L = lambda i, j: t.m('ADD', t.m('MULTIPLY', i, t.m('SUBTRACT', 1., f)), t.m('MULTIPLY', j, f))
        return dict(c=t.mix(f, b['c'], x['c']), n=t.mix(f, b['n'], x['n']), a=L(b['a'], x['a']), r=L(b['r'], x['r']), ao=L(b['ao'], x['ao']))
    b = lay(b, "T_GroundGrass", R, GUV["grass"]); b = lay(b, "T_GroundShore", B, GUV["shore"]); b = lay(b, "T_Rock", A, GUV["rock"]); b = lay(b, "T_Moss", t.m('MULTIPLY', A, t.m('MULTIPLY', mac, .74)), GUV["moss"]); b = lay(b, "T_Mud", G, GUV["mud"])
    q = t.m('SUBTRACT', t.m('MULTIPLY', pud, 1.35), t.m('MULTIPLY', b['a'], .75)); mr = t.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); t.l(q, mr.inputs[0]); mr.inputs[1].default_value = .22; mr.inputs[2].default_value = .40; w = mr.outputs[0]
    f = t.m('MULTIPLY', t.m('ADD', .72, t.m('MULTIPLY', mac, .56)), t.m('ADD', .35, t.m('MULTIPLY', b['ao'], .65))); mr = t.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); t.l(q, mr.inputs[0]); mr.inputs[1].default_value = -.35; mr.inputs[2].default_value = .30; wet = mr.outputs[0]; f = t.m('MULTIPLY', f, t.m('SUBTRACT', 1., t.m('ADD', t.m('MULTIPLY', wet, .38), t.m('MULTIPLY', w, .22)))); c = t.mix(1., b['c'], t.gray(f), 'MULTIPLY'); r = t.m('MULTIPLY', b['r'], t.m('SUBTRACT', 1., t.m('MULTIPLY', wet, .45))); r = t.m('ADD', t.m('MULTIPLY', r, t.m('SUBTRACT', 1., w)), t.m('MULTIPLY', .05, w)); n = t.mix(w, b['n'], (.5, .5, 1, 1)); t.out(c, r, t.nrm(n, 1.)); return m
_mat0 = mat
def mat(n): return (bpy.data.materials.get(n) or ground_mat()) if n == "M_Ground" else _mat0(n)
