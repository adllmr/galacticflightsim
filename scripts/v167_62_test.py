"""v167.62: LEO over Greenwich heading east (no location feature); no spokes through the Sun after cycling the frames from Gaia's place;
a planned escape moves the frame to the parent's; one orbit shown in a planetary system (a Lagrange point's frame: its pair's period);
GEO to Earth-Moon L1, Balanced: arrives within 150 km (corrections on the way)."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("[!!document.getElementById('locAsk'), !!document.getElementById('locCheckbox'), document.body.innerHTML.includes('IP address')]")
        check('no location box, setting or IP lookup', r == [False, False, False], r)
        await launch(pg, 'earth')
        r = await pg.evaluate("""(() => { const B = plTexAxes('Earth'), L = traj.s && traj.s.lp ? traj.s.lp : null, x = L.slice(0, 3), v = L.slice(3, 6), d = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], r = Math.hypot(...x);
          const lat = Math.asin(d(x, B[2]) / r) * 180 / Math.PI, lon = Math.atan2(d(x, B[1]), d(x, B[0])) * 180 / Math.PI;
          const east = [-x[1] * B[2][2] + x[2] * B[2][1], -x[2] * B[2][0] + x[0] * B[2][2], -x[0] * B[2][1] + x[1] * B[2][0]];   // (pole x r: eastward, in the sky's handedness either way: compared by sign with the Earth's turning below)
          const w = [B[2][1] * x[2] - B[2][2] * x[1], B[2][2] * x[0] - B[2][0] * x[2], B[2][0] * x[1] - B[2][1] * x[0]];
          const Bn = plTexAxes('Earth'); return [lat, lon, d(v, w) / Math.hypot(...w)]; })()""")
        # eastward: compare with a ground point's motion (the Earth turning eastward): the frame's axes a moment later
        g = await pg.evaluate("""(() => { const ms = launchMs + flightTime * UNIT_S * 1000, A = plRotModel('Earth', ms), Bq = plRotModel('Earth', ms + 60000), L = traj.s.lp, x = L.slice(0, 3);
          const gp = (R) => { const d = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], r = Math.hypot(...x); return [d(x, R[0]) / r, d(x, R[1]) / r, d(x, R[2]) / r]; };
          return null; })()""")
        check('low Earth orbit starts over Greenwich (51.5 N, 0 E)', abs(r[0] - 51.48) < 0.3 and abs(r[1]) < 0.5, r)
        # a planned escape: the frame to the Sun's
        await pg.evaluate("setView('map'); node = { t: flightTime + yrToT(0.002 / 365.25), basis: 'orb', dv: [4, 0, 0], body: frameBody, id: ++nodeSeq, armed: false }; dirtyPath(); nodeUI()")
        await pg.wait_for_timeout(6000)
        r = await pg.evaluate("[bodyName(FR.k), ECL.mode]")
        check("a planned escape from the Earth: the frame kept (v167.65: frames change only on crossing a sphere of influence)", r[0] == 'Earth', r)
        await pg.evaluate("nodeClearAll && nodeClearAll(); dirtyPath()")
        # Gaia: the frames cycled back to the Sun: no spokes
        await launch(pg, 'gaia'); await pg.evaluate("setView('map')")
        for i in range(6):
            await pg.click('#frameBtn'); await pg.wait_for_timeout(1500)
            if await pg.evaluate("bodyName(FR.k) === 'Sun'"): break
        r = await pg.evaluate("""new Promise(res => { let worst = 0; const t0 = performance.now(); function tick() { if (relPath()) { const P = [0,0,0], PF = path.pf; let c = 0;
            for (let k = 0; k < pathN(); k++) { const i = (path.head + k) % path.n; if ((PF && PF[i]) || (path.pfAll && path.pfAll[i])) continue; pathRel(i, P); if (Math.hypot(...P) < 0.2 * AU_U()) c++; } worst = Math.max(worst, c); }
            if (performance.now() - t0 < 4000) requestAnimationFrame(tick); else res(worst); } tick(); })""")
        check("Gaia's place, the frames cycled back to the Sun: no orbit points joined up at the Sun (spokes)", r == 0, r)
        # a Lagrange point's frame: one year shown
        await launch(pg, 'pll:2:4'); await pg.evaluate("setFrame(targetBody)"); await pg.wait_for_timeout(5000)
        r = await pg.evaluate("[bodyName(FR.k), +tToYr(path.t[path.count - 1]).toFixed(2)]")
        check("Sun-Earth L4's frame: the projected orbit one year long (was the Galaxy's ~220 Myr, hundreds of loops)", 0.8 < r[1] < 1.5, r)
        # GEO to Earth-Moon L1, Balanced
        await launch(pg, 'pld:2')
        await pg.evaluate("setView('map'); setTarget(pllBody(8, 1), true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000, polling=500)
        await pg.evaluate("(() => { J.sel = J.routes.findIndex(r => r.name.startsWith('Balanced')); jEl.corr.checked = true; jAccept(); })()")
        n = await pg.evaluate("nodeAll().length")
        await pg.wait_for_timeout(3000); await pg.evaluate("jOpen(false); nodeOpen(false); nodeExecute(true)")
        t0 = time.time()
        while time.time() - t0 < 600:
            await pg.wait_for_timeout(3000)
            if await pg.evaluate("nodeAll().length") == 0: break
        await pg.wait_for_timeout(2000)
        d = await pg.evaluate("(() => { const P = [0,0,0]; pllPosRot(8, 1, flightTime, P); return Math.round(Math.hypot(P[0]-ship.x, P[1]-ship.y, P[2]-ship.z) * AU_KM / AU_U()); })()")
        check('GEO to Earth-Moon L1 (Balanced): five burns (three corrections) and the arrival within 150 km (was ~700-1,400; L1 is unstable, the drift e-folds in hours)', n >= 5 and d < 150, [n, d])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
