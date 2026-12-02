"""Black holes and the new systems (v132): the Black holes menu (Sgr A* and the six black-hole binaries), their small menus, the
Stars menu without them; orbits a^3/P^2 = M; Gaia BH1's star where El-Badry et al. put it (0.8-2 AU from the black hole); a start round
a black hole kept, one round all four stars of Castor kept; a ship dropped onto a black hole captured (the clock stops, as at Sgr A*);
on the map, only stars with names are named (catalogue-only ones once targeted)."""
import asyncio, json, sys
from playwright.async_api import async_playwright
from binaries_test import REL, IDX
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8767/index.html'); await pg.wait_for_timeout(1500)
        top = await pg.evaluate("[...lpList.querySelectorAll('.lp')].map(e => e.dataset.lp || e.dataset.cat)")
        check('top menu: Sgr A* moved into Black holes', 'sgra' not in top and 'bh' in top, top)
        await pg.click('[data-cat="bh"]'); await pg.wait_for_timeout(300)
        items = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].map(e => e.textContent)")
        check('Black holes: Sgr A* and six binaries, each a small menu', items[0] == 'Sgr A* ›' and len(items) == 7 and all('›' in x for x in items), items)
        await pg.click('[data-sgra]'); await pg.wait_for_timeout(300)
        sg = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].map(e => e.textContent)")
        await pg.click('[data-lp="sgra"]'); await pg.wait_for_timeout(300)
        check("Sgr A*'s small menu: its orbits (v144: and S2's, then the 46 S stars); the circular one still starts", sg[:3] == ['Circular orbit', 'Plunging orbit', 'On S2\u2019s orbit'] and len(sg) == 49 and await pg.evaluate("startLP === 'sgra' && startCat('sgra') === 'bh'"), sg)
        await pg.click('[data-back]'); await pg.wait_for_timeout(200)
        await pg.click('[data-sys]'); await pg.wait_for_timeout(300)
        sub = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].map(e => e.textContent)")
        check('a black hole binary\'s small menu', sub[0] == 'Both bodies' and len(sub) == 3, sub)
        await pg.click('[data-back]'); await pg.click('[data-back]'); await pg.wait_for_timeout(200)
        await pg.click('[data-cat="sr"]'); await pg.wait_for_timeout(300)
        await pg.fill('.sub-head input[type=search]', 'gaia bh'); await pg.wait_for_timeout(300)
        n = await pg.evaluate("lpList.querySelectorAll('.lp.item').length")
        await pg.fill('.sub-head input[type=search]', 'castor'); await pg.wait_for_timeout(300)
        await pg.click('[data-sys]'); await pg.wait_for_timeout(300)
        sub = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].map(e => e.textContent)")
        check('Stars: no black holes; Castor\'s four stars', n == 0 and sub == ['All four stars', 'Castor A (both)', 'Castor Aa', 'Castor Ab', 'Castor B (both)', 'Castor Ba', 'Castor Bb'], [n, sub])
        await pg.click('[data-back]'); await pg.click('[data-back]'); await pg.wait_for_timeout(200)
        d = await pg.evaluate("""(() => { const C = SAT_CFG, AU = AU_KPC / KPC, A = new Float64Array(6), B = new Float64Array(6), out = {};
          for (const o of starObjs()) if (o.bary && o.sysTop !== undefined) { const Bn = o.bin, M = Bn.s[0][1] + Bn.s[1][1];
            satAt(satNow, C.sun + 1 + o.comps[0], 3, A); satAt(satNow, C.sun + 1 + o.comps[1], 3, B);
            out[o.name] = [Bn.a ** 3 / Bn.P ** 2 / M, Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]) / AU, Bn.a * (1 - Bn.e), Bn.a * (1 + Bn.e)]; }
          return out; })()""")
        check("new systems: Kepler's law, separations within a(1-e)..a(1+e)", len(d) == 21 and all(abs(x[0] - 1) < 0.01 and x[2] * 0.999 <= x[1] <= x[3] * 1.001 for x in d.values()), {k: [round(v, 3) for v in x] for k, x in d.items()})
        g = d['Gaia BH1']; check('Gaia BH1: a = 1.38 AU (9.27 + 0.93 solar masses, 185.6 days), e = 0.43', abs((g[2] + g[3]) / 2 - 1.38) < 0.02 and abs((g[3] - g[2]) / (g[3] + g[2]) - 0.432) < 0.01, g)
        dist = await pg.evaluate("Object.fromEntries(starObjs().filter(o => o.sysTop).map(o => [o.name, Math.hypot(...o.x) * 1000]))")
        check('distances: Gaia BH1 480 pc, Cygnus X-1 2.2 kpc, ε Indi 3.6 pc', abs(dist['Gaia BH1'] - 478) < 5 and abs(dist['Cygnus X-1'] - 2220) < 30 and abs(dist['ε Indi'] - 3.64) < 0.05, dist)
        first = True
        for name, mode in [('Gaia BH1 (black hole)', 'comp'), ('Castor', 'bary')]:
            if not first: await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
            first = False
            j = await pg.evaluate(f"{IDX}({json.dumps(name)})")
            await pg.evaluate(f"selectLP('star:{j}')"); await pg.wait_for_timeout(200)
            await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
            k, m = await pg.evaluate(f"(() => {{ const C = SAT_CFG, tot = (o) => o.bary ? o.comps.reduce((s, c) => s + tot(starObjs()[c]), 0) : C.m[C.sun + 1 + o.j]; return [C.sun + 1 + {j}, tot(starObjs()[{j}])]; }})()")
            r0 = await pg.evaluate(f"({REL})({k}, {m})")
            rs = await pg.evaluate(f"""async () => {{ paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(warpCap()); const rs = [];
              for (let i = 0; i < 1500; i++) {{ tick(); if (i % 50 === 0) rs.push(({REL})({k}, {m}).r_AU); }} paused = false; return rs; }}""")
            r1 = await pg.evaluate(f"({REL})({k}, {m})")
            tol, tmin = (1.03, 5e-7) if mode == 'comp' else (1.1, 0.001)    # (v134: round the black hole, 500 r_s: 9 s an orbit, kept to 3%)
            ok = r0['frame'] == f'Frame: {name}' == r1['frame'] and min(rs) > r0['r_AU'] / tol and max(rs) < tol * r0['r_AU'] and r1['t_yr'] > tmin
            if mode == 'comp': ok = ok and abs(r0['r_AU'] * 1.496e8 / (500 * 2.953 * 9.27) - 1) < 0.01
            check(f'{name}: start kept, its frame' + (' (500 r_s out)' if mode == 'comp' else ''), ok, [r0, r1, round(min(rs) / r0['r_AU'], 4), round(max(rs) / r0['r_AU'], 4)])
        # a ship at rest next to Gaia BH1's black hole falls in: captured
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        j = await pg.evaluate(f"{IDX}('Gaia BH1 (black hole)')"); await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        lost = await pg.evaluate(f"""async () => {{ paused = true; await new Promise(r => setTimeout(r, 50)); const k = SAT_CFG.sun + 1 + {j};
          const o = satAtRot(satNow, k, flightTime, new Float64Array(6)); traj.s.vx = o[3] - Omega * o[1] + Omega * traj.s.y; traj.s.vy = o[4] + Omega * o[0] - Omega * traj.s.x; traj.s.vz = o[5];
          setWarp(warpCap()); const T0 = performance.now(); for (let i = 0; i < 600 && !shipLost; i++) tick(); const t1 = flightTime; for (let i = 0; i < 20; i++) tick();
          paused = false; await new Promise(r => setTimeout(r, 600)); return [shipLost, flightTime === t1, Math.round(performance.now() - T0), $('readout').textContent.includes('event horizon')]; }}""")
        check('dropped onto a black hole: captured, the clock stopped', lost[0] and lost[1] and lost[3] and lost[2] < 20000, lost)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        # map names: zoomed in near the Sun (30 pc across), only named stars; a catalogue-only one once targeted
        nm = await pg.evaluate("""async () => { const seen = []; const orig = ctx.fillText;
          ctx.fillText = function (t, ...a) { seen.push(t); return orig.call(this, t, ...a); };
          setView('map'); setFrame(SAT_CFG.sun); focusFrame(); userZoom = 1e5 * KPC / fitScale; scale = fitScale * userZoom; await new Promise(r => setTimeout(r, 400));
          const so = starObjs(), byName = new Map(so.map(o => [o.name, o])), shown = seen.filter(t => byName.has(t));
          const cat = so.find(o => !o.named && !o.bary && !o.comp && Math.hypot(...o.x) < 0.004); seen.length = 0; setTarget(SAT_CFG.sun + 1 + cat.j); await new Promise(r => setTimeout(r, 400));
          const shown2 = seen.filter(t => t === cat.name); ctx.fillText = orig;
          return [shown.length, shown.filter(t => !byName.get(t).named), cat.name, shown2.length]; }""")
        check('map: only named stars named; a catalogue-only star once targeted', nm[0] > 3 and not nm[1] and nm[3] > 0, nm)
        # (v134) targeting a star of a multiple: its system's centre of mass
        tg = await pg.evaluate("(() => { const k = SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Gaia BH1 (black hole)'); targetBody = -1; setTarget(k); const a = satObj(targetBody).name; setTarget(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Castor Bb')); const b = satObj(targetBody).name; setTarget(targetBody); return [a, b, targetBody]; })()")
        check('targeting a star of a system targets the system', tg == ['Gaia BH1', 'Castor', -1], tg)
        # (v134) the plunging orbit round Sgr A*: pericentre 3 r_s (v145: 0.471 c in the hole's coordinate time, generalised Newtonian; 0.58 c to an observer at rest)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.click('[data-cat="bh"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-sgra]'); await pg.wait_for_timeout(200); await pg.click('[data-lp="sgraEcc"]'); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        ecc = await pg.evaluate("""async () => { paused = true; await new Promise(r => setTimeout(r, 50)); let rmin = 1e9, vmax = 0, tmin = 0, rmax = 0; const T0 = performance.now();
          setWarp(WARP_LEVELS.length - 1);
          for (let i = 0; i < 200000 && performance.now() - T0 < 60000; i++) { tick(); const T = traj.s, r = Math.hypot(T.x, T.y, T.z), v = Math.hypot(T.vx - Omega * T.y, T.vy + Omega * T.x, T.vz);
            if (r < rmin) { rmin = r; vmax = v; tmin = flightTime; } rmax = Math.max(rmax, r); if (tmin > 0 && flightTime > 2 * tmin) break; }
          paused = false; return [rmin / MW_RS, vmax / C_LIGHT, tmin * MYR * 1e6, rmax / (AU_KPC / KPC), shipLost]; }""")
        check('plunging orbit round Sgr A*: pericentre 3 r_s at 0.47 c (coordinate), 7.6 yr in, from 2,000 AU', abs(ecc[0] - 3) < 0.05 and abs(ecc[1] - 0.471) < 0.01 and 7 < ecc[2] < 8.3 and abs(ecc[3] - 2000) < 5 and not ecc[4], ecc)
        # (v135) near pericentre the projected orbit is still the whole orbit (~15 yr: its length from galPeriod, the hole's term exact)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sgraEcc')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.evaluate("async () => { paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(WARP_LEVELS.length - 1); while (Math.hypot(traj.s.x, traj.s.y, traj.s.z) / MW_RS > 6) tick(); setWarp(WARP_ONE); paused = false; pathDirty = true; pathReqId++; pathInFlight = false; }")
        import time as _t; _t0 = _t.time()
        await pg.wait_for_function("!pathDirty && !pathInFlight && path.count > 0", timeout=90000); print('DBG wait', round(_t.time() - _t0, 1), flush=True); await pg.wait_for_timeout(300)
        pp = await pg.evaluate("""(() => { let rmax = 0; const N = pathN(); for (let k = 0; k < N; k++) { const i = (path.head + k) % path.n; rmax = Math.max(rmax, Math.hypot(path.x[i], path.y[i], path.z[i])); }
          const last = (path.head + N - 1) % path.n; return [Math.hypot(ship.x, ship.y, ship.z) / MW_RS, rmax / (AU_KPC / KPC), (path.t[last] - path.elapsed) * MYR * 1e6]; })()""")
        check('plunging orbit, 6 r_s from the hole: the projected orbit reaches apocentre (2,000 AU), ~3 orbits long (v150: the part shown; 30% more is computed ahead)', pp[0] < 6.5 and pp[1] > 1950 and 40 < pp[2] < 50, pp)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
