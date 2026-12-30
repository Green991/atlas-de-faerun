import sys
from motor import *
W, H = 3600, 2900
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('luskan.txt')
agua = O('-120,-120 1360,-120 1385,250 1425,480 1440,640 1478,800 1530,905 1660,985 1900,1045 2200,1085 2500,1060 2900,1000 3300,940 3720,900 3720,1100 3300,1140 2900,1200 2500,1262 2250,1370 2050,1432 1850,1515 1650,1580 1490,1640 1385,1740 1335,1900 1400,2050 1370,2200 1255,2340 1230,2600 1170,3020 -120,3020')
islas = dict(alfanje=O('1085,1080 1160,1050 1230,1090 1265,1180 1245,1270 1270,1340 1290,1440 1250,1520 1180,1530 1130,1460 1140,1370 1120,1290 1070,1190'), cerca=O('1520,1260 1600,1190 1740,1175 1860,1225 1890,1310 1830,1385 1700,1420 1570,1390 1505,1330'), sangre=O('1950,1230 2010,1185 2110,1180 2185,1225 2170,1290 2080,1320 1990,1300'), colmillo=O('1290,930 1330,890 1385,910 1380,970 1325,985'), brazo=O('1070,540 1130,520 1165,600 1160,720 1140,800 1085,790 1070,680'))
MS = O('1345,2235 1420,2345 1560,2450 1800,2540 2100,2560 2392,2462 2610,2270 2740,2030 2795,1750 2790,1450 2735,1240')
MN = O('1455,500 1700,430 2050,400 2400,420 2650,540 2760,760 2765,1005'); VEL = O('1455,500 1690,500 1710,880 1540,890')
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|Carrera de los Saqueadores|Reavers' Run|2392,2450 2300,2210 2190,2050 2050,1905|Calle ancha que sube desde la Puerta Sur hasta el mercado.
a|Calle del Sol Poniente|Setting Sun Street|1850,1650 2100,1670 2300,1690 2500,1690 2770,1640|Una de las pocas calles por las que se puede pasear de día.
a|Calle de la Media Luna|Half Moon Street|1540,1680 1490,1800 1480,1930 1500,2080 1480,2240|Última calle antes de los muelles. Tabernas, marineros y navajas.
b|Calle de Aldever|Aldever's Street|2190,2050 2400,2030 2600,2060 2720,2020|Pasa ante el Salón de los Guerreros.
b|Callejón de las Ratas|Rat Alley|1500,2140 1640,2200 1800,2260 1960,2330|El nombre avisa.
a|||2760,1225 2700,1420 2640,1690 2610,1900 2450,2110 2300,2210|
a|||2400,1290 2380,1480 2300,1690 2180,1880 2050,1905|
a|||2060,1430 2040,1560 2060,1670 2050,1905 2030,2130 2060,2360|
b|||1730,1570 1800,1640 1850,1650 1880,1790 1950,1880|
b|||2700,1420 2540,1440 2380,1480 2040,1560|
b|||1490,1800 1650,1800 1880,1810|
b|||2500,1690 2480,1880 2400,2030|
b|||2030,2130 1800,2130 1690,2170|
b|||2300,2210 2180,2260 2050,2260|
b|||1640,2200 1630,2330 1700,2470|
b|||2060,2360 1850,2420 1700,2470|
b|||2180,2260 2200,2400 2180,2510|
a|||2765,1000 2620,900 2400,940 2060,960 1800,900 1720,780|
a|||2400,940 2330,760 2060,660 1740,640|
b|||2060,960 2060,660 2050,410|
b|||2330,760 2340,440|
b|||2620,900 2660,740 2640,560|
b|||1740,640 1800,540 2050,520 2340,540|
a|||2400,1070 2400,940|
a|||2050,1070 2060,960|'''.splitlines())]
PAL = dict(sur=['#6f6a70', '#7d6a5a', '#5f6872', '#86705c', '#6a5a50', '#7a7c80'], pobre=['#6d5a4a', '#5f5550', '#7a6450', '#655f5c', '#584a40'], norte=['#5f6872', '#707880', '#6a5f58', '#7f7568'])
CER, OAK, WIN, MIR = (1790, 1930), (1625, 2090), (2560, 2000), (2480, 700)


def main():
    R.noises(); Z = lambda: np.zeros((H, W), np.uint8); yy, xx = np.mgrid[0:H, 0:W]; ag = P.mask([agua]); isl = P.mask(list(islas.values())); land = 1 - (ag & (1 - isl))
    us = P.mask([MS + O('2500,1262 2250,1370 2050,1432 1850,1515 1650,1580 1490,1640 1385,1740 1335,1900 1400,2050 1370,2200')]); un = P.mask([MN + O('2500,1060 2200,1085 1900,1045 1660,985 1530,905 1478,800 1440,640')]); k = lambda n: np.ones((n, n), np.uint8)
    ur = cv2.erode((us | un), k(33)) & cv2.erode(land, k(21)); ur &= 1 - cv2.dilate(P.mask([VEL]), k(9)); st, plaza, esp, ro, bo, mt, fa, gra, lodo = (Z() for _ in range(9))
    for c, *_, p, d in calles: P.linea(st, p, 24 if c == 'a' else 13)
    cv2.ellipse(plaza, (2050, 1905), (84, 66), 0, 0, 360, 1, -1); cv2.circle(plaza, (2165, 1830), 50, 1, -1); P.linea(plaza, O('2050,1905 2165,1830'), 60)
    ill = P.mask([O('1560,1650 1650,1610 1760,1640 1780,1720 1700,1765 1590,1750')]); esp |= cv2.dilate(ill, k(9))
    for (x, y), a, b in ((CER, 118, 102), (OAK, 84, 72), (WIN, 74, 66), (MIR, 128, 104)): cv2.rectangle(esp, (x - a, y - b), (x + a, y + b), 1, -1); cv2.rectangle(gra, (x - a + 8, y - b + 8), (x + a - 8, y + b - 8), 1 if x != 2480 else 0, -1)
    for x, y in ((2130, 830), (2250, 1640)): cv2.circle(esp, (x, y), 42, 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 36, 1, -1)
    st &= 1 - gra; gra &= 1; cv2.rectangle(plaza, (MIR[0] - 118, MIR[1] - 94), (MIR[0] + 118, MIR[1] + 94), 1, -1)
    casas, verde = trama(ur, st, plaza, esp, lambda x, y: 'norte' if y < 1120 else 'pobre' if y > 2060 or x < 1700 else 'sur', dict(sur=(14, 26, 13, 23, .1, 9000), pobre=(11, 20, 11, 18, .05, 6500), norte=(26, 50, 18, 30, .2, 19000)))
    for p, w in ((O('2392,2470 2480,2640 2600,2760 2680,2980'), 20), (O('2775,1000 2950,900 3200,820 3680,760'), 18), (O('1700,425 1600,340 1450,320'), 11), (O('2050,395 2100,250 2060,-60'), 13)): P.linea(ro, p, w)
    for p, w in ((O('2700,120 3000,200 3400,160'), 220), (O('1750,140 1900,190'), 100), (O('3050,1500 3150,1800 3080,2100'), 190), (O('3400,1350 3480,1500'), 120), (O('2950,2500 3250,2650'), 170), (O('1550,2700 1800,2780'), 130), (O('3350,2050 3450,2250'), 120), (O('3000,620 3120,560'), 90)): P.linea(bo, p, w)
    for p in ('2900,1290 3080,1270 3100,1400 2920,1420', '2850,2240 3020,2200 3060,2380 2880,2420', '2160,2680 2380,2660 2400,2820 2180,2840', '2950,980 3180,950 3190,860 2960,890'): cv2.fillPoly(fa, [np.array(O(p), np.int32)], 1)
    for p, w in ((O('1330,935 1340,940'), 60), (O('1118,570 1115,740'), 52), (O('1150,1080 1160,1200'), 96), (O('1200,1420 1215,1480'), 92), (O('1100,1130 1110,1220'), 40)): P.linea(mt, p, w)
    P.linea(lodo, O('1385,1760 1350,1900 1415,2050 1390,2190'), 52); P.linea(lodo, O('1200,1290 1215,1370'), 70); P.linea(lodo, O('1420,400 1395,250'), 40)
    urb_ = ur | cv2.erode(P.mask([VEL]), k(13)) & land
    F = dict(land=sdf(land), ur=sdf(urb_), st=sdf(st), plaza=sdf(plaza), ro=sdf(ro), bo=sdf(bo), fa=sdf(fa), mt=sdf(mt), gra=sdf(gra), park=sdf(verde), lodo=sdf(lodo)); im = P.pintar(F, suelo_superficie(F, '#97a76c')); q = V(im); rn = np.random.default_rng(12)
    PN, PS = [(2768, 1000, 0)], [(2392, 2462, -28)]
    mu = [((1470, y), (1350 - i % 2 * 20, y), 9) for i, y in enumerate((560, 640, 720, 800))] + [((1350, y), (1240 - i % 3 * 22, y + 6), 8) for i, y in enumerate(range(1840, 2200, 52))] + [((1405, y), (1310, y), 7) for y in (260, 330, 400)] + [((x, 1620 - (x - 1500) * .3), (x - 14, 1560 - (x - 1500) * .3), 7) for x in (1530, 1590)] + [((1560, 1400), (1530, 1450), 7), ((2105, 1190), (2115, 1140), 6), ((1240, 1330), (1310, 1345), 7), ((1900, 1040), (1892, 1090), 7), ((1800, 1010), (1790, 1062), 7), ((2280, 1078), (2280, 1130), 7)]
    ba = [(1395, 600, 0, 1.7), (1390, 680, 0, 1.6), (1395, 760, 0, 1.7)] + [(1275, y + 28, .05, 1.2 + (i % 3) * .2) for i, y in enumerate(range(1840, 2180, 52)) if i != 3] + [(1340, 296, 0, 1.3), (1345, 368, 3.1, 1.2), (900, 900, .6, 1.4), (760, 1350, 2.4, 1.6), (560, 2100, .3, 1.5), (880, 2380, 1.2, 1.3), (400, 700, 2.9, 1.5), (1000, 1900, .1, 1.4), (2600, 1140, .1, .9), (3080, 1060, 3, .9), (1330, 1130, 1.9, .9)]
    romp = O('1345,2235 1240,2220 1150,2150 1120,2050'); PT = [((2765, 1010), (2765, 1228)), ((2400, 1062), (2400, 1300)), ((2052, 1062), (2058, 1190)), ((2055, 1310), (2058, 1436)), ((1718, 1405), (1728, 1572)), ((1525, 1290), (1238, 1290))]
    for s in (True, False):
        for p, z, w in mu: muelle(q, p, z, w, s)
        for b in ba: barco(q, *b, sombra=s)
        if s: muro(q, romp, 13, True); [puente(q, a, b, 12, True) for a, b in PT]; q.aplica(.4)
    CA = lambda c, a, b: [(c[0] - a, c[1] - b), (c[0] + a, c[1] - b), (c[0] + a, c[1] + b), (c[0] - a, c[1] + b), (c[0] - a, c[1] - b)]
    REC = [(CA(CER, 112, 96), 7), (CA(OAK, 78, 66), 7), (CA(MIR, 122, 98), 9), (CA((1665, 1262), 66, 50), 8), (CA((2065, 1245), 70, 36), 7), (CA((1205, 1455), 36, 32), 6)]
    # edificios de los recintos: x, y, medio ancho, medio fondo, ángulo, color
    ED = [(1735, 1890, 32, 22, .1, '#6a5f68'), (1835, 1965, 34, 16, -.2, '#8a5a40'), (1835, 1935, 12, 20, -.2, '#80543c'), (1625, 2084, 36, 24, 0, '#5a6470'), (2430, 660, 42, 18, 0, '#5f7f8c'), (2535, 660, 34, 18, 0, '#6a8a94'), (2430, 745, 42, 18, 0, '#6a8a94'), (2540, 740, 18, 34, 0, '#5f7f8c'), (1665, 1262, 26, 22, 0, '#59606c'), (1780, 1280, 34, 13, .2, '#6f6a62'), (1590, 1335, 28, 12, -.3, '#6f6a62'), (1770, 1340, 26, 12, .1, '#7a6a5c'), (2030, 1238, 24, 11, 0, '#7a4a42'), (2085, 1238, 20, 11, 0, '#7a4a42'), (2060, 1264, 40, 8, 0, '#6a423c'), (1600, 540, 52, 16, 0, '#7f8a92'), (1650, 640, 16, 46, 0, '#7f8a92'), (1590, 830, 46, 15, .1, '#7f8a92'), (1530, 640, 24, 14, 0, '#6f7a82'), (1530, 740, 24, 14, 0, '#6f7a82'), (1475, 350, 26, 12, .3, '#7d6a58'), (1500, 285, 20, 11, -.2, '#6d5a4a')]
    TO = [(1735, 1890, 13, '#5f5a6a'), (1625, 2084, 14, '#4f5a68'), (1665, 1262, 19, '#46505e'), (2118, 1262, 12, '#6a3a34'), (2130, 830, 21, '#7a868e'), (2250, 1640, 21, '#7a868e')] + [(OAK[0] + i * 78, OAK[1] + j * 66, 9, '#4f5a68') for i in (-1, 1) for j in (-1, 1)] + [(MIR[0] + i * 122, MIR[1] + j * 98, 12, '#4f6f80') for i in (-1, 1) for j in (-1, 1)] + [(1665 + i * 66, 1262 + j * 50, 11, '#46505e') for i in (-1, 1) for j in (-1, 1)] + [(1205, 1455, 26, '#56606a'), (1120, 2050, 13, '#7a868e')] + [(x, y, 11, '#7a868e') for x, y in VEL[1:3]]
    sombra_casas(q, casas, 8, 15); murallas(q, [MS], PS, True); murallas(q, [MN], PN, True); muro(q, VEL[1:], 9, True); muro(q, O('1455,500 1690,500'), 9, True)
    for p, w in REC: muro(q, p, w, True)
    for x, y, a, b, t, c in ED: q.som(rect(x, y, a, b, t)[:4], 16)
    for x, y, r, c in TO: q.som(circ(x, y, r), 40 if r > 12 else 22)
    hx, hy = 1140, 1150; RA = [(a, 46, 13) for a in np.arange(4) * np.pi / 2 + .5] + [(a + .42, 30, 8) for a in np.arange(4) * np.pi / 2 + .5] + [(a - .36, 58, 6) for a in np.arange(4) * np.pi / 2 + .5] + [(a + .3, 60, 5.5) for a in np.arange(4) * np.pi / 2 + .5]
    q.som(circ(hx, hy, 24), 150); [q.som(circ(hx + np.cos(a) * d, hy + np.sin(a) * d, r), 115) for a, d, r in RA]
    for s in sites:
        if s['e']: singular(q, s, True)
    ar = [(OAK[0] + 58 * np.cos(t), OAK[1] + 48 * np.sin(t), 11) for t in np.arange(10) * .628 + .2] + [(CER[0] + rn.uniform(-100, 100), CER[1] + rn.uniform(-84, 84), rn.uniform(6, 11)) for _ in range(46)]; ar = [a for a in ar if all(abs(a[0] - e[0]) > e[2] + 8 or abs(a[1] - e[1]) > e[3] + 8 for e in ED[:4])]; arboles(q, ar, True)
    # Illusk: muros caídos y columnas
    iy, ix = np.nonzero(cv2.erode(ill, k(21))[::10, ::10]); IL = [(x * 10 + rn.uniform(-4, 4), y * 10 + rn.uniform(-4, 4), rn.uniform(3, 13), rn.uniform(2, 3.6), rn.choice([.2, 1.77]) + rn.uniform(-.1, .1)) for x, y in zip(ix, iy) if rn.random() < .5]
    for r in IL: q.som(rect(*r)[:4], 7)
    AR = [(WIN[0] + 52 * np.cos(t), WIN[1] + 44 * np.sin(t)) for t in np.arange(12) * np.pi / 6]; [q.som(circ(x, y, 5), 20) for x, y in AR]
    for dx in (-1, 1): q.som(rect(2165 + dx * 20, 1830, 3, 24, 0)[:4], 9)
    q.aplica(.48)
    dibuja_casas(q, casas, PAL)
    for a, b in PT: puente(q, a, b, 12)
    muro(q, romp, 13); murallas(q, [MS], PS, False, '#59626e'); murallas(q, [MN], PN, False, '#59626e'); muro(q, VEL[1:], 9); muro(q, O('1455,500 1690,500'), 9)
    for a in (-1, 1): cono(q, 2392 + a * 27 * np.cos(-.49), 2462 + a * 27 * np.sin(-.49), 22, hexc('#4a525e'))
    for p, w in REC: muro(q, p, w)
    for x, y, a, b, t, c in ED: techo(q, x, y, a, b, t, hexc(c), .3)
    arboles(q, ar, TONOS=('#3f7038', '#548544', '#6a8a3c'))
    for x, y, r, c in TO: cono(q, x, y, r + 3, hexc('#b4b2ac')); cono(q, x, y, r - 1, hexc(c))
    for r in IL: q.poly(rect(*r)[:4], hexc('#5f5c54')); q.poly(rect(r[0] - .8, r[1] - .8, r[2] - .8, r[3] - .9, r[4])[:4], hexc('#aaa698') * rn.uniform(.85, 1.1))
    q.poly(circ(*WIN, 56), hexc('#c8d4dc')); q.poly(circ(*WIN, 52), hexc('#e8f0f5')); q.poly(circ(*WIN, 14), hexc('#8fb8d0')); q.poly(circ(*WIN, 10), hexc('#d8f0fa'))
    for x, y in AR: q.poly(circ(x, y, 6), hexc('#9fb2c0')); q.poly(circ(x - .7, y - .7, 4.6), hexc('#fbfdff'))
    q.poly(rect(2165, 1830, 28, 20, 0)[:4], hexc('#4a3626')); q.poly(rect(2165, 1830, 26, 18, 0)[:4], hexc('#8a6644')); [q.poly(rect(2165, 1830 + i, 26, .4, 0)[:4], hexc('#5c4330')) for i in range(-15, 17, 5)]; [q.poly(rect(2165 + i, 1826, 2, 9, 0)[:4], hexc('#3a2a20')) for i in (-15, 0, 15)]; [q.poly(circ(2165 + rn.uniform(-14, 14), 1830 + rn.uniform(-10, 10), 1.6), hexc('#8f1f1c')) for _ in range(9)]
    puestos(q, 2050, 1905, 66, 50, 52)
    # Torre Arcana: tronco y cuatro ramas
    P0 = hexc('#8f97a0')
    for a, d, r in RA:
        x, y = hx + np.cos(a) * d, hy + np.sin(a) * d; v = np.array([-np.sin(a), np.cos(a)]); q.poly([np.array([hx, hy]) + v * r * 1.0, np.array([x, y]) + v * r * .7, np.array([x, y]) - v * r * .7, np.array([hx, hy]) - v * r * 1.0], P0 * (.8 + .22 * np.dot([np.cos(a), np.sin(a)], LUZ)))
    for a, d, r in RA: cono(q, hx + np.cos(a) * d, hy + np.sin(a) * d, r + 1.5, hexc('#c4ccd2')); cono(q, hx + np.cos(a) * d, hy + np.sin(a) * d, r * .72, hexc('#5a5f9c'))
    cono(q, hx, hy, 26, hexc('#c4ccd2')); cono(q, hx, hy, 18, hexc('#4f5494')); B = Brillo(W, H); [B.pon(hx + np.cos(a) * d, hy + np.sin(a) * d, 7, '#8f7cff', .5) for a, d, r in RA]; B.pon(hx, hy, 14, '#8f7cff', .6)
    for s in sites:
        if s['e']: singular(q, s, False)
    B.aplica(im); return guardar(im, 'lk')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['luskan']['niv'] if 'datos' in sys.argv else main()
    registrar('luskan', 'lk', sites, calles, dict(n='Luskan', W=W, H=H, KM=.0006, dir='lk', niv=niv, umb=[0, 0, .3, .45, .7]))
