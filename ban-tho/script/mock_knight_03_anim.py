"""mock_knight_03_anim.py -- tinh tu the bang FK + IK hai khuc, ghi key moi khung (da bake) cho 4 clip.
Khong tao xuong dieu khien trong rig. Huong truoc = -Y. root dung yen."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, math, json, sys
from mathutils import Vector as V, Matrix, Quaternion
OUT = DVK+'/models/nhan-vat/blender/Knight_mock.blend'
arm = bpy.data.objects['Armature']; ad = arm.data; sc = bpy.context.scene
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
arm.animation_data_clear()
BN = [b.name for b in ad.bones]                                    # cha truoc con
PAR = {b.name: (b.parent.name if b.parent else None) for b in ad.bones}
H = {b.name: b.head_local.copy() for b in ad.bones}; TL = {b.name: b.tail_local.copy() for b in ad.bones}
RR = {b.name: b.matrix_local.to_3x3() for b in ad.bones}
I3 = Matrix.Identity(3); rad = math.radians; deg = math.degrees; pi = math.pi
def rot(ax, d): return Matrix.Rotation(rad(d), 3, V(ax))
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
def frame(d, h):
    d = d.normalized(); h = (h - d * h.dot(d)).normalized(); return Matrix((d, h, d.cross(h))).transposed()
def align(d0, h0, d1, h1): return frame(d1, h1) @ frame(d0, h0).transposed()
def two(S, T, a, b, pole):
    d = T - S; L = d.length; over = max(0, L - (a + b) * .9985); L = min(L, (a + b) * .9985); u = d.normalized(); T = S + u * L
    x = (a * a - b * b + L * L) / (2 * L); y = math.sqrt(max(0, a * a - x * x)); p = (pole - u * pole.dot(u)).normalized()
    return S + u * x + p * y, T, p.cross(u).normalized(), over
def twist(D, ax):                                                  # goc xoan cua D quanh ax (do), va goc nghieng con lai
    q = D.to_quaternion(); t = 2 * math.atan2(V((q.x, q.y, q.z)).dot(ax), q.w); t = (t + pi) % (2 * pi) - pi
    sw = q @ Quaternion(ax, -t); return deg(t), min(deg(sw.angle), 360 - deg(sw.angle))
SW0 = RR['Sword_R']; STAT = {}
KN = [H[n + '_01_r'] for n in ('index', 'middle', 'ring', 'pinky')]
LAT = (H['index_01_r'] - H['pinky_01_r']).normalized(); FWD = sum(KN, V()) / 4 - H['hand_r']; FWD = (FWD - LAT * FWD.dot(LAT)).normalized(); PALM = SW0.col[1].copy()
MIR = Matrix.Diagonal((-1, 1, 1))

GRIP = {'index': (43, 102, 172), 'middle': (71, 119, 195), 'ring': (81, 117, 180), 'pinky': (61, 171, 222)}   # goc tuyet doi so voi huong ban tay, khop theo can that 3,57 cm
def fingers_r(P, g=1.0, grip=None):
    ax = FWD.cross(PALM)
    for n, tgt in (grip or GRIP).items():
        pr = 0
        for k in range(3):
            b = '%s_0%d_r' % (n, k + 1); d = TL[b] - H[b]; a0 = deg(math.atan2(d.dot(PALM), d.dot(FWD))); need = (tgt[k] - a0) * g
            P.loc[b] = Matrix.Rotation(rad(need - pr), 3, ax); pr = need
    # ngon cai: khep vao can roi gap om
    b = 'thumb_01_r'; d = (TL['thumb_03_r'] - H[b]).normalized(); goal = (H['Sword_R'] + LAT * .040 + PALM * .018 + FWD * .034 - H[b]).normalized()
    ax1 = d.cross(goal).normalized(); P.loc[b] = Matrix.Rotation(d.angle(goal) * .9 * g, 3, ax1)
    ax2 = goal.cross(-PALM + FWD * .2).normalized()
    P.loc['thumb_02_r'] = Matrix.Rotation(rad(34 * g), 3, ax2); P.loc['thumb_03_r'] = Matrix.Rotation(rad(28 * g), 3, ax2)
def fingers_l(P, c):
    ax = MIR @ FWD.cross(PALM); ax = -ax                            # guong: truc quay dao dau
    for i, n in enumerate(('index', 'middle', 'ring', 'pinky')):
        for k in range(3): P.loc['%s_0%d_l' % (n, k + 1)] = Matrix.Rotation(rad(c * (.8 + .15 * i)), 3, ax)

class Pose:
    def __init__(s): s.loc = {}; s.lo = {}; s.D = {}; s.P = {}; s.off = V(); s.info = {}
    def fk(s, names):
        for b in names:
            p = PAR[b]
            if p is None: s.D[b] = I3.copy(); s.P[b] = V(); continue
            s.D[b] = s.D[p] @ s.loc.get(b, I3); s.P[b] = s.P[p] + s.D[p] @ (H[b] - H[p] + s.lo.get(b, V()))
            if b == 'pelvis': s.P[b] = H[b] + s.off
    def setabs(s, b, D): s.loc[b] = s.D[PAR[b]].transposed() @ D; s.fk([b])
    def trunk(s, pelvis, sp1, sp2, ch, neck, head, off):
        s.off = V(off); s.loc.update(pelvis=pelvis, spine_01=sp1, spine_02=sp2, chest=ch); s.fk(['root', 'pelvis', 'spine_01', 'spine_02', 'chest'])
        s.loc['neck'] = neck; s.fk(['neck']); s.setabs('head', head)
    def leg(s, sf, ank, pitch, yaw, toe, pole):
        t, c, f, bl = ('thigh' + sf, 'calf' + sf, 'foot' + sf, 'ball' + sf); s.fk([t])
        a = (H[c] - H[t]); b = (H[f] - H[c]); K, A, h, over = two(s.P[t], ank, a.length, b.length, pole)
        s.setabs(t, align(a, X, K - s.P[t], h)); s.setabs(c, align(b, X, A - K, h))
        Yw = rot(Z, yaw); s.setabs(f, Yw @ rot(X, pitch)); s.setabs(bl, Yw @ rot(X, toe)); s.info['over' + sf] = over
    def armr(s, grip, tip, pole, clav=I3):
        s.loc['clavicle_r'] = clav; s.fk(['clavicle_r', 'upperarm_r']); S = s.P['upperarm_r']
        u0 = H['lowerarm_r'] - H['upperarm_r']; f0 = H['hand_r'] - H['lowerarm_r']; h0 = u0.cross(f0).normalized()
        t = tip.normalized(); w = grip - (grip - S).normalized() * .09; g0 = H['Sword_R'] - H['hand_r']
        for _ in range(25):
            E, T, h, over = two(S, w, u0.length, f0.length, pole); f = (T - E).normalized()
            x = f - t * f.dot(t); x.normalize(); Dh = Matrix((x, t.cross(x), t)).transposed() @ SW0.transposed(); w = w.lerp(grip - Dh @ g0, .6)
        s.setabs('upperarm_r', align(u0, h0, E - S, h)); Df = align(f0, h0, T - E, h)
        tw, sw = twist(Df.transposed() @ Dh, f0.normalized())
        s.setabs('lowerarm_r', Df @ Matrix.Rotation(rad(tw * .65), 3, f0.normalized())); s.setabs('hand_r', Dh); fingers_r(s)
        s.loc['pauldron_r'] = I3.slerp_to(s.loc['upperarm_r'], .38) if hasattr(I3, 'slerp_to') else Quaternion().slerp(s.loc['upperarm_r'].to_quaternion(), .38).to_matrix()
        s.info.update(tw=tw, sw=sw, overr=over, goc=deg(f.angle(t)))
    def armh(s, hp, Dh, sp, Ds, pole, clav=I3, g=1.0, grip=None):       # dat co tay hp/Dh va kiem sp/Ds doc lap: Sword_R truot trong ban tay
        s.loc['clavicle_r'] = clav; s.fk(['clavicle_r', 'upperarm_r']); S = s.P['upperarm_r']
        u0 = H['lowerarm_r'] - H['upperarm_r']; f0 = H['hand_r'] - H['lowerarm_r']; h0 = u0.cross(f0).normalized()
        E, T, h, over = two(S, hp, u0.length, f0.length, pole)
        s.setabs('upperarm_r', align(u0, h0, E - S, h)); Df = align(f0, h0, T - E, h); tw, sw = twist(Df.transposed() @ Dh, f0.normalized())
        s.setabs('lowerarm_r', Df @ Matrix.Rotation(rad(tw * .65), 3, f0.normalized())); s.setabs('hand_r', Dh); fingers_r(s, g, grip)
        s.loc['Sword_R'] = Dh.transposed() @ Ds; s.lo['Sword_R'] = Dh.transposed() @ (sp - s.P['hand_r']) - (H['Sword_R'] - H['hand_r']); s.fk(['Sword_R'])
        s.loc['pauldron_r'] = Quaternion().slerp(s.loc['upperarm_r'].to_quaternion(), .38).to_matrix(); s.info.update(tw=tw, sw=sw, overr=over, goc=deg((T - E).normalized().angle(Ds @ SW0.col[2])))
    def arml(s, wrist, pole, clav=I3, curl=9, tw=0, flex=0):
        s.loc['clavicle_l'] = clav; s.fk(['clavicle_l', 'upperarm_l']); S = s.P['upperarm_l']
        u0 = H['lowerarm_l'] - H['upperarm_l']; f0 = H['hand_l'] - H['lowerarm_l']; h0 = u0.cross(f0).normalized()
        E, T, h, over = two(S, wrist, u0.length, f0.length, pole); s.setabs('upperarm_l', align(u0, h0, E - S, h)); Df = align(f0, h0, T - E, h); ax = f0.normalized()
        s.setabs('lowerarm_l', Df @ Matrix.Rotation(rad(tw * .6), 3, ax)); s.setabs('hand_l', Df @ Matrix.Rotation(rad(tw), 3, ax) @ Matrix.Rotation(rad(flex), 3, -(MIR @ FWD.cross(PALM)))); fingers_l(s, curl); s.info['overl'] = over
    def done(s): s.fk([b for b in BN])

# ---------- chuoi vay / khan: moi dot mot goc vuon ra ngoai (tuyet doi) + mot goc bay ra sau ----------
LEGPT = [('thigh', 'calf', .45, .085), ('thigh', 'calf', .75, .08), ('thigh', 'calf', 1.0, .08), ('calf', 'foot', .3, .078), ('calf', 'foot', .65, .07), ('calf', 'foot', 1.0, .075), ('foot', 'heel', 1.0, .075)]
def legpts(P, sf):
    r = []
    for a, b, t, rd in LEGPT:
        pa = P.P[a + sf]; pb = P.P[b + sf] if b != 'heel' else pa + P.D[a + sf] @ V((0, .065, -.115)); r.append((pa.lerp(pb, t), rd))
    return r
CH = {'skirt_b': (Y, '_l_r', 1), 'skirt_fl': (V((.42, -.91, 0)), '_l', .62), 'skirt_fr': (V((-.42, -.91, 0)), '_r', .62), 'skirt_l': (X, '_l', .5), 'skirt_r': (-X, '_r', .5), 'cape': (Y, '_r', .8)}
TAIL = {'skirt_b': V((0, .36, -.35)), 'skirt_l': V((.26, .10, -.35)), 'skirt_r': V((-.26, .10, -.35))}
IDLE0 = {}
def cloth(poses, loop, drag, back, sway, margin=.02, T=None):
    N = len(poses); dt = 1 / 30
    for c, (n, legs, k_) in CH.items():
        bs = [b for b in BN if b.startswith(c + '_0')]; axo = (-Z).cross(n); m = len(bs); lows = []
        # gioi han duoi de vai nam ngoai chan
        low = [[-60.0] * N for _ in bs]; base = []
        for i, P in enumerate(poses):
            P.fk([bs[0]]); D0 = P.D['pelvis'] if c != 'cape' else P.D['chest']; D0 = Quaternion().slerp(D0.to_quaternion(), .55).to_matrix(); base.append(D0)
        def solve(i, th, side, clampit):
            P = poses[i]; j = P.P[bs[0]].copy(); out = []
            pts = [q for sf in ('_l', '_r') if sf in legs for q in legpts(P, sf)]
            for k, b in enumerate(bs):
                a = th[k]
                seg = TL[b] - H[b]; L = seg.length; so = math.atan2(seg.dot(n), -seg.z)
                if clampit:
                    need = -60
                    for p, rd in pts:
                        r = p - j; dep = -r.z; s_ = r.dot(n) + rd + (margin if c != 'skirt_b' else .06)
                        if dep < .03 or s_ < -.05: continue
                        dist = math.hypot(dep, s_)
                        if k < m - 1 and dist > L * 1.08: continue
                        need = max(need, deg(math.atan2(s_, dep) - so))
                    need = max(need, th[k] if need < -59 else need); a = max(a, min(need, 75) * (k_ if k_ < 1 else 1)); 
                D = rot(axo, a) @ rot(X, side[k]) @ base[i]; out.append((a, D)); j = j + D @ seg
                if k == m - 2 and c in TAIL: poses[i].info['z3' + c] = j.z
            return out
        dg = drag.get(c, (0, 0, 0, 0)); sd = back.get(c, (0,) * 4)
        th = list(dg[:m]); vel = [0.0] * m; rec = None
        reps = 8 if loop else 1
        for rep in range(reps):
            rec = []
            for i in range(N):
                ph = i / N if loop else 0
                tg = []
                for k in range(m):
                    t = dg[k] + (sway * math.sin(4 * pi * ph - .9 * k + (.5 if c != 'cape' else 0)) if loop else 0)
                    if k: t += .35 * (th[k - 1] - dg[k - 1])
                    if k == m - 1 and c in TAIL:                    # duoi vay: tu roi xuong san neu toi duoc
                        z3 = poses[i].info.get('z3' + c, .36); q = TAIL[c]; o = q.dot(n)
                        R_ = math.hypot(o, q.z); v = (.02 - z3) / R_; a0 = math.atan2(o, -q.z)
                        need = deg(math.asin(max(-1, min(1, 0 + v + 0))) + 0) if False else deg(-math.acos(max(-1, min(1, -v))) + 0) if False else None
                        # z(a) = z3 + o*sin(a) + q.z*cos(a)
                        best = min(range(-22, int(max(dg[k], -21)) + 1), key=lambda A: abs(z3 + o * math.sin(rad(A)) + q.z * math.cos(rad(A)) - .015)); t = best
                    tg.append(t)
                for _ in range(4):
                    for k in range(m):
                        w = (11, 9, 8, 7)[k]; acc = w * w * (tg[k] - th[k]) - 2 * .55 * w * vel[k]; vel[k] += acc * dt / 4; th[k] += vel[k] * dt / 4
                sol = solve(i, th, sd, True)
                for k in range(m):
                    if sol[k][0] > th[k] + 1e-6: vel[k] = max(vel[k], 0) * .5 + .5 * (sol[k][0] - th[k]) / dt * .3; th[k] = sol[k][0]
                rec.append(list(th))
        # noi rong + lam muot tuan hoan
        g = (.06, .24, .4, .24, .06)
        def at(i, k): return rec[i % N][k] if loop else rec[max(0, min(N - 1, i))][k]
        mx = [[max(at(i - 1, k), at(i, k), at(i + 1, k)) for k in range(m)] for i in range(N)]
        def am(i, k): return mx[i % N][k] if loop else mx[max(0, min(N - 1, i))][k]
        sm = [[sum(g[q + 2] * am(i + q, k) for q in range(-2, 3)) for k in range(m)] for i in range(N)]
        if loop: IDLE0.setdefault(c, list(sm[0]))                       # clip dau tien la Idle: lam moc dau/cuoi cho Slash
        else:
            for i in range(N):
                q = max(0, min(1, i / 4, (N - 1 - i) / 6)); q = q * q * (3 - 2 * q); sm[i] = [IDLE0[c][k] * (1 - q) + sm[i][k] * q for k in range(m)]
        STAT.setdefault('cloth', {})[c] = [(round(min(s[k] for s in sm)), round(max(s[k] for s in sm))) for k in range(m)]
        for i, P in enumerate(poses): P.ch = getattr(P, 'ch', {}); P.ch[c] = (sm[i], [D for _, D in solve(i, sm[i], sd, False)], bs)
    for P in poses:
        for c, (_, Ds, bs) in P.ch.items():
            for b, D in zip(bs, Ds): P.setabs(b, D)
        P.done()

def write(name, poses, loop):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act; seq = poses + ([poses[0]] if loop else []); prev = {}
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    for i, P in enumerate(seq):
        for pb in arm.pose.bones:
            b = pb.name; p = PAR[b]; d = (P.D[p].transposed() @ P.D[b]) if p else I3; q = (RR[b].transposed() @ d @ RR[b]).to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i, group=b)
            pb.location = RR[b].transposed() @ P.off if b == 'pelvis' else (0, 0, 0)
            if b == 'Sword_R': pb.location = RR[b].transposed() @ P.lo.get(b, V())
            if b in ('root', 'pelvis', 'Sword_R'): pb.keyframe_insert('location', frame=i, group=b)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = len(seq) - 1; act.use_cyclic = loop
    ov = {k: round(max(P.info.get(k, 0) for P in poses), 4) for k in ('over_l', 'over_r', 'overr', 'overl')}
    print('CLIP', name, 'khung 0..%d' % (len(seq) - 1), 'vuot tam voi (m)', ov, 'co tay phai xoan %.0f..%.0f nghieng max %.0f' % (min(P.info['tw'] for P in poses), max(P.info['tw'] for P in poses), max(P.info['sw'] for P in poses)), STAT.get('cloth'))

def hermite(keys, u, m0=None, m1=None):                            # keys [(u,val)], spline bac ba khong deu
    n = len(keys); T = []
    for i in range(n):
        if i == 0: T.append(m0 if m0 is not None else (keys[1][1] - keys[0][1]) / (keys[1][0] - keys[0][0]))
        elif i == n - 1: T.append(m1 if m1 is not None else (keys[-1][1] - keys[-2][1]) / (keys[-1][0] - keys[-2][0]))
        else: T.append((keys[i + 1][1] - keys[i - 1][1]) / (keys[i + 1][0] - keys[i - 1][0]))
    for i in range(n - 1):
        if u <= keys[i + 1][0] or i == n - 2:
            h = keys[i + 1][0] - keys[i][0]; t = (u - keys[i][0]) / h
            return (2 * t**3 - 3 * t**2 + 1) * keys[i][1] + (t**3 - 2 * t**2 + t) * h * T[i] + (-2 * t**3 + 3 * t**2) * keys[i + 1][1] + (t**3 - t**2) * h * T[i + 1]
def pchip(keys, u):
    n = len(keys); d = [(keys[i + 1][1] - keys[i][1]) / (keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]; T = [0] * n
    for i in range(1, n - 1): T[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    for i in range(n - 1):
        if u <= keys[i + 1][0] or i == n - 2:
            h = keys[i + 1][0] - keys[i][0]; t = min(1, max(0, (u - keys[i][0]) / h))
            return (2 * t**3 - 3 * t**2 + 1) * keys[i][1] + (t**3 - 2 * t**2 + t) * h * T[i] + (-2 * t**3 + 3 * t**2) * keys[i + 1][1] + (t**3 - t**2) * h * T[i + 1]
AZ = H['foot_l'].z; HEEL = V((0, .065, -AZ)); BALL = V((0, H['ball_l'].y - H['foot_l'].y, -AZ))

def gait(name, N, v, S, y0, pit, swing_y, swing_z, swing_p, ax, pelvis, upper, drag, back, sway):
    """N khung/chu ky; v m/s; S ti le cham dat; y0 vi tri co chan luc tiep dat; pit(p) goc ban chan luc cham dat (+ = nhac got)"""
    T = N / 30
    def contact(p):
        g = y0 + v * T * p; f = pit(p / S); R_ = rot(X, f); piv = HEEL if f < 0 else BALL; a = V((0, g, AZ)) + piv - R_ @ piv; return a.y, a.z, f
    e = 1e-3; c0, c1 = contact(0), contact(S); d0 = [(contact(e)[i] - c0[i]) / e * (1 - S) for i in range(3)]; d1 = [(c1[i] - contact(S - e)[i]) / e * (1 - S) for i in range(3)]
    def foot(p):
        p %= 1
        if p <= S: y, z, f = contact(p); return y, z, f, 0 if f > 0 else f, True
        u = (p - S) / (1 - S); y, z, f = [hermite([(0, c1[i])] + kk + [(1, c0[i])], u, d1[i] * (1 if i != 2 else .4), d0[i] * (1 if i != 2 else .3)) for i, kk in enumerate((swing_y, swing_z, swing_p))]
        toe = f * (min(1, u / .5)) if f > 0 else f; return y, z, f, toe, False
    drop = [0.0] * N; L = (H['calf_l'] - H['thigh_l']).length + (H['foot_l'] - H['calf_l']).length
    for it in range(12):
        poses = []
        for i in range(N):
            t = i / N; P = Pose(); pv = pelvis(t); off = V(pv['off']) + V((0, 0, -drop[i])); P.trunk(*pv['rot'], off)
            for sf, sg, po in (('_l', 1, 0), ('_r', -1, .5)):
                y, z, f, toe, ct = foot(t + po); P.leg(sf, V((ax * sg, y, z)), f, sg * pv.get('toe', -6), toe, V((.10 * sg, -1, 0))); P.info['ct' + sf] = (ct, f)
            poses.append(P)
        ov = [max(P.info['over_l'], P.info['over_r']) for P in poses]
        if max(ov) < 5e-4: break
        nd = [max(ov[(i + k) % N] for k in (-1, 0, 1)) * 1.15 for i in range(N)]; drop = [drop[i] + nd[i] for i in range(N)]
        drop = [max(drop[i], (drop[i - 1] + 2 * drop[i] + drop[(i + 1) % N]) / 4) for i in range(N)]
    for i, P in enumerate(poses): upper(P, i / N)
    cloth(poses, True, drag, back, sway)
    # truot chan: toc do diem cham dat so voi -v
    sl = []
    for i in range(N):
        for sf, po in (('_l', 0), ('_r', .5)):
            a, b_ = poses[i], poses[(i + 1) % N]
            if a.info['ct' + sf][0] and b_.info['ct' + sf][0] and (i / N + po) % 1 < S:
                piv = HEEL if a.info['ct' + sf][1] < 0 and b_.info['ct' + sf][1] < 0 else BALL
                q = [P_.P['foot' + sf] + P_.D['foot' + sf] @ piv for P_ in (a, b_)]; sl.append((((q[1] - q[0]).y - v / 30) * 100, q[0].z * 100))
    print('GAIT', name, 'chu ky %.3fs buoc %.2fm, ha hong them max %.3f, truot moi khung (cm) max %.2f tb %.2f, z cham (cm) %.2f..%.2f' % (T, v * T / 2, max(drop), max(abs(s) for s, _ in sl), sum(abs(s) for s, _ in sl) / len(sl), min(z for _, z in sl), max(z for _, z in sl)))
    write(name, poses, True); return poses

E3 = lambda x=0, y=0, z=0: rot(Z, z) @ rot(Y, y) @ rot(X, x)        # x: +ngua? xem chu y -> rot X duong: phan duoi truoc ha xuong / nguoi cui ve truoc = +X
# ---------- IDLE ----------
SW_TIP, SW_END = 1.274, -.286                                       # kiem dai 156 cm, goc = diem nam tay phai
def body(k, brt=0.0, sway=0.0):                                    # dung chung cho Idle va Slash de khung 0 / cuoi trung nhau
    P = Pose(); e = k['cyaw']; pt = k['pitch']; cr = k['croll']
    P.trunk(E3(pt, k['hroll'], k['pyaw']), E3(pt * .3 - .8, cr * .4, e * .3), E3(pt * .3 - .8 - .5 * brt, cr * .4, e * .35), E3(pt * .2 - .8 - brt, 0, e * .35),
            E3(1.5 + .4 * brt, 0, -e * .3), E3(k['hp'] - .3 * brt, .6 * sway, k['hy'] + 1.2 * sway), (k['ox'] + .003 * sway, k['oy'], k['oz'] + .0025 * brt))
    P.leg('_l', V((.115, -.045, AZ)), 0, -4, 0, V((.15, -1, 0)))
    h = k['heel']; Yw = rot(Z, k['ryaw']); a = V((-.135, .085, AZ)) + Yw @ BALL - Yw @ rot(X, h) @ BALL; P.leg('_r', a, h, k['ryaw'], 0, V((-.35, -1, 0))); return P
IDK = dict(pyaw=-4, cyaw=4, pitch=0, croll=-.8, hroll=1.0, hp=2, hy=0, ox=-.010, oy=.012, oz=-.020, heel=0, ryaw=-14,
           gx=-.520, gy=-.195, gz=1.286, tx=.02, ty=-.225, tz=-.974, px=-.73, py=.49, pz=.49, cl=-1, cz=0, lx=.325, ly=-.055, lz=1.07)
def arms(P, k, brt=0.0, sway=0.0):
    P.armr(V((k['gx'] + .002 * sway, k['gy'], k['gz'] + .004 * brt)), V((k['tx'], k['ty'], k['tz'])), V((k['px'], k['py'], k['pz'])), E3(0, k['cl'] - .7 * brt, k['cz']))
    P.arml(V((k['lx'], k['ly'], k['lz'] + .005 * brt)), V((.35, 1, 0)), E3(0, -2 + .7 * brt, 0), 10, -20, 6); return P
def idle_pose(b=0.0, s=0.0): return arms(body(IDK, b, s), IDK, b, s)

def scan(title, P, g, t, cl=0, cz=0, n=5):                         # tim huong khuyu it xoan co tay nhat
    r = []
    for ph in range(0, 360, 15):
        d = (g - V((-.16, .02, 1.56))).normalized(); a = d.orthogonal().normalized(); p = a * math.cos(rad(ph)) + d.cross(a) * math.sin(rad(ph))
        P.armr(g, t, p, E3(0, cl, cz)); r.append((abs(P.info['tw']) / 50 + max(0, P.info['sw'] - 25) / 20 + max(0, p.z) * .3 + max(0, p.x) * .8 + max(0, -p.y) * 2.5 + max(0, 30 - P.info['goc']) / 12 + P.info['overr'] * 80, [round(x, 2) for x in p], round(P.info['tw']), round(P.info['sw']), round(P.info['goc']), round(P.info['overr'], 3), [round(x, 2) for x in P.P['lowerarm_r']]))
    r.sort(); print('SCAN', title); [print('   ', [round(x[0], 2)] + list(x[1:])) for x in r[:n]]
if 'scan' in sys.argv:
    exec(open(sys.argv[-1], encoding='utf8').read()); sys.exit(0)
# ---------- IDLE v3: tay dat tren duoi kiem, mui cham san ----------
TIP = V((-.645, -.215, .004)); TD_ = V((.045, -.075, -1)).normalized(); SWX = V((-1, .10, 0))       # mui, huong mui, huong canh chan tay
ID3 = dict(IDK, pyaw=5, cyaw=-2, pitch=0, croll=2.6, hroll=-3.2, hp=11, hy=9, ox=.024, oy=.004, oz=-.022, heel=9, ryaw=-20, lx=.315, ly=-.085, lz=1.065)
POM = {'index': (22, 74, 118), 'middle': (26, 80, 124), 'ring': (30, 84, 128), 'pinky': (34, 88, 132)}   # ngon vong qua nut duoi kiem
def sword_idle():
    z = TD_; x = (SWX - z * SWX.dot(z)).normalized(); x = x if x.dot(SW0.col[0]) > -2 else -x; Ds = Matrix((x, z.cross(x), z)).transposed() @ SW0.transposed(); return TIP - z * SW_TIP, Ds
def hand_idle(sp, Ds):
    end = sp + (Ds @ SW0.col[2]) * SW_END; f = V((-.93, -.30, -.20)).normalized(); p = V((0, 0, -1)); Dh = align(FWD, PALM, f, p)
    c = sum(KN, V()) / 4 - FWD * .030 + PALM * .021; return end - Dh @ (c - H['hand_r']), Dh
POLE3 = V((-.1, .9, -.38)); CL3 = E3(0, 5, -3)
def idle3(b=0.0, s=0.0):
    P = body(ID3, b, s); P.arml(V((ID3['lx'], ID3['ly'], ID3['lz'] + .005 * b)), V((.35, 1, 0)), E3(0, -2 + .7 * b, 0), 12, -20, 6)
    sp, Ds = sword_idle(); hp, Dh = hand_idle(sp, Ds); P.armh(hp, Dh, sp, Ds, POLE3, CL3, 1.0, POM); return P
N = 90; ps = [idle3(math.sin(2 * pi * i / N), math.sin(2 * pi * i / N - .8)) for i in range(N)]
cloth(ps, True, {'cape': (1, 1, 1, 0)}, {}, .5); write('AS_Idle', ps, True)

# ---------- WALK 1,8 m/s ----------
def w_pel(t):
    c, s = math.cos(2 * pi * t), math.sin(2 * pi * t); c2 = math.cos(4 * pi * (t - .27))
    yaw = -9 * c; roll = 3.0 * math.sin(2 * pi * t)                 # t=0: chan trai tiep dat phia truoc -> hong trai ra truoc
    return dict(off=(.018 * s, 0, -.030 + .014 * c2), rot=(E3(4, -roll, yaw), E3(0, roll * .5, -yaw * .5), E3(0, roll * .5, -yaw * .6), E3(0, 0, -yaw * .75), E3(0, 0, yaw * .2), E3(2, 0, 0)), toe=-7)
def w_up(P, t):
    c = math.cos(2 * pi * (t - .02)); c2 = math.cos(4 * pi * t)
    P.arml(V((.325 - .03 * c, .045 + .19 * c, 1.085 + .02 * abs(c))), V((.3, 1, .1)), E3(0, -2, 3 * c), 12, -25, 6)
    P.armr(V((-.54, -.10 - .075 * c, 1.10 + .008 * c2)), V((-.22 - .02 * c, .69 - .05 * c, -.67 - .03 * c)), V((-.84, .28, .42)), E3(0, 1, 3 * c))
def w_pit(q): return hermite([(0, -16), (.16, 0), (.5, 0), (.68, 8), (1, 50)], q, 60, 160) if .16 < q else -16 * (1 - q / .16)**1.5
gait('AS_Walk', 24, 1.8, .54, -.345, lambda q: max(w_pit(q), 0) if q > .16 else w_pit(q), [(.45, .03)], [(.25, .25), (.6, .175)], [(.25, 50), (.6, 8), (.85, -14)], .105, w_pel, w_up,
     {'skirt_b': (5, 7, 6), 'cape': (6, 9, 11, 13), 'skirt_l': (2, 2, 0), 'skirt_r': (2, 2, 0)}, {'skirt_l': (5, 9, 12), 'skirt_r': (5, 9, 12)}, 2.2)

# ---------- RUN 4,2 m/s ----------
RS = .27
def r_pel(t):
    c, s = math.cos(2 * pi * (t - .04)), math.sin(2 * pi * t); up = -math.cos(4 * pi * (t - RS / 2)); yaw = -11 * c; roll = 3 * s
    return dict(off=(.012 * s, -.02, -.055 + .032 * up), rot=(E3(12, -roll, yaw), E3(2, roll * .5, -yaw * .5), E3(1, roll * .5, -yaw * .7), E3(0, 0, -yaw * .9), E3(-5, 0, yaw * .3), E3(3, 0, 0)), toe=-9)
def r_up(P, t):
    c = math.cos(2 * pi * (t - .05)); c2 = math.cos(4 * pi * (t - .1)); o = P.off; q = o.z + .05
    P.arml(V((.285 - .05 * (c < 0) * -c, -.16 + .23 * c, 1.20 - .085 * c + q)), V((.45, 1, -.25)), E3(0, -2, 5 * c), 26, -35, 8)
    P.armr(V((-.57, -.20 - .10 * c, 1.13 + .015 * c + q)), V((-.30 - .03 * c, .82 - .04 * c, -.48 - .07 * c)), V((-.84, .32, .40)), E3(0, 1, 5 * c))
def r_pit(q): return hermite([(0, -6), (.18, 0), (.42, 2), (1, 48)], q, 30, 110)
gait('AS_Run', 20, 4.2, RS, -.30, r_pit, [(.22, .42), (.52, .06), (.80, -.36)], [(.22, .46), (.52, .47), (.80, .29)], [(.22, 80), (.52, 48), (.80, -4)], .085, r_pel, r_up,
     {'skirt_b': (20, 32, 34), 'cape': (24, 34, 42, 46), 'skirt_l': (5, 6, 5), 'skirt_r': (5, 6, 5), 'skirt_fl': (-4, -14, -26), 'skirt_fr': (-4, -14, -26)}, {'skirt_l': (14, 24, 32), 'skirt_r': (14, 24, 32)}, 5)

# ---------- SLASH ----------  32 khung: 0 nghi, 5-9 dua kiem ra ngoai len cao, 12 lay da, 14 bo xuong, 16-18 qua diem nhanh, 21 theo da, 24-28 thu ve, 32 nghi
KEY = [0, 5, 7, 9, 12, 14, 16, 18, 21, 24, 28, 32]
TR = dict(pyaw=[0, -11, -19, -24, 2, 16, 23, 27, 20, 6, 0], cyaw=[0, -4, -17, -26, -14, 8, 26, 34, 26, 10, 0], pitch=[0, -1, -2, -3, 5, 11, 13, 13, 9, 3, 0], croll=[0, -3, -6, -7, -1, 4, 6, 7, 4, 1, 0], hroll=[0] + [1] * 9 + [0], hp=[0, 2, 3, 3, 4, 4, 4, 5, 4, 3, 0],
    hy=[0, -3, -4, -4, -2, 2, 6, 8, 5, 2, 0], ox=[0, -.018, -.027, -.032, -.01, .01, .02, .028, .015, 0, 0], oy=[0, .025, .042, .048, -.02, -.055, -.068, -.068, -.045, -.01, 0], oz=[0, -.027, -.040, -.048, -.062, -.08, -.09, -.092, -.07, -.035, 0], heel=[0, 0, 0, 0, 12, 25, 31, 32, 24, 7, 0], ryaw=[0, -9, -3, 2, 10, 14, 14, 14, 8, -8, 0],
    gx=[0, -.56, -.54, -.42, -.32, -.12, .12, .26, .0, -.42, 0], gy=[0, -.14, -.12, -.05, -.42, -.60, -.58, -.46, -.56, -.34, 0], gz=[0, 1.36, 1.56, 1.73, 1.66, 1.38, 1.14, 1.03, 1.10, 1.24, 0],
    tx=[0, -.62, -.52, -.12, .0, .16, .72, .92, .66, .22, 0], ty=[0, .52, .32, .62, .10, -.64, -.68, -.32, -.70, -.52, 0], tz=[0, -.52, .78, .78, .99, .75, .12, -.22, -.30, -.82, 0],
    px=[0, -.35, -.20, -.52, -.35, -.55, -.10, -.10, -.25, -.55, 0], py=[0, -.30, -.30, .02, -.15, .20, .60, .74, .74, .70, 0], pz=[0, .87, -.93, -.85, -.92, -.80, -.80, -.67, -.60, -.35, 0], cl=[0, 4, 10, 14, 10, 2, -2, -3, -2, -1, 0], cz=[0, 3, 5, 6, -4, -12, -16, -16, -12, -4, 0],
    lx=[0, .33, .34, .35, .38, .40, .40, .39, .37, .335, 0], ly=[0, -.16, -.26, -.32, -.14, .08, .20, .22, .14, .0, 0], lz=[0, 1.10, 1.18, 1.24, 1.18, 1.12, 1.10, 1.10, 1.09, 1.075, 0])
MID = dict(gx=-.55, gy=-.14, gz=1.46, tx=-.76, ty=.42, tz=.22, px=-.10, py=-.85, pz=-.05)          # khung 7: khuyu xoay qua phia truoc, tranh lat co tay
for n, a in TR.items(): a.insert(2, MID.get(n, (a[1] + a[2]) / 2))
for n, a in TR.items(): a[0] = a[-1] = IDK[n]
PRE, NO, POST = 4, KEY[-1], 4; NS = PRE + NO + POST + 1                # 4 khung dau / cuoi: tay truot giua duoi kiem va can
def slk(i): return {n: pchip(list(zip(KEY, a)), i) for n, a in TR.items()}
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x)))
def sl(i):
    k = slk(max(0, min(NO, i - PRE))); w = max(1 - ss(i / 7), 1 - ss((NS - 1 - i) / 8))            # w = 1: dang nghi v3
    if w <= 0: return arms(body(k), k)
    A = arms(body(k), k); A.fk(['Sword_R']); q = idle3(); kb = {n: k[n] * (1 - w) + ID3[n] * w for n in k}; P = body(kb); P.arml(V((kb['lx'], kb['ly'], kb['lz'])), V((.35, 1, 0)), E3(0, -2, 0), 10 + 2 * w, -20, 6)
    mixr = lambda a, b, t: a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix()
    sp = A.P['Sword_R'].lerp(q.P['Sword_R'], w); Ds = mixr(A.D['Sword_R'], q.D['Sword_R'], w)
    rel = lambda Q: (Q.D['Sword_R'].transposed() @ Q.D['hand_r'], Q.D['Sword_R'].transposed() @ (Q.P['hand_r'] - Q.P['Sword_R']))
    (ra, pa), (rb, pb) = rel(A), rel(q); u = ss((w - .15) / .85); Dh = Ds @ mixr(ra, rb, u); hp = sp + Ds @ pa.lerp(pb, u); ax_ = Ds @ SW0.col[2]; out_ = hp - sp; out_ -= ax_ * out_.dot(ax_); hp += (out_.normalized() * .03 + ax_ * .03) * math.sin(pi * u)   # vong ra ngoai nut duoi kiem
    el = lambda Q: Q.P['lowerarm_r'] - Q.P['upperarm_r']; pole = el(A).lerp(el(q), w)
    gr = {n: tuple(GRIP[n][m] * (1 - u) + POM[n][m] * u for m in range(3)) for n in GRIP}; g = 1 - .55 * math.sin(pi * u)
    P.armh(hp, Dh, sp, Ds, pole, mixr(E3(0, k['cl'], k['cz']), CL3, w), g, gr); return P
ps = [sl(i) for i in range(NS)]; cloth(ps, False, {'cape': (1, 1, 1, 0)}, {}, 0)
for i, P in enumerate(ps): P.sw = (P.P['Sword_R'] + P.D['Sword_R'] @ SW0 @ V((0, 0, SW_TIP)), P.P['Sword_R'])
sp = [((ps[i + 1].sw[0] - ps[i].sw[0]).length * 30) for i in range(NS - 1)]; print('SLASH toc do mui kiem m/s', [round(x, 1) for x in sp], 'mui thap nhat z', round(min(P.sw[0].z for P in ps), 3))
sc['slash_nhanh_nhat'] = max(range(PRE + 12, PRE + 21), key=lambda i: sp[i]) + 1; print('SLASH nhanh nhat khung', sc['slash_nhanh_nhat']); print('SLASH xoan', [round(P.info['tw']) for P in ps]); print('SLASH goc luoi/cang tay', [round(P.info['goc']) for P in ps]); print('SLASH nghieng', [round(P.info['sw']) for P in ps])
write('AS_Slash', ps, False)
sc.frame_start = 0; sc.frame_end = 90; arm.animation_data.action = bpy.data.actions['AS_Idle']; sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
