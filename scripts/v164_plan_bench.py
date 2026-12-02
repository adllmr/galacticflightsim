"""v164: the journey planner's routes and timings. Usage: v164_plan_bench.py <port> <case>... cases: vega (Solar neighbourhood -> orbit
round Vega), vega1au (1 AU round the Sun -> Vega), boo (orbit round Bootes I -> 1 AU round the Sun). Prints the routes (name, leave, arrive,
total) and the times to the grid and to the routes, and the grid's cheapest cells."""
import asyncio, sys, json, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
CASES = {
  'vega': ("'sun'", "SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Vega')"),
  'vega1au': ("'earth'", "SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Vega')"),
  'boo': ("'sat:' + SAT_DATA.findIndex(o => o.name === 'Bootes I')", "SAT_CFG.sun"),
}
async def run(pg, case):
    lp, tgt = CASES[case]
    await pg.evaluate(f"openMenu(); selectLP({lp}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
    await pg.evaluate(f"setView('map'); setTarget({tgt}, true); jOpen(true)"); await pg.wait_for_timeout(300)
    await pg.click('[data-jg="orbit"]'); t0 = time.time(); await pg.click('#jPlan')
    await pg.wait_for_function("J.grid && J.done >= J.grid.tDs.length", timeout=900000, polling=250); tg = time.time() - t0
    await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=900000, polling=250); tr = time.time() - t0
    r = await pg.evaluate("""(() => { const Y = (t) => +tToYr(t - J.grid.t0).toPrecision(4); const G = J.grid;
      const cells = []; G.cells.forEach((row, d) => row.forEach((c, i) => { if (c && c.ok) cells.push([d, i, +jCost(c, J.inp).toFixed(2), Y(c.tD !== undefined ? c.tD : G.tDs[d])]); }));
      cells.sort((a, b) => a[2] - b[2]);
      return { routes: J.routes.map(r => [r.name, Y(r.tD), Y(r.tA), r.ok ? +jTot(r).toFixed(2) : null, +(r.cost || 0).toFixed(2), r.d, r.i]), cheapest: cells.slice(0, 6), max: jEl.max.value + ' ' + jEl.maxU.value }; })()""")
    print(case, f'grid {tg:.1f} s, routes {tr:.1f} s', json.dumps(r), flush=True)
    return r
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        for c in sys.argv[2:]: await run(pg, c)
        print('errors', errs[:3]); await b.close()
if __name__ == "__main__": asyncio.run(main())
