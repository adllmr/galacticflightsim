"""v167.20: the nebula starts with the SAS on Centre; far nebulae's impostors at full resolution once still (M42 from Earth at 2.5x
was a few blocks); the Trapezium's stars dimmed by the cloud seen from behind (not from the Sun's side); the Eagle as a shell (its
detail on the cavity's back wall, the smooth part shared with the gas in front, the cloud's dust round it); nebulae marked in the
pilot's view by a pink square, named below it."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; NEB.ipAt = 1e15")
        # 1. the SAS on Centre
        out = []
        for key in ['orion', 'eagle', 'horsehead']:
            await pg.evaluate(f"openMenu(); selectLP('neb:{key}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            out.append(await pg.evaluate("[startLP, sasMode, targetBody === nebStartNb(startLP).kb]"))
        check('v167.20: each nebula start with the SAS on Centre, the nebula the target', all(x[1] == 'centre' and x[2] for x in out), out)
        # 2. M42 from Earth at 2.5x, Auto's coarsest: the target and the impostor at full resolution once still
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("""setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15;
          (() => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), st = earthState(), D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f = [0, 1, 2].map(i => (F.c[i] - [st.x, st.y, st.z][i]) / D);
            const nd = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - nd * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
            ship.x = st.x; ship.y = st.y; ship.z = st.z; ship.vx = ship.vy = ship.vz = 0; setSas('off'); Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = 2.5; })()""")
        await pg.wait_for_timeout(3000); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(8000)
        r = await pg.evaluate("(() => { const nb = nebBuild().find(n => n.d.key === 'orion'), J = nb.imp && nb.imp.front; return [NEB.w, NEB.h, GLG.cols || null, J && J.S, J && J.whole]; })()")
        check('v167.20: M42 from Earth at 2.5x (Auto at 1/4): the target and its whole impostor at full resolution', r[0] >= 500 and r[3] and r[3] >= 40 and r[4], r)
        # 3. the Trapezium from behind the cloud and from the Sun's side
        await pg.evaluate("openMenu(); selectLP('neb:orion'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        AV = """((side) => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), p = [0, 1, 2].map(i => F.c[i] + side * 8 * PC * F.W[i]);
          ship.x = p[0]; ship.y = p[1]; ship.z = p[2]; shipJumps++; setSas('off'); const f = F.W.map(x => -side * x), u = F.N.slice(), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
          Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); })"""
        out = {}
        for side in [1, -1]:
            await pg.evaluate("setView('pilot'); paused = true; NEB.qFix = 4; GLD.qFix = 4"); await pg.evaluate(AV + f"({side})"); await pg.wait_for_timeout(6000)
            out[side] = await pg.evaluate("""(() => { const C = SAT_CFG, so = starObjs(), q = new Float64Array(6); return ['θ1 Ori A', 'θ1 Ori C', 'θ1 Ori D'].map(n => { const k = C.sun + 1 + so.findIndex(o => o.name === n); starPosRot(k, flightTime, q);
              const dx = q[0] - ship.x, dy = q[1] - ship.y, dz = q[2] - ship.z; return +starNebAV(k, dx, dy, dz, Math.hypot(dx, dy, dz)).toFixed(2); }); })()""")
        check('v167.20: the Trapezium\'s stars hidden from behind the cloud (A_V over 5 more), as from Earth seen from the Sun\'s side (within 1)', all(v > 5 for v in out[-1]) and all(abs(v) < 1 for v in out[1]), out)
        # 4. the Eagle as a shell
        r = await pg.evaluate("(() => { const nb = nebBuild().find(n => n.d.key === 'eagle'); return [!!nb.map.lo, +nb.map.loShare.toFixed(3), !nb.d.map.vol, !!nb.d.map.shell]; })()")
        check('v167.20: the Eagle a shell (no volume; its map split into the smooth part and the detail)', r[0] and 0.2 < r[1] < 0.8 and r[2] and r[3], r)
        # 5. the pilot's view: the nebula marked by a pink square (a hit), named
        await pg.evaluate("openMenu(); selectLP('neb:eagle'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[pilotHits.some(h => h.k === nebStartNb(startLP).kb), pilotHits.some(h => h.k === SAT_DATA.findIndex(o => o.name === 'NGC 6611'))]")
        check('v167.20: the pilot\'s view: the Eagle Nebula and NGC 6611 each a hit', r[0] and r[1], r)
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
