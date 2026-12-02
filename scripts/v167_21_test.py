"""v167.21: the Orion Nebula's molecular cloud from a measured dust map (Planck via SkyView: opaque behind the Trapezium, thinner to its
edges, not a uniform wall; from Earth the nebula as before); the Eagle's Pillars and Spire on mounds of the back wall with dark masses
at their feet (from Earth the image as before)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AIM = """((key, pos, at, zoom) => { const nb = nebBuild().find(n => n.d.key === key), F = nebFrame(nb, {}), P = (v) => [0, 1, 2].map(i => F.c[i] + PC * (v[0] * F.E[i] + v[1] * F.N[i] + v[2] * F.W[i]));
  let s; if (pos === 'earth') { const st = earthState(); s = [st.x, st.y, st.z]; } else s = P(pos); const t = P(at), n = Math.hypot(...t.map((x, i) => x - s[i])), f = t.map((x, i) => (x - s[i]) / n);
  const d = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - d * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
  ship.x = s[0]; ship.y = s[1]; ship.z = s[2]; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off');
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; })"""
SUM = """(() => { NEB.key = ''; draw(performance.now()); GLG.gl.finish(); const P = nebOutPixels(); let s = 0, t = 0, nan = 0, tc = 0, w = P.w, h = P.h;
  for (let i = 0; i < P.a.length; i += 4) { const v = P.a[i] + P.a[i + 1] + P.a[i + 2]; if (!isFinite(v)) nan++; else s += v; t += P.a[i + 3]; }
  const c = 4 * ((h >> 1) * w + (w >> 1)); return [s / (w * h), t / (w * h), nan, P.a[c + 3]]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 480, 'height': 300})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; GLD.want = false; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15; NEB.ss = false; NEB.noBake = true")
        r = await pg.evaluate("(() => { const nb = nebBuild().find(n => n.d.key === 'orion'), c = nb.cloud; let mx = 0; for (const v of c.col) mx = Math.max(mx, v); return [c.n, +c.S.toFixed(2), Math.round(mx * 1.086 * NEB_SIG)]; })()")
        check('v167.21: the Orion Nebula\'s cloud from the dust map (64 x 64 over ~16.9 pc; A_V ~110 at OMC-1)', r[0] == 64 and 16 < r[1] < 18 and 80 < r[2] < 150, r)
        # from behind: opaque at the middle, the background through at its edges; from Earth unchanged with the cloud off
        await pg.evaluate(AIM + "('orion', [0, 0, -8], [0, 0, 0], 1)"); await pg.wait_for_timeout(2000)
        a = await pg.evaluate(SUM); await pg.evaluate("NEB_CLOUD.on = false"); b0 = await pg.evaluate(SUM); await pg.evaluate("NEB_CLOUD.on = true")
        check('v167.21: Orion from 8 pc behind: opaque behind the Trapezium, more of the background through overall than the old wall (no NaN)', a[3] < 0.01 and a[1] > b0[1] + 0.05 and a[2] == 0, [a, b0])
        r = await pg.evaluate("(() => { const C = SAT_CFG, so = starObjs(), q = new Float64Array(6), k = C.sun + 1 + so.findIndex(o => o.name === 'θ1 Ori C'); starPosRot(k, flightTime, q); const dx = q[0] - ship.x, dy = q[1] - ship.y, dz = q[2] - ship.z; return +starNebAV(k, dx, dy, dz, Math.hypot(dx, dy, dz)).toFixed(1); })()")
        check('v167.21: θ1 Ori C hidden from behind by the measured cloud (A_V over 10 more than from the Sun)', r > 10, r)
        await pg.evaluate(AIM + "('orion', 'earth', [0, 0, 0], 40)"); await pg.wait_for_timeout(2000)
        a = await pg.evaluate(SUM); await pg.evaluate("NEB_CLOUD.on = false"); b0 = await pg.evaluate(SUM); await pg.evaluate("NEB_CLOUD.on = true")
        check('v167.21: the Orion Nebula from Earth the same with the cloud as with the wall (its light within 2%)', abs(a[0] - b0[0]) < 0.02 * b0[0] and a[2] == 0, [a, b0])
        # the Eagle: the mounds raise the back wall under the Pillars; from Earth its light the same without them
        r = await pg.evaluate("(() => { const d = NEB_DEF.find(x => x.key === 'eagle'); return [+nebBumpZ(d.map.bumps, 2.9, -2.7).toFixed(2), +nebBumpZ(d.map.bumps, 8.2, 0.9).toFixed(2), nebBuild().find(n => n.d.key === 'eagle').ell.filter(e => e.nd).length]; })()")
        check('v167.21: the Eagle\'s back wall raised 4.7 pc under the Pillars, 1.3 under the Spire; two dark masses at their feet', r[0] > 4.6 and r[1] > 1.2 and r[2] == 2, r)
        await pg.evaluate(AIM + "('eagle', 'earth', [0, 0, 0], 15)"); await pg.wait_for_timeout(2000)
        a = await pg.evaluate(SUM)
        await pg.evaluate("(() => { const d = NEB_DEF.find(x => x.key === 'eagle'); window._bm = d.map.bumps; d.map.bumps = null; })()"); b0 = await pg.evaluate(SUM); await pg.evaluate("NEB_DEF.find(x => x.key === 'eagle').map.bumps = window._bm")
        check('v167.21: the Eagle from Earth the same with its mounds (its light within 3%), no NaN', abs(a[0] - b0[0]) < 0.03 * b0[0] and a[2] == 0, [a, b0])
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
