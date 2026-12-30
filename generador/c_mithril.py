import sys
from motor import *
W, H = 3400, 2100
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('mithril.txt'); calles = []; UC = (1660, 980, 400, 335); NG = 7
corte = O('700,860 760,620 960,440 1080,360 1400,340 1660,350 1950,340 2250,370 2540,390 2700,560 2770,800 2800,980 2790,1180 2740,1420 2790,1640 2640,1820 2300,1900 1900,1920 1500,1980 1180,1970 1090,1760 1000,1500 820,1340 720,1120')
valle = O('430,-80 330,200 210,480 230,760 180,980 220,1250 230,1500 260,1800 330,2180 620,2180 520,1800 470,1500 480,1330 560,1190 700,1120 700,860 560,780 450,620 480,400 600,150 640,-80')
sala = lambda x, y, a, b: [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]
SAL = [sala(*s) for s in ((805, 980, 78, 62), (1660, 495, 135, 78), (1660, 402, 46, 24), (2240, 975, 82, 74), (2240, 785, 82, 62), (2240, 1190, 74, 66), (1245, 495, 34, 96), (1245, 495, 100, 30), (2075, 490, 92, 52), (2020, 415, 28, 30), (2130, 415, 28, 30), (2075, 400, 24, 40), (2075, 640, 40, 34), (2400, 1010, 30, 26), (2690, 980, 46, 38), (1330, 1790, 62, 38), (1080, 660, 44, 34), (1900, 660, 34, 30), (1420, 560, 40, 32))]
PAS = [(O(p), w) for p, w in (('680,980 730,980', 30), ('880,980 950,980', 24), ('1190,980 1280,980', 26), ('2040,980 2170,980', 30), ('2310,980 2420,980', 30), ('2560,980 2820,980', 24), ('1660,560 1660,660', 30), ('1520,495 1340,495', 20), ('1790,495 1990,495', 20), ('2075,530 2075,640 2240,740', 18), ('2240,840 2240,1140', 22), ('1245,590 1245,640 1390,760', 18), ('1080,660 1250,610', 16), ('1080,690 1080,770', 14), ('1900,660 1900,740', 16), ('2400,1010 2400,980', 18), ('1900,650 1990,520', 14), ('1420,560 1420,490', 14))]
MIN = [(O(p), w) for p, w in (('1660,1300 1650,1420 1720,1520 1900,1560 2100,1540 2300,1590 2470,1520', 34), ('1720,1520 1600,1640 1480,1700 1380,1780', 30), ('1900,1560 1880,1680 1960,1780 2110,1820', 24), ('2100,1540 2160,1660 2280,1740 2420,1760', 24), ('1960,1780 1840,1840 1740,1800', 18), ('2160,1660 2060,1700', 18), ('2300,1590 2380,1660 2540,1680 2640,1620', 22), ('1600,1640 1560,1540 1450,1500 1360,1530', 20), ('1450,1500 1420,1420', 18), ('2280,1740 2240,1820', 16), ('1650,1420 1540,1420', 18), ('2110,1820 2200,1800', 14), ('1900,1560 1960,1460 2080,1430', 18), ('1360,1530 1240,1580 1200,1660', 18), ('1330,1800 1310,1900 1250,1990', 30))]
rift = O('2470,520 2450,640 2500,780 2486,900 2492,1040 2470,1180 2505,1320 2480,1450 2470,1530')
rio = O('3060,-80 3100,200 3040,480 3090,760 3060,980 3110,1250 3070,1500 3120,1780 3080,2180')


def laberinto(a):
    ro = np.random.default_rng(11); nx, ny, c, x0, y0 = 7, 11, 38, 955, 790; vis = {(0, 5)}; pila = [(0, 5)]; C = lambda i, j: (x0 + i * c, y0 + j * c)
    while pila:
        i, j = pila[-1]; v = [(i + p, j + q) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + p < nx and 0 <= j + q < ny and (i + p, j + q) not in vis]
        if not v: pila.pop(); continue
        n = v[ro.integers(len(v))]; vis.add(n); pila.append(n); cv2.line(a, C(i, j), C(*n), 1, 15)
        if ro.random() < .13: cv2.rectangle(a, tuple(k - 14 for k in C(*n)), tuple(k + 14 for k in C(*n)), 1, -1)


def main():
    R.noises(); Z0 = lambda: np.zeros((H, W), np.uint8); cx, cy, rx, ry = UC
    ha, mi, rf, cv, ag, mt = Z0(), Z0(), Z0(), Z0(), Z0(), Z0()
    for s in SAL: cv2.fillPoly(ha, [np.array(s, np.int32)], 1)
    for p, w in PAS: P.linea(ha, p, w, sm=False)
    laberinto(ha); cv2.ellipse(ha, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
    for p, w in MIN: P.linea(mi, p, w * 1.35)
    for x, y, r in ((1720, 1520, 44), (1960, 1780, 46), (2160, 1660, 44), (1450, 1500, 38), (2540, 1680, 40), (2010, 1550, 34)): cv2.circle(mi, (x, y), r, 1, -1)
    P.linea(rf, rift, 92); P.linea(cv, rift, 170); P.linea(ag, O('2472,540 2456,640 2502,780 2488,900 2494,1040 2472,1180 2507,1320 2482,1450 2560,1560 2700,1560 2860,1600 3060,1650'), 22)
    river = Z0(); P.linea(river, rio, 120); P.linea(river, O('2900,1600 2960,1625 3060,1650'), 20, sm=False); mt[:] = 1; mt &= 1 - P.mask([valle]); P.linea(mt, rio, 330, v=0)
    bo = Z0(); ro = Z0()
    for p, w in ((O('300,560 270,640'), 70), (O('350,1450 330,1700'), 60), (O('2960,300 2950,560'), 60), (O('3200,1000 3180,1300'), 60), (O('2950,1750 2980,1950'), 70), (O('500,-20 460,160'), 80)): P.linea(bo, p, w)
    P.linea(ro, O('690,980 560,985 430,960 340,1010 330,1180 330,1500 380,1800 440,2160'), 13); P.linea(ro, O('2810,980 2900,1000 2950,1120'), 8); P.linea(mt, O('2810,980 2960,1000'), 60, v=0); P.linea(mt, O('2890,1600 3000,1640'), 60, v=0)
    co = P.mask([corte])
    F = dict(land=sdf(1 - river), mt=sdf(mt), bo=sdf(bo), ro=sdf(ro)); base = suelo_superficie(F, '#92a86a')
    F.update(ha=sdf(ha), mi=sdf(mi), rf=sdf(rf), cv=sdf(cv), ag=sdf(ag), co=sdf(co))

    def suelo(X, Y, g):
        out = base(X, Y, g); k = g('co')
        if k.max() < -40: return out
        fine = samp(N['fine'], X, Y); mid = samp(N['mid'], X, Y); lo = samp(N['lo'], X, Y); r1 = samp(N['r1'], X, Y); r2 = samp(N['r2'], X, Y); r3 = samp(N['r3'], X, Y); e = mid * 4 + r2 * 2.5 + fine
        ha = g('ha'); mi = np.maximum(g('mi') + e, g('cv') + e * 1.2); d = np.maximum(ha, mi); dn = ss(-1.5, 1.5, d); tall = ss(-1, 1, ha)
        q = np.hypot((X - cx) / rx, (Y - cy) / ry); uc = ss(1.0, .995, q); lv = np.minimum(q * NG, NG - .01); an = np.arctan2((Y - cy) / ry, (X - cx) / rx)
        fr = lv - np.floor(lv); esc = (np.abs((an / (np.pi / 4) + .5) % 1 - .5) * (np.pi / 4) * q * 370 < 9) * uc * (q > 2 / NG)
        rid = (1 - np.abs(r1)) * 5 + (1 - np.abs(r2)) * 3 + (1 - np.abs(r3)) * 1.4
        ro_ = (rid * .8 + lo * 2 + mid * 1.5); Z = ro_ * (1 - dn * (.25 + .7 * tall) * 1) + 40 * ss(3, -9, d) + fine * .2
        ter = np.where(q > 2 / NG, np.floor(lv) + ss(0, .07, fr), 2) * 9; Z = Z + uc * (ter + esc * ((lv * 9 - ter) + np.sin(lv * 60) * .6))
        rf = g('rf') + e * .8; Z = Z - 60 * ss(-6, 12, rf) * dn
        c = np.empty(X.shape + (3,), np.float32); c[:] = hexc('#5b524e'); c = mix(c, '#463f42', np.clip(.5 - mid * .4, 0, 1) * .8); c = mix(c, '#6d6058', np.clip(lo * .5, 0, 1) * .6); c = mix(c, '#7d7268', ss(-14, -2, d) * .55)
        # vetas de mithril cerca de las minas
        ve = ss(.13, .03, np.abs(samp(N['r1'], X * .55 + 900, Y * .55 + mid * 6) + r3 * .05)) * ss(-95, -20, g('mi')) * (1 - dn); c = mix(c, '#bfe6f8', ve); Z = Z + ve * 2
        # suelos
        fm = mix(np.broadcast_to(hexc('#b39a7c'), c.shape).copy(), '#917b64', np.clip(.5 - mid * .5, 0, 1)); c = c + (fm - c) * dn[..., None]
        L = 11.; jx = np.minimum((X + (np.floor(Y / L) % 2) * L / 2) % L, L - (X + (np.floor(Y / L) % 2) * L / 2) % L); jy = np.minimum(Y % L, L - Y % L)
        tono = samp(N['fine'], np.floor((X + (np.floor(Y / L) % 2) * L / 2) / L) * 31.7, np.floor(Y / L) * 17.3)
        fl = np.broadcast_to(hexc('#bfae93'), c.shape) * (1 + tono * .05 + mid * .03)[..., None]; fl = mix(fl, '#7e6f5d', ss(1.1, .2, np.minimum(jx, jy)) * .6 * (1 - uc))
        fl = mix(fl, '#a08f78', uc * .7); fl = mix(fl, '#6a5c4e', uc * (q > 2 / NG) * ss(.1, .02, np.abs(fr - .04)) * (1 - esc) * .8); fl = mix(fl, '#d8cbb2', esc * .75); fl = mix(fl, '#6b5a4c', uc * ss(2.05 / NG, 1.9 / NG, q) * .6)
        c = c + (fl - c) * tall[..., None]; c = mix(c, '#1d1819', ss(12, 0, d) * dn * .5)
        c = c * luz(Z)[..., None]
        hon = ss(-4, 10, rf) * dn; c = mix(c, '#0d0b12', hon * .93); a_ = g('ag') + e * .5; we = ss(-1.5, 1.5, a_) * np.where(rf > -6, 1, .9); wc = mix(np.broadcast_to(hexc('#2f7f9a'), c.shape).copy(), '#8fd4e4', np.clip(r1 * .5 + .2, 0, 1) * .5); c = c + (wc * np.where(rf > -6, .62, .95)[..., None] - c) * we[..., None]
        # borde del corte
        kk = k + mid * 5 + r1 * 4; c = mix(c, '#241d1c', ss(16, 0, kk) * .75 * (1 - dn)); out = mix(out, '#2a211d', ss(-14, 0, kk) * .55); return out + (np.clip(c * (1 + fine * .02)[..., None], 0, 255) - out) * ss(-1, 1, kk)[..., None]
    im = P.pintar(F, suelo); q = V(im); B = Brillo(W, H); ro = np.random.default_rng(5); PI = [hexc(c) for c in ('#8b8f98', '#9a8f84', '#7d8790', '#a09488', '#8f7f72', '#a56a4a')]
    casas = []
    for k in range(2, NG):
        f = (k + .54) / NG; t = 0.
        while t < 2 * np.pi:
            w = ro.uniform(9, 14); paso = (w * 2 + ro.uniform(3, 7)) / (f * np.hypot(rx * np.sin(t), ry * np.cos(t))); m = t + paso / 2; t += paso; z = abs((m / (np.pi / 4) + .5) % 1 - .5) * (np.pi / 4) * f * 370
            if z < w + 11 or ro.random() < .06: continue
            x, y = cx + rx * f * np.cos(m), cy + ry * f * np.sin(m); casas.append((x, y, w, ro.uniform(8.5, 12.5), np.arctan2(ry * np.cos(m), -rx * np.sin(m)), k))
    pil = [(x, y) for X0, Y0, a, b, n, j in ((1660, 495, 100, 46, 6, 2), (2240, 975, 54, 44, 4, 2), (2240, 785, 54, 36, 4, 2), (805, 980, 48, 34, 3, 2), (2240, 1190, 46, 40, 3, 2)) for x in np.linspace(X0 - a, X0 + a, n) for y in np.linspace(Y0 - b, Y0 + b, j)]
    mono = [(575 + 42 * np.cos(t) * 1.6, 978 + 82 * np.sin(t), t) for t in np.linspace(1.9, 4.4, 8)]
    fra = [(cx + 74 * np.cos(t), cy + 66 * np.sin(t)) for t in np.arange(8) * np.pi / 4 + np.pi / 8]
    pte = [((cx, cy), rx + 8, 13, 0, 46), ((2490, 980), 76, 10, 0, 40)]
    for x, y, a, b, t, k in casas: q.som(rect(x, y, a, b, t)[:4], 9)
    for x, y in pil: q.som(circ(x, y, 6), 16)
    for x, y, t in mono: q.som(rect(x, y, 8, 5, t)[:4], 30)
    for x, y in fra: q.som(circ(x, y, 13), 16)
    q.aplica(.45)
    for x, y, a, b, t, k in casas:
        techo(q, x, y, a, b, t, PI[ro.integers(6)] * ro.uniform(.85, 1.1), .6 if ro.random() < .4 else 0)
        if ro.random() < .3: B.pon(x, y, 9, '#ffb060', .5)
    for x, y in pil: q.poly(circ(x, y, 6.5), hexc('#6f6558')); q.poly(circ(x - .8, y - .8, 5), hexc('#d9ccb4'))
    for x, y, t in mono: q.poly(rect(x, y, 8.5, 5.5, t)[:4], hexc('#56544f')); q.poly(rect(x - 1, y - 1, 7, 4, t)[:4], hexc('#a9a69c'))
    q.poly(circ(cx, cy, 40), hexc('#3a2a24')); q.poly(circ(cx, cy, 35), hexc('#c8481c')); q.poly(circ(cx, cy, 27), hexc('#ff9a34')); q.poly(circ(cx, cy, 15), hexc('#ffe08a')); B.pon(cx, cy, 70, '#ff7a20', 1.1); B.pon(cx, cy, 210, '#ff8a30', .2)
    for x, y in fra: q.poly(circ(x, y, 14), hexc('#4a3f3a')); q.poly(circ(x, y, 11), hexc('#776a60')); q.poly(circ(x, y, 6), hexc('#ff8a2c')); q.poly(circ(x, y, 3), hexc('#ffe9a0')); B.pon(x, y, 20, '#ff7a20', .7)
    # trono, altares, tumbas, tesoro
    q.poly(sala(1660, 432, 34, 12), hexc('#8a2f2a')); q.poly(sala(1660, 500, 9, 66), hexc('#9c3a32')); q.poly(sala(1660, 420, 10, 9), hexc('#5c5650')); q.poly(sala(1660, 420, 7, 6), hexc('#e0c060'))
    for x, y, c in ((2020, 405, '#e07a30'), (2075, 380, '#c8a040'), (2130, 405, '#c8c8d4')): q.poly(sala(x, y, 11, 7), hexc('#5f574e')); q.poly(sala(x - 1, y - 1, 9, 5), hexc(c)); B.pon(x, y, 16, c, .5)
    for x, y in [(1245 + i, 495) for i in (-80, -55, 55, 80)] + [(1245, 495 + i) for i in (-75, -48, 48, 72)]: q.poly(rect(x, y, 9, 5, 1.57)[:4], hexc('#5c5850')); q.poly(rect(x - .8, y - .8, 7.5, 3.8, 1.57)[:4], hexc('#d8d4c8'))
    q.poly(circ(1245, 495, 9), hexc('#5c5850')); q.poly(circ(1244, 494, 7), hexc('#e4e0d4'))
    for _ in range(130): x, y = 2240 + ro.uniform(-62, 62), 1190 + ro.choice([-1, 1]) * ro.uniform(4, 28); q.poly(circ(x, y, ro.uniform(1.5, 3.4)), hexc(['#e8c040', '#f0d870', '#c8d4e0', '#4fa0d8', '#c84050'][ro.integers(5)]))
    # espuma de la catarata
    for _ in range(260): t = ro.random(); q.poly(circ(2474 + ro.normal(0, 7) - 10 * t, 512 + t * 74, ro.uniform(1.2, 3.6)), hexc('#e6f6fa') * ro.uniform(.82, 1.0))
    # puentes: su sombra cae muy por debajo
    for (x, y), a, b, t, h in pte: q.poly([np.array(p) + (h * .35, h * .5) for p in rect(x, y, a, b, t)[:4]], hexc('#2b221f') if y == cy and x == cx and False else hexc('#3a302b'), None) if x != cx else None
    s2 = V(im); s2.som(rect(cx, cy, rx, 12, 0)[:4], 40); s2.aplica(.42)
    for (x, y), a, b, t, h in pte:
        q.poly(rect(x, y, a, b + 1, t)[:4], hexc('#4c433b')); q.poly(rect(x, y, a, b - 1.5, t)[:4], hexc('#d8ccb6')); q.poly(rect(x, y, a, b - 4, t)[:4], hexc('#b8aa90'))
        for u in np.arange(-a + 8, a, 16): q.poly(rect(x + u, y, .5, b - 4, 0)[:4], hexc('#8a7d68'))
    for u in range(-9, 10, 3): q.poly(rect(2424, 980 + u, 3, .9, 0)[:4], hexc('#2e2a2a'))  # rastrillo
    for x, y, a, b in ((690, 966, 9, 13), (690, 994, 9, 13), (2806, 980, 5, 12), (1312, 1832, 8, 4), (1346, 1832, 8, 4)):
        q.poly(sala(x, y, a + 1.5, b + 1.5), hexc('#3a3634')); q.poly(sala(x, y, a, b), hexc('#8f8f94')); q.poly(sala(x - 1, y - 1, a - 3, b - 2.5), hexc('#b4b4b8'))
    # antorchas
    for s in SAL:
        for x, y in s: x += 7 if x == s[0][0] else -7; y += 7 if y == s[0][1] else -7; q.poly(circ(x, y, 2.2), hexc('#ffd070')); B.pon(x, y, 16, '#ffa040', .42)
    for p, w in PAS + MIN:
        p = np.array(p)
        for a, b in zip(p[:-1], p[1:]):
            for t in np.arange(.5, 1, 1 / max(1, np.linalg.norm(b - a) // 80)): x, y = a + (b - a) * t; q.poly(circ(x, y - w / 2 + 3, 1.8), hexc('#ffd070')); B.pon(x, y, 15, '#ffa040', .36)
    for t in np.linspace(0, 6.28, 40): B.pon(cx + rx * .97 * np.cos(t), cy + ry * .97 * np.sin(t), 14, '#ffb060', .35)
    # carros de mineral y mithril
    for p, w in MIN[:4]:
        for a in p[1:-1]:
            x, y = np.array(a) + ro.uniform(-6, 6, 2); q.poly(rect(x, y, 6, 4, ro.uniform(0, 3))[:4], hexc('#4a3626')); [q.poly(circ(x + ro.uniform(-4, 4), y + ro.uniform(-2, 2), 1.7), hexc('#cfe8f4')) for _ in range(6)]
    B.aplica(im); return guardar(im, 'mh')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['mithril-hall']['niv'] if 'datos' in sys.argv else main()
    registrar('mithril-hall', 'mh', sites, calles, dict(n='Mithril Hall', W=W, H=H, KM=.0006, dir='mh', niv=niv, umb=[0, 0, .3, .45, .7]))
