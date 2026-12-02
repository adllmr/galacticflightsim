"""Reference frames: bar / Sgr A* / a cluster's or dwarf's. Taps on the map and in the pilot's view, map
panning, the projected orbit relative to the frame body (checked against the ship's later position),
spheres of influence (automatic switching), the orbital data and the SAS prograde hold in an object's frame."""
import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PLACE = r"""([name, rpc, vrel]) => {   // the ship rpc pc from the object, moving at vrel km/s relative to it (circular-ish, in the plane)
  const k = SAT_DATA.findIndex(o => o.name === name), C = SAT_CFG;
  const oi = satAt(satNow, k, flightTime, new Float64Array(6)), th = C.Om * flightTime, c = Math.cos(th), sn = Math.sin(th);
  const r = rpc * PC, xi = oi[0] + r, yi = oi[1], zi = oi[2], vxi = oi[3], vyi = oi[4] + vrel / KMS, vzi = oi[5];
  ship.x = c * xi + sn * yi; ship.y = -sn * xi + c * yi; ship.z = zi;
  const rvx = c * vxi + sn * vyi, rvy = -sn * vxi + c * vyi;
  ship.vx = rvx + C.Om * ship.y; ship.vy = rvy - C.Om * ship.x; ship.vz = vzi;
  shipJumps++; pathDirty = true; path.count = 0; return k;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 900, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        res = {}
        res['start'] = await pg.evaluate("$('frameBtn').textContent")
        await pg.click('#frameBtn'); await pg.wait_for_timeout(100); res['toggle1'] = await pg.evaluate("$('frameBtn').textContent")
        await pg.click('#frameBtn'); await pg.wait_for_timeout(100); res['toggle2'] = await pg.evaluate("$('frameBtn').textContent")
        # map: tap on ω Cen
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(400)
        hit = await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 5139'); const h = mapHits.find(q => q.k === k); return h ? [h.x, h.y] : null; })()")
        await pg.mouse.click(hit[0], hit[1]); await pg.wait_for_timeout(1500)
        res['map_tap_target'] = await pg.evaluate("({ frame: $('frameBtn').textContent, target: targetBody >= 0 ? SAT_DATA[targetBody].name : null, recorded: hasTgt(), readout: $('readout').textContent.split('tgt')[1] })")
        # the target's projected orbit (Sgr A* frame) vs where it really is later
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 Myr/s'))"); await pg.wait_for_timeout(1500)
        # (the projected orbit with the target recorded: near the Sun the first can take ~3.5 s, longer under load)
        await pg.wait_for_function("path.count > 100 && hasTgt() && !pathInFlight", timeout=30000)
        res['target_follow'] = await pg.evaluate("""async () => { paused = true; await new Promise(r => setTimeout(r, 100));
          let kk = 0; while (kk < path.count - 1 && path.t[(path.head + kk) % path.n] - path.elapsed < 3000 * Dt) kk++;
          const i = (path.head + kk) % path.n, want = path.t0 + path.t[i], pred = tgtAt(i, [0, 0, 0]).slice();
          let n = 0; while (flightTime < want - 1e-9 && n < 100000) { tick(); n++; }
          satAtRot(satNow, targetBody, flightTime, satOut); const c = Math.cos(theta), sn = Math.sin(theta), act = [c * satOut[0] - sn * satOut[1], sn * satOut[0] + c * satOut[1], satOut[2]];
          paused = false; return { ahead_Myr: +(n * Dt * MYR).toFixed(1), diff_pc: +(Math.hypot(pred[0] - act[0], pred[1] - act[1], pred[2] - act[2]) / PC).toFixed(3), overshoot_pc: +(Math.hypot(satOut[3], satOut[4]) * (flightTime - want) / PC).toFixed(3) }; }""")
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 s/s'))")
        await pg.wait_for_timeout(300)
        hit = await pg.evaluate("(() => { const h = mapHits.find(q => q.k === targetBody); return h ? [h.x, h.y] : null; })()")
        await pg.mouse.click(hit[0] + 1, hit[1]); await pg.wait_for_timeout(200)
        res['retap_clears'] = await pg.evaluate("targetBody")
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'LMC'))"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f'{OUT}/target_map_lmc.png')
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'LMC'))")
        await pg.screenshot(path=f'{OUT}/frame_map_omega.png')
        # pan by dragging; double-click resets
        await pg.mouse.move(450, 325); await pg.mouse.down(); await pg.mouse.move(520, 360, steps=5); await pg.mouse.up(); await pg.wait_for_timeout(100)
        res['pan'] = await pg.evaluate("({ pan_px: mapPan.map(v => +(v * scale).toFixed(1)), body: frameBody })")
        await pg.mouse.dblclick(450, 325); await pg.wait_for_timeout(100)
        res['pan_after_dblclick'] = await pg.evaluate("mapPan")
        # the projected orbit relative to ω Cen vs. where the ship really is later
        await pg.evaluate(PLACE, ['NGC 5139', 60, 15]); await pg.evaluate("setFrame(SAT_DATA.findIndex(o => o.name === 'NGC 5139'))")
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 Myr/s'))"); await pg.wait_for_timeout(2000)
        res['follow'] = await pg.evaluate("""async () => { paused = true; await new Promise(r => setTimeout(r, 100));
          let kk = 0; while (kk < path.count - 1 && path.t[(path.head + kk) % path.n] - path.elapsed < 3000 * Dt) kk++;
          const flightTime0 = flightTime, i = (path.head + kk) % path.n, want = path.t0 + path.t[i], pred = pathRel(i, [0, 0, 0]).slice(), tgt = path.tgt;
          let n = 0; while (flightTime < want - 1e-9 && n < 200000) { tick(); n++; }
          frameUpdate(); const now = shipRel([0, 0, 0]); paused = false;
          return { relPath: relPath(), warp: WARP_NAMES[warpEff], ahead_Myr: +((want - flightTime0) * MYR).toFixed(2), ticks: n, dt_err: flightTime - want, pred_pc: pred.map(v => +(v / PC).toFixed(3)), actual_pc: now.map(v => +(v / PC).toFixed(3)), diff_pc: Math.hypot(pred[0] - now[0], pred[1] - now[1], pred[2] - now[2]) / PC }; }""")
        await pg.wait_for_timeout(300)
        res['readout'] = await pg.evaluate("$('readout').textContent")
        await pg.screenshot(path=f'{OUT}/frame_map_omega_orbit.png')
        # SOI: back to Sgr A* by hand, then the ship inside ω Cen's sphere -> switches; far away -> back
        await pg.evaluate("setFrame(-1, true)")
        res['soi_radius_pc'] = await pg.evaluate("+(soiRadius(SAT_DATA.findIndex(o => o.name === 'NGC 5139'), flightTime) / PC).toFixed(1)")
        await pg.evaluate(PLACE, ['NGC 5139', 3000, 0]); await pg.wait_for_timeout(600)
        res['outside'] = await pg.evaluate("$('frameBtn').textContent")
        await pg.evaluate(PLACE, ['NGC 5139', 30, 10]); await pg.wait_for_timeout(600)
        res['soi_enter'] = await pg.evaluate("$('frameBtn').textContent")
        await pg.evaluate(PLACE, ['NGC 5139', 3000, 0]); await pg.wait_for_timeout(600)
        res['soi_leave'] = await pg.evaluate("$('frameBtn').textContent")
        res['soi_LMC_SMC_kpc'] = await pg.evaluate("[SAT_CFG.L, SAT_CFG.S].map(k => +(soiRadius(k, flightTime) * KPC).toFixed(1))")
        await pg.evaluate(PLACE, ['SMC', 2000, 30]); await pg.wait_for_timeout(600)
        res['soi_SMC'] = await pg.evaluate("$('frameBtn').textContent")
        await pg.evaluate(PLACE, ['SMC', 12000, 30]); await pg.wait_for_timeout(600)
        res['soi_LMC_region'] = await pg.evaluate("$('frameBtn').textContent")
        # pilot's view: tap on ω Cen
        await pg.evaluate(PLACE, ['NGC 5139', 300, 0]); await pg.evaluate("setFrame(-1, true)")
        await pg.evaluate("""() => { const o = satAtRot(satNow, SAT_DATA.findIndex(q => q.name === 'NGC 5139'), flightTime, new Float64Array(6));
          let F = [o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]; const n = Math.hypot(...F); F = F.map(v => v / n);
          let U = [0, 0, 1]; const d = F[2]; U = U.map((v, i) => v - d * F[i]); const un = Math.hypot(...U); U = U.map(v => v / un);
          const R = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
          ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = R[0]; ship.ry = R[1]; ship.rz = R[2]; ship.wy = ship.wp = ship.wr = 0; setView('pilot'); }""")
        await pg.wait_for_timeout(800)
        ph = await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 5139'); const h = pilotHits.find(q => q.k === k); return h ? [h.x, h.y] : null; })()")
        await pg.mouse.click(ph[0] + 2, ph[1] + 1); await pg.wait_for_timeout(300)
        res['pilot_tap'] = await pg.evaluate("({ frame: $('frameBtn').textContent, target: targetBody >= 0 ? SAT_DATA[targetBody].name : null })")
        await pg.evaluate("setFrame(SAT_DATA.findIndex(o => o.name === 'NGC 5139'))")
        # SAS prograde (relative to ω Cen) holds
        await pg.evaluate("setSas('pro')"); await pg.wait_for_timeout(4000)
        res['sas_pro_deg'] = await pg.evaluate("(() => { const [vx, vy, vz] = frameVelocity(), v = Math.hypot(vx, vy, vz); return +(Math.acos(Math.min(1, (vx * ship.fx + vy * ship.fy + vz * ship.fz) / v)) * 180 / Math.PI).toFixed(2); })()")
        await pg.screenshot(path=f'{OUT}/frame_pilot_omega.png')
        # the frame button returns to the Milky Way's frame
        await pg.evaluate(PLACE, ['NGC 5139', 40, 10]); await pg.wait_for_timeout(500)
        seq = [await pg.evaluate("$('frameBtn').textContent")]
        for _ in range(4):
            await pg.click('#frameBtn'); await pg.wait_for_timeout(100); seq.append(await pg.evaluate("$('frameBtn').textContent"))
        res['button_cycle_in_soi'] = seq
        for k, v in res.items(): print(k, json.dumps(v))
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
