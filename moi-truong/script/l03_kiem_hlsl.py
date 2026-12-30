# -*- coding: utf-8 -*-
"""L03: chạy m_lang, m_lang_pho với lớp VatLieu giả (không cần Unreal), đếm texture, đối chiếu tham số MI, rồi biên dịch HLSL bằng dxc.
python l03_kiem_hlsl.py <đường dẫn dxc.exe>"""
import os, sys, re, types, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
class U:
    def __getattr__(s, n): return n
KIEU = {'RGB': 'float3', 'RGBA': 'float4', '': 'float3', **{k: 'float' for k in 'RGBA'}}
class V:
    ds = []
    def __init__(s, ten): s.ten, s.tex, s.ts, s.code, s.ra_ = ten, {}, {}, [], {}; s.m = None; V.ds.append(s)
    def E(s, l, **k): return ('E', l)
    def so(s, t, x): assert t not in s.ts, t; s.ts[t] = x; return ('so', t)
    def mau(s, t, x): s.ts[t] = x; return ('mau', t)
    def uv(s, k=0): return ('uv', k)
    def nhan(s, a, b): return ('nhan',)
    def bo(s, tien, tex, uv=None, chung=False): s.tex.update({tien+k: tex+'_'+k for k in ('BC', 'N', 'ORM')}); assert chung; return {k: ('tex', tien+k) for k in ('BC', 'N', 'ORM')}
    def nhieu(s, wp, t, c, b): s.ts[t] = 1/c; return ('nhieu', t)
    def ma(s, code, kieu, **vao):
        a = []
        for n, x in vao.items(): a.append((n, 'float' if x[0] in ('so', 'nhieu') else 'float3' if x[0] in ('E', 'mau') else {'F1': 'float', 'F3': 'float3'}[x[2]] if x[0] == 'ma' else KIEU[x[1]]))
        s.code.append((code, kieu, a)); return ('ma', len(s.code), kieu)
    def ra(s, x, p): s.ra_[p] = x
    def xong(s, v, d): s.dung = d
g = dict(unreal=U(), khoi=V, mau_dinh=lambda v: ('E', 'VC'), P=U(), BM=U(), dat=lambda *a, **k: None, F1='F1', F3='F3', VER='')
exec(compile(open(H+'/l03_vat_lieu_ue.py', encoding='utf-8').read(), 'l03', 'exec'), g); g['m_lang'](); g['m_lang_pho'](); src = 'struct FP { float4 SvPosition; }; struct FV { uint StateFrameIndexMod8; }; static FP Parameters; cbuffer B { FV View; float x[64]; };\n'; goi = 'float4 main(float4 p : SV_Position, float4 i[8] : TEXCOORD) : SV_Target { Parameters.SvPosition = p; float4 o = 0;\n'; n = 0
for v in V.ds:
    print(v.ten, 'texture', len(v.tex), 'nut ma', len(v.code), 'cong ra', sorted(v.ra_), 'co', v.dung); assert len(v.tex) <= 16
    for code, k, a in v.code:
        n += 1; T = {'F1': 'float', 'F3': 'float3'}[k]; src += '%s C%d(%s)\n{\n%s\n}\n' % (T, n, ', '.join('%s %s' % (t, q) for q, t in a), re.sub(r'\bss\(', 'smoothstep(', code)); d = ', '.join('i[%d].%s' % (j % 8, {'float': 'x', 'float3': 'xyz', 'float4': 'xyzw'}[t]) for j, (q, t) in enumerate(a)); goi += '  o.%s += C%d(%s);\n' % ('x' if k == 'F1' else 'xyz', n, d)
        thua = [q for q, t in a if not re.search(r'\b%s\b' % q, code)]; 
        if thua: print('   dau vao khong dung toi:', thua)
goc = {v.ten: v for v in V.ds}
for ten, (m, tx, so, tc) in g['mi_lang']().items():
    v = goc[m]; la = [q for q in list(tx)+list(so) if q not in v.tex and q not in v.ts]; assert not la, (ten, la); assert set(tx) == set(v.tex), ten
    for t in tx.values(): assert any(os.path.exists('%s/../textures/%s/%s.png' % (H, q, t)) for q in ('Village', 'Island')), t
print('MI', len(g['mi_lang']()), 'slot', len(g['SLOT_LANG']), 'tham so khop vat lieu goc, du tep texture')
f = os.path.join(tempfile.mkdtemp(), 'lang.hlsl'); open(f, 'w').write(src+goi+'return o; }\n')
if len(sys.argv) > 1: r = subprocess.run([sys.argv[1], '-T', 'ps_6_0', '-E', 'main', '-Fo', f+'.bin', f], capture_output=True, text=True); print('DXC', 'DAT' if r.returncode == 0 else 'LOI', r.stdout[-1500:], r.stderr[-2500:]); sys.exit(r.returncode)
