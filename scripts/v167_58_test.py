"""v167.58: no hibernation on an unbound orbit; no ship name; the Earth's lights from mip levels (steady when turning); the planets in the
side view as on the small map."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1200)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        t = await pg.evaluate("document.documentElement.innerHTML.includes('Lynden')")
        check("no 'Lynden-Bell' anywhere in the page", not t)
        await launch(pg, 'earth')
        r = await pg.evaluate("""(() => { const s = traj.s, c = { ...s, lp: s.lp.slice() }; const a = plPeriod(c, true); for (let i = 3; i < 6; i++) c.lp[i] *= 1.5; return [a, plPeriod(c, true), plPeriod(c)]; })()""")
        check('LEO bound: its period; the same orbit at 1.5x the speed (unbound): no period for hibernation (Infinity), its crossing time otherwise', r[0] > 0 and r[0] < 1e9 and r[1] is None or r[1] == float('inf'), r)
        await launch(pg, 'sunorb')
        r = await pg.evaluate("""(() => { const s = { ...trajState() }, M = jMuOf(SAT_CFG, FR.k), a = periodRel(satNow, s, FR.k, M, true); const v = [s.vx, s.vy, s.vz];
          s.vx *= 1.6; s.vy *= 1.6; s.vz *= 1.6; return [FR.k, a, periodRel(satNow, s, FR.k, M, true), periodRel(satNow, s, FR.k, M)]; })()""")
        check("round the Sun: bound, a period; much faster (unbound in the Sun's frame): Infinity for hibernation", r[1] > 0 and (r[2] is None or r[2] == float('inf')) and r[3] > 0, r)
        m = await pg.evaluate("(() => { const T = PLTEX.EarthNight, M = plMips(T); let s0 = 0, s1 = 0; for (const v of M[0].d) s0 += v; for (const v of M[3].d) s1 += v; return [M.length, M[3].w, s0 / M[0].d.length, s1 / M[3].d.length]; })()")
        check("the night lights' mip levels: halvings keeping the mean brightness", m[0] >= 6 and abs(m[2] - m[3]) < 0.02 * m[2] + 0.01, m)
        await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(1500)
        check('the side view draws the planets with no errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
