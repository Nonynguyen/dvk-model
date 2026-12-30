# -*- coding: utf-8 -*-
"""Rung nen quanh trang co: 3 mau SM_TreeBG_A/B (cay) va SM_TreeBG_C (bui tang thap), toi da 2.000 tam giac, tan dac. KHONG dung toi dia hinh, heightfield, hai cay khung.
Chay sau a16_island.py: blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a16_bgforest.py -- [--noexport]
Doc Island.blend + a16_island_base.json, them nhom forest_bg, ghi lai JSON + FBX + Island.blend. Lay luon SM_Tree_C moi nhat (KITC=duong dan .blend)."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
SRC_ = DVK+r"/models/moi-truong/blender"; bpy.ops.wm.open_mainfile(filepath=os.path.join(SRC_, "Island.blend"))
from a16_lib import *
NOEXP = "--noexport" in sys.argv; PJ = os.path.join(ROOT, "models/moi-truong/bo-tri/placements_island.json")
for o in [o for o in bpy.data.objects if "TreeBG" in o.name]: bpy.data.objects.remove(o)
for m in [m for m in bpy.data.meshes if "TreeBG" in m.name]: bpy.data.meshes.remove(m)
bpy.context.view_layer.layer_collection.children["Kit"].exclude = False
if os.environ.get("KITC"):  # thay luoi SM_Tree_C trong kho bang ban moi
    with bpy.data.libraries.load(os.environ["KITC"], link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith("SM_Tree_C")]
    for q in b.objects:
        n = q.name.split(".")[0]; old = bpy.data.objects[n].data; new = q.data
        for i, m in enumerate(new.materials): new.materials[i] = bpy.data.materials[m.name.split(".")[0]]
        old.user_remap(new); bpy.data.objects.remove(q); bpy.data.meshes.remove(old); new.name = n
# ------------------------------------------------------------------ mau cay
def tube_(P, R, n, vid):
    P = np.asarray(P, float); T = norm(np.gradient(P, axis=0)); up = np.array([1., 0, 0]) if abs(T[0, 0]) < .8 else np.array([0, 1., 0]); F = norm(np.cross(T, up)); B = np.cross(T, F); th = np.arange(n)/n*6.28318; V = (P[:, None]+np.asarray(R)[:, None, None]*(np.cos(th)[None, :, None]*F[:, None]+np.sin(th)[None, :, None]*B[:, None])).reshape(-1, 3); a = np.repeat(np.arange(len(P)), n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T_, U = [], []
    for i in range(len(P)-1):
        for k in range(n):
            q = (k+1) % n; A, B_, C, D = i*n+k, i*n+q, (i+1)*n+q, (i+1)*n+k; uv = lambda r, c: (c/n*2, L[r]/1.3); T_ += [(A, B_, C), (A, C, D)]; U += [uv(i, k), uv(i, k+1), uv(i+1, k+1), uv(i, k), uv(i+1, k+1), uv(i+1, k)]
    N = norm(V-P[a]); return V, np.array(T_), np.array(U), N, np.column_stack([np.clip(.35+.4*N[:, 2]-.06*V[:, 2], 0, 1), np.full(len(V), .35), np.full(len(V), vid), np.clip((V[:, 2]-3)/40, 0, .2)])
def build(name, seed, H, rad, base, trunk, nc, size, lv):
    rng = np.random.default_rng(seed); PT = []; blobs = []
    if trunk:
        z = np.array([-.6, 0, .8, 2.4, H*.42, H*.7]); P = np.column_stack([np.cumsum(rng.normal(0, .22, 6))*(z > .5), np.cumsum(rng.normal(0, .22, 6))*(z > .5), z]); PT.append(tube_(P, np.array([1.05, .85, .56, .46, .34, .10]), 7 if lv == 0 else 4, .5)); top = P[-2]
        for i in range(5):
            a = i*2.4+rng.uniform(-.3, .3); e = np.array([math.cos(a)*rad*.7, math.sin(a)*rad*.7, H*rng.uniform(.46, .88)]); s0 = np.array([P[3, 0], P[3, 1], 2.6+i*.55]); Q = np.array([s0, s0*.45+e*.55+[0, 0, -.4], e]); PT += [tube_(Q, [.24, .16, .05], 4 if lv == 0 else 3, .5)]; blobs.append((e, np.array([rad*.52, rad*.52, H*.17])*rng.uniform(.62, 1.15)))
        blobs += [(np.array([top[0], top[1], H*.80]), np.array([rad*.55, rad*.55, H*.20])), (np.array([0, 0, H*.58]), np.array([rad*.72, rad*.72, H*.2]))]
        for i in range(4): a = i*1.571+rng.uniform(0, 1.2); blobs.append((np.array([math.cos(a)*rad*.62, math.sin(a)*rad*.62, base+H*.13]), np.array([rad*.42, rad*.42, H*.13])))
    else:
        for i in range(6): a = i*1.05+rng.uniform(-.3, .3); r = rad*(.55 if i else 0); blobs.append((np.array([r*math.cos(a), r*math.sin(a), H*rng.uniform(.28, .55)]), np.array([rad*.5, rad*.5, H*rng.uniform(.38, .5)])))
    w = np.array([b[1].prod()**(2/3) for b in blobs]); w /= w.sum(); cen = np.array([0, 0, H*.50 if trunk else 0.]); V, T, U, N, C = [], [], [], [], []; k = 0
    # vien tan: phan la nhin thay cua the (~0,4 canh) chi duoc nho khoi khoi tan mot it, the khong du lang gieng thi bo -> khong con tam la roi tren troi
    BC_, BR_ = np.array([b[0] for b in blobs]), np.array([b[1] for b in blobs]); sd = lambda p: float(((np.linalg.norm((p-BC_)/BR_, axis=1)-1)*BR_.min(1)).min()); CD = []
    while len(CD) < nc:
        c, r = blobs[int(rng.choice(len(blobs), p=w))]; d = norm(rng.normal(0, 1, 3)); sp = rng.random() < .35; rr = 1. if sp else rng.uniform(.45, 1.)**.6; s = size*(rng.uniform(.34, .52) if sp else rng.uniform(.65, 1.0)); CD.append((c, r, d, sp, rr, s, int(rng.integers(4)), rng.uniform(0, 6.283), rng.uniform(0, 1), rng.normal(0, .6, 3)))
    if lv: CD = CD[:int(nc*.34)]
    PS = []
    for c, r, d, sp, rr, s, cell, ro, br, jn in CD:
        s = s*(1.5 if lv else 1.); f = rr
        while f > .1 and sd(c+d*r*f)+.4*s > (.40 if sp else .15): f -= .03
        PS.append((c+d*r*f, s, f))
    PP, SS = np.array([q[0] for q in PS]), np.array([q[1] for q in PS]); nb = np.array([(np.linalg.norm(PP-a, axis=1) < .36*(SS+b)).sum()-1 for a, b in zip(PP, SS)])
    for (c, r, d, sp, _, _, cell, ro, br, jn), (p, s, rr), nn in zip(CD, PS, nb):
        if nn < 4: continue
        p = p.copy(); p[2] = max(p[2], s*.30); n_ = norm(d*[1, 1, .25]*.6+jn*[1, 1, .35]); x = norm(np.cross(n_, [.03, .05, 1.])); y = np.cross(n_, x); a_, b_ = x*math.cos(ro)+y*math.sin(ro), -x*math.sin(ro)+y*math.cos(ro)
        q = np.array([p-(a_+b_)*s/2, p+(a_-b_)*s/2, p+(a_+b_)*s/2, p-(a_-b_)*s/2]); cx, cy = (cell % 2)*.5, .5-(cell//2)*.5; uv = np.array([[cx, cy], [cx+.5, cy], [cx+.5, cy+.5], [cx, cy+.5]])*.996+.002; V.append(q); T += [[k, k+1, k+2], [k, k+2, k+3]]; U += [uv[j] for j in (0, 1, 2, 0, 2, 3)]; N.append(norm(norm(q-cen)*.9+[0, 0, .35])); dep = np.clip(1.10-rr, 0, .6)+.45*np.clip(1-(p[2]-base)/(H*.6), 0, 1); C.append(np.column_stack([np.zeros(4), np.full(4, min(dep, .9)), np.full(4, br*.8), np.full(4, .25+.35*min(p[2]/H, 1))])); k += 4
    V, N, C, T, U = np.vstack(V), np.vstack(N), np.vstack(C), np.array(T), np.array(U); VV, TT, UU, NN, CC, MM, o = [V], [T], [U], [N], [C], [np.full(len(T), 1 if trunk else 0)], len(V)
    for v, t, u, n, c in PT: VV.append(v); TT.append(t+o); UU.append(u); NN.append(n); CC.append(c); MM.append(np.zeros(len(t), int)); o += len(v)
    nm = name+("" if lv == 0 else "_LOD1"); me = mk_mesh(nm, np.vstack(VV), np.vstack(TT), np.vstack(UU), ["M_Bark", "M_LeafBG"] if trunk else ["M_LeafBG"], np.concatenate(MM), np.vstack(NN), np.vstack(CC), corner_uv=True); return add(nm, me)
SPEC = {"SM_TreeBG_A": (5, 15.0, 5.4, 2.6, True, 830, 2.5), "SM_TreeBG_B": (6, 12.0, 6.4, 1.9, True, 830, 2.6), "SM_TreeBG_C": (7, 4.6, 3.6, 0., False, 260, 2.2)}; UN = {}
for n, sp in SPEC.items():
    o0, o1 = build(n, *sp, 0), build(n, *sp, 1); ux = [ucx_cyl("UCX_%s_00" % n, (np.array([0, 0, -.5]), np.array([0, 0, 4.])), .75, .45)] if sp[4] else []; UN[n] = [len(o0.data.polygons), len(o1.data.polygons)]
    if not NOEXP: export([o0]+ux, n); export([o1], o1.name)
log("mau nen", UN)
# ------------------------------------------------------------------ dat: vanh rung quanh trang, cach duong it nhat 20 m, chua khe bien
GAPS = [tuple(float(v) for v in g.split(",")) for g in os.environ.get("GAPS", "9,68.4,1.9;9,-18,1.8;11,-31,0.9;13,-72,1.6;13,75,1.8").split(";")]   # (chi so diem, goc tu bac, nua goc)
def in_gap(X, Y, R):
    m = np.zeros(np.shape(X), bool)
    for i, a, h in GAPS: dx, dy = X-RP[int(i), 0], Y-RP[int(i), 1]; d = np.hypot(dx, dy); da = (np.degrees(np.arctan2(dy, dx))-a+180) % 360-180; m |= (np.abs(da) < h+np.degrees(np.arctan2(R, np.maximum(d, 1)))) & (d > 18)
    return m
PL = json.load(open(os.path.join(SRC_, "a16_island_base.json")))   # ban chua co rung nen, a16_island.py ghi
TR = np.array([[e["x"]/100, e["y"]/100] for e in PL if "Tree" in e["asset"]])
cut = [e for e in PL if e["asset"].startswith("SM_Tree_") and e["group"] != "frame" and in_gap(np.array([e["x"]/100]), np.array([e["y"]/100]), 3.0)[0] and math.hypot(e["x"], e["y"])/100 > 80 and nearest(np.array([[e["x"]/100, e["y"]/100]]), BOTH)[0][0] > 14]
PL = [e for e in PL if not any(e is c for c in cut)]; rng = np.random.default_rng(SEED+77); BG = []; pos = [tuple(p) for p in TR]
def scatter(n, dr0, dr1, sp, names, p, smin, smax, R, spt, tries=60000):
    P = rng.uniform(-150, 150, (tries, 2)); X, Y, r, c, d, g = fields(P); dp = nearest(P, BOTH)[0]; ok = (r > g+dr0) & (r < g+dr1) & (c > 16) & (dp > 20) & ~in_gap(X, Y, R); k = 0; mine = []
    for x, y in P[ok]:
        if k >= n: break
        A = np.array(pos); 
        if np.hypot(A[:, 0]-x, A[:, 1]-y).min() < spt: continue
        if mine and np.hypot(*(np.array(mine)-[x, y]).T).min() < sp: continue
        a = str(rng.choice(names, p=p)); s = rng.uniform(smin, smax); q = np.array([[x, y], [x+1, y], [x-1, y], [x, y+1], [x, y-1]]); BG.append(dict(asset=a, x=round(x*100, 1), y=round(y*100, 1), z=round(float(height(q).min())*100-(8 if a[-1] != "C" else 25), 1), yaw=round(rng.uniform(0, 360), 1), pitch=0, roll=0, scale=round(s, 3), group="forest_bg", collide=a[-1] != "C")); mine.append((x, y)); k += 1
    if names[0][-1] != "C": pos.extend(mine)
    return k
n = [scatter(200, 1.5, 12, 5.0, ["SM_TreeBG_A", "SM_TreeBG_B"], [.5, .5], .70, 1.20, 3.6, 3.2), scatter(200, 12, 26, 5.8, ["SM_TreeBG_A", "SM_TreeBG_B"], [.7, .3], .90, 1.45, 3.6, 3.2), scatter(320, 4, 24, 4.2, ["SM_TreeBG_C"], [1.], .75, 1.35, 3.2, 2.0)]
add_ = sum(UN[e["asset"]][0] for e in BG); a1 = sum(UN[e["asset"]][1] for e in BG); REP = dict(mau=UN, so=n, bo_cay_cu_trong_khe=[[e["asset"], e["x"], e["y"], e["group"]] for e in cut], khe=GAPS, tam_giac_them_LOD0=add_, tam_giac_them_LOD1=a1); log(json.dumps(REP)); json.dump(REP, open(os.path.join(R18, "bgforest.json"), "w"), indent=1)
if not NOEXP: json.dump(PL+BG, open(PJ, "w"), indent=0)
for o in list(bpy.data.collections["Placed"].objects): bpy.data.objects.remove(o)
for e in PL+BG: o = bpy.data.objects.new("i_"+e["asset"], bpy.data.objects[e["asset"]].data); o.matrix_world = Matrix.Translation((e["x"]/100, -e["y"]/100, e["z"]/100)) @ Matrix.Rotation(-math.radians(e["yaw"]), 4, 'Z') @ Matrix.Scale(e["scale"], 4); bpy.data.collections["Placed"].objects.link(o)
bpy.context.view_layer.layer_collection.children["Kit"].exclude = True; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC_, "Island.blend"), compress=True); log("luu")
