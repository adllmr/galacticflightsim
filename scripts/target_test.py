"""Targets and frames beyond the satellites: the Lagrange points (L1, L2, L4, L5) and stream particles. Tapping them,
the frame cycle, a Lagrange point's turning frame, the projected orbit's record of them (the background thread's)
against the main thread's and the streams' own, a node relative to a particle, and the settings' order.
Needs the test server on localhost:8765."""
import asyncio, sys
from playwright.async_api import async_playwright
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info != '' else ''), flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 393, 'height': 852}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        ids = await pg.evaluate("[...document.querySelectorAll('input[type=checkbox]')].map(e => e.id)")
        order = ['orbitCheckbox', 'contourCheckbox', 'lpCheckbox', 'gcMarkCheckbox', 'dwMarkCheckbox', 'stMarkCheckbox', 'elzCheckbox', 'glowCheckbox', 'fieldCheckbox']
        got = [i for i in ids if i in order]
        check('settings: map options first, no starlight-and-dust or long-exposure option', got == order and 'starsCheckbox' not in ids and 'longExpCheckbox' not in ids, got)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(2000)
        await pg.click('#viewBtn'); await pg.wait_for_timeout(800)
        # tap L4 on the map
        xy = await pg.evaluate("(() => { const h = mapHits.find(h => h.k === lpBody('L4')); return h ? [h.x, h.y] : null; })()")
        if xy: await pg.mouse.click(xy[0], xy[1]); await pg.wait_for_timeout(500)
        # (v145: under the full suite's load the projected orbit (~5 s) can take longer than a fixed wait: wait for it to record the target)
        try: await pg.wait_for_function("!pathInFlight && !pathDirty && path.bod && path.bod.has(targetBody)", timeout=30000)
        except Exception: pass
        r = await pg.evaluate("({ name: bodyName(targetBody), bod: !!(path.bod && path.bod.has(targetBody)), d: Math.hypot(LPs.L4.x - ship.x, LPs.L4.y - ship.y, ship.z) * KPC, ro: $('readout').innerText })")
        check('tap L4 on the map: target, its positions recorded', xy is not None and r['name'] == 'L4' and r['bod'] and 'L4' in r['ro'], {k: r[k] for k in ('name', 'bod', 'd')})
        # the recorded positions against the main thread's (the Lagrange point at each path time; its slow drift outwards as the bar slows)
        r = await pg.evaluate("""(() => { const T = path.bod.get(targetBody), C = SAT_CFG, q = new Float64Array(6); let worst = 0;
          for (const f of [0.1, 0.5, 0.9]) { const i = (path.head + Math.floor(f * path.count)) % path.n, t = path.t0 + path.t[i]; bodyAt(satNow, targetBody, t, q);
            worst = Math.max(worst, Math.hypot(T[3*i] - q[0], T[3*i+1] - q[1], T[3*i+2] - q[2]) * KPC); }
          const i = (path.head + path.count - 1) % path.n, t = path.t0 + path.t[i], ang = barAng(C, t), xb = Math.cos(ang) * T[3*i] + Math.sin(ang) * T[3*i+1], yb = -Math.sin(ang) * T[3*i] + Math.cos(ang) * T[3*i+1];
          return { worst, endR: Math.hypot(xb, yb) * KPC, nowR: Math.hypot(LPs.L4.x, LPs.L4.y) * KPC, span: path.t[i] * MYR }; })()""")
        check('L4 along the projected orbit: as the main thread has it, moving out as the bar slows', r['worst'] < 1e-3 and r['endR'] >= r['nowR'] - 1e-6, r)
        # its frame: turning with the bar; a ship put at rest at L4 stays there
        await pg.evaluate("setFrame(targetBody)"); await pg.wait_for_timeout(500)
        await pg.evaluate("ship.x = LPs.L4.x; ship.y = LPs.L4.y; ship.z = 0; ship.vx = ship.vy = ship.vz = 0; shipJumps++; pathDirty = true"); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("({ f: $('frameBtn').textContent, rot: FR.rot, rotating: rotatingFrame, v: Math.hypot(...frameVelocity()) * KMS, R: Math.hypot(frameShipPos().x, frameShipPos().y) * KPC, rel: relPath() })")
        check("L4's frame: turns with the bar, the ship at rest at its centre", r['f'] == 'Frame: L4' and r['rot'] and r['rotating'] and r['v'] < 1e-6 and r['R'] < 1e-6 and r['rel'], r)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e7 * YR))"); await pg.wait_for_timeout(3000); await pg.evaluate("setWarp(WARP_PAUSE)")
        r = await pg.evaluate("({ R: Math.hypot(frameShipPos().x, frameShipPos().y) * KPC, t: flightTime * MYR, stable: LPs.L4.stable })")
        check('at L4 for ~30 Myr: still near it (a stable point drifts slowly as the bar slows)', r['R'] < 0.5, r)
        # a stream particle (GD-1): target, frame, its recorded path against the streams' own thread
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(200); await pg.click('#launchBtn'); await pg.wait_for_timeout(2000)
        await pg.evaluate("setTarget(stBody(ST.rng[STREAM_DATA.findIndex(o => o.name === 'GD-1')][0] + 700))"); await pg.wait_for_timeout(2500)
        await pg.wait_for_function("path.bod && path.bod.has(targetBody) && !pathInFlight", timeout=30000)   # (under load the path takes longer)
        r = await pg.evaluate("({ name: bodyName(targetBody), bod: !!(path.bod && path.bod.has(targetBody)) })")
        check('a GD-1 particle as the target', r['name'] == 'GD-1' and r['bod'], r)
        await pg.evaluate("window.PB = { T: path.bod.get(targetBody).slice(), t0: path.t0, t: path.t.slice(), head: path.head, n: path.n, count: path.count, k: targetBody }")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e7 * YR))"); await pg.wait_for_timeout(3000); await pg.evaluate("setWarp(WARP_PAUSE)"); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""(() => { const i0 = stSlot(PB.k), X = ST.x, tS = ST.t; let best = null;
          for (let k = 0; k < PB.count - 1; k++) { const a = (PB.head + k) % PB.n, b = (PB.head + k + 1) % PB.n, ta = PB.t0 + PB.t[a], tb = PB.t0 + PB.t[b];
            if (ta <= tS && tb >= tS) { const w = (tS - ta) / (tb - ta); best = [0, 1, 2].map(c => PB.T[3*a+c] + w * (PB.T[3*b+c] - PB.T[3*a+c])); break; } }
          if (!best) return { err: 'no time match', tS: tS * MYR };
          return { d_pc: Math.hypot(best[0] - X[6*i0], best[1] - X[6*i0+1], best[2] - X[6*i0+2]) * KPC * 1000, t: tS * MYR }; })()""")
        check("the particle's predicted path (background thread) matches the streams' thread", 'd_pc' in r and r['d_pc'] < 5, r)
        await pg.evaluate("setFrame(targetBody)"); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("({ f: $('frameBtn').textContent, rot: FR.rot, rel: relPath() })")
        check("its frame: not turning, moving with it", r['f'] == 'Frame: GD-1' and not r['rot'] and r['rel'], r)
        # a node relative to it
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(300); await pg.click('[data-tm="1"]'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("({ node: !!node, body: node && node.body === targetBody, rel: nodeEl.rel.textContent })")
        check('a manoeuvre node relative to the particle', r['node'] and r['body'] and 'GD-1' in r['rel'], r)
        await pg.click('#nodeClearBtn'); await pg.wait_for_timeout(200)
        # tapping a stream targets it (the particle nearest the tap); tapping it again clears the target
        await pg.evaluate("setFrame(-1, true); setTarget(targetBody)")
        if await pg.evaluate("viewMode") == 'pilot': await pg.click('#viewBtn')
        await pg.evaluate("nodeOpen(false)")      # (v153: the manoeuvre planner, a row taller (its burns), covered the middle of a phone's map)
        await pg.evaluate("userZoom = 0.12; scale = fitScale * userZoom; mapPan = [0, 0]"); await pg.wait_for_timeout(600)
        # (v153: the stream with the most stars on the screen that a tap there would pick (Orphan-Chenab's, before its release window was shortened))
        FIND = """(() => { const th = barAng(SAT_CFG, flightTime), dt = streamDt(), X = ST.x, kc = scale * Math.cos(theta - th), ks = scale * Math.sin(theta - th); let best = null;
          for (let j = 0; j < STREAM_DATA.length; j++) { const out = [];
            for (let i = ST.rng[j][0]; i < ST.rng[j][1]; i++) { if (!ST.alive[i]) continue; const o = 6 * i, px = X[o] + X[o+3] * dt, py = X[o+1] + X[o+4] * dt, x = cx + kc * px - ks * py, y = cy + ks * px + kc * py;
              if (x > 20 && x < W - 20 && y > 20 && y < H - 20 && document.elementFromPoint(x, y) === canvas && !mapHits.some(h => Math.hypot(h.x - x, h.y - y) - Math.max(0, h.r - 6) < 16) && stTapMap(x, y) >= 0 && ST.sid[stTapMap(x, y)] === j) out.push([x, y]); if (out.length > 40) break; }
            if (out.length > 20 && (!best || out.length > best[2])) best = [out[0], out[20], out.length, STREAM_DATA[j].label]; }
          return best; })()"""
        pts = await pg.evaluate(FIND)
        if pts: await pg.mouse.click(*pts[0]); await pg.wait_for_timeout(400)
        first = await pg.evaluate("bodyName(targetBody)")
        if pts: await pg.mouse.click(*pts[1]); await pg.wait_for_timeout(400)
        check('tap a stream: targeted; tap it again: cleared', pts is not None and first == pts[3] and await pg.evaluate("targetBody < 0"), {'first': first, 'pts': pts})
        check('no page errors', not errs, '; '.join(errs[:3]))
        await b.close()
    print(f'{sum(results)}/{len(results)} passed'); sys.exit(0 if all(results) else 1)
asyncio.run(main())
