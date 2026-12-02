import asyncio, sys, json
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/gf/scripts'); from v164_plan_bench import CASES, LAUNCHED
async def main():
    port, case, cells = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        lp, tgt = CASES[case]
        await pg.evaluate(f"openMenu(); selectLP({lp}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate(f"setView('map'); setTarget({tgt}, true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=900000, polling=250)
        for d, i in cells:
            r = await pg.evaluate(f"""(() => {{ const G = J.grid, c = G.cells[{d}][{i}]; const r = {{ tD: c.tD !== undefined ? c.tD : G.tDs[{d}], tA: G.tDs[{d}] + c.tau, coarse: c }};
              const t0 = performance.now(); const o = journeyRun(jFineMsg(r, 0)); 
              return {{ ms: Math.round(performance.now() - t0), ok: o.ok, short: o.short, miss: o.miss, off: J.inp.off, tot: (o.dv1k || 0) + (o.dv2k || 0), dv1k: o.dv1k, dv2k: o.dv2k, peri: o.peri, n: o.n, cost: jCost(c, J.inp), err: o.err }}; }})()""")
            print(d, i, json.dumps(r), flush=True)
        await b.close()
asyncio.run(main())
