import json, re, unicodedata, glob, numpy as np, render, geo
D = render.setup()
def slug(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
L, seen = [], {}
for f in sorted(glob.glob('lugares?.txt')):
    for ln in open(f):
        if ln.startswith('#') or not ln.strip(): continue
        p = [x.strip() for x in ln.split('|')]
        assert len(p) == 7, ln
        v, x, y = p[0].split()
        X, Y = geo.P(v, float(x), float(y))
        s = slug(p[3])
        if s in seen: s += '-' + slug(p[5]); print('repetido', p[3])
        assert s not in seen, s; seen[s] = 1
        L.append([s, X, Y] + p[1:])
def lf(q):
    q = np.array(q, np.float32); return float(render.field(D, 'land', q[:1].reshape(1, 1), q[1:].reshape(1, 1))[0, 0])
for l in L:
    if l[3] in 'cpf' and l[0] != 'aleaxtis':
        q = np.array([l[1], l[2]])
        for _ in range(60):
            if lf(q) >= 6: break
            gr = np.array([lf(q + [4, 0]) - lf(q - [4, 0]), lf(q + [0, 4]) - lf(q - [0, 4])])
            q = q + gr / (np.linalg.norm(gr) + 1e-6)
        l[1], l[2] = q
P = render.unwarp([(l[1], l[2]) for l in L])
X = P[:, :1].copy(); Y = P[:, 1:].copy(); wx, wy = render.warp(X, Y)
land = render.field(D, 'land', X + wx, Y + wy)[:, 0]
for l, p, d in zip(L, P, land):
    t = l[3]
    if t in 'cpf' and d < 1: print('AGUA', l[5], l[3], round(float(d)))
    if t == 'a' and d > 3 and not l[5].startswith('Río'): print('TIERRA', l[5], round(float(d)))
    if not (0 < p[0] < 8000 and 0 < p[1] < 5640): print('FUERA', l[5], p)
rows = [json.dumps(dict(id=l[0], x=round(float(p[0]), 1), y=round(float(p[1]), 1), t=l[3], k=int(l[4]), n=l[5], o=l[6], r=l[7], d=l[8].split('##')[0], **({'s': l[8].split('##')[1]} if '##' in l[8] else {})), ensure_ascii=False) for l, p in zip(L, P)]
open('../docs/lugares.json', 'w').write('[\n' + ',\n'.join(rows) + '\n]\n')
rd = []
for k, pts in geo.roads:
    q = render.unwarp(render.spline(pts, 14))
    rd.append(json.dumps(dict(k=k, p=[round(float(v)) for a in q for v in a])))
open('../docs/caminos.json', 'w').write('[\n' + ',\n'.join(rd) + '\n]\n')
print(len(rows), sorted({l[7] for l in L}))
