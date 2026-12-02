"""v161: the real dust maps handed over to the procedural dust by their reliability (1 -> 2.5 kpc from the Sun's spot, geometric blend);
journeys flown as planned (a burn exact and centred, its vector kept as planned, the frame's angle not the pattern speed times the time, the
ship shown's own pattern speed and time when a burn restarts the trajectory; the arrival burn worked out from the approach as flown, at the
closest approach; a correction on the final approach); the insets round a dwarf scaled by its stars; stream particles smooth in warp.

Run with the names of parts to run only those: dust, inset, burn, stream, return."""
import asyncio, sys, math
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
BOO = "'sat:' + SAT_DATA.findIndex(o => o.name === 'Bootes I')"
async def main():
    want = lambda p: len(sys.argv) < 2 or p in sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1000, 'height': 700}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        if want('dust'):
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
            r = await pg.evaluate("""(() => { dustFrameSet(dustFrameAt(flightTime)); const F = DUSTF, P = (X, Y, Z) => [F.cx - (X * F.sx + Y * F.sy) / DUST_PCU, F.cy - (X * F.sy - Y * F.sx) / DUST_PCU, F.zs + Z / DUST_PCU];
              const w = (X, Y, Z) => { dustCube(...P(X, Y, Z)); return +dustW.toFixed(3); };
              // ring means of the blend against the linear mix of the map's and the model's (the mean kept through the hand-over)
              const ring = (r0, r1) => { let sb = 0, sc = 0, sm = 0, sw = 0, n = 0, seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
                for (let i = 0; i < 6000; i++) { const r = r0 + (r1 - r0) * rnd(), ph = 2 * Math.PI * rnd(), Z = (2 * rnd() - 1) * 100, q = P(r * Math.cos(ph), r * Math.sin(ph), Z);
                  F.on = true; const bl = dustAt(...q, a), c = dustCube(...q), ww = dustW; F.on = false; const m = dustAt(...q, a); F.on = true; sb += bl; sc += c; sm += m; sw += ww; n++; }
                const ww = sw / n; return +(sb / (ww * sc + (1 - ww) * sm)).toFixed(2); };
              return { w: [w(500, 0, 0), w(1750, 0, 0), w(0, 2600, 0), w(0, 0, 375), w(0, 0, 420)], mean: [ring(1000, 1500), ring(1500, 2000), ring(2000, 2500)] }; })()""")
            check('the maps\' weight: 1 within 1 kpc, 0.5 at 1.75 kpc, 0 beyond 2.5 kpc; over |Z| 350-400 pc down to 0', r['w'] == [1, 0.5, 0, 0.5, 0], r)
            check('through the hand-over the mean density is the maps\' and the model\'s mixed (within 10%)', all(0.9 < x < 1.1 for x in r['mean']), r)
            HR = {'Melotte 22': 0.102, 'NGC 2516': 0.205, 'NGC 6494': 1.13, 'NGC 7654': 1.95, 'NGC 6231': 1.535, 'NGC 6913': 2.861, 'NGC 869': 1.577, 'NGC 1960': 0.794, 'NGC 6694': 1.769}
            r = await pg.evaluate("""((names) => { dustFrameSet(dustFrameAt(flightTime)); const st = sunState(), R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx, out = {};
              for (const nm of names) { const o = SAT_DATA.find(q => q.name === nm), g = o.x, d = Math.hypot(...g), v = [(-g[0] * sx + g[1] * tx) / d, (-g[0] * sy + g[1] * ty) / d, g[2] / d];
                let tau = 0; const N = Math.ceil(d * 100), L = d / KPC; for (let i = 0; i < N; i++) { const s0 = L * i / N, s1 = L * (i + 1) / N; tau += dustSeg(st.x + v[0] * s0, st.y + v[1] * s0, st.z + v[2] * s0, st.x + v[0] * s1, st.y + v[1] * s1, st.z + v[2] * s1, a); }
                out[nm] = +(1.086 * tau).toFixed(2); } return out; })""" + "(" + str(list(HR)).replace("'", '"') + ")")
            rms = (sum(math.log((r[n] + 0.1) / (HR[n] + 0.1)) ** 2 for n in HR) / len(HR)) ** 0.5
            check('A_V from the Sun to nine open clusters: rms of log ratio to Hunt & Reffert\'s under 0.25', rms < 0.25, [round(rms, 3), r])
        if want('inset'):
            await pg.evaluate(f"openMenu(); selectLP({BOO}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(1500)
            r = await pg.evaluate("[frameName(), +(insetFit.R * KPC).toFixed(3), SAT_DATA[FR.k].Re, +(SAT_CFG.a[FR.k] * KPC).toFixed(2)]")
            check('in orbit round Bootes I the insets show ~4 R_e (0.64 kpc), not 4 halo scales (3.3 kpc)', 'Bootes' in r[0] and 0.5 < r[1] < 0.8, r)
        if want('burn'):
            # a 160 km/s burn 200 Myr on, in orbit round Bootes I: the ship after it as an impulse at the node's time would leave it
            await pg.evaluate(f"openMenu(); selectLP({BOO}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate("""(() => { const s0 = trajState(); node = { t: s0.t + yrToT(2e8), basis: 'orb', dv: [160, 0, 0], body: -1, id: ++nodeSeq, armed: false }; dirtyPath(); nodeUI(); })()""")
            await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=60000); await pg.evaluate("nodeExecute(true)")
            await pg.wait_for_function("node && node.armed", timeout=300000, polling=20)
            await pg.evaluate("window.__v = node.remI0.slice(); window.__tD = node.t; window.__sb = (() => { const s = trajState(); delete s.obj; return s; })()")
            await pg.wait_for_function("!node", timeout=300000, polling=50); await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(300)
            r = await pg.evaluate("""(() => { const se = trajState(); delete se.obj; const keep = [SATE, PATCH]; SATE = satNow; PATCH = false;
              const sD = jCoast({ ...window.__sb }, window.__tD), sp = jShoot(sD, axesTurn(window.__v, 0, window.__tD), se.t); [SATE, PATCH] = keep;
              const pi = jInert(sp, new Float64Array(6)), ei = jInert(se, new Float64Array(6));
              return [+(Math.hypot(ei[0]-pi[0], ei[1]-pi[1], ei[2]-pi[2]) * 1000 / 30 * 3.086e13).toFixed(0), +(Math.hypot(ei[3]-pi[3], ei[4]-pi[4], ei[5]-pi[5]) * KMS * 1000).toFixed(6)]; })()""")
            check('a 160 km/s burn 200 Myr on round Bootes I: as an impulse at its time, to 2,000 km and 0.01 m/s (v160: 1.9 million km and 2 m/s)', r[0] < 2000 and r[1] < 0.01, r)
            r = await pg.evaluate("[(traj.s.t + (traj.s.tl || 0) + traj.lag - flightTime + clockC) * UNIT_S]")
            check('the trajectory\'s time keeps to the clock 200 Myr on (within 60 s; v160: 1,222 s behind)', abs(r[0]) < 60, r)
        if want('stream'):
            await pg.evaluate("openMenu(); selectLP('st:' + STREAM_DATA.findIndex(o => o.name === 'Pal 5')); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(2000)
            out = {}
            for yr in [1e3, 1e6, 1e7]:
                await pg.evaluate(f"setWarp(WARP_LEVELS.findIndex(w => w >= {yr} * YR))"); await pg.wait_for_timeout(1500)
                out[yr] = await pg.evaluate("""(async () => { const ids = []; for (const nm of ['Pal 5', 'Sagittarius']) { const [i0, i1] = ST.rng[STREAM_DATA.findIndex(o => o.name === nm)]; for (let i = i0, c = 0; i < i1 && c < 40; i += 13) if (ST.alive[i]) { ids.push(i); c++; } }
                  const fr = [], mk = [];
                  for (let f = 0; f < 90; f++) { await new Promise(r => requestAnimationFrame(r)); const th = barAng(SAT_CFG, flightTime), c = Math.cos(th), s = Math.sin(th), dt = streamDt(), q = [0, 0, 0];
                    fr.push([flightTime, ids.map(i => { streamPos(i, th, c, s, dt, q); return [q[0], q[1], q[2]]; })]); const e = isStBody(targetBody) ? stExactAt(targetBody) : null; mk.push(e ? [e[0], e[1], e[2]] : null); }
                  const ratio = (S) => { S.sort((x, y) => x - y); return S.length > 5 ? S[S.length - 1] / Math.max(1e-30, S[S.length >> 1]) : 1; };
                  const rat = ids.map((_, p) => { const S = []; for (let f = 1; f < fr.length; f++) { const A = fr[f - 1][1][p], B = fr[f][1][p], d = fr[f][0] - fr[f - 1][0]; if (d > 0) S.push(Math.hypot(B[0]-A[0], B[1]-A[1], B[2]-A[2]) / d); } return ratio(S); }).sort((x, y) => x - y);
                  const M = []; for (let f = 1; f < mk.length; f++) if (mk[f] && mk[f - 1]) { const d = fr[f][0] - fr[f - 1][0]; if (d > 0) M.push(Math.hypot(mk[f][0]-mk[f-1][0], mk[f][1]-mk[f-1][1], mk[f][2]-mk[f-1][2]) / d); }
                  return [+rat[Math.floor(rat.length * 0.9)].toFixed(2), +ratio(M).toFixed(2)]; })()""")
            check('stream stars from the Pal 5 start: frame-to-frame motion smooth at 1 kyr/s, 1 Myr/s, 10 Myr/s (90th percentile of max/median step <= 2.1; v160 at 1 Myr/s: 34); the targeted star too',
                  all(v[0] <= 2.1 and v[1] <= 2.1 for v in out.values()), out)
            await pg.evaluate("setWarp(WARP_ONE)")
        if want('return'):
            # from orbit round Bootes I back to an orbit of 1 AU round the Sun (Cheapest, Execute all), without and with the corrections
            for corr in [False, True]:
                await pg.evaluate(f"openMenu(); selectLP({BOO}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
                await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun, true); jOpen(true)"); await pg.wait_for_timeout(300)
                await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
                await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=600000)
                await pg.evaluate(f"J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); jEl.corr.checked = {str(corr).lower()}; jAccept()")
                await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
                n = await pg.evaluate("nodeAll().length"); await pg.evaluate("nodeExecute(true)")
                await pg.wait_for_function("!node && !nodeQ.length", timeout=900000, polling=500); await pg.wait_for_timeout(1500)
                r = await pg.evaluate("""(() => { const k = SAT_CFG.sun, q = bodyAtNow(k, new Float64Array(6)), w = jInert({ x: ship.x, y: ship.y, z: ship.z, vx: ship.vx, vy: ship.vy, vz: ship.vz, Om: Omega, t: flightTime }, new Float64Array(6));
                  const mu = SAT_CFG.m[k], rx = w[0]-q[0], ry = w[1]-q[1], rz = w[2]-q[2], vx = w[3]-q[3], vy = w[4]-q[4], vz = w[5]-q[5], r = Math.hypot(rx, ry, rz), v2 = vx*vx + vy*vy + vz*vz, E = v2 / 2 - mu / r;
                  const hx = ry*vz - rz*vy, hy = rz*vx - rx*vz, hz = rx*vy - ry*vx, h2 = hx*hx + hy*hy + hz*hz, AU = KPC * 1000 * 206265; return [+(r * AU).toFixed(3), +(-mu / (2 * E) * AU).toFixed(3), +Math.sqrt(Math.max(0, 1 + 2 * E * h2 / (mu * mu))).toFixed(4)]; })()""")
                lim = 0.01   # (v163: 0.9996 AU without corrections, 1.0000 with; v162: 1.13, 1.03)
                check(f'Bootes I to an orbit of 1 AU round the Sun, {"with the corrections (3 of them)" if corr else "without corrections"}: bound, nearly circular, within {round(lim * 100)}% of 1 AU (v160: >50 AU, unbound)',
                      r[2] < 0.01 and abs(r[1] - 1) < lim and abs(r[0] - 1) < lim, [n, r])
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close(); sys.exit(0 if all(res) else 1)
asyncio.run(main())
