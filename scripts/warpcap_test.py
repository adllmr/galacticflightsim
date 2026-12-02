import asyncio, json
from playwright.async_api import async_playwright
CAP = r"""() => { const out = {}; const s0 = { ...ship };
  const at = (name, R) => { ship.x = R; ship.y = 0; ship.z = 0; out[name] = WARP_NAMES[warpCap()]; };
  at('30 r_s', 30 * MW_RS); at('200 r_s', 200 * MW_RS); at('1,000 AU', 1000 / 206265 * PC); at('1 pc', PC); at('100 pc', 100 * PC);
  at('1 kpc', 1000 * PC); at('8.2 kpc', 8200 * PC); at('20 kpc', 20000 * PC); at('60 kpc', 60000 * PC);
  Object.assign(ship, s0); return out; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        print('caps:', await pg.evaluate(CAP))
        r = await pg.evaluate("""async () => { setWarp(WARP_LEVELS.length - 1); await new Promise(r => setTimeout(r, 300));
            const a = [WARP_NAMES[warpIdx], WARP_NAMES[warpEff], document.getElementById('warpValue').textContent, document.getElementById('warpNote').textContent];
            paused = true; const f0 = fuel, t0 = flightTime; setThrottleFromKeys(1); for (let i = 0; i < 60; i++) tick();
            const b = [WARP_NAMES[warpEff], warpWhy, +(f0 - fuel).toFixed(1), +((flightTime - t0) * UNIT_S / 86400).toFixed(3)];
            setThrottleFromKeys(0); tick(); const c = [WARP_NAMES[warpEff], warpWhy]; paused = false;
            return { atSun_set_eff_label_note: a, firing_eff_why_dv_days: b, released: c }; }""")
        print(r)
        # Sgr A* start: capped at 1 h/s, warp restores on the way out
        await pg.click('#menuBtn'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sgra')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        r = await pg.evaluate("""async () => { setWarp(WARP_LEVELS.length - 1); await new Promise(r => setTimeout(r, 300)); const a = WARP_NAMES[warpEff];
            ship.x = 0; ship.y = -8200 * PC; ship.vx = ship.vy = 0; await new Promise(r => setTimeout(r, 300)); return [a, WARP_NAMES[warpEff], WARP_NAMES[warpIdx]]; }""")
        print('sgra eff -> moved out eff, set:', r)
        print('real time 1 s/s: game seconds per real second', await pg.evaluate("setWarp(WARP_ONE); warpDt(warpEff) * 60 * UNIT_S"))
        print('errors', errs); await b.close()
asyncio.run(main())
