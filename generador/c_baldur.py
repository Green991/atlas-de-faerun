import sys
from motor import *
W, H = 4150, 3000
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('baldur.txt')
rio = O('-120,2150 300,2110 700,2085 960,2075 1330,2065 1345,1900 1450,1760 1650,1672 1890,1645 2140,1672 2330,1760 2430,1900 2450,2070 3070,2075 3400,2080 3800,2060 4280,2020 4280,2600 3800,2650 3300,2660 2700,2640 2000,2680 1300,2720 700,2760 -120,2820')
isla, roca = O('1440,2050 1500,2030 1565,2055 1580,2110 1545,2160 1480,2165 1430,2120'), O('3490,2310 3570,2290 3650,2315 3665,2370 3630,2425 3550,2435 3485,2400')
ALTA = O('1000,1120 1030,820 1180,630 1560,540 2010,498 2440,540 2680,690 2760,960 2700,1130 2420,1185 1900,1196 1400,1200')
MO, ME = O('1000,1120 930,1330 885,1600 890,1850 945,2070'), O('2760,960 2930,1180 3022,1470 3085,1810 3070,2075')
CAL = O('3790,1410 4010,1400 4030,1640 3800,1650')
EXT = [O('1880,440 1850,300 1930,190 2100,180 2170,310 2140,440'), O('3060,1330 3180,1240 3420,1260 3430,1450 3330,1530 3070,1540'), O('3130,1840 3280,1780 3420,1880 3470,2030 3120,2040'), O('3520,1880 3700,1830 3880,1880 3890,2010 3520,2030'), O('3400,2700 3700,2690 3790,2820 3700,2940 3420,2950 3330,2820'), O('3480,1290 3680,1260 3720,1430 3500,1450')]
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|||1900,1190 1905,1330 1880,1480 1890,1640|
a|Vía de los Duques|Dukes' way|1890,1190 1890,1000 1900,930 2070,820 2030,700 2010,500|Cruza la Ciudad Alta de la Puerta de Baldur a la del Dragón Negro.
a|Calle del Basilisco|Basilisk street|3030,1470 2820,1480 2600,1440 2300,1510 2060,1470 1880,1480|Sigue la ladera desde la puerta este hasta el centro.
a|Paseo del Puerto|Harbor walk|960,2020 1150,1980 1290,1940 1400,1760 1620,1640 1890,1610 2160,1640 2370,1740 2470,1900 2560,2010 2800,2020 3060,2020|Rodea la bahía entre grúas, fardos y gaviotas.
a|||1040,1010 1250,960 1500,900 1720,960 1890,1000 2200,970 2400,1040 2720,1040|
a|||2070,820 2300,830 2600,870 2740,900|
b|||1250,960 1260,780 1380,600|
b|||1500,900 1520,720 1560,545|
b|||1520,720 1740,720 2030,700 2260,740 2620,740|
b|||1260,780 1520,720|
b|||1500,900 1490,1190|
b|||1720,960 1700,1190|
b|||2400,1040 2400,1185|
a|||1880,1480 1600,1430 1350,1490 1100,1500 905,1530|
b|||970,1230 1200,1250 1450,1260 1700,1300 1905,1330 2200,1290 2500,1290 2800,1190|
b|||1350,1490 1330,1260|
b|||1600,1430 1620,1640|
b|||1100,1500 1080,1720 1110,1980|
b|||890,1760 1080,1720 1290,1740 1400,1760|
b|||1290,1940 1200,1720 1230,1490|
b|||2300,1510 2320,1290|
b|||2300,1510 2280,1690|
b|||2600,1440 2590,1290|
b|||2600,1440 2600,1720 2560,2010|
b|||2820,1480 2790,1720 2800,2020|
b|||2370,1740 2600,1720 2790,1720 3070,1800|
b|||2820,1480 2800,1190|
b|||2960,1480 2940,1760 2950,2020|
a|||2010,440 2010,310 2000,180|
b|||1860,310 2150,310|
a|||3060,1470 3240,1450 3430,1420|
b|||3240,1240 3240,1450 3250,1530|
b|||3130,1830 3280,1900 3460,1990|
b|||3280,1780 3280,1900 3270,2040|
a|||3570,2040 3600,1940 3590,1840|
b|||3600,1940 3890,1940|
a|||3570,2690 3560,2820 3570,2950|
b|||3340,2820 3560,2820 3780,2820|
b|||3490,1370 3710,1340|
b|||3900,1410 3910,1520 3910,1640|
b|||3800,1520 4020,1520|'''.splitlines())]
PAL = dict(alta=['#5f7a94', '#6f8aa2', '#7a6f8c', '#8a96a4', '#55708a'], baja=['#a8583a', '#94492f', '#b56a44', '#8a5a44', '#9c6248', '#7f5240'], rica=['#a8583a', '#5f7a94', '#b87a50', '#7f8a90'], cha=['#7a644c', '#8a7050', '#6d5a48', '#94795a'], cal=['#e2cda4', '#d8bf92', '#ead9b8'])


def main():
    R.noises(); Z = lambda: np.zeros((H, W), np.uint8); K = lambda n: np.ones((n, n), np.uint8); yy, xx = np.mgrid[0:H, 0:W]; land = 1 - (P.mask([rio]) & (1 - P.mask([isla, roca])))
    al = P.mask([ALTA], False); bj = P.mask([MO + O('1330,2065 1345,1900 1450,1760 1650,1672 1890,1645 2140,1672 2330,1760 2430,1900 2450,2070') + ME[::-1] + O('2700,1130 2420,1185 1900,1196 1400,1200')], False); ex, cal = P.mask(EXT), P.mask([CAL], False)
    lz = cv2.erode(land, K(23)); ur = (cv2.erode(al, K(33)) | cv2.erode(bj & (1 - al), K(33)) | ex | cv2.erode(cal, K(19))) & lz; st, plaza, esp, ro, bo, mt, fa, gra, col = (Z() for _ in range(9))
    for c, *_, p, d in calles: P.linea(st, p, 24 if c == 'a' else 13)
    ab = st.copy(); cv2.rectangle(plaza, (2310, 770), (2560, 885), 1, -1); cv2.circle(plaza, (1900, 1235), 34, 1, -1); cv2.circle(plaza, (1890, 1625), 40, 1, -1); cv2.circle(plaza, (3240, 1450), 44, 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 42 if s['e'][:4] in ('domo', 'vill') else 35, 1, -1)
    ce = lambda m, x, y, a, b: cv2.rectangle(m, (x - a, y - b), (x + a, y + b), 1, -1)
    for x, y, a, b in ((1890, 830, 132, 88), (1980, 640, 92, 58), (2140, 1062, 82, 52), (1300, 860, 60, 46)): ce(esp, x, y, a, b)
    ce(gra, 1890, 830, 124, 80); ce(gra, 1300, 860, 54, 40); st &= 1 - gra; ce(st, 1980, 640, 90, 56); ce(plaza, 1980, 640, 82, 50); st &= 1 - plaza
    def barrio(x, y):
        i, j = min(int(y), H - 1), min(int(x), W - 1); return 'cal' if cal[i, j] else 'cha' if ex[i, j] else 'alta' if al[i, j] else 'rica' if x < 1460 and y < 1480 else 'baja'
    casas, verde = trama(ur, st, plaza, esp, barrio, dict(alta=(25, 45, 22, 36, .36, 19000), rica=(18, 32, 17, 27, .24, 12500), baja=(13, 25, 13, 22, .07, 8500), cha=(10, 18, 10, 16, .22, 6500), cal=(12, 22, 12, 20, .1, 6500)))
    for p, w in ((O('2000,190 1980,60 2010,-60'), 20), (O('3430,1420 3480,1500 3440,1640 3470,1800 3590,1860'), 18), (O('3430,1420 3480,1440 3760,1500 3795,1520'), 13), (O('3590,1850 3760,1800 3980,1760 4240,1770'), 13), (O('3570,2940 3600,3080'), 20), (O('3340,2820 2900,2830 2300,2860 1500,2920 1000,3080'), 14), (O('3085,1810 3130,1830'), 12)): P.linea(ro, p, w)
    for p, w in ((O('300,300 600,220 900,300'), 260), (O('2600,250 2900,160 3200,260'), 220), (O('350,1200 500,1500'), 200), (O('3750,500 3950,750'), 230), (O('600,2900 900,2880'), 90), (O('2500,2930 2800,2960'), 80), (O('200,1850 330,1900'), 110)): P.linea(bo, p, w)
    for p in '620,880 830,860 850,1060 640,1080|560,1650 760,1620 780,1830 580,1850|2350,250 2540,220 2560,400 2370,430|3020,900 3240,880 3260,1080 3060,1090|3830,1030 4040,1000 4060,1210 3850,1230|1500,150 1720,130 1730,330 1520,350|2050,2760 2320,2740 2330,2820 2060,2830|3900,2720 4080,2710 4090,2900 3910,2910'.split('|'): cv2.fillPoly(fa, [np.array(O(p), np.int32)], 1)
    P.linea(mt, O('3530,1640 3600,1690'), 150); cv2.fillPoly(col, [np.array(ALTA, np.int32)], 1); col = cv2.erode(col, K(41)); cv2.circle(col, (3565, 1665), 120, 1, -1)
    F = dict(land=sdf(land), ur=sdf(ur), st=sdf(st), plaza=sdf(plaza), ro=sdf(ro), bo=sdf(bo), fa=sdf(fa), mt=sdf(mt), gra=sdf(gra), park=sdf(verde), col=sdf(col)); im = P.pintar(F, suelo_superficie(F, '#a4bc6a')); q = V(im); rn = np.random.default_rng(21)
    # muelles en abanico alrededor de la bahía
    bah = np.array(spline(O('1345,1900 1450,1760 1650,1672 1890,1645 2140,1672 2330,1760 2430,1900'), 8)); dl = np.r_[0, np.cumsum(np.hypot(*np.diff(bah, axis=0).T))]; mu, ba, gr_ = [], [], []
    for i, d in enumerate(np.arange(50, dl[-1] - 30, 82)):
        a = np.array([np.interp(d, dl, bah[:, 0]), np.interp(d, dl, bah[:, 1])]); u = np.array([1890, 2010]) - a; u /= np.linalg.norm(u); n = np.array([-u[1], u[0]]); L_ = 96 + (i % 3) * 22; mu.append((a - u * 10, a + u * L_, 9)); gr_.append((*(a - u * 4 + n * 16), np.arctan2(u[1], u[0])))
        if i % 4 != 3 and abs(a[0] - 2400) > 55: ba.append((*(a + u * 62 + n * 25), np.arctan2(u[1], u[0]), 1.0 + (i % 3) * .22))
    mu += [((x, 2068), (x, 2150), 8) for x in (2540, 2620, 2700, 2780, 2860, 1050, 1130, 1210)] + [((3440, 2668), (3440, 2610), 7), ((3300, 2085), (3300, 2140), 7)]; ba += [(2580, 2115, 1.57, 1), (2740, 2112, 1.57, 1.1), (1090, 2112, 1.57, 1), (800, 2420, 3, 1.5), (1700, 2350, 3.1, 1.4), (2300, 2480, .05, 1.3), (300, 2350, .1, 1.4), (1900, 1880, 1.3, 1.2), (2060, 1960, 1.9, 1.2), (2950, 2300, .1, 1), (4000, 2330, 3.1, 1.1)]
    CZ = O('1330,2045 1445,2085'); PU = [((3570, 2062), (3570, 2310)), ((3570, 2420), (3570, 2690))]
    for s in (True, False):
        for p, z, w in mu: muelle(q, p, z, w, s)
        for b in ba: barco(q, *b, sombra=s)
        barco(q, 2352, 1890, 1.1, 2.6, sombra=s)
        if s: puente(q, *CZ, 10, True); [puente(q, a, b, 21, True) for a, b in PU]; q.aplica(.38)
    cad = np.array(spline(O('1580,2110 1880,2150 2200,2140 2455,2085'), 7))
    for z in cad[::1]: q.poly(circ(*z, 2.6), hexc('#2f3436')); q.poly(circ(z[0] - .5, z[1] - .6, 1.6), hexc('#8f989c'))
    CA = lambda c, a, b: [(c[0] - a, c[1] - b), (c[0] + a, c[1] - b), (c[0] + a, c[1] + b), (c[0] - a, c[1] + b), (c[0] - a, c[1] - b)]
    TM = [(1505 + 46 * np.cos(t), 2098 + 42 * np.sin(t)) for t in np.arange(5) * 2 * np.pi / 5 - 1.57]; TR = [(3570 + i * 52, 2362 + j * 38) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; REC = [(CA((1890, 830), 124, 80), 7), (CA((1980, 640), 86, 53), 8), (TM + TM[:1], 9), (TR + TR[:1], 10)]
    ED = [(1890, 806, 74, 22, 0, '#4f7398'), (1890, 838, 24, 40, 0, '#557aa0'), (1832, 838, 16, 34, 0, '#5f84a8'), (1948, 838, 16, 34, 0, '#5f84a8'), (1930, 620, 26, 13, 0, '#6a7480'), (2030, 620, 26, 13, 0, '#6a7480'), (1925, 664, 20, 11, 0, '#7a5a48'), (2030, 664, 24, 11, 0, '#7a5a48'), (2140, 1062, 66, 24, 0, '#b07a34'), (2110, 1062, 18, 40, 0, '#a06c2c'), (2172, 1062, 18, 40, 0, '#a06c2c'), (1300, 858, 34, 18, 0, '#5f7a94'), (1280, 872, 12, 18, 0, '#6f8aa2')]
    TO = [(1816, 806, 13, '#c8a040'), (1964, 806, 13, '#c8a040'), (1890, 772, 11, '#c8a040'), (2110, 1022, 9, '#d8b050'), (2172, 1022, 9, '#d8b050'), (2140, 1062, 14, '#d8b050'), (1505, 2098, 18, '#4a5a68')] + [(x, y, 13, '#4a5a68') for x, y in TM] + [(x, y, 15, '#6a3430') for x, y in TR] + [(3570, 2362, 17, '#6a3430')]
    PG = [(2010, 498, 0), (1560, 540, -9), (1900, 1196, 0), (3022, 1470, 75), (3084, 1810, 86)]; WL = [MO, ME[1:] if 0 else ME]; TA = torres_de([ALTA], PG, 230)
    TI = []  # casas y tiendas sobre el puente
    for (x, a), (_, b) in PU:
        for y in np.arange(a + 14, b - 8, 21):
            for s in (-1, 1):
                if rn.random() < .86: TI.append((x + s * 15, y, 9.5, 8, 0, 'cha'))
    es_cal = lambda c: c[5] == 'cal'; cs, cc = [c for c in casas if not es_cal(c)], [c for c in casas if es_cal(c)]
    sombra_casas(q, casas, 8, 16); murallas(q, WL, PG, True); muros_barrio(q, [ALTA], ab, 9, True); muros_barrio(q, [CAL], ab, 7, True); [q.som(circ(x, y, 9), 20) for x, y in TA]
    for p, w in REC: muro(q, p, w, True)
    for e in ED: q.som(rect(*e[:5])[:4], 20)
    for x, y, r, c in TO: q.som(circ(x, y, r), 42)
    for s in sites:
        if s['e']: singular(q, s, True)
    for x, y, a in gr_: q.som(rect(x, y, 9, 2, a)[:4], 18)
    vy, vx = np.nonzero(verde[::6, ::6]); id_ = rn.permutation(len(vx))[:1300]; ar = [(vx[i] * 6 + rn.uniform(-2, 2), vy[i] * 6 + rn.uniform(-2, 2), rn.uniform(5, 8.5)) for i in id_ if vy[i] * 6 < 1500 and vx[i] * 6 < 2800]; ar += [(1890 + i * 112, y, 8) for i in (-1, 1) for y in range(770, 900, 22)] + [(1800 + i * 22, 898, 7) for i in range(9) if abs(i - 4) > 1]
    arboles(q, ar, True); q.aplica(.46); dibuja_casas(q, cs, PAL); dibuja_azoteas(q, cc, PAL)
    puente(q, *CZ, 10); [puente(q, a, b, 21) for a, b in PU]
    for x, y, w, h, a, b in TI: q.som(rect(x, y, w, h, a)[:4], 7)
    q.aplica(.4); dibuja_casas(q, TI, PAL)
    murallas(q, WL, PG, False, '#a04a34'); muros_barrio(q, [ALTA], ab, 9); murallas(q, [], PG, False, '#a04a34'); [cono(q, x, y, 9.5, hexc('#a04a34')) for x, y in TA]; muros_barrio(q, [CAL], ab, 7); [cono(q, x, y, 10, hexc('#e2cda4'), True) for x, y in CAL]
    for p, w in REC: muro(q, p, w)
    for x, y, a, b, t, c in ED: techo(q, x, y, a, b, t, hexc(c), .3)
    for x, y, r, c in TO: cono(q, x, y, r + 3, hexc('#c4beb0')); cono(q, x, y, r - 1, hexc(c), c in ('#d8b050',))
    arboles(q, ar); puestos(q, 2435, 828, 108, 44, 95); puestos(q, 3240, 1450, 32, 28, 16)
    # estatuas de la Puerta del Basilisco y grúas de Gond
    for i in range(5):
        for s in (-1, 1): x, y = 2895 + i * 24, 1478 - i * 1 + s * 17; q.poly(rect(x, y, 4, 4, 0)[:4], hexc('#5f5c54')); q.poly(circ(x - .5, y - .5, 2.8), hexc('#c9c6bc'))
    for x, y, a in gr_: q.poly(rect(x, y, 5, 5, a)[:4], hexc('#5a4030')); q.poly(rect(x + 9 * np.cos(a), y + 9 * np.sin(a), 13, 1.5, a)[:4], hexc('#8a5a34')); q.poly(circ(x + 21 * np.cos(a), y + 21 * np.sin(a), 1.9), hexc('#d8b050'))
    B = Brillo(W, H)
    for i in range(7): q.poly(circ(2352 + rn.uniform(-26, 26) * .6, 1890 + rn.uniform(-34, 34), 1.8), hexc('#ffd070'))
    B.pon(2352, 1890, 30, '#ffb050', .35)
    for s in sites:
        if s['e']: singular(q, s, False)
    B.aplica(im); return guardar(im, 'pb')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['puerta-de-baldur']['niv'] if 'datos' in sys.argv else main()
    registrar('puerta-de-baldur', 'pb', sites, calles, dict(n='Puerta de Baldur', W=W, H=H, KM=.00065, dir='pb', niv=niv, umb=[0, 0, .3, .45, .7]))
