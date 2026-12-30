import sys
from motor import *
W, H = 2400, 2100
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('bryn.txt'); CX, CY, RA = 1200, 1060, 580
anillo = lambda r, a=0, b=360, n=40: [(CX + r * np.cos(np.deg2rad(t)), CY + r * np.sin(np.deg2rad(t))) for t in np.linspace(a, b, n)]
calles = [('a', 'Calle Mayor del Norte', 'North road', O('1200,490 1185,650 1205,820 1200,1060'), 'De la Puerta del Norte a la Plaza del Mercado.'), ('a', 'Calle de las Caravanas', 'Caravan road', O('1200,1060 1190,1250 1160,1420 1190,1630'), 'La recorren los carros que llegan del sur.'), ('a', 'Calle del Este', 'East road', O('1200,1060 1400,1050 1600,1070 1770,1060'), 'Continúa fuera de la muralla como Vía del Este.'),
          ('a', '', '', O('1200,1060 1010,1080 820,1060 660,1090'), '')] + [('b', '', '', anillo(255), ''), ('b', '', '', anillo(420), ''), ('b', '', '', O('1040,860 900,740 800,680'), ''), ('b', '', '', O('1360,860 1480,730 1560,680'), ''), ('b', '', '', O('1370,1250 1500,1380 1580,1460'), ''), ('b', '', '', O('1030,1250 900,1380 830,1450'), '')]
PU = [(1200, 478, 0), (1782, 1060, 90), (1190, 1642, 0)]
PAL = dict(m=['#e8eef1', '#8a5f42', '#dfe7eb', '#7a5a48', '#f0f4f6', '#946a48', '#a07048'])
caminos = [(O('1200,470 1190,330 1080,180 900,60 780,-60'), 20), (O('1790,1060 1960,1050 2150,1090 2460,1070'), 20), (O('1190,1650 1200,1780 1140,1920 1160,2160'), 22), (O('1960,1050 2020,900 2150,760'), 9)]
bosques = [(O('150,300 260,420'), 110), (O('250,1700 420,1820'), 130), (O('2100,1600 2220,1780'), 130), (O('2200,250 2280,420'), 90), (O('180,1050 220,1160'), 80), (O('1620,1900 1760,1940'), 70)]


def main():
    R.noises(); Z = lambda: np.zeros((H, W), np.uint8); st, plaza, esp, ro, bo, col, mt = (Z() for _ in range(7))
    ur = P.mask([anillo(RA - 26)], False)
    for c, *_, p, d in calles: P.linea(st, p, 24 if c == 'a' else 15)
    cv2.ellipse(plaza, (CX, CY), (96, 76), 0, 0, 360, 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 36, 1, -1)
    cv2.rectangle(esp, (1060, 1560), (1150, 1610), 1, -1)
    casas, _ = trama(ur, st, plaza, esp, lambda x, y: 'm', dict(m=(17, 31, 15, 25, .2, 10500)))
    for p, w in caminos: P.linea(ro, p, w)
    for p, w in bosques: P.linea(bo, p, w)
    cv2.circle(col, (CX, CY), RA + 26, 1, -1); cv2.ellipse(col, (1730, 430), (90, 60), 20, 0, 360, 1, -1); cv2.circle(mt, (1730, 430), 26, 1, -1)
    F = dict(ur=sdf(ur), st=sdf(st), plaza=sdf(plaza), bo=sdf(bo), ro=sdf(ro), col=sdf(col), mt=sdf(mt))
    im = P.pintar(F, suelo_superficie(F, '#b3b27c', .9, False)); q = V(im); MU = anillo(RA, n=160)
    car = [(1130, 1720, 1.4), (1236, 1760, 1.7), (1100, 1830, 1.2), (1180, 1880, 1.5), (1240, 380, 1.4), (1900, 1075, .1), (2060, 1050, 0)] + [(1075 + i * 22, 1585, 1.57) for i in range(4)]
    sombra_casas(q, casas); empalizada(q, MU, PU, True)
    for s in sites:
        if s['e']: singular(q, s, True)
    for x, y, a in car: q.som(rect(x, y, 12, 6, a)[:4], 7)
    q.aplica(.44); dibuja_casas(q, casas, PAL); empalizada(q, MU, PU); puestos(q, CX, CY, 78, 58, 64)
    for x, y, a in car: q.poly(rect(x, y, 13, 6.5, a)[:4], hexc('#4a3322')); q.poly(rect(x, y, 11, 5.5, a)[:4], hexc(['#e8e0cc', '#c8b48c', '#b06a4a'][rng.integers(3)]))
    for s in sites:
        if s['e']: singular(q, s, False)
    return guardar(im, 'bs')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['bryn-shander']['niv'] if 'datos' in sys.argv else main()
    registrar('bryn-shander', 'bs', sites, calles, dict(n='Bryn Shander', W=W, H=H, KM=.0006, dir='bs', niv=niv, umb=[0, 0, .3, .45, .7], sup='diez-ciudades'))
