"""v165.3: a journey leaving an orbit round a star far ahead (1 AU round the Sun, rendezvous with L5, Balanced: the departure 10 Myr on):
the departure burn by its excess velocity (vinf), so the planned orbit (solid green) is the same each time the route is accepted and ends
where the route as planned (dashed) does, at L5; the burn worked out from the ship's own Kepler orbit when it comes."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AT = """(() => { const r = J.routes[J.sel], P = r.pts, n = P.length / 4, tA = r.tA, C = SAT_CFG;
  let best = -1, bd = Infinity; for (let k = 0; k < pathN(); k++) { const i = (path.head + k) % path.n, d = Math.abs(path.t0 + path.t[i] - tA); if (d < bd) { bd = d; best = i; } }
  const i = best, ang = barAng(C, path.t0 + path.t[i]), c = Math.cos(ang), s = Math.sin(ang), e = n - 1, kpc = (u) => u * KPC, T = path.bod.get(targetBody);
  return { route: [kpc(P[4*e]), kpc(P[4*e+1]), kpc(P[4*e+2])], solid: [kpc(c * path.x[i] - s * path.y[i]), kpc(s * path.x[i] + c * path.y[i]), kpc(path.z[i])], tgt: [0, 1, 2].map(j => kpc(T[3 * i + j])), on: jVinfOn(node) }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setTarget(lpBody('L5'), true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan')
        await pg.wait_for_function("J.pruned && J.routes.some(r => r.name === 'Balanced' && r.ok)", timeout=400000, polling=250)
        await pg.evaluate("jCancel()")
        A = []
        for rep in range(3):
            await pg.evaluate("J.sel = J.routes.findIndex(r => r.name === 'Balanced'); jAccept()"); await pg.wait_for_timeout(300)
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.node && path.node.id === node.id", timeout=300000)
            A.append(await pg.evaluate(AT)); await pg.wait_for_timeout(1000)
        d = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
        check('the departure (10 Myr on, round the Sun) by its excess velocity', all(a['on'] for a in A), [a['on'] for a in A])
        check('accepted three times: the planned orbit at the arrival the same each time (within 10 pc; v165.2: up to 3 kpc apart)', max(d(a['solid'], A[0]['solid']) for a in A) < 0.01, [a['solid'] for a in A])
        check('the planned orbit, the route as planned and L5 together at the arrival (within 10 pc; v165.2: the route\'s end 0.24 kpc out of the plane)', all(d(a['solid'], a['tgt']) < 0.01 and d(a['route'], a['tgt']) < 0.01 for a in A), [(a['route'], a['tgt']) for a in A])
        # the burn when it comes: from the ship's Kepler orbit (2 days on), its size as planned within the Earth's orbital speed
        r = await pg.evaluate("(() => { const c = { ...node, t: flightTime + yrToT(2 / 365.25) }, v = jDepVec(c); return v ? [Math.hypot(...v) * KMS, Math.hypot(...node.dv)] : null; })()")
        check('the departure burn worked out from where the ship is (within 30 km/s of the plan\'s)', r and abs(r[0] - r[1]) < 30, r)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
