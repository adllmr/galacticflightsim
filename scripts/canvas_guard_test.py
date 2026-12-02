"""Far-off geometry (v136): orbiting Gaia BH1's black hole (the map 14,000 km across, the rest of the galaxy ~1e15 px off), no arc
over 16,000 px in radius or centred over 1e6 px off reaches the canvas, and no dashed line runs far off the screen (Safari draws
these whole: 8-15 s stalls). Sgr A*'s horizon is still drawn when zoomed in on it."""
import asyncio, sys
from playwright.async_api import async_playwright
INIT = """(() => { const P = CanvasRenderingContext2D.prototype; window.__rec = null;
  const dashOf = new WeakMap(), sd = P.setLineDash; P.setLineDash = function (a) { dashOf.set(this, !!(a && a.length)); return sd.call(this, a); };
  const arc = P.arc; P.arc = function (x, y, r, ...a) { const R = window.__rec; if (R) { R.arcs++; if (r > 16000 || Math.abs(x) > 1e6 || Math.abs(y) > 1e6) R.bigArc++; if (R.arcNear !== undefined && r > 0) R.arcNear = Math.max(R.arcNear, r); } return arc.call(this, x, y, r, ...a); };
  const ln = P.lineTo; P.lineTo = function (x, y) { const R = window.__rec; if (R && dashOf.get(this) && (Math.abs(x) > 1e5 || Math.abs(y) > 1e5)) R.bigDash++; return ln.call(this, x, y); }; })()"""
REC = "async () => { window.__rec = { arcs: 0, bigArc: 0, bigDash: 0 }; await new Promise(r => setTimeout(r, 1500)); const x = window.__rec; window.__rec = null; return x; }"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.add_init_script(INIT)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Gaia BH1 (black hole)')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        for view in ['pilot', 'map']:
            await pg.evaluate(f"setView('{view}')"); await pg.wait_for_timeout(800)
            r = await pg.evaluate(REC)
            check(f'Gaia BH1, {view}: no huge or far-off arcs, no far dashed lines', r['arcs'] > 0 and r['bigArc'] == 0 and r['bigDash'] == 0, r)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sgra')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(800)
        h = await pg.evaluate("(() => { const rh = scale * MW_RS; return [rh, Math.hypot(cx - W / 2, cy - H / 2)]; })()")
        check("Sgr A*'s start: its horizon (on the screen) still drawn", h[0] > 0.4 and h[1] < 600, h)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
