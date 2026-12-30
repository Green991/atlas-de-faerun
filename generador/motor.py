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
        out.append(dict(id=i, x=round(s['x']), y=round(s['y']), t=s['t'], k=s['k'], n=s['n'], o=s['o'], r=s['r'], d=s['d']))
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
