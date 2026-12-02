"""v165.3 diagnosis: 1 AU round the Sun, rendezvous with L5 (Balanced): the route as planned (its points) against the projected orbit with
its burns (solid green), accepted several times; prints where each puts the ship at the arrival, and the burns."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AT = """(() => { const r = J.routes[J.sel], P = r.pts, n = P.length / 4, tA = r.tA, C = SAT_CFG;
  // the solid line's point nearest the arrival time, inertial (as the route's points)
  let best = -1, bd = Infinity; for (let k = 0; k < pathN(); k++) { const i = (path.head + k) % path.n, d = Math.abs(path.t0 + path.t[i] - tA); if (d < bd) { bd = d; best = i; } }
  const i = best, ang = barAng(C, path.t0 + path.t[i]), c = Math.cos(ang), s = Math.sin(ang), X = c * path.x[i] - s * path.y[i], Y = s * path.x[i] + c * path.y[i];
  const e = n - 1, kpc = (u) => +(u * KPC).toFixed(4);
  return { route: [kpc(P[4*e]), kpc(P[4*e+1]), kpc(P[4*e+2])], solid: [kpc(X), kpc(Y), kpc(path.z[i])], tgt: path.bod.get(targetBody) ? [0, 1, 2].map(c => kpc(path.bod.get(targetBody)[3 * i + c])) : null, dt: tToYr(bd), tA: tToYr(tA - flightTime), now: tToYr(flightTime),
    nodes: nodeAll().map(q => [+tToYr(q.t - flightTime).toFixed(4), q.dv.map(v => +v.toFixed(4)), q.basis]), pnode: path.node ? path.node.vec.map(v => +(v * KMS).toFixed(4)) : null,
    jv: node && node.jv ? node.jv.map(v => +(v * KMS).toFixed(4)) : null, vinf: !!(node && node.jVinf), on: jVinfOn(node), nPts: n, nodeK: pathNodeK() }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setTarget(lpBody('L5'), true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan')
        await pg.wait_for_function("J.pruned && J.routes.some(r => r.name === 'Balanced' && r.ok)", timeout=400000, polling=250)
        print(await pg.evaluate("(() => { jCancel(); return J.routes.map(r => [r.name, r.ok, +jTot(r).toFixed(2), +tToYr(r.tD - flightTime).toFixed(4), +tToYr(r.tA - flightTime).toFixed(1)]); })()"), flush=True)
        for rep in range(3):
            await pg.evaluate("J.sel = J.routes.findIndex(r => r.name === 'Balanced'); jAccept()")
            await pg.wait_for_timeout(300)
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.node && path.node.id === node.id", timeout=300000)
            print(rep, await pg.evaluate(AT), flush=True)
            await pg.wait_for_timeout(1000)
        await b.close()
asyncio.run(main())
