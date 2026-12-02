"""Core smoke test (~1 minute): run after any non-trivial change. Each check prints PASS/FAIL; exit code 1 on any failure.
Needs the test server on localhost:8765. The slower, detailed tests (sky_test, node_test, start_menu_test, ...) are for
physics/rendering changes and releases."""
import asyncio, sys, time
from playwright.async_api import async_playwright

GLOW = "(()=>{const d=glowImage().data; let s=0; for(let i=3;i<d.length;i+=4) s+=d[i]; return s/(d.length/4)})()"
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info != '' else ''))

async def main():
    t0 = time.time()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 393, 'height': 852}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e) + ' @ ' + (e.stack or '').split(chr(10))[1:3].__str__()))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        # 1. Sun start: pilot view, stars, glow
        await pg.click('#launchBtn'); await pg.wait_for_timeout(4000)
        r = await pg.evaluate(f"({{view: viewMode, n: sky2.n, real: [...sky2.real.slice(0, sky2.n)].filter(x=>x).length, maps: skyGlow.maps.length, glow: {GLOW}, R: Math.hypot(ship.x, ship.y)*KPC}})")
        check('Sun start: pilot view, position', r['view'] == 'pilot' and abs(r['R'] - 8.2) < 0.05, f"R {r['R']:.2f} kpc")
        check('Sun start: star pool with the real stars', r['n'] > 15000 and r['real'] > 10000, f"{r['n']} stars, {r['real']} real")
        check('Sun start: glow loaded', r['maps'] > 0 and r['glow'] > 20, f"maps {r['maps']}, glow {r['glow']:.0f}")
        # the minimap's contours: their view centred on the inset (before v104, on the screen's middle: none were drawn)
        r = await pg.evaluate("""(() => { const o = strokeContours; let got = null;
          window.strokeContours = function(g, al, px, vis) { if (drawingMini) { const s = vis.reduce((n, v) => n + v[1].length, 0); got = { segs: s, off: Math.hypot(vis.view[0], vis.view[1]) / vis.view[2] }; } return o(g, al, px, vis); };
          draw(performance.now()); window.strokeContours = o; return got; })()""")
        check('minimap contours', r is not None and r['segs'] > 1000 and r['off'] < 0.5, r)
        # the planner's buttons are left alone between refreshes (Safari drops a click across a rewrite, v111);
        # a slow click on Execute starts it
        await pg.click('#nodeBtn'); await pg.fill('#nodeV0', '-200'); await pg.evaluate("document.activeElement.blur()"); await pg.wait_for_timeout(400)
        await pg.evaluate("""window.__mut = 0; window.__mo = new MutationObserver(ms => { __mut += ms.length; });
          __mo.observe(document.querySelector('.np-act'), { subtree: true, childList: true, attributes: true, characterData: true })""")
        await pg.wait_for_timeout(1500)
        mut = await pg.evaluate("__mo.disconnect(), __mut")
        await pg.click('#nodeExec', delay=250); await pg.wait_for_timeout(200)
        r = await pg.evaluate("[node && node.exec, nodeEl.exec.textContent]")
        check('planner: buttons untouched between refreshes; Execute starts', mut == 0 and r[0] == 'warp' and r[1] == 'Abort', f"{mut} mutations, {r}")
        await pg.click('#nodeExec'); await pg.evaluate("nodeClear(); pathDirty = true; nodeOpen(false); setWarp(WARP_ONE)"); await pg.wait_for_timeout(300)
        # 2. frame cycle with a target
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'LMC'))"); await pg.wait_for_timeout(200)
        seq = [await pg.evaluate("$('frameBtn').textContent")]
        for _ in range(3): await pg.click('#frameBtn'); await pg.wait_for_timeout(120); seq.append(await pg.evaluate("$('frameBtn').textContent"))
        check('frame cycle', seq == ['Frame: Sgr A*', 'Frame: LMC', 'Frame: bar', 'Frame: Sgr A*'], ' > '.join(seq))
        # 3. manoeuvre planner opens, node placed
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(200); await pg.click('[data-tm="1"]'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("({open: !nodeEl.panel.hidden, node: !!node})")
        check('manoeuvre planner opens', r['open'] and r['node'], str(r))
        await pg.click('#nodeClearBtn'); await pg.wait_for_timeout(200)
        # 4. map view renders
        await pg.click('#viewBtn'); await pg.wait_for_timeout(800)
        check('map view', await pg.evaluate("viewMode") == 'map' and await pg.evaluate("mapHits.length") > 50)
        await pg.click('#viewBtn'); await pg.wait_for_timeout(300)
        # 5. a warped stretch: time advances, ship stays on its orbit
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6*YR))"); await pg.wait_for_timeout(3000)
        r = await pg.evaluate("({t: flightTime*UNIT_S/3.156e13, R: Math.hypot(ship.x, ship.y)*KPC})")
        check('warp 1 Myr/s: time and orbit', r['t'] > 1 and 7.5 < r['R'] < 10, f"{r['t']:.1f} Myr, R {r['R']:.2f} kpc")
        # 6. new start round Sgr A* after the Sun (glow at once, exposure, shadow)
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        await pg.keyboard.press('3'); await pg.wait_for_timeout(150); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate(f"({{R: Math.hypot(ship.x, ship.y, ship.z)/MW_RS, glow: {GLOW}, dm: skyExpo.dm, lens: !!bhLens(pilotFocal()), stale: skyGlow.stale}})")
        check('Sgr A* start: orbit at 30 r_s', abs(r['R'] - 30) < 0.5, f"{r['R']:.1f} r_s")
        check('Sgr A* start: glow within 1.5 s, exposure', r['glow'] > 20 and not r['stale'] and r['dm'] > 6, f"glow {r['glow']:.0f}, dm {r['dm']:.1f}")
        check('Sgr A* start: lensing on', r['lens'])
        # SAS on the centre through a warp change and a pause (the spin went NaN on pausing in v95)
        await pg.evaluate("if (sasMode !== 'centre') setSas('centre'); setWarp(WARP_LEVELS.indexOf(60))"); await pg.wait_for_timeout(2500)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(3600))"); await pg.wait_for_timeout(500)
        await pg.evaluate("setWarp(WARP_PAUSE)"); await pg.wait_for_timeout(500); await pg.evaluate("setWarp(WARP_LEVELS.indexOf(3600))"); await pg.wait_for_timeout(1000)
        # (the SAS aims where Sgr A* appears: its true direction through the aberration, ~7.8 deg off at 0.13 c)
        off = await pg.evaluate("(()=>{ const S=ship, o=[0,0,0]; relUpdate(); relAberr(-S.x/Math.hypot(S.x,S.y,S.z), -S.y/Math.hypot(S.x,S.y,S.z), -S.z/Math.hypot(S.x,S.y,S.z), o); return 57.296*Math.acos(Math.min(1, S.fx*o[0]+S.fy*o[1]+S.fz*o[2])) })()")
        check('SAS on the centre through warp change and pause', off is not None and off < 0.5, f"{off} deg")
        await pg.evaluate("setSas('off'); setWarp(WARP_LEVELS.indexOf(1))")
        # 7. start in orbit round a cluster
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 5139')")
        await pg.evaluate(f"selectLP('sat:{k}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("({frame: $('frameBtn').textContent, sst: sst.n})")
        check('cluster start (NGC 5139): frame, its stars', r['frame'] == 'Frame: \u03c9 Centauri (NGC 5139)' and r['sst'] > 1000, str(r))
        # into its core (3 pc): the exposure follows the cluster's light, so the glow does not burn out to white (before v105 it did)
        await pg.evaluate(f"""(() => {{ const q = new Float64Array(6); satAtRot(satNow, {k}, flightTime, q);
          const d = [ship.x - q[0], ship.y - q[1], ship.z - q[2]], n = Math.hypot(...d), r = 3 * PC;
          ship.x = q[0] + d[0] / n * r; ship.y = q[1] + d[1] / n * r; ship.z = q[2] + d[2] / n * r;
          ship.fx = -d[0] / n; ship.fy = -d[1] / n; ship.fz = -d[2] / n; orthonormalise(); shipJumps++; }})()""")
        await pg.wait_for_timeout(3000)
        r = await pg.evaluate("""(() => { const d = glowImage().data; let s = 0; for (let i = 0; i < d.length; i += 4) if (Math.max(d[i], d[i+1], d[i+2]) >= 250) s++; return { E: skyExpo.E, white: s / (d.length / 4) }; })()""")
        check('inside a cluster core: exposure follows, no white-out', r['E'] < 0.1 and r['white'] < 0.2, r)
        # 8. other galaxies
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(200)
        await pg.evaluate("setGalaxy('bar'); launch()"); await pg.wait_for_timeout(1500)
        n_bar = await pg.evaluate("sky2.n")
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(200)
        await pg.evaluate("setGalaxy('ell'); selectLP('loop'); launch()"); await pg.wait_for_timeout(1500)
        n_ell = await pg.evaluate("sky2.n")
        check('barred and elliptical galaxies launch', n_bar > 5000 and n_ell > 5000, f"stars {n_bar}, {n_ell}")
        check('no page errors', not errs, '; '.join(errs[:3]))
        await b.close()
    print(f"{sum(results)}/{len(results)} passed in {time.time() - t0:.0f} s")
    sys.exit(0 if all(results) else 1)
asyncio.run(main())
