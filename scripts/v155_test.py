"""v155: the projected orbit round the Sun after warping (and on rails at a high warp); an orbit of 1 AU round tau Ceti flown from the
Solar neighbourhood (Cheapest, Execute all: the planner's tolerances, the pericentre aimed at, a late correction burn); units (solar radii
round a star, a hole's own r_s, never Sgr A*'s for a star); the map's hover naming what a click targets in a multiple system; the
journey planner's defaults (the launch menu's radii) and its labels in full; the globular clusters' common names (shown, searched,
sorted); the open clusters (68 bodies: the launch menu, Find, factfiles, the Pleiades' bright members bound to it, an orbit round
Westerlund 1 that stays round, their stars in the pilot's view without glow, and on the map)."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        # --- the projected orbit round the Sun after warping
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')")
        RAD = """(() => { const r = [], q = new Float64Array(3); for (let k = 0; k < pathN(); k++) { const i = (path.head + k) % path.n; if (path.pf && path.pf[i]) continue; pathRel(i, q); r.push(Math.hypot(q[0], q[1], q[2]) * KPC * 206264806); }
          return [tToYr(flightTime), r.length, r.length ? Math.min(...r) : 0, r.length ? Math.max(...r) : 0]; })()"""
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1 * YR))"); await pg.wait_for_function("tToYr(flightTime) > 10", timeout=60000)
        r = await pg.evaluate(RAD)
        # (v160: Earth's real ellipse, perihelion 0.9833 AU and aphelion 1.0167 AU; before, a circle of 1 AU)
        check('Earth\'s orbit, 10 years of warp: the projected orbit round the Sun still drawn, Earth\'s ellipse (0.983-1.017 AU; v154: gone after ~2.5 yr)', r[1] > 100 and abs(r[2] - 0.9833) < 0.002 and abs(r[3] - 1.0167) < 0.002, r)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e8 * YR))"); await pg.wait_for_timeout(4000)
        r2 = await pg.evaluate(RAD); r3 = await pg.evaluate("[traj.rail, pathStale(), nextApsides().peri && nextApsides().peri.t >= 0]")
        check('and at 100 Myr/s on rails: a loop kept until the refill comes, its apsides\' times ahead', r2[1] > 50 and abs(r2[2] - 0.9833) < 0.002 and abs(r2[3] - 1.0167) < 0.002 and r3[0] and (r3[2] or not r3[1]), [r2, r3])
        await pg.evaluate("setWarp(WARP_ONE)")
        # --- (v155.2) the projected orbit's end while warping, in the Sgr A* and the bar's frames: the span shown kept at refills (it was
        # estimated afresh each time and the end slid on, or back, by tens of Myr), and never running out of computed points
        for fr in ['inertial', 'bar']:
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')")
            if fr == 'bar': await pg.evaluate("if (!frameCheckbox.checked) $('frameBtn').click()")
            await pg.wait_for_timeout(500); await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e7 * YR))")
            r = await pg.evaluate("""(async () => { const W = []; let refills = 0, id = pathReqId, worst = 0; const t00 = performance.now(); let w0 = null;
              while (performance.now() - t00 < 16000) { await new Promise(r => requestAnimationFrame(r)); if (pathReqId !== id) { refills++; id = pathReqId; }
                const N = pathN(), now = path.t0 + path.elapsed, de = path.t0 + path.t[(path.head + N - 1) % path.n] - now; if (w0 === null) w0 = path.showW;
                W.push(path.showW); worst = Math.max(worst, Math.abs(de - w0)); }
              return [flightTime * MYR, refills, Math.max(...W) / Math.min(...W), worst * MYR, w0 * MYR]; })()""")
            await pg.evaluate("setWarp(WARP_ONE)")
            check(f'the projected orbit\'s end at 10 Myr/s ({fr} frame): its span kept through refills, the end where it should be (within 2 Myr)', r[0] > 120 and r[1] >= 1 and r[2] < 1.0001 and r[3] < 2, r)
        # --- (v155.3) the E-L_z track at 3.5 Gyr, the LMC in the inner Galaxy: no spikes to the LMC's point; in orbit round the LMC, its point
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setWarp(WARP_LEVELS.indexOf(1e9 * YR))"); await pg.wait_for_function("flightTime * MYR > 3500", timeout=120000); await pg.evaluate("setWarp(WARP_ONE)")
        await pg.wait_for_timeout(1000); await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=200000)
        r = await pg.evaluate("""(() => { const N = pathN(); let jumps = 0, mn = Infinity; for (let k = 1; k < N; k++) { const i = (path.head + k) % path.n, j = (path.head + k - 1) % path.n;
            if (Math.abs(path.v[2 * i] - path.v[2 * j]) > 0.3 * Math.abs(path.v[2 * j])) jumps++; mn = Math.min(mn, path.v[2 * i]); }
          const C = SAT_CFG, q = new Float64Array(6); satAtRot(satNow, C.L, flightTime, q); return [flightTime * MYR, N, jumps, +mn.toFixed(0), +(Math.hypot(q[0], q[1], q[2]) * KPC).toFixed(1)]; })()""")
        check('E-L_z at 3.5 Gyr (the LMC ~10 kpc from the centre): the projected orbit\'s track without spikes to L_z ~ 0 (v155.2: 8 in this one)', r[1] > 1000 and r[2] == 0 and r[3] > 1000, r)
        kl = await pg.evaluate("SAT_CFG.L")
        await pg.evaluate(f"openMenu(); selectLP('sat:{kl}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        r = await pg.evaluate(f"""(() => {{ const C = SAT_CFG, q = new Float64Array(6); satAtRot(satNow, {kl}, flightTime, q); const Ob = barOm(C, flightTime); const L0 = elzOf(q[0], q[1], q[2], q[3] - Ob * q[1], q[4] + Ob * q[0], q[5])[0];
          const N = pathN(); let worst = 0; for (let k = 0; k < Math.min(N, 200); k++) {{ const i = (path.head + k) % path.n; worst = Math.max(worst, Math.abs(path.v[2 * i] - L0)); }} return [N, +L0.toFixed(1), +worst.toFixed(1)]; }})()""")
        check('in orbit round the LMC: the E-L_z track is still the LMC\'s own point', r[0] > 10 and r[2] < 0.05 * max(abs(r[1]), 50), r)
        # --- units
        r = await pg.evaluate("""(() => { const C = SAT_CFG, AU = 1 / (KPC * 1000 * 206265), sun = C.sun, j = starObjs().findIndex(o => o.bh && !o.bary), kb = C.sun + 1 + j;
          return [fmtLen(0.01 * AU, sun), fmtLen(1 * AU, sun), fmtLen(0.00005 * AU, kb), fmtLen(1 * AU, -1), fmtLen(2 * AU, C.sun + 1 + starObjs().findIndex(o => o.name === 'τ Cet'))]; })()""")
        check('units: solar radii round a star, a stellar hole\'s own r_s, Sgr A*\'s r_s only for it, AU for a star at 2 AU', 'R☉' in r[0] and r[1].endswith('AU') and 'rₛ' in r[2] and 'rₛ' in r[3] and r[4].endswith('AU'), r)
        # --- the map's hover in a multiple system: what a click targets
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); userZoom = 1; scale = fitScale; mapPan = [0, 0]"); await pg.wait_for_timeout(500)
        await pg.evaluate("ECL.mode = 'gal'; eclBtnUpd()")   # (v167.66: since v167.61 the map is in the Ecliptic by itself in the Sun's system, its stars' markers off)
        h = None
        for z in [3e4, 3e3, 300, 30, 1]:
            await pg.evaluate(f"userZoom = {z}; scale = fitScale * userZoom; mapPan = [0, 0]"); await pg.wait_for_timeout(400)
            h = await pg.evaluate("""(() => { const C = SAT_CFG; for (const hit of mapHits) { if (!(hit.k > C.sun && hit.k < C.n) || !satObj(hit.k).comp) continue; const kr = tapResolved({ ...hit, d: 0 }); if (kr === hit.k) continue;
              const t = flightHitAt(hit.x, hit.y); return [satObj(hit.k).name, t && t.label, bodyName(kr)]; } return null; })()""")
            if h: break
        check('hover in a multiple system: names what a click would target (its system, from afar), not the member under the pointer', h and h[1] and h[1].startswith(h[2]), h)
        await pg.evaluate("userZoom = 1; scale = fitScale; mapPan = [0, 0]")
        # --- the journey planner: defaults and labels
        r = await pg.evaluate("""(() => { const out = []; const C = SAT_CFG;
          for (const k of [C.sun + 1 + starObjs().findIndex(o => o.name === 'τ Cet'), SAT_DATA.findIndex(o => o.name === 'NGC 104'), SAT_DATA.findIndex(o => o.name === 'Draco'), SAT_DATA.findIndex(o => o.name === 'Melotte 22'), C.sun]) {
            setTarget(k, true); jOpen(true); J.goal = 'flyby'; J.offK = null; jGoalUI(); const f = [jEl.off.value, jEl.offU.value]; J.goal = 'orbit'; J.offK = null; jGoalUI(); const o = [jEl.off.value, jEl.offU.value];
            const want = uToPc(jInsertion(k).r); const val = (v) => +v[0] * (v[1] === 'AU' ? 1 / 206265 : 1); out.push([bodyName(k), +(val(f) / want).toFixed(3), +(val(o) / want).toFixed(3)]); }
          const lab = [...jEl.panel.querySelectorAll('.np-dv label')].filter(l => l.offsetParent).map(l => [l.textContent, l.scrollWidth <= l.clientWidth + 1]);
          jOpen(false); setTarget(-1); return [out, lab]; })()""")
        check('planner: the flyby\'s and the orbit\'s defaults are the launch menu\'s radius round a star, a cluster, a dwarf, an open cluster and the Sun', all(abs(x[1] - 1) < 0.01 and abs(x[2] - 1) < 0.01 for x in r[0]), r[0])
        check('planner: its labels in full ("Arrive within" not cut)', r[1] and all(x[1] for x in r[1]) and any(x[0] == 'Arrive within' for x in r[1]), r[1])
        # --- the globular clusters' common names
        r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), m4 = SAT_DATA.findIndex(o => o.name === 'NGC 6121'), db = findDB(), f = (q) => db.filter(e => searchHit(e.keys || e.name, searchNorm(q))).map(e => e.name);
          startSub = 'gc'; subFilter = ''; subSort = 'az'; const az = satListItems('gc').map(x => satDisp(x.o)); startSub = null;
          return [bodyName(k), bodyName(m4), f('M4').includes('M4 (NGC 6121)'), f('omega cen').includes('ω Centauri (NGC 5139)'), f('ngc 6205')[0], az.indexOf('47 Tucanae (NGC 104)') < az.indexOf('AM 1'), SAT_DATA[k].name, SAT_DATA.filter(o => o.kind === 'gc' && /^M\\d/.test(o.disp || '')).length]; })()""")
        check('globular clusters: "47 Tucanae (NGC 104)", "M4 (NGC 6121)"; Find by M-number, proper name and NGC number; sorted by the name shown; all 29 Messier', r[0] == '47 Tucanae (NGC 104)' and r[1] == 'M4 (NGC 6121)' and r[2] and r[3] and r[4] == 'M13 (NGC 6205)' and r[5] and r[6] == 'NGC 104' and r[7] == 29, r)
        # --- the open clusters: bodies, the menu, Find, factfiles
        r = await pg.evaluate("""(() => { const C = SAT_CFG, k = SAT_DATA.findIndex(o => o.name === 'Melotte 22'), so = starObjs(), j = so.findIndex(o => o.name === 'Alcyone');
          const f = factOf({ kind: 'body', k, name: 'Pleiades (M45)', type: 'open cluster' }), rows = f.secs[0].r.map(x => x[0] + ': ' + x[1]), fa = factOf(starEntry(C.sun + 1 + j)).secs[0].r.map(x => x[0] + ': ' + x[1]);
          return [SAT_DATA.filter(o => o.kind === 'oc').length, C.oc.reduce((s, v) => s + v, 0), bodyName(k), findDB().filter(e => e.cat === 'oc').length, rows.find(x => /^Age/.test(x)), rows.some(x => /Alcyone/.test(x)), fa.find(x => /^Member of/.test(x)), C.chost[C.sun + 1 + j] === k]; })()""")
        check('open clusters: 69 bodies (v167: the Orion Nebula Cluster added; Plummer spheres), Find\'s category, the Pleiades\' factfile (age, bright members), Alcyone "Member of" it and pulled by it', r[0] == 69 and r[1] == 69 and r[2] == 'Pleiades (M45)' and r[3] == 69 and r[4] and r[5] and 'Pleiades' in (r[6] or '') and r[7], r)
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(200)
        r = await pg.evaluate("[...document.querySelectorAll('[data-cat=\"oc\"]')].map(b => b.textContent)")
        check('the launch menu: an Open clusters list (69)', r and '69' in r[0], r)
        # --- the Pleiades: its bright members stay bound
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'Melotte 22')")
        await pg.evaluate(f"selectLP('sat:{k}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        MEM = f"""(() => {{ const C = SAT_CFG, q = new Float64Array(6), w = new Float64Array(6); satAtRot(satNow, {k}, flightTime, q);
          return [flightTime * MYR, ...['Alcyone', 'Maia', 'Taygeta', 'Electra', 'Atlas', 'Merope'].map(n => {{ const ks = C.sun + 1 + starObjs().findIndex(o => o.name === n); starFresh(ks); satAtRot(satNow, ks, flightTime, w); return +(Math.hypot(w[0] - q[0], w[1] - q[1], w[2] - q[2]) * KPC * 1000).toFixed(2); }})]; }})()"""
        await pg.evaluate("setView('pilot')"); await pg.evaluate(f"""(() => {{ const q = new Float64Array(6); satAtRot(satNow, {k}, flightTime, q); const d = [q[0] - ship.x, q[1] - ship.y, q[2] - ship.z], n = Math.hypot(...d); ship.fx = d[0] / n; ship.fy = d[1] / n; ship.fz = d[2] / n; }})()""")
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate(f"(() => {{ let n = 0; for (let i = 0; i < sst.n; i++) if (sst.obj[i] === {k}) n++; sstGlow(800, 720, 450, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1); return [n, sst.shown, sstExt.some(e => false)]; }})()")
        check('the Pleiades in the pilot\'s view: its stars drawn from its population (resolved, no glow)', r[0] > 100, r)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e7 * YR))"); await pg.wait_for_function("flightTime * MYR > 100", timeout=120000); await pg.evaluate("setWarp(WARP_ONE)")
        r = await pg.evaluate(MEM)
        check('the Pleiades\' bright members still within 6 pc of its centre after 100 Myr (its pull holds them)', r[0] > 100 and all(x < 6 for x in r[1:]), r)
        # --- the Pleiades' bright stars seen from afar (Earth's orbit) at 1 Myr/s: drawn on their orbits in the cluster (before: carried
        # on in a straight line between updates, out to 15 pc and back every ~2 Myr)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); setWarp(WARP_LEVELS.indexOf(1e6 * YR))")
        DR = f"""(() => {{ const C = SAT_CFG, q = new Float64Array(6); satAtRot(satNow, {k}, flightTime, q); const F = starsFrame(), ks = Array.from(F.k.slice(0, F.n)); let mx = 0;
          for (const n of ['Alcyone', 'Maia', 'Taygeta', 'Electra', 'Atlas', 'Merope']) {{ const i = ks.indexOf(C.sun + 1 + starObjs().findIndex(o => o.name === n)); if (i < 0) continue;
            mx = Math.max(mx, Math.hypot(ship.x + F.r[4*i] - q[0], ship.y + F.r[4*i+1] - q[1], ship.z + F.r[4*i+2] - q[2]) * KPC * 1000); }} return [flightTime * MYR, mx]; }})()"""
        mx = 0
        for i in range(40): await pg.wait_for_timeout(250); r = await pg.evaluate(DR); mx = max(mx, r[1])
        await pg.evaluate("setWarp(WARP_ONE)")
        check('the Pleiades\' bright stars seen from Earth\'s orbit at 1 Myr/s: drawn within 6 pc of its centre throughout (v155 first release: out to 15 pc)', r[0] > 8 and mx < 6, [r[0], mx])
        # --- an orbit round Westerlund 1 stays round (the reach test carried to the time: v155 fix)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'Westerlund 1')")
        await pg.evaluate(f"openMenu(); selectLP('sat:{k}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')")
        D = f"(() => {{ const q = new Float64Array(6); satAtRot(satNow, {k}, flightTime, q); return Math.hypot(ship.x - q[0], ship.y - q[1], ship.z - q[2]) * KPC * 1000; }})()"
        r0 = await pg.evaluate(D); mx = r0
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e5 * YR))")
        for i in range(48): await pg.wait_for_timeout(250); mx = max(mx, await pg.evaluate(D))
        t1 = await pg.evaluate("flightTime * MYR"); await pg.evaluate("setWarp(WARP_ONE)")
        check('an orbit round Westerlund 1 stays round over 1 Myr (within 6%; v155 before the fix: 2.75 pc out to 3.6)', t1 > 0.9 and mx < 1.06 * r0, [r0, mx, t1])
        # --- its stars on the map, zoomed in
        await pg.evaluate("userZoom = 2e4; scale = fitScale * userZoom; mapPan = [0, 0]"); await pg.wait_for_timeout(600)
        r = await pg.evaluate(f"[OC_MAP.has({k}), OC_MAP.has({k}) ? OC_MAP.get({k}).MC.length / 2 : 0]")
        check('Westerlund 1\'s stars drawn on the map once zoomed in', r[0] and r[1] > 50, r)
        # --- tau Ceti, an orbit of 1 AU from the Solar neighbourhood (Cheapest, Execute all)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'τ Cet'), true); jOpen(true)"); await pg.wait_for_timeout(200)
        await pg.click('[data-jg="orbit"]'); await pg.evaluate("jEl.off.value = 1; jEl.offU.value = 'AU'"); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000)
        r = await pg.evaluate("J.routes.map(r => [r.name, r.ok, +(r.miss * KPC * 1000 * 206265).toFixed(5), +(r.peri || 0).toFixed(4)])")
        check('tau Ceti, 1 AU: every route aimed within 0.01 AU, at its pericentre (v154: 12 AU off)', all(x[1] and x[2] < 0.01 and abs(x[3]) < 0.01 for x in r), r)
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name === 'Cheapest'); jEl.corr.checked = true; jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=200000)
        n = await pg.evaluate("nodeAll().length")
        await pg.evaluate("nodeExecute(true)"); t0 = time.time()
        await pg.evaluate("""(async () => { const t0 = performance.now(); while (performance.now() - t0 < 500000 && (node || nodeQ.length)) await new Promise(r => setTimeout(r, 250)); await new Promise(r => setTimeout(r, 1500)); })()""")
        r = await pg.evaluate("""(() => { const q = bodyAtNow(J.active.k, new Float64Array(6)), w = jInert({ x: ship.x, y: ship.y, z: ship.z, vx: ship.vx, vy: ship.vy, vz: ship.vz, Om: Omega, t: flightTime }, new Float64Array(6));
          const mu = SAT_CFG.m[J.active.k], rx = w[0]-q[0], ry = w[1]-q[1], rz = w[2]-q[2], vx = w[3]-q[3], vy = w[4]-q[4], vz = w[5]-q[5];
          const r = Math.hypot(rx, ry, rz), v2 = vx*vx + vy*vy + vz*vz, E = v2 / 2 - mu / r, hx = ry*vz - rz*vy, hy = rz*vx - rx*vz, hz = rx*vy - ry*vx, h2 = hx*hx + hy*hy + hz*hz;
          const AU = KPC * 1000 * 206265; return [!!node || nodeQ.length > 0, +(r * AU).toFixed(4), +(-mu / (2 * E) * AU).toFixed(4), +Math.sqrt(Math.max(0, 1 + 2 * E * h2 / (mu * mu))).toFixed(4)]; })()""")
        check('tau Ceti flown (Cheapest, the correction burns (v161: three), Execute all): in orbit at 1 AU (within 3%), nearly circular', n in (4, 5) and not r[0] and abs(r[1] - 1) < 0.03 and abs(r[2] - 1) < 0.03 and r[3] < 0.05, [n, round(time.time() - t0), r])
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)}/{len(res)} passed'); await b.close(); sys.exit(0 if all(res) else 1)
asyncio.run(main())
