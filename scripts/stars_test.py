"""Stars as bodies (v119; v120: starts 20 radii out): the menu's Stars list (search, a start), orbits round Proxima Centauri, Sirius and Vega kept, the
Sun's pull still there thousands of years on (the v116-v118 bug: it switched off after ~3,000 years), a star's pull at
0.05 pc, the stars that are bodies left out of the real-star pool (drawn as bodies instead), and tapping one in view."""
import asyncio, json
from playwright.async_api import async_playwright
REL = """((k) => { const o = satAtRot(satNow, k, flightTime, new Float64Array(6)); const dx = ship.x - o[0], dy = ship.y - o[1], dz = ship.z - o[2];
  const ux = ship.vx - Omega * ship.y - (o[3] - Omega * o[1]), uy = ship.vy + Omega * ship.x - (o[4] + Omega * o[0]), uz = ship.vz - o[5];
  const r = Math.hypot(dx, dy, dz), v2 = ux * ux + uy * uy + uz * uz, m = SAT_CFG.m[k], E = 0.5 * v2 - m / r;
  return { r_AU: r * KPC * 1000 * 206264.8, a_AU: -m / (2 * E) * KPC * 1000 * 206264.8, t_yr: flightTime * MYR * 1e6, frame: $('frameBtn').textContent }; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.click('[data-cat="sr"]'); await pg.wait_for_timeout(300)
        n0 = await pg.evaluate("document.querySelectorAll('[data-lp^=\"star:\"], [data-sys]').length")
        await pg.fill('.sub-head input[type=search]', 'proxima'); await pg.wait_for_timeout(300)
        # (v122: Proxima is one of alpha Centauri's three: the search finds the system, whose small menu has it)
        n1 = await pg.evaluate("document.querySelectorAll('[data-lp^=\"star:\"], [data-sys]').length")
        await pg.click('[data-sys]'); await pg.wait_for_timeout(300)
        await pg.click('[data-lp="star:' + str(await pg.evaluate("starObjs().findIndex(o => o.name === 'Proxima Centauri')")) + '"]'); await pg.wait_for_timeout(400)
        m = await pg.evaluate("[launchBtn.textContent, scName.textContent, scText.textContent]")
        check('menu: stars listed (first 300), search, a start', n0 == 300 and n1 == 1 and m[0] == 'Launch' and 'Your starting orbit' in m[2] and 'est.' not in m[2].split('Radius')[0], [n0, n1, m[:2]])   # (v149: the card's factfile; Proxima's mass measured, not marked estimated)
        # search: Greek letters by their English names, constellations by their genitives, a letter's number optional (v122)
        sr = []
        for q in ['tau ceti', 'epsilon indi', 'alpha cen', 'zeta ret', '61 cygni']:
            if await pg.evaluate("startSys >= 0"): await pg.click('[data-back]'); await pg.wait_for_timeout(150)
            await pg.fill('.sub-head input[type=search]', q); await pg.wait_for_timeout(200)
            sr.append(await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].map(e => e.textContent)"))
        check('search: Greek letters and constellations spelt out', sr == [['τ Cet ›'], ['ε Indi ›'], ['α Centauri ›'], ['ζ1 Ret', 'ζ2 Ret'], ['61 Cygni ›']], sr)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        for name, ticks in [('Proxima Centauri', 3000), ('Sirius A', 3000), ('Vega', 3000)]:
            if name != 'Proxima Centauri':
                await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
                await pg.evaluate(f"selectLP('star:' + starObjs().findIndex(o => o.name === {json.dumps(name)}))"); await pg.wait_for_timeout(200)
                await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
            k = await pg.evaluate(f"SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === {json.dumps(name)})")
            r0 = await pg.evaluate(f"({REL})({k})")
            r1 = await pg.evaluate(f"async () => {{ paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(warpCap()); for (let i = 0; i < {ticks}; i++) tick(); paused = false; return ({REL})({k}); }}")
            # (Proxima at 0.01 AU: the positions' rounding at 8 kpc, ~30 km, is 2e-5 of the orbit a step: ~3e-3 over 50 orbits)
            tol = 6e-3 if name == 'Proxima Centauri' else 2e-3
            check(f'{name}: its frame, 20 radii (Proxima: 0.01 AU) out, orbit kept', r0['frame'] == f'Frame: {name}' == r1['frame'] and abs(r1['a_AU'] / r0['a_AU'] - 1) < tol and r1['t_yr'] > 0.1, [r0, r1])
        # the Sun's pull, ~6,000 years on (canonical steps from Earth's orbit, as the ship takes them; v167.77: at jMul 12, the steps v167.75 made 12x finer in a planetary system)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sunorb')"); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        a = await pg.evaluate("""async () => { paused = true; await new Promise(r => setTimeout(r, 50)); const T = trajState(), k = SAT_CFG.sun, m = SAT_CFG.m[k], o = new Float64Array(6);
          const aOf = (s) => { satObjTo(satNow, k, s.t); satAtRot(satNow, k, s.t, o); const dx = s.x - o[0], dy = s.y - o[1], dz = s.z - o[2];
            const ux = s.vx - s.Om * s.y - (o[3] - s.Om * o[1]), uy = s.vy + s.Om * s.x - (o[4] + s.Om * o[0]), uz = s.vz - o[5]; return -m / (2 * (0.5 * (ux * ux + uy * uy + uz * uz) - m / Math.hypot(dx, dy, dz))) * KPC * 1000 * 206264.8; };
          const a0 = aOf(T), t0 = performance.now(); let n = 0; jMul = 12; try { while (T.t * MYR * 1e6 < 6000 && n < 3e6) { canonStep(T); n++; } } finally { jMul = 1; }
          paused = false; return [a0, aOf(T), T.t * MYR * 1e6, n, performance.now() - t0]; }""")
        check("the Sun's pull still there 6,000 years on (Earth's orbit kept)", abs(a[1] - 1) < 2e-3 and a[2] >= 6000, a)
        # a star's pull at 0.05 pc: the ship at rest relative to Sirius, 0.05 pc from it
        g = await pg.evaluate("""(() => { const k = SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Sirius A'), t = 5; satObjTo(satNow, k, t); const o = satAtRot(satNow, k, t, new Float64Array(6));
          const d = 0.05 / 1000 / KPC, x = o[0] + d, y = o[1], z = o[2], th = barAng(SAT_CFG, t), c = Math.cos(th), s = Math.sin(th);
          const E = satClone(satNow, true); satShipAcc(E, x, y, z, t, o[3] - Omega * o[1], o[4] + Omega * o[0], o[5]);
          const kb = SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Sirius B'), ob = satAtRot(satNow, kb, t, new Float64Array(6));
          const db = [ob[0] - x, ob[1] - y, ob[2] - z], rb = Math.hypot(...db), gb = SAT_CFG.m[kb] / rb ** 3;
          const ax = satG[0] - gb * db[0], expect = SAT_CFG.m[k] / (d * d); satG[1] -= gb * db[1]; satG[2] -= gb * db[2]; return [ax / expect, satG[1] / expect, satG[2] / expect]; })()""")
        check("Sirius A's pull at 0.05 pc (less Sirius B's): GM/r^2 towards it (plus the LMC's, ~1%)", abs(g[0] + 1) < 0.02 and abs(g[1]) < 0.02 and abs(g[2]) < 0.02, g)
        # the real-star pool: no star that is a body
        dd = await pg.evaluate("""(() => { const k = SAT_CFG.sun + 1 + STAR_DATA.findIndex(r => r[0] === 'Sirius'); let near = 0;
          return [STAR_DATA.length, realStarData().length / 8 - [...Array(realStarData().length / 8).keys()].filter(i => !starNearCat(realStarData()[8 * i] / 10, realStarData()[8 * i + 1] / 10, realStarData()[8 * i + 2] / 10)).length]; })()""")
        check('real-star pool: the stars that are bodies left out (drawn as bodies)', dd[1] > 300, dd)
        # tap Sirius in the pilot's view: the target
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.keyboard.press('6'); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("(() => { const k = SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Sirius A'); const o = satAtRot(satNow, k, flightTime, new Float64Array(6)); setNose([o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]); setSas('kill'); })()")
        await pg.wait_for_timeout(800)
        hit = await pg.evaluate("(() => { const k = SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Sirius A'); const h = pilotHits.find(h => h.k === k); return h ? [h.x, h.y] : null; })()")
        if hit: await pg.mouse.click(hit[0], hit[1]); await pg.wait_for_timeout(300)
        tg = await pg.evaluate("bodyName(targetBody)")
        check('tap Sirius A in the pilot view: the target is its system (v134)', hit and tg == 'Sirius', [hit, tg])
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed")
asyncio.run(main())
