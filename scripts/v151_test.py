"""v151: the projected orbit kept whole while it is refilled at high warp (no first look cutting it short), the launch menu's Lagrange
points named for the bar's near and far ends, the (L_z, E) point of a ship bound to a cluster or dwarf (the object's own), the orbit
analysis (frequencies over at least 10 Gyr by a fourth-order integrator; a cluster trapped at corotation on the corotation line; values
computed beforehand for the default settings, kept while warping; the actions following the objects; the surface of section's limit
fixed per integration and curved at its ends; the streams in E-L_z and the actions; hovering highlights an object or a stream in every
panel; subscripts), and the ten new streams."""
import asyncio, sys, math
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("START_OPTIONS.bar.map(o => o.key + ': ' + o.desc)")
        check('launch menu: L1 the near end, L2 the far end, L4/L5 90 degrees ahead of/behind the near end', r[0] == 'L1: Near end of the bar' and r[1] == 'L2: Far end of the bar' and r[3] == 'L4: 90° ahead of the near end' and r[4] == 'L5: 90° behind the near end', r)
        r = await pg.evaluate("[STREAM_DATA.length, STREAM_DATA.map(o => o.name).slice(9)]")
        check('19 streams: the ten new', r[0] == 19 and r[1] == ['Fimbulthul', 'Gjöll', 'Fjörm', 'M5', 'M92', 'Tucana III', 'Ophiuchus', 'C-19', 'Cetus-Palca', 'LMS-1'], r)
        r = await pg.evaluate("JSON.stringify([subParts('Ω_R'), subParts('(J_z − J_R) / J_tot')])")
        check('subscripts: the run after _ lowered', r == '[[["Ω",0],["R",1]],[["(J",0],["z",1],[" − J",0],["R",1],[") / J",0],["tot",1]]]', r)
        # --- the ship bound to a cluster and to a dwarf: their own (L_z, E)
        for nm in ['NGC 104', 'Fornax']:
            await pg.evaluate(f"(() => {{ const k = SAT_DATA.findIndex(o => o.name === '{nm}'); openMenu(); selectLP('sat:' + k); launch(); }})()")
            await pg.wait_for_function("!menuOpen() && !pathInFlight && !pathDirty && path.count > 0", timeout=90000); await pg.wait_for_timeout(300)
            r = await pg.evaluate(f"""(() => {{ const k = SAT_DATA.findIndex(o => o.name === '{nm}'); elzObjects(performance.now() + Math.random()); const o = ELZ.objs.find(o => o.k === k), sh = elzShip(), own = elzOf(ship.x, ship.y, ship.z, ship.vx - Omega * ship.y, ship.vy + Omega * ship.x, ship.vz);
              return [o.L, o.E, sh.L, sh.E, own[0], own[1]]; }})()""")
            check(f'(L_z, E) in orbit round {nm}: its point, not the ship\'s own', abs(r[2] - r[0]) < 1e-6 * abs(r[0]) + 1e-6 and abs(r[3] - r[1]) < 1e-6 * abs(r[1]) and abs(r[4] - r[0]) + abs(r[5] - r[1]) > 10, [round(x, 1) for x in r])
        # --- the analysis: seeded, NGC 104 on corotation, the actions, the streams
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && !pathDirty && path.count > 0", timeout=90000)
        await pg.keyboard.press('y'); await pg.wait_for_timeout(1000)
        # (v167.60: the frequencies and the surface of section gone: action space, J_R and J_z against J_phi, in their place)
        await pg.wait_for_function("AN.act.size >= SAT_CFG.nSat + 1 && ANS.elz.length === 19", timeout=60000)
        r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), J = AN.act.get(k).map(v => v * AN_KPCKMS), S = AN.act.get(SAT_CFG.sun).map(v => v * AN_KPCKMS);
          return { J, sun: S, rects: Object.keys(AN.rects).filter(k => AN.rects[k] && AN.rects[k].w > 0), jr: AN.hits.filter(h => h.p === 'jr' && h.k !== undefined).length, jz: AN.hits.filter(h => h.p === 'jz' && h.k !== undefined).length }; })()""")
        check("NGC 104's actions J_R 15-35, J_z 150-280; the Sun's J_R 2-12, J_z 0.1-1.5 kpc km/s", 15 < r['J'][0] < 35 and 150 < r['J'][1] < 280 and 2 < r['sun'][0] < 12 and 0.1 < r['sun'][1] < 1.5, [r['J'], r['sun']])
        check('the four panels: (L_z, E) and the diamond above, J_R and J_z against J_phi below, each with most objects', r['rects'][-4:] == ['elz', 'act', 'jr', 'jz'] and r['jr'] > 200 and r['jz'] > 200, r)
        try: await pg.wait_for_function("ANS.act.filter(D => D && [...D].some(isFinite)).length >= 15", timeout=20000)   # (v153: a few ms of them a frame: on a busy machine, waited for)
        except Exception: pass
        r = await pg.evaluate("[ANS.elz.filter(s => s.L.length > 10).length, ANS.act.filter(D => D && [...D].some(isFinite)).length]")
        check('the streams in E-L_z (all 19) and the actions', r[0] == 19 and r[1] >= 15, r)
        # hovering: a cluster in J_R-J_phi, then a stream's star in E-L_z
        h = await pg.evaluate("(() => { const h = AN.hits.find(h => h.p === 'jr' && h.k !== undefined && h.k !== SAT_CFG.sun), r = anCv.getBoundingClientRect(); return [h.x + r.left, h.y + r.top, h.k]; })()")
        await pg.mouse.move(h[0], h[1]); await pg.wait_for_timeout(300)
        r1 = await pg.evaluate("AN.hl")
        h2 = await pg.evaluate("(() => { const h = AN.hits.find(h => h.p === 'elz' && h.st !== undefined && !AN.hits.some(o => o.k !== undefined && Math.hypot(o.x - h.x, o.y - h.y) < 12)), r = anCv.getBoundingClientRect(); return h ? [h.x + r.left, h.y + r.top, h.st] : null; })()")
        r2 = None
        if h2: await pg.mouse.move(h2[0], h2[1]); await pg.wait_for_timeout(300); r2 = await pg.evaluate("AN.hl")
        check('hovering: a cluster highlighted in every panel; a stream likewise', r1 == {'k': h[2]} and h2 and r2 == {'st': h2[2]}, [r1, h, r2, h2])
        # warping: the values kept (none lost), the E-L_z points every frame
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e8 * YR))")
        r = await pg.evaluate("""(async () => { let lo = 1e9, fr = 0, same = 0, last = -1; const t0 = performance.now();
          while (performance.now() - t0 < 5000) { await new Promise(r => requestAnimationFrame(r)); lo = Math.min(lo, [...AN.act.values()].filter(J => J && isFinite(J[0])).length);
            fr++; if (ELZ.objAt === last) same++; last = ELZ.objAt; }
          return [lo, AN.act.size - 8, fr, same, flightTime * MYR]; })()""")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))")
        check('warping at 100 Myr/s: the objects\' actions kept (all but the few unbound at a time); E-L_z points recomputed every frame', r[0] >= r[1] and r[3] <= 1, r)
        await pg.keyboard.press('y')
        # --- the projected orbit at 100 Myr/s on the map: never cut short by a refill
        await pg.evaluate("setView('map'); setWarp(WARP_LEVELS.indexOf(1e8 * YR))")
        r = await pg.evaluate("""(async () => { let shrink = 0, parts = 0, prev = null, n = 0; const t0 = performance.now();
          while (performance.now() - t0 < 8000) { await new Promise(r => requestAnimationFrame(r)); if (!path.count || !isFinite(path.showW)) continue;
            const end = path.t0 + path.t[(path.head + pathN() - 1) % path.n]; if (path.stop === 'part') parts++;
            if (prev !== null && end < prev - 0.05 * path.showW) shrink++; prev = end; n++; }
          return [shrink, parts, n]; })()""")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))")
        check('the projected orbit at 100 Myr/s: never cut short (no first look shown for a refill)', r[0] == 0 and r[1] == 0 and r[2] > 20, r)
        check('no page errors', not errs, errs[:3])
        await b.close(); print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
