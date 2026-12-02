"""Zooming the map with the face-on starlight: time until the pyramid is ready, then for a series of
zooms (out and in) whether the image drawn covers the view at once (and how sharp), and the detail requests."""
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 900, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
        await pg.keyboard.press('6'); await pg.click('#launchBtn')
        t0 = await pg.evaluate("performance.now()")
        await pg.evaluate("setView('map')")
        await pg.wait_for_function("faceOn.lv.length && faceOn.lv.every(L => L.ready)", timeout=120000)
        print('pyramid ready after s', round((await pg.evaluate("performance.now()") - t0) / 1000, 1))
        print('one full 480 image, ms:', await pg.evaluate("(() => { const t = performance.now(); faceOnImage(0, 0, 600, 480, a); return Math.round(performance.now() - t); })()"))
        for z in [1, 0.5, 0.25, 0.1, 2, 4, 8, 30, 1]:
            r = await pg.evaluate("""async (z) => { const id0 = faceOn.id; userZoom = z; scale = fitScale * userZoom; placeView();
              await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              const { wx, wy, need } = foView(), L = foPick(wx, wy, need), cov = L && Math.max(Math.abs(wx), Math.abs(wy)) + need <= L.half;
              return { zoom: z, pyramid_covers: !!cov, px: L ? +(2 * L.half / FO_NMAX * scale).toFixed(2) : null, detail_requested: faceOn.id > id0 }; }""", z)
            print(json.dumps(r))
            await pg.wait_for_timeout(400)
        # panned away from the centre
        r = await pg.evaluate("""async () => { const id0 = faceOn.id; userZoom = 4; scale = fitScale * 4; mapPan = [150, 60]; placeView(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return { panned_detail_requested: faceOn.id > id0 }; }""")
        print(json.dumps(r)); await pg.wait_for_timeout(2500)
        print('detail arrived:', await pg.evaluate("!!faceOn.have && !faceOn.inFlight"))
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
