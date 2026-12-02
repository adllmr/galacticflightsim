"""v125: (1) the closest approach at and past it: after the burn towards Aldebaran (flyby_test's), flown to the pericentre and past
it, "close" gives the distance now and "now" (before, the first projected-orbit point ahead: e.g. 1.61 pc in 3.1 kyr);
(2) choosing Aldebaran's frame with the Frame button centres the map on it, zoomed so the ship is in view (before, it stayed on
Sgr A* at the galaxy's scale)."""
import asyncio, sys
from playwright.async_api import async_playwright
CLOSE = "(() => { const ap = nextApsides(), c = closestApproach(), t = bodyAtRotNow(targetBody, new Float64Array(6)), AU = AU_KPC / KPC; return { peri: ap.peri && ap.peri.r / AU, d: c && c.d / AU, now: !!(c && c.now), t_yr: c && c.t * MYR * 1e6, dist: Math.hypot(t[0] - ship.x, t[1] - ship.y, t[2] - ship.z) / AU, txt: $('readout').innerText.match(/close\\s*([^\\n]*)\\n*in\\s*([^\\n]*)/).slice(1).join(' in ') }; })()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        k = await pg.evaluate("SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Aldebaran')")
        await pg.evaluate(f"setTarget({k})"); await pg.wait_for_timeout(300)
        for _ in range(5):
            if await pg.evaluate("frameBody") == k: break
            await pg.click('#frameBtn'); await pg.wait_for_timeout(200)
        await pg.keyboard.press('v'); await pg.wait_for_timeout(800)
        m = await pg.evaluate("(() => { const q = shipRel(new Float64Array(3)), sx = cx + scale * (FR.D[0] + mapPan[0]) , sy = cy + scale * (FR.D[1] + mapPan[1]); return { frame: frameBody, pan: mapPan, centre: [cx + scale * FR.D[0], cy + scale * FR.D[1]], W, H, shipPx: Math.hypot(q[0], q[1]) * scale }; })()")
        ok = m['frame'] == k and m['pan'] == [0, 0] and abs(m['centre'][0] - m['W'] / 2) < 2 and abs(m['centre'][1] - m['H'] / 2) < 2 and 0.2 * m['H'] < m['shipPx'] < 0.5 * m['H']
        check("the Frame button to Aldebaran's: the map centred on it, the ship in view", ok, m)
        await pg.keyboard.press('v'); await pg.wait_for_timeout(300)
        # the burn (Execute), then on to the pericentre and past it
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(300); await pg.click('[data-b="sph"]'); await pg.wait_for_timeout(200)
        await pg.fill('#nodeV0', '-555'); await pg.fill('#nodeV1', '6'); await pg.fill('#nodeV2', '16'); await pg.evaluate("document.activeElement.blur()")
        await pg.wait_for_timeout(300); await pg.wait_for_function("path.node && !pathInFlight && !pathDirty", timeout=30000)
        await pg.click('#nodeExec'); await pg.wait_for_function("!node", timeout=180000, polling=500)   # (Execute: warps there, makes the burn)
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 s/s'))")
        await pg.wait_for_timeout(300); await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 10", timeout=30000); await pg.wait_for_timeout(500)
        tp = await pg.evaluate("nextApsides().peri.t")
        r0 = await pg.evaluate(CLOSE)
        # (v130: from the new neighbourhood start this burn passes Aldebaran 0.31 pc off, not ~4,000 AU: compared with the pericentre)
        check('after the burn: the closest approach ahead (~40 kyr), as the pericentre', not r0['now'] and 3e4 < r0['t_yr'] < 5e4 and r0['peri'] and abs(r0['d'] / r0['peri'] - 1) < 0.01, r0)
        for frac, name in [(0.999, 'just before the pericentre (40 yr)'), (1.002, 'just past it')]:
            await pg.evaluate(f"""(() => {{ paused = true; const T = flightTime + {tp} * {frac}; let n = 0; setWarp(WARP_NAMES.indexOf('1 kyr/s'));
              while (flightTime < T - 100 / (MYR * 1e6) && n < 1e5) {{ tick(); n++; }} setWarp(WARP_NAMES.indexOf('1 yr/s')); while (flightTime < T && n < 2e5) {{ tick(); n++; }} setWarp(WARP_NAMES.indexOf('1 s/s')); paused = false; }})()""")
            await pg.wait_for_timeout(1500)
            r = await pg.evaluate(CLOSE)
            if frac < 1: check(f'{name}: the closest approach just ahead, within the flyby (AU), as the pericentre', not r['now'] and r['t_yr'] < 200 and r['peri'] and abs(r['d'] / r['peri'] - 1) < 0.01, r)
            else: check(f'{name}: "now", the distance now', r['now'] and abs(r['d'] / r['dist'] - 1) < 1e-6 and r['txt'].endswith('now'), r)
            tp = await pg.evaluate("(nextApsides().peri || { t: 0 }).t") / 1.002 * 1.004   # (from here: ~0.2% of the way past)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
