"""v167.60: exact G and parsec (the Sun's pull as the planets' motions imply); the orbit analysis: (L_z, E) and the action diamond above,
J_R and J_z against J_phi below (no frequencies or surface of section)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""(() => { const C = SAT_CFG, e = plList().find(p => p.name === 'Earth'), E = e.d.el, au = AU_U(), nU = E[7] * Math.PI / 180 / 36525 * (UNIT_S / 86400);
          return [nU * nU * Math.pow(E[0] * au, 3) / C.m[C.sun] - 1, MW_MU, MYR]; })()""")
        check("the Sun's pull as the Earth's motion implies: n^2 a^3 / GM - 1 = 1.07e-5 (JPL's elements' own 7.7e-6 and the Earth-Moon's mass 3.0e-6; was 2.9e-5)", 0.9e-5 < r[0] < 1.25e-5, r)
        await pg.evaluate("openAn()"); await pg.wait_for_function("AN.actG.size >= SAT_CFG.nSat + 1", timeout=90000); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""(() => { const R = AN.rects, n = (p) => AN.hits.filter(h => h.p === p && h.k !== undefined).length;
          return [R.act.y === R.elz.y && R.act.x > R.elz.x, R.jr.y > R.elz.y && R.jz.y === R.jr.y && R.jz.x > R.jr.x, n('jr'), n('jz'), !R.sos && !R.freq]; })()""")
        check('the panels: (L_z, E) and the diamond on top, J_R and J_z against J_phi below (each with 200+ objects); no frequencies or section', r[0] and r[1] and r[2] > 200 and r[3] > 200 and r[4], r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
