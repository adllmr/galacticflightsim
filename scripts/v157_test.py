"""v157: Sgr A* as a target (factfile buttons, Find, the map, the pilot's view; an orbit round it planned from the Solar
neighbourhood); the real dust near the Sun (Vergely et al. 2022) and its sharp map; the telescope zoom; cluster markers only
when their stars show. Run with the names of parts to run only those: sgra, dust, scope, marks."""
import asyncio, sys, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ONLY = sys.argv[1:]
FT = """(async () => { const ts = []; for (let i = 0; i < 40; i++) { const t0 = performance.now(); await new Promise(r => requestAnimationFrame(r)); ts.push(performance.now() - t0); } ts.sort((a, b) => a - b); return +ts[20].toFixed(1); })()"""
# point the nose at Galactic (l, b) as seen from the Sun's axes (u: north)
LOOK = """((l, b) => { const st = sunState(); const R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx;
  const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)], F = [-g[0] * sx + g[1] * tx, -g[0] * sy + g[1] * ty, g[2]];
  let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const n = Math.hypot(...U); U = U.map(u => u / n);
  const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
  if (typeof setSas === 'function') setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        want = lambda s: not ONLY or s in ONLY
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        # --- Sgr A* as a target
        if want('sgra'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')")
          await pg.evaluate("openFind(); findSelect({ kind: 'sgra', name: 'Sgr A*' })"); await pg.wait_for_timeout(300)
          r = await pg.evaluate("[...findFact.querySelectorAll('[data-fact]')].map(b => b.dataset.fact)")
          check('Sgr A*\'s factfile: Target, Frame, Centre map and Plan a journey here', all(x in r for x in ['target', 'frame', 'centre', 'journey']), r)
          await pg.click('#findFact [data-fact=target]'); await pg.wait_for_timeout(300)
          r = await pg.evaluate("[targetBody === sgraBody(), bodyName(targetBody), FR.k, findFact.querySelector('[data-fact=target]').textContent]")
          check('Target: Sgr A* targeted (the frame unchanged), the button says so', r[0] and r[1] == 'Sgr A*' and r[3].startswith('Targeted'), r)
          await pg.evaluate("closeFind()"); await pg.wait_for_timeout(300)
          r = await pg.evaluate("(() => { const q = new Float64Array(6); bodyAtRotNow(targetBody, q); return [Math.hypot(q[0], q[1], q[2]), Math.hypot(q[0] - ship.x, q[1] - ship.y, q[2] - ship.z) * KPC]; })()")
          check('its position: the centre; the distance ~8.2 kpc', r[0] < 1e-9 and abs(r[1] - 8.2) < 0.1, r)
          # the map: a tap on its marker targets it (cleared first), the pilot's view: a tap on the centre marker
          await pg.evaluate("setTarget(targetBody)"); await pg.wait_for_timeout(200)
          await pg.evaluate("userZoom = 1; mapPan = [0, 0]; scale = fitScale; placeView()"); await pg.wait_for_timeout(500)
          h = await pg.evaluate("(() => { const h = mapHits.find(m => m.k === sgraBody()); return h ? [h.x, h.y] : null; })()")
          if h: await pg.mouse.click(h[0], h[1]); await pg.wait_for_timeout(300)
          r = await pg.evaluate("targetBody === sgraBody()")
          check('the map: a click on its marker targets it', h is not None and r, [h, r])
          await pg.evaluate("setTarget(targetBody); setView('pilot')"); await pg.evaluate(LOOK + "(0, 0)"); await pg.wait_for_timeout(600)
          h = await pg.evaluate("(() => { const h = pilotHits.find(m => m.k === sgraBody()); return h ? [h.x, h.y] : null; })()")
          if h: await pg.mouse.click(h[0], h[1]); await pg.wait_for_timeout(300)
          r = await pg.evaluate("targetBody === sgraBody()")
          check('the pilot\'s view: a click on the centre marker targets Sgr A*', h is not None and r, [h, r])
          # the journey planner: an orbit round it, from the Solar neighbourhood
          await pg.evaluate("setView('map'); jOpen(true); jEl.corr.checked = true"); await pg.wait_for_timeout(200)
          await pg.click('[data-jg="orbit"]'); await pg.wait_for_timeout(200)
          r = await pg.evaluate("[jEl.off.value, jEl.offU.value, jEl.max.value, jEl.maxU.value, [...jEl.panel.querySelectorAll('[data-jg]')].map(b => b.disabled)]")
          check('the planner: an orbit round Sgr A* allowed, at 0.1 pc by default', r[0] == '0.1' and r[1] == 'pc' and not any(r[4]), r)
          await pg.click('#jPlan')
          await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=240000)
          r = await pg.evaluate("J.routes.map(r => [r.name, r.ok, Math.round(r.dv1k || 0), Math.round(r.dv2k || 0), +(tToYr(r.tA - flightTime) / 1e6).toFixed(1)])")
          ok = [x for x in r if x[1]]
          # sensible: departure burns of a few hundred km/s (to fall in from 8 kpc), arrival burns of a few hundred km/s (the fall's speed at 0.1 pc
          # less the circular 0.1 pc speed, ~420 km/s), flights of tens of Myr
          ch = [x for x in ok if x[0].startswith('Cheapest')]
          # (the fastest is a fast plunge, thousands of km/s; a route through the inner Galaxy may fail to converge, and is then disabled)
          check('routes worked out (2 of 3 at least); the cheapest: departure and arrival burns of a few hundred km/s, a flight of 20-300 Myr', len(ok) >= 2 and ch and 50 < ch[0][2] < 800 and 100 < ch[0][3] < 1500 and 20 < ch[0][4] < 300, r)
          await pg.evaluate("J.sel = J.routes.findIndex(r => r.ok); jAccept()")
          await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 2", timeout=120000); await pg.wait_for_timeout(500)
          r = await pg.evaluate("""(() => { const n = path.nodes, A = n[n.length - 1], i = A.i; return [nodeAll().length, Math.hypot(path.x[i], path.y[i], path.z[i]) * KPC * 1000]; })()""")
          check('accepted: its burns made in the projected orbit, which reaches 0.1 pc from Sgr A* at the arrival burn (within 20%)', r[0] >= 2 and abs(r[1] - 0.1) < 0.02, r)
          # frame: the galaxy's non-rotating frame centred on it
          await pg.evaluate("jOpen(false); nodeClearAll && nodeClearAll(); setFrame(sgraBody())"); await pg.wait_for_timeout(300)
          r = await pg.evaluate("[FR.k, rotatingFrame, frameName()]")
          check('Frame on it: the galaxy\'s non-rotating frame (Sgr A*)', r[0] < 0 and r[1] is False and 'Sgr A' in r[2], r)
        # --- the real dust
        if want('dust'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(9000)
          # (v161: the procedural dust from 1 kpc on, so the sharp map takes ~2x as long near the Sun as in v160, as elsewhere in the disc)
          try: await pg.wait_for_function("dustHiNow() && dustHiNow().w == 864", timeout=30000)
          except Exception: pass
          r = await pg.evaluate("[dustReady, DUSTC.near.q.length, !DUSTC.far, DUSTF.on, !!dustHiNow(), dustHiNow() && dustHiNow().w]")
          check('the dust map decoded (301 x 301 x 41; v163: the unused 50 pc map dropped), in use; the sharp map made (864 wide)', r[0] and r[1] == 301 * 301 * 41 and r[2] and r[3] and r[4] and r[5] == 864, r)
          # extinction from the Sun to the open clusters against Hunt & Reffert's A_V (and the literature's for RSGC1)
          HR = {'Melotte 22': 0.102, 'NGC 2516': 0.205, 'NGC 6494': 1.13, 'NGC 7654': 1.95, 'NGC 6231': 1.535, 'NGC 6913': 2.861, 'NGC 869': 1.577, 'NGC 1960': 0.794, 'NGC 6694': 1.769, 'RSGC1': 23.0}
          r = await pg.evaluate("""((names) => { dustFrameSet(dustFrameAt(flightTime)); const st = sunState(), R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx, out = {};
            for (const nm of names) { const o = SAT_DATA.find(q => q.name === nm), g = o.x, d = Math.hypot(...g), v = [(-g[0] * sx + g[1] * tx) / d, (-g[0] * sy + g[1] * ty) / d, g[2] / d];
              let tau = 0; const N = Math.ceil(d * 100), L = d / KPC; for (let i = 0; i < N; i++) { const s0 = L * i / N, s1 = L * (i + 1) / N; tau += dustSeg(st.x + v[0] * s0, st.y + v[1] * s0, st.z + v[2] * s0, st.x + v[0] * s1, st.y + v[1] * s1, st.z + v[2] * s1, a); }
              out[nm] = +(1.086 * tau).toFixed(2); } return out; })""" + "(" + json.dumps(list(HR)) + ")")
          import math
          lr = [math.log((r[n] + 0.1) / (HR[n] + 0.1)) for n in HR]; rms = (sum(x * x for x in lr) / len(lr)) ** 0.5
          check('A_V to ten open clusters within a factor ~1.6 (rms in log) of the catalogues\'; RSGC1 over 15', rms < 0.5 and r['RSGC1'] > 15, [round(rms, 2), r])
          # the Aquila Rift: towards l = 30, darker just above the plane (b = +4) than below (b = -4), in the sharp map's transmission
          r = await pg.evaluate("""(() => { const H = dustHiNow(), st = sunState(), R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx;
            const T = (l, b) => { const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)]; return +(1.086 * dustTauTo(-g[0] * sx + g[1] * tx, -g[0] * sy + g[1] * ty, g[2], 1000 * PC, null)).toFixed(2); };
            return [T(30, 4), T(30, -4), T(35, 3), T(35, -3)]; })()""")
          check('the Aquila Rift: more dust within 1 kpc just north of the plane at l = 30-35 than south', r[0] > r[1] and r[2] > r[3], r)
          await pg.evaluate(LOOK + "(30, 0)"); await pg.wait_for_timeout(1500); await pg.screenshot(path='shots/v157_aquila_rift.png')
          ft = await pg.evaluate(FT)
          check('frame time towards the plane (headless, under 70 ms)', ft < 70, ft)
        # --- the telescope
        if want('scope'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(4000)
          AIM = """((name) => { const k = SAT_DATA.findIndex(o => o.name === name), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q);
            const F = [q[0] - ship.x, q[1] - ship.y, q[2] - ship.z], n = Math.hypot(...F); for (let i = 0; i < 3; i++) F[i] /= n; let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const nn = Math.hypot(...U); U = U.map(u => u / nn);
            const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]]; setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; return k; })"""
          # the range: wheel to 1,000x, the HUD's limit
          await pg.evaluate("pilotZoom = 1"); await pg.mouse.move(700, 450)
          for i in range(60): await pg.mouse.wheel(0, -200)
          await pg.wait_for_timeout(300)
          r = await pg.evaluate("[pilotZoom, scopeLimit(pilotZoom), scopeLimit(10), scopeLimit(100)]")
          check('zoom to 1,000x; the limit 6.5 + 5 log10(zoom): 11.5 at 10x, 16.5 at 100x, 20 (the cap) at 1,000x', abs(r[0] - 1000) < 1e-6 and r[1] == 20 and abs(r[2] - 11.5) < 1e-9 and abs(r[3] - 16.5) < 1e-9, r)
          # M67 (NGC 2682, 840 pc): at 100x its red giants (V ~ 9.5-11.5) and its turnoff (V ~ 12.5-13.3) among its stars
          k = await pg.evaluate(AIM + "('NGC 2682')"); await pg.evaluate("pilotZoom = 100"); await pg.wait_for_timeout(3000)
          r = await pg.evaluate("""((k) => { let gi = 0, to = 0, n = 0, red = 0; for (const [key, c] of SCOPE.cells) { if (!key.startsWith('o' + k + ':')) continue;
              const dm = 5 * Math.log10(c.D / PC / 10) + c.A; for (let q = 0; q < c.n; q++) { const m = c.M[q] + dm; n++; if (m < 11.5) { gi++; if (c.col[q] >= 9) red++; } if (m > 12.5 && m < 13.3) to++; } }
              return [n, gi, red, to, SCOPE.shown]; })(%d)""" % k)
          check('M67 at 100x: hundreds of its stars, its giants (V < 11.5, red) and its turnoff (V 12.5-13.3)', r[0] > 200 and r[1] >= 5 and r[2] >= 3 and r[3] >= 20, r)
          await pg.screenshot(path='shots/v157_m67_100x.png')
          # a globular resolved over its glow: M4 (NGC 6121, 1.9 kpc) at 1,000x, its glow mostly in stars drawn
          k = await pg.evaluate(AIM + "('NGC 6121')"); await pg.evaluate("pilotZoom = 1000"); await pg.wait_for_timeout(3500)
          r = await pg.evaluate("[SCOPE.objF.get(%d), SCOPE.shown, [...SCOPE.cells.keys()].filter(q => q.startsWith('o%d:')).reduce((s, q) => s + SCOPE.cells.get(q).n, 0)]" % (k, k))
          check('M4 at 1,000x: resolved (thousands of its stars), 90%+ of its light in stars drawn (its glow the rest)', r[0] > 0.9 and r[2] > 1000 and r[1] > 1000, r)
          await pg.screenshot(path='shots/v157_m4_1000x.png')
          # the same stars each time: zoom out and back in
          before = await pg.evaluate("[SCOPE.cand.n, Array.from(SCOPE.cand.m.slice(0, 20)).map(v => +v.toFixed(3)).sort()]")
          await pg.evaluate("pilotZoom = 3"); await pg.wait_for_timeout(800); await pg.evaluate("pilotZoom = 1000"); await pg.wait_for_timeout(1500)
          after = await pg.evaluate("[SCOPE.cand.n, Array.from(SCOPE.cand.m.slice(0, 20)).map(v => +v.toFixed(3)).sort()]")
          check('steady fields: the same stars after zooming out and in again', before == after, [before[0], after[0]])
          # frame rate at 1,000x towards the bulge (Baade's window), and the cap
          await pg.evaluate(LOOK + "(1, -3.9)"); await pg.evaluate("pilotZoom = 1000"); await pg.wait_for_timeout(4000)
          ft = await pg.evaluate(FT); r = await pg.evaluate("[SCOPE.cand.n, SCOPE.shown, +SCOPE.glowF.toFixed(3)]")
          await pg.evaluate("pilotZoom = 1"); await pg.wait_for_timeout(1500); ft1 = await pg.evaluate(FT)
          check('1,000x towards the bulge: stars drawn (at most the cap), the frame time within 1.6x of 1x', 500 < r[1] <= 15000 and ft < 1.6 * ft1 + 4, [r, ft, ft1])
        # --- open clusters marked in the pilot's view only when their stars show
        if want('marks'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot'); setTarget(-1 === targetBody ? -1 : targetBody)"); await pg.wait_for_timeout(4000)
          CNT = "(() => pilotHits.filter(h => !h.hid && h.k >= 0 && h.k < SAT_CFG.nSat && SAT_DATA[h.k].kind === 'oc').length)()"
          await pg.evaluate(LOOK + "(30, 0)"); await pg.evaluate("pilotZoom = 1"); await pg.wait_for_timeout(1500)
          n1 = await pg.evaluate(CNT);
          await pg.evaluate("pilotZoom = 30"); await pg.wait_for_timeout(1500); n30 = await pg.evaluate(CNT)
          tot = await pg.evaluate("(() => { let n = 0; const q = new Float64Array(6); for (let k = 0; k < SAT_CFG.nSat; k++) if (SAT_DATA[k].kind === 'oc') { satAtRot(satNow, k, flightTime, q); const dx = q[0] - ship.x, dy = q[1] - ship.y, dz = q[2] - ship.z, fw = (dx * ship.fx + dy * ship.fy + dz * ship.fz) / Math.hypot(dx, dy, dz); if (fw > Math.cos(Math.PI / 4)) n++; } return n; })()")
          check('towards l = 30 deg: open clusters ringed at 1x only where their stars show (fewer than those in view)', n1 < tot, [n1, tot])
          k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'RSGC1')")
          r = await pg.evaluate("(() => { const k = %d, q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); const dx = q[0] - ship.x, dy = q[1] - ship.y, dz = q[2] - ship.z, d = Math.hypot(dx, dy, dz); pilotZoom = 1000; const a = ocSeen(k, dx, dy, dz, d); pilotZoom = 1; return [a, ocSeen(k, dx, dy, dz, d)]; })()" % k)
          check('RSGC1 (A_V ~ 22): not marked even at 1,000x (invisible in visible light)', r == [False, False], r)
          await pg.evaluate("setTarget(%d)" % k); await pg.evaluate(LOOK + "(25.3, -0.2)"); await pg.wait_for_timeout(800)
          r = await pg.evaluate("pilotHits.some(h => h.k === %d)" % k)
          check('...but marked as the target', r, r)
          await pg.evaluate("setTarget(%d)" % k)
        # --- (v157.1) a globular's glow round from afar; the sharp dust smooth while warping; the frame timings' summary
        if want('v1571'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')")
          k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 104')")
          await pg.evaluate("""((k) => { const q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); const F = [q[0] - ship.x, q[1] - ship.y, q[2] - ship.z], n = Math.hypot(...F); for (let i = 0; i < 3; i++) F[i] /= n;
            let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const nn = Math.hypot(...U); U = U.map(u => u / nn); const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
            setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; })(%d)""" % k)
          await pg.wait_for_timeout(5000)
          # 47 Tuc's glow, alone, in a cleared glow buffer: the light 2 glow pixels out along the axes and along the diagonals (a square: far more on the diagonals)
          r = await pg.evaluate("""(() => { glowReset(); const f = pilotFocal(); sstGlow(f, W / 2, H / 2, ship.fx, ship.fy, ship.fz, ship.rx, ship.ry, ship.rz, ship.ux, ship.uy, ship.uz, GLOW_W * (PILOT_FOV / Math.min(PILOT_FOV / pilotZoom, 2.6)) ** 2);
            const w = glow.w, b = glow.buf; let best = 0, bi = 0; for (let i = 0; i < b.length; i += 3) if (b[i] > best) { best = b[i]; bi = i / 3; }
            const cx = bi % w, cy = Math.floor(bi / w), at = (dx, dy) => b[3 * ((cy + dy) * w + cx + dx)];
            const ax = (at(2, 0) + at(-2, 0) + at(0, 2) + at(0, -2)) / 4, dg = (at(1, 1) + at(-1, -1) + at(1, -1) + at(-1, 1)) / 4, ax1 = (at(1, 0) + at(-1, 0) + at(0, 1) + at(0, -1)) / 4;
            glowAtt = null; return [glow.w, +(ax / best).toFixed(3), +(dg / best).toFixed(3), +(ax1 / best).toFixed(3), sstCmp.some(c => SAT_DATA[c.k].name === 'NGC 104')]; })()""")
          # a round Gaussian: the value at radius sqrt2 (the diagonal) lies between those at 1 and 2 on the axes, and above zero at 2
          # (v162: 47 Tuc is now drawn per screen pixel as a round King profile, sstCmp: the glow image's brightest is then another object)
          check('47 Tucanae from the Sun: its glow round (per screen pixel, v162; or a Gaussian), not a 2x2 square', r[4] or (r[0] == 256 and r[1] > 0.05 and r[3] > r[2] > r[1]), r)
          # the sharp dust at 1 Myr/s: its optical depth on a grid in view changes a little every frame, never in jumps
          await pg.evaluate(LOOK + "(30, 0)"); await pg.wait_for_timeout(6000)
          await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(3000)
          r = await pg.evaluate("""(async () => { const dirs = []; for (let i = 0; i < 20; i++) for (let j = 0; j < 20; j++) { const sx = (i / 19 - 0.5) * 0.6, sy = (j / 19 - 0.5) * 0.4;
              dirs.push([ship.fx + ship.rx * sx + ship.ux * sy, ship.fy + ship.ry * sx + ship.uy * sy, ship.fz + ship.rz * sx + ship.uz * sy]); }
            let prev = null; const ds = []; const t0 = performance.now();
            while (performance.now() - t0 < 8000) { await new Promise(r => requestAnimationFrame(r)); const cur = dirs.map(d => dustTauTo(d[0], d[1], d[2], 500 * PC, skyGlow.maps[0]));
              if (prev) { let s = 0, m = 0; for (let i = 0; i < cur.length; i++) { s += Math.abs(cur[i] - prev[i]); m += cur[i]; } ds.push(s / m); } prev = cur; }
            ds.sort((a, b) => a - b); return [ds.length, ds.filter(x => x > 1e-4).length, +(1000 * ds[ds.length >> 1]).toFixed(2), +(1000 * ds[ds.length - 1]).toFixed(1)]; })()""")
          check('warping at 1 Myr/s: the sharp dust changes a little most frames (v157: in jumps of up to 156 per mille), at most 30 per mille a frame', r[1] > 0.5 * r[0] and r[3] < 30, r)
          await pg.evaluate("setWarp(WARP_ONE)")
          await pg.evaluate("$('perfCheckbox').click()"); await pg.wait_for_timeout(1500)
          r = await pg.evaluate("[PERF.on, !!PERF.el && PERF.el.textContent.includes('turning') && PERF.el.textContent.includes('glow redraw')]")
          await pg.evaluate("$('perfCheckbox').click()")
          check('Display settings: Frame timings shows the turning / still summary', r == [True, True], r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
