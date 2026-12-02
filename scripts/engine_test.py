import asyncio, json
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
BURN = r"""async ([W, secs]) => { setWarp(oldWarp(W)); paused = true;
  const v = () => { const T = traj.s || ship; return Math.hypot(ship.vx - Omega * ship.y, ship.vy + Omega * ship.x, ship.vz); };
  const v0_ = v(), t0 = flightTime, f0 = fuel; setThrottleFromKeys(1); let rate = '';
  for (let i = 0; i < 60 * secs; i++) { tick(); if (i === 30) { readoutTime = 0; updateReadout(performance.now() + 1e9 + i); rate = document.getElementById('readout').textContent.split('\n').find(l => l.startsWith('rate')); } }
  const dt_s = (flightTime - t0) * UNIT_S, used = f0 - fuel; setThrottleFromKeys(0);
  return { warp: W, dv_kms_per_real_s: +(used / secs).toFixed(2), accel_g: +(used * 1000 / dt_s / 9.80665).toFixed(4), game_time_h: +(dt_s / 3600).toFixed(2), fuel_used: +(f0 - fuel).toFixed(1), rate };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(600)
        print('throttle label at full:', await pg.evaluate("setThrottle(1); const t = thrRead.textContent; setThrottle(0); t"))
        for W in [1, 100, 2500]:
            print('Sun', await pg.evaluate(BURN, [W, 1]))
        print('readout', repr(await pg.evaluate("readoutTime = 0; updateReadout(performance.now() + 2e9); document.getElementById('readout').textContent")))
        # out of fuel
        print('empty tank:', await pg.evaluate("""() => { fuel = 0; const f0 = fuel; setWarp(WARP_LEVELS.indexOf(1)); setThrottleFromKeys(1); for (let i = 0; i < 60; i++) tick(); setThrottleFromKeys(0); return { fuelStill0: fuel === f0, clockNotSlowed: Dt === DtUser }; }"""))
        # Sgr A*
        await pg.evaluate("paused = false"); await pg.click('#menuBtn'); await pg.wait_for_timeout(300)
        await pg.evaluate("selectLP('sgra')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(600)
        for W in [1, 2500]:
            print('SgrA*', await pg.evaluate(BURN, [W, 1]))
        # unlimited setting
        print('unlimited:', await pg.evaluate("""() => { shipSet('sandbox'); SHIP = SHIP_SEL; fuelMax = Infinity; fuel = Infinity; resetShip(); readoutTime = 0; updateReadout(performance.now() + 3e9); return [fuel, document.getElementById('fuelBar').hidden, document.getElementById('readout').textContent.includes('fuel')]; }"""))
        print('errors', errs); await b.close()
asyncio.run(main())
