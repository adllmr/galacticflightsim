"""v167.49: the journey planner within a planetary system: Lambert's arcs round the star (jLambert against the Hohmann transfer), the
time allowed from the transfer and one launch window, routes from low Earth orbit to Mars (an orbit round it), to Sun-Earth L2 and from
the Earth's orbit round the Sun to Venus (flyby) within years, not thousands; a rendezvous with a planet becomes an orbit; Execute all
from LEO to a low Mars orbit: in orbit round Mars, the speed used near the plan."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
ROUTES = "J.routes.filter(r => r.fine && r.ok).map(r => [r.name, +jTot(r).toFixed(2), +tToYr(r.tD - flightTime).toFixed(3), +tToYr(r.tA - flightTime).toFixed(3)])"
async def plan(pg, lp, tgt, goal):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000)
    await pg.evaluate(f"setView('map'); setTarget({tgt}, true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(300)
    await pg.click(f'[data-jg="{goal}"]'); d = await pg.evaluate("[jEl.max.value, jEl.maxU.value]")
    t0 = time.time(); await pg.click('#jPlan'); await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000, polling=500)
    return d, await pg.evaluate(ROUTES), time.time() - t0
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        L = await pg.evaluate("""(() => { const mu = 2.9591220828559115e-4, a2 = 1.524, T = Math.PI * Math.sqrt(((1 + a2) / 2) ** 3 / mu), v = Math.sqrt(mu);
          const r = jLambert([1, 0, 0], [-a2, 1e-6, 0], T, mu, [0, 0, 1]); const k = 149597870.7 / 86400; return r ? [Math.hypot(...r[0]) * k, Math.hypot(...r[1]) * k, (v * Math.sqrt(2 * a2 / (1 + a2))) * k] : null; })()""")
        check('Lambert: Earth to Mars in the Hohmann time leaves at its perihelion speed (32.7 km/s)', L and abs(L[0] - L[2]) < 0.05 and abs(L[0] - 32.73) < 0.1, L)
        d, R, dt = await plan(pg, 'earth', 'plBody(3)', 'rdv')
        g = await pg.evaluate("J.goal")
        ch = [r for r in R if r[0].startswith('Cheapest')]
        check('LEO to Mars: the time allowed 5 yr; a rendezvous becomes an orbit; the cheapest orbit under 10 km/s, arriving within 3 years (not thousands)', d == ['5', 'yr'] and g == 'orbit' and ch and ch[0][1] < 10 and ch[0][3] < 3, [d, g, R, round(dt)])
        d, R, dt = await plan(pg, 'earth', 'pllBody(2, 2)', 'rdv'); ch = [r for r in R if r[0].startswith('Cheapest')]
        check('LEO to Sun-Earth L2: under 10 km/s, within a year (v167.62: LEO over Greenwich, its plane set by the time of day: 4.4-8 km/s; over the day side it held the L2 direction)', ch and ch[0][1] < 10 and ch[0][3] < 1, [d, R])
        d, R, dt = await plan(pg, 'sunorb', 'plBody(1)', 'flyby'); ch = [r for r in R if r[0].startswith('Cheapest')]
        check('the Earth\'s orbit round the Sun to a Venus flyby: under 6 km/s, within 3 yr', ch and ch[0][1] < 6 and ch[0][3] < 3, [d, R])
        # fly LEO -> Mars orbit
        d, R, dt = await plan(pg, 'earth', 'plBody(3)', 'orbit')
        tot = await pg.evaluate("(() => { J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); const t = jTot(J.routes[J.sel]); jEl.corr.checked = true; jAccept(); return t; })()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=300000)   # (v167.68: not its burns: with the departure ~2 years off (30 Nov 2026), the projected orbit from LEO runs out of points first)
        await pg.evaluate("window._f0 = fuel; jOpen(false); nodeOpen(false); nodeExecute(true)")
        for i in range(200):
            await pg.wait_for_timeout(3000)
            if await pg.evaluate("nodeAll().length") == 0: break
        await pg.wait_for_timeout(2000)
        o = await pg.evaluate("""(() => { const s = traj.s; if (!(s.lpK >= 0)) return [bodyName(FR.k)]; const L = s.lp, mu = PL_PHYS.L[s.lpK].mu, r = Math.hypot(L[0], L[1], L[2]), v2 = L[3] ** 2 + L[4] ** 2 + L[5] ** 2, a = 1 / (2 / r - v2 / mu), rv = L[0] * L[3] + L[1] * L[4] + L[2] * L[5];
          const e = Math.hypot(...[0, 1, 2].map(i => ((v2 - mu / r) * L[i] - rv * L[3 + i]) / mu)), k = AU_KM / AU_U(), R = plList()[s.lpK].R; return [plList()[s.lpK].name, Math.round(a * (1 - e) * k - R), Math.round(a * (1 + e) * k - R), _f0 - fuel]; })()""")
        check('Execute all from LEO: in orbit round Mars (pericentre over 100 km up, apocentre under 5,000 km), the speed used within 1.5 km/s of the plan', o[0] == 'Mars' and o[1] > 100 and o[2] < 5000 and o[3] < tot + 1.5, [tot, o])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
