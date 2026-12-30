# -*- coding: utf-8 -*-
"""A18: cay A/B/C, re A/B, co A/B/C, duong xi, bui do. Than = ong + re -> voxel remesh -> bien dang theo toa do xuong -> giam luoi -> UV doc than.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a18_trees.py -- [ten asset ...] [--noexport]"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a16_lib import *
ARG = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; NOEXP = "--noexport" in ARG; WANT = [a for a in ARG if a.startswith("SM_")]; want = lambda n: not WANT or n in WANT
clear(); INFO = {}
def walk(rng, p, d, L, n, gnarl, up=0., droop=0., flat=0.):
    pts = [np.array(p, float)]; d = norm(np.array(d, float)); s = L/n; bend = rng.normal(0, 1, 3)
    for i in range(n):
        bend = .45*bend+rng.normal(0, 1, 3); d = norm(d+gnarl*bend+np.array([0, 0, up-droop*i/n-flat*d[2]])); pts.append(pts[-1]+d*s)
    return np.array(pts)
def at(P, t): x = t*(len(P)-1); i = min(int(x), len(P)-2); return P[i]+(P[i+1]-P[i])*(x-i), norm(P[i+1]-P[i])
def side(rng, d, ang, az=None):
    a = norm(np.cross(d, [0.13, .21, .97] if abs(d[2]) < .9 else [1, 0, 0])); b = np.cross(d, a); az = rng.uniform(0, 6.283) if az is None else az
    return norm(d*math.cos(ang)+(a*math.cos(az)+b*math.sin(az))*math.sin(ang))
def resample(P, R, step):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(L[-1]/step)+1); t = np.linspace(0, L[-1], n)
    if len(P) > 3:  # Catmull cho muot
        i = np.clip(np.searchsorted(L, t, side='right')-1, 0, len(P)-2); u = ((t-L[i])/(L[i+1]-L[i]))[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]; X = .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
    else: X = np.column_stack([np.interp(t, L, P[:, k]) for k in range(3)])
    return X, np.interp(t, L, R), t
def mock_ucx(name):
    """UCX lay nguyen tu FBX ban mock (da di thu trong UE)."""
    import contextlib, io
    old = set(bpy.data.objects)
    with contextlib.redirect_stdout(io.StringIO()): bpy.ops.import_scene.fbx(filepath=os.path.join(MOCK, "Island", name+".fbx"))
    R = []; [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if not m.users or m.name.startswith('M_') and not (m.node_tree and any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes))]
    for o in sorted(set(bpy.data.objects)-old, key=lambda o: o.name):
        if o.name.startswith("UCX"): R.append(np.array([o.matrix_world @ v.co for v in o.data.vertices]))
        bpy.data.objects.remove(o)
    return R
def axis_of(V):
    """Hai tam day cua tru UCX va ban kinh."""
    V = np.unique(V.round(4), axis=0); c = V.mean(0); d = np.linalg.svd(V-c)[2][0]; d = d*np.sign(d[2]); t = (V-c)@d; a, b = V[t < 0], V[t > 0]; return a.mean(0), b.mean(0), np.linalg.norm(a-a.mean(0), axis=1).mean(), np.linalg.norm(b-b.mean(0), axis=1).mean()
class Bone:
    def __init__(s, P, R, kind, twist=0., vid=0.):
        s.P, s.R, s.S = resample(np.asarray(P, float), np.asarray(R, float), .06); s.kind = kind; s.twist = twist; s.vid = vid; t = norm(np.gradient(s.P, axis=0)); s.T = t; up = np.array([1., 0, 0]) if abs(t[0, 0]) < .8 else np.array([0, 1., 0]); f = norm(np.cross(t[0], up)); F = []
        for i in range(len(t)): f = norm(f-t[i]*f.dot(t[i])); F.append(f)
        s.F = np.array(F); s.B = np.cross(t, s.F); s.Rm = float(np.average(s.R))
def tube(P, R, F, B, sides, cap=True, ph=0.):
    th = np.arange(sides)/sides*2*np.pi+ph; V = (P[:, None]+R[:, None, None]*(np.cos(th)[None, :, None]*F[:, None]+np.sin(th)[None, :, None]*B[:, None])).reshape(-1, 3); n = len(P); i, j = [a.ravel() for a in np.meshgrid(np.arange(n-1), np.arange(sides), indexing='ij')]; a = i*sides+j; b = i*sides+(j+1) % sides
    T = [np.column_stack([a, b, b+sides]), np.column_stack([a, b+sides, a+sides])]
    if cap: V = np.vstack([V, P[:1], P[-1:]]); k = np.arange(sides); q = (k+1) % sides; T += [np.column_stack([q, k, np.full(sides, len(V)-2)]), np.column_stack([k, q, np.full(sides, len(V)-1)])+np.column_stack([np.full((sides, 2), (n-1)*sides), np.zeros(sides, int)])]
    return V, np.vstack(T).astype(int)
def bone_coords(V, bones):
    """Gan moi diem vao xuong gan nhat (tru ban kinh): chi so, chieu dai s, goc theta, ban kinh, phap tuyen huong ra."""
    S = np.vstack([b.P for b in bones]); Rr = np.concatenate([b.R for b in bones]); bi = np.concatenate([np.full(len(b.P), i) for i, b in enumerate(bones)]); li = np.concatenate([np.arange(len(b.P)) for b in bones]); best = np.empty(len(V), int)
    for i in range(0, len(V), 8000): q = V[i:i+8000]; d = np.sqrt(np.maximum((q**2).sum(1)[:, None]+(S**2).sum(1)-2*q@S.T, 0)); best[i:i+8000] = ((d-Rr)/(Rr+.25)).argmin(1)
    B, L = bi[best], li[best]; F = np.vstack([b.F for b in bones])[best]; Bn = np.vstack([b.B for b in bones])[best]; T = np.vstack([b.T for b in bones])[best]; D = V-S[best]; ds = (D*T).sum(1); s = np.concatenate([b.S for b in bones])[best]+ds; th = np.arctan2((D*Bn).sum(1), (D*F).sum(1)); return B, s, th, Rr[best], norm(D-ds[:, None]*T)
def solid(bones, voxel, tris, holes=(), moss_low=1.6, seed=0, smooth_it=5, amp=1.):
    """Tra V,T,uv goc,N,mau."""
    VV, TT, o = [], [], 0
    for b in bones: v, t = tube(b.P, b.R, b.F, b.B, 14 if b.kind != 'trunk' else 28); VV.append(v); TT.append(t+o); o += len(v)
    me = bpy.data.meshes.new("sol"); me.from_pydata(np.vstack(VV).tolist(), [], np.vstack(TT).tolist()); ob = bpy.data.objects.new("sol", me); scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.remesh_voxel_size = voxel; me.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh(); V, T = mesh_arrays(ob.data); bpy.data.objects.remove(ob)
    V = smooth(V, T, smooth_it); N = vnormals(V, T); B, s, th, R, D = bone_coords(V, bones); kd = np.array([{'trunk': 0, 'limb': 1, 'root': 2}[b.kind] for b in bones])[B]; tw = np.array([b.twist for b in bones])[B]; a = th+tw*s
    # than van: song lon xoan theo truc, buou, tho doc
    ph = fbm3(np.column_stack([np.cos(a), np.sin(a), s*.35+B*9.]), .9, 3)*1.6; rid = lambda k, o: 1-2*np.abs(np.sin(k*a/2+ph*1.3+o)); k1 = np.where(kd == 0, 7, np.where(R > .14, 4, 3)); A = np.where(kd == 0, .15, .15)*np.minimum(R, .75); disp = A*rid(k1, seed)+A*.45*rid(k1*2+1, seed+1.7)
    disp += np.minimum(R, .6)*.20*fbm3(V, .62, 5, 2)+np.minimum(R, .4)*.10*noise3(V, .2, 8); q = np.column_stack([np.cos(a)*R*8, np.sin(a)*R*8, s*1.3]); disp += .030*np.minimum(1, R/.22)*fbm3(q, 1., 12, 2); disp = disp*amp-A*.15; disp = smooth(disp[:, None]*[1, 1, 1], T, 5, .5)[:, 0]; hol = np.zeros(len(V))
    for (bi_, s0, t0, hw, hl, dp) in holes:
        dt = (th-t0+np.pi) % (2*np.pi)-np.pi; e = np.sqrt((dt*R/hw)**2+((s-s0)/hl)**2+1e-6)+.16*noise3(V, .25, 31); m = B == bi_; hh = np.where(m, np.clip(1-e, 0, 1), 0); hh = hh**.55; hol = np.maximum(hol, hh); disp = np.where(m & (hh > 0), disp*(1-hh)-dp*hh, disp)+np.where(m, .075*np.exp(-((e-1.18)/.22)**2), 0)
    V = V+N*disp[:, None]; V = smooth(V, T, 1, .35); Vh, Nh = V, vnormals(V, T); lap = ((smooth(V, T, 14)-V)*Nh).sum(1)  # >0: hoc
    cav = np.clip(lap/np.minimum(.05, R*.22+.004), -1, 1); cav = np.maximum(np.clip(cav, 0, 1)*.8, hol**.7); V, T = decimate(V, T, tris); ix = nearest3(V, Vh); N = vnormals(V, T); N = norm(.5*N+.5*Nh[ix])
    B, s, th, R, _ = bone_coords(V, bones); kd = kd[ix]
    # UV theo goc: mat -> xuong, mo goc quanh tam mat
    C = V[T].mean(1); fb, fs, ft, _, _ = bone_coords(C, bones); reps = np.array([max(1, round(2*np.pi*b.Rm/1.35)) for b in bones]); size = np.array([max(.55, 2*np.pi*b.Rm/r) for b, r in zip(bones, reps)]); tws = np.array([b.twist for b in bones]); off = np.array([(i*.37) % 1 for i in range(len(bones))]); UV = np.empty((len(T), 3, 2))
    for k in range(3):
        v = V[T[:, k]]; ss_ = np.empty(len(T)); tt = np.empty(len(T))
        for i, b in enumerate(bones):
            m = fb == i
            if not m.any(): continue
            j = np.clip(np.round(fs[m]/.06*((len(b.P)-1)*.06/max(b.S[-1], 1e-6))).astype(int), 0, len(b.P)-1); d = v[m]-b.P[j]; ds = (d*b.T[j]).sum(1); ss_[m] = b.S[j]+ds; tt[m] = np.arctan2((d*b.B[j]).sum(1), (d*b.F[j]).sum(1))
        tt = ft+((tt-ft+np.pi) % (2*np.pi)-np.pi); UV[:, k, 0] = (tt+tws[fb]*ss_)/(2*np.pi)*reps[fb]+off[fb]; UV[:, k, 1] = ss_/size[fb]
    nz = fbm3(V, .8, 21, 3); up = N[:, 2]; hum = .35*N[:, 0]; az_ = np.column_stack([V[:, 0]*1.0, V[:, 1]*1.0, V[:, 2]*.25]); low = np.clip(1-V[:, 2]/(moss_low*np.clip(.75+1.5*fbm3(az_, .55, 41, 2), .12, 2)), 0, 1); moss = np.where(kd == 2, .62+.55*up+.45*nz, np.where(kd == 1, .02+.85*np.clip(up, -.3, 1)+.55*nz, -.12+.75*low+.45*up+.55*nz+hum*.4)); moss = np.clip(moss-hol[ix]*.8, 0, 1)
    wind = np.where(kd == 1, .04+.30*np.clip(s/np.array([b.S[-1] for b in bones])[B], 0, 1)*np.clip((V[:, 2]-3)/3, 0, 1), np.clip((V[:, 2]-5)/40, 0, .15)); wind = np.where(kd == 2, 0, wind); vid = np.array([b.vid for b in bones])[B]*.6+.4*(.5+.5*nz)
    return V, T, UV.reshape(-1, 2), N, np.column_stack([moss, cav[ix], np.clip(vid, 0, 1), wind])
class MB:
    def __init__(s): s.p = []; s.n = 0
    def push(s, V, T, uvc, N, C, m): s.p.append((V, np.asarray(T)+s.n, uvc, N, C, np.full(len(T), m))); s.n += len(V)
    def mesh(s, name, mats): V, T, U, N, C, M = [np.concatenate([p[i] for p in s.p]) for i in range(6)]; return mk_mesh(name, V, T, U, mats, M, N, C, corner_uv=True), V, T
def twig(mb, P, R, sides, vid, w0, w1):
    b = Bone(P, R, 'limb'); n = max(3, int(b.S[-1]/.42)+1); i = np.linspace(0, len(b.P)-1, n).round().astype(int); V, T = tube(b.P[i], b.R[i], b.F[i], b.B[i], sides, False); V = np.asarray(V); a = np.repeat(np.arange(n), sides); N = norm(V-b.P[i][a]); S = b.S[i]; U = []
    for q in T: j = q % sides; r = q//sides; j = np.where((j == 0) & (j.max() == sides-1), sides, j); U += [[j[k]/sides, S[r[k]]/.6] for k in range(3)]
    moss = np.clip(.15+.6*N[:, 2]+.4*noise3(V, .7, 3), 0, .9)*(R[0] > .03); t = a/(n-1); mb.push(V, T, np.array(U), N, np.column_stack([moss, np.full(len(V), .15), np.full(len(V), vid), w0+(w1-w0)*t]), 0)
def leafcard(mb, p, d, cen, size, roll, cell, nl, nw, rng, bright):
    """The la: goc o giua canh duoi, gap chu V va cong; normal tron theo tan."""
    d = norm(d); r = norm(np.cross(d, [math.cos(roll), math.sin(roll), .35])); z = np.cross(r, d); u = np.linspace(0, 1, nw+1); v = np.linspace(0, 1, nl+1); vv, uu = [a.ravel() for a in np.meshgrid(v, u, indexing='ij')]; fold = rng.uniform(.05, .16); cur = rng.uniform(-.08, .30)
    V = p-d*size*.03+size*(vv[:, None]*d+.5*(uu-.5)[:, None]*r+(fold*np.abs(uu-.5)*2*(nw > 1)-cur*vv*vv)[:, None]*z); V[:, 2] -= size*.10*vv*vv; q = np.arange((nl+1)*(nw+1)).reshape(nl+1, nw+1); a, b, c, e = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); T = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, e])])
    cx, cy = (cell % 4)*.25, .5-(cell//4)*.5; U = np.column_stack([cx+.004+uu*.242, cy+.002+vv*.494]); o = norm(V-cen); fn = z if z@o[len(o)//2] > 0 else -z; N = norm(.75*o+.35*fn+[0, 0, .30]); depth = np.clip(np.linalg.norm(V-cen, axis=1)/6.5, 0, 1); C = np.column_stack([np.zeros(len(V)), np.clip(.75-depth, 0, .7), np.full(len(V), bright), .55+.45*vv]); mb.push(V, T, U[T.ravel()], N, C, 1)
def ground_root(rng, a, r0, r1, L, R0, z0, n=13, wob=.13):
    u = np.array([math.cos(a), math.sin(a), 0]); p = np.array([-u[1], u[0], 0]); s = np.linspace(0, 1, n); w = np.cumsum(rng.normal(0, wob, n))*L/2.2*s; P = u*(r0+(L-r0)*s)[:, None]+p*w[:, None]; R = R0*(1-s)**.75+.035; P[:, 2] = z0*np.exp(-s*5.2)+(R*.15+.05*np.sin(s*rng.uniform(5, 9)+rng.uniform(0, 6))*(s > .2))*(1-s**3)-.34*np.clip(s-.60, 0, 1)/.4; return P, R
def make_tree(kind, seed):
    rng = np.random.default_rng(seed); name = "SM_Tree_"+kind; bones = []; limbs = []; tops = []; UM = mock_ucx(name); f0 = lambda z: np.maximum(z, 0); zc = lambda H: np.r_[-.55, 0, .3, .7, 1.3, 2.2, np.linspace(3.4, H, 9)]
    TR = lambda z, tab: np.interp(z, [t[0] for t in tab], [t[1] for t in tab]); holes = []
    if kind == "A":
        z = zc(14.5); P = np.column_stack([.35*np.sin(z*.42)*(z > 0), .28*np.sin(z*.31+1)-.235, z]); P[6:, :2] += rng.normal(0, .42, (9, 2))*np.clip((z[6:, None]-4.6)/4, 0, 1); bones.append(Bone(P, TR(z, [(-1, 1.10), (0, 1.02), (.5, .84), (1.2, .72), (2.4, .65), (4.5, .62), (5.6, .52), (7, .36), (9, .22), (12, .09), (14.5, .022)]), 'trunk', .34, .3)); main = bones[0]; tops.append(main)
        LB = [(4.3, .36, 9.6, .30), (5.0, .32, 8.8, .34), (6.0, .25, 7.2, .3), (7.3, .18, 5.4, .4), (8.4, .15, 4.8, .5), (9.6, .12, 4.0, .6), (10.8, .10, 3.3, .7), (12.2, .08, 2.6, .9)]; stems = [(main, LB, rng.uniform(0, 6.28))]; holes = [(0, 1.75+.55, 2.2, .34, .85, .42)]; r_tr = .52
    elif kind == "B":
        z = zc(12.4); P = np.column_stack([.30*f0(z)+.020*f0(z)**2-.0008*f0(z)**3+.2*np.sin(z*.6)*(z > 0), .3*np.sin(z*.38)*(z > 0), z]); bones.append(Bone(P, TR(z, [(-1, 1.18), (0, 1.10), (.5, .92), (1.2, .80), (2.4, .72), (4.4, .66), (5.4, .54), (6.8, .36), (9, .19), (11, .08), (12.4, .022)]), 'trunk', -.40, .55)); main = bones[0]; tops.append(main)
        LB = [(4.0, .38, 10.2, .32), (4.9, .31, 8.4, .30), (6.0, .24, 6.8, .35), (7.2, .18, 5.4, .4), (8.2, .15, 4.6, .5), (9.3, .12, 3.8, .7), (10.6, .09, 3.0, .8)]; stems = [(main, LB, 2.6)]; holes = [(0, 1.6+.55, -.6, .36, .85, .46)]; r_tr = .60
    else:
        P = np.column_stack([np.zeros(8), np.zeros(8), [-.55, 0, .3, .7, 1.3, 1.85, 2.3, 2.75]]); bones.append(Bone(P, [1.28, 1.20, 1.06, .95, .86, .78, .62, .34], 'trunk', .3, .4)); stems = []; holes = [(0, 1.35+.55, -3.08, .42, .80, .52)]; r_tr = .70
        for uv_, L, r0 in ((UM[1], 13.0, .62), (UM[2], 11.2, .56)):
            c0, c1, _, _ = axis_of(uv_); d = norm(c1-c0); sg = np.sign(d[0]); q = np.vstack([c0-d*.85, c0, (c0+c1)/2, c1]); q = np.vstack([q, walk(np.random.default_rng(seed+int(sg)), c1, d+[0, 0, .1], L-4, 9, .15, .06)[1:]]); u = np.linspace(0, 1, len(q)); b = Bone(q, r0*(1-u)**.95*np.interp(u, [0, .35, .6, 1], [1, 1, .72, .45])+.022, 'trunk', .35*sg, .5+.2*sg); bones.append(b); tops.append(b); stems.append((b, [(2.7, .34, 9.4, .42), (4.0, .27, 7.6, .34), (5.4, .19, 5.6, .4), (6.8, .14, 4.4, .5), (8.2, .11, 3.6, .7), (9.8, .08, 2.8, .8)], .9 if sg > 0 else 4.0))
    for b, LB, az in stems:
        for i, (h, r, L, el) in enumerate(LB):
            ref = b.P[:, 2] if kind != "C" else b.S; j = int(np.argmin(np.abs(ref-h))); a = az+i*2.4+rng.uniform(-.25, .25); d = np.array([math.cos(a), math.sin(a), el+.35]); L *= rng.uniform(.92, 1.1); p = b.P[j]; q = walk(rng, p, d, L*1.05, 13, .15, .05, (.115 if kind != 'C' else .03) if L > 7 else .06, .10); q[:, 2] = np.where(q[:, 2] < 3.9, 3.9-.35*np.tanh((3.9-q[:, 2])/.8), q[:, 2]); R = r*(1-np.linspace(0, 1, 14))**.62*1.0+.028; lb = Bone(q, R, 'limb', rng.uniform(-.9, .9), rng.random()); bones.append(lb); limbs.append((lb, r, L)); nm = q
            if L > 5:  # nhanh chia hai
                k = rng.integers(5, 8); q2 = walk(rng, q[k], side(rng, norm(q[k+1]-q[k]), .75), L*.55, 9, .18, .04, .03, .14); q2[:, 2] = np.maximum(q2[:, 2], 3.9); lb = Bone(q2, R[k]*.8*(1-np.linspace(0, 1, 10))**.62+.024, 'limb', rng.uniform(-.9, .9), rng.random()); bones.append(lb); limbs.append((lb, R[k]*.8, L*.55))
    if kind == "C":  # nhanh 13 chia thang ve camera P10 nen thay thanh cuc reu: nan sang ngang, thon dan; khong dung rng chung de phan con lai giu nguyen
        o_ = bones[13]; k_ = next(i for i, l in enumerate(limbs) if l[0] is o_); q = walk(np.random.default_rng(77), o_.P[0], [-.72, -.22, .62], 3.0, 9, .12, .08, .02); nb = Bone(q, .17*(1-np.linspace(0, 1, 10))**.7+.022, 'limb', o_.twist, o_.vid); bones[13] = nb; limbs[k_] = (nb, limbs[k_][1]*.7, limbs[k_][2])
    nr = 9 if kind != "A" else 8
    for i in range(nr):
        a = i*2*math.pi/nr+rng.uniform(-.22, .22); L = rng.uniform(2.1, 3.9); P, R = ground_root(rng, a, r_tr*.5, 0, L, rng.uniform(.24, .36), rng.uniform(.75, 1.25) if kind != 'B' else rng.uniform(.55, .9)); tz = bones[0].P; q_ = np.exp(-np.linspace(0, 1, len(P))*6)[:, None]; P[:, :2] += q_*np.column_stack([np.interp(P[:, 2]*.8, tz[:, 2], tz[:, k]) for k in (0, 1)]); bones.append(Bone(P, R, 'root', rng.uniform(-.4, .4), rng.random()))
        if rng.random() < .65: k = rng.integers(3, 6); P2 = walk(rng, P[k], side(rng, norm(P[k+1]-P[k]), .8, 0 if rng.random() < .5 else math.pi), L*.45, 7, .10); P2[:, 2] = np.linspace(P[k, 2], -.2, 8); bones.append(Bone(P2, R[k]*.7*(1-np.linspace(0, 1, 8))**.7+.03, 'root', 0, rng.random()))
    thick = [b for b in bones if b.kind != 'limb' or True]; V, T, U, N, C = solid(thick, .038, 24500, holes, 2.4, seed)
    sec = []; cards = []
    for lb, r, L in limbs+[(b, .10, 6.5) for b in tops]:
        n = max(3, int(L/.92))
        for t in np.linspace(.34 if lb.kind == 'limb' else .60, 1, n+1):
            p, d = at(lb.P, min(t, .999)); dr = side(rng, d, rng.uniform(.55, 1.1) if t < 1 else .15); dr[2] = dr[2]*.6+rng.uniform(-.05, .30); l = rng.uniform(1.1, 2.3)*(1.15-.35*t); w = walk(rng, p, dr, l, 6, .24, .03, .06); R0 = max(.020, min(.055, np.interp(t, [0, 1], [r, .04])*.45)); sec.append((w, R0, rng.random()))
            if rng.random() < .75: k = rng.integers(2, 5); w2 = walk(rng, w[k], side(rng, norm(w[k+1]-w[k]), .8), l*.55, 4, .24, .03, .05); sec.append((w2, R0*.6, rng.random()))
    cen = np.vstack([b.P[len(b.P)//2] for b, _, _ in limbs]).mean(0)-[0, 0, 1.0]; mbs = [MB(), MB(), MB()]; mbs[0].push(V, T, U, N, C, 0)
    for lv, tg in ((1, 8600), (2, 2500)): Vd, Td, Ud, Nd, Cd = solid(thick, .05 if lv == 1 else .075, tg, holes, 2.4, seed, 4 if lv == 1 else 2); mbs[lv].push(Vd, Td, Ud, Nd, Cd, 0)
    for w, R0, vid in sec:
        r = R0*(1-np.linspace(0, 1, len(w)))+.007; w0 = .3; twig(mbs[0], w, r, 5 if R0 > .03 else 4, vid, w0, .7); twig(mbs[1], w[::2] if len(w) % 2 else w, r[::2] if len(w) % 2 else r, 3, vid, w0, .7)
        for t in ((.30, .52, .72, .88, 1.) if len(w) > 5 else (.45, .75, 1.)):
            p, d = at(w, min(t, .999)); dd = side(rng, d, rng.uniform(.45, 1.05) if t < 1 else .12); dd = norm(dd+[0, 0, rng.uniform(-.25, .12)]); cards.append((p, dd, rng.uniform(.75, 1.9), rng.uniform(0, 6.28), int(rng.choice(8, p=[.15, .15, .15, .14, .13, .12, .09, .07])), rng.uniform(.1, 1)))
    order = rng.permutation(len(cards)); nc = len(cards)
    for lv, keep, sc, nl, nw in ((0, 1., 1., 3, 1), (1, .60, 1.25, 2, 1), (2, .30, 1.7, 1, 1)):
        for i in order[:int(nc*keep)]:
            p, d, s, ro, ce, br = cards[i]; r2 = np.random.default_rng(i); leafcard(mbs[lv], p, d, cen, s*sc, ro, ce if lv < 2 or ce < 6 else 0, nl, nw, r2, br)
            if lv == 0 and i % 5 < 2: leafcard(mbs[lv], p, side(r2, d, .5), cen, s*sc*.8, ro+1.4, (ce+1) % 6, nl, nw, r2, br)
    obs = []; tr = []
    for lv in range(3): nm = name+("" if lv == 0 else "_LOD%d" % lv); me, Va, Ta = mbs[lv].mesh(nm, ["M_Bark", "M_Leaf"]); obs.append(add(nm, me)); tr.append(len(Ta))
    P = bones[0].P; ux = [hull("UCX_%s_%02d" % (name, i), u) for i, u in enumerate(UM)]; low = mbs[0].p[0][0]
    c0, c1, ra, rb = axis_of(UM[0]); d_ = (c1-c0)/np.linalg.norm(c1-c0); th = np.arange(10)/10*6.28318; ci = np.column_stack([np.cos(th), np.sin(th), 0*th]); ux.append(hull("UCX_%s_%02d" % (name, len(UM)), np.vstack([c0+ci*(ra+.28), c0+d_*1.0+ci*(ra+.20), c0+d_*2.0+ci*(ra+.04)])))
    # do lech than thay duoc so voi UCX (m, am la nam trong)
    b0 = bones[0]; j = int(holes[0][1]/.06); hd = b0.F[j]*math.cos(holes[0][2])+b0.B[j]*math.sin(holes[0][2]); hz_az = round(math.degrees(math.atan2(-hd[1], hd[0])), 1); dv = []
    for u in UM: c0, c1, ra, rb = axis_of(u); d = c1-c0; Lx = np.linalg.norm(d); d = d/Lx; t = (low-c0)@d; m = (t > .9) & (t < Lx-.2) if c0[2] < 0 else (t > .3) & (t < Lx-.3); q = low[m]-c0-t[m, None]*d; ds = np.linalg.norm(q, axis=1); ds = ds[ds < 1.45*ra]; dv.append([round(float(x), 2) for x in np.percentile(ds-(ra+(rb-ra)*.5), [5, 50, 95])] if len(ds) else None)
    m0 = mbs[0].p; Vb = m0[0][0]; low = Vb[(Vb[:, 2] > 1.0) & (Vb[:, 2] < 1.9)]; INFO[name] = dict(tris=tr, the_la=int(nc*1.4), cao=round(float(Va[:, 2].max()), 2), tan=[round(float(x), 1) for x in np.ptp(Va, 0)[:2]], than_r_1_1_9m=[round(float(x), 2) for x in np.percentile(np.hypot(low[:, 0]-np.interp(low[:, 2], P[:, 2], P[:, 0]), low[:, 1]-np.interp(low[:, 2], P[:, 2], P[:, 1])), [5, 50, 95])], ucx=len(ux), hoc_huong_ue=hz_az, than_tru_ucx=dv); log(name, INFO[name]); return obs, ux
def lodset(name, build, mats, ux=()):
    obs = []; tr = []
    for lv in range(3): mb = build(lv); nm = name+("" if lv == 0 else "_LOD%d" % lv); me, V, T = mb.mesh(nm, mats); obs.append(add(nm, me)); tr.append(len(T)); lv or INFO.__setitem__(name, dict(kich_thuoc=[round(float(x), 2) for x in np.ptp(V, 0)]))
    INFO[name]["tris"] = tr; log(name, INFO[name]); return obs, list(ux)
def make_root(name, seed, n, L):
    rng = np.random.default_rng(seed); B = [Bone([[0, 0, -.25], [0, 0, 0], [.02, 0, .10]], [.16, .15, .05], 'root')]
    for i in range(n):
        P, R = ground_root(rng, i*2*math.pi/n+rng.uniform(-.35, .35), .02, 0, L*rng.uniform(.75, 1.05), rng.uniform(.10, .15), .10, 12, .13); P[:, 2] += .03; B.append(Bone(P, R, 'root', rng.uniform(-.5, .5), rng.random())); k = rng.integers(3, 7); P2 = walk(rng, P[k], side(rng, norm(P[k+1]-P[k]), .8), L*.5, 6, .12); P2[:, 2] = np.linspace(P[k, 2], -.12, 7); B.append(Bone(P2, R[k]*.65*(1-np.linspace(0, 1, 7))**.7+.018, 'root', 0, rng.random()))
    def bld(lv): m = MB(); V, T, U, N, C = solid(B, (.016, .022, .03)[lv], (5200, 1900, 600)[lv], (), 1., seed, 3); m.push(V, T, U, N, C, 0); return m
    return lodset(name, bld, ["M_Bark"])
def gcard(mb, p, az, w, h, lean, ld, curve, cell, nl, br, base=.35, nw=1, wmul=1., droop=0.):
    """The co: canh duoi tren mat dat, nga dan theo huong ld. cell=(u0,v0,du,dv) trong atlas (v tu duoi len)."""
    r = np.array([math.cos(az), math.sin(az), 0]); g = np.array([math.cos(ld), math.sin(ld), 0]); v = np.linspace(0, 1, nl+1); u = np.linspace(0, 1, nw+1); P = [np.array(p, float)]
    for i in range(nl): t = lean+curve*(i+.5)/nl; P.append(P[-1]+h/nl*(g*math.sin(t)+np.array([0, 0, math.cos(t)])))
    P = np.array(P); V = (P[:, None]+(u-.5)[None, :, None]*w*r); V[..., 2] -= droop*np.abs(u-.5)[None, :]*2*w; V = V.reshape(-1, 3); q = np.arange(len(V)).reshape(nl+1, nw+1); a, b, c, e = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); T = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, e])]); vv, uu = [x.ravel() for x in np.meshgrid(v, u, indexing='ij')]
    U = np.column_stack([cell[0]+cell[2]*(.008+.984*uu), cell[1]+cell[3]*(.002+.99*vv)]); fn = np.cross(r, norm(P[-1]-P[0])); fn = fn if fn[2] > 0 else -fn; N = norm(np.tile([0, 0, 1.]+.35*fn, (len(V), 1))+.25*norm(np.array([p[0], p[1], .2]))); C = np.column_stack([np.zeros(len(V)), np.clip(.75*(1-vv*1.7), 0, 1), np.full(len(V), br), vv**1.5*wmul]); mb.push(V, T, U[T.ravel()], N, C, 0)
CB = [(i*.25, .5, .25, .5) for i in range(4)]; CA = [(i*.25, .25, .25, .25) for i in range(4)]; CC = [(i*.25, 0, .25, .25) for i in range(2)]; CF = (.5, 0, .25, .25); CW = (.75, 0, .25, .25)
def make_grass(name, seed, n, rad_, w, h, cells, lean, curve, nl, wdir=None, dir_spread=.5):
    rg = np.random.default_rng(seed); K = []
    for i in range(n): a = i*2.39996+rg.uniform(-.3, .3); rr = rad_*math.sqrt((i+.5)/n); K.append(((rr*math.cos(a), rr*math.sin(a), -.03), rg.uniform(0, 3.14159), w*rg.uniform(.85, 1.25), h*rg.uniform(.72, 1.15)*(1-.25*rr/rad_), lean*rg.uniform(.3, 1.4), (a+rg.normal(0, .7)) if wdir is None else wdir+rg.normal(0, dir_spread), curve*rg.uniform(.5, 1.3), cells[int(rg.integers(len(cells)))], rg.uniform(.15, 1)))
    od = rg.permutation(n)
    def bld(lv):
        m = MB(); f, ws, s = ((1, 1, nl), (.48, 1.45, max(1, nl-1)), (.2, 2.2, 1))[lv]
        for i in od[:max(3, round(n*f))]: p, az, ww, hh, le, ld, cu, ce, br = K[i]; gcard(m, p, az, ww*ws, hh, le, ld, cu, ce, s, br)
        return m
    return lodset(name, bld, ["M_Grass"])
def make_fern(name, seed, n, L):
    rg = np.random.default_rng(seed); K = [(i*2.4+rg.uniform(-.2, .2), L*rg.uniform(.7, 1.1), rg.uniform(.35, .85), rg.uniform(.7, 1.15), rg.uniform(.2, 1)) for i in range(n)]
    def bld(lv):
        m = MB()
        for a, l, le, cu, br in K[:(n, max(4, n*2//3), 4)[lv]]: gcard(m, (.03*math.cos(a), .03*math.sin(a), -.03), a+math.pi/2, l*.62, l, le, a, cu, CF, (4, 2, 1)[lv], br, nw=(2, 1, 1)[lv], wmul=.7, droop=.12)
        return m
    return lodset(name, bld, ["M_Grass"])
KIT = {}
for k, sd in (("A", 11), ("B", 27), ("C", 35)):
    if want("SM_Tree_"+k): KIT["SM_Tree_"+k] = make_tree(k, sd)
if want("SM_Root_A"): KIT["SM_Root_A"] = make_root("SM_Root_A", 5, 6, 1.35)
if want("SM_Root_B"): KIT["SM_Root_B"] = make_root("SM_Root_B", 6, 4, 1.7)
if want("SM_Grass_A"): KIT["SM_Grass_A"] = make_grass("SM_Grass_A", 1, 30, .62, .44, .36, CA, .22, .5, 2)
if want("SM_Grass_B"): KIT["SM_Grass_B"] = make_grass("SM_Grass_B", 2, 30, .60, .46, .98, CB, .14, .50, 3, 0., .8)
if want("SM_Grass_C"): KIT["SM_Grass_C"] = make_grass("SM_Grass_C", 4, 28, .66, .50, .78, CC, .62, .65, 3, 0., .35)
if want("SM_Fern_A"): KIT["SM_Fern_A"] = make_fern("SM_Fern_A", 9, 11, .80)
if want("SM_Bush_A"): KIT["SM_Bush_A"] = make_grass("SM_Bush_A", 12, 9, .28, .85, .72, [CW], .25, .35, 2)
if not NOEXP:
    for n, (obs, ux) in KIT.items():
        export([obs[0]]+ux, n); [export([o], o.name) for o in obs[1:]]
    log("xuat xong")
pj = os.path.join(R18, "kit_info.json"); old = json.load(open(pj)) if os.path.exists(pj) else {}; old.update(INFO); json.dump(old, open(pj, "w"), indent=1)
if not WANT: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLD, "ForestKit.blend"), compress=True); log("luu ForestKit.blend")
else: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(sys.argv[sys.argv.index("--")+1:][-1] if ARG[-1].endswith(".blend") else os.path.join(os.environ["TEMP"], "claude"), "x.blend") if False else DVK+r"/Luu_tu_nhap/island/kit_part_%s.blend" % WANT[0])
