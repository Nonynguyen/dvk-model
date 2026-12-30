# -*- coding: utf-8 -*-
"""L08: atlas M_LangDo cho gốm, vải, giấy, bánh, da, mây, thiếc... Vẽ hoàn toàn bằng công thức, không dùng ảnh tải về.
python l08_tex.py   ghi models/moi-truong/textures/Village/T_LangDo_BC|_N|_ORM.png (2048, normal DirectX, ORM = AO, Roughness, Metallic)
O: bảng ô (cột, hàng, cỡ) theo đơn vị 256 px, gốc trên trái; l08_lib đọc để đặt UV."""
import os, sys
import numpy as np
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
O = dict(gom_nau=(0, 0, 2), gom_xanh=(2, 0, 2), vai_tho=(4, 0, 2), vai_do=(6, 0, 2), vai_xanh=(0, 2, 2), bao_bo=(2, 2, 2), giay=(4, 2, 2), may_dan=(6, 2, 2), da=(0, 4, 2), luoi=(2, 4, 2), son_do=(4, 4, 2), son_xanh=(6, 4, 2),
         giay_chay=(0, 6, 1), banh=(1, 6, 1), sap=(2, 6, 1), day=(3, 6, 1), thiec=(4, 6, 1), dong=(5, 6, 1), chai=(6, 6, 1), tao=(7, 6, 1), thao_duoc=(0, 7, 1), ca=(1, 7, 1), bia_sach=(2, 7, 1), ban_do=(3, 7, 1), hat=(4, 7, 1), sung=(5, 7, 1), xam=(6, 7, 1), rau=(7, 7, 1))
def main():
    from scipy.ndimage import gaussian_filter as G
    from PIL import Image
    S = 2048; BC = np.zeros((S, S, 3)); HH = np.zeros((S, S)); RO = np.zeros((S, S)); ME = np.zeros((S, S)); NN = np.zeros((S, S, 3))
    rg = np.random.default_rng(88)
    def on(n, s):
        a = G(rg.standard_normal((n, n)), s*n/512, mode='wrap'); a -= a.mean(); return a/a.std()
    def fb(n, s=40): return (on(n, s)+.6*on(n, s/2.5)+.35*on(n, s/7)+.2*on(n, s/20))/1.35
    ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
    mau = lambda *c: np.array(c, float)/255
    def tron(a, b, t): return a+(b-a)*np.clip(t, 0, 1)[..., None]
    def vai(n, c0, c1, soi, tho, vet=None):
        y, x = np.mgrid[0:n, 0:n]/n; k = np.pi*soi; lx, ly = x+.0016*on(n, 9), y+.0016*on(n, 9); a, b = np.sin(k*lx), np.sin(k*ly); kieu = (np.floor(lx*soi)+np.floor(ly*soi)) % 2
        h = np.where(kieu > .5, abs(a), abs(b))*.7+.12*on(n, 1.2); f = fb(n, 45); c = tron(np.broadcast_to(c0, (n, n, 3)), c1, .5+.33*f)*(.8+.26*h[..., None]); v = ss(.7, 1.6, fb(n, 60)); c = c*(1-.4*v[..., None])
        return c, h*tho+.25*f, .92-.03*h, 0*h
    def gom(n, c0, c1, men=0):
        y, x = np.mgrid[0:n, 0:n]/n; v = np.sin(y*150+on(n, 60)*1.2)*.5+np.sin(y*390)*.2; f = fb(n, 35); c = tron(np.broadcast_to(c0, (n, n, 3)), c1, .5+.3*f+.1*v); d = ss(1.9, 2.5, on(n, 1.5)); c = c*(1-.22*d[..., None]); ro = .82-.02*v
        if men: m = ss(-.1, .15, .33-y+.10*on(n, 30)+.05*np.sin(x*31)); c = tron(c, mau(92, 104, 98)*(.85+.12*f[..., None]), m*men); ro = ro-.42*m*men
        return c, v*.5+.3*f-.4*d, ro, 0*f
    def kim(n, c0, c1, ro, me):
        f = fb(n, 30); p = ss(.5, 1.5, on(n, 6)+.5*f); m = ss(.7, 1.7, on(n, 1.5)); c = tron(tron(np.broadcast_to(c0, (n, n, 3)), c0*.62, .4+.3*f), c1, p*.75); return c*(1-.2*m[..., None]), .4*f-.7*p-.3*m, ro+.3*p+.05*f, me*(1-.75*p)
    def giay(n, chay=0):
        y, x = np.mgrid[0:n, 0:n]/n; f = fb(n, 50); c = tron(np.broadcast_to(mau(186, 168, 132), (n, n, 3)), mau(128, 104, 72), .3+.3*f); h = .3*on(n, 25)+.15*on(n, 1)
        dong = 22; u = (y*dong) % 1; ln = np.floor(y*dong).astype(int); r = rg.random((dong+1, 60)); tu = r[ln, np.minimum((x*46).astype(int), 59)] > .24; nhap = np.sin(x*n*.55+ln*7)*.13+np.sin(x*n*.21+ln*3)*.12
        net = (abs(u-.5-nhap) < .13) & tu & (x > .1) & (x < .9) & (y > .08) & (y < .92) & (rg.random(dong+1)[ln] > .12); m = G(net.astype(float), .8)*.62*ss(-1.6, .2, fb(n, 40)); c = tron(c, mau(52, 40, 30), m)      # nét nguệch ngoạc, không thành chữ
        if chay: b = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y))+.05*fb(n, 30); k = 1-ss(.10, .24, b); c = tron(c, mau(74, 44, 22), ss(0, .5, k)); c = tron(c, mau(20, 18, 17), ss(.35, .8, k)); h = h-k
        return c, h, .93+0*f, 0*f
    def may(n):
        y, x = np.mgrid[0:n, 0:n]/n; q = 20; hg = np.floor(y*q); ph = (hg % 2)*np.pi; w = np.sin(x*2*np.pi*8+ph); v = np.sin((y*q % 1)*np.pi); h = v*(.55+.45*w); f = fb(n, 30); c = tron(np.broadcast_to(mau(74, 56, 36), (n, n, 3)), mau(142, 114, 76), .12+.7*h+.13*f)*(.88+.10*on(n, 1.5)[..., None]*(.5)); return c, h*2.2, .86+0*h, 0*h
    def luoi(n):
        y, x = np.mgrid[0:n, 0:n]/n; a, b = (x+y)*22+.12*on(n, 14), (x-y)*22+.12*on(n, 14); d = np.minimum(abs((a % 1)-.5), abs((b % 1)-.5)); k = 1-ss(.10, .2, d); nut = 1-ss(.12, .3, np.hypot((a % 1)-.5, (b % 1)-.5)); h = np.maximum(k, nut*1.3); c = tron(np.broadcast_to(mau(38, 35, 28), (n, n, 3)), mau(136, 124, 96), h*(.8+.12*fb(n, 30))); return c, h*2, .93+0*h, 0*h
    def son(n, c0):
        y, x = np.mgrid[0:n, 0:n]/n; q = 6; k = abs((x*q % 1)-.5); khe = ss(.47, .5, k); g = on(n, 3)*0; r = rg.standard_normal((n, n)); g = G(r, (26, 1.1), mode='wrap'); g /= g.std(); f = fb(n, 30); go = tron(np.broadcast_to(mau(98, 80, 60), (n, n, 3)), mau(58, 47, 37), .5+.3*g); bong = ss(-.05, .25, f+.35*g-.15); c = tron(go, c0*(.86+.09*f[..., None]), bong*.9)
        return c*(1-.7*khe[..., None]), .5*bong+.2*g-2*khe, .84-.12*bong, 0*f
    def dom(n, c0, c1, s1, h1, ro=.8, s0=30):
        f, d = fb(n, s0), on(n, s1); return tron(np.broadcast_to(c0, (n, n, 3)), c1, .5+.25*f+.2*d), .4*f+h1*d, ro+.03*d, 0*f
    def hat(n):
        from scipy.spatial import cKDTree
        p = rg.random((900, 2)); y, x = np.mgrid[0:n, 0:n]/n; d, i = cKDTree(p, boxsize=1).query(np.stack([x.ravel(), y.ravel()], 1) % 1, k=2); h = np.clip((d[:, 1]-d[:, 0])*40, 0, 1).reshape(n, n)**.6; c = tron(np.broadcast_to(mau(60, 44, 26), (n, n, 3)), mau(164, 132, 82), h*(.55+.45*rg.random(900)[i[:, 0]].reshape(n, n))); return c, 1.6*h, .85+0*h, 0*h
    def day(n):
        y, x = np.mgrid[0:n, 0:n]/n; h = abs(np.sin((x*3+y*24)*np.pi)); c = tron(np.broadcast_to(mau(66, 52, 34), (n, n, 3)), mau(146, 122, 84), h*.8+.1*on(n, 1)); return c, 1.8*h+.2*on(n, .8), .94+0*h, 0*h
    def ca(n):
        y, x = np.mgrid[0:n, 0:n]/n; q = 18; r = np.floor(y*q); u, v = (x*q+.5*(r % 2)) % 1-.5, (y*q) % 1; h = 1-np.clip(np.hypot(u, v)*1.1, 0, 1); f = fb(n, 40); c = tron(np.broadcast_to(mau(70, 72, 68), (n, n, 3)), mau(158, 152, 136), .25+.6*h+.15*f); return tron(c, mau(104, 84, 58), ss(0, 1.4, f)*.7), h, .6+0*h, 0*h
    def ban_do(n):
        c, h, r, m = giay(n); y, x = np.mgrid[0:n, 0:n]/n; f = fb(n, 90)+1.6-5.5*np.hypot(x-.5, y-.5); bo = 1-ss(.03, .09, abs(f)); song = (abs(np.sin((y+.012*np.sin(x*40))*95)) > .97) & (f < -.35); b = tron(np.broadcast_to(mau(176, 158, 122), (n, n, 3)), mau(120, 96, 64), .35+.25*fb(n, 40)); b = tron(b, mau(130, 116, 78), (f > 0)*.5); b = tron(b, mau(50, 38, 28), np.maximum(bo, song*.5)*.85); v = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y)); return tron(b, mau(50, 38, 28), ((v > .05) & (v < .062))*.8), h, r, m
    def bia(n):
        c, h, r, m = dom(n, mau(74, 44, 32), mau(40, 26, 20), 1.4, .35, .62); y, x = np.mgrid[0:n, 0:n]/n; v = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y)); k = ((v > .09) & (v < .115)).astype(float); return tron(c, mau(110, 84, 48), k*.7), h-1.2*k, r, m
    CG = dict(gom_nau=lambda n: gom(n, mau(138, 90, 62), mau(88, 58, 42)), gom_xanh=lambda n: gom(n, mau(134, 116, 94), mau(96, 82, 66), 1), vai_tho=lambda n: vai(n, mau(150, 138, 114), mau(104, 93, 75), 110, .8), vai_do=lambda n: vai(n, mau(112, 44, 36), mau(70, 34, 28), 120, .7), vai_xanh=lambda n: vai(n, mau(62, 78, 84), mau(40, 50, 54), 120, .7), bao_bo=lambda n: vai(n, mau(138, 114, 78), mau(94, 76, 52), 56, 1.5),
      giay=giay, may_dan=may, da=lambda n: dom(n, mau(96, 64, 42), mau(52, 36, 26), 1.6, .4, .66), luoi=luoi, son_do=lambda n: son(n, mau(108, 36, 28)), son_xanh=lambda n: son(n, mau(48, 66, 72)), giay_chay=lambda n: giay(n, 1), banh=lambda n: dom(n, mau(142, 98, 54), mau(82, 54, 32), 3, .6, .85), sap=lambda n: dom(n, mau(196, 180, 142), mau(150, 132, 98), 12, .3, .42), day=day,
      thiec=lambda n: kim(n, mau(136, 134, 128), mau(70, 66, 58), .42, .95), dong=lambda n: kim(n, mau(104, 80, 48), mau(58, 76, 64), .52, .85), chai=lambda n: dom(n, mau(38, 54, 40), mau(22, 32, 26), 9, .12, .16), tao=lambda n: dom(n, mau(110, 48, 32), mau(66, 46, 26), 5, .5, .6), thao_duoc=lambda n: dom(n, mau(98, 102, 66), mau(62, 58, 38), 1.6, .8, .9), ca=ca, bia_sach=bia, ban_do=ban_do, hat=hat, sung=lambda n: dom(n, mau(140, 122, 92), mau(58, 48, 38), 7, .25, .45), xam=lambda n: dom(n, mau(104, 102, 98), mau(70, 68, 65), 2, .4, .9), rau=lambda n: dom(n, mau(116, 104, 60), mau(80, 58, 34), 2.5, .7, .88))
    assert set(CG) == set(O)
    for t, (cx, cy, k) in O.items():
        n = k*256; c, h, r, m = CG[t](n); x0, y0 = cx*256, cy*256; s = np.s_[y0:y0+n, x0:x0+n]; lum = c.mean(-1, keepdims=True); c = c*.72+lum*.28      # ngả xám chung với thành
        gx, gy = np.gradient(h, axis=1), np.gradient(h, axis=0); q = 1.4; N = np.stack([-gx*q, -gy*q, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)      # DirectX: xanh lá theo chiều hàng đi xuống
        ao = np.clip(1+(h-G(h, 5, mode='wrap'))*.28, .45, 1); BC[s] = c; NN[s] = N*.5+.5; HH[s] = ao; RO[s] = r; ME[s] = m
    D = DVK+'/models/moi-truong/textures/Village/T_LangDo_'; b8 = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
    Image.fromarray(b8(BC)).save(D+'BC.png'); Image.fromarray(b8(NN)).save(D+'N.png'); Image.fromarray(b8(np.stack([HH, RO, ME], -1))).save(D+'ORM.png'); print('atlas', S, len(O), 'ô')
if __name__ == '__main__': main()
