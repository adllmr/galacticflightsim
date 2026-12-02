import asyncio, sys, json
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/gf/scripts'); from v164_plan_bench import CASES, LAUNCHED
HOOK = "(() => { if (window.LOG) { LOG = []; return 1; } window.LOG = []; const o = jMsg; jMsg = function (w, m) { if (m.type === 'jfine') { const r = J.routes[m.cand]; LOG.push([m.cand, r && r.d, r && r.i, r && r.kind, m.ok, m.failed, m.miss, m.n, JSON.stringify(m.dbg), Math.round(performance.now() - (w.t0 || 0))]); } return o(w, m); }; return 1; })()"
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        for case in sys.argv[2:]:
            lp, tgt = CASES[case]
            await pg.evaluate(f"openMenu(); selectLP({lp}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate(HOOK)
            await pg.evaluate(f"setView('map'); setTarget({tgt}, true); jOpen(true)"); await pg.wait_for_timeout(300)
            await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
            await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=900000, polling=250)
            print(case); [print(l) for l in await pg.evaluate("LOG")]
        await b.close()
asyncio.run(main())
