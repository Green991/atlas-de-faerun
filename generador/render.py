import numpy as np, cv2, sys, os, pickle
from numba import njit, prange
import geo
from geo import W, H

F = 2  # campos a media resolucion
PAD = 200
fw, fh = (W + 2 * PAD) // F, (H + 2 * PAD) // F
SH = 4


def tofield(pts):
    a = (np.array(pts, float) + PAD) / F
    return np.round(a * (1 << SH)).astype(np.int32).reshape(-1, 1, 2)


def spline(pts, step=6, closed=False):
    p = np.array(pts, float)
    n = len(p)
    if n < 3:
        return p
    out = []
    rng = range(n if closed else n - 1)
    for i in rng:
        if closed:
            a, b, c, d = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        else:
            a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n - 1)]
        L = np.linalg.norm(c - b)
        if L < 1e-6:
            continue
        k = max(2, int(L / step))
        t = np.linspace(0, 1, k, endpoint=False)[:, None]
        # tension 0.8 para no pasarse en esquinas
        m1, m2 = (c - a) * .4, (d - b) * .4
        nm = L * 1.2
        for m in (m1, m2):
            l = np.linalg.norm(m)
            if l > nm:
                m *= nm / l
        out.append((2 * t**3 - 3 * t**2 + 1) * b + (t**3 - 2 * t**2 + t) * m1 + (-2 * t**3 + 3 * t**2) * c + (t**3 - t**2) * m2)
    if not closed:
        out.append(p[-1:])
    return np.vstack(out)


def sdf(mask):
    m = (mask > 0).astype(np.uint8)
    return ((cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)) * F).astype(np.float32)


def polys(ps, smooth=True, base=None):
    m = np.zeros((fh, fw), np.uint8) if base is None else base
    for p in ps:
        q = spline(p, closed=True) if smooth else p
        cv2.fillPoly(m, [tofield(q)], 1, shift=SH)
    return m


def strokes(ss):
    m = np.zeros((fh, fw), np.uint8)
    for r, pts in ss:
        q = spline(pts) if len(pts) > 2 else np.array(pts, float)
        t = max(1, int(round(2 * r / F)))
        if len(q) == 1:
            c = tofield(q)[0, 0]
            cv2.circle(m, tuple(int(v) for v in c), int(r / F * (1 << SH)), 1, -1, shift=SH)
        else:
            cv2.polylines(m, [tofield(q)], False, 1, t, shift=SH)
    return m


def noise(n, lo, hi, beta, seed):
    """ruido periodico n x n con longitudes de onda entre lo y hi pixeles"""
    rng = np.random.default_rng(seed)
    f = np.fft.rfft2(rng.standard_normal((n, n)).astype(np.float32))
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.rfftfreq(n)[None]
    k = np.sqrt(fx**2 + fy**2)
    k[0, 0] = 1
    a = k**(-beta) * (k > 1 / hi) * (k < 1 / lo)
    o = np.fft.irfft2(f * a, s=(n, n)).astype(np.float32)
    return o / o.std()


def build():
    land = polys(geo.lands)
    for x, y, r in geo.isles:
        rng = np.random.default_rng(int(x * 7 + y))
        ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        rr = r * rng.uniform(.7, 1.25, 10)
        rot = rng.uniform(0, 3.14)
        ex, ey = np.cos(ang) * rr * 1.15, np.sin(ang) * rr * .85
        p = np.c_[x + ex * np.cos(rot) - ey * np.sin(rot), y + ex * np.sin(rot) + ey * np.cos(rot)]
        polys([p], base=land)
    # aguas interiores, sin tapar islas
    wat = polys(geo.waters)
    isl = np.zeros_like(land)
    for x, y, r in geo.isles:
        c = tofield([(x, y)])[0, 0]
    il = polys(geo.lands[1:])
    for x, y, r in geo.isles:
        rng = np.random.default_rng(int(x * 7 + y))
        ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        rr = r * rng.uniform(.7, 1.25, 10)
        rot = rng.uniform(0, 3.14)
        ex, ey = np.cos(ang) * rr * 1.15, np.sin(ang) * rr * .85
        p = np.c_[x + ex * np.cos(rot) - ey * np.sin(rot), y + ex * np.sin(rot) + ey * np.cos(rot)]
        polys([p], base=il)
    land = ((land > 0) & ~((wat > 0) & (il == 0))).astype(np.uint8)
    for p in geo.lagos_isla:
        cv2.fillPoly(land, [tofield(spline(p, closed=True))], 0, shift=SH)
    d = dict(land=sdf(land))
    d['mt'] = sdf(strokes(geo.mountains))
    d['hill'] = sdf(strokes(geo.hills))
    d['fo'] = sdf(strokes(geo.forests))
    d['mar'] = sdf(strokes(geo.marshes))
    for k in ('deserts', 'ices', 'dry', 'arid', 'moors', 'rift', 'floes'):
        d[k] = sdf(polys(getattr(geo, k)))
    riv = np.full((fh, fw), 1e3, np.float32)
    for w, pts in geo.rivers:
        m = np.ones((fh, fw), np.uint8)
        q = spline(pts, 5)
        # meandros
        rng = np.random.default_rng(int(pts[0][0]))
        n = len(q)
        if n > 6:
            dd = np.gradient(q, axis=0)
            nn = np.c_[-dd[:, 1], dd[:, 0]] / (np.linalg.norm(dd, axis=1)[:, None] + 1e-6)
            s = np.arange(n) * 5.
            am = 5 * np.sin(s / 11 + rng.uniform(0, 6)) + 4 * np.sin(s / 23 + rng.uniform(0, 6))
            env = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 8, 0, 1)
            q = q + nn * (am * env)[:, None]
        cv2.polylines(m, [tofield(q)], False, 0, 1, shift=SH)
        dist = cv2.distanceTransform(m, cv2.DIST_L2, 5) * F - w * .42
        riv = np.minimum(riv, dist)
    d['riv'] = riv.astype(np.float32)
    return d


NB = 2048
N = {}


def noises():
    # unidades de mundo por pixel de textura = 1 salvo las finas
    N['w1x'] = noise(NB, 60, 220, 1.6, 1); N['w1y'] = noise(NB, 60, 220, 1.6, 2)
    N['w2x'] = noise(NB, 8, 60, 1.7, 3); N['w2y'] = noise(NB, 8, 60, 1.7, 4)
    N['lo'] = noise(NB, 150, 1000, 1.5, 5)
    N['mid'] = noise(NB, 20, 150, 1.5, 6)
    for i, wl in enumerate((90, 46, 23, 12, 6.5)):
        N['r%d' % i] = noise(NB, wl * .7, wl * 1.5, .5, 10 + i)
    N['fine'] = noise(NB, 2.2, 14, 1.0, 20)
    N['h'] = noise(NB, 22, 60, 1.0, 21)


def samp(a, X, Y, mul=1.0):
    n = a.shape[0]
    mx = np.mod(X * mul, n).astype(np.float32)
    my = np.mod(Y * mul, n).astype(np.float32)
    return cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def warp(X, Y):
    wx = samp(N['w1x'], X, Y) * 6 + samp(N['w2x'], X, Y) * 3.4 + samp(N['fine'], X + 300, Y) * .5
    wy = samp(N['w1y'], X, Y) * 6 + samp(N['w2y'], X, Y) * 3.4 + samp(N['fine'], X, Y + 700) * .5
    return wx, wy


def field(D, k, X, Y):
    return cv2.remap(D[k], ((X + PAD) / F).astype(np.float32), ((Y + PAD) / F).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


@njit(cache=True)
def h2(i, j, s):
    n = (i * 374761393 + j * 668265263 + s * 1442695041) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


@njit(parallel=True, cache=True)
def trees(X, Y, cell):
    h, w = X.shape
    o = np.zeros((h, w), np.float32)
    idn = np.zeros((h, w), np.float32)
    for a in prange(h):
        for b in range(w):
            x = X[a, b] / cell
            y = Y[a, b] / (cell * .86)
            j0 = int(np.floor(y))
            best = 0.
            bid = 0.
            for j in range(j0 - 1, j0 + 2):
                off = .5 * (j & 1)
                i0 = int(np.floor(x - off))
                for i in range(i0 - 1, i0 + 2):
                    cx = i + off + .5 + (h2(i, j, 1) - .5) * .55
                    cy = j + .5 + (h2(i, j, 2) - .5) * .55
                    r = .52 + .3 * h2(i, j, 3)
                    d = ((x - cx)**2 + ((y - cy) * .9)**2) / (r * r)
                    if d < 1:
                        v = np.sqrt(1 - d) * r + .25 * h2(i, j, 4)
                        if v > best:
                            best = v
                            bid = h2(i, j, 5)
            o[a, b] = best
            idn[a, b] = bid
    return o, idn


@njit(parallel=True, cache=True)
def cells(X, Y, cell):
    h, w = X.shape
    o = np.zeros((h, w), np.float32)
    idn = np.zeros((h, w), np.float32)
    for a in prange(h):
        for b in range(w):
            x = X[a, b] / cell
            y = Y[a, b] / cell
            i0 = int(np.floor(x)); j0 = int(np.floor(y))
            f1 = 9.; f2 = 9.; bid = 0.
            for j in range(j0 - 1, j0 + 2):
                for i in range(i0 - 1, i0 + 2):
                    d = np.sqrt((x - i - h2(i, j, 7))**2 + (y - j - h2(i, j, 8))**2)
                    if d < f1:
                        f2 = f1; f1 = d; bid = h2(i, j, 9)
                    elif d < f2:
                        f2 = d
            o[a, b] = f2 - f1
            idn[a, b] = bid
    return o, idn


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def mix(c, col, a):
    if isinstance(col, str):
        col = hexc(col)
    return c + (col - c) * a[..., None]


def tile(D, x0, y0, w, h, s):
    """dibuja la ventana [x0,x0+w/s] en w x h pixeles; margen de 4 px para gradientes"""
    m = 4
    xs = (np.arange(-m, w + m) + .5) / s + x0
    ys = (np.arange(-m, h + m) + .5) / s + y0
    X, Y = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
    wx, wy = warp(X, Y)
    A, B = X + wx, Y + wy
    g = lambda k: field(D, k, A, B)
    land = g('land')
    fine = samp(N['fine'], X, Y)
    mid = samp(N['mid'], X, Y)
    lo = samp(N['lo'], X, Y)
    e = mid * 5 + fine * 1.5  # bordes de bioma irregulares
    is_land = ss(-.5 / s, .5 / s, land)
    mtd = g('mt') + e * 1.1 + samp(N['r1'], X, Y) * 4 + samp(N['r0'], X, Y) * 7
    mt = ss(-10, 20, mtd)
    core = np.clip((mtd + 6) / 44, 0, 1)
    hi = ss(-8, 22, g('hill') + e)
    hi = np.maximum(hi, ss(-38, -4, g('mt') + e * 1.6) * .8)
    des = ss(-14, 14, g('deserts') + e * 1.6)
    ice = ss(-4, 4, g('ices') + e * 1.2)
    dry = ss(-30, 30, g('dry') + e * 3)
    ari = ss(-18, 18, g('arid') + e * 2)
    moor = ss(-14, 14, g('moors') + e * 1.5)
    mar = ss(-10, 12, g('mar') + e * 1.4)
    rif = ss(-5, 9, g('rift') + e * .7)
    fo_d = g('fo') + e * .9
    fo = ss(0, 1.5, fo_d) * (land > 5) * (1 - np.clip(ice * 1.4, 0, 1))
    wrx, wry = wx - samp(N['fine'], X + 300, Y) * .5, wy - samp(N['fine'], X, Y + 700) * .5
    riv = field(D, 'riv', X + wrx, Y + wry)
    north = ss(1500, 150, Y)
    # ---- relieve
    r = np.zeros_like(X)
    amp, prev = .62, 1.
    for i in range(5):
        n = 1 - np.abs(samp(N['r%d' % i], X + mid * 5 + fine * (1.2 if i < 4 else 0), Y + lo * 5 + samp(N['h'], X, Y) * 3)) * .95
        n = np.clip(n, -.6, 1)
        n = np.where(n > 0, n * n, n * .3)
        r += n * amp * prev
        prev = np.clip(.35 + n * .9, .1, 1.1)
        amp *= (1.25 if i == 0 else .6)
    hm = mt * (5 + 17 * r + core * (16 + 20 * r))
    hh = hi * (samp(N['h'], X, Y) * 3.6 + samp(N['r2'], X, Y) * 1.1 + 5)
    base = (lo * 1.5 + mid * 1.3 + fine * .2) * (1 - ice * .6)
    dune = np.sin((X * .16 + Y * .33) + mid * 1.9 + samp(N['r1'], X, Y) * .8)
    base = base + des * (1 - mt) * dune * .9 + dry * .25 * fine
    base = base + ice * (1 - mt) * (6 + samp(N['r1'], X, Y) * .35)
    base = base - rif * (24 - 5 * samp(N['r2'], X, Y))
    hh = hh * (1 - mt * .7)
    T, tid = trees(X, Y, 8.2)
    fo = fo * (1 - ss(.45, .75, mt)) * (T > .12)
    hf = fo * T * 5.2
    rv = np.where(land > 0, ss(1.2 / s, -.6 / s, riv), 0) * (1 - np.clip(ice * 1.2, 0, 1))
    Z = base + hm + hh + hf
    Z = Z * (1 - rv * .3) + ss(-2, 10, land) * 3
    gy, gx = np.gradient(Z, 1 / s)
    nz = 1 / np.sqrt(1 + (gx * .62)**2 + (gy * .62)**2)
    lx, ly, lz = -.55, -.62, .56
    sh = (-gx * .62 * lx - gy * .62 * ly + lz) * nz
    sh = np.clip(sh / lz, 0, 1.9)
    # ---- color de tierra
    c = np.empty(X.shape + (3,), np.float32)
    c[:] = hexc('#9fbd68')
    v = np.clip(lo * .22 + mid * .16 + .5, 0, 1)
    c = mix(c, '#c4cd7c', v * .75)
    c = mix(c, '#86ad5c', np.clip(-mid * .3, 0, 1) * .6)
    c = mix(c, '#b9c9a4', north * .75)
    c = mix(c, '#c9cf74', ss(3600, 5600, Y) * .4)
    c = mix(c, '#e2cb74', dry * .88)
    c = mix(c, '#cfae5a', dry * np.clip(.35 - mid * .3, 0, 1) * .6)
    c = mix(c, '#d1ab78', ari * .85)
    c = mix(c, '#b98a5e', ari * np.clip(mid * .35, 0, 1))
    c = mix(c, '#a6aa7c', moor * .85)
    c = mix(c, '#93809a', moor * np.clip(fine * .3 + mid * .25, 0, 1) * .55)
    c = mix(c, '#efd394', des)
    c = mix(c, '#dcae66', des * np.clip(.25 - mid * .35, 0, 1) * .7)
    c = mix(c, '#7da07a', mar * .8)
    pool = ss(.55, .85, samp(N['r2'], X, Y) * .7 + fine * .35) * mar * (land > 3)
    c = mix(c, '#5fa3ad', pool * .95)
    c = mix(c, '#b7ad6e', hi * .62 * (1 - north * .4))
    # montana: ladera, roca, nieve
    rock = mix(np.broadcast_to(hexc('#8f8468'), c.shape).copy(), '#6f6a66', ss(.5, 1.5, r))
    rock = mix(rock, '#a89a80', np.clip(mid * .4, 0, 1) * .6)
    c = c + (rock - c) * (ss(.12, .6, mt) * .95)[..., None]
    snowline = .92 - north * .62 - .06 * lo + ss(2600, 5200, Y) * .35
    c = mix(c, '#f7f9fb', ss(0, .2, r * (.25 + .75 * core) + core * .35 - snowline) * .95)
    c = mix(c, '#c98f62', rif * .95)
    c = mix(c, '#a8683f', rif * ss(8, 0, g('rift') + e * .7))
    # hielo
    crack = ss(.10, .0, np.abs(samp(N['r1'], X, Y) + fine * .08)) * ss(.1, .9, lo)
    icec = mix(np.broadcast_to(hexc('#f3f8fb'), c.shape).copy(), '#c3dbe8', np.clip(.35 + mid * .3, 0, 1) * .7)
    icec = mix(icec, '#8fbcd4', crack * .8)
    c = c + (icec - c) * (ice * (1 - ss(.3, .7, mt) * .75))[..., None]
    # bosque
    fc = mix(np.broadcast_to(hexc('#4f8a3f'), c.shape).copy(), '#7aa84a', tid * .55)
    fc = mix(fc, '#2f6b46', np.clip(.5 - lo * .4, 0, 1) * .6)
    fc = mix(fc, '#3f6f5c', north * .55)
    fc = mix(fc, '#2f8a3a', ss(4600, 5300, Y) * ss(3300, 2600, X) * .55)
    c = c * (1 - (ss(-7, 0, fo_d) * (1 - fo) * .28 * (land > 5) * (1 - ice) * (1 - ss(.3, .6, mt)))[..., None])
    c = c + (fc - c) * fo[..., None]
    c = c * (.88 + .12 * np.clip(T * 1.6, 0, 1) * fo + .12 * (1 - fo))[..., None]
    # luz
    k = np.where(sh < 1, .30 + .70 * sh, 1 + (sh - 1) * .42)
    c = c * k[..., None]
    c = np.where((sh < 1)[..., None], c + (1 - np.minimum(sh, 1))[..., None] * np.array([4, 6, 26], np.float32) * .55, c)
    c *= (1 + fine * .018)[..., None]
    # rios
    bank = np.where(land > 0, ss(3.0, .6, riv), 0) * (1 - rv) * (1 - np.clip(ice * 1.2, 0, 1))
    c = mix(c, '#4c6440', bank * .5)
    c = mix(c, '#4d9dbb', rv)
    # playa y linea de costa
    c = mix(c, '#ecdca4', ss(4.5, 1.2, land) * (1 - ice) * .75)
    # ---- agua
    dep = -land
    wc = np.empty_like(c)
    wc[:] = hexc('#a9dcd8')
    wc = mix(wc, '#64b7c8', ss(0, 26, dep))
    wc = mix(wc, '#3f93b4', ss(18, 95, dep))
    wc = mix(wc, '#2c749d', ss(80, 330, dep + lo * 30))
    wc = mix(wc, '#225e88', ss(300, 1100, dep + lo * 80))
    wc = mix(wc, '#8fc3cf', north * .3)
    for q, al in ((7, .55), (15, .36), (25, .2)):
        wc = mix(wc, '#e8f7f2', ss(1.1, .2, np.abs(dep - q + fine * .5)) * al)
    wv = samp(N['r4'], X * .45, Y * 1.5) * .5 + samp(N['r3'], X * .5, Y * 1.4) * .5
    wc *= (1 + wv * .018 + lo * .012)[..., None]
    fz = field(D, 'floes', X, Y)
    if fz.max() > -30:
        f, fid = cells(X + mid * 3, Y + mid * 3, 34)
        flo = ss(.13, .16, f - .22 * fid) * ss(-20, 5, fz + mid * 9) * (land < -3)
        fsh = ss(.13, .16, cv2.warpAffine(f - .22 * fid, np.float32([[1, 0, 2 * s], [0, 1, 2.4 * s]]), (f.shape[1], f.shape[0]))) * ss(-20, 5, fz + mid * 9)
        wc = mix(wc, '#3f86a3', fsh * .6)
        wc = mix(wc, '#f2f8fb', flo)
    edge = ss(1.3, .1, np.abs(land)) * .75
    out = wc + (c - wc) * is_land[..., None]
    out = mix(out, '#33403c', edge * .8)
    out = np.clip(out, 0, 255)
    return out[m:-m, m:-m].astype(np.uint8)


def unwarp(pts):
    """donde aparece en el mapa pintado un punto de los datos"""
    p = np.array(pts, np.float32).reshape(-1, 2)
    q = p.copy()
    for _ in range(12):
        wx, wy = warp(q[:, :1].copy(), q[:, 1:].copy())
        q = .5 * q + .5 * (p - np.c_[wx, wy])
    return q


def setup():
    noises()
    f = '/tmp/campos.pkl'
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime('geo.py'), os.path.getmtime('render.py') if '--rebuild' in sys.argv else 0):
        return pickle.load(open(f, 'rb'))
    D = build()
    pickle.dump(D, open(f, 'wb'))
    return D


if __name__ == '__main__':
    D = setup()
    x, y, w, h, s, name = sys.argv[1:7]
    im = tile(D, float(x), float(y), int(w), int(h), float(s))
    cv2.imwrite(name, im[..., ::-1])
