"""Starts: the nose and SAS at launch (the centre from the Sun and the Lagrange points, Sgr A* where it appears from the
orbit round it, a cluster's centre, the way a stream goes; the SAS killing rotation whatever it was before), the streams
as starting points, and the stream markers lensed by Sgr A*. Needs the test server on localhost:8765."""
import asyncio, sys
from playwright.async_api import async_playwright
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info != '' else ''), flush=True)
ANG = """((tx, ty, tz, lensed) => { const S = ship; relUpdate(); let d = [tx - S.x, ty - S.y, tz - S.z];
  if (REL.on || lensed) { relApparent(d[0], d[1], d[2], lensed ? bhLens(pilotFocal()) : null, relTmp2); d = [relTmp2[0], relTmp2[1], relTmp2[2]]; }
  const n = Math.hypot(...d); return 57.2958 * Math.acos(Math.min(1, (S.fx * d[0] + S.fy * d[1] + S.fz * d[2]) / n)); })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        async def go(key):
            await pg.evaluate("openMenu()"); await pg.wait_for_timeout(200)
            await pg.evaluate(f"selectLP('{key}')"); await pg.wait_for_timeout(200)
            await pg.evaluate("setSas('pro')")
            await pg.click('#launchBtn'); await pg.wait_for_timeout(250)
        for key in ['sun', 'L1', 'L4', 'L5']:
            await go(key); r = await pg.evaluate(f"({{ sas: sasMode, ang: ({ANG})(0, 0, 0, false) }})")
            check(f'{key}: nose at the centre, SAS killing rotation', r['sas'] == 'kill' and r['ang'] < 0.05, r)
        await go('sgra'); r = await pg.evaluate(f"({{ sas: sasMode, ang: ({ANG})(0, 0, 0, false), b: REL.b }})")
        check('Sgr A*: nose where it appears (through the aberration at 0.13 c); v148: SAS holding the centre', r['sas'] == 'centre' and r['ang'] < 0.05, r)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 5139')")
        await go(f'sat:{k}'); r = await pg.evaluate(f"(() => {{ const o = satAtRot(satNow, {k}, flightTime, satOut); return {{ sas: sasMode, ang: ({ANG})(o[0], o[1], o[2], true) }}; }})()")
        check('a cluster: nose at its centre; v148: SAS holding it', r['sas'] == 'centre' and r['ang'] < 0.05, r)
        # the SAS locked on a cluster's centre at 1 Myr/s (before v109 the nose wandered 10-40 degrees round it: the cluster's
        # position for the snap was where it had been at the last frame)
        k2 = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 104')")
        await go(f'sat:{k2}'); await pg.evaluate("setSas('centre')"); await pg.wait_for_timeout(800)
        await pg.evaluate("""window._L = []; const t0 = tick; tick = function() { const pre = [sasLock, warpIdx]; t0(); const tg = sasTarget(); if (tg) { const v = Math.hypot(tg.dx, tg.dy, tg.dz), c = (ship.fx*tg.dx + ship.fy*tg.dy + ship.fz*tg.dz) / v;
      _L.push([sasLock ? 1 : 0, +(Math.acos(Math.min(1, c)) * 57.3).toFixed(3), +(Math.hypot(tg.ff[0], tg.ff[1]) * 60).toFixed(3), warpIdx, sasMode, pre[0]?1:0]); } }""")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6 * YR))")
        worst = 0; locked = True
        for _ in range(6):
            await pg.wait_for_timeout(600)
            r = await pg.evaluate("(() => { const S = ship, P = frameShipPos(); relUpdate(); relApparent(-P.x, -P.y, -P.z, bhLens(pilotFocal()), relTmp2); return { a: 57.2958 * Math.acos(Math.min(1, S.fx * relTmp2[0] + S.fy * relTmp2[1] + S.fz * relTmp2[2])), lock: sasLock }; })()")
            worst = max(worst, r['a']); locked = locked and r['lock']
        L = await pg.evaluate("_L"); print('LOG', len(L), [x for x in L if x[1] > 0.3][:10], L[:8])
        check('SAS locked on a cluster centre at 1 Myr/s (NGC 104)', locked and worst < 0.5, {'worst_deg': round(worst, 3)})
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))")
        n = await pg.evaluate("STREAM_DATA.length")
        ok = True; info = []
        for j in range(n):
            await go(f'st:{j}')
            r = await pg.evaluate("(() => { const v = [ship.vx - Omega * ship.y, ship.vy + Omega * ship.x, ship.vz], nv = Math.hypot(...v), i = stSlot(targetBody), X = ST.x;"
              + " return { sas: sasMode, ang: 57.3 * Math.acos(Math.min(1, (ship.fx * v[0] + ship.fy * v[1] + ship.fz * v[2]) / nv)), frame: $('frameBtn').textContent, tgt: bodyName(targetBody),"
              + " d: Math.hypot(X[6*i] - ship.x, X[6*i+1] - ship.y, X[6*i+2] - ship.z) * KPC * 1000, dv: Math.hypot(X[6*i+3] - v[0], X[6*i+4] - v[1], X[6*i+5] - v[2]) * KMS }; })()")
            good = r['sas'] == 'kill' and r['ang'] < 0.05 and r['frame'] == 'Frame: Sgr A*' and r['d'] < 1 and r['dv'] < 0.5
            ok = ok and good; info.append((r['tgt'], round(r['d'], 2), round(r['dv'], 2)))
        check('each stream: a start at its particle, moving with it, nose along it, Sgr A* frame, the particle the target', ok, info)
        # the stream markers through Sgr A*'s lensing: from the orbit round it, a particle seen near the hole
        await go('sgra'); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""(() => { const V = stPilotView; if (!V.ok) return { err: 'no view' };
          const S = ship, th = barAng(SAT_CFG, flightTime), c = Math.cos(th), s = Math.sin(th), dt = streamDt(), lens = bhLens(pilotFocal()), F = [S.fx, S.fy, S.fz];
          let best = -1, bc = -2;
          for (let i = 0; i < ST.alive.length; i++) { if (!ST.alive[i]) continue; const o = 6 * i, xi = ST.x[o] + ST.x[o+3] * dt, yi = ST.x[o+1] + ST.x[o+4] * dt;
            const d = [c * xi + s * yi - S.x, -s * xi + c * yi - S.y, ST.x[o+2] + ST.x[o+5] * dt - S.z], n = Math.hypot(...d), cc = (d[0] * lens.bx + d[1] * lens.by + d[2] * lens.bz) / n;
            if (cc > bc) { bc = cc; best = i; } }
          const o = 6 * best, xi = ST.x[o] + ST.x[o+3] * dt, yi = ST.x[o+1] + ST.x[o+4] * dt, d = [c * xi + s * yi - S.x, -s * xi + c * yi - S.y, ST.x[o+2] + ST.x[o+5] * dt - S.z];
          const a = [0, 0, 0], u = [0, 0, 0]; relApparent(d[0], d[1], d[2], lens, a); relAberr(...d.map(v => v / Math.hypot(...d)), u);
          return { offDeg: 57.3 * Math.acos(bc), lensShiftDeg: 57.3 * Math.acos(Math.min(1, a[0] * u[0] + a[1] * u[1] + a[2] * u[2])), usesLens: drawStreamsPilot.toString().includes('relApparent(dx, dy, dz, lens') }; })()""")
        check('stream markers lensed by Sgr A* (as the stars)', r.get('usesLens') and r.get('lensShiftDeg', 0) > 0.01, r)
        check('no page errors', not errs, '; '.join(errs[:3]))
        await b.close()
    print(f'{sum(results)}/{len(results)} passed'); sys.exit(0 if all(results) else 1)
asyncio.run(main())
