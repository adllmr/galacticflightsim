"""v156: the target's projected track at refills (span kept, end steady at 10 and 100 Myr/s); the frame cycle keeping the Sun centred;
streams without a lattice; open clusters' colour in the orbit analysis; start symbols; glare for sampled stars; globulars and dwarfs on
the map when zoomed in."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ONLY = sys.argv[1:]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        want = lambda s: not ONLY or s in ONLY
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        # --- the target's own track at refills: its span kept, its end steady (now + span shown)
        if want('tt'):
          for name, w in [('Melotte 22', 1e7), ('NGC 104', 1e7), ('NGC 104', 1e8)]:
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')")
            await pg.evaluate(f"setTarget(SAT_DATA.findIndex(o => o.name === '{name}'))"); await pg.wait_for_timeout(300)
            await pg.wait_for_function("!pathInFlight && !pathDirty && hasTT()", timeout=90000)
            await pg.evaluate(f"setWarp(WARP_LEVELS.indexOf({w} * YR))")
            r = await pg.evaluate("""(async () => { let refills = 0, id = pathReqId, worst = 0, s0 = null, sMax = 0, sMin = Infinity, gone = 0; const t00 = performance.now();
              while (performance.now() - t00 < 16000) { await new Promise(r => requestAnimationFrame(r)); if (pathReqId !== id) { refills++; id = pathReqId; }
                if (!hasTT()) { gone++; continue; } const P = path.tt, show = P.span / P.mg; if (s0 === null) s0 = show; sMax = Math.max(sMax, show); sMin = Math.min(sMin, show);
                const e = ttEnd(), now = path.t0 + path.elapsed; if (e < 1) continue; const de = P.t[e - 1] - now; worst = Math.max(worst, Math.abs(de - s0)); }
              return [flightTime * MYR, refills, sMax / sMin, worst * MYR, s0 * MYR, gone]; })()""")
            await pg.evaluate("setWarp(WARP_ONE)")
            tol = max(2, 0.01 * r[4]) if w <= 1e7 else max(20, 0.05 * r[4])
            check(f'{name}\'s track at {w/1e6:.0f} Myr/s: span kept through refills, end steady (within {tol:.0f} Myr)', r[1] >= 1 and r[2] < 1.0001 and r[3] < tol and r[5] == 0, r)
        # --- the frame cycle in Earth's orbit: the Sun centred at each of 10 clicks (v155.3: off from the 4th, the bar, on)
        if want('frame'):
          OFF = """(() => { frameUpdate(); const o = new Float64Array(6); bodyAtRotNow(SAT_CFG.sun, o); const ct = Math.cos(theta), st = Math.sin(theta);
            const sx = ct * o[0] - st * o[1], sy = st * o[0] + ct * o[1]; return Math.hypot(sx - (mapPan[0] + FR.D[0]), sy - (mapPan[1] + FR.D[1])) * scale; })()"""
          await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')"); await pg.wait_for_timeout(300)
          offs, names = [], []
          for i in range(10):
            await pg.click('#frameBtn'); await pg.wait_for_timeout(250); offs.append(round(await pg.evaluate(OFF), 2)); names.append(await pg.evaluate("frameName()"))
          check('the frame cycle in Earth\'s orbit: the Sun centred (within 2 px) at each of 10 clicks', max(offs) < 2 and 'bar' in names and 'Sgr A*' in names, list(zip(names, offs)))
        # --- streams: no 10 pc lattice (the offsets within each cell uniform, the same at each start)
        if want('stream'):
          r = await pg.evaluate("""(() => { const j = STREAM_DATA.findIndex(o => /M ?92|NGC 6341/.test(o.label + ' ' + (o.prog || ''))), A = stDecoded()[Math.max(j, 0)], h = new Array(10).fill(0); let n = 0;
            for (let i = 0; i < A.length; i++) if (i % 9 < 3) { const f = A[i] - Math.round(A[i]) + 0.5; h[Math.min(9, Math.floor(f * 10))]++; n++; }
            const a0 = A[0]; stDec = null; const same = stDecoded()[Math.max(j, 0)][0] === a0;
            return [j, n, Math.min(...h) / (n / 10), Math.max(...h) / (n / 10), same]; })()""")
          check('streams: particle positions off the 10 pc lattice (offsets within cells uniform to 15%), seeded (the same each start)', r[1] > 300 and r[2] > 0.85 and r[3] < 1.15 and r[4], r)
        # --- start symbols: the Sun's orbit the Sun's symbol, the neighbourhood a dotted circle
        if want('sym'):
          r = await pg.evaluate("(() => { const d = document.createElement('div'), f = (k) => { d.innerHTML = START_OPTIONS.mw.find(o => o.key === k).name; return d.textContent; }; return [f('earth'), f('sun')]; })()")
          check('start symbols: Low Earth orbit ⊕ (v167.40), Solar neighbourhood ◌', r == ['⊕', '◌'], r)
          r = await pg.evaluate("(() => { const ks = START_OPTIONS.mw.map(o => o.key), ns = START_OPTIONS.mw.map(o => o.name); return ns.filter(n => n === '&#9737;').length; })()")
          check('the Sun\'s symbol not used among the starts (v167.40: the Earth start is low Earth orbit, ⊕)', r == 0, r)
        # --- glare for the sampled stars: inside RSGC1 its red supergiants with halos, the brightest points in view; none from the Sun
        if want('glare'):
          k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'RSGC1')")
          await pg.evaluate(f"openMenu(); selectLP('sat:{k}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')")
          await pg.wait_for_timeout(4000)
          r = await pg.evaluate("""(async () => { const ts = []; let gl = 0; for (let i = 0; i < 40; i++) { const t0 = performance.now(); await new Promise(r => requestAnimationFrame(r)); ts.push(performance.now() - t0); gl = Math.max(gl, sst.glLast || 0); }
              let red = 0, n = 0; for (let i = 0; i < sst.n; i++) if (sst.obj[i] === %d) { n++; if (sst.M[i] < -5 && sst.col[i] >= 12) red++; }
              ts.sort((a, b) => a - b); return [gl, red, n, +ts[20].toFixed(1)]; })()""" % k)
          check('inside RSGC1: its brightest stars drawn with glare halos (red supergiants among the samples)', r[0] >= 3 and r[1] >= 3, r)
          await pg.screenshot(path='shots/v156_rsgc1_glare.png')
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(3000)
          r2 = await pg.evaluate("(async () => { let gl = 0; for (let i = 0; i < 20; i++) { await new Promise(r => requestAnimationFrame(r)); gl = Math.max(gl, sst.glLast || 0); } return gl; })()")
          check('from the Solar neighbourhood: no sampled star with glare (globulars\' stars fainter than -1)', r2 == 0, r2)
        # --- globulars and dwarfs in detail on the map: drawn once zoomed in (cached), not at the galaxy's view; the frame rate kept
        if want('mapd'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')"); await pg.wait_for_timeout(1000)
          FT = """(async () => { const ts = []; for (let i = 0; i < 40; i++) { const t0 = performance.now(); await new Promise(r => requestAnimationFrame(r)); ts.push(performance.now() - t0); } ts.sort((a, b) => a - b); return +ts[20].toFixed(1); })()"""
          await pg.evaluate("SAT_MAP.clear(); userZoom = 1; mapPan = [0, 0]; scale = fitScale"); await pg.wait_for_timeout(500)
          n0 = await pg.evaluate("SAT_MAP.size")
          for name, rpx in [('NGC 5139', 150), ('Fornax', 150), ('LMC', 250)]:
            await pg.evaluate(f"""(() => {{ const k = SAT_DATA.findIndex(o => o.name === '{name}'), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); const S = sstInit(), rh = S.kind[k] === 2 ? 1.68 * S.aS[k] : SAT_DATA[k].kind === 'gc' ? 1.305 * S.aS[k] : S.aS[k];
              scale = {rpx} / rh; userZoom = scale / fitScale; const c = Math.cos(theta), s = Math.sin(theta); mapPan = [c * q[0] - s * q[1], s * q[0] + c * q[1]]; placeView(); }})()""")
            await pg.wait_for_timeout(600)
          n1 = await pg.evaluate("[SAT_MAP.size, ['NGC 5139', 'Fornax', 'LMC'].every(n => (SAT_MAP.get(SAT_DATA.findIndex(o => o.name === n)) || []).length > 100)]")
          check('map detail: none at the galaxy\'s view; ω Cen, Fornax and the LMC drawn with 100+ stars each once zoomed in (cached)', n0 == 0 and n1[1], [n0, n1])
          # the inner Galaxy, the globulars' detail showing (1.5 kpc across), every marker on: frame time with and without
          await pg.evaluate("scale = 1440 / 1.5 / 1 * KPC / KPC; scale = 960 * KPC; userZoom = scale / fitScale; mapPan = [0, 0]; placeView()"); await pg.wait_for_timeout(800)
          t1 = await pg.evaluate(FT); shown = await pg.evaluate("SAT_MAP.size")
          await pg.evaluate("window._smd = satMapDetail; satMapDetail = () => {}"); t0 = await pg.evaluate(FT); await pg.evaluate("satMapDetail = window._smd")
          check('the inner Galaxy zoomed in: the map\'s frame time with the detail within 20% (+3 ms) of without', t1 < 1.2 * t0 + 3, [t1, t0, shown])
        # --- open clusters: the MAP estimate (well-measured unchanged, poorly measured young ones pulled), ages, [Fe/H], Pleione
        if want('oc'):
          r = await pg.evaluate("""(() => { const g = (n) => SAT_DATA.find(o => o.name === n), P = g('Melotte 22'), N = g('NGC 6913'), Pr = g('NGC 2632'), M67 = g('NGC 2682');
            return [P.kin.rv[0] - P.kin.rv[1], P.kin.D[0] - P.kin.D[1], N.kin.rv, Pr.age, M67.age, P.fehsrc, (P.members || []).includes('Pleione'), SAT_DATA.filter(o => o.kind === 'oc' && o.kin).length,
              g('Westerlund 1').kin.pm[1]]; })()""")
          check('open clusters: the Pleiades\' RV and distance unchanged (398 RVs), NGC 6913\'s 3-star RV pulled towards rotation, 67 with measured vs adopted values (v167: the Orion Nebula Cluster added)',
                abs(r[0]) < 0.5 and abs(r[1]) < 1 and abs(r[2][0] - r[2][1]) > 10 and r[7] == 67, r[:3] + [r[7]])
          check('ages: Praesepe 670 Myr and M67 ~4 Gyr from the literature; [Fe/H] from Netopil et al. 2016; Pleione a member of the Pleiades', abs(r[3] - 0.676) < 0.01 and abs(r[4] - 3.98) < 0.05 and 'Netopil' in r[5] and r[6], r[3:7])
          k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 6913')")
          rows = await pg.evaluate(f"factOf({{ kind: 'body', k: {k}, name: 'NGC 6913', type: 'open cluster' }}).secs[0].r.map(x => x[0] + ': ' + x[1])")
          check('the factfile shows measured and adopted values, with a note where adjusted', any('Radial velocity' in x and 'measured' in x and 'adjusted' in x for x in rows), [x for x in rows if 'velocity' in x or 'Distance' in x])
        print(f'{sum(res)}/{len(res)} passed', 'errors:', errs[:3]); await b.close(); sys.exit(0 if all(res) and not errs else 1)
asyncio.run(main())
