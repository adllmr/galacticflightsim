"""v167.54: planets in the small map; the projection button's three settings (Galactic, Ecliptic, Equatorial) and the side view in them;
hibernation (the pilot's view faded at high warp in a close orbit, back when slower)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1200)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        await launch(pg, 'sunorb'); await pg.evaluate("setView('pilot'); window._pm = 0; const f0 = plMapDraw; plMapDraw = function () { if (drawingMini) _pm++; return f0.apply(this, arguments); }"); await pg.wait_for_timeout(1500)
        m = await pg.evaluate("_pm")
        check('planets drawn in the small map', m > 5, m)
        await pg.evaluate("plMapDraw = plMapDraw; setView('map'); setFrame(SAT_CFG.sun)"); await pg.wait_for_timeout(500)
        await pg.evaluate("ECL.mode = 'gal'; eclBtnUpd()"); await pg.wait_for_timeout(300)   # (v167.61: in a system the map starts in Ecliptic by itself: the cycle tested from Galactic)
        labs = []
        for i in range(3):
            await pg.click('#eclBtn'); await pg.wait_for_timeout(500); labs.append(await pg.evaluate("[document.getElementById('eclBtn').textContent, ECL.mode, ECL.act]"))
        check('the projection button cycles Galactic -> Ecliptic -> Equatorial -> Galactic', [l[0] for l in labs] == ['Ecliptic', 'Equatorial', 'Galactic'] and labs[0][2] and labs[1][2] and not labs[2][2], labs)
        # ecliptic: the Earth (rel. Sun) in the plane: its side-view height ~ 0; equatorial: the pole along the Earth's axis
        await pg.click('#eclBtn'); await pg.wait_for_timeout(400)
        z = await pg.evaluate("""(() => { const p = plList().find(q => q.name === 'Earth'), P = [0, 0, 0], S = [0, 0, 0]; plPosRot(p, flightTime, P); starPosRot(SAT_CFG.sun, flightTime, S); const d = [P[0] - S[0], P[1] - S[1], P[2] - S[2]], n = Math.hypot(...d), nb = ECL.nb;
          return (d[0] * nb[0] + d[1] * nb[1] + d[2] * nb[2]) / n; })()""")
        await pg.click('#eclBtn'); await pg.wait_for_timeout(400)
        q = await pg.evaluate("(() => { const B = plTexAxes('Earth'), nb = ECL.nb; return B[2][0] * nb[0] + B[2][1] * nb[1] + B[2][2] * nb[2]; })()")
        check("Ecliptic: the Earth in the plane (side-view height under 0.1% of its distance); Equatorial: the pole the Earth's axis", abs(z) < 1e-3 and q > 0.999, [z, q])
        await pg.click('#eclBtn')
        # hibernation
        await launch(pg, 'earth'); await pg.evaluate("setView('pilot'); setWarp(WARP_LEVELS.findIndex(v => v >= 3600))"); await pg.wait_for_timeout(3500)
        h1 = await pg.evaluate("[HIB.a, HIB.P]")
        await pg.evaluate("setWarp(WARP_LEVELS.findIndex(v => v >= 60))"); await pg.wait_for_timeout(3500); h2 = await pg.evaluate("[HIB.a, HIB.P]")
        check('LEO at 1 h/s (an orbit in ~1.5 s): the view faded; at 1 min/s (~90 s an orbit): back', h1[0] > 0.9 and h1[1] < 2 and h2[0] < 0.1, [h1, h2])
        await pg.evaluate("setWarp(WARP_ONE)")
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
