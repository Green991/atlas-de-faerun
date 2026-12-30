import sys
from motor import *
W, H = 4600, 2800
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('calimport.txt')
V_ = dict(t.split(':') for t in 'a0:330,980 a1:640,640 a2:900,500 a3:1600,430 a4:2190,350 a5:2790,330 a6:3060,400 a7:3480,520 a8:3900,760 a9:4220,1060 b0:850,1040 b1:1560,1085 b2:1640,1070 b3:2080,1100 b4:2260,1075 b5:2470,1060 b6:2650,1085 b7:2960,1060 b8:3030,1080 b9:3390,1040 b10:3440,1020 b11:3880,1090 c0:800,1660 c1:900,1640 c2:1340,1665 c3:1550,1650 c4:2090,1665 c5:2640,1640 c6:3030,1660 c7:3130,1650 c8:3390,1640 c9:3870,1660 d0:430,1760 d1:790,1870 d2:1340,1905 d3:3130,1900 d4:3850,1910 d5:4210,1850'.split())
BA = {k: [tuple(map(float, V_[v].split(','))) for v in vs.split()] for k, vs in dict(grilletes='a0 a1 a2 b0 c1 c0 d1 d0', fes='a2 a3 b2 b1 b0', comercio='a3 a4 b4 b3 b2', esmeralda='a4 a5 b5 b4', khanduq='a5 a6 b7 b6 b5', martillo='a6 a7 b10 b9 b8 b7', criptas='a7 a8 b11 b10', caravanas='a8 a9 d5 d4 c9 b11', palacio='b0 b1 c3 c2 c1', joyas='b1 b2 b3 c4 c3', gran='b3 b4 b5 b6 c5 c4', pluma='b6 b7 b8 c6 c5', magos='b8 b9 c8 c7 c6', artesanos='b9 b10 b11 c9 c8', armada='c0 c1 c2 d2 d1', muelles='c2 c3 c4 c5 c6 c7 d3 d2', gancho='c7 c8 c9 d4 d3').items()}
CLASE = dict(palacio='rico', joyas='rico', gran='rico', esmeralda='medio', pluma='medio', magos='medio', fes='medio', armada='medio')
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|Camino del Norte|North road|2500,330 2480,690 2450,1060 2380,1350 2350,1660 2340,1890|Entra desde el desierto por el Barrio Esmeralda y no para hasta el mar.
a|Vía de los Bajás|Pashas' way|400,1240 850,1230 1210,1160 1560,1240 2080,1250 2640,1260 3030,1240 3390,1230 3870,1240 4230,1300|Cruza la ciudad de oeste a este. Los nobles la recorren en palanquín.
a|El Muelle Largo|The long quay|820,1845 1340,1872 2300,1874 3130,1872 3840,1878|Paseo del puerto, entre fardos, redes y pregones en veinte idiomas.
a|||620,860 1250,740 1600,760 1940,790 2250,720 2480,690 2960,740 3440,780 3880,980|
b|||1250,470 1245,740 1240,1060 1210,1160|
a|||1920,400 1950,790 1850,1070 1830,1250 1810,1650 1820,1874|
b|||3230,440 3200,760 3200,1060 3210,1240 3210,1650 3230,1874|
a|||3690,640 3640,880 3640,1060 3620,1240 3620,1660 3640,1878|
b|||4050,900 4040,1270 4060,1560 4050,1860|
b|||620,860 600,1240 560,1520 560,1790|
b|||1600,760 1590,1070 1600,1240|
b|||2760,340 2720,720 2800,1070 2830,1250 2830,1650 2840,1874|
b|||340,1500 560,1520 850,1500|
b|||1560,1500 1820,1500 2080,1490 2360,1500 2640,1490 2830,1480 3210,1480 3620,1480 4060,1560|
b|||900,960 1240,930 1590,920 1900,940|
b|||2470,900 2750,900 3200,920 3640,900|
b|||1070,1660 1080,1860|'''.splitlines())]
ARE = [(1840, 620, 92, 70), (2085, 690, 74, 56)]; PALA = (1210, 1350)
mar = O('470,2900 540,2500 500,2200 560,2010 780,1905 1340,1925 2200,1920 3130,1920 3850,1930 4120,1910 4300,1960 4350,2200 4440,2500 4480,2900')
rio = O('4500,-80 4400,300 4340,700 4430,1100 4350,1500 4310,1980')
PAL = dict(pobre=['#d8bd8e', '#cbab7c', '#c49f70', '#dcc8a0', '#b99468'], medio=['#e2cda4', '#d8bf92', '#ead9b8', '#d0ae80'], rico=['#f0e6d0', '#e8d8bc', '#f4ecdc', '#e2cbb0'])


def main():
    R.noises(); Z = lambda: np.zeros((H, W), np.uint8); a = P.mask([mar]); P.linea(a, rio, 84); land = 1 - a; ur, st, plaza, esp, ro, bo, fe, fa, gra = (Z() for _ in range(9)); cla = np.zeros((H, W), np.uint8); IDS = ['pobre', 'medio', 'rico']
    for k, p in BA.items(): z = P.mask([p], False); ur |= cv2.erode(z, np.ones((25, 25), np.uint8)); cla[z > 0] = IDS.index(CLASE.get(k, 'pobre'))
    for c, *_, p, d in calles: P.linea(st, p, 26 if c == 'a' else 16)
    ab = st.copy()  # la ciudad no tiene muralla exterior completa: se abren algunos tramos
    for z in ('a0 a1', 'd0 a0', 'a6 a7', 'a8 a9 d5'): P.linea(ab, [tuple(map(float, V_[v].split(','))) for v in z.split()], 30, sm=False)
    st &= P.mask(list(BA.values()), False)
    for x, y, r in ((2560, 1010, 34), (1945, 790, 46), (2480, 690, 44), (1820, 1250, 40), (2740, 900, 34), (3640, 1240, 40), (560, 1520, 38), (4060, 1560, 52), (2340, 1850, 34)): cv2.circle(plaza, (x, y), r, 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 36, 1, -1)
    for x, y, i, j in ARE: cv2.ellipse(esp, (x, y), (i + 14, j + 14), 0, 0, 360, 1, -1)
    cv2.ellipse(esp, PALA, (235, 150), 0, 0, 360, 1, -1); cv2.ellipse(gra, PALA, (205, 122), 0, 0, 360, 1, -1); st &= 1 - gra
    tem = [dict(x=x, y=y, e='domo ' + c, k=2) for x, y, c in ((1050, 640, 'azul'), (1390, 620, 'oro'), (1420, 850, 'verde'), (1080, 860, 'blanco'), (1330, 990, 'cobre'))]; mag = [dict(x=x, y=y, e='torre ' + c, k=2) for x, y, c in ((3110, 1340, 'azul'), (3300, 1380, 'rojo'), (3120, 1560, 'verde'), (3310, 1570, 'oro'))]
    tum = [(x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)) for x in range(3510, 3870, 34) for y in range(640, 1040, 32)]
    for s in tem + mag: cv2.circle(esp, (s['x'], s['y']), 38, 1, -1)
    cr = cv2.erode(P.mask([BA['criptas']], False), np.ones((31, 31), np.uint8)); mt_ = [(x, y) for x, y in tum if cr[int(y), int(x)] and not cv2.dilate(st, np.ones((27, 27), np.uint8))[int(y), int(x)] and (x + y) % 3 < 2.2]
    ty = Z(); cv2.fillPoly(ty, [np.array(BA['criptas'], np.int32)], 1); esp |= ty
    casas, verde = trama(ur, st, plaza, esp, lambda x, y: IDS[cla[min(int(y), H - 1), min(int(x), W - 1)]], dict(pobre=(12, 23, 12, 21, .06, 7500), medio=(16, 30, 16, 27, .12, 11500), rico=(24, 42, 22, 36, .26, 17000)))
    for p, w in ((O('2500,340 2520,180 2440,-60'), 18), (O('4230,1300 4300,1290'), 14), (O('4500,1290 4680,1240'), 14), (O('400,1240 200,1180 -60,1200'), 16), (O('430,1700 300,2000 260,2400 200,2860'), 12), (O('4220,1080 4260,860 4240,500 4300,100 4290,-60'), 13)): P.linea(ro, p, w)
    P.linea(fe, rio, 330); cv2.ellipse(fe, (260, 2080), (70, 50), 0, 0, 360, 1, -1); cv2.ellipse(fe, (1000, 190), (60, 34), 0, 0, 360, 1, -1); w_ = Z(); cv2.ellipse(w_, (1000, 190), (30, 14), 0, 0, 360, 1, -1); land &= 1 - w_
    for p in ('4150,300 4260,280 4270,480 4160,500', '4470,520 4590,500 4590,720 4480,740', '4160,620 4250,600 4240,820 4170,800', '4500,900 4590,880 4590,1100 4520,1120', '4450,1420 4580,1400 4580,1620 4440,1640'): cv2.fillPoly(fa, [np.array(O(p), np.int32)], 1)
    for p, w in ((O('4300,200 4290,420'), 26), (O('4490,250 4470,430'), 30), (O('4480,1180 4460,1360'), 26), (O('4420,1720 4400,1880'), 40), (O('225,2070 290,2095'), 34), (O('960,172 1050,176'), 16)): P.linea(bo, p, w)
    F = dict(land=sdf(land), ur=sdf(P.mask(list(BA.values()), False)), st=sdf(st), plaza=sdf(plaza), ro=sdf(ro), bo=sdf(bo), fe=sdf(fe), fa=sdf(fa), gra=sdf(gra), park=sdf(verde))
    im = P.pintar(F, suelo_superficie(F, '#a9c06c', matas=False, arido=1.)); q = V(im); ro_ = np.random.default_rng(4)
    mu = [((x, 1900), (x + (i % 2) * 8, 2010 + (i % 3) * 22), 9) for i, x in enumerate(range(1400, 3100, 118))] + [((x, 1905), (x, 1985), 8) for x in (3200, 3290)] + [((x, 1885), (x, 2030), 11) for x in (860, 980, 1100, 1220)]
    ba = [(x + 26, 1962 + (i % 3) * 20, 1.57, 1.15) for i, x in enumerate(range(1400, 3100, 118)) if i % 4 != 2] + [(x + 28, 1965, 1.57, 1.7) for x in (860, 980, 1100, 1220)] + [(ro_.uniform(800, 4000), ro_.uniform(2130, 2380), ro_.uniform(0, 6), ro_.uniform(.9, 1.4)) for _ in range(20)]; ba = [b for b in ba if not (b[0] > 3300 and b[1] > 2260 and b[1] < 2500)] + [(2255, 2560, 1.2, 1.5), (1300, 2620, .3, 1.2), (3300, 2640, 2.8, 1.3), (700, 2560, .5, 1)]
    ob = [(3420, 1945, 1.57, 1.6), (3500, 1950, 1.57, 1.3), (3580, 1945, 1.57, 1.7), (3730, 1948, 1.57, 1.4), (3800, 1946, 1.57, 1.5)]; mal = [O('540,2330 760,2400 1200,2450 1700,2478 2130,2485'), O('2400,2485 2900,2470 3500,2430 4000,2360 4370,2280')]
    for s in (True, False):
        for p, z, w in mu: muelle(q, p, z, w, s)
        for x, *_ in ob: muelle(q, (x, 1900), (x, 1980), 20, s)
        for b in ba: barco(q, *b, sombra=s)
        for b in ob: barco(q, *b, sombra=s, obra=not s)
        if s: q.aplica(.35)
    for m in mal: muro(q, m, 15, True)
    MB = list(BA.values()); sombra_casas(q, casas, 7, 13); muros_barrio(q, MB, ab, 7, True); T = [tuple(map(float, v.split(','))) for v in V_.values()]
    for x, y in T: q.som(circ(x, y, 10), 20)
    for s in sites + tem + mag:
        if s.get('e'): singular(q, s, True)
    px, py = PALA; REC = [(px + 215 * np.cos(t), py + 132 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 24)[:-1]]; muro(q, REC + REC[:1], 11, True)
    for x, y, i, j in ARE: q.som([(x + i * np.cos(t), y + j * np.sin(t)) for t in np.linspace(0, 6.28, 30)], 32)
    CU = [(0, -6, 38, 'oro', 60), (-78, 2, 22, 'azul', 40), (78, 2, 22, 'azul', 40), (-40, 44, 15, 'verde', 30), (40, 44, 15, 'verde', 30), (-46, -44, 15, 'blanco', 30), (46, -44, 15, 'blanco', 30)]; AL = [(-112, -40), (112, -40), (-112, 44), (112, 44)]
    q.som(rect(px, py, 104, 40, 0)[:4], 22); q.som(rect(px, py, 56, 62, 0)[:4], 22)
    for dx, dy, r, c, h in CU: q.som(circ(px + dx, py + dy, r), h)
    for dx, dy in AL: q.som(circ(px + dx, py + dy, 7), 62)
    for x, y in mt_: q.som(rect(x, y, 9, 7, 0)[:4], 6)
    alta = [O('905,1500 1180,1525 1560,1410 1820,1375 2080,1370 2370,1375 2635,1370'), O('1820,1375 1835,1120'), O('2080,1370 2100,1640')]
    for p in alta:
        for z, y in zip(p[:-1], p[1:]): v = np.array(y) - z; q.som(rect(*((np.array(z) + y) / 2), np.hypot(*v) / 2, 6, np.arctan2(v[1], v[0]))[:4], 20)
    q.aplica(.46); dibuja_azoteas(q, casas, PAL)
    for m in mal: muro(q, m, 15)
    for x, y in ((2130, 2485), (2400, 2485)): cono(q, x, y, 26, hexc('#e8dcc0')); q.poly(circ(x, y, 7), hexc('#ff9a3c')); q.poly(circ(x, y, 3.5), hexc('#ffe9a0'))
    muros_barrio(q, MB, ab, 7)
    for x, y in T: cono(q, x, y, 10, hexc('#e6d3a8'), True)
    # tumbas
    for i, (x, y) in enumerate(mt_):
        if i % 7 == 0: cono(q, x, y, 9, hexc('#efe6d2'), True)
        else: q.poly(rect(x, y, 9, 7, 0)[:4], hexc('#b9a27c')); q.poly(rect(x - 1, y - 1, 7, 5, 0)[:4], hexc('#eadcc0'))
    # arenas
    for x, y, i, j in ARE:
        E_ = lambda k: [(x + i * k * np.cos(t), y + j * k * np.sin(t)) for t in np.linspace(0, 6.2832, 60)]
        for k, c in ((1.03, '#8f7650'), (1, '#efdfba'), (.94, '#c4a674'), (.86, '#e6d2a6'), (.78, '#bb9c6b'), (.7, '#dfc898'), (.62, '#b39362'), (.54, '#8a6d48'), (.5, '#e9cf96')): q.poly(E_(k), hexc(c))
        for t in np.linspace(0, 6.2832, 25)[:-1]: q.poly(rect(x + i * .77 * np.cos(t), y + j * .77 * np.sin(t), 20 * i / 92, 1.3, np.arctan2(j * np.sin(t), i * np.cos(t)))[:4], hexc('#8f7650'))
        for t in np.linspace(0, 6.2832, 17)[:-1]: q.poly(circ(x + i * 1.0 * np.cos(t), y + j * 1.0 * np.sin(t), 3), hexc('#b8433a'))
    # recinto del bajá
    for x, y, a_, b_ in ((-150, 30, 24, 12), (150, 30, 24, 12), (0, 88, 46, 9)): q.poly(rect(px + x, py + y, a_ + 3, b_ + 3, 0)[:4], hexc('#efe4c8')); q.poly(rect(px + x, py + y, a_, b_, 0)[:4], hexc('#58b4c4'))
    q.poly(rect(px, py, 106, 42, 0)[:4], hexc('#fbf4e2')); q.poly(rect(px, py, 102, 38, 0)[:4], hexc('#dccaa4')); q.poly(rect(px, py, 58, 64, 0)[:4], hexc('#fbf4e2')); q.poly(rect(px, py, 54, 60, 0)[:4], hexc('#e6d6b2'))
    for dx, dy, r, c, h in CU: cono(q, px + dx, py + dy, r, hexc(COL[c]), True)
    for dx, dy in AL: cono(q, px + dx, py + dy, 8, hexc('#d8a83c'))
    for _ in range(90):
        t = ro_.uniform(0, 6.28); k = ro_.uniform(.72, .95); x, y = px + 200 * k * np.cos(t), py + 118 * k * np.sin(t)
        if abs(x - px) > 122 or abs(y - py) > 72: g = ro_.uniform(3, 6); q.poly(circ(x + 1.5, y + 2, g), hexc('#5d7a3c')); q.poly(circ(x, y, g), hexc('#5f9a48') * ro_.uniform(.85, 1.2))
    muro(q, REC + REC[:1], 11); [cono(q, *REC[i], 13, hexc('#d8a83c'), True) for i in range(0, 23, 4)]
    for x, y, a_, b_, n in ((1945, 790, 36, 34, 26), (2480, 690, 36, 34, 24), (2740, 900, 26, 26, 16), (560, 1520, 30, 28, 18), (4060, 1560, 42, 40, 26), (2560, 1010, 24, 22, 9)): puestos(q, x, y, a_, b_, n)
    for s in sites + tem + mag:
        if s.get('e'): singular(q, s, False)
    for p in alta:
        for z, y in zip(p[:-1], p[1:]): v = np.array(y) - z; m = (np.array(z) + y) / 2; an = np.arctan2(v[1], v[0]); [q.poly(rect(*m, np.hypot(*v) / 2 + 3, w, an)[:4], hexc(c)) for w, c in ((6.5, '#a98f60'), (5.6, '#fbf1d8'), (3.6, '#e2cfa4'))]
        for z in p: cono(q, *z, 9, hexc('#4f9fb0'), True)
    return guardar(im, 'cl')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['calimport']['niv'] if 'datos' in sys.argv else main()
    registrar('calimport', 'cl', sites, calles, dict(n='Calimport', W=W, H=H, KM=.001, dir='cl', niv=niv, umb=[0, 0, .3, .45, .7]))
