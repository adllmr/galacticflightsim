import asyncio, json
from playwright.async_api import async_playwright
JS = r"""([mode, lvl, n]) => { paused = true; setSas(mode); setWarp(WARP_NAMES.indexOf(lvl));
  const off = () => { let [vx, vy, vz] = frameVelocity(); if (mode === 'retro') { vx = -vx; vy = -vy; vz = -vz; }
    if (mode === 'centre') { vx = -ship.x; vy = -ship.y; vz = -ship.z; }
    const v = Math.hypot(vx, vy, vz); return Math.acos(Math.max(-1, Math.min(1, (ship.fx * vx + ship.fy * vy + ship.fz * vz) / v))) * 180 / Math.PI; };
  let worst = 0, last = 0; for (let i = 0; i < n; i++) { tick(); if (i > n / 2) { const o = off(); worst = Math.max(worst, o); last = o; } }
  const r = { mode, lvl, eff: WARP_NAMES[warpEff], worst_deg_2nd_half: +worst.toFixed(3), locked: typeof sasLock === 'undefined' ? null : sasLock };
  paused = false; return r; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for name in ['index.html']:
            pg = await b.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            for args in [['pro', '1 day/s', 600], ['retro', '1 day/s', 600], ['centre', '1 day/s', 600], ['pro', '1 h/s', 600]]:
                print(name, 'SgrA*', await pg.evaluate(JS, args))
            await pg.click('#menuBtn'); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelector('.lp[data-lp=sun]').click()"); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            for args in [['pro', '100 Myr/s', 600], ['pro', '1 Myr/s', 600]]:
                print(name, 'Sun', await pg.evaluate(JS, args))
            if name == 'index.html':
                # manual input releases the lock; it comes back afterwards
                r = await pg.evaluate("""() => { paused = true; setSas('pro'); setWarp(WARP_NAMES.indexOf('100 Myr/s')); for (let i = 0; i < 60; i++) tick(); const a = sasLock;
                    touchIn.stickX = 1; for (let i = 0; i < 30; i++) tick(); const b = sasLock; touchIn.stickX = 0; for (let i = 0; i < 30; i++) tick(); const c = sasLock; paused = false; return [a, b, c]; }""")
                print('lock, during stick, after:', r)
            await pg.close()
        print('errors', errs); await b.close()
asyncio.run(main())
