import sys
from motor import *
W, H = 2600, 2000
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('carradoon.txt')
lago = O('2700,-100 2700,560 2520,640 2380,730 2300,800 2150,850 1980,860 1800,850 1690,865 1550,872 1400,868 1250,870 1080,862 930,866 800,850 700,838 600,800 520,720 470,600 440,450 470,300 540,170 640,60 700,-100')
isla = O('1130,400 1180,320 1290,275 1420,280 1530,330 1560,400 1510,470 1400,505 1290,510 1180,475')
muros = [O('712,872 684,960 683,1090 725,1260 850,1430 1030,1550 1260,1600 1500,1560 1690,1420 1782,1240 1796,1130 1798,1000 1775,868')]
puertas = [(683, 1090, 90), (1260, 1600, 0), (1796, 1130, 90)]
urb = O('735,905 900,900 1300,900 1740,898 1765,1000 1762,1130 1750,1225 1665,1395 1490,1530 1260,1568 1045,1520 875,1405 755,1245 715,1090 716,965')
urb2 = O('1175,400 1215,340 1300,308 1415,312 1505,350 1525,400 1490,445 1395,475 1295,480 1205,450')
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|Calle Vista del Lago|Lakeview Street|735,945 900,938 1100,935 1300,935 1500,936 1755,945|La calle más conocida de Carradoon. Recorre la orilla entre posadas, balcones y tiendas, con la Bragueta del Dragón a mitad de camino.
a|||1300,900 1290,1000 1278,1140 1268,1330 1260,1590|
b|||690,1090 860,1085 1060,1120 1278,1140 1480,1150 1650,1130 1790,1130|
b|||840,940 850,1085 930,1270 1080,1400 1265,1460 1450,1410 1600,1300 1660,1130 1650,940|
b|||1060,935 1060,1120 1080,1400|
b|||1480,936 1480,1150 1450,1410|
b|||930,1270 1100,1290 1268,1300 1465,1290 1600,1300|
b|||1310,470 1330,400 1420,370 1490,390|
b|||1330,400 1250,370 1205,400|'''.splitlines())]
camino = [O('683,1090 560,1060 470,960 400,820 380,640 330,520 340,380 280,250 250,80 200,-60'), O('1260,1600 1270,1780 1220,2060'), O('1796,1130 1950,1120 2120,1160 2270,1160 2420,1230 2700,1240'), O('1270,1780 1500,1820 1700,1960 1760,2060')]
rio = O('2310,770 2330,880 2280,1000 2290,1140 2230,1290 2290,1450 2240,1620 2290,1800 2260,2080')
campos = [O(s) for s in ('900,1660 1130,1680 1110,1850 880,1820', '1330,1690 1540,1660 1580,1790 1350,1800', '1860,1240 2060,1230 2080,1400 1880,1420', '1650,1580 1860,1500 1930,1680 1720,1740', '560,1400 720,1480 640,1660 470,1580', '2420,1330 2580,1330 2580,1560 2400,1540')]
granjas = [(1150, 1650, .3), (1320, 1840, 0), (2100, 1250, 1.2), (1640, 1770, .4), (740, 1510, .9), (2390, 1290, .2), (860, 1870, .1)]
PAL = dict(pueblo=['#8f5a3c', '#a06a46', '#7a5a48', '#b57a4e', '#6f6258', '#94705a'], rico=['#5f7f8c', '#6f909a', '#4f6f80', '#8a9aa0'])
TAM = dict(pueblo=(16, 29, 17, 27, .05, 11000), rico=(26, 42, 24, 34, .22, 17000, True))


def main():
    R.noises()
    a = P.mask([lago]); P.linea(a, rio, 46); land = 1 - (a & (1 - P.mask([isla])))
    ur = (P.mask([urb], False) | P.mask([urb2], False)) & land; st = np.zeros((H, W), np.uint8)
    for c, *_, p, d in calles: P.linea(st, p, 24 if c == 'a' else 15)
    plaza = np.zeros((H, W), np.uint8); cv2.ellipse(plaza, (1275, 1140), (88, 66), 0, 0, 360, 1, -1)
    esp = np.zeros((H, W), np.uint8); cv2.rectangle(esp, (725, 868), (905, 925), 1, -1)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), 33, 1, -1)
    casas, verde = trama(ur, st, plaza, esp, lambda x, y: 'rico' if y < 700 else 'pueblo', TAM)
    z = np.zeros((H, W), np.uint8); mt = z.copy(); bo = z.copy(); ro = z.copy(); fa = z.copy()
    for p, r in ((O('60,60 150,300 100,560'), 330), (O('330,60 300,200'), 160)): P.linea(mt, p, r)
    for p, r in ((O('330,640 250,800 330,1000 220,1220'), 150), (O('120,1450 260,1650 200,1850'), 210), (O('2450,900 2560,1050'), 130), (O('2100,1750 2150,1900'), 120), (O('430,1180 400,1300'), 80), (O('980,1960 1100,1980'), 60)): P.linea(bo, p, r)
    for p in camino: P.linea(ro, p, 13)
    for p in campos: cv2.fillPoly(fa, [np.array(p, np.int32)], 1)
    F = dict(land=sdf(land), ur=sdf(ur), st=sdf(st), plaza=sdf(plaza), mt=sdf(mt), bo=sdf(bo), ro=sdf(ro), fa=sdf(fa), park=sdf(verde))
    im = P.pintar(F, suelo_superficie(F, '#9dbb68')); q = V(im)
    mu = [((x, 868), (x, y)) for x, y in ((1000, 800), (1080, 775), (1160, 800), (1480, 790), (1560, 760), (1640, 795))] + [((1130, 400), (1085, 390)), ((1535, 440), (1580, 465))]
    b = [(1035, 805, 1.5, .8), (1120, 790, 1.6, .9), (1520, 780, 1.5, .9), (1600, 770, 1.4, .8), (900, 560, .5, 1.1), (1800, 620, 2.8, 1.2), (2050, 300, .2, 1.1), (1000, 200, -.5, 1), (1090, 430, 1.4, .7), (1590, 500, .6, .8), (720, 400, 1, .9)]
    ob = [(765, 895, 1.45, 1.5), (825, 892, 1.55, 1.25), (878, 895, 1.6, 1.4)]
    for s in (True, False):  # sombras y luego dibujo
        for p in mu: muelle(q, *p, 7, s)
        for k in b: barco(q, *k, sombra=s)
        if s: q.aplica(.38)
    pu = [np.array(p) for p in O('1301,885 1306,700 1312,500')]
    sombra_casas(q, casas); murallas(q, muros, puertas, True)
    for k in ob: barco(q, *k, sombra=True)
    for x, y, a in granjas: q.som(rect(x, y, 22, 13, a)[:4], 11)
    for s in sites:
        if s['e']: singular(q, s, True)
    for i in range(2): d = pu[i + 1] - pu[i]; q.som(rect(*(pu[i] + pu[i + 1]) / 2, np.linalg.norm(d) / 2, 12, np.arctan2(d[1], d[0]))[:4], 14)
    q.aplica(.46)
    for i in range(2):
        d = pu[i + 1] - pu[i]; n = np.linalg.norm(d); an = np.arctan2(d[1], d[0]); m = (pu[i] + pu[i + 1]) / 2
        for t in np.arange(20, n, 42): z = pu[i] + d / n * t; q.poly(rect(*z, 6, 18, an)[:4], hexc('#8d846f'))
        q.poly(rect(*m, n / 2 + 1, 13, an)[:4], hexc('#6d6452')); q.poly(rect(*m, n / 2 + 1, 11, an)[:4], hexc('#d6cbb0')); q.poly(rect(*m, n / 2 + 1, 8, an)[:4], hexc('#bdb196'))
    dibuja_casas(q, casas, PAL); murallas(q, muros, puertas, False, '#6f7a86')
    for k in ob: barco(q, *k, obra=True)
    for x, y, a in granjas: techo(q, x, y, 22, 12, a, hexc('#b08a52')); techo(q, x + 24, y + 20, 11, 8, a + 1.5, hexc('#8f6a48'))
    puestos(q, 1275, 1140, 72, 50, 60)
    for s in sites:
        if s['e']: singular(q, s, False)
    return guardar(im, 'ca')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['carradoon']['niv'] if 'datos' in sys.argv else main()
    registrar('carradoon', 'ca', sites, calles, dict(n='Carradoon', W=W, H=H, KM=.001, dir='ca', niv=niv, umb=[0, 0, .3, .45, .7]))
