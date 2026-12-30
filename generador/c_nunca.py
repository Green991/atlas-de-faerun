import sys
from motor import *
W, H = 3800, 2650
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('nunca.txt')
mar = O('-120,-120 720,-120 760,200 850,480 960,760 1050,960 1120,1090 1230,1170 1300,1220 1300,1360 1230,1420 1130,1500 1050,1640 960,1820 880,2100 800,2400 760,2780 -120,2780')
rio = O('1250,1290 1500,1290 1760,1300 2050,1275 2350,1300 2650,1285 2950,1300 3150,1270 3330,1310 3550,1250 3920,1280'); CC = (1520, 1290)
NOR = O('1085,1010 1195,838 1440,610 1750,520 2100,505 2450,570 2720,700 2905,885 3080,1110 3140,1225'); SUR = O('1065,1600 1195,1745 1430,1950 1750,2060 2100,2080 2450,2020 2720,1870 2905,1700 3080,1490 3140,1350')
LAG = [(1330 + 92 * np.cos(t) * (1 + .12 * np.sin(3 * t)), 900 + 62 * np.sin(t)) for t in np.linspace(0, 6.28, 26)[:-1]]
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|El Camino Alto (norte)|High Road, north|1195,838 1370,1010 1520,1070|Entra en la ciudad por el noroeste y llega hasta el Castillo Nunca.
a|El Camino Alto (sur)|High Road, south|1430,1500 1330,1590 1195,1745|Tramo sur, hacia Aguas Profundas.
a|Paseo de los Jardines|Garden walk|1430,1500 1640,1590 1740,1480 1950,1470 2250,1450 2600,1450 3050,1460|Avenida de jardines y lámparas de colores en la orilla sur. Las flores aguantan todo el año.
a|Paseo de las Torres|Tower walk|1520,1070 1760,1120 2050,1110 2400,1120 2750,1160 3080,1170|Avenida de la orilla norte, entre las torres de los magos.
a|||1370,1010 1560,930 1780,880 2080,900 2400,860 2700,860 2905,885|
a|||1330,1590 1580,1740 1850,1770 2150,1690 2500,1690 2700,1760 2905,1700|
a|||1740,1480 1760,1620 1850,1770 1880,2040|
b|||2250,1450 2150,1690 2170,1900 2140,2060|
b|||2600,1450 2500,1690 2480,1850 2540,1980|
b|||2760,1450 2790,1600 2700,1760|
b|||1580,1740 1560,1860 1620,2010|
b|||1330,1590 1500,1740 1580,1740|
b|||1560,1860 1880,1900 2170,1900 2480,1850 2700,1760|
b|||1140,1560 1240,1620 1330,1590|
b|||1120,1040 1250,1060 1370,1010|
b|||1560,930 1570,760 1610,570|
b|||1570,760 1780,700 2050,700 2380,720 2620,760|
b|||1780,880 1780,700 1800,520|
b|||2080,900 2050,700 2070,510|
b|||2400,860 2380,720 2400,570|
b|||1780,880 1760,1120|
b|||2080,900 2050,1110|
b|||2400,860 2400,1120|
b|||2700,860 2750,1160|
b|||1950,1470 1960,1700|
b|||1440,630 1450,760 1570,760|'''.splitlines())]
PAL = dict(noble=['#6f86a4', '#8a6f94', '#5f8a8a', '#8f9ab0', '#7a7fa8'], centro=['#a8604a', '#5f86a0', '#b88a50', '#6f9a80', '#8a6a94'], torre=['#7a7fa8', '#5f86a0', '#8a7a94', '#6f94a0'], comun=['#a06a48', '#94583c', '#b07c50', '#86684e'], pobre=['#7a5f4a', '#6a5648', '#86704f', '#5f5650'])


def main():
    R.noises(); Z = lambda: np.zeros((H, W), np.uint8); K = lambda n: np.ones((n, n), np.uint8); a = P.mask([mar]); P.linea(a, rio, 92); cv2.ellipse(a, CC, (212, 196), 0, 0, 360, 1, -1); cv2.ellipse(a, CC, (124, 116), 0, 0, 360, 0, -1); a |= P.mask([LAG]); land = 1 - a
    dentro = P.mask([NOR + SUR[::-1]]); ur = cv2.erode(dentro, K(37)) & cv2.erode(land, K(25)); ur[:, :] &= 1; iso = Z(); cv2.ellipse(iso, CC, (150, 140), 0, 0, 360, 1, -1); ur &= 1 - iso
    st, plaza, esp, ro, bo, mt, fa, gra, col = (Z() for _ in range(9))
    for c, *_, p, d in calles: P.linea(st, p, 25 if c == 'a' else 14)
    for x, y, i, j in ((1430, 1515, 40, 32), (1520, 1066, 46, 30), (1740, 1470, 40, 34), (2050, 1470, 56, 40), (2400, 1120, 40, 34), (2700, 1760, 40, 32), (1120, 1550, 40, 34)): cv2.ellipse(plaza, (x, y), (i, j), 0, 0, 360, 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 42 if s['e'][:4] in ('domo', 'vill') else 35, 1, -1)
    EL = [(1330, 900, 128, 98), (1960, 1190, 90, 34), (2300, 1195, 100, 32), (2350, 1395, 90, 26), (2640, 1200, 60, 30), (1700, 1890, 0, 0), (2100, 780, 62, 44), (2250, 1580, 58, 44)]; ga = Z()
    for x, y, i, j in EL:
        if i: cv2.ellipse(ga, (x, y), (i, j), 0, 0, 360, 1, -1)
    CEM = [np.array(O('2850,1010 2990,1030 3070,1130 2900,1135 2830,1080'), np.int32)]; cv2.fillPoly(ga, CEM, 1); ga &= dentro & land & (1 - cv2.dilate(st, K(7)))
    ce = lambda m, x, y, i, j: cv2.rectangle(m, (x - i, y - j), (x + i, y + j), 1, -1)
    for x, y, i, j in ((1480, 1640, 74, 58), (1800, 1530, 40, 66), (2480, 1590, 66, 50), (1410, 1790, 58, 44)): ce(esp, x, y, i, j)
    cv2.circle(esp, (2400, 1010), 58, 1, -1); esp |= cv2.dilate(ga, K(9)); gra |= ga
    casas, verde = trama(ur, st, plaza, esp, lambda x, y: ('noble' if x < 2020 else 'torre') if y < 1260 else 'comun' if x < 1400 or y > 1880 and x < 1960 else 'centro' if x < 2130 else 'pobre', dict(noble=(24, 42, 21, 34, .36, 17500), torre=(15, 28, 15, 25, .26, 12000), centro=(17, 32, 16, 27, .22, 12500), comun=(14, 26, 13, 22, .14, 9500), pobre=(11, 21, 11, 18, .08, 7000)))
    for p, w in ((O('1190,830 1100,640 1080,380 980,120 960,-60'), 20), (O('1190,1750 1130,1960 1150,2250 1080,2720'), 20), (O('2912,880 3080,700 3280,560 3500,480'), 13), (O('2912,1705 3060,1900 3150,2200 3250,2720'), 16)): P.linea(ro, p, w)
    for p, w in ((O('3480,-60 3560,300 3480,700 3600,1000 3560,1130'), 420), (O('3600,1420 3640,1800 3560,2150 3700,2500'), 380), (O('1500,180 1900,120 2300,200'), 190), (O('2600,150 2900,300'), 200), (O('1450,2380 1800,2450'), 170), (O('2350,2320 2700,2400'), 180), (O('820,300 860,330'), 60), (O('1000,2280 1010,2400'), 70)): P.linea(bo, p, w)
    for p in '1250,250 1420,240 1430,420 1270,430|1330,2130 1530,2170 1510,2330 1310,2290|2000,2200 2240,2190 2250,2320 2010,2330|2820,2080 3010,2100 2980,2290 2800,2270|2350,330 2540,360 2520,500 2340,460'.split('|'): cv2.fillPoly(fa, [np.array(O(p), np.int32)], 1)
    P.linea(col, O('3330,950 3390,1130'), 150); P.linea(col, O('3300,1480 3350,1720'), 170); P.linea(mt, O('3340,1500 3370,1620'), 90); P.linea(mt, O('3360,980 3390,1080'), 70); bo &= 1 - cv2.dilate(mt, K(31))
    F = dict(land=sdf(land), ur=sdf(ur), st=sdf(st), plaza=sdf(plaza), ro=sdf(ro), bo=sdf(bo), fa=sdf(fa), mt=sdf(mt), gra=sdf(gra), park=sdf(verde), col=sdf(col)); im = P.pintar(F, suelo_superficie(F, '#9fc068')); q = V(im); rn = np.random.default_rng(31)
    luz_magica(im, LAG, '#0c1a2c', .55)
    # el oleaje de las pequeñas cascadas bajo los puentes y río arriba
    esp_ = [(1745, 1300, .1), (1900, 1286, 0), (2200, 1288, .1)]
    for x, y, _ in esp_:
        for i in range(150): v = rn.uniform(-42, 42); q.poly(circ(x + rn.normal(0, 4) - 10 * np.cos(v / 16) + rn.uniform(-14, 2) * (rn.random() < .4), y + v, rn.uniform(.8, 2.6)), hexc('#f2fbfd') * rn.uniform(.85, 1))
    mu = [((1105 - i * 13, 1530 + i * 46), (985 - i * 15 - (i % 2) * 20, 1512 + i * 44), 9) for i in range(5)] + [((1090 - i * 30, 1060 - i * 52), (965 - i * 32, 1090 - i * 52), 9) for i in range(4)] + [((1215, 1170), (1175, 1215), 8), ((1215, 1425), (1170, 1380), 8)]
    ba = [(1030 - i * 14, 1545 + i * 45, .1, 1.2 + (i % 3) * .2) for i in (0, 1, 3)] + [(1010 - i * 30, 1105 - i * 50, 2.95, 1.2) for i in (0, 2)] + [(1130, 1300, 3.1, 1.3), (760, 1180, .3, 1.7), (600, 1560, 2.8, 1.5), (430, 800, .8, 1.4), (300, 2050, .2, 1.6), (880, 1380, 3.2, 1.4), (2480, 1296, .05, .8), (2850, 1296, 3.1, .8)]
    PU = [((1520, 1190), (1520, 1078)), ((1462, 1384), (1424, 1500)), ((1604, 1366), (1722, 1452))]
    for s in (True, False):
        for p, z, w in mu: muelle(q, p, z, w, s)
        for b in ba: barco(q, *b, sombra=s)
        if s: [puente(q, a, b, 15, True) for a, b in PU]; q.aplica(.38)
    CA = lambda c, a, b: [(c[0] - a, c[1] - b), (c[0] + a, c[1] - b), (c[0] + a, c[1] + b), (c[0] - a, c[1] + b), (c[0] - a, c[1] - b)]
    x0, y0 = CC; OC = [(x0 + 98 * np.cos(t), y0 + 92 * np.sin(t)) for t in np.arange(8) * np.pi / 4 + np.pi / 8]; REC = [(OC + OC[:1], 10), (CA((1410, 1790), 52, 38), 8)]
    ED = [(x0, y0 - 28, 52, 20, 0, '#4f6a94'), (x0, y0 + 28, 52, 20, 0, '#4f6a94'), (x0 - 38, y0, 40, 16, 1.571, '#58749e'), (x0 + 38, y0, 40, 16, 1.571, '#58749e'), (1480, 1636, 62, 20, 0, '#c8cdd4'), (1480, 1650, 20, 42, 0, '#d4d8de'), (1800, 1530, 28, 56, 0, '#5f8fc0'), (1800, 1512, 38, 16, 0, '#6a9acc'), (1800, 1556, 38, 14, 0, '#6a9acc'), (2480, 1574, 52, 16, 0, '#8a4a3c'), (2442, 1600, 14, 28, 0, '#94523f'), (2518, 1600, 14, 28, 0, '#94523f'), (1410, 1790, 30, 16, 0, '#5f6468')]
    TO = [(x0, y0, 27, '#3f5a8a')] + [(x0 + i * 38, y0 + j * 30, 14, '#3f5a8a') for i in (-1, 1) for j in (-1, 1)] + [(x, y, 13, '#4a648f') for x, y in OC] + [(1430, 1622, 9, '#e8e4d8'), (1530, 1622, 9, '#e8e4d8'), (1800, 1530, 18, '#d8b050'), (2400, 1010, 34, '#5a4a9c')] + [(2400 + 42 * np.cos(t), 1010 + 38 * np.sin(t), 11, '#7a6ac0') for t in np.arange(5) * 1.2566 + .3] + [(1410 + i * 52, 1790 + j * 38, 10, '#4a4f54') for i in (-1, 1) for j in (-1, 1)]
    TB = [(rn.uniform(2080, 2950), rn.uniform(640, 1150)) for _ in range(900)]; ds = sdf(ur); dst = sdf(cv2.dilate(st, K(9)) | esp | plaza); tb = []
    for x, y in TB:  # torres de magos
        if ds[int(y), int(x)] > 25 and dst[int(y), int(x)] < -20 and all(np.hypot(x - u, y - v) > 125 for u, v in tb): tb.append((x, y))
    casas = [c for c in casas if all(np.hypot(c[0] - u, c[1] - v) > 24 + max(c[2], c[3]) * .6 for u, v in tb)]
    PG = [(1195, 838, -48), (2905, 885, 48), (1195, 1745, 45), (2905, 1700, -46)]
    sombra_casas(q, casas, 7, 15); murallas(q, [NOR, SUR], PG, True)
    for p, w in REC: muro(q, p, w, True)
    for e in ED: q.som(rect(*e[:5])[:4], 26)
    for x, y, r, c in TO: q.som(circ(x, y, r), 62 if r > 20 else 38)
    for x, y in tb: q.som(circ(x, y, 14), 44)
    for s in sites:
        if s['e']: singular(q, s, True)
    vy, vx = np.nonzero(verde[::6, ::6]); id_ = rn.permutation(len(vx))[:1500]; ar = [(vx[i] * 6 + rn.uniform(-2, 2), vy[i] * 6 + rn.uniform(-2, 2), rn.uniform(5, 9)) for i in id_]
    gy, gx = np.nonzero(cv2.erode(ga, K(13))[::7, ::7]); jd = [(x * 7 + rn.uniform(-3, 3), y * 7 + rn.uniform(-3, 3)) for x, y in zip(gx, gy)]; cem = lambda x, y: x > 2820 and y < 1150
    ar += [(x, y, rn.uniform(6, 10)) for x, y in jd if not cem(x, y) and rn.random() < .13]; arboles(q, ar, True); tum = [(x, y) for x, y in jd if cem(x, y) and rn.random() < .22]; [q.som(rect(x, y, 3.5, 2, 0)[:4], 5) for x, y in tum]
    q.aplica(.45); FL = ['#e0485a', '#f0c040', '#b060d0', '#f4f0e8', '#ff8a5a', '#6a8af0']
    for x, y in jd:
        if not cem(x, y): [q.poly(circ(x + rn.uniform(-4, 4), y + rn.uniform(-4, 4), rn.uniform(1, 2)), hexc(FL[rn.integers(6)])) for _ in range(2)]
    dibuja_casas(q, casas, PAL)
    # animales tallados de los puentes, bajo la calzada
    def tallado(a, b, col, forma):
        a, b = np.array(a, float), np.array(b, float); n = np.linalg.norm(b - a); u = (b - a) / n; v = np.array([-u[1], u[0]]); L = lambda p: [a + u * t + v * w for t, w in p]; c = hexc(col); el = lambda t, w, rt, rw, k: q.poly(L([(t + rt * np.cos(z), w + rw * np.sin(z)) for z in np.linspace(0, 6.28, 28)]), c * k)
        if forma == 'ala':
            for s_ in (-1, 1):
                pt = [(22, 12), (30, 50), (38, 41), (52, 58), (62, 44), (78, 50), (84, 34), (96, 32), (92, 12)]; q.poly(L([(t, w * s_) for t, w in pt]), c * (.62)); q.poly(L([(t + 2, (w - 3) * s_) for t, w in pt]), c * (1.05 if s_ < 0 else .86))
                for t, w in ((30, 50), (52, 58), (78, 50)): q.poly(L([(56, 12 * s_), (60, 12 * s_), (t + 1, w * s_), (t, w * s_)]), c * .7)
        elif forma == 'dragon':
            for t in np.arange(4, n - 6, 9): [q.poly(L([(t, 13 * s_), (t + 9, 13 * s_), (t + 3, 21 * s_)]), c * (1.1 if s_ < 0 else .8)) for s_ in (-1, 1)]
        else:
            for t in np.arange(8, n - 4, 15): [q.poly(L([(t - 7, 13 * s_), (t - 2, 19 * s_), (t + 5, 22 * s_), (t + 3, 17 * s_), (t + 7, 13 * s_)]), c * (1.15 if s_ < 0 else .85)) for s_ in (-1, 1)]
        if forma == 'delfin': q.poly(L([(-2, 0), (-14, 20), (-5, 17), (4, 9), (4, -9), (-5, -17), (-14, -20)]), c * .9)
        def cabeza():
            if forma == 'delfin': el(n + 8, 0, 17, 13, .75); el(n + 7, -1, 15, 11, 1.12); q.poly(L([(n + 20, -5), (n + 33, -3), (n + 33, 3), (n + 20, 5)]), c * .95)
            else:
                el(n + 8, 0, 14, 14, .65); el(n + 8, 0, 12, 12, 1.05); q.poly(L([(n + 16, -8), (n + 34, -5), (n + 36, 5), (n + 16, 8)]), c * .92); [q.poly(L([(n + 2, 8 * s_), (n + 8, 11 * s_), (n - 9, 20 * s_)]), c * 1.25) for s_ in (-1, 1)]
            [el(n + 13, 6 * s_, 2, 2, .25) for s_ in (-1, 1)]
        return cabeza
    CAB = [tallado(*p, c, f) for p, c, f in zip(PU, ('#9a94b4', '#b08a6a', '#8ab4c8'), ('ala', 'dragon', 'delfin'))]
    for (a, b), c in zip(PU, ('#c4c0d0', '#c8b8a4', '#b4ccd4')): puente(q, a, b, 15, piedra=c)
    for f in CAB: f()
    murallas(q, [NOR, SUR], PG, False, '#4f6a94')
    for p, w in REC: muro(q, p, w)
    q.poly(rect(x0, y0, 30, 24, 0)[:4], hexc('#cfc4ac'))
    for x, y, a, b, t, c in ED: techo(q, x, y, a, b, t, hexc(c), .3)
    for i in range(-5, 6): [q.poly(rect(1800 + s * 27, 1530 + i * 9, 1.6, 2.6, 0)[:4], hexc('#ffe9a0')) for s in (-1, 1)]
    for x, y in tb: cono(q, x, y, 16, hexc('#d4cfc4')); cono(q, x, y, 12, hexc(['#5a4a9c', '#3f78a8', '#8a3f6a', '#3f8a7a'][rn.integers(4)]))
    for x, y, r, c in TO: cono(q, x, y, r + 3, hexc('#d8d4c8')); cono(q, x, y, r - 1, hexc(c), c in ('#d8b050', '#e8e4d8'))
    arboles(q, ar); [(q.poly(rect(x, y, 3.6, 2.2, 0)[:4], hexc('#6a6a64')), q.poly(rect(x - .5, y - .6, 3, 1.6, 0)[:4], hexc('#c8c8c0'))) for x, y in tum]
    for x, y, a, b, n in ((2050, 1470, 42, 28, 24), (2700, 1760, 28, 20, 14), (1120, 1550, 26, 22, 12)): puestos(q, x, y, a, b, n)
    B = Brillo(W, H); CL = ['#ff9a50', '#60c0ff', '#ff6a90', '#80e0a0', '#c090ff', '#ffe070']  # lámparas de vidrio de colores
    for c, *_, p, d in calles:
        if c != 'a': continue
        z = np.array(spline(p, 8)); dl = np.r_[0, np.cumsum(np.hypot(*np.diff(z, axis=0).T))]
        for i, t in enumerate(np.arange(20, dl[-1], 44)):
            x, y = np.interp(t, dl, z[:, 0]), np.interp(t, dl, z[:, 1]); k = min(int(np.searchsorted(dl, t)), len(z) - 1); u = z[k] - z[max(0, k - 1)]; u = u / (np.linalg.norm(u) + 1e-6); x, y = x - u[1] * 10 * (-1)**i, y + u[0] * 10 * (-1)**i; h = CL[rn.integers(6)]; q.poly(circ(x, y, 2.6), hexc('#4a4038')); q.poly(circ(x, y, 1.9), hexc(h) * 1.1); B.pon(x, y, 9, h, .4)
    for s in sites:
        if s['e']: singular(q, s, False)
    B.pon(2400, 1010, 30, '#a080ff', .4); B.aplica(im); return guardar(im, 'ni')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['nuncainvierno']['niv'] if 'datos' in sys.argv else main()
    registrar('nuncainvierno', 'ni', sites, calles, dict(n='Nuncainvierno', W=W, H=H, KM=.0006, dir='ni', niv=niv, umb=[0, 0, .3, .45, .7]))
