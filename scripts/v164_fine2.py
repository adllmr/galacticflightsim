import asyncio, sys, json
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/gf/scripts'); from v164_plan_bench import CASES, LAUNCHED, run
async def main():
    port = sys.argv[1]; cells = json.loads(sys.argv[2])
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        for c in sys.argv[4:]: await run(pg, c)
        await pg.evaluate("window.ROWS = " + sys.argv[3])
        await pg.evaluate('window.ROWS = ' + sys.argv[3]) if False else None
        for d, i in cells:
            r = await pg.evaluate(f"""(() => {{ const G = J.grid, c = G.cells[{d}][{i}]; const r = {{ tD: c.tD !== undefined ? c.tD : G.tDs[{d}], tA: G.tDs[{d}] + c.tau, coarse: c }};
              const m = jFineMsg(r, 0); self.jDbg = null; self.jStore = null; const I = J.inp, D = 0;
              for (const row of (window.ROWS || [])) {{ const tD = G.tDs[row]; journeyRun({{ type: 'jrow', id: 0, row, s0: I.s0, k: I.k, tD, gap: 1, taus: G.taus.filter(tau => tD + tau <= G.t0 + I.tMax * 1.0001), mul: 4, tol: 1e-4, satVer, vb: I.vb, ...physicsParams() }}); }}
              const t0 = performance.now(); const o = journeyRun(m); return {{ ok: o.ok, tot: (o.dv1k || 0) + (o.dv2k || 0), dbg: self.jDbg, vrel0: m.vrel0, flightTime, s0t: m.s0.t, tD: m.tD, ms: Math.round(performance.now() - t0) }}; }})()""")
            print(d, i, json.dumps(r), flush=True)
        await b.close()
asyncio.run(main())
