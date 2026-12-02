"""v167.63: the side view draws the orbit over a planet on its near side; the system's star in the small map and side view; a journey within
the Earth's system (to Earth-Moon L1) never moves the frame to the Sun's."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
PIX = """((x0, y0, w, h, test) => { const d = dpr, g = ctx.getImageData(Math.round(x0 * d), Math.round(y0 * d), Math.round(w * d), Math.round(h * d)); let n = 0;
  for (let i = 0; i < g.data.length; i += 4) if (test(g.data[i], g.data[i + 1], g.data[i + 2])) n++; return n; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await launch(pg, 'earth'); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(1500)
        n = await pg.evaluate("(" + PIX + ")(sideBox.x, sideBox.y, sideBox.w, sideBox.h, (r, g, b) => r < 90 && g > 200 && b > 200)")
        m = await pg.evaluate("(" + PIX + ")(sideBox.x, sideBox.y, sideBox.w, sideBox.h, (r, g, b) => Math.abs(r - 112) < 30 && Math.abs(g - 150) < 30 && b > 200)")
        check("LEO's side view: the orbit's near half drawn over the Earth's disc (cyan among the disc's blue)", n > 40 and m > 200, [n, m])
        await launch(pg, 'pll:2:4'); await pg.evaluate("setView('pilot'); setFrame(SAT_CFG.sun)"); await pg.wait_for_timeout(1500)   # (v167.80: the start is in L4's own frame; the Sun's shows it)
        y = await pg.evaluate("(() => { const b = insetSize(); return (" + PIX + ")(b.x, b.y, b.size, b.size, (r, g, bl) => r > 230 && g > 190 && g < 230 && bl < 110); })()")
        check('at Sun-Earth L4, the Sun\'s frame: the Sun drawn in the small map (yellow)', y > 5, y)
        await launch(pg, 'pld:2')
        await pg.evaluate("setView('map'); setTarget(pllBody(8, 1), true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000, polling=500)
        fr = set()
        for nm in ['Fastest', 'Cheapest', 'Balanced']:
            await pg.evaluate(f"(() => {{ const i = J.routes.findIndex(r => r.name.startsWith('{nm}')); if (i >= 0) {{ J.sel = i; jEl.corr.checked = true; jAccept(); }} }})()"); await pg.wait_for_timeout(4000)
            fr.add(await pg.evaluate("bodyName(FR.k)"))
        await pg.evaluate("jOpen(false); nodeOpen(false); nodeExecute(true)"); t0 = time.time()
        while time.time() - t0 < 500:
            await pg.wait_for_timeout(2000); fr.add(await pg.evaluate("bodyName(FR.k)"))
            if await pg.evaluate("nodeAll().length") == 0: break
        await pg.wait_for_timeout(3000); fr.add(await pg.evaluate("bodyName(FR.k)"))
        check("GEO to Earth-Moon L1 (each route accepted, then flown): the frame never the Sun's", 'Sun' not in fr, sorted(fr))
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
