"""Cong dieu khien RIENG cho cua so Painter cua cay giao: 127.0.0.1:60055, cung giao thuc /run.json. Chi nap khi mo bang mo_painter_giao.ps1."""
import base64, json, traceback
from PySide2 import QtCore, QtNetwork
PORT = 60055; KHOA = b'x-giao: 1'; S = []
def chay(body):
    d = json.loads(body.decode('utf-8'))
    if 'js' in d:
        import substance_painter.js as js; return js.evaluate(base64.b64decode(d['js']).decode('utf-8'))
    return eval(compile(base64.b64decode(d['python']).decode('utf-8'), '<giao>', 'eval'), {'__name__': 'giao'})
def tra(c, ma, o):
    b = json.dumps(o, ensure_ascii=False, default=str).encode('utf-8')
    c.write(b'HTTP/1.1 ' + ma + b'\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: ' + str(len(b)).encode() + b'\r\n\r\n' + b); c.disconnectFromHost()
def moi():
    while S and S[0].hasPendingConnections():
        c = S[0].nextPendingConnection(); buf = bytearray(); xong = []
        def doc(c=c, buf=buf, xong=xong):
            buf.extend(bytes(c.readAll())); h, k, b = bytes(buf).partition(b'\r\n\r\n')
            if not k or xong: return
            n = [int(l.split(b':')[1]) for l in h.lower().split(b'\r\n') if l.startswith(b'content-length:')]
            if len(b) < (n[0] if n else 0): return
            xong.append(1)
            if KHOA not in h.lower() or not h.startswith(b'POST /run.json'): return tra(c, b'403 Forbidden', {'error': 'sai khoa'})
            try: r = chay(b)
            except Exception: r = {'error': traceback.format_exc()}
            tra(c, b'200 OK', r)
        c.readyRead.connect(doc); c.disconnected.connect(c.deleteLater); doc()
def start_plugin():
    s = QtNetwork.QTcpServer(); S.append(s); s.newConnection.connect(moi); s.listen(QtNetwork.QHostAddress(QtNetwork.QHostAddress.LocalHost), PORT)
def close_plugin():
    while S: S.pop().close()
