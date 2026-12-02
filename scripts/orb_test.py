import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("readoutTime = 0; updateReadout(performance.now() + 1e9); document.getElementById('readout').innerText")
        print(r.replace('\t', ' | '))
        # check apsides against a direct integration of the Sun's orbit
        print(await pg.evaluate("""() => { const ap = nextApsides(); const s = trajState(); let rmin = 1e9, rmax = 0, t = 0, tmin = 0, tmax = 0, prev = Math.hypot(s.x, s.y, s.z), dir = 0, foundMin = null, foundMax = null;
          while (t < 600 / MYR && !(foundMin && foundMax)) { t += canonStep(s); const r = Math.hypot(s.x, s.y, s.z), d = Math.sign(r - prev);
            if (dir < 0 && d > 0 && !foundMin) foundMin = [prev * KPC, t * MYR]; if (dir > 0 && d < 0 && !foundMax) foundMax = [prev * KPC, t * MYR]; if (d) dir = d; prev = r; }
          return { panel_peri: ap.peri && [ap.peri.r * KPC, ap.peri.t * MYR], direct_peri: foundMin, panel_apo: ap.apo && [ap.apo.r * KPC, ap.apo.t * MYR], direct_apo: foundMax }; }"""))
        await pg.screenshot(path='shots/orb_390.png')
        await pg.click('#menuBtn'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sgra')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("readoutTime = 0; updateReadout(performance.now() + 2e9); document.getElementById('readout').innerText")
        print(r.replace('\t', ' | '))
        await pg.screenshot(path='shots/orb_390_sgra.png')
        print('errors', errs); await b.close()
asyncio.run(main())
