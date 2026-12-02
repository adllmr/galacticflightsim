"""v163: each globular cluster's own profile (Harris 2010), faster background maps near the Sun (exact: the same dust), the 50 pc map
dropped, the arrival burn at the pericentre as flown. Parts: gc, dust, arrive (the uncorrected journey from Bootes I to 1 AU round the
Sun, ~4 min)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
BOO = "'sat:' + SAT_DATA.findIndex(o => o.name === 'Bootes I')"
async def main():
    want = lambda p: len(sys.argv) < 2 or p in sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        if want('gc'):
            r = await pg.evaluate("""(() => { const k = (n) => SAT_DATA.findIndex(o => o.name === n);
              const num = (rc, rt, p) => { const s = Math.pow(1 + (rt / rc) ** 2, -p); let S = 0; const N = 100000; for (let i = 0; i < N; i++) { const R = (i + 0.5) * rt / N, v = Math.pow(1 + R * R / rc / rc, -p) - s; S += 2 * Math.PI * R * v * v * rt / N; } return S; };
              const norm = [[1, 30, 0.5], [0.5, 200, 0.25], [2, 10, 0.9]].map(([a, b, c]) => +(kingNorm(a, b, c) / num(a, b, c)).toFixed(6));
              return { n: Object.keys(GC_KING).length, n6397: gcKing(k('NGC 6397')), m15: gcKing(k('NGC 7078')), oc: gcKing(k('Palomar 5')), none: gcKing(k('Laevens 1')), norm }; })()""")
            check('Harris (2010)\'s profiles for 148 globulars; NGC 6397 core-collapsed (rc = 0.017 r_h, a shallow cusp p = 0.25), M15 King (p = 0.5); one not in it the default', r['n'] == 148 and abs(r['n6397'][0] - 0.0172) < 1e-3 and r['n6397'][2] == 0.25 and r['m15'][2] == 0.5 and r['none'] == [1 / 3, 1.5, 0.5], r)
            check('the profiles\' light (kingNorm) as integrated, for any slope', all(abs(x - 1) < 1e-4 for x in r['norm']), r['norm'])
            # the CPU's glow: the brightest clusters drawn per pixel, with their own slopes, no errors
            await pg.evaluate("setView('pilot'); pilotZoom = 10"); await pg.wait_for_timeout(3000)
            r = await pg.evaluate("(() => { glowAtt = null; return sstCmp.map(c => [SAT_DATA[c.k].name, +c.p.toFixed(3)]).slice(0, 8); })()")
            check('the CPU\'s glow draws its brightest small clusters with their own profiles', len(r) > 0 and any(x[1] != 0.5 for x in r), r)
            await pg.evaluate("pilotZoom = 1")
        if want('dust'):
            r = await pg.evaluate("""(() => { dustFrameSet(dustFrameAt(flightTime)); let sd = 9; const rnd = () => { sd = (Math.imul(sd, 1664525) + 1013904223) | 0; return (sd >>> 0) / 4294967296; };
              let bd = 0, pd = 0;
              for (let i = 0; i < 200000; i++) { const sc = i % 4 ? 300 : 1400, x = (rnd() - 0.5) * 2 * sc, y = (rnd() - 0.5) * 2 * sc, z = (rnd() - 0.5) * 30;
                const b1 = dustBubbles(x, y, z), b0 = dustBubblesCells(x, y, z); bd = Math.max(bd, Math.abs(b1 - b0) / b0);
                const R = Math.hypot(x, y), q = R / DUST_RH, f = DUST_TAU0 * Math.exp(-(R - DUST_R0) / DUST_HR) * (q > 6 ? 1 : 1 - Math.exp(-q * q * q)); pd = Math.max(pd, Math.abs(dustPlane(x, y, a, dustBuf)[0] - f * armAt(x, y, [0, 0, 0], a)[1]) / f); }   // (v166: times the arms' factor)
              const d = dustNearMap(ship.x, ship.y, ship.z, 144, 72, a, 48, 24); let s = 0; for (let i = 6; i < d.tau.length; i += 7) s += d.tau[i];
              return { bd, pd, nearMean: s / (d.tau.length / 7), far: !!DUSTC.far, gld: !!(GLD.ok !== undefined) }; })()""")
            check('the bubbles from the per-square lists as from the lattices\' cells (v166: to 1e-5, the stretch kept in single precision); the disc\'s term from its table within 1e-6', r['bd'] < 1e-5 and r['pd'] < 1e-6, r)
            check('the 50 pc map (unused since v161) not decoded', not r['far'], r)
        if want('arrive'):
            await pg.evaluate(f"openMenu(); selectLP({BOO}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun, true); jOpen(true)"); await pg.wait_for_timeout(300)
            await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
            await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=600000)
            await pg.evaluate("J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); jEl.corr.checked = false; jAccept()")
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
            await pg.evaluate("nodeExecute(true)")
            await pg.wait_for_function("node && node.jArr && node.armed", timeout=900000, polling=200)
            jr = await pg.evaluate("node.jArrR * KPC * 1000 * 206265")
            await pg.wait_for_function("!node && !nodeQ.length", timeout=900000, polling=500); await pg.wait_for_timeout(1500)
            r = await pg.evaluate("""(() => { const k = SAT_CFG.sun, q = bodyAtNow(k, new Float64Array(6)), w = jInert({ x: ship.x, y: ship.y, z: ship.z, vx: ship.vx, vy: ship.vy, vz: ship.vz, Om: Omega, t: flightTime }, new Float64Array(6));
              const mu = SAT_CFG.m[k], rx = w[0]-q[0], ry = w[1]-q[1], rz = w[2]-q[2], vx = w[3]-q[3], vy = w[4]-q[4], vz = w[5]-q[5], r = Math.hypot(rx, ry, rz), v2 = vx*vx + vy*vy + vz*vz, E = v2 / 2 - mu / r;
              const hx = ry*vz - rz*vy, hy = rz*vx - rx*vz, hz = rx*vy - ry*vx, h2 = hx*hx + hy*hy + hz*hz, AU = KPC * 1000 * 206265; return [+(r * AU).toFixed(4), +(-mu / (2 * E) * AU).toFixed(4), +Math.sqrt(Math.max(0, 1 + 2 * E * h2 / (mu * mu))).toFixed(4)]; })()""")
            check('Bootes I to 1 AU round the Sun without corrections: the arrival burn at the pericentre as flown (within 1%; v162: 1.13 AU, the burn ~46 h early), the orbit within 1% of 1 AU, circular', abs(jr - 1) < 0.01 and abs(r[0] - 1) < 0.01 and abs(r[1] - 1) < 0.01 and r[2] < 0.01, [round(jr, 4), r])
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
