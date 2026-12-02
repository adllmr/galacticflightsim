"""v167.53: a marker at a planet's centre not hidden by it (the centre marker's flicker); a planet wholly behind a nearer one not drawn
(from Earth-Moon L2 the Earth is behind the Moon); Saturn's rings' profile (B dense, Cassini Division thin, Encke gap empty) and the
rings ray-cast with the planet; the quick first sky map replaced by a full one with the clock stopped."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        t = await pg.evaluate("[plRingTau(105000), plRingTau(120000), plRingTau(133600), plRingTau(128000), plRingTau(80000), plRingTau(150000)]")
        check("Saturn's rings: B dense (tau > 1.5), the Cassini Division thin, the Encke gap empty, A between, C thin, nothing beyond F", t[0] > 1.5 and t[1] < 0.2 and t[2] == 0 and 0.3 < t[3] < 0.8 and t[4] < 0.25 and t[5] == 0, t)
        await launch(pg, 'pld:2'); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(1500)
        o = await pg.evaluate("""(() => { occBuild(pilotFocal(), null); const q = PLF.list.find(q => q.p.name === 'Earth'), d = Math.hypot(...q.D), u = q.D.map(x => x / d), R = q.p.R / AU_KM * AU_U(); return [occHidden(u, d), occHidden(u, d + 0.5 * R), occHidden(u, d + 3 * R)]; })()""")
        check("a point at a planet's centre (or inside it) not hidden by it; one behind it hidden", o == [False, False, True], o)
        await launch(pg, 'pll:8:2'); await pg.evaluate("setView('pilot'); setSas('kill'); const q = PLF.list.find(q => q.p.moon); setNose(q.D.slice())"); await pg.wait_for_timeout(2500)
        e = await pg.evaluate("[PLF.list.find(q => q.p.name === 'Earth').md, PLF.list.find(q => q.p.moon).md !== undefined]")
        check('from Earth-Moon L2 the Earth, wholly behind the Moon, is not drawn (the Moon is)', e[0] is None and e[1], e)
        await launch(pg, 'pl:5'); await pg.evaluate("setView('pilot'); setSas('kill'); const q = PLF.list.find(q => q.p.name === 'Saturn'); setNose(q.D.slice())"); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("[PRDS.w * PRDS.h, !!PLTEX.Saturn]")
        check("Saturn close up ray-cast with its rings (its own kept image: coarse while moving, then at the screen's pixels)", r[1] and r[0] > 60000, r)
        # the quick map replaced with the clock stopped
        await launch(pg, 'sun'); await pg.evaluate("setWarp(0)"); await pg.evaluate("setView('pilot'); ship.x += 0.1; shipJumps++")
        try: await pg.wait_for_function("skyGlow.maps.length && skyGlow.maps[0].w < skyMapRes()[0]", timeout=60000, polling=200); q = True
        except Exception: q = False
        try: await pg.wait_for_function("skyGlow.maps.length && skyGlow.maps[0].w >= skyMapRes()[0]", timeout=90000, polling=500); await pg.wait_for_timeout(2000); ok = q and await pg.evaluate("skyGlow.maps[0].w >= skyMapRes()[0]")
        except Exception: ok = False
        check('after a jump with the clock stopped, the quick quarter-resolution sky map is replaced by a full one', ok, await pg.evaluate("[skyGlow.maps.map(m => m.w), skyMapRes()[0]]"))
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
