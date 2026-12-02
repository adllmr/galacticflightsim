"""Manoeuvre planner: panel, projected orbit with the burn (and without it, dashed), basis conversion,
Warp to (arrives at the burn's start at 1 s/s), Execute (points, fires, cuts off: compared with the
predicted orbit), a burn by hand, a burn relative to a cluster, the closest-approach markers, and the
panel's placement (clear of the minimap) and dragging."""
import asyncio, json, sys, math
from playwright.async_api import async_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PRED = r"""(ahead) => {   // the projected orbit's position (interpolated) at ahead time units after now: [t, x, y, z]
  const want = path.elapsed + ahead; let k = 0;
  while (k < path.count - 2 && path.t[(path.head + k + 1) % path.n] < want) k++;
  const i = (path.head + k) % path.n, j = (path.head + k + 1) % path.n, f = (want - path.t[i]) / (path.t[j] - path.t[i]);
  return [path.t0 + want, path.x[i] + f * (path.x[j] - path.x[i]), path.y[i] + f * (path.y[j] - path.y[i]), path.z[i] + f * (path.z[j] - path.z[i])];
}"""
async def wait_path(pg, ms=120000):   # (v149: 8 s was too tight here: a 400 km/s burn to 100 000 points takes 8-9 s on this machine, v148 the same; v153: 120 s: with thrust taken at the right moment (v153) the earlier burns leave the ship a little elsewhere, and the projected orbits after the 400 km/s burns cost far more to compute there: 37 s and more on this machine)
    await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0 && (!node || node.armed || !(nodeDvKms() > 0) || (path.node && path.node.id === node.id))", timeout=ms)
async def set_node(pg, t, unit, dv):
    await pg.select_option('#nodeUnit', unit); await pg.fill('#nodeTime', str(t))
    for i, v in enumerate(dv): await pg.fill(f'#nodeV{i}', str(v))
    await pg.evaluate("document.activeElement.blur()"); await wait_path(pg)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 900, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        res = {}
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(200)
        res['default_time'] = await pg.evaluate("[nodeEl.time.value, nodeEl.unit.value]")
        print('default_time', json.dumps(res['default_time']), flush=True)
        await pg.click('[data-tm="1"]'); await pg.click('[data-tm="1"]'); await pg.click('[data-tm="-1"]'); await pg.wait_for_timeout(100)
        res['time_buttons'] = await pg.evaluate("[nodeEl.time.value, +(tToYr(node.t - flightTime)).toFixed(6)]")
        print('time_buttons', json.dumps(res['time_buttons']), flush=True)
        for bs in ['cyl', 'sph', 'orb']:
            await pg.click(f'[data-b={bs}]'); await pg.wait_for_timeout(50)
            res['align_' + bs] = await pg.evaluate("[...nodeEl.panel.querySelectorAll('.np-dv [data-d=\"-1\"], .np-time [data-tm=\"-1\"]')].map(e => Math.round(e.getBoundingClientRect().left))")
            print('align_' + bs, json.dumps(res['align_' + bs]), flush=True)
        await set_node(pg, 20, 'Myr', [50, 0, 0])
        res['node'] = await pg.evaluate("({ nodeK: pathNodeK(), old: path.old ? path.old.x.length : 0, sum: nodeEl.sum.textContent, afterLabels: $('readout').innerHTML.includes('nb') })")
        print('node', json.dumps(res['node']), flush=True)
        await pg.click('[data-b=cyl]'); await pg.click('[data-b=sph]'); await pg.click('[data-b=orb]'); await pg.wait_for_timeout(100)
        res['basis_round_trip'] = await pg.evaluate("node.dv.slice()")
        print('basis_round_trip', json.dumps(res['basis_round_trip']), flush=True)
        await wait_path(pg)
        # Execute: compare with the prediction 30 Myr after the node
        tgt = await pg.evaluate(f"({PRED})(50 / MYR)")
        await pg.evaluate("window.__P = { x: path.x.slice(), y: path.y.slice(), z: path.z.slice(), t: path.t.slice(), head: path.head, n: path.n, count: path.count, t0: path.t0 }")
        fuel0 = await pg.evaluate("fuel")
        await pg.click('#nodeExec')
        log, last, t0 = [], None, None
        import time
        t0 = time.time()
        for _ in range(1200):
            await pg.wait_for_timeout(100)
            st = await pg.evaluate("node ? [node.exec, WARP_NAMES[warpIdx], +throttle.toFixed(2)] : null")
            if st is None: break
            key = (st[0], st[1], 'thr' if 0 < st[2] < 1 else st[2])
            if key != last: log.append([round(time.time() - t0, 1)] + st); last = key
        res['exec_log'] = log
        print('exec_log', json.dumps(log), flush=True)
        res['exec_states'] = round(time.time() - t0, 1)
        print('exec_states', json.dumps(res['exec_states']), flush=True)
        res['exec_after'] = await pg.evaluate("[WARP_NAMES[warpIdx], sasMode, throttle, $('nodeToast').textContent, +(flightTime * MYR).toFixed(4)]")
        print('exec_after', json.dumps(res['exec_after']), flush=True)
        res['exec_fuel_used'] = round(fuel0 - await pg.evaluate("fuel"), 3)
        print('exec_fuel_used', json.dumps(res['exec_fuel_used']), flush=True)
        dpos = await pg.evaluate(f"""async (tgt) => {{ paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(WARP_NAMES.indexOf('10 Myr/s'));
          let n = 0; while (traj.s.t < tgt[0] && n < 400000) {{ tick(); n++; }}
          // back from the canonical step past the target time: interpolate the ship's trajectory too
          const T = traj.s, P = __P, tr = T.t - P.t0; let k = 0;
          while (k < P.count - 2 && P.t[(P.head + k + 1) % P.n] < tr) k++;
          const i = (P.head + k) % P.n, j = (P.head + k + 1) % P.n, f = (tr - P.t[i]) / (P.t[j] - P.t[i]);
          const q = [P.x[i] + f * (P.x[j] - P.x[i]), P.y[i] + f * (P.y[j] - P.y[i]), P.z[i] + f * (P.z[j] - P.z[i])];
          paused = false; return {{ after_node_Myr: +((T.t - tgt[0]) * MYR + 30).toFixed(2), d_pc: Math.hypot(T.x - q[0], T.y - q[1], T.z - q[2]) / PC, of_distance_travelled_pc: 30 * 1.0227 * Math.hypot(T.vx, T.vy, T.vz) * KMS }}; }}""", tgt)
        res['exec_vs_prediction_30Myr_after'] = dpos
        print('exec_vs_prediction_30Myr_after', json.dumps(dpos), flush=True)
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 s/s'))")
        # Warp to: arrives at the burn's start at 1 s/s
        await pg.wait_for_timeout(500)
        await set_node(pg, 3, 'Myr', [0, 0, 400])
        await pg.click('#nodeWarp')
        for _ in range(200):
            await pg.wait_for_timeout(100)
            if not await pg.evaluate("node && node.warpTo"): break
        res['warp_to'] = await pg.evaluate("({ warp: WARP_NAMES[warpIdx], early_s: (nodeStart() - flightTime) * UNIT_S, armed: node.armed, half_burn_s: nodeHalf() * UNIT_S })")
        print('warp_to', json.dumps(res['warp_to']), flush=True)
        # by hand: point, fire, cut off
        await pg.click('#nodePoint')
        for _ in range(80):
            await pg.wait_for_timeout(200)
            ang = await pg.evaluate("(() => { const d = nodeDir(); if (!d) return 180; return Math.acos(Math.min(1, (ship.fx * d[0] + ship.fy * d[1] + ship.fz * d[2]) / Math.hypot(...d))) * 180 / Math.PI; })()")
            if ang < 0.5: break
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 h/s'))")
        arm = await pg.evaluate("({ v: [ship.vx - Omega * ship.y, ship.vy + Omega * ship.x, ship.vz].map(v => v * KMS), rem: axesTurn(node.remI0, 0, flightTime).map(v => v * KMS) })")
        await pg.evaluate("setThrottleFromKeys(1)")
        for _ in range(300):
            await pg.wait_for_timeout(100)
            if not await pg.evaluate("!!node"): break
        v1 = await pg.evaluate("[ship.vx - Omega * ship.y, ship.vy + Omega * ship.x, ship.vz].map(v => v * KMS)")
        dvv = [v1[i] - arm['v'][i] for i in range(3)]
        res['by_hand'] = {'pointing_deg': round(ang, 3), 'applied_kms': round(math.hypot(*dvv), 2), 'planned_kms': round(math.hypot(*arm['rem']), 2),
                          'angle_deg': round(math.degrees(math.acos(max(-1, min(1, sum(dvv[i] * arm['rem'][i] for i in range(3)) / math.hypot(*dvv) / math.hypot(*arm['rem']))))), 2), 'toast': await pg.evaluate("$('nodeToast').textContent")}
        print('by_hand', json.dumps(res['by_hand']), flush=True)
        # the closest approach markers (a target) and a burn relative to a cluster
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 5139'))"); await pg.wait_for_timeout(300); await wait_path(pg)
        res['closest'] = await pg.evaluate("(() => { const c = closestApproach(); return c && { d_kpc: +(c.d * KPC).toFixed(3), t_Myr: +(c.t * MYR).toFixed(1), i: c.i }; })()")
        print('closest', json.dumps(res['closest']), flush=True)
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(700); await pg.screenshot(path=f'{OUT}/node_closest_map.png')
        await pg.evaluate("setView('pilot')")
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 5139')")
        await pg.evaluate(f"selectLP('sat:{k}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        if await pg.evaluate("nodeEl.panel.hidden"): await pg.click('#nodeBtn')
        await set_node(pg, 1, 'Myr', [5, 0, 0])
        res['cluster_node'] = await pg.evaluate("({ body: node.body, rel: nodeEl.rel.textContent, apsAfter: nextApsides().after, nodeK: pathNodeK() })")
        print('cluster_node', json.dumps(res['cluster_node']), flush=True)
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(500); await pg.screenshot(path=f'{OUT}/node_cluster_map.png')
        print('errors', errs[:5]); await b.close()
if __name__ == '__main__': asyncio.run(main())
