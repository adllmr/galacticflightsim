"""v167.22: the Trapezium's stars stay hidden behind the Orion Nebula's cloud tens of Myr on (the line they are seen by from Earth is
taken along the nebula's W axis, not from the Sun where it is then)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
BEHIND = """(() => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), p = [0, 1, 2].map(i => F.c[i] - 8 * PC * F.W[i]);
  ship.x = p[0]; ship.y = p[1]; ship.z = p[2]; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off'); const f = F.W.slice(), u = F.N.slice(), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); })()"""
AV = """(() => { starNebC.clear(); const C = SAT_CFG, so = starObjs(), q = new Float64Array(6); return [+(flightTime * MYR).toFixed(1), ...['θ1 Ori A', 'θ1 Ori C', 'θ1 Ori D'].map(n => { const k = C.sun + 1 + so.findIndex(o => o.name === n); starPosRot(k, flightTime, q);
  const dx = q[0] - ship.x, dy = q[1] - ship.y, dz = q[2] - ship.z; return +starNebAV(k, dx, dy, dz, Math.hypot(dx, dy, dz)).toFixed(1); })]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 480, 'height': 300})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:' + (sys.argv[1] if len(sys.argv) > 1 else '8765') + '/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); GLD.qFix = 4; GLD.want = false; NEB.qFix = 4; NEB.ipAt = 1e15")
        await pg.evaluate("openMenu(); selectLP('neb:orion'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
        await pg.evaluate("setView('map'); setWarp(WARP_LEVELS.indexOf(1e7 * YR))")
        await pg.wait_for_function("flightTime * MYR > 75", timeout=300000, polling=500)
        await pg.evaluate("setWarp(WARP_ONE); paused = true; setView('pilot')"); await pg.evaluate(BEHIND); await pg.wait_for_timeout(5000)
        r = await pg.evaluate(AV)
        check('v167.22: 75+ Myr on, from 8 pc behind the Orion Nebula, θ1 Ori A, C, D hidden (A_V over 5 more than as seen from Earth)', r[0] > 75 and all(v > 5 for v in r[1:]), r)
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
