"""v154: a targeted star's marker on its own track at 10 Myr/s; the clock at 1 s/s far into a flight (compensated sums); on rails in
Earth's orbit (100 Myr/s, still 1 AU from the Sun); the journey planner from Earth's orbit (Kepler coasting to a departure 50 Myr on,
the star's well in the coarse grid, Accept as soon as the chosen route is worked out), the burn a point of the projected orbit (drawn
through it), the route flown end to end; the Solar neighbourhood to NGC 104 (Balanced, Execute all); the launch menu at time 0 (the
flight back on Resume); the (L_z, E) plane's zoom reset on a launch; every Find entry's factfile."""
import asyncio, sys, time
from playwright.async_api import async_playwright
FLOWN = """(() => { const q = bodyAtNow(J.active.k, new Float64Array(6)), w = jInert({ x: ship.x, y: ship.y, z: ship.z, vx: ship.vx, vy: ship.vy, vz: ship.vz, Om: Omega, t: flightTime }, new Float64Array(6));
  return [!!node || nodeQ.length > 0, Math.hypot(q[0] - w[0], q[1] - w[1], q[2] - w[2]) * KPC * 1000, Math.hypot(q[3] - w[3], q[4] - w[4], q[5] - w[5]) * KMS, J.active.off * KPC * 1000, J.active.vIns * KMS]; })()"""
# (v167.66: 800 s: since v167.65 each correction is worked out at its own time, so Execute all stops there; headless ~13 min)
WAIT_FLY = """(async () => { const t0 = performance.now(); while (performance.now() - t0 < 800000 && (node || nodeQ.length)) await new Promise(r => setTimeout(r, 250));
  await new Promise(r => setTimeout(r, 2000)); return true; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        # --- every Find entry's factfile (and every multiple system's members)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        r = await pg.evaluate("""(() => { const bad = [], so = starObjs(), C = SAT_CFG; let n = 0; const all = [...findDB()];
          so.forEach((o, j) => { if (o.comp) all.push(starEntry(C.sun + 1 + j)); });
          for (const e of all) { if (e.kind === 'grp') continue; n++; try { const f = factOf(e);   // (v167.59: groups of Lagrange points have none)
             if (!f || !f.secs) bad.push(e.name); } catch (x) { bad.push(e.name + ': ' + x.message); } }
          const lmc = factOf({ kind: 'body', k: SAT_DATA.findIndex(o => o.name === 'LMC') }), bh = factOf({ kind: 'body', k: SAT_DATA.findIndex(o => o.name === 'BH 140') });
          const row = (f, key) => f.secs.flatMap(s => s.r).find(x => x[0] === key);
          return [n, bad, row(lmc, '[Fe/H]')[1], row(bh, '[Fe/H]')[1]]; })()""")
        check('every Find entry\'s factfile opens (the LMC\'s [Fe/H] from the literature, BH 140\'s unknown)', r[0] > 2000 and not r[1] and r[2].startswith('-0.50') and r[3] == 'unknown', r)
        # --- the target's marker at 10 Myr/s: on its own track
        await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Arcturus'), true); setWarp(WARP_LEVELS.indexOf(1e7 * YR))")
        r = await pg.evaluate("""(async () => { let mx = 0, n = 0; const a = new Float64Array(6), q = new Float64Array(6), t0 = performance.now();
          while (performance.now() - t0 < 5000) { await new Promise(r => requestAnimationFrame(r)); bodyAtRotNow(targetBody, a); satObjTo(satNow, targetBody, flightTime); satAtRot(satNow, targetBody, flightTime, q);
            mx = Math.max(mx, Math.hypot(a[0] - q[0], a[1] - q[1], a[2] - q[2]) * KPC * 1000); n++; }
          return [mx, n, flightTime * MYR]; })()""")
        check('a targeted star at 10 Myr/s: its marker on its own track (under 1e-6 pc off; v153: ~1 pc ahead)', r[0] < 1e-6 and r[1] > 20 and r[2] > 10, r)
        # --- the clock at 1 s/s at 50 Myr
        await pg.evaluate("setTarget(-1); setWarp(WARP_LEVELS.indexOf(1e8 * YR))"); await pg.wait_for_function("flightTime * MYR > 50", timeout=60000)
        await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(500)
        r = await pg.evaluate("""(async () => { const f0 = flightTime, t0 = performance.now(); await new Promise(r => setTimeout(r, 5000)); return [(flightTime - f0) * UNIT_S, (performance.now() - t0) / 1000, flightTime * MYR]; })()""")
        check('the clock at 1 s/s at 50 Myr: runs at 1 s/s (within 15%)', abs(r[0] / r[1] - 1) < 0.15, r)
        # --- the launch menu: the Galaxy at time 0; the flight back on Resume
        r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), q = new Float64Array(6), t1 = flightTime; satAtRot(satNow, k, flightTime, q); const p1 = [...q];
          openMenu(); const t0 = flightTime, E0 = satMake(SAT_CFG, false), q0 = satAtRot(E0, k, 0, new Float64Array(6)); bodyAtRotNow(k, q); const d0 = Math.hypot(q[0] - q0[0], q[1] - q0[1], q[2] - q0[2]) * KPC * 1000;
          resumeFlight(); satAtRot(satNow, k, flightTime, q); return [t1 * MYR, t0, d0, flightTime === t1, Math.hypot(q[0] - p1[0], q[1] - p1[1], q[2] - p1[2])]; })()""")
        check('the launch menu shows today\'s Galaxy (time 0; NGC 104 where a new start has it); Resume brings the flight back', r[1] == 0 and r[2] < 0.01 and r[3] and r[4] < 1e-9, r)
        # --- the (L_z, E) plane's zoom: reset on a launch
        await pg.evaluate("openAn(); AN.v.elz = { l0: -1, l1: 1, e0: -1, e1: 0, user: true }; closeAn(); openMenu(); selectLP('sun'); launch()")
        await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        r = await pg.evaluate("AN.v.elz"); check('the (L_z, E) plane back at its own fit on a new launch', r is None, r)
        # --- on rails: Earth's orbit at 100 Myr/s
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000); await pg.wait_for_timeout(500)
        AU = "(() => { const q = new Float64Array(6); starFresh(SAT_CFG.sun); satAtRot(satNow, SAT_CFG.sun, flightTime, q); return Math.hypot(ship.x - q[0], ship.y - q[1], ship.z - q[2]) * KPC * 206264806; })()"
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e8 * YR))"); await pg.wait_for_timeout(3000)
        r = await pg.evaluate(f"[traj.rail, WARP_NAMES[warpEff], flightTime * MYR, {AU}]")
        check('on rails in Earth\'s orbit: 100 Myr/s (no orbit limit), still 1 AU from the Sun (within 2%)', r[0] and r[1] == '100 Myr/s' and r[2] > 100 and abs(r[3] - 1) < 0.02, r)
        await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(300)
        # --- the journey planner from Earth's orbit to NGC 5139 (orbit), Cheapest
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 5139'), true); jOpen(true)"); await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-jg=\"orbit\"]').click()"); t0 = time.time(); await pg.evaluate("document.getElementById('jPlan').click()")   # (v167.66: clicked in the page: headless, the map from Earth's orbit draws a few frames a second and Playwright's click timed out)
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000); dt = time.time() - t0
        r = await pg.evaluate("J.routes.map(r => [r.name, r.ok, Math.round(r.cost), Math.round(jTot(r)), +(tToYr(r.tD - flightTime) / 1e6).toFixed(2)])")
        ch = [x for x in r if x[0] == 'Cheapest']
        check('Earth\'s orbit to NGC 5139: planned in under a minute; Cheapest leaves ~50 Myr on, its estimate within 10% of the route worked out', dt < 60 and all(x[1] for x in r) and ch and ch[0][4] > 20 and abs(ch[0][2] / ch[0][3] - 1) < 0.1, [round(dt, 1), r])
        r = await pg.evaluate("""(() => { const keep = [J.busy, J.sel, J.routes[0].fine, J.routes[0].ok]; J.busy = true; J.sel = 0; jUI(); const a = jEl.accept.disabled; J.routes[0].fine = false; jUI(); const b = jEl.accept.disabled;
          [J.busy, J.sel, J.routes[0].fine, J.routes[0].ok] = keep; jUI(); return [a, b]; })()""")
        check('Accept: enabled for a route worked out while the others are still being worked out, not before', r == [False, True], r)
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name === 'Cheapest'); jEl.corr.checked = true; jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 2", timeout=200000); await pg.wait_for_timeout(500)
        r = await pg.evaluate("""(() => { const q = path.nodes[0], kN = (q.i - path.head + path.n) % path.n, ks = pathKs(Math.max(1, Math.ceil(pathN() / 3000)));
          return [nodeAll().length, ks.includes(kN), Math.abs(path.t0 + path.t[q.i] - node.t) * UNIT_S, Math.ceil(pathN() / 3000)]; })()""")
        check('the first burn is a point of the projected orbit (within a second of it), and drawn even where the drawing strides', r[0] in (3, 4, 5) and r[1] and r[2] < 1, r)
        await pg.evaluate("nodeExecute(true)"); t0 = time.time(); await pg.evaluate(WAIT_FLY)
        r = await pg.evaluate(FLOWN)
        check('the route flown end to end (on rails to the departure, Execute all): in orbit round NGC 5139 at its radius (within 0.5 pc) and speed (within 1 km/s)', not r[0] and abs(r[1] - r[3]) < 0.5 and abs(r[2] - r[4]) < 1, [round(time.time() - t0), r])
        # --- the Solar neighbourhood to NGC 104, Balanced, Execute all
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 104'), true); jOpen(true)"); await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-jg=\"rdv\"]').click()"); await pg.evaluate("document.getElementById('jPlan').click()")
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000)
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name === 'Balanced'); jEl.corr.checked = true; jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 2", timeout=200000)
        await pg.evaluate("nodeExecute(true)"); await pg.evaluate(WAIT_FLY)
        r = await pg.evaluate(FLOWN)
        check('the Solar neighbourhood to NGC 104 (Balanced, Execute all): at its centre (within 0.1 pc), moving with it (within 0.5 km/s)', not r[0] and r[1] < 0.1 and r[2] < 0.5, r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
