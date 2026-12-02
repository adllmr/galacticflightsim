"""v152: Resume flight truly resumes (the flight as it was, whatever was picked in the menu); Resume and Restart each half the Launch
button's width; the menu's map in Sgr A*'s frame; a multiple star's members picked apart once resolved (its centre of mass before);
the streams as lines (the Off / Lines / Stars setting; a click along a stream starts at the star there; the label not on the ship); the
observed tracks; the streams' threads (block steps, sharing the streams); the orbit analysis (frequencies steps by accuracy; the
section's view kept steady; its limit within half a pixel; the diamond's corner names outside it; the actions on a thread of their
own, gliding)."""
import asyncio, sys, math
from playwright.async_api import async_playwright
GO = """(async (nm, z) => { const C = SAT_CFG, k = C.sun + 1 + starObjs().findIndex(o => o.name === nm), q = new Float64Array(6);
  userZoom = z; scale = fitScale * z; mapPan = [0, 0]; await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  starPosRot(k, flightTime, q); let [sx, sy] = toScreen(q[0], q[1], theta); mapPan = [(sx - cx) / scale, (sy - cy) / scale];
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); starPosRot(k, flightTime, q); [sx, sy] = toScreen(q[0], q[1], theta);
  const h = menuHitAt(sx, sy); return [sx, sy, h && h.key, h && h.label]; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')   # (three streams' threads)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        # (v167.60: the frequency panel gone, and with it the frequencies computed beforehand: not checked)
        # --- the menu: a multiple star resolved or not
        r1 = await pg.evaluate(GO + "('Proxima Centauri', 3e3)"); r2 = await pg.evaluate(GO + "('Proxima Centauri', 3e5)")
        check('a multiple star unresolved: its centre of mass; resolved: Proxima itself', r1[2] and r1[2] != r2[2] and r2[3] and 'Proxima' in r2[3], [r1[2:], r2[2:]])
        await pg.mouse.click(r2[0], r2[1]); await pg.wait_for_timeout(400)
        r = await pg.evaluate("[startLP, starStartIdx(startLP) >= 0 && starObjs()[starStartIdx(startLP)].name]")
        check('clicking Proxima selects the start round Proxima', r[1] == 'Proxima Centauri', r)
        # --- a flight, then the menu: the map in Sgr A*'s frame; Resume the flight as it was
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("frameCheckbox.checked = true; frameCheckbox.dispatchEvent(new Event('change')); setWarp(WARP_LEVELS.indexOf(1e7 * YR))"); await pg.wait_for_timeout(2500)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))"); await pg.wait_for_timeout(300)
        S = "[flightTime, ship.x, ship.y, ship.vx, rotatingFrame, ST.t]"
        before = await pg.evaluate(S)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(400)
        r = await pg.evaluate("rotatingFrame"); check('the launch menu in Sgr A*\'s frame', r is False, r)
        r = await pg.evaluate("(() => { const L = $('launchBtn').getBoundingClientRect(), a = $('resumeBtn').getBoundingClientRect(), c = $('restartBtn').getBoundingClientRect(); return [L.width, a.width, c.width, c.right - a.left, L.left - a.left, L.right - c.right]; })()")
        check('Resume and Restart: equal widths, together spanning Launch', abs(r[1] - r[2]) < 1 and abs(r[3] - r[0]) < 1 and abs(r[4]) < 1 and abs(r[5]) < 1, r)
        await pg.evaluate("selectLP('L4')"); await pg.wait_for_timeout(500)
        await pg.click('#resumeBtn'); await pg.wait_for_timeout(500)
        after = await pg.evaluate(S)
        check('Resume flight: the flight as it was (time, place, frame, streams), not the start picked', abs(after[0] - before[0]) < 1e-9 + 0.02 * abs(before[0]) and abs(after[1] - before[1]) < 0.05 and after[4] == before[4] == True and abs(after[5] - before[5]) <= 0.02 * abs(before[5]) + 1e-6, [before, after])
        # --- streams: the setting, a pick, starts along a stream (v153: the lines removed; the setting Off / Stars)
        r = await pg.evaluate("[stMode, $('stMarkCheckbox').checked, $('stMarkCheckbox').hidden, !!$('stModeSel')]")
        check('the streams setting: a checkbox (v158), on by default', r[0] == 'stars' and r[1] is True and r[2] is False and r[3] is False, r)
        await pg.evaluate("setView('map')")
        await pg.evaluate("setStMode('off')"); r = await pg.evaluate("streamsShown()"); await pg.evaluate("setStMode('stars')")
        check('streams off: none shown', r is False)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(400)
        r = await pg.evaluate("""(() => { const j = STREAM_DATA.findIndex(o => o.name === 'GD-1'), [i0, i1] = ST.rng[j], i = i0 + Math.floor((i1 - i0) / 3), th = barAng(SAT_CFG, flightTime), q = [0, 0, 0];
          const X = ST.x, o = 6 * i, c = Math.cos(th), s = Math.sin(th); const [sx, sy] = toScreen(c * X[o] + s * X[o + 1], -s * X[o] + c * X[o + 1], theta); const h = menuHitAt(sx, sy); return [h && h.key, j]; })()""")
        check('the menu: a stream\'s star picked where clicked (st:j:n)', r[0] and r[0].startswith('st:%d:' % r[1]), r)
        await pg.evaluate(f"selectLP('{r[0]}')"); await pg.wait_for_timeout(300)
        r2 = await pg.evaluate("[startLP, stStartN(startLP), $('launchBtn').textContent]")
        check('a start at that star', r2[0] == r[0] and r2[1] >= 0, r2)
        await pg.evaluate("launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        r = await pg.evaluate("(() => { const j = stStartIdx(flightStart), L = ST.label[j], X = ST.x, o = 6 * L; return Math.hypot(X[o] - (Math.cos(barAng(SAT_CFG, flightTime)) * ship.x - Math.sin(barAng(SAT_CFG, flightTime)) * ship.y), X[o + 1] - (Math.sin(barAng(SAT_CFG, flightTime)) * ship.x + Math.cos(barAng(SAT_CFG, flightTime)) * ship.y)) * KPC; })()")
        check('a stream start: its label\'s star well away from the ship (no flicker)', r > 0.3, r)
        r = await pg.evaluate("STREAM_DATA.filter(o => o.trk && o.trk.length > 6 && isFinite(o.med)).length")
        check('observed tracks and their medians for every stream', r == 19, r)
        # --- the streams' threads keep (better) pace at 100 Myr/s
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e8 * YR))")
        r = await pg.evaluate("""(async () => { const t0 = performance.now(), f0 = flightTime, s0 = ST.t; while (performance.now() - t0 < 6000) await new Promise(r => requestAnimationFrame(r));
          return [(flightTime - f0) * MYR, (ST.t - s0) * MYR, STW.w.length]; })()""")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))")
        check('the streams on several threads, at 100 Myr/s moving at least half as fast as the flight (2 cores here)', r[2] >= 2 and r[1] > 0.5 * r[0], r)
        # --- the orbit analysis
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("frameCheckbox.checked = true; frameCheckbox.dispatchEvent(new Event('change'))")
        await pg.keyboard.press('y'); await pg.wait_for_function("AN.actG.size >= SAT_CFG.nSat + 1", timeout=90000); await pg.wait_for_timeout(500)
        # (v167.60: the surface of section gone: its limit and view not checked)
        r = await pg.evaluate("(() => { const V = AN.viewAct; return [V.x1, V.y1]; })()")
        check('the action diamond\'s view wide enough for the corner names outside it', r[0] > 1.15 and r[1] > 1.05, r)
        r = await pg.evaluate("""(async () => { const n0 = AN.actLast; const t0 = performance.now(); while (AN.actLast === n0 && performance.now() - t0 < 5000) await new Promise(r => setTimeout(r, 50));
          const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), J = AN.act.get(k).map(v => v * AN_KPCKMS); return [AN.actLast !== n0, !!AN.actW, AN.actDur, J]; })()""")
        check('the actions on their own thread, all of them several times a second; NGC 104 J_R 15-35, J_z 150-280', r[0] and r[1] and r[2] < 1000 and 15 < r[3][0] < 35 and 150 < r[3][1] < 280, r)
        check('no page errors', not errs, errs[:3])
        await b.close(); print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
