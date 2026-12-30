"""a09_vay_kiem.py -- nhap lai FBX moi, so voi FBX cu: moi xuong khac skirt_* phai trung; vay trung o 2 khung dau, 2 khung cuoi. -- <cu.fbx> <moi.fbx> <ra.json>"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, json; _a = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
exec(open(DVK+'/models/nhan-vat/script/a09_vay_do.py', encoding='utf8').read().split("if __name__ ==")[0])
J = {}
for a, b in zip(_a[:-1:2], _a[1:-1:2]):
    D0, P0 = load(a); D1, P1 = load(b); g = lambda X, Y: np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(X - Y, axis=(-2, -1)) / math.sqrt(8), 0, 1))); K_ = [i for i in range(len(rig.BN)) if i not in SKB]; e = [0, 1, len(D0) - 2, len(D0) - 1]
    r = dict(khung=[len(D0), len(D1)], xuong_khac_vay_lech_mm=round(float(np.abs(P0[:, K_] - P1[:, K_]).max() * 1000), 4), xuong_khac_vay_lech_do=round(float(g(D0[:, K_], D1[:, K_]).max()), 4), vay_2_khung_dau_cuoi_lech_do=round(float(g(D0[e][:, SKB], D1[e][:, SKB]).max()), 4), vay_2_khung_dau_cuoi_lech_mm=round(float(np.abs(P0[e][:, SKB] - P1[e][:, SKB]).max() * 1000), 4))
    for n, (D, P) in (('truoc', (D0, P0)), ('sau', (D1, P1))):
        m = measure(D, P); x, y, z = spin(D, P); r[n] = dict(da_ho_max=max((q['ho'], q['k']) for q in m), da_ho_tb=round(sum(q['ho'] for q in m) / len(m), 1), cat_giay_max=max((q['cat'], q['k']) for q in m), tong_cat=sum(q['cat'] for q in m), vay_thap_nhat_cm=min(q['san'] for q in m), xoay_max_do_khung=round(float(x.max()), 1), giat_max_cm_khung2=round(float(z.max()), 1), theo_khung=[q['ho'] for q in m])
    J[os.path.basename(b)] = r; print('KIEM', os.path.basename(b), json.dumps({k: ({q: w for q, w in v.items() if q != 'theo_khung'} if isinstance(v, dict) else v) for k, v in r.items()}))
json.dump(J, open(_a[-1], 'w'), indent=1)
