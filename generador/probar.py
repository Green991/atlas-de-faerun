"""uso: probar.py clave termino   -> prueba una ciudad y guarda capturas"""
import asyncio, sys
from playwright.async_api import async_playwright
k, q = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport=dict(width=1280,height=800))
        pg.on('pageerror', lambda e: print('ERR', e)); pg.on('response', lambda r: print(r.status, r.url) if r.status>=400 and 'favicon' not in r.url else None)
        U='http://localhost:8123/index.html'
        await pg.goto(U+'#'+k); await pg.wait_for_timeout(2000); await pg.click('.f [data-a=ent]'); await pg.wait_for_timeout(2000); await pg.screenshot(path='/tmp/p1.png')
        await pg.fill('#q',q); await pg.press('#q','Enter'); await pg.wait_for_timeout(2200); await pg.screenshot(path='/tmp/p2.png'); print(await pg.inner_text('.f h2'), pg.url)
        await pg.click('#vu'); await pg.wait_for_timeout(800); print(await pg.inner_text('#ti'), pg.url)
        await pg.fill('#q','luskan'); await pg.press('#q','Enter'); await pg.wait_for_timeout(500); print('destripe:', await pg.locator('.sp').count())
        await pg.goto('about:blank'); await pg.goto(U+'#aguas-profundas'); await pg.wait_for_timeout(1500); await pg.click('.f [data-a=ent]'); await pg.wait_for_timeout(500); print(await pg.inner_text('#ti'))
        await b.close()
asyncio.run(main())
