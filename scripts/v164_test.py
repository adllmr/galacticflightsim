"""v164: the planned orbit green on the side view and the minimap; the journey planner's routes (a star's pass worked out in its own
Kepler law, more cells worked out in full, a clicked route named by its merits, the departure's phase round a star, the cheapest route
refined); the sheet's five levels without a seam. Parts: green, plan, phase, boo (from orbit round Bootes I to 1 AU round the Sun:
its total no higher than v163's, ~2.5 min), sheet."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
VEGA = "SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Vega')"
BOO = "'sat:' + SAT_DATA.findIndex(o => o.name === 'Bootes I')"
DONE = "!J.busy && J.routes.length && J.routes.every(r => r.fine)"
GREEN = """([x0, y0, x1, y1]) => { const g = ctx, d = dpr;
  const im = g.getImageData(Math.round(x0 * d), Math.round(y0 * d), Math.round((x1 - x0) * d), Math.round((y1 - y0) * d)).data; let n = 0;
  for (let i = 0; i < im.length; i += 4) if (Math.abs(im[i] - 166) < 40 && im[i + 1] > 200 && im[i + 2] < 140) n++; return n; }"""
async def plan(pg, lp, tgt, goal='orbit'):
    await pg.evaluate(f"openMenu(); selectLP({lp}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
    await pg.evaluate(f"setView('map'); setTarget({tgt}, true); jOpen(true)"); await pg.wait_for_timeout(300)
    await pg.click(f'[data-jg="{goal}"]'); await pg.click('#jPlan')
    await pg.wait_for_function(DONE, timeout=600000, polling=250)
ROUTES = "J.routes.map(r => ({ name: r.name, d: r.d, i: r.i, ok: !!r.ok, tot: r.ok ? +jTot(r).toFixed(2) : null, tD: tToYr(r.tD - J.grid.t0), tA: tToYr(r.tA - J.grid.t0), refined: !!r.refined, passQ: r.passQ }))"
async def main():
    want = lambda p: len(sys.argv) < 2 or p in sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        if want('plan') or want('green'):
            await plan(pg, "'sun'", VEGA)
            R = await pg.evaluate(ROUTES); names = [r['name'] for r in R]
            if want('plan'):
                ch = [r for r in R if r['name'].startswith('Cheapest')]
                check('the Solar neighbourhood to an orbit round Vega: Cheapest the grid\'s cheapest cell worked out in full (60.8 km/s; v163: 76.4, the cell failed and the next was taken)', ch and ch[0]['ok'] and ch[0]['tot'] < 62, R)
                check('the routes named once each, every one worked out (no extra candidate left over)', len(set(names)) == len(names) and all(r['ok'] for r in R) and 'Alternative' not in names, names)
                # a clicked cell (the cheapest's neighbour, ~75.8 km/s): "Chosen", the others' names kept
                await pg.evaluate("jPickCell(0, 8)"); await pg.wait_for_function(DONE, timeout=120000, polling=250)
                R2 = await pg.evaluate(ROUTES)
                c2 = [r for r in R2 if r['d'] == 0 and r['i'] == 8]
                check('a clicked route that beats neither is "Chosen"; Cheapest kept', c2 and c2[0]['name'] == 'Chosen' and any(r['name'].startswith('Cheapest') and r['i'] == 9 for r in R2), R2)
                # a clicked route that beats Cheapest takes its name, the old one renamed by its own merits (made cheaper by hand: the naming alone)
                r3 = await pg.evaluate("""(() => { const c = J.routes.find(r => r.user), ch = J.routes.find(r => r.name.startsWith('Cheapest')); c.dv1k = 1; c.dv2k = 1; jRename();
                  return { chosen: c.name, old: ch.name, names: J.routes.map(r => r.name) }; })()""")
                check('a clicked route cheaper than Cheapest takes the name; the old Cheapest renamed (Balanced or Alternative), names unique', r3['chosen'].startswith('Cheapest') and r3['old'] in ('Balanced', 'Alternative', 'Fastest') and len(set(r3['names'])) == len(r3['names']), r3)
            if want('green'):
                await pg.evaluate("J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); jAccept()")
                await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1 && path.old", timeout=300000)
                await pg.evaluate("jOpen(false); nodeOpen(false)"); await pg.wait_for_timeout(1500)
                side = await pg.evaluate("[sideBox.x, sideBox.y, sideBox.x + sideBox.w, sideBox.y + sideBox.h]")
                ns = await pg.evaluate(GREEN, side)
                await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(2500)
                nm = await pg.evaluate(GREEN, await pg.evaluate("[mini.x, mini.y, mini.x + mini.size, mini.y + mini.size]"))
                check('the planned orbit green on the side view and on the minimap (with the target\'s orbit, which it follows after the arrival, under it)', ns > 50 and nm > 50, [ns, nm])
                await pg.evaluate("setView('map')")
        if want('phase'):
            r = await pg.evaluate("""(() => { const mu = 1, x0 = [1, 0, 0], v0 = [0, 1.1, 0.1], a = 1 / (2 - (1.21 + 0.01)), P = 2 * Math.PI * Math.sqrt(a * a * a);
              const S = jKepProp(x0, v0, mu, P), back = Math.hypot(S[0][0] - 1, S[0][1], S[0][2]) + Math.hypot(S[1][0], S[1][1] - 1.1, S[1][2] - 0.1);
              let eErr = 0, aErr = 0; const V = [0.3, -0.5, 0.2];
              for (const x of [[1, 0, 0], [0.3, -2, 0.5], [-1, 1, -1]]) for (const v of jVinfVel(x, V, mu)) { const r = Math.hypot(...x), v2 = v[0] ** 2 + v[1] ** 2 + v[2] ** 2; eErr = Math.max(eErr, Math.abs(v2 - (0.38 + 2 * mu / r)) / v2);
                // (coast it far out: the velocity there along V)
                let X = x.slice(), W = v.slice(); const dt = 1e-3; for (let i = 0; i < 400000; i++) { const rr = Math.hypot(...X), g = -mu / (rr * rr * rr); for (let c = 0; c < 3; c++) { W[c] += g * X[c] * dt; } for (let c = 0; c < 3; c++) X[c] += W[c] * dt; }
                const wn = Math.hypot(...W), Vn = Math.hypot(...V); aErr = Math.max(aErr, Math.acos(Math.min(1, (W[0] * V[0] + W[1] * V[1] + W[2] * V[2]) / (wn * Vn))) * 180 / Math.PI); }
              return { back, eErr, aErr }; })()""")
            check('jKepProp: one period comes back; jVinfVel: the hyperbola\'s energy, and coasted out its velocity along V (within 1.5 degrees, the coast\'s own error)', r['back'] < 1e-9 and r['eErr'] < 1e-9 and r['aErr'] < 1.5, r)
            await plan(pg, "'sunorb'", VEGA)
            R = await pg.evaluate(ROUTES); ch = [x for x in R if x['name'].startswith('Cheapest')]
            ph = await pg.evaluate("(() => { const G = J.grid; let n = 0, m = 0, mx = 0; G.cells.forEach((row, d) => row.forEach(c => { if (c && c.ok) { n++; const dt = tToYr(c.tD - G.tDs[d]); if (dt > 1e-6) m++; mx = Math.max(mx, dt); } })); return { n, moved: m, maxYr: mx }; })()")
            check('from 1 AU round the Sun the cells\' departures moved within one orbit (1 yr) to the cheapest phase where that saves 2% (the cheap cells), Cheapest among them; the fastest left at once', ph['moved'] >= 5 and ph['maxYr'] <= 1.0001 and ch and ch[0]['tD'] > 0.01 and R[0]['tD'] < 0.01, [ph, [(x['name'], x['tD']) for x in R]])
            check('1 AU round the Sun to an orbit round Vega: Cheapest under 70 km/s (v163: 279.9; its cells\' full working-out failed)', ch and ch[0]['ok'] and ch[0]['tot'] < 70, R)
        if want('boo'):
            await plan(pg, BOO, "SAT_CFG.sun")
            R = await pg.evaluate(ROUTES); ch = [x for x in R if x['name'].startswith('Cheapest')]
            check('Bootes I to 1 AU round the Sun: Cheapest no higher than v163\'s 515.4 km/s (refined: its departure moved within the rows\' gap)', ch and ch[0]['ok'] and ch[0]['tot'] <= 515.5, R)
        if want('sheet'):
            await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
            await pg.set_viewport_size({'width': 800, 'height': 500})
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
            await pg.evaluate("setView('pilot'); GLD.qFix = 4; paused = true")
            await pg.evaluate("""(() => { const st = sunState(); ship.x = st.x; ship.y = st.y; ship.z = 5 / KPC; ship.vx = ship.vy = ship.vz = 0; shipJumps++;
              setSas('off'); Object.assign(ship, { fx: 0, fy: 0, fz: -1, ux: 1, uy: 0, uz: 0, rx: 0, ry: -1, rz: 0, wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; })()""")
            await pg.wait_for_function("SHEET.lv.every((L, k) => L.img && (k === SHEET_NL - 1 ? Math.hypot(L.cx, L.cy) < 1 : Math.max(Math.abs(L.cx - ship.x), Math.abs(L.cy - ship.y)) < 1)) && !skyGlow.stale && !SHEET.inFlight", timeout=110000, polling=500)
            r = await pg.evaluate("""(() => { const N = SHEET_N, out = [];
              for (let k = 1; k < SHEET_NL; k++) { const L = SHEET.lv[k], F = SHEET.lv[k - 1]; let dS = 0, dT = 0, n = 0;
                // (v166.7: round the finer level's centre: the coarsest is now on the galaxy's centre)
                const ci = Math.round((F.cx - L.cx + L.half) / (2 * L.half / N)), cj = Math.round((F.cy - L.cy + L.half) / (2 * L.half / N));
                for (let j = cj - 20; j < cj + 20; j++) for (let i = ci - 20; i < ci + 20; i++) { const o = 4 * (j * N + i), X = L.cx - L.half + (i + 0.5) * 2 * L.half / N, Y = L.cy - L.half + (j + 0.5) * 2 * L.half / N;
                  // the finer level's mean over this texel (2 x 2 of its texels), as drawn
                  const fi = Math.round((X - F.cx + F.half) / (2 * F.half / N) - 1), fj = Math.round((Y - F.cy + F.half) / (2 * F.half / N) - 1); let S = 0, T = 0;
                  for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const q = 4 * ((fj + b) * N + fi + a); S += F.at[q] * F.sMax / 4; T += Math.exp(-F.at[q + 1]) / 4; }
                  dS = Math.max(dS, Math.abs(L.at[o] * L.sMax - S) / S); dT = Math.max(dT, Math.abs(Math.exp(-L.at[o + 1]) - T)); n++; }
                out.push([k, +dS.toFixed(4), +dT.toFixed(4), n]); }
              return { lv: SHEET.lv.map(L => L.half), out }; })()""")
            check('five levels (1.6 to 25.6 kpc), each coarser one made from the finer where it covers it (its stars and the dust\'s transmission within a few % of the finer one\'s mean there; v166.7: the coarsest, on the galaxy\'s centre, its texels not aligned with the finer\'s: the dust within 15%)', len(r['lv']) == 5 and all(x[1] < 0.05 and x[2] < (0.15 if x[0] == 4 else 0.05) for x in r['out']), r)
            # along a line from the nadir outwards, the light from the sheet changes smoothly at the levels' edges (no step much larger than the texture's own)
            r = await pg.evaluate("""(() => { const f = pilotFocal(), gM = lumBelow(Infinity) / skyGlow.mass, fg = sheetFg(), wH = sheetWt(), v = [];
              for (let y = 0; y < 250; y += 1) { const sx = 0, sy = y; const s = sheetSample(ship.fx * f + ship.rx * sx - ship.ux * sy, ship.fy * f + ship.ry * sx - ship.uy * sy, ship.fz * f + ship.rz * sx - ship.uz * sy, wH, gM, fg, 1 / f); v.push(Math.log(s[0])); }
              const d = v.slice(1).map((x, i) => Math.abs(x - v[i])).sort((a, b) => a - b); return { med: d[d.length >> 1], max: d[d.length - 1], n: v.length }; })()""")
            check('from 5 kpc above the Sun, looking down: no step in the sheet\'s light along a line from the nadir out (the largest step under 0.35 in ln)', r['max'] < 0.35, r)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
