import asyncio, sys
from playwright.async_api import async_playwright
JS = r"""() => { const res = []; for (let rep = 0; rep < 7; rep++) { const t0 = performance.now(); let s = 0; for (let i = 0; i < 2e6; i++) { grav(100 + (i % 97), 50 - (i % 89), a, (i % 13) - 6); s += gX; } res.push((performance.now() - t0) / 2e6 * 1e6); } res.sort((x, y) => x - y); return res[0]; }"""
async def main():
    out = {}
    async with async_playwright() as p:
        for rnd in range(3):
            for name in (['old.html', 'index.html'] if rnd % 2 == 0 else ['index.html', 'old.html']):
                b = await p.chromium.launch(); pg = await b.new_page(); await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(500)
                out.setdefault(name, []).append(round(await pg.evaluate(JS), 1)); await b.close()
    print(out)
asyncio.run(main())
