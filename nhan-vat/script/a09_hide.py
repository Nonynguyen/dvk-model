"""a09_hide.py -- mat da nao KHONG BAO GIO nhin thay -> a09_body_hidden.json. Chay tren Knight_Rig.blend chua xoa mat.
-- <thu muc tam co pose_*.pkl, clip_*.pkl>. Tia ban cau tu tung mat da: chi tinh la bi che khi gap MAT TRONG cua giap cung (vai, khan, xich, toc, da khong duoc tinh).
Nhom 2 (lot): mat khuat luc nghi, o moi khung hoac bi che, hoac dang NAM NGOAI giap (ngay duoi no <= 20 mm co mat ngoai cua giap): xoa di thi thay giap, khong thay lo. Nhom nay chi bo 1 vong vanh."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, sys, glob, json, pickle, math
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE = DVK+'/models/nhan-vat/script/'; sys.path.insert(0, HERE); import a09_secondary as S
TMP = sys.argv[sys.argv.index('--') + 1]; CHECK = '--check' in sys.argv; D = bpy.data.objects; r = S.Rig(D['Armature'], D['SK_NuHiepSi']); bid = r.PN.index('body_low1')
bf = [(i, f) for i, (f, p) in enumerate(zip(r.F, r.Fp)) if p == bid]; F = [f for _, f in bf]; ids = np.array(sorted({v for f in F for v in f})); ren = {v: i for i, v in enumerate(ids)}; Fl = np.array([[ren[v] for v in f] for f in F]) if all(len(f) == 4 for f in F) else None; assert Fl is not None
SOFT = {'dress', 'khan', 'armor_dress', 'body_low1', 'eyes', 'eyelash_l', 'eyelash_r', 'star', 'star1', 'star2', 'Sphere_003', 'vien_ngoc', 'Ornament', 'vong_co', 'day_vai_deo_tay', 'mieng_vai_tay', 'vong_tay', 'vong_tay1', 'armor_dragon'}; OCC = [n for n in r.PN if n not in SOFT and not n.startswith(('chain', 'moc_khoa'))]; oi, oF = r.sub(OCC)
n = 48; g = (1 + 5 ** .5) / 2; H = np.array([(math.cos(2 * math.pi * k / g) * math.sqrt(1 - z * z), math.sin(2 * math.pi * k / g) * math.sqrt(1 - z * z), z) for k in range(n) for z in [(k + .5) / n]])
ST = []
for p in sorted(glob.glob(TMP + '/pose_*.pkl')): bn, _, _, d, q = pickle.load(open(p, 'rb')); assert bn == r.BN; ST.append((p, d, q))
for p in sorted(glob.glob(TMP + '/clip_*.pkl')): bn, d, q, _ = pickle.load(open(p, 'rb')); assert bn == r.BN; ST += [('%s@%d' % (p, k), d[k], q[k]) for k in range(0, len(d), (max(1, len(d) // 14) if '--moi_khung' not in sys.argv else 1 if len(d) < 80 else 15))]
ALL = '--moi_khung' in sys.argv
ST.insert(0, ('nghi', np.tile(np.eye(3), (len(r.BN), 1, 1)), r.H)); alive = np.ones(len(F), bool); lot = np.ones(len(F), bool); nl = np.zeros(len(F), int); seen = {}
for nm, d, q in ST:
    A = r.fk(d, q); P = r.skin(A, ids); t = BVHTree.FromPolygons(r.skin(A, oi).tolist(), oF); Q = P[Fl]; c = Q.mean(1); N = S.nrm(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); a = np.where(np.abs(N[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); T = S.nrm(np.cross(a, N)); B = np.cross(N, T); m0 = alive.sum()
    for i in np.where(alive | lot)[0]:
        for h in H:
            w = V(T[i] * h[0] + B[i] * h[1] + N[i] * h[2]); o = V(c[i]); L = .6; ok = False          # giap hai lop vo: di xuyen mat trong, chi can MOT mat quay ra ngoai chan la khuat
            for _ in range(8):
                x = t.ray_cast(o, w, L)
                if x[0] is None: break
                if x[1].dot(w) > .02: ok = True; break
                o = x[0] + w * 2e-5; L -= x[3]
            if not ok:
                alive[i] = False; lk = False
                if nm != 'nghi':                                         # tam va 4 goc deu phai co mat ngoai giap ngay duoi
                    lk = all((lambda x: x[0] is not None and x[1].dot(V(N[i])) > .2)(t.ray_cast(V(y - N[i] * .0003), V(-N[i]), .02)) for y in (c[i], *(Q[i] * .9 + c[i] * .1)))
                nl[i] += lk; lot[i] &= lk; break
    seen[nm.replace('\\', '/').split('/')[-1]] = int(m0 - alive.sum())
hid = set(np.where(alive)[0]); full = len(hid); vf = {}
for i, f in enumerate(F): [vf.setdefault(v, set()).add(i) for v in f]
for _ in range(2): hid = {i for i in hid if all(j in hid for v in F[i] for j in vf[v])}                 # giu vanh chuyen tiep 2 vong mat
h2 = set(np.where(lot)[0]); h2 = {i for i in h2 if all(j in h2 for v in F[i] for j in vf[v])}; print('NHOM LOT', int(lot.sum()), 'sau bo 1 vanh', len(h2), 'them moi', len(h2 - hid), 'mat co luc lot that', int((nl[list(h2)] > 0).sum()) if h2 else 0); hid |= h2
# kiem lan cuoi tren luoi DAY DU: 54 huong camera, tam + 4 goc moi mat; mat nao co luc thay duoc thi giu lai ca vanh quanh no
CAM = np.array([[math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)] for a in np.radians(np.arange(0, 360, 20)) for e in np.radians([-12, 8, 30])]); lo = {}; al = np.arange(len(r.co))
for nm, d, q in ST:
    W_ = r.skin(r.fk(d, q), al); P = W_[ids]; t = BVHTree.FromPolygons(W_.tolist(), r.F)
    for i in hid - set(lo):
        Q = P[Fl[i]]; c = Q.mean(0); m = S.nrm(np.cross(Q[2] - Q[0], Q[3] - Q[1])); us = [V(u) for u in CAM if u @ m > .1]
        if any(t.ray_cast(V(y + m * .0004), u, 6)[0] is None for y in (c, *(Q * .8 + c * .2)) for u in us): lo[i] = nm.replace('\\', '/').split('/')[-1]
hid -= set(lo) | {j for i in lo for v in F[i] for j in vf[v]}; print('MAT CO LUC LO (giu lai)', len(lo), dict(list(lo.items())[:8]))
print('TU THE + KHUNG', len(ST), 'mat an hoan toan', full, 'sau khi chua vanh', len(hid), '/', len(F)); json.dump({'faces': sorted(int(i) for i in hid), 'tong_mat': len(F), 'so_tu_the': len(ST)}, open(__import__('os').environ.get('A09_HIDE_OUT') or HERE + 'a09_body_hidden.json', 'w'))
