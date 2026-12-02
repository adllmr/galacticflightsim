"""Reset (v118): after the reset button, a start round the Sun or a cluster is back in that object's frame, the map
centred on it and zoomed in on the orbit, as at launch (before: the frame went back to Sgr A*'s, the zoom stayed)."""
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        V = """(() => { const k = FR.k, o = k >= 0 ? satAtRot(satNow, k, flightTime, new Float64Array(6)) : [0, 0, 0], p = toScreen(o[0], o[1], theta);
          return { frame: $('frameBtn').textContent, off: Math.hypot(p[0] - lcx, p[1] - lcy), zoom: userZoom }; })()"""
        for key, setup, name in [('7', None, 'Sun'), (None, "selectLP('sat:' + SAT_DATA.findIndex(o => o.name === 'NGC 104'))", 'NGC 104')]:
            await pg.keyboard.press('m') if name != 'Sun' else None
            await pg.wait_for_timeout(300)
            if key: await pg.keyboard.press(key)
            if setup: await pg.evaluate(setup)
            await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
            await pg.keyboard.press('v'); await pg.wait_for_timeout(800)
            a = await pg.evaluate(V)
            await pg.evaluate("setFrame(-1); userZoom *= 3; mapPan = [0.001, 0.002]; setWarp(WARP_ONE + 2)"); await pg.wait_for_timeout(1000)
            await pg.evaluate('restartFlight()'); await pg.wait_for_timeout(1500)
            r = await pg.evaluate(V)
            check(f'{name}: reset keeps its frame, centred, zoom as at launch', r['frame'] == a['frame'] and r['frame'].startswith('Frame: ') and name in r['frame'] and r['off'] < 2 and abs(r['zoom'] / a['zoom'] - 1) < 1e-6, [a, r])
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed")
asyncio.run(main())
