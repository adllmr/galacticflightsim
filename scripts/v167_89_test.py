"""v167.89 (the user): from low Earth orbit to an orbit round Gaia BH3's black hole and round S2 (Balanced, Execute all): no crash into the
Earth in the days-long departure burn (it starts where the ship moves along it), the corrections worked out (not skipped), and the arrival
burn steered to a circular orbit, so the ship ends bound to the target (before: unbound, 7 AU from BH3 at 4,900 km/s; 0.43 AU from S2)."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def fly(pg, tgt):
    await pg.evaluate("openMenu(); selectLP('earth'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(2000)
    await pg.evaluate("(re) => { const L = starObjs(), j = L.findIndex(o => new RegExp(re).test(o.name)); setView('map'); setTarget(SAT_CFG.sun + 1 + j, true); J.defK = -1; jOpen(true); }", tgt)
    await pg.wait_for_timeout(800); await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
    await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=500000, polling=500)
    await pg.evaluate("""(() => { J.sel = J.routes.findIndex(q => q.name.startsWith('Balanced')); jEl.corr.checked = true; jAccept();
      window._T = []; const f = nodeToast; nodeToast = (m) => { _T.push(m); return f(m); }; jOpen(false); nodeOpen(false); nodeExecute(true); })()""")
    t0 = time.time(); quiet = 0
    while time.time() - t0 < 1200:
        await pg.wait_for_timeout(4000)
        q = await pg.evaluate("[(node ? 1 : 0) + nodeQ.length, J.busy, shipLost]")
        quiet = quiet + 1 if (q[0] == 0 and not q[1]) or q[2] else 0
        if quiet >= 3: break
    return await pg.evaluate("""(() => { const R = jHostRelNow(targetBody), mu = jMuOf(SAT_CFG, targetBody), r = Math.hypot(...R.x), v = Math.hypot(...R.w);
      return { lost: shipLost, E: 0.5 * v * v - mu / r, r_au: r / AU_U(), off_au: J.active ? J.active.off / AU_U() : null, skipped: _T.filter(t => /skipped/.test(t)).length, crashed: _T.some(t => /Crashed/.test(t)) }; })()""")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1100, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        for name, re in [('Gaia BH3 (black hole)', 'BH3 \\(black'), ('S2', '^S2$')]:
            r = await fly(pg, re)
            check(f'LEO to an orbit round {name}: no crash, no correction skipped, ends bound to it', not r['lost'] and not r['crashed'] and r['skipped'] == 0 and r['E'] < 0, r)
            # (v167.90) the two-burn transfer to the radius asked: S2 within 10% of it; BH3 (48,000 km asked: out of reach at 1 g) closer than the 1.4 AU the arrival leaves
            if name == 'S2': check('S2: the two-burn transfer ends within 10% of the radius asked', abs(r['r_au'] / r['off_au'] - 1) < 0.1, r)
            else: check('Gaia BH3: the transfers bring the orbit well in from where the arrival leaves it (under 0.7 AU)', r['r_au'] < 0.7, r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
