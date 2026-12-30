"""Motor común de planos: cada ciudad es un archivo c_*.py que solo define su geografía, estilo y fichas."""
import numpy as np, cv2, json, os, re, unicodedata
import render as R
from render import ss, hexc, mix, samp, N, spline

S = 2
rng = np.random.default_rng(1487)


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()).strip('-')


class Plano:
    def __init__(s, W, H): s.W, s.H = W, H

    def mask(s, polys, smooth=True):
        m = np.zeros((s.H, s.W), np.uint8)
        for p in polys:
            q = spline(p, 8, closed=True) if smooth else np.array(p)
            cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 1, shift=4)
        return m

    def linea(s, m, p, w, v=1, sm=True):
        q = spline(p, 8) if sm else np.array(p)
        cv2.polylines(m, [np.round(np.array(q) * 16).astype(np.int32)], False, v, int(w), shift=4)

    def pintar(s, F, suelo, T=1000):
        full = np.zeros((s.H * S, s.W * S, 3), np.uint8)
        for j in range(-(-s.H * S // T)):
            for i in range(-(-s.W * S // T)):
                w, h = min(T, s.W * S - i * T), min(T, s.H * S - j * T); m = 4
                xs = ((np.arange(-m, w + m) + .5) / S + i * T / S).astype(np.float32); ys = ((np.arange(-m, h + m) + .5) / S + j * T / S).astype(np.float32)
                X, Y = np.meshgrid(xs, ys)
                g = lambda k: cv2.remap(F[k], X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                full[j * T:j * T + h, i * T:i * T + w] = np.clip(suelo(X, Y, g), 0, 255)[m:-m, m:-m].astype(np.uint8)
        return full


def sdf(m):
    m = (m > 0).astype(np.uint8)
    return (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)).astype(np.float32)


def luz(Z, k=.62):
    gy, gx = np.gradient(Z, 1 / S); nz = 1 / np.sqrt(1 + (gx * k)**2 + (gy * k)**2)
    sh = np.clip((gx * k * .55 + gy * k * .62 + .56) * nz / .56, 0, 1.9)
    return np.where(sh < 1, .32 + .68 * sh, 1 + (sh - 1) * .42)


def trama(ur, st, plaza, esp, barrio, TAM):
    """TAM[barrio] = ancho min, max, fondo min, max, huecos, área máxima de manzana[, trazado recto]"""
    H, W = ur.shape
    libre = ur & (1 - st) & (1 - plaza) & (1 - esp)
    cola = []
    def comps(m, x0, y0):
        n, lb, stt, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        for i in range(1, n):
            x, y, w, h, a = stt[i]
            if a > 160:
                yield (lb[y:y + h, x:x + w] == i).astype(np.uint8), x0 + x, y0 + y, a
    cola = list(comps(libre, 0, 0)); bloques = []
    while cola:
        m, x0, y0, a = cola.pop()
        yy, xx = np.nonzero(m)
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(np.c_[xx, yy].astype(np.float32))
        b = barrio(x0 + cx, y0 + cy)
        lim = TAM[b][5]
        if a > lim or max(rw, rh) > 250:
            if rw < rh:
                rw, rh = rh, rw; ang += 90
            t = np.deg2rad(ang); u = np.array([np.cos(t), np.sin(t)]); v = np.array([-u[1], u[0]])
            c = np.array([cx, cy]) + u * rw * rng.uniform(-.13, .13)
            j = rng.uniform(-.10, .10) if TAM[b][6:] else rng.uniform(-.25, .25)
            v = v + u * j
            p = np.array([c - v * rh, c + u * rng.uniform(-6, 6), c + v * rh])
            m2 = m.copy()
            cv2.polylines(m2, [np.round(p * 16).astype(np.int32)], False, 0, 9 if True else 7, shift=4)
            sub = list(comps(m2, x0, y0))
            if len(sub) > 1:
                cola += sub
                continue
        bloques.append((m, x0, y0, b))
    print('manzanas', len(bloques))
    # ---- casas
    casas = []; ocup = np.zeros((H, W), np.uint8); verde = np.zeros((H, W), np.uint8)
    for m, x0, y0, b in bloques:
        w0, w1, d0, d1, huec = TAM[b][:5]
        m = cv2.copyMakeBorder(m, 2, 2, 2, 2, cv2.BORDER_CONSTANT)
        oc = 1 - m
        capa = m.copy()
        for vuelta in range(3):
            cs, _ = cv2.findContours(capa, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            for ct in cs:
                if cv2.contourArea(ct) < 120:
                    continue
                ap = cv2.approxPolyDP(ct, 4, True)[:, 0].astype(float)
                if cv2.contourArea(ap.astype(np.int32), True) > 0:
                    ap = ap[::-1]
                for i in range(len(ap)):
                    p, q = ap[i], ap[(i + 1) % len(ap)]
                    ln = np.linalg.norm(q - p)
                    if ln < 9:
                        continue
                    u = (q - p) / ln; nn = np.array([u[1], -u[0]])
                    c = (p + q) / 2 + nn * 4
                    if not (0 <= int(c[1]) < m.shape[0] and 0 <= int(c[0]) < m.shape[1] and capa[int(c[1]), int(c[0])]):
                        nn = -nn
                    s = rng.uniform(1, 3)
                    while s < ln - 7:
                        ww = min(rng.uniform(w0, w1), ln - s + 4); dd = rng.uniform(d0, d1) * (.9 if vuelta else 1)
                        if ww < 9:
                            break
                        ok = False
                        for f in (1, .75, .52):
                            D = dd * f; ce = p + u * (s + ww / 2) + nn * (D / 2 + 1.5)
                            j = rng.uniform(-.05, .05) if True else rng.uniform(-.2, .2)
                            uu = u * np.cos(j) + nn * np.sin(j); vv = np.array([-uu[1], uu[0]])
                            hw, hd = ww / 2 - .6, D / 2
                            r = np.array([ce - uu * hw - vv * hd, ce + uu * hw - vv * hd, ce + uu * hw + vv * hd, ce - uu * hw + vv * hd])
                            a0 = np.floor(r.min(0)).astype(int); a1 = np.ceil(r.max(0)).astype(int) + 1
                            a0 = np.maximum(a0, 0); a1 = np.minimum(a1, [m.shape[1], m.shape[0]])
                            if (a1 - a0 < 3).any():
                                continue
                            t = np.zeros((a1[1] - a0[1], a1[0] - a0[0]), np.uint8)
                            cv2.fillConvexPoly(t, np.round((r - a0) * 16).astype(np.int32), 1, shift=4)
                            if (t & oc[a0[1]:a1[1], a0[0]:a1[0]]).sum() <= .05 * t.sum():
                                ok = True; break
                        if ok:
                            if rng.random() > huec * (1.6 if vuelta else .6):
                                oc[a0[1]:a1[1], a0[0]:a1[0]] |= t
                                casas.append((ce[0] + x0 - 2, ce[1] + y0 - 2, hw, hd, np.arctan2(uu[1], uu[0]), b))
                            else:
                                oc[a0[1]:a1[1], a0[0]:a1[0]] |= t
                                verde[a0[1] + y0 - 2:a1[1] + y0 - 2, a0[0] + x0 - 2:a1[0] + x0 - 2] |= t[:max(0, H - (a0[1] + y0 - 2)), :]
                            s += ww + (rng.uniform(4, 9) if rng.random() < .1 else 0)
                        else:
                            s += 6
            # siguiente anillo interior
            capa = cv2.erode((1 - oc).astype(np.uint8), np.ones((5, 5)))
            if capa.sum() < 500:
                break
    print('casas', len(casas))
    return casas, verde


LUZ = np.array([-.62, -.78])


class V:
    def __init__(s, im):
        s.im = im; s.sb = np.zeros(im.shape[:2], np.uint8)

    def poly(s, p, col, im=None):
        cv2.fillPoly(s.im if im is None else im, [np.round(np.array(p) * S * 16).astype(np.int32)], tuple(float(v) for v in np.clip(col, 0, 255)) if im is None else col, cv2.LINE_AA, shift=4)

    def som(s, p, h):
        p = np.array(p, float); d = np.array([.62, .78]) * h
        hull = cv2.convexHull(np.vstack([p, p + d]).astype(np.float32))[:, 0]
        s.poly(hull, 255, s.sb)

    def aplica(s, k=.46):
        for y in range(0, s.sb.shape[0], 1000):
            b = cv2.GaussianBlur(s.sb[max(0, y - 8):y + 1008], (0, 0), 1.3)[(8 if y else 0):][:min(1000, s.sb.shape[0] - y)].astype(np.float32) / 255 * k
            z = s.im[y:y + 1000].astype(np.float32)
            s.im[y:y + 1000] = (z * (1 - b[..., None]) + np.array([14, 20, 44]) * b[..., None] * .55).astype(np.uint8)
        s.sb[:] = 0


def rect(x, y, hw, hd, a):
    u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, y])
    return c - u * hw - v * hd, c + u * hw - v * hd, c + u * hw + v * hd, c - u * hw + v * hd, u, v


def techo(q, x, y, hw, hd, a, col, cad=.0):
    """tejado a dos aguas (o a cuatro si cad>0)"""
    if hd > hw:
        hw, hd, a = hd, hw, a + np.pi / 2
    p0, p1, p2, p3, u, v = rect(x, y, hw, hd, a)
    c = np.array([x, y]); k = hw - hd * cad if cad else hw
    r0, r1 = c - u * k, c + u * k
    s1 = float(np.dot(-v, LUZ)); s2 = -s1
    f = lambda s: .80 + .34 * s
    q.poly([p0, p1, r1, r0], col * f(s1)); q.poly([p3, p2, r1, r0], col * f(s2))
    if cad:
        t = float(np.dot(-u, LUZ)); q.poly([p0, r0, p3], col * f(t)); q.poly([p1, r1, p2], col * f(-t))
    pt = lambda z: tuple(np.round(z * S * 16).astype(int).tolist())
    cv2.line(q.im, pt(r0), pt(r1), tuple((col * 1.22).clip(0, 255).tolist()), 1, cv2.LINE_AA, 4)
    cv2.polylines(q.im, [np.round(np.array([p0, p1, p2, p3]) * S * 16).astype(np.int32)], True, tuple((col * .42).tolist()), 1, cv2.LINE_AA, 4)


def cono(q, x, y, r, col, dom=False):
    n = 20; a = np.linspace(0, 2 * np.pi, n + 1); c = np.array([x, y]); P = np.c_[np.cos(a), np.sin(a)]
    q.poly(c + P * (r + 1.3), hexc('#4a4238'))
    q.poly(c + P * r, hexc('#cdc3ae'))
    R2 = r * .84
    if dom:
        for i, t in enumerate(np.linspace(1, .08, 12)):
            q.poly(c + LUZ * R2 * (1 - t) * .5 + P * R2 * t, col * (.66 + .62 * (1 - t)))
    else:
        for i in range(n):
            m = (a[i] + a[i + 1]) / 2
            q.poly([c, c + P[i] * R2, c + P[i + 1] * R2], col * (.8 + .36 * float(np.dot([np.cos(m), np.sin(m)], LUZ))))


def muro(q, p, w=8, sombra=False, sm=None):
    p = np.array(p, float)
    for a, b in zip(p[:-1], p[1:]):
        d = b - a; l = np.linalg.norm(d)
        if l < 1:
            continue
        ang = np.arctan2(d[1], d[0]); c = (a + b) / 2
        r = rect(c[0], c[1], l / 2 + w * .3, w / 2, ang)
        if sombra:
            q.som(r[:4], 13); continue
        q.poly(r[:4], hexc('#5a5145'))
        r2 = rect(c[0], c[1], l / 2 + w * .3, w / 2 - 1.1, ang); q.poly(r2[:4], hexc('#cfc3a8'))
        n = r[5]; k = 1 if np.dot(n, LUZ) < 0 else -1
        r3 = rect(*(c + n * k * (w / 2 - 2.2)), l / 2, .8, ang); q.poly(r3[:4], hexc('#8d816c'))
        for t in np.arange(4, l - 3, 6):
            z = a + d / l * t + n * (w / 2 - 1.3); q.poly(rect(z[0], z[1], 1.4, .9, ang)[:4], hexc('#efe6d0'))
            z = a + d / l * t - n * (w / 2 - 1.3); q.poly(rect(z[0], z[1], 1.4, .9, ang)[:4], hexc('#efe6d0'))


def circ(x, y, r):
    a = np.linspace(0, 6.283, 14); return np.c_[x + np.cos(a) * r, y + np.sin(a) * r]



def suelo_superficie(F, hierba='#a9c06c', nieve=0., matas=True, arido=0.):
    """terreno al aire libre. nieve = 0..1; matas = arbustos sueltos; col = colina; arido = 0..1, con fe = vega fértil. Campos posibles en F: land, ur, st, plaza, mt (monte), bo (bosque), ro (camino), fa (cultivos), park, gra, gp, lodo, cl, cl2 (acantilados)"""
    nada = {'cl': 1e3, 'cl2': 1e3, 'land': 1e3}
    def f(X, Y, g0):
        g = lambda k: g0(k) if k in F else np.full(X.shape, nada.get(k, -1e3), np.float32)
        fine = samp(N['fine'], X, Y); mid = samp(N['mid'], X, Y); lo = samp(N['lo'], X, Y)
        r2 = samp(N['r2'], X, Y); r3 = samp(N['r3'], X, Y)
        e = mid * 4 + fine * 1.2
        land = g('land') + (fine * 1.2 + r3 * 1.2) * (1 - ss(-20, -5, g('ur')))
        isl = ss(-.3, .3, land)
        urb = ss(-2, 2, g('ur'))
        mtd = g('mt') + e * 1.5
        mt = ss(-22, 25, mtd); core = np.clip(mtd / 150, 0, 1)
        r = np.zeros_like(X); amp, prev = .62, 1.
        for i in range(5):
            n = 1 - np.abs(samp(N['r%d' % i], X * .42 + mid * 5 + fine * (1.2 if i < 4 else 0), Y * .42 + lo * 5 + samp(N['h'], X, Y) * 3)) * .95
            n = np.clip(n, -.6, 1); n = np.where(n > 0, n * n, n * .3); r += n * amp * prev
            prev = np.clip(.35 + n * .9, .1, 1.1); amp *= (1.25 if i == 0 else .6)
        c1, c2 = g('cl') + e * .9 + r3 * 1.5, g('cl2') + e * .9 + r3 * 1.5
        fuera = (1 - urb) * ss(6, 30, land)
        baja = 1.
        esc = np.maximum(ss(-22, -14, c1) * ss(10, 0, c1) * baja, ss(-20, -12, c2) * ss(8, 0, c2)) * fuera
        cl = np.minimum(np.abs(c1), np.abs(c2))
        cos = ss(16, 3, land) * (1 - urb) * ss(0, 2, land)
        Z = (lo * 1.2 + mid * 1.1 + fine * .16) * (1 - urb * .92) + mt * (6 + 26 * r + core * (70 + 74 * r)) * (1 - urb)
        Z += 34 * ss(-70, 8, g('col') + e * 2) * (1 - urb * .0)
        Z += 26 * (1 - ss(3, -20, c1) * baja) + 22 * (1 - ss(3, -18, c2)) + esc * (r3 * 1.6 + r2 * 2)
        fa = ss(-1, 2, g('fa')); ang = np.floor((X + Y * .2) / 210) * 1.3
        Z += fa * np.sin((X * np.cos(ang) + Y * np.sin(ang)) * .75) * .5
        bos = ss(1.25, 1.6, samp(N['mid'], X * 1.3 + 400, Y * 1.3) * .8 + lo * .3) * (1 - urb) * (land > 10) * (1 - ss(-12, 0, g('ro'))) * (1 - fa) * (cl > 24) * (1 - ss(.35, .6, mt)) * matas
        bos = np.maximum(bos, ss(0, 4, g('bo') + e * 1.5) * (1 - urb) * (land > 6) * (1 - ss(-10, -2, g('ro'))))
        gr = ss(-2, 2, g('gra')); pk = ss(-1, 1, g('park')); gp = ss(-1.5, .5, g('gp')) * gr
        bos = np.maximum(bos, np.maximum(gr * (samp(N['r2'], X * 1.2, Y * 1.2) > 1.0), pk * (r2 > .15)) * (1 - gp))
        Tn, tid = R.trees(X, Y, 9.5)
        bos = bos * (Tn > .12)
        Z += bos * Tn * 6
        gy, gx = np.gradient(Z, 1 / S)
        nz = 1 / np.sqrt(1 + (gx * .62)**2 + (gy * .62)**2)
        sh = np.clip((gx * .62 * .55 + gy * .62 * .62 + .56) * nz / .56, 0, 1.9)
        c = np.empty(X.shape + (3,), np.float32); c[:] = hexc(hierba)
        c = mix(c, '#c9cd80', np.clip(lo * .25 + mid * .18 + .5, 0, 1) * .75)
        c = mix(c, '#8aae5e', np.clip(-mid * .3, 0, 1) * .6)
        fc = np.where(((np.floor((X + Y * .2) / 210).astype(int) % 2) == 0)[..., None], hexc('#d3b766'), hexc('#9fae58'))
        c = c + (fc - c) * (fa * .85)[..., None]
        rock = mix(np.broadcast_to(hexc('#998d70'), c.shape).copy(), '#7a736a', ss(.5, 1.5, r))
        c = c + (rock - c) * np.clip(ss(.22, .5, mt * (.45 + r * .4)) * .95 + esc * .85 + cos * .22, 0, 1)[..., None]
        c = mix(c, '#eef1f2', ss(1.25, 1.5, r * (.25 + .75 * core) + core * .55) * mt * .85)
        if arido:
            ar = arido * (1 - ss(-70, 30, g('fe') + e * 4)); c = mix(c, '#e2c994', ar); c = mix(c, '#cfae78', ar * np.clip(.5 + mid * .3 + r2 * .3, 0, 1) * .5)
        if nieve: c = mix(c, '#edf2f5', nieve * np.clip(ss(-1.5, .5, mid * .7 + lo * .5 + r2 * .25) * (.72 + .28 * ss(-.2, 1.2, mid)), 0, 1) * (1 - .45 * ss(.7, .2, r) * mt))
        c = mix(c, '#d3bf8e', ss(-6, 6, g('lodo') + e) * (1 - urb))
        c = mix(c, '#b59f74', ss(-6, 6, g('lodo') + e) * (1 - urb) * ss(.2, 1.2, r2 * .6 + mid * .5) * .6)
        c = mix(c, '#b3905c' if arido else '#d8c391', ss(-3, 1, g('ro')) * (1 - urb))
        # ciudad: patios, calles, plazas
        pat = mix(np.broadcast_to(hexc('#c3b187'), c.shape).copy(), '#a59467', np.clip(mid * .4 + fine * .15, 0, 1))
        c = c + (pat - c) * urb[..., None]
        c = mix(c, '#8fb057', pk * .9)
        f, fid = R.cells(X, Y, 5.2)
        pav = mix(np.broadcast_to(hexc('#d6cbb0'), c.shape).copy(), '#bdb196', fid * .7)
        pav = mix(pav, '#9a8f78', ss(.14, .02, f) * .55)
        std = g('st')
        c = c + (pav - c) * (ss(-1, 1, std))[..., None]
        c = mix(c, '#8f8468', ss(1.6, .2, np.abs(std)) * urb * .55)
        c = c + (pav * np.array([1.02, .98, .9], np.float32) - c) * (ss(-1, 1, g('plaza')) * urb * .95)[..., None]
        c = mix(c, '#93b45f', gr); c = mix(c, '#d9c99b', gp * .95)
        # copas
        tc = mix(np.broadcast_to(hexc('#4f8a3f'), c.shape).copy(), '#7aa84a', tid * .6)
        if nieve: tc = mix(mix(tc, '#33604c', np.full(X.shape, nieve * .75, np.float32)), '#eef4f6', nieve * ss(.55, .95, Tn) * .8)
        c = c + (tc - c) * bos[..., None]
        kk = np.where(sh < 1, .32 + .68 * sh, 1 + (sh - 1) * .42)
        c = c * kk[..., None]; c *= (1 + fine * .014)[..., None]
        c = mix(c, '#dbe6ea' if nieve else '#ecdca4', ss(8, 2, land) * (1 - urb) * (1 - ss(.15, .5, mt)) * .85)
        dep = -land
        wc = np.empty_like(c); wc[:] = hexc('#a9dcd8')
        wc = mix(wc, '#64b7c8', ss(0, 38, dep)); wc = mix(wc, '#3f93b4', ss(28, 130, dep)); wc = mix(wc, '#2c749d', ss(110, 420, dep + lo * 30))
        for q, al in ((8, .55), (18, .36), (31, .2)):
            wc = mix(wc, '#e8f7f2', ss(1.1, .2, np.abs(dep - q + fine * .5)) * al)
        wc *= (1 + (samp(N['r4'], X * .45, Y * 1.5) + samp(N['r3'], X * .5, Y * 1.4)) * .011 + lo * .012)[..., None]
        out = wc + (c - wc) * isl[..., None]
        out = mix(out, '#33403c', ss(1.3, .1, np.abs(land)) * .7)
        return out
    return f


COL = dict(rosa='#d98a95', oro='#e0b040', azul='#3f78b8', cobre='#b8703c', blanco='#e6e2d6', gris='#8d929a', verde='#4f9068', rojo='#b03a2c')


def singular(q, s, fase):
    x, y = s['x'], s['y']; t = s['e'].split()
    col = hexc(COL[t[1]]) if len(t) > 1 else hexc('#7d8aa0')
    if t[0] == 'domo':
        if fase: q.som(rect(x, y, 26, 26, .1)[:4], 12); q.som(circ(x, y, 18), 26); return
        techo(q, x, y, 26, 22, .1, hexc('#d8d0be'), .8)
        for dx, dy in ((-22, -18), (22, -18), (-22, 18), (22, 18)): cono(q, x + dx, y + dy, 6, col)
        cono(q, x, y, 17, col, True)
    elif t[0] == 'cruz':
        k = 1.35 if s['k'] == 2 else 1
        if fase: q.som(rect(x, y, 32 * k, 11 * k, 1.5)[:4], 20); q.som(rect(x, y - 4, 22 * k, 9 * k, 0)[:4], 18); q.som(circ(x, y + 26 * k, 8), 34); return
        techo(q, x, y - 4, 23 * k, 9 * k, 0, col); techo(q, x, y, 32 * k, 11 * k, 1.5, col)
        cono(q, x - 9 * k, y + 27 * k, 6.5 * k, col * .9); cono(q, x + 9 * k, y + 27 * k, 6.5 * k, col * .9)
    elif t[0] == 'torre':
        if fase: q.som(circ(x, y, 17), 44); return
        cono(q, x, y, 24, hexc('#c9c0ac'), False); cono(q, x, y, 15, col)
    elif t[0] == 'gran':
        if fase: q.som(rect(x, y, 27, 18, .25)[:4], 17); return
        techo(q, x, y, 27, 17, .25, col); techo(q, x + 8, y + 12, 13, 9, .25 + 1.57, col * .94)
    elif t[0] == 'villa':
        if fase: q.som(rect(x, y, 22, 14, .1)[:4], 14); return
        muro(q, np.array([(-30, -26), (30, -26), (30, 26), (-30, 26), (-30, -26)]) + (x, y), 4)
        techo(q, x, y - 6, 20, 10, .1, col, .6); techo(q, x - 14, y + 6, 13, 7, 1.67, col, .0); cono(q, x + 20, y - 6, 7, col)


def sombra_casas(q, casas, h0=6, h1=13):
    for x, y, hw, hd, a, b in casas: q.som(rect(x, y, hw, hd, a)[:4], rng.uniform(h0, h1))


def dibuja_casas(q, casas, PAL):
    for x, y, hw, hd, a, b in casas:
        col = hexc(PAL[b][rng.integers(len(PAL[b]))]) * rng.uniform(.88, 1.1); z = rng.random(); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]])
        if z < .2 and min(hw, hd) > 8:
            techo(q, x, y, hw, hd * .62, a, col); techo(q, *(np.array([x, y]) + u * hw * .55 * (1 if rng.random() < .5 else -1)), hw * .42, hd, a, col * .96)
        else: techo(q, x, y, hw, hd, a, col, .75 if z > .72 else 0)
        if rng.random() < .55:
            p = np.array([x, y]) + u * hw * rng.uniform(-.6, .6) + v * hd * rng.uniform(-.3, .3); q.poly(rect(p[0], p[1], 1.5, 1.5, a)[:4], hexc('#4b3a34')); q.poly(rect(p[0] - .4, p[1] - .4, .8, .8, a)[:4], hexc('#d8c8b0'))


def dibuja_azoteas(q, casas, PAL, TOL=('#b8433a', '#3a7f9c', '#d8a03a', '#4f8f6a', '#8a4f8c')):
    """casas del sur: tejado plano con pretil, toldos y alguna cúpula"""
    for x, y, hw, hd, a, b in casas:
        col = hexc(PAL[b][rng.integers(len(PAL[b]))]) * rng.uniform(.9, 1.07); c = np.array([x, y]); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); z = rng.random()
        q.poly(rect(x, y, hw, hd, a)[:4], col * 1.12); q.poly(rect(x, y, hw - 1.5, hd - 1.5, a)[:4], col * .74); q.poly(rect(x + .9, y + .9, hw - 2.2, hd - 2.2, a)[:4], col * .95)
        if z < .4: p = c + u * hw * .45 * rng.choice([-1, 1]) + v * hd * .3 * rng.choice([-1, 1]); k = min(hw, hd) * .42; q.poly(rect(*(p + 1.5), k, k * .8, a)[:4], col * .6); q.poly(rect(*p, k, k * .8, a)[:4], col * 1.16)
        elif z < .52: p = c + u * hw * .3 * rng.choice([-1, 1]); t = hexc(TOL[rng.integers(len(TOL))]); q.poly(rect(*p, hw * .5, hd * .55, a)[:4], t); q.poly(rect(*(p + v * hd * .27), hw * .5, hd * .26, a)[:4], t * 1.2)
        elif z < .57 and min(hw, hd) > 9: cono(q, x, y, min(hw, hd) * .6, hexc(['#e8dcc0', '#4f9fb0', '#d8b050'][rng.integers(3)]), True)


def torres_de(muros, puertas, paso=200):
    t = []
    for w in muros:
        w = np.array(w, float)
        for a, b in zip(w[:-1], w[1:]):
            n = int(np.linalg.norm(b - a) // paso); t += [tuple(a + (b - a) * i / (n + 1)) for i in range(n + 1)]
        t.append(tuple(w[-1]))
    return [p for p in t if all(np.hypot(p[0] - g[0], p[1] - g[1]) > 30 for g in puertas)]


def murallas(q, muros, puertas, sombra, col='#8a5a48'):
    """puertas = [(x, y, angulo en grados)]"""
    T = torres_de(muros, puertas)
    if sombra:
        for w in muros: muro(q, w, 9, True)
        for x, y in T: q.som(circ(x, y, 9), 18)
        return
    for w in muros: muro(q, w, 9)
    for x, y in T: cono(q, x, y, 9.5, hexc(col))
    for x, y, a in puertas:
        a = np.deg2rad(a); u = np.array([np.cos(a), np.sin(a)]); techo(q, x, y, 26, 12, a, hexc(col) * 1.05)
        for s in (-1, 1): cono(q, *(np.array([x, y]) + u * 27 * s), 13, hexc(col))


def muros_barrio(q, polis, st, w=6, sombra=False):
    """murallas interiores que se abren donde las cruza una calle (st = máscara de calles)"""
    for p in polis:
        p = np.array(list(p) + [p[0]], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], int(d[-1] / 6)); Q = np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
        ok = [st[min(max(int(y), 0), st.shape[0] - 1), min(max(int(x), 0), st.shape[1] - 1)] == 0 for x, y in Q]; i = 0
        while i < len(Q):
            if not ok[i]: i += 1; continue
            j = i
            while j + 1 < len(Q) and ok[j + 1]: j += 1
            if j - i > 2: muro(q, Q[i:j + 1:3] if (j - i) > 6 else Q[i:j + 1], w, sombra)
            i = j + 1


def empalizada(q, p, puertas, sombra=False):
    """doble muralla de troncos con pasarela; puertas = [(x, y, angulo)]"""
    p = np.array(p, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(d[-1] / 5); t = np.linspace(0, d[-1], n); Q = np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
    v = np.gradient(Q, axis=0); v /= np.linalg.norm(v, axis=1)[:, None]; u = np.c_[-v[:, 1], v[:, 0]]
    lib = [all(np.hypot(*(z - (a, b))) > 22 for a, b, _ in puertas) for z in Q]
    for z, w, k, ok in zip(Q, u, v, lib):
        if not ok: continue
        if sombra: q.som(circ(*z, 7), 13); continue
        q.poly(rect(*z, 3, 6, np.arctan2(k[1], k[0]))[:4], hexc('#a9804f') * rng.uniform(.88, 1.08))
    if not sombra:
        for z, w, ok in zip(Q, u, lib):
            if ok:
                for s in (-1, 1): q.poly(circ(*(z + w * 6.5 * s), 2.9), hexc('#4a3322')); q.poly(circ(*(z + w * 6.5 * s - .5), 2.1), hexc('#b98f5c') * rng.uniform(.85, 1.1))
    for x, y, a in puertas:
        a = np.deg2rad(a); k = np.array([np.cos(a), np.sin(a)])
        if sombra: q.som(rect(x, y, 26, 9, a)[:4], 18); continue
        q.poly(rect(x, y, 16, 5, a)[:4], hexc('#5a3c26')); q.poly(rect(x, y, 15, 2, a)[:4], hexc('#c79a62'))
        for s in (-1, 1): z = np.array([x, y]) + k * 22 * s; techo(q, *z, 9, 9, a, hexc('#e4ebef'), .9)


def muelle(q, p0, p1, w=8, sombra=False):
    p0, p1 = np.array(p0, float), np.array(p1, float); v = p1 - p0; ln = np.linalg.norm(v); m = (p0 + p1) / 2; an = np.arctan2(v[1], v[0]); mad = hexc('#9a7650')
    if sombra: return q.som(rect(*m, ln / 2, w, an)[:4], 4)
    q.poly(rect(*m, ln / 2, w + .6, an)[:4], mad * .5); q.poly(rect(*m, ln / 2 - .8, w - .4, an)[:4], mad)
    for t in np.arange(3, ln, 4.5): z = p0 + v / ln * t; q.poly(rect(z[0], z[1], .5, w - .6, an)[:4], mad * .72)


def puente(q, a, b, w=11, sombra=False, piedra='#c9c0aa', pilas=46):
    """puente de piedra con tajamares entre a y b"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; n = np.linalg.norm(v); an = np.arctan2(v[1], v[0]); m = (a + b) / 2; c = hexc(piedra)
    if sombra: return q.som(rect(*m, n / 2, w, an)[:4], 15)
    for t in np.arange(pilas * .6, n - pilas * .3, pilas): q.poly(rect(*(a + v / n * t), 6, w + 5, an)[:4], c * .62)
    for k, t in ((w, .5), (w - 1, 1.04), (w - 3.4, .86)): q.poly(rect(*m, n / 2 + 2, k, an)[:4], c * t)
    for t in np.arange(6, n, 9): q.poly(rect(*(a + v / n * t), .5, w - 3.6, an)[:4], c * .7)


def barco(q, X, Y, a, k=1, sombra=False, obra=False):
    t = np.array([(-20, 0), (-19, -5), (-6, -7), (8, -6), (22, 0), (8, 6), (-6, 7), (-19, 5)]) * k; ro = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); c = np.array([X, Y], float); p = t @ ro + c
    if sombra: return q.som(p, 10 * k)
    q.poly((p - c) * 1.07 + c, hexc('#3c2a1c')); q.poly(p, hexc('#8a5f3a'))
    if obra:  # casco en construcción: cuadernas
        q.poly((p - c) * .84 + c, hexc('#4a3322'))
        for d in np.arange(-15, 18, 4): q.poly(np.array([(d, -6), (d + 1.3, -6), (d + 1.3, 6), (d, 6)]) * k @ ro + c, hexc('#c79a62'))
        return
    q.poly((p - c) * .74 + c, hexc('#b98a58'))
    for dx, w in ((-9, 11), (5, 13)):
        q.poly(np.array([(dx - 1, -w), (dx + 4, -w * .5), (dx + 5.5, 0), (dx + 4, w * .5), (dx - 1, w)]) * k @ ro + c, hexc('#f3ecda')); q.poly(np.array([(dx - 1.6, -w), (dx + .2, -w), (dx + .2, w), (dx - 1.6, w)]) * k @ ro + c, hexc('#6b4a2c'))


def arboles(q, pts, sombra=False, TONOS=('#4f8a3f', '#5f9a48', '#3f7a45', '#7aa84a')):
    """copas sueltas: pts = [(x, y, r)]"""
    for i, (x, y, r) in enumerate(pts):
        if sombra: q.som(circ(x, y, r), r * 1.4); continue
        c = hexc(TONOS[i % len(TONOS)])
        for k, t in ((1, .66), (.84, .95), (.5, 1.2)): q.poly(circ(x - (1 - k) * r * .45, y - (1 - k) * r * .55, r * k), c * t)


def luz_magica(im, p, col, k=.5):
    """polígono translúcido sobre la imagen (puentes de fuerza, barreras...)"""
    t = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(t, [np.round(np.array(p) * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); y0, y1 = max(0, int(min(z[1] for z in p) * S) - 3), int(max(z[1] for z in p) * S) + 3; x0, x1 = max(0, int(min(z[0] for z in p) * S) - 3), int(max(z[0] for z in p) * S) + 3
    a = t[y0:y1, x0:x1, None].astype(np.float32) / 255 * k; r = im[y0:y1, x0:x1]; im[y0:y1, x0:x1] = np.clip(r + (hexc(col) - r) * a, 0, 255).astype(np.uint8)


def puestos(q, x0, y0, rx, ry, n):
    for _ in range(n):
        t, k = rng.uniform(0, 6.28), np.sqrt(rng.uniform(0, 1)); c = hexc(['#c8382c', '#2f7fb8', '#e0b040', '#4f9a58', '#f0e8d8', '#b0509a'][rng.integers(6)])
        r = rect(x0 + np.cos(t) * k * rx, y0 + np.sin(t) * k * ry, 4.6, 3.6, rng.uniform(-.2, .2)); q.poly([p + (1.6, 2) for p in r[:4]], hexc('#7d7156')); q.poly(r[:4], c); q.poly([r[0], r[1], (r[1] + r[2]) / 2, (r[0] + r[3]) / 2], c * 1.18)

class Brillo:
    """luces de antorchas, fraguas... pon() las acumula y aplica() las suma a la imagen"""
    def __init__(s, W, H): s.W, s.H = W, H; s.g = np.zeros((H // 4 + 1, W // 4 + 1, 3), np.float32)
    def pon(s, x, y, r, col, k):
        t = np.zeros(s.g.shape[:2], np.uint8); cv2.circle(t, (int(x / 4), int(y / 4)), max(1, int(r / 4)), 1, -1); s.g += t[..., None] * hexc(col) * k
    def aplica(s, im):
        G = cv2.GaussianBlur(s.g, (0, 0), 13) + cv2.GaussianBlur(s.g, (0, 0), 4) * .5
        for y in range(0, s.H * 2, 500):
            X, Y = np.meshgrid((np.arange(s.W * 2) / 8).astype(np.float32), (np.arange(y, min(y + 500, s.H * 2)) / 8).astype(np.float32)); g = cv2.remap(G, X, Y, cv2.INTER_LINEAR)
            im[y:y + 500] = np.clip(im[y:y + 500].astype(np.float32) * (1 + g / 200) + g * .4, 0, 255).astype(np.uint8)


def guardar(full, dr):
    os.makedirs('../docs/' + dr, exist_ok=True)
    T = 2000; z = 3; im = full; niv = []
    while True:
        h, w = im.shape[:2]
        niv.insert(0, [.25 * 2 ** z, 1 if z == 0 else -(-w // T), 1 if z == 0 else -(-h // T)])
        if z == 0:
            cv2.imwrite(f'../docs/{dr}/0.webp', im[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 84]); break
        for j in range(-(-h // T)):
            for i in range(-(-w // T)):
                cv2.imwrite(f'../docs/{dr}/{z}_{i}_{j}.webp', im[j * T:j * T + T, i * T:i * T + T, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80 if z == 3 else 82])
        im = cv2.resize(im, (w // 2, h // 2), interpolation=cv2.INTER_AREA); z -= 1
    return niv




def leer(f):
    out = []
    for ln in open(f):
        if ln[0] == '#' or not ln.strip(): continue
        p = [x.strip() for x in ln.split('|')]; x, y = map(float, p[0].split())
        out.append(dict(x=x, y=y, t=p[1], k=int(p[2]), n=p[3], o=p[4], r=p[5], d=p[6], e=p[7] if len(p) > 7 else ''))
    return out


def registrar(clave, pre, sites, streets, meta):
    """escribe las fichas y da de alta la ciudad en site/mapas.json; streets = [(clase, nombre, original, puntos, ficha)]"""
    out = []; seen = set()
    for s in sites:
        i = pre + '-' + slug(s['n']); assert i not in seen, i; seen.add(i)
        out.append(dict(id=i, x=round(s['x']), y=round(s['y']), t=s['t'], k=s['k'], n=s['n'], o=s['o'], r=s['r'], d=s['d'].split('##')[0], **({'s': s['d'].split('##')[1]} if '##' in s['d'] else {})))
    for c, es, en, p, d in streets:
        if not es: continue
        i = pre + '-' + slug(es); assert i not in seen, i; seen.add(i)
        q = spline(p, 8); le = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(1, int(le[-1] // 1300)); et = []
        for j in range(n):
            k = int(np.searchsorted(le, le[-1] * (j + .5) / n)); a, b = q[max(0, k - 5)], q[min(len(q) - 1, k + 5)]
            an = (np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])) + 90) % 180 - 90; et.append([round(float(q[k][0])), round(float(q[k][1])), round(float(an))])
        m = et[len(et) // 2]; out.append(dict(id=i, x=m[0], y=m[1], t='C', k=2 if c == 'a' else 3, n=es, o=en, r='Calles', d=d, e=et))
    open(f'../docs/{clave}.json', 'w').write('[\n' + ',\n'.join(json.dumps(o, ensure_ascii=False) for o in out) + '\n]\n')
    f = '../docs/mapas.json'; M = json.load(open(f)) if os.path.exists(f) else {}
    M[clave] = dict(meta, lug=clave + '.json'); json.dump(M, open(f, 'w'), ensure_ascii=False, indent=1); print(clave, len(out), 'lugares')
