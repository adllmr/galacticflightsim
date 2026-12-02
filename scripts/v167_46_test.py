"""v167.46: the planets' surfaces (Mercury, Jupiter, Saturn, Uranus, Neptune maps; their rotation models); starts round a planet and at its
Lagrange points facing the planet (SAS Centre, held there in time warp); the map zoomed back in to a planet's scale; the Ecliptic button
(the map from the pole of the planetary system's plane)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
ANG = """((nm) => { const q = PLF.list.find(q => q.p.name === nm), n = Math.hypot(...q.D); return Math.acos(Math.min(1, (q.D[0] * ship.fx + q.D[1] * ship.fy + q.D[2] * ship.fz) / n)) * 180 / Math.PI; })"""
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
async def warp(pg, secs, wait):
    await pg.evaluate(f"setWarp(WARP_LEVELS.findIndex(v => v >= {secs}))"); await pg.wait_for_timeout(wait); await pg.evaluate("setWarp(0)")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        t = await pg.evaluate("""(() => { const out = {}; for (const nm of ['Mercury', 'Jupiter', 'Saturn', 'Uranus', 'Neptune']) { const T = PLTEX[nm]; out[nm] = T ? [T.w, T.h, !!plRotModel(nm, Date.now())] : null; } return out; })()""")
        check('maps loaded for Mercury, Jupiter, Saturn, Uranus, Neptune, each with a rotation model', all(v and v[2] for v in t.values()), t)
        # Jupiter's pole: RA 268.06, Dec 64.50 (J2000): in the simulation's axes, its texture axes' Z
        j = await pg.evaluate("""(() => { const B = plTexAxes('Jupiter'), D = Math.PI / 180, a = 268.056595 * D, d = 64.495303 * D, eq = [Math.cos(d) * Math.cos(a), Math.cos(d) * Math.sin(a), Math.sin(d)];
          const g = plAxes().g2s(EQ2GAL.map(r => r[0] * eq[0] + r[1] * eq[1] + r[2] * eq[2])), th = barAng(SAT_CFG, flightTime), c = Math.cos(th), s = Math.sin(th), q = [c * g[0] + s * g[1], -s * g[0] + c * g[1], g[2]];
          return B[2][0] * q[0] + B[2][1] * q[1] + B[2][2] * q[2]; })()""")
        check("Jupiter's map turned about its pole", j > 0.99999, j)
        for lp, nm, tol in [('pld:2', 'Earth', 0.5), ('pld:5', 'Saturn', 0.5), ('pll:2:2', 'Earth', 0.5), ('pll:2:4', 'Earth', 0.5)]:
            await launch(pg, lp); await pg.wait_for_timeout(1500); a0 = await pg.evaluate(f"{ANG}('{nm}')"); m = await pg.evaluate("sasMode")
            await warp(pg, 3600 if lp in ('pld:2', 'pld:5') else 86400, 5000); a1 = await pg.evaluate(f"{ANG}('{nm}')")
            # (v167.83, the user: at a Lagrange point the start looks at the parent body with Kill rot on; Centre then points at the Sun)
            if lp.startswith('pll'): check(f'start {lp}: the nose on {nm}, Kill rot on (held through time warp)', m == 'kill' and a0 < tol and a1 < 10, [m, round(a0, 3), round(a1, 3)])
            else: check(f'start {lp}: the nose on {nm} (SAS Centre), still there after time warp', m == 'centre' and a0 < tol and a1 < tol, [m, round(a0, 3), round(a1, 3)])
        # the map: zoomed out from LEO, back in again
        await launch(pg, 'earth'); await pg.evaluate("setView('map')"); await pg.wait_for_timeout(500)
        z = await pg.evaluate("(() => { const z0 = userZoom; mapZoomAt(1, W / 2, H / 2); const z1 = userZoom; mapZoomAt(z0 * 3, W / 2, H / 2); return [z0, z1, userZoom]; })()")
        check('the map zooms out from low Earth orbit and back in past the start\'s zoom', z[1] == 1 and z[2] > z[0] * 2.9, z)
        # the Ecliptic button: in the Sun's frame, the planets' projected distances from the Sun as their real ones (circles), not foreshortened
        await pg.evaluate("setFrame(SAT_CFG.sun); mapPan = [0, 0]; userZoom = Math.min(W, H) / 2 / (40 * AU_U()) / fitScale; scale = fitScale * userZoom; placeView(); ECL.mode = 'gal'; eclBtnUpd()"); await pg.wait_for_timeout(500)   # (v167.61: Galactic first; the button to Ecliptic)
        E = """(() => { const L = plList(), S = [0, 0, 0], P = [0, 0, 0], out = []; starPosRot(SAT_CFG.sun, flightTime, S); const s0 = toScreen(S[0], S[1], theta, S[2]);
          for (const nm of ['Earth', 'Jupiter', 'Neptune']) { const p = L.find(q => q.name === nm); plPosRot(p, flightTime, P); const s1 = toScreen(P[0], P[1], theta, P[2]); out.push(Math.hypot(s1[0] - s0[0], s1[1] - s0[1]) / (scale * Math.hypot(P[0] - S[0], P[1] - S[1], P[2] - S[2]))); }
          return [document.getElementById('eclBtn').hidden, ECL.act, out]; })()"""
        off = await pg.evaluate(E); await pg.click('#eclBtn'); await pg.wait_for_timeout(600); on = await pg.evaluate(E)
        check('Ecliptic: the button there in the Sun\'s frame; the planets\' orbits seen face-on (projected distances as the real ones, within 0.5%; foreshortened from the Galaxy\'s pole)',
              not off[0] and not off[1] and on[1] and all(abs(x - 1) < 0.005 for x in on[2]) and min(off[2]) < 0.9, [off, on])
        k = await pg.evaluate("""(() => { const L = plList(), p = L.find(q => q.name === 'Earth'), S = [0, 0, 0], P = [0, 0, 0], V = [0, 0, 0], h = 1e-11; starPosRot(SAT_CFG.sun, flightTime, S); plPosRot(p, flightTime, P); plPosRot(p, flightTime + h, V);
          const a = toScreen(P[0], P[1], theta, P[2]), b = toScreen(V[0], V[1], theta, V[2]), o = toScreen(S[0], S[1], theta, S[2]); return (a[0] - o[0]) * (b[1] - a[1]) - (a[1] - o[1]) * (b[0] - a[0]); })()""")
        check('Ecliptic: the Earth goes round anticlockwise (as from the ecliptic\'s north)', k < 0, k)
        await pg.evaluate("setFrame(-1)"); await pg.wait_for_timeout(400); h = await pg.evaluate("[document.getElementById('eclBtn').hidden, ECL.act]")
        check('outside a planetary system\'s frames the button is hidden and the map from the Galaxy\'s pole', h == [True, False], h)
        await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(1500)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
