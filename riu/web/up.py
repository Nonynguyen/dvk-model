"""cap nhat trang: up.set(buoc, st=..., text=..., notes=[...], table=[...], imgs=[(tep, chu thich)])"""
import json, os, time
H = os.path.dirname(os.path.abspath(__file__)); J = H + '/status.json'
def load(): return json.load(open(J, encoding='utf-8'))
def save(S):
    S['time'] = time.strftime('%H:%M:%S')
    json.dump(S, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); open(H + '/status.js', 'w', encoding='utf-8').write('window.STATUS=' + json.dumps(S, ensure_ascii=False) + ';')
def set(i=None, now=None, finished=None, **k):
    S = load()
    if i: S['steps'][i - 1].update({a: ([[m[0], m[1], int(os.path.getmtime(H + '/img/' + m[0]))] for m in b] if a == 'imgs' else b) for a, b in k.items()})
    if now: S['now'] = now
    if finished is not None: S['finished'] = finished
    save(S)
