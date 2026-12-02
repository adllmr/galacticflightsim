import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        # look towards the LMC/SMC (south), then near Omega Cen
        await pg.evaluate("setSas('south')"); await pg.wait_for_timeout(5000)
        await pg.screenshot(path='shots/sat_pilot_south.png')
        await pg.evaluate("""() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 5139'), o = new Float64Array(6); satAtRot(satNow, k, flightTime, o);
            ship.x = o[0] + 0.05 / KPC; ship.y = o[1]; ship.z = o[2]; ship.vx = o[3]; ship.vy = o[4]; ship.vz = o[5]; shipJumps++; setSas('off');
            const dx = -0.05 / KPC; ship.fx = -1; ship.fy = 0; ship.fz = 0; ship.rx = 0; ship.ry = -1; ship.rz = 0; orthonormalise(); }""")
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path='shots/sat_pilot_omegacen.png')
        print('errors', errs); await b.close()
asyncio.run(main())
