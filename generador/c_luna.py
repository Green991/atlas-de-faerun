import sys
from motor import *
W, H = 3600, 3100
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('luna.txt'); CX, CY, RN = 1860, 1760, 1248
arco = lambda r, a, b, cy=CY, ry=None, n=46: [(CX + r * np.cos(np.deg2rad(t)), cy - (ry or r) * np.sin(np.deg2rad(t))) for t in np.linspace(a, b, n)]
NOR, SUR = arco(RN, 180, 0), arco(1010, 180, 360, 2040, 760)
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|Camino del Páramo|Moor road|690,1350 900,1370 1230,1390 1480,1350 1880,1330|Une la Puerta del Páramo con el Mercado.
a|Camino de los Templos|Temple road|1940,800 2180,820 2420,1030 2560,1230 2740,1560 2950,1625 3070,1600|Sube desde la Plaza de Sundabar entre santuarios de media docena de dioses.
a|Vía de las Escuelas|College way|900,2160 1250,2170 1750,2160 2250,2165 2800,2150|Avenida principal de la Orilla Sur, donde se cruzan aprendices de todas las escuelas.
a|||1755,1740 1740,1560 1880,1440|
a|||1755,2040 1750,2160 1745,2450 1750,2790|
a|||760,1690 1200,1700 1755,1700 2300,1700 2900,1710|
b|||1000,2080 1755,2075 2700,2075|
b|||1230,1390 1180,1240 1090,1080 1060,960|
b|||1480,1350 1450,1500 1440,1700|
b|||900,1370 890,1540 880,1690|
b|||1220,1390 1190,1560 1200,1700|
b|||2360,980 2290,1240 2240,1480 2230,1700|
b|||1905,1240 2110,1250 2290,1240 2560,1230|
b|||1890,1500 2240,1510 2720,1520|
b|||2560,1230 2700,1180 2900,1130|
b|||2650,1700 2630,1560 2510,1400 2560,1230|
b|||1250,2170 1240,2400 1330,2590|
b|||2250,2165 2260,2420 2180,2650|
b|||1180,2440 1500,2430 1745,2450 2030,2450 2400,2430 2560,2400|
b|||1430,2660 1750,2640 2100,2670|
b|||2600,2160 2590,2380|
b|||1590,1700 1600,1520 1600,1350|'''.splitlines())]
calles += [('a', '', '', arco(640, 176, 92), ''), ('b', '', '', arco(930, 172, 91), ''), ('b', '', '', arco(1000, 86, 28), '')]
MER = O('1960,520 1945,800 1930,1130 1905,1450 1895,1735'); PAL_ = (2860, 1330)
PAL = dict(a=['#7f9cb4', '#93a9bc', '#6f8aa6', '#a9b8c4', '#7fa39a', '#9a93b4', '#b8aa94'], b=['#8aa4b8', '#a8968a', '#94a8a0', '#a38f7a', '#7f98ac', '#b09a80'], c=['#6f8fb0', '#8fa8c0', '#a4a0c4', '#b4c2cc', '#7f9fb4'])


def main():
    R.noises(); Z = lambda: np.zeros((H, W), np.uint8); a = Z(); P.linea(a, O('3680,1930 3300,1900 2900,1880 2400,1890 1755,1893 1200,1890 800,1900 400,1960 -80,2080'), 240); P.linea(a, O('800,1890 2900,1885'), 285, sm=False); land = 1 - a
    un = P.mask([NOR], False) & (np.arange(H)[:, None] < 1735); us = P.mask([SUR], False) & (np.arange(H)[:, None] > 2050); ur = (cv2.erode((un | us).astype(np.uint8), np.ones((41, 41), np.uint8))); ur |= (un | us).astype(np.uint8) & land & ((np.arange(H)[:, None] > 1700) & (np.arange(H)[:, None] < 2090)).astype(np.uint8) & P.mask([O('640,1600 3080,1600 2840,2150 880,2150')], False)
    st, plaza, esp, ro, bo, mt, fa, gra = (Z() for _ in range(8))
    for c, *_, p, d in calles: P.linea(st, p, 24 if c == 'a' else 14)
    P.linea(plaza, MER, 74); cv2.ellipse(plaza, (2960, 1625), (54, 44), 0, 0, 360, 1, -1); cv2.circle(plaza, (1750, 2160), 46, 1, -1); cv2.circle(plaza, (1755, 1708), 34, 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 42 if s['e'][:4] in ('domo', 'vill', 'cruz') else 35, 1, -1)
    for c, r in (((1380, 1290), 58), ((1530, 2560), 78)): cv2.circle(esp, c, r, 1, -1)
    cv2.ellipse(esp, PAL_, (158, 150), 0, 0, 360, 1, -1); cv2.ellipse(gra, PAL_, (134, 128), 0, 0, 360, 1, -1); cv2.ellipse(gra, (2170, 1390), (78, 56), 0, 0, 360, 1, -1); cv2.ellipse(esp, (2170, 1390), (82, 60), 0, 0, 360, 1, -1); cv2.ellipse(gra, (2720, 2280), (60, 70), 0, 0, 360, 1, -1); cv2.ellipse(esp, (2720, 2280), (64, 74), 0, 0, 360, 1, -1); st &= 1 - gra
    casas, verde = trama(ur, st, plaza, esp, lambda x, y: 'b' if y > 1900 else 'c' if x > 2000 else 'a', dict(a=(15, 28, 14, 24, .2, 10500), b=(16, 30, 15, 26, .24, 12500), c=(20, 36, 18, 30, .34, 15000)))
    for p, w in ((O('681,1350 480,1330 260,1390 -60,1360'), 20), (O('1960,510 1970,360 1900,180 1930,-60'), 18), (O('3085,1600 3250,1560 3400,1600 3680,1560'), 20), (O('1750,2800 1760,2920 1820,3180'), 20)): P.linea(ro, p, w)
    for p, w in ((O('60,120 400,200 800,240 1200,160 1560,60'), 330), (O('150,520 420,620'), 260), (O('2350,140 2700,220'), 130), (O('3250,500 3450,700'), 170), (O('200,2500 420,2700'), 240), (O('3100,2650 3350,2820'), 220), (O('700,2700 820,2850'), 110)): P.linea(bo, p, w)
    for p in ('330,1480 540,1470 540,1680 340,1700', '3180,1150 3380,1130 3420,1330 3200,1360', '3190,1660 3420,1650 3420,1760 3200,1770', '1180,2860 1420,2880 1400,3040 1160,3030', '2050,2860 2330,2840 2350,3020 2080,3040', '420,1040 600,1000 580,1200 420,1230', '2560,2830 2760,2780 2820,2960 2620,3000'): cv2.fillPoly(fa, [np.array(O(p), np.int32)], 1)
    F = dict(land=sdf(land), ur=sdf(ur), st=sdf(st), plaza=sdf(plaza), ro=sdf(ro), bo=sdf(bo), fa=sdf(fa), gra=sdf(gra), park=sdf(verde)); im = P.pintar(F, suelo_superficie(F, '#a3c06a')); q = V(im); B = Brillo(W, H); rn = np.random.default_rng(6)
    PN, PS = [(681, 1350, 90), (1960, 516, 0), (3098, 1600, 90)], [(1750, 2800, 0)]
    mu = [((x, 1742), (x, 1800 + i % 2 * 14), 9) for i, x in enumerate(list(range(1860, 2330, 74)) + [1200, 1290, 1380])] + [((x, 2042), (x, 1985), 8) for x in (1330, 1430, 2100, 2200, 2300)]
    ba = [(1905, 1790, 1.57, 1), (2050, 1795, 1.57, 1.1), (2200, 1790, 1.57, .9), (1250, 1795, 1.57, .9), (1380 + 24, 1990, 1.57, .9), (2130, 1992, 1.57, .9), (2620, 1880, 3.1, 1.2), (1000, 1910, 3.2, 1.1), (3150, 1880, 3, .9)]
    for s in (True, False):
        for p, z, w in mu: muelle(q, p, z, w, s)
        for b in ba: barco(q, *b, sombra=s)
        if s: q.aplica(.36)
    sombra_casas(q, casas); mn, ms = NOR, SUR; murallas(q, [mn], PN, True); murallas(q, [ms], PS, True)
    vy, vx = np.nonzero(verde[::6, ::6]); id_ = rn.permutation(len(vx))[:1500]; ar = [(vx[i] * 6 + rn.uniform(-2, 2), vy[i] * 6 + rn.uniform(-2, 2), rn.uniform(5, 9)) for i in id_]
    ar += [(PAL_[0] + 122 * k * np.cos(t), PAL_[1] + 116 * k * np.sin(t), rn.uniform(5, 9)) for t, k in zip(rn.uniform(0, 6.28, 70), rn.uniform(.86, 1, 70))] + [(2170 + 68 * k * np.cos(t), 1390 + 46 * k * np.sin(t), rn.uniform(8, 13)) for t, k in zip(rn.uniform(0, 6.28, 34), rn.uniform(.1, 1, 34))] + [(2720 + 50 * k * np.cos(t), 2280 + 60 * k * np.sin(t), rn.uniform(8, 13)) for t, k in zip(rn.uniform(0, 6.28, 30), rn.uniform(.1, 1, 30))]
    ar += [(x + s * 47, y, 6.5) for s in (-1, 1) for x, y in zip(np.interp(np.arange(560, 1700, 38), [p[1] for p in MER], [p[0] for p in MER]), np.arange(560, 1700, 38))]
    arboles(q, ar, True); px, py = PAL_; REC = [(px + 144 * np.cos(t), py + 138 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 22)[:-1]]; muro(q, REC + REC[:1], 8, True)
    AG = [(0, 0, 25, 'azul', 95), (-58, -36, 15, 'blanco', 80), (58, -36, 15, 'blanco', 80), (-58, 40, 15, 'blanco', 80), (58, 40, 15, 'blanco', 80), (0, -66, 10, 'azul', 50), (0, 68, 10, 'azul', 50)]
    q.som(rect(px, py, 62, 40, 0)[:4], 26)
    for dx, dy, r, c, h in AG: q.som(circ(px + dx, py + dy, r * .8), h)
    for s in sites:
        if s['e']: singular(q, s, True)
    q.som(circ(1380, 1290, 30), 26); [q.som(rect(1530 + dx, 2560 + dy, w, h, 0)[:4], 9) for dx, dy, w, h in ((-40, -42, 30, 10), (42, -38, 26, 10), (-44, 36, 28, 10), (40, 40, 30, 10))]
    q.aplica(.44); dibuja_casas(q, casas, PAL); murallas(q, [mn], PN, False, '#5f84a8'); murallas(q, [ms], PS, False, '#7a9c94')
    # recinto del Alto Palacio
    muro(q, REC + REC[:1], 8); [cono(q, *REC[i], 9, hexc('#5f84a8')) for i in range(0, 21, 3)]
    for w, h, c in ((70, 48, '#fbfbfa'), (66, 44, '#d4dbe2')): q.poly(rect(px, py, w, h, 0)[:4], hexc(c))
    for y in (-26, 26): techo(q, px, py + y, 60, 14, 0, hexc('#b9c8d8'), .4)
    for x in (-50, 50): techo(q, px + x, py, 34, 13, 1.571, hexc('#c4d2de'), .4)
    for dx, dy, r, c, h in AG: cono(q, px + dx, py + dy, r + 2, hexc('#fafafa')); cono(q, px + dx, py + dy, r - 1, hexc('#5a8fd0' if c == 'azul' else '#dfe8f2'))
    B.pon(px, py, 60, '#a8d0ff', .3)
    arboles(q, ar)
    # posada del roble, corrales, mercado
    for t in np.arange(8) * np.pi / 4: techo(q, 1380 + 34 * np.cos(t), 1290 + 34 * np.sin(t), 15, 9, t + 1.571, hexc('#b8843c'))
    arboles(q, [(1380, 1290, 29)], TONOS=('#b89a34',))
    for dx, dy, w, h in ((-40, -42, 30, 10), (42, -38, 26, 10), (-44, 36, 28, 10), (40, 40, 30, 10)): techo(q, 1530 + dx, 2560 + dy, w, h, 0, hexc('#9a7650'))
    for i in range(26): q.poly(circ(1530 + rn.uniform(-50, 50), 2560 + rn.uniform(-22, 22), 2.6), hexc(['#5a4030', '#8a6a4a', '#d8cbb8'][i % 3]))
    for y in np.arange(600, 1690, 55): puestos(q, np.interp(y, [p[1] for p in MER], [p[0] for p in MER]), y, 27, 24, 8)
    puestos(q, 2960, 1625, 38, 28, 16)
    for s in sites:
        if s['e']: singular(q, s, False)
    # Puente de la Luna
    x0 = 1755; ya, yb = 1735, 2052; L_ = lambda w: [(x0 - w, ya), (x0 + w, ya), (x0 + w, yb), (x0 - w, yb)]
    luz_magica(im, [(x + 16, y + 6) for x, y in L_(11)], '#0c3048', .3); luz_magica(im, L_(15), '#bfe4ff', .3); luz_magica(im, L_(10), '#e6f4ff', .42)
    for s in (-1, 1): luz_magica(im, [(x0 + s * 10 - 1, ya), (x0 + s * 10 + 1, ya), (x0 + s * 10 + 1, yb), (x0 + s * 10 - 1, yb)], '#ffffff', .75)
    for y in np.arange(ya + 8, yb, 12): luz_magica(im, [(x0 - 10, y), (x0 + 10, y), (x0 + 10, y + 1.2), (x0 - 10, y + 1.2)], '#ffffff', .6)
    for _ in range(70): q.poly(circ(x0 + rn.normal(0, 13), rn.uniform(ya, yb), rn.uniform(.6, 1.5)), hexc('#ffffff'))
    for y in np.arange(ya, yb, 30): B.pon(x0, y, 16, '#a8d8ff', .13)
    for y in (ya, yb):
        for s in (-1, 1): cono(q, x0 + s * 20, y, 9, hexc('#dfe8f2'))
    B.aplica(im); return guardar(im, 'lp')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['luna-plateada']['niv'] if 'datos' in sys.argv else main()
    registrar('luna-plateada', 'lp', sites, calles, dict(n='Luna Plateada', W=W, H=H, KM=.0007, dir='lp', niv=niv, umb=[0, 0, .3, .45, .7]))
