"""a09_clips.py -- chay chuyen dong phu cho CA THU MUC clip bang mot lenh (python thuong, khong can Blender).
python a09_clips.py <thu muc clip co anim_info.json> <thu muc ra> [--so 3] [--ram 5] [--chi AS_Walk,AS_Run] [--them <thu muc ra cua dot truoc>,<...>] [--rig Knight_Rig.blend]
Doc anim_info.json: toc do, lap, play rate, clip ke, khung_noi (chuoi AS_Combo: vai clip N+1 vao dau bang tu the VA da cua clip N tai khung_noi). Clip lap chay truoc, clip noi chay sau clip ma no noi vao. Ra: <ra>/*.fbx, <ra>/pkl/clip_*.pkl (dung lai cho dot sau), <ra>/xu_ly.json.
Vat ly tinh o DUNG nhip phat trong game: play_rate_dung r -> buoc thoi gian (1/30)/r, gio = toc do clip x r."""
import sys, os, re, json, time, ctypes, subprocess
BL = os.environ.get('BLENDER', (__import__('os').environ.get('DVK_BLENDER') or 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')); HERE = os.path.dirname(os.path.abspath(__file__))
def free_gb():
    class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('p', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in 'abcdefg']
    m = M(); m.l = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.b / 2 ** 30
def main():
    av = sys.argv[1:]; opt = lambda k, d=None: av[av.index(k) + 1] if k in av else d; src, out = (os.path.abspath(x) for x in av[:2]); info = json.load(open(src + '/anim_info.json', encoding='utf8'))['clip']; chi = opt('--chi'); pk = out + '/pkl'; os.makedirs(pk, exist_ok=True); them = opt('--them'); tat = dict(x.split('=') for x in (opt('--tat') or '').split(',') if x)      # --tat AS_Combo4=9: so khung tat dan phan lech vai o cho noi (mac dinh 12)
    todo = {}
    for n, c in info.items():
        if chi and n not in chi.split(','): continue
        f = f"{src}/{c.get('file', n + '.fbx')}"
        if not os.path.exists(f): raise SystemExit('THIEU ' + f)
        r = float(c.get('play_rate_dung') or 1); v = c['toc_do_cm_s']; cs = c.get('toc_do_capsule_cm_s'); e = c.get('toc_do_theo_khung_cm_s') or (cs if isinstance(cs, list) else None); sp = json.dumps(e) if e else None
        if not e: sp = str(v) if isinstance(v, (int, float)) else cs.replace('^', '**')
        kh = lambda k: (lambda m: (m[1], int(m[2])) if m else None)(re.search(r'(AS_\w+) khung (\d+)', str(c.get(k, '')))); bk = kh('bat_dau_va_ket_thuc'); todo[n] = dict(f=f, r=r, sp=sp, lap=bool(c['lap']), dau=kh('bat_dau_tu') or bk, cuoi=kh('noi_vao') or bk)
    for n, c in todo.items():                                            # chuoi don: AS_Combo(N+1) khong ghi bat_dau_tu thi lay khung_noi cua AS_ComboN
        m = re.fullmatch(r'(AS_Combo)(\d+)', n); pv = m and int(m[2]) > 1 and f'{m[1]}{int(m[2]) - 1}'
        if pv and pv in info and info[pv].get('khung_noi') is not None:
            k = int(info[pv]['khung_noi'])
            if c['dau'] and c['dau'][0] == pv and c['dau'][1] != k: print('CANH BAO', n, 'bat_dau_tu', c['dau'], 'khac khung_noi', k)
            c['dau'] = (pv, k)
        if c['dau'] and not c['lap'] and (c['dau'][1] >= 4): c['dem'] = 12; q = info.get(c['dau'][0], {}); e = q.get('toc_do_theo_khung_cm_s'); v = q.get('toc_do_cm_s'); c['truoc'] = json.dumps(e) if e else str(v) if isinstance(v, (int, float)) else None
        if not c['lap'] and not (c['dau'] and c['cuoi']): print('CANH BAO', n, 'thieu thong tin noi clip:', c['dau'], c['cuoi'])
    names = set(todo); done, run, res, t0 = set(), {}, {}, time.time(); so, ram = int(opt('--so', 3)), float(opt('--ram', 5))
    def ref(x):                                                          # pkl cua clip ke: dot nay hoac dot truoc
        if x[0] in names: return f'{pk}/clip_{x[0]}.pkl'
        for d in [out] + (them.split(',') if them else []):              # cung thu muc ra truoc, roi toi cac dot truoc
            p = f'{d}/pkl/clip_{x[0]}.pkl'
            if os.path.exists(p): break
        else: raise SystemExit(f'THIEU clip ke {x[0]}: chay no truoc hoac them --them')
        return p
    while todo or run:
        for n in sorted(todo, key=lambda n: (not todo[n]['lap'], n)):
            c = todo[n]; need = {x[0] for x in (c['dau'], c['cuoi']) if x} & names if not c['lap'] else set()
            if need & {k for k, x in res.items() if not x['ok']}: res[n] = dict(ok=False, ly_do='clip ke hong'); del todo[n]; break
            if len(run) >= so or not need <= done or free_gb() < ram + 1.5: continue
            cmd = [BL, '-b', '--factory-startup', '--disable-autoexec', opt('--rig', HERE + '/../blender/Knight_Rig.blend'), '--python-exit-code', '1', '-P', HERE + '/a09_secondary.py', '--', c['f'], f'{out}/{n}.fbx', '--loop', str(int(c['lap'])), '--speed', c['sp'], '--rate', str(c['r']), '--pkl', f'{pk}/clip_{n}.pkl']
            if not c['lap']:
                for k, a in (('dau', '--noi_dau'), ('cuoi', '--noi_cuoi')):
                    if c[k]: cmd += [a, f'{ref(c[k])}@{c[k][1]}']
                if c.get('dem'): cmd += ['--dem', str(c['dem'])] + (['--speed_truoc', c['truoc']] if c['truoc'] else []) + (['--tat', tat[n]] if n in tat else [])
            for p in (f'{out}/{n}.fbx', f'{pk}/clip_{n}.pkl'):
                if os.path.exists(p): os.remove(p)
            lg = open(f'{pk}/log_{n}.txt', 'w'); run[n] = (subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=lg, stderr=subprocess.STDOUT), c, time.time()); del todo[n]; print(f'{time.time() - t0:5.0f}s CHAY {n} rate {c["r"]} noi {c["dau"]} {c["cuoi"]} RAM trong {free_gb():.1f} GB', flush=True); time.sleep(3); break
        for n, (p, c, t) in list(run.items()):
            if p.poll() is None: continue
            L = open(f'{pk}/log_{n}.txt', errors='replace').read(); x = [l for l in L.splitlines() if l.startswith('XONG')]; ok = p.returncode == 0 and bool(x) and os.path.exists(f'{out}/{n}.fbx'); res[n] = dict(ok=ok, giay=round(time.time() - t), play_rate=c['r'], noi_dau=c['dau'], noi_cuoi=c['cuoi'], **(json.loads(x[0][5:]) if ok else dict(loi=L[-600:]))); done.add(n) if ok else None; del run[n]; print(f'{time.time() - t0:5.0f}s', 'XONG' if ok else 'HONG', n, res[n].get('toc', res[n].get('loi')), flush=True)
        time.sleep(1)
    json.dump(res, open(out + '/xu_ly.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); bad = [n for n, x in res.items() if not x['ok']]; print('HET_BO', len(res) - len(bad), '/', len(res), 'hong:', bad); sys.exit(bool(bad))
main()
