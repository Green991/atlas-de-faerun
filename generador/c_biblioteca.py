import sys
from motor import *
W, H = 1800, 1500
P = Plano(W, H); O = lambda s: [tuple(map(float, t.split(','))) for t in s.split()]
sites = leer('biblioteca.txt'); C = np.array([900., 645.]); AN = .06
calles = [('a', '', '', O('900,850 905,960 980,1060 1130,1110 1240,1200 1330,1260 1420,1380 1560,1540'), '')]
SL = hexc('#5c6d84')


def cuerpos():
    """alas del edificio: x, y, medio ancho, medio fondo, altura relativa"""
    u = np.array([np.cos(AN), np.sin(AN)]); v = np.array([-u[1], u[0]]); R_ = lambda x, y: C + u * x + v * y
    return [(R_(0, -118), 150, 34, 0, 1), (R_(0, 118), 150, 34, 0, 1), (R_(-118, 0), 150, 34, 1, 1), (R_(118, 0), 150, 34, 1, 1), (R_(0, 0), 118, 27, 0, .85), (R_(0, 0), 118, 27, 1, .85)], R_


def main():
    R.noises(); z = np.zeros((H, W), np.uint8); mt = z.copy(); bo = z.copy(); ro = z.copy(); pk = z.copy(); st = z.copy(); ur = z.copy()
    for p, r in ((O('-50,100 250,180 520,60 800,130 1100,40 1500,120 1850,60'), 330), (O('60,300 120,700 40,1100'), 270), (O('1780,300 1760,700'), 200)): P.linea(mt, p, r)
    for p, r in ((O('400,380 380,700 300,1000 420,1350'), 200), (O('1350,330 1450,620 1500,900'), 230), (O('700,1350 1050,1420'), 190), (O('1620,1150 1700,1350'), 170), (O('640,1080 560,1180'), 120)): P.linea(bo, p, r)
    P.linea(ro, calles[0][3], 13); P.linea(ro, O('905,890 740,880 640,800 610,740'), 9); P.linea(ro, O('905,890 1080,860 1120,740'), 8); P.linea(ro, O('640,800 600,600 640,460'), 7)
    claro = P.mask([O('660,440 900,410 1140,440 1190,660 1160,860 1040,960 780,965 640,880 560,740 590,560')]); bo &= 1 - claro
    F = dict(mt=sdf(mt), bo=sdf(bo), ro=sdf(ro)); B, R_ = cuerpos()
    im = P.pintar(F, suelo_superficie(F, '#8fb163')); q = V(im)
    # jardines
    for sx in (-1, 1):
        for i in range(3):
            x, y = 905 + sx * (42 + i * 48), 885 + i * 6; q.poly(rect(x, y, 20, 24, 0)[:4], hexc('#6d8f45')); q.poly(rect(x, y, 16, 20, 0)[:4], hexc('#8a6a48'))
            for _ in range(34): q.poly(circ(x + rng.uniform(-14, 14), y + rng.uniform(-18, 18), 2.1), hexc(['#d8485a', '#e8c040', '#8a5cc8', '#f0ece0', '#5f9a48'][rng.integers(5)]))
    q.poly(circ(905, 935, 17), hexc('#8d8470')); q.poly(circ(905, 935, 14), hexc('#64b7c8')); q.poly(circ(905, 935, 4), hexc('#e8e0cc'))
    es = [(610, 720, 34, 13, .2), (590, 760, 20, 11, .2), (655, 755, 14, 10, 1.7), (1135, 600, 16, 11, .4)]
    for c, w, d, t, h in B: q.som(rect(c[0], c[1], w, d, AN + t * np.pi / 2)[:4], 92 * h)
    TT = [R_(x, y) for x in (-150, 150) for y in (-150, 150)]
    for t in TT: q.som(circ(*t, 25), 112)
    q.som(circ(*C, 34), 125)
    for e in es: q.som(rect(*e)[:4], 13)
    q.som(rect(640, 430, 20, 14, 0)[:4], 14); q.som(circ(1105, 690, 26), 22)
    q.aplica(.5)
    for c, w, d, t, h in B[4:]: # patios interiores
        pass
    p = [R_(x, y) for x, y in ((-90, -90), (90, -90), (90, 90), (-90, 90))]; q.poly(p, hexc('#9c9476'))
    for x in (-54, 54):
        for y in (-54, 54): q.poly([R_(x + a, y + b) for a, b in ((-20, -20), (20, -20), (20, 20), (-20, 20))], hexc('#7fa350')); [q.poly(circ(*(R_(x, y) + rng.uniform(-12, 12, 2)), rng.uniform(4, 7)), hexc('#4f8a3f') * rng.uniform(.8, 1.2)) for _ in range(6)]
    for c, w, d, t, h in B[4:] + B[:4]:
        a = AN + t * np.pi / 2; q.poly(rect(c[0], c[1], w + 3, d + 3, a)[:4], hexc('#b9ae96')); techo(q, c[0], c[1], w, d, a, SL * (1.06 if h == 1 else .96))
        uu = np.array([np.cos(a), np.sin(a)]); vv = np.array([-uu[1], uu[0]])
        for s in np.arange(-w + 26, w - 20, 30):
            for k in (-1, 1): techo(q, *(c + uu * s + vv * k * d * .62), 7, 5, a + np.pi / 2, SL * 1.18)
        for k in (-.5, .5): z0 = c + uu * w * k; q.poly(rect(*z0, 4, 4, a)[:4], hexc('#4b3a34')); q.poly(rect(z0[0] - 1, z0[1] - 1, 2.4, 2.4, a)[:4], hexc('#d8c8b0'))
    for t in TT: cono(q, *t, 27, hexc('#4a6a8c'))
    cono(q, *C, 33, hexc('#c9a24a'), True)
    # hiedra trepando por los muros
    for _ in range(1500):
        l, s = rng.integers(4), rng.uniform(-156, 156); r = 152 + abs(rng.normal(0, 5)) * (1 if rng.random() < .75 else -2); x, y = ((s, -r), (s, r), (-r, s), (r, s))[l]
        if samp(N['mid'], np.float32([[x * 6]]), np.float32([[y * 6]]))[0, 0] > -.35 and not (l == 1 and abs(s) < 16): q.poly(circ(*R_(x, y), rng.uniform(1.6, 3.8)), hexc(['#3f7a38', '#55924a', '#2f6634', '#74a850'][rng.integers(4)]))
    pt = R_(0, 156); q.poly(rect(*pt, 15, 8, AN)[:4], hexc('#cfc3a8')); q.poly(rect(*(pt + (0, 3)), 8, 5, AN)[:4], hexc('#5a3a24'))
    for e in es: techo(q, *e, hexc('#9a6f48'))
    techo(q, 640, 430, 21, 14, 0, hexc('#b9b9b4'), .6)
    for r, c in ((27, '#2f6b34'), (22, '#4a8a40'), (14, '#6aa850')): q.poly(circ(1105 - (27 - r) * .4, 690 - (27 - r) * .5, r), hexc(c))
    return guardar(im, 'be')


if __name__ == '__main__':
    niv = json.load(open('../docs/mapas.json'))['biblioteca-edificante']['niv'] if 'datos' in sys.argv else main()
    registrar('biblioteca-edificante', 'be', sites, calles, dict(n='Biblioteca Edificante', W=W, H=H, KM=.0004, dir='be', niv=niv, umb=[0, 0, .4, .6, .85]))
