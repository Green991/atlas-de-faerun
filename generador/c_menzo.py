import sys
from motor import *
W, H = 3633, 2640
P = Plano(W, H); O = lambda s: [((float(a) * 3), (float(b) - 20) * 3) for a, b in (t.split(',') for t in s.split())]
sites = leer('menzo.txt')
for s in sites: s['x'], s['y'] = s['x'] * 3, (s['y'] - 20) * 3
cav = O('262,185 300,170 345,162 400,168 450,176 492,163 540,200 600,222 655,218 672,205 660,180 668,155 695,140 725,132 762,138 795,160 802,188 785,208 758,226 748,252 765,275 802,293 832,318 855,350 882,373 908,398 928,428 948,455 985,472 1030,486 1078,498 1105,530 1138,578 1148,620 1132,662 1090,692 1040,708 980,718 920,717 870,703 842,700 830,722 782,752 740,782 690,803 650,817 600,808 560,792 500,772 440,752 390,727 340,702 290,677 245,648 222,628 250,605 270,590 248,575 208,562 178,537 163,506 158,480 168,455 180,430 168,412 138,402 128,370 133,330 148,290 175,263 212,243 245,218')
tun = [O(t) for t in ('150,290 120,240 100,215 40,200 -30,190', '260,190 235,130 170,90 150,20 140,-20', '835,320 880,300 920,270 900,220 960,170 1000,90 1010,-10', '985,472 1010,440 1070,440 1130,460 1240,440', '1100,690 1130,740 1180,760 1240,770', '870,703 850,760 880,820 870,960', '640,815 650,860 620,960', '400,730 350,790 330,860 280,960', '158,480 110,450 60,455 -30,440', '720,134 715,90 730,40 725,-20', '980,718 990,770 960,830 985,960', '450,176 440,130 470,90 455,-20')]
rift = [(O('235,408 270,386 330,374 385,380 430,418 500,438 580,452 640,478 690,528 722,570 752,592'), 34), (O('345,330 400,338 470,330 535,318'), 30), (O('246,232 290,252 340,276 385,292'), 24), (O('803,385 798,430 806,478'), 62), (O('838,560 848,620 846,690'), 26)]
pla = O('240,642 300,592 380,562 480,522 560,517 640,537 690,572 740,602 790,604 836,622 842,690 830,722 740,782 650,817 500,772 340,702')
bosq = [O('305,612 400,572 480,540 560,535 640,550 668,574')]
lago = O('988,612 1012,582 1060,572 1110,582 1138,606 1116,650 1070,666 1030,686 990,682 972,660 992,640')
urb = [O('272,190 480,184 540,212 620,236 672,258 690,290 640,302 530,302 430,268 350,256 292,228'), O('505,305 640,304 700,288 760,286 832,330 776,392 772,466 640,436 600,422 486,418 436,398 484,348'), O('645,446 772,476 836,480 834,556 740,562 676,512'), O('842,366 905,406 940,460 926,500 892,552 838,548 834,470 838,430'), O('252,404 380,398 440,432 560,466 640,512 560,506 420,532 330,560 212,554 178,500 192,452'), O('160,295 240,262 330,300 372,336 326,362 232,384 150,366'), O('330,630 480,580 620,580 700,620 690,680 600,760 480,740 360,690')]
calles = [(c, es, en, O(p), d) for c, es, en, p, d in (l.split('|') for l in '''a|Camino de la Academia|Academy road|715,262 705,290 660,308 628,325|Baja de Tier Breche al Bazar. Por él desfilan cada año los nuevos estudiantes.
a|Vía del Este|Eastmyr road|605,385 640,418 700,450 760,480 802,540 812,592|Une el Bazar con Eastmyr y sube después a la meseta de los nobles.
a|Vía de Narbondel|Narbondel road|403,392 450,428 520,436 600,420|Avenida que rodea la gran columna y sigue hacia el Bazar.
b|Cuesta del Muro|West Wall road|545,335 500,318 440,284 405,268 350,230 300,214|Sube desde el Bazar hasta las casas excavadas en la pared.
a|Paseo de la Meseta|Plateau road|812,592 790,622 740,650 640,642 560,630 480,655 400,650 330,650|Camino principal de Qu'ellarz'orl, entre las fortalezas de las grandes casas.
b||| 405,268 403,330 403,392|
b|||722,292 720,360 732,400 752,450|
b|||640,355 700,368 760,378 832,346|
b|||700,450 662,482 700,520 762,552|
b|||760,480 830,466 880,440 925,450|
b|||802,540 850,522 900,500 915,470|
b|||850,522 900,562 960,572 1005,556|
b|||403,392 340,398 282,420 230,440 198,482 230,522 300,532|
b|||340,398 352,450 430,470 520,488 610,512|
b|||430,470 400,512 300,532|
b|||640,642 682,700 722,712|
b|||480,655 520,722 620,760 660,752|
b|||300,214 250,268 205,300 170,340 190,380 230,440|
b|||250,268 330,310 372,336|'''.splitlines())]
CASA = {'casa': ([(0, 0, 26, 60), (-34, 14, 17, 44), (30, 18, 19, 46), (8, -34, 15, 40), (-20, -24, 12, 32), (24, -22, 11, 30)], '#b06cff'),
        'baenre': ([(0, 0, 40, 90), (-62, 10, 24, 60), (58, 16, 26, 62), (-34, -50, 20, 52), (30, -52, 22, 54), (-30, 52, 21, 54), (34, 56, 19, 48), (-92, -30, 16, 42), (92, -30, 17, 42), (-88, 48, 15, 40), (90, 60, 14, 38), (0, -84, 15, 40), (0, 88, 15, 40)], '#c060ff'),
        'sorcere': ([(0, 0, 20, 70), (-22, 8, 11, 44), (20, 10, 12, 44), (4, -22, 10, 40), (-14, -16, 8, 34), (18, -14, 8, 34)], '#50b0ff')}


def main():
    R.noises()
    ca = P.mask([cav]); tn = np.zeros((H, W), np.uint8)
    for i, t in enumerate(tun): P.linea(tn, t, 40 if i in (0, 2, 3, 4) else 26)
    rf = np.zeros((H, W), np.uint8)
    for p, w in rift: P.linea(rf, p, w)
    la = P.mask([lago]); cv2.ellipse(la, (3125, 1752), (62, 74), 20, 0, 360, 0, -1)
    fo = np.zeros((H, W), np.uint8)
    for p in bosq: P.linea(fo, p, 88)
    ur = P.mask(urb) & ca & (cv2.dilate(rf, np.ones((23, 23))) == 0) & (cv2.dilate(fo, np.ones((9, 9))) == 0)
    st = np.zeros((H, W), np.uint8)
    for c, *_, p, d in calles: P.linea(st, p, 20 if c == 'a' else 13)
    plaza = np.zeros((H, W), np.uint8); bz = (1749, 984); cv2.ellipse(plaza, bz, (140, 112), 0, 0, 360, 1, -1)
    esp = np.zeros((H, W), np.uint8)
    for s in sites:
        if s['e']: cv2.circle(esp, (int(s['x']), int(s['y'])), {'baenre': 135, 'casa': 66}.get(s['e'], 60), 1, -1)
    cv2.circle(esp, (1209, 1116), 60, 1, -1)
    TAM = dict(pobre=(15, 24, 15, 24, .08, 8500), medio=(18, 32, 18, 30, .14, 11500), noble=(30, 52, 30, 48, .5, 26000))
    def barrio(x, y): return 'pobre' if x > 1930 and 1240 < y < 1650 or x > 2480 else 'noble' if y > 1130 and x < 1950 or y > 1650 or x < 1130 and y > 780 else 'medio'
    casas, _ = trama(ur, st, plaza, esp, barrio, TAM)
    F = dict(ca=sdf(ca), tn=sdf(tn), rf=sdf(rf), la=sdf(la), fo=sdf(fo), st=sdf(st), pl=sdf(P.mask([pla])), plaza=sdf(plaza), ur=sdf(ur))
    gr = [(2715, 1776, 150, 66), (2970, 1560, 130, 45), (3170, 1510, 110, 40), (2640, 1960, 100, 45), (2880, 1770, 60, 110)]
    f = np.zeros((H, W), np.uint8)
    for x, y, a, b in gr: cv2.ellipse(f, (x, y), (a, b), 0, 0, 360, 1, -1)
    F['gr'] = sdf(f)

    def suelo(X, Y, g):
        fine = samp(N['fine'], X, Y); mid = samp(N['mid'], X, Y); lo = samp(N['lo'], X, Y); r1 = samp(N['r1'], X, Y); r2 = samp(N['r2'], X, Y); r3 = samp(N['r3'], X, Y)
        e = mid * 4 + r2 * 2.5 + fine
        d = np.maximum(g('ca') + e, g('tn') + e * .8); dentro = ss(-3, 3, d)
        rid = (1 - np.abs(r1)) * 5 + (1 - np.abs(r2)) * 3 + (1 - np.abs(r3)) * 1.4
        rf = g('rf') + e * .8; pl = ss(-10, 8, g('pl') + e) * dentro; fo = ss(-4, 6, g('fo') + e * 1.6) * dentro; la = g('la') + e * .7; gr = ss(-4, 4, g('gr') + e) * dentro
        Z = rid * (.25 + .75 * (1 - dentro)) + lo * 1.4 + mid * .9 + fine * .2 + 62 * ss(4, -34, d) + 14 * pl - 46 * ss(-6, 10, rf) * dentro - 7 * ss(-6, 6, la)
        Z += gr * np.sin(Y * .75) * .5
        T, tid = R.trees(X, Y, 15); hay = fo * (T > .15); Z += hay * T * 9
        T2, t2 = R.trees(X + 77, Y, 9); mus = ss(.5, 1.1, r1 * .6 + mid * .7) * dentro * (T2 > .3) * (1 - ss(-8, 0, g('ur'))) * (1 - ss(-9, -3, g('st'))) * (la < -6) * (rf < -12) * (1 - fo); Z += mus * T2 * 4
        c = np.empty(X.shape + (3,), np.float32); c[:] = hexc('#6b6480')
        c = mix(c, '#544d6c', np.clip(.5 - mid * .35, 0, 1) * .8); c = mix(c, '#4c6c7c', np.clip(lo * .5, 0, 1) * .55); c = mix(c, '#7d5c8c', np.clip(-lo * .5, 0, 1) * .5)
        c = mix(c, '#7c8066', pl * .32); c = mix(c, '#4f7a68', gr * .7)
        c = mix(c, '#4c9a80', mus * .8); c = mix(c, '#3f8fb0', mus * (t2 > .7) * .8)
        fc = np.select([(tid < .3)[..., None], (tid < .55)[..., None], (tid < .8)[..., None]], [hexc('#3fae9a'), hexc('#8a5cc8'), hexc('#4f8fd8')], hexc('#c8629c')); c = c + (fc - c) * (hay * (.55 + .45 * np.clip(T, 0, 1)))[..., None]
        fuera = mix(np.broadcast_to(hexc('#3e3740'), c.shape).copy(), '#5a4f50', np.clip(rid * .09 + mid * .2, 0, 1)); c = c + (fuera - c) * (1 - dentro)[..., None]
        c = mix(c, '#2a2434', ss(-40, -8, d) * ss(4, -6, d) * .6)
        sd = g('st'); cel, _ = R.cells(X, Y, 6); pv = mix(np.broadcast_to(hexc('#9a92a8'), c.shape).copy(), '#5c556c', ss(.16, .02, cel) * .8)
        c = c + (pv - c) * (np.maximum(ss(-2, 1, sd), ss(-2, 1, g('plaza'))) * dentro * .8)[..., None]
        c = c * luz(Z)[..., None]
        hon = ss(-4, 9, rf) * dentro; c = mix(c, '#07060f', hon * .93); c = mix(c, '#2f6fa0', hon * np.clip(.25 + r1 * .35 + mid * .2, 0, 1) * .55)
        wl = ss(-1, 1, la); wc = mix(np.broadcast_to(hexc('#2f8296'), c.shape).copy(), '#123c5c', ss(6, 60, la)); wc = mix(wc, '#9fe8e0', ss(1.4, .2, np.abs(la - 9 + fine * .5)) * .5)
        c = c + (wc * (1 + samp(N['r4'], X * .45, Y * 1.5) * .03)[..., None] - c) * wl[..., None]
        return c * (1 + fine * .02)[..., None]
    im = P.pintar(F, suelo); q = V(im); gl = np.zeros((H // 4 + 1, W // 4 + 1, 3), np.float32); ro = np.random.default_rng(3)
    def brillo(x, y, r, col, k): 
        t = np.zeros(gl.shape[:2], np.uint8); cv2.circle(t, (int(x / 4), int(y / 4)), max(1, int(r / 4)), 1, -1); x0, x1, y0, y1 = max(0, int((x - r) / 4) - 1), int((x + r) / 4) + 2, max(0, int((y - r) / 4) - 1), int((y + r) / 4) + 2
        gl[y0:y1, x0:x1] += t[y0:y1, x0:x1, None] * hexc(col) * k
    FF = ['#4aa8ff', '#a05cff', '#38d8b0', '#7a70ff']
    # sombras y estalagmitas
    est = []
    for x, y, hw, hd, a, b in casas:
        r = min(hw, hd) * ro.uniform(.85, 1.15); est.append((x, y, r, r * ro.uniform(1.4, 2.4), b, ro.random()))
    todo = [(x, y, r, h) for x, y, r, h, *_ in est]
    for s in sites:
        if s['e'] in CASA: todo += [(s['x'] + dx, s['y'] + dy, r, h) for dx, dy, r, h in CASA[s['e']][0]]
    for x, y, r, h in todo: q.som(circ(x, y, r), h * .5)
    nb = (1209, 1116); q.som(circ(*nb, 38), 150)
    q.aplica(.55)
    def aguja(x, y, r, col, ven, k=1.):
        n = 11; a = np.linspace(0, 2 * np.pi, n + 1); w = ro.uniform(.82, 1.12, n); w = np.r_[w, w[0]]; Q = np.c_[np.cos(a) * w, np.sin(a) * w] * r + (x, y); t = np.array([x - r * .16, y - r * .2])
        q.poly((Q - (x, y)) * 1.08 + (x, y), hexc('#1c1826'))
        for i in range(n):
            m = (a[i] + a[i + 1]) / 2; q.poly([t, Q[i], Q[i + 1]], col * (.62 + .5 * float(np.dot([np.cos(m), np.sin(m)], LUZ))) * k)
        for _ in range(int(r / 4.5)):
            m = ro.uniform(0, 6.28); z = ro.uniform(.35, .8) * r; q.poly(circ(x + np.cos(m) * z, y + np.sin(m) * z, max(.7, r * .05)), hexc(ven) * 1.1)
        q.poly(circ(*t, max(.8, r * .09)), col * 1.5)
    PIE = [hexc(c) for c in ('#8f86a2', '#7f7894', '#9a8c9c', '#756f8c', '#a498ac')]
    for x, y, r, h, b, z in est:
        col = PIE[ro.integers(5)] * (.82 if b == 'pobre' else 1.05 if b == 'noble' else .95); v = FF[ro.integers(4)]
        if b == 'pobre' and z < .55: techo(q, x, y, r, r * .72, ro.uniform(0, 3), col * .8)
        else: aguja(x, y, r, col, v)
        if z > (.86 if b == 'pobre' else .6): brillo(x, y, r * 1.5, v, .16)
    for s in sites:
        x, y = s['x'], s['y']
        if s['e'] in CASA:
            L_, c = CASA[s['e']]
            if s['e'] == 'baenre':
                pt = [(x + np.cos(t) * 122, y + np.sin(t) * 116) for t in np.linspace(0, 6.2832, 25)]
                for k in (1, .93, .86): cv2.polylines(q.im, [np.round(((np.array(pt) - (x, y)) * k + (x, y)) * 32).astype(np.int32)], True, (225, 205, 255), 2, cv2.LINE_AA, 4)
                for p in pt[:-1]: cv2.line(q.im, tuple(int(v * 2) for v in p), tuple(int(v * 2) for v in (np.array(p) - (x, y)) * .86 + (x, y)), (225, 205, 255), 1, cv2.LINE_AA)
            brillo(x, y, 125 if s['e'] == 'baenre' else 55, c, .2)
            for dx, dy, r, h in sorted(L_, key=lambda z: z[2]): aguja(x + dx, y + dy, r, hexc('#a99cc0'), c)
        elif s['e'] == 'arana':
            brillo(x, y, 60, '#d050ff', .3)
            for i in range(8):
                t = (-.9 + .6 * (i % 4)) + (np.pi if i > 3 else 0); a, b = np.array([x + np.cos(t) * 30, y + np.sin(t) * 30]), np.array([x + np.cos(t * 1.0 + (.25 if i % 4 > 1 else -.25)) * 52, y + np.sin(t + (.25 if i % 4 > 1 else -.25)) * 52])
                for w, c in ((9, '#241c30'), (6.5, '#8f7fae')):
                    for p, z in ((np.array([x, y]), a), (a, b)): v = z - p; q.poly(rect(*((p + z) / 2), np.linalg.norm(v) / 2 + 2, w / 2, np.arctan2(v[1], v[0]))[:4], hexc(c))
            cono(q, x, y + 10, 24, hexc('#7a5fa8'), True); cono(q, x, y - 18, 14, hexc('#8f70c0'), True)
        elif s['e'] == 'piramide':
            brillo(x, y, 40, '#ff6060', .2); r = rect(x, y, 32, 30, .1)[:4]; q.poly([p + (7, 9) for p in r], hexc('#17131f'))
            for i in range(4): p, z = r[i], r[(i + 1) % 4]; m = (p + z) / 2 - (x, y); q.poly([(x, y), p, z], hexc('#a07f86') * (.75 + .4 * float(np.dot(m / np.linalg.norm(m), LUZ))))
    # Bazar: puestos; escalera; puentes de telaraña; Narbondel
    for _ in range(150):
        t, k = ro.uniform(0, 6.28), np.sqrt(ro.uniform(.02, 1)); x, y = bz[0] + np.cos(t) * k * 126, bz[1] + np.sin(t) * k * 98; c = hexc(['#a03048', '#6a48b8', '#2f8f8a', '#b08038', '#58588a'][ro.integers(5)]); r = rect(x, y, 6, 5, t); q.poly([p + (2, 2.5) for p in r[:4]], hexc('#221d2c')); q.poly(r[:4], c); q.poly([r[0], r[1], (r[1] + r[2]) / 2, (r[0] + r[3]) / 2], c * 1.3)
    brillo(*bz, 120, '#b06cff', .13)
    for i in range(13): q.poly(rect(2148 - i * .8, 690 + i * 6.5, 46 + i * 1.2, 2.6, -.04)[:4], hexc('#b9b0c6') * (1 - i * .02))
    for a, b in (O('268,240 262,258'), O('318,262 310,282'), O('425,322 428,350'), O('500,310 505,338'), O('470,414 455,440'), O('560,438 552,462'), O('655,472 640,495'), O('715,545 695,565'), O('330,362 330,388'), O('285,370 292,398'), O('780,420 824,416'), O('784,455 824,462')):
        a, b = np.array(a), np.array(b); v = (b - a) / np.linalg.norm(b - a); n = np.array([-v[1], v[0]])
        for o in (-6, 0, 6): cv2.line(q.im, tuple(int(z * 2) for z in a + n * o), tuple(int(z * 2) for z in b + n * o), (222, 222, 240), 2, cv2.LINE_AA)
        for t in np.linspace(0, 1, int(np.linalg.norm(b - a) / 7)): p = a + (b - a) * t; cv2.line(q.im, tuple(int(z * 2) for z in p - n * 6), tuple(int(z * 2) for z in p + n * 6), (200, 200, 225), 1, cv2.LINE_AA)
    for r, c in ((46, '#1c1620'), (42, '#6e5a60'), (34, '#b0604a'), (26, '#e8864a'), (17, '#ffc070'), (8, '#fff0c8')): q.poly(circ(*nb, r), hexc(c))
    brillo(*nb, 60, '#ff8a3c', 1.1); brillo(*nb, 200, '#ff7a30', .16); brillo(3165, 1815, 150, '#38b8d8', .1); brillo(2410, 1230, 50, '#4aa0ff', .22)
    for x in range(960, 2000, 90): brillo(x, 1590 + 60 * np.sin(x / 200), 60, FF[x // 90 % 3], .12)
    G = cv2.GaussianBlur(gl, (0, 0), 13) + gl.clip(0, 60) * 0; G += cv2.GaussianBlur(gl, (0, 0), 4) * .5
    for y in range(0, H * 2, 500):
        ys = np.arange(y, min(y + 500, H * 2)); X, Yy = np.meshgrid((np.arange(W * 2) / 8).astype(np.float32), (ys / 8).astype(np.float32)); g = cv2.remap(G, X, Yy, cv2.INTER_LINEAR)
        im[y:y + 500] = np.clip(im[y:y + 500].astype(np.float32) * (1 + g / 200) + g * .55, 0, 255).astype(np.uint8)
    return guardar(im, 'mz')


if __name__ == '__main__':
    niv = main() if 'datos' not in sys.argv else None
    niv = niv or json.load(open('../docs/mapas.json'))['menzoberranzan']['niv']
    registrar('menzoberranzan', 'mz', sites, calles, dict(n='Menzoberranzan', W=W, H=H, KM=.00107, dir='mz', niv=niv, umb=[0, 0, .3, .45, .7], noche=True))
