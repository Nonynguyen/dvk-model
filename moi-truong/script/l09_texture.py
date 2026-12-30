# -*- coding: utf-8 -*-
"""L09: atlas động vật T_Fauna_BC/_N/_ORM 2048, tự vẽ bằng numpy, không dùng ảnh ngoài. Chạy: python l09_texture.py
Ô (px, gốc trên trái) nằm trong O, l09_dong_vat.py import lại. Normal kiểu DirectX, ORM = AO, nhám, kim loại."""
import os, sys
import numpy as np
DVK = os.path.abspath(__file__).replace('\\', '/')
while DVK and not os.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
RA = DVK+'/models/moi-truong/textures/Village/'; S = 2048
O = dict(qua_than=(0, 0, 1024, 512), qua_canh=(1024, 0, 512, 512), qua_long=(1536, 0, 512, 512), mong_than=(0, 512, 1024, 512), mong_canh=(1024, 512, 512, 512), mong_long=(1536, 512, 512, 512),
         chuot=(0, 1024, 1024, 512), doi_mang=(1024, 1024, 1024, 512), doi_long=(0, 1536, 1024, 512), le=(1024, 1536, 512, 512))
LE = ['mo_qua', 'chan_qua', 'mo_mong', 'chan_mong', 'duoi_chuot', 'tai_chuot', 'mui', 'mat_den', 'mat_vang', 'tai_doi', 'ngon_doi', 'mong_vuot', 'trang', 'xam', 'den', 'hong']      # lưới 4 x 4, mỗi ô 128
def o_le(n): i = LE.index(n); x, y, _, _ = O['le']; return (x+128*(i % 4), y+128*(i//4), 128, 128)

if __name__ == '__main__':
    from scipy.ndimage import gaussian_filter as mo
    from PIL import Image
    R = np.random.default_rng(909); BC = np.zeros((S, S, 3)); H = np.zeros((S, S)); RO = np.full((S, S), .7); BC[:] = .08
    def nhieu(h, w, sy, sx): n = mo(R.standard_normal((h, w)), (sy, sx), mode='wrap'); return n/n.std()
    def dat(o, c, h, r):
        x, y, w, hh = o; BC[y:y+hh, x:x+w] = c; H[y:y+hh, x:x+w] = h; RO[y:y+hh, x:x+w] = r
    def muot(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
    def vay(h, w, ny, nx):
        """Lông xếp lớp, đầu lông hướng về u nhỏ (đuôi). Trả (độ cao, mép, ngẫu nhiên theo lông, dọc, ngang)."""
        v, u = np.mgrid[0:h, 0:w]; a = u/w*nx; b = v/h*ny; best = np.full((h, w), -1.); E = np.zeros((h, w)); G = np.zeros((h, w)); D = np.zeros((h, w)); N = np.zeros((h, w)); rnd = R.random((nx+6, ny))
        i0 = np.floor(a).astype(int)
        for k in range(-1, 4):      # lông gốc xa hơn về phía đầu thì đè lên
            i = i0+k; lech = (i % 2)*.5; j = np.floor(b-lech); dy = (b-lech-j-.5)*2; l = (i+1.-a)/2.35      # 0 gốc, 1 đầu lông
            trong = (l >= 0) & (l <= 1) & (np.abs(dy) < np.sqrt(np.clip(1-np.clip((l-.45)/.55, 0, 1)**2.4, 0, 1))*1.0)
            q = rnd[np.clip(i, 0, nx+5), j.astype(int) % ny]; t = trong; mep = np.sqrt(np.clip((l-.45)/.55, 0, 1)**2+dy**2*.8)
            best = np.where(t, (l*.8+.2)*(1-.35*dy**2)+.1*q, best); E = np.where(t, mep, E); G = np.where(t, q, G); D = np.where(t, l, D); N = np.where(t, dy, N)
        return best, np.clip(E, 0, 1.2), G, D, N
    def soi(D, N, tan=26): return .5+.5*np.sin((D*tan+np.abs(N)*9)*2*np.pi)      # tơ lông xiên hai bên thân lông
    def long_don(h, w):
        """Một chiếc lông: u gốc tới đầu, v ngang."""
        v, u = np.mgrid[0:h, 0:w]; l = u/w; n = (v+.5)/h*2-1; s = .5+.5*np.sin((l*46+np.abs(n)*7)*2*np.pi); than = np.exp(-(n/.07)**2)*(1-.6*l); hh = .5*(1-n**2)+.10*s+.55*than+.06*nhieu(h, w, 1.2, 9); return l, n, s, than, hh
    # quạ
    x, y, w, h = O['qua_than']; b, e, g, d, n = vay(h, w, 22, 40); s = soi(d, n); u = np.linspace(0, 1, w)[None]
    nen = np.array([.021, .021, .023]); anh = np.array([.016, .018, .030]); c = nen*(1+.25*(g-.5))[..., None]+anh*(muot(.3, 1.1, e)*.40*(.6+.4*s))[..., None]; c *= (1-.15*muot(.92, 1.15, e))[..., None]; c = c*(1+.10*nhieu(h, w, 18, 30))[..., None]
    dat(O['qua_than'], c, mo(b, 1.6)*.38+.05*s, .50+.10*(1-s)-.08*muot(.4, 1, e))
    x, y, w, h = O['qua_canh']; b, e, g, d, n = vay(h, w, 9, 9); s = soi(d, n, 34); c = nen*(.95+.4*(g-.5))[..., None]+anh*(muot(.35, 1.05, e)*.7*(.6+.4*s))[..., None]; dat(O['qua_canh'], c*(1-.3*muot(.95, 1.15, e))[..., None], mo(b, 1.4)*.8+.06*s, .64+.10*(1-s))
    for i in range(4):
        l, n, s, th, hh = long_don(128, 512); c = nen*(.85+.12*i)+anh*(.35+.4*s)[..., None]*.8*(1-.5*np.abs(n))[..., None]; c = c*(1-.35*muot(.75, 1, np.abs(n)))[..., None]+.008*th[..., None]
        if i == 3: c = c+np.array([.022, .018, .013])*muot(.55, 1, l)[..., None]      # một chiếc bạc mòn
        dat((1536, 128*i, 512, 128), c, hh*.7, .62+.12*(1-s))
    # mòng biển: v=.5 là lưng; u nhỏ là đuôi
    x, y, w, h = O['mong_than']; b, e, g, d, n = vay(h, w, 20, 34); s = soi(d, n); v = np.linspace(-1, 1, h)[:, None]; u = np.linspace(0, 1, w)[None]
    lung = muot(.62, .42, np.abs(v)+.05*nhieu(h, w, 6, 10))*muot(.10, .20, u)*muot(.66, .56, u+.012*nhieu(h, w, 5, 5)); tr, xam = np.array([.74, .735, .71]), np.array([.36, .385, .41]); c = tr+(xam-tr)*lung[..., None]
    c = c*(1-.10*muot(.9, 1.15, e)*(.5+.5*lung))[..., None]*(1+.05*(g-.5))[..., None]; vet = np.clip(nhieu(h, w, 5, 14)-1.0, 0, 1.4)*muot(.60, .75, u)*.22; c = c*(1-vet[..., None]*np.array([.7, .8, 1.])); c *= (1-.10*np.clip(nhieu(h, w, 26, 40), 0, 2)*np.abs(v))[..., None]
    dat(O['mong_than'], c, mo(b, 1.6)*.25+.03*s, .72+.05*(1-s))
    b, e, g, d, n = vay(512, 512, 9, 9); s = soi(d, n, 34); c = xam*(1+.12*(g-.5))[..., None]*(1-.16*muot(.92, 1.15, e))[..., None]+.05*(muot(.6, .95, e)*(1-muot(.95, 1.1, e)))[..., None]; dat(O['mong_canh'], c, b*.9+.04*s, .70+.05*(1-s))
    for i in range(4):      # 0: sơ cấp đầu đen chấm trắng, 1: đầu đen, 2: xám viền trắng, 3: trắng (đuôi)
        l, n, s, th, hh = long_don(128, 512); c = np.ones((128, 512, 1))*(tr if i == 3 else xam)*(.96+.05*s)[..., None]
        if i < 2: den = muot(.42 if i == 0 else .55, .62 if i == 0 else .7, l+.05*np.abs(n)); c = c*(1-den[..., None])+np.array([.028, .027, .027])*den[..., None]; tt = muot(.93, .97, l) if i else np.maximum(muot(.955, .98, l), muot(.05, .02, np.hypot((l-.86)*1.2, n*.10))); c = c+(tr*.95-c)*tt[..., None]
        if i == 2: c = c+(tr-c)*muot(.86, .93, l+.03*n**2)[..., None]
        dat((1536, 512+128*i, 512, 128), c*(1-.18*muot(.8, 1, np.abs(n)))[..., None]*(1-.12*th)[..., None], hh*.7, .68)
    # lông thú: sợi theo u
    def long_thu(o, lung, bung, soi_dai, dam):
        x, y, w, h = o; v = np.linspace(-1, 1, h)[:, None]; f = nhieu(h, w, .8, soi_dai)+.6*nhieu(h, w, 1.6, soi_dai*1.8); cum = nhieu(h, w, 7, 22); t = muot(.45, .85, np.abs(v)+.06*cum)[..., None]
        c = np.array(lung)*(1-t)+np.array(bung)*t; c = c*np.clip(1+.20*f+dam*cum, .35, 1.9)[..., None]; c = c+np.array([.05, .035, .02])*np.clip(f-1.2, 0, 1)[..., None]; dat(o, c, .5+.13*f+.10*cum, .82-.03*f)
    long_thu(O['chuot'], (.085, .062, .044), (.20, .165, .13), 11, .13); long_thu(O['doi_long'], (.060, .040, .028), (.115, .080, .055), 8, .16)
    # màng dơi: mạch và nếp nhăn
    x, y, w, h = O['doi_mang']; m = nhieu(h, w, 10, 16); g1 = nhieu(h, w, 26, 34); mach = np.exp(-(g1/.055)**2)+.6*np.exp(-(nhieu(h, w, 14, 18)/.05)**2); nep = nhieu(h, w, 2.2, 26); c = np.array([.055, .036, .030])*np.clip(1+.16*m+.10*nep, .4, 2)[..., None]+np.array([.045, .018, .014])*np.clip(mach, 0, 1)[..., None]*.7
    dat(O['doi_mang'], c, .5+.10*nep+.22*mo(np.clip(mach, 0, 1), 1.2)+.05*m, .56+.05*m)
    # ô lẻ
    def don(n, mau, r, tho=.12, chia=None):
        yy, xx = np.mgrid[0:128, 0:128]/127.; f = nhieu(128, 128, 3, 9); hh = .5+.10*f; c = np.array(mau)*np.clip(1+tho*f, .3, 2)[..., None]
        if chia: q = .5+.5*np.cos(xx*chia*2*np.pi); hh += .30*q; c = c*(.72+.28*q)[..., None]
        return c, hh, np.full((128, 128), r), xx, yy
    for n, mau, r, chia in (('mo_qua', (.030, .029, .030), .34, None), ('chan_qua', (.028, .026, .026), .5, 14), ('mo_mong', (.62, .40, .07), .36, None), ('chan_mong', (.50, .27, .22), .5, 14), ('duoi_chuot', (.23, .135, .11), .62, 30), ('tai_chuot', (.27, .155, .125), .6, None), ('mui', (.20, .095, .085), .35, None),
                            ('mat_den', (.006, .005, .005), .07, None), ('mat_vang', (.55, .43, .13), .08, None), ('tai_doi', (.085, .05, .04), .6, None), ('ngon_doi', (.10, .062, .05), .5, None), ('mong_vuot', (.17, .14, .11), .35, None), ('trang', (.7, .69, .66), .7, None), ('xam', (.36, .385, .41), .7, None), ('den', (.02, .02, .02), .6, None), ('hong', (.40, .20, .17), .5, None)):
        c, hh, r, xx, yy = don(n, mau, r, .03 if n[:3] == 'mat' else .12, chia)
        if n == 'mo_mong': d = np.exp(-(((xx-.72)/.10)**2+((yy-.5)/.30)**2)); c = c+(np.array([.45, .05, .03])-c)*np.clip(d*1.3, 0, 1)[..., None]      # chấm đỏ mỏ dưới
        if n == 'mat_vang': c = np.where((yy < .42)[..., None], .008, c); c = np.where(((yy > .42) & (yy < .47))[..., None], c*.35, c)      # v nhỏ (đỉnh mắt cầu) là con ngươi
        if n[:3] == 'mat': hh[:] = .5
        dat(o_le(n), c, hh, r)
    # normal, AO tính riêng từng ô để không lem qua mép
    NX, NY, AO = np.zeros((S, S)), np.zeros((S, S)), np.ones((S, S))
    khoi = [O[k] for k in O if k not in ('le', 'qua_long', 'mong_long')]+[o_le(n) for n in LE]+[(1536, y0+128*i, 512, 128) for y0 in (0, 512) for i in range(4)]
    for x, y, w, h in khoi:
        z = mo(H[y:y+h, x:x+w], .7, mode='nearest'); gy, gx = np.gradient(z); NX[y:y+h, x:x+w] = -gx*5; NY[y:y+h, x:x+w] = -gy*5; AO[y:y+h, x:x+w] = np.clip(1-1.6*np.clip(mo(z, 5, mode='nearest')-z, 0, 1), .45, 1)
    L = np.sqrt(NX**2+NY**2+1); N = np.stack([NX/L, NY/L, 1/L], -1)      # ảnh có y xuống: -dz/dy theo ảnh chính là kênh G kiểu DirectX
    srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-6, 1)**(1/2.4)-.055); os.makedirs(RA, exist_ok=True); luu = lambda n, a: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(RA+'T_Fauna_%s.png' % n, optimize=True)
    luu('BC', srgb(np.clip(BC, 0, 1))); luu('N', N*.5+.5); luu('ORM', np.stack([AO, np.clip(RO, .05, 1), np.zeros((S, S))], -1)); print('XONG texture', RA)
