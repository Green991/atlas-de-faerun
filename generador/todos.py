# abre todos los planos y comprueba que cargan sin errores
import json
from playwright.sync_api import sync_playwright
M = json.load(open('../docs/mapas.json'))
with sync_playwright() as p:
    b = p.chromium.launch(); er = []
    for vp in (dict(width=1280, height=800), dict(width=390, height=844)):
        pg = b.new_page(viewport=vp); pg.on('pageerror', lambda e: er.append(str(e))); pg.on('response', lambda r: er.append(f'{r.status} {r.url}') if r.status >= 400 and 'favicon' not in r.url else None)
        for k in M:
            pg.goto('about:blank'); pg.goto('http://localhost:8123/index.html#plano-' + k); pg.wait_for_timeout(1300); t = pg.inner_text('#ti'); assert t == M[k]['n'], (k, t)
    print(len(M), 'planos en escritorio y móvil, errores:', er)
