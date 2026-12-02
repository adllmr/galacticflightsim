"""v162: burns ended on thrust (no impulse); bright globular clusters their real size at 1x; the disc seen from out of the plane as a thin sheet.

Run with the names of parts to run only those: burn, gc, sheet (and return: the journey from Bootes I, only when named, as v161_test
runs it)."""
import asyncio, sys, math
from playwright.async_api import async_playwright
MEAS = """((name, z) => { const k = SAT_DATA.findIndex(o => o.name === name), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); %s(q[0], q[1], q[2]);
  pilotZoom = z; const S = ship, f = pilotFocal(), fov = Math.min(PILOT_FOV / pilotZoom, 2.6), sb = GLOW_W * (PILOT_FOV / fov) ** 2;
  const D = Math.hypot(q[0]-ship.x, q[1]-ship.y, q[2]-ship.z), amin = 3437.75 / f;
  let A, B, cw, ch;
  if (GLG.ok && GLG.want) {
    const gl = GLG.gl, img = () => { cw = GLG.cv.width; ch = GLG.cv.height; const px = new Uint8Array(cw * ch * 4); gl.readPixels(0, 0, cw, ch, gl.RGBA, gl.UNSIGNED_BYTE, px); const o = new Uint8Array(cw*ch); for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { const s = 4*((ch-1-y)*cw+x); o[y*cw+x] = Math.max(px[s], px[s+1], px[s+2]); } return o; };
    glowReset(); glow.buf.fill(0); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); glgAddUpload(); glgRender(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb);
    A = img(); const keep = SAT_DATA[k].LV; GLG.addOn = false; GLG.cmpN = 0; glgRender(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); B = img(); GLG.cmpN = undefined;
  } else return 'nogl';
  const sc = W / cw;   // screen px per image px
  const v = (x, y) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= cw || y >= ch) return 0; const o = y * cw + x; return Math.max(0, A[o] - B[o]); };
  const cx = cw / 2, cy = ch / 2; let best = 0; for (let y = cy - 3; y <= cy + 3; y++) for (let x = cx - 3; x <= cx + 3; x++) best = Math.max(best, v(x, y));
  const rad = (thr) => { let s = 0; for (let t = 0; t < 8; t++) { const th = t * Math.PI / 4; let r = 0; while (r < 400 && v(cx + r * Math.cos(th), cy + r * Math.sin(th)) >= thr) r += 0.5; s += r; } return s / 8 * sc * amin; };
  return { D_kpc: +(D * 1).toFixed(2), best, hwhm_arcmin: +rad(0.5 * best).toFixed(1), vis_arcmin: +rad(3).toFixed(1), vis8: +rad(8).toFixed(1), screenpx_per_arcmin: +(1 / amin).toFixed(2), aS_arcmin: +(SAT_DATA[k].a / D * 3437.75).toFixed(2), bg: B[cy*cw+cx] }; })"""
AIM = open(__file__.replace("v162_test.py", "v160_test.py")).read().split('AIM = """')[1].split('"""')[0]
MEAS = MEAS % AIM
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
        if want('burn'):
            # a 160 km/s burn 200 Myr on, in orbit round Bootes I: the ship after it as an impulse at the node's time would leave it
            await pg.evaluate(f"openMenu(); selectLP({BOO}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate("""(() => { const s0 = trajState(); node = { t: s0.t + yrToT(2e8), basis: 'orb', dv: [160, 0, 0], body: -1, id: ++nodeSeq, armed: false }; dirtyPath(); nodeUI(); })()""")
            await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=60000); await pg.evaluate("nodeExecute(true)")
            await pg.wait_for_function("node && node.armed", timeout=300000, polling=20)
            await pg.evaluate("window.__v = node.remI0.slice(); window.__tD = node.t; window.__sb = (() => { const s = trajState(); delete s.obj; return s; })()")
            await pg.wait_for_function("!node", timeout=300000, polling=50); toast = await pg.evaluate("(document.getElementById('nodeToast') || {}).textContent || ''"); left = await pg.evaluate("nodeLastLeft * 1e6"); await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(300)
            r = await pg.evaluate("""(() => { const se = trajState(); delete se.obj; const keep = [SATE, PATCH]; SATE = satNow; PATCH = false;
              const sD = jCoast({ ...window.__sb }, window.__tD), sp = jShoot(sD, axesTurn(window.__v, 0, window.__tD), se.t); [SATE, PATCH] = keep;
              const pi = jInert(sp, new Float64Array(6)), ei = jInert(se, new Float64Array(6));
              return [+(Math.hypot(ei[0]-pi[0], ei[1]-pi[1], ei[2]-pi[2]) * 1000 / 30 * 3.086e13).toFixed(0), +(Math.hypot(ei[3]-pi[3], ei[4]-pi[4], ei[5]-pi[5]) * KMS * 1000).toFixed(6)]; })()""")
            check('a 160 km/s burn 200 Myr on round Bootes I: as an impulse at its time, to 2,000 km and 0.01 m/s ended on thrust (v161: the last ~0.06 m/s an impulse)', r[0] < 2000 and r[1] < 0.01, r)
            check('the burn ended on thrust: under 0.01 mm/s left across it, no impulse in the toast', left < 0.01 and 'impulse' not in toast, [round(left, 5), toast])
            r = await pg.evaluate("[(traj.s.t + (traj.s.tl || 0) + traj.lag - flightTime + clockC) * UNIT_S]")
            check('the trajectory\'s time keeps to the clock 200 Myr on (within 60 s; v160: 1,222 s behind)', abs(r[0]) < 60, r)
        if 'return' in sys.argv[1:]:   # (only when named: v161_test runs the same journey)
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
                lim = 0.01   # (v163: the arrival burn at the pericentre as flown: 0.9996 AU without corrections, 1.0000 with; v162: 1.13, 1.03)
                check(f'Bootes I to an orbit of 1 AU round the Sun, {"with the corrections (3 of them)" if corr else "without corrections"}: bound, nearly circular, within {round(lim * 100)}% of 1 AU (v162: 13% and 3%; v160: >50 AU, unbound)',
                      r[2] < 0.01 and abs(r[1] - 1) < lim and abs(r[0] - 1) < lim, [n, r])
        if want('gc'):
            # the bright globular clusters from the Sun at 1x, 10x and 36x (the WebGL glow): their light alone (with it less without it), its
            # radius at half its peak and where it is 8 levels over the sky round it, against the catalogues' visual diameters (arcmin)
            await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
            await pg.evaluate("setView('pilot'); GLD.want = false"); await pg.wait_for_timeout(4000)
            VIS = {'NGC 5139': 36.3, 'NGC 104': 30.9, 'NGC 6656': 32.0, 'NGC 6121': 36.0, 'NGC 6397': 31.0, 'NGC 7078': 18.0}
            out = {}
            for nm in VIS:
                for z in [1, 10, 36]:
                    r = await pg.evaluate(MEAS + "(%r, %d)" % (nm, z)); out[(nm, z)] = r
            print({f'{k[0]} {k[1]}x': (out[k]['hwhm_arcmin'], round(2 * out[k]['vis8'] / VIS[k[0]], 2), out[k]['best']) for k in out})
            check('omega Centauri at 1x from the Sun: under 20 arcmin to half its peak (v161: 53) and under 1.4 deg across to the black point (v161: 3 deg)', out[('NGC 5139', 1)]['hwhm_arcmin'] < 20 and out[('NGC 5139', 1)]['vis_arcmin'] < 42, out[('NGC 5139', 1)])
            # (v163: each its own profile from Harris 2010: 47 Tuc's extended halo (p = 0.42) is 1.9x SEDS's 30.9 arcmin at 1x, 1.2x the 50
            # arcmin others quote: up to 2x for it)
            check('six bright globulars at 1x: visible diameter under 1.7x the catalogues\' (47 Tuc: 2x; v161: omega Cen ~5x)', all(2 * out[(n, 1)]['vis8'] < (2.0 if n == 'NGC 104' else 1.7) * VIS[n] for n in VIS), [round(2 * out[(n, 1)]['vis8'] / VIS[n], 2) for n in VIS])
            check('the same at 10x and 36x: within 40% of the catalogues\' visual diameters (the brightest larger, those on the bright Milky Way smaller)', all(abs(2 * out[(n, z)]['vis8'] / VIS[n] - 1) < 0.4 for n in VIS for z in [10, 36]), [round(2 * out[(n, z)]['vis8'] / VIS[n], 2) for n in VIS for z in [10, 36]])
            await pg.evaluate("pilotZoom = 1; GLD.want = true")
        if want('sheet'):
            # the disc seen from out of the plane (the WebGL glow): from 2, 5 and 20 kpc above the centre and the Sun, looking straight down,
            # with the sheet and with the sky maps alone (GLG.shOff): no spokes round the nadir, the brightness kept; in the plane unchanged
            await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
            await pg.set_viewport_size({'width': 800, 'height': 500})
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
            await pg.evaluate("setView('pilot'); GLD.qFix = 4; paused = true")
            IMG = "(() => { const g = glowImage(), o = new Array(g.w * g.h); for (let i = 0; i < g.w * g.h; i++) o[i] = Math.max(g.data[4*i], g.data[4*i+1], g.data[4*i+2]) * g.data[4*i+3] / 255; return [g.w, g.h, o]; })()"
            def spokes(w, h, o):
                # the azimuthal pattern round the centre at two radii, less its smooth part (to m = 3): spokes line up between them
                import math
                def ring(r):
                    pr = [o[int(h / 2 + r * math.sin(2 * math.pi * k / 360)) * w + int(w / 2 + r * math.cos(2 * math.pi * k / 360))] for k in range(360)]
                    sm = [0.0] * 360
                    for m in range(4):
                        c = sum(p * math.cos(m * 2 * math.pi * k / 360) for k, p in enumerate(pr)) / 360 * (1 if m == 0 else 2); s = sum(p * math.sin(m * 2 * math.pi * k / 360) for k, p in enumerate(pr)) / 360 * 2
                        for k in range(360): sm[k] += c * math.cos(m * 2 * math.pi * k / 360) + s * math.sin(m * 2 * math.pi * k / 360)
                    return [p - q for p, q in zip(pr, sm)]
                a, b = ring(0.18 * h), ring(0.42 * h); ma, mb = sum(a) / 360, sum(b) / 360
                num = sum((x - ma) * (y - mb) for x, y in zip(a, b)); den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
                return num / den if den > 0 else 0
            res2 = {}
            for where in ['gc', 'sun']:
                for z in [2, 5, 20]:
                    await pg.evaluate("""([where, z]) => { const st = sunState(); ship.x = where === 'sun' ? st.x : 0.01; ship.y = where === 'sun' ? st.y : 0; ship.z = z / KPC; ship.vx = ship.vy = ship.vz = 0; shipJumps++;
                      setSas('off'); Object.assign(ship, { fx: 0, fy: 0, fz: -1, ux: 1, uy: 0, uz: 0, rx: 0, ry: -1, rz: 0, wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; GLG.shOff = false; }""", [where, z])
                    await pg.wait_for_function("SHEET.lv.every((L, k) => L.img && (k === SHEET_NL - 1 ? Math.hypot(L.cx, L.cy) < 1 : Math.max(Math.abs(L.cx - ship.x), Math.abs(L.cy - ship.y)) < 1)) && !skyGlow.stale && !SHEET.inFlight", timeout=110000, polling=500); await pg.wait_for_timeout(15000)   # (v166.7: the thick sheet's frames are slow headless: drawn over several)
                    on = await pg.evaluate(IMG); await pg.evaluate("GLG.shOff = true; glowAtt = null"); await pg.wait_for_timeout(5000); off = await pg.evaluate(IMG); await pg.evaluate("GLG.shOff = false; glowAtt = null")
                    m1, m0 = sum(on[2]) / len(on[2]), sum(off[2]) / len(off[2])
                    # (the share of the view's pixels the sheet draws wholly, of those looking down at |sin b| > 0.2: none from the maps' pole)
                    full = await pg.evaluate("""(() => { const f = pilotFocal(), S = ship, fg = sheetFg(), gM = lumBelow(Infinity) / skyGlow.mass, wH = sheetWt(); let n = 0, k = 0;
                      for (let j = 0; j < H; j += 10) for (let i = 0; i < W; i += 10) { const sx = i - W / 2, sy = j - H / 2, dx = S.fx * f + S.rx * sx - S.ux * sy, dy = S.fy * f + S.ry * sx - S.uy * sy, dz = S.fz * f + S.rz * sx - S.uz * sy;
                        if (Math.abs(dz) / Math.hypot(dx, dy, dz) < 0.2) continue; n++; if (sheetSample(dx, dy, dz, wH, gM, fg)[3] > 0.999) k++; /* (v166.6: the weight in [3]) */ } return n ? k / n : 0; })()""")
                    res2[f'{where} {z} kpc'] = (round(full, 3), round(spokes(*on), 2), round(spokes(*off), 2), round(m1, 1), round(m0, 1))
            print('views (share from the sheet; spokes: pattern correlation between two radii, sheet / maps; mean glow sheet / maps):', res2)
            check('from 2, 5 and 20 kpc above the centre and the Sun, looking down: every line of sight at |sin b| > 0.2 drawn wholly from the sheet (none from the maps\' pole: no spokes, no map pixels; v166.6: from 20 kpc at least 90%, the thick sheet\'s lines near the coarsest level\'s edge shared with the maps)', all(v[0] == 1 or (k.endswith('20 kpc') and v[0] >= 0.9) for k, v in res2.items()), res2)
            check('the sheet keeps the maps\' brightness there (mean glow within 6 levels)', all(abs(v[3] - v[4]) < 6 for v in res2.values()), [(v[3], v[4]) for v in res2.values()])
            await pg.evaluate("ship.z = 0.05 / KPC; shipJumps++; glowAtt = null"); await pg.wait_for_function("!skyGlow.stale", timeout=60000); await pg.wait_for_timeout(2500)
            r = await pg.evaluate("sheetWt()")
            check('in the plane (50 pc up) the sheet is off: the views unchanged', r == 0, r)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close(); sys.exit(0 if all(res) else 1)
asyncio.run(main())
