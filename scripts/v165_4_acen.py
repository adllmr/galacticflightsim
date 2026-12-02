"""v165.4 diagnosis: plan from an orbit round both stars of alpha Centauri AB; time the grid, the routes named and the cheapest refined.
Usage: v165_4_acen.py <port> [target expr] [goal]"""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port = sys.argv[1]; tgt = sys.argv[2] if len(sys.argv) > 2 else "SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Vega')"; goal = sys.argv[3] if len(sys.argv) > 3 else 'orbit'
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        j = await pg.evaluate("starObjs().findIndex(o => o.bary && /Centauri/.test(o.name) && o.nst === 2)")
        print('start', await pg.evaluate(f"starObjs()[{j}].name"), flush=True)
        await pg.evaluate(f"openMenu(); selectLP('star:{j}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate(f"setView('map'); setTarget({tgt}, true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click(f'[data-jg="{goal}"]'); t0 = time.time(); await pg.click('#jPlan')
        last = None
        for i in range(200):
            await pg.wait_for_timeout(2000)
            r = await pg.evaluate("[J.busy, J.done, J.total, !!J.grid, J.pruned, J.routes.map(r => [r.name, r.fine ? (r.ok ? +jTot(r).toFixed(1) : 'x') : '~', !!r.refined]), J.refining || null]")
            s = str(r)
            if s != last: print(round(time.time() - t0), s, flush=True); last = s
            if not r[0] and r[4]: break
        print('total', round(time.time() - t0), 's')
        await b.close()
asyncio.run(main())
