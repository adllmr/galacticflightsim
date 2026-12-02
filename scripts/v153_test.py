"""v153: the streams' lines gone (stars, muted, the default; Off / Stars), their release windows matched to the observed tracks, stray
stars neither drawn nor picked; the manoeuvre planner's burn a day ahead by default, several burns (each made by the projected orbit in
turn; Execute all); the journey planner (Alt+K; flyby, rendezvous, orbit; the porkchop grid; routes worked out in full; Accept makes the
burns; the projected orbit arrives where planned; a rendezvous flown ends at the target at its speed)."""
import asyncio, sys, math
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[stMode, $('stMarkCheckbox').checked, typeof streamLinesCalc, typeof stLines]")
        check('streams: stars by default, a checkbox, the lines gone', r[0] == 'stars' and r[1] is True and r[2] == 'undefined' and r[3] == 'undefined', r)
        r = await pg.evaluate("Object.fromEntries(STREAM_DATA.map(o => [o.name, [o.tStart, o.med]]))")
        check('release windows matched to the tracks (Fimbulthul 350 Myr, Jhelum and Indus 350, M5 700, Pal 5 2 Gyr)', r['Fimbulthul'][0] == -350 and r['Jhelum'][0] == -350 and r['Indus'][0] == -350 and r['M5'][0] == -700 and r['Pal 5'][0] == -2000, r)
        check('every stream within 0.6 degrees (median) of its observed track today', all(v[1] <= 0.6 for v in r.values()), {k: v[1] for k, v in r.items()})
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("setView('map')")
        await pg.wait_for_function("ST.iso && ST.iso.length === ST.alive.length", timeout=30000)
        r = await pg.evaluate("""(() => { const th = barAng(SAT_CFG, flightTime), kc = scale * Math.cos(theta - th), ks = scale * Math.sin(theta - th), X = ST.x; let n = 0, tried = 0, picked = 0;
          for (let i = 0; i < ST.iso.length; i++) { if (!ST.iso[i] || !ST.alive[i]) continue; n++; const sx = cx + kc * X[6*i] - ks * X[6*i+1], sy = cy + ks * X[6*i] + kc * X[6*i+1];
            if (sx < 0 || sx > W || sy < 0 || sy > H || tried >= 100) continue; tried++; if (stPickAt(sx, sy) === i) picked++; }
          return [n, ST.alive.reduce((a, v) => a + v, 0), tried, picked]; })()""")
        check('stray stream stars found (a few per cent at most) and never picked', 0 < r[0] < 0.05 * r[1] and r[2] > 0 and r[3] == 0, r)
        # --- the manoeuvre planner: a day ahead; two burns
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("[nodeEl.unit.value, nodeEl.time.value]")
        check('the manoeuvre planner: a burn in 1 day by default', r == ['days', '1'], r)
        await pg.select_option('#nodeUnit', 'Myr'); await pg.fill('#nodeTime', '1'); await pg.fill('#nodeV0', '20'); await pg.wait_for_timeout(100)
        await pg.click('[data-nadd]'); await pg.wait_for_timeout(100); await pg.fill('#nodeTime', '30'); await pg.fill('#nodeV0', '-20'); await pg.wait_for_timeout(300)
        await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=60000); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[nodeAll().length, path.nodes.map(q => +(q.T * MYR).toFixed(3)), nodeEl.exec.textContent, nodeSel]")
        check('two burns: both made in the projected orbit, in turn (at 1 and 30 Myr); Execute all', r[0] == 2 and r[1] == [1.0, 30.0] and r[2] == 'Execute all' and r[3] == 1, r)
        await pg.click('[data-ndel]'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("[nodeAll().length, nodeSel]"); check('remove: one burn left', r == [1, 0], r)
        await pg.click('#nodeClearBtn'); await pg.click('#nodeClose')
        # --- the journey planner
        r = await pg.evaluate("[jEl.btn.classList.contains('dim'), jEl.panel.hidden]")
        check('Journey: dimmed without a target', r[0] and r[1], r)
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 6397'), true)")
        await pg.keyboard.down('Alt'); await pg.keyboard.press('KeyK'); await pg.keyboard.up('Alt'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[jEl.panel.hidden, jEl.to.textContent, throttle, jEl.btn.getBoundingClientRect().top - nodeEl.btn.getBoundingClientRect().top]")
        check('Alt+K opens it (to NGC 6397), beside the Manoeuvre button, the throttle untouched', r[0] is False and 'NGC 6397' in r[1] and r[2] == 0 and abs(r[3]) < 2, r)
        await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=120000)
        r = await pg.evaluate("[J.routes.map(r => [r.name, r.ok, Math.round(jTot(r)), +(tToYr(r.tA - flightTime) / 1e6).toFixed(2)]), J.grid.cells.flat().filter(c => c && c.ok).length, jEl.pork.hidden]")
        ok = [x for x in r[0] if x[1]]
        check('a rendezvous planned: fastest, balanced, cheapest worked out (the cheaper the slower); the porkchop plot', len(ok) == 3 and ok[0][3] < ok[1][3] < ok[2][3] and ok[0][2] > ok[1][2] > ok[2][2] and r[1] > 30 and r[2] is False, r)
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name === 'Fastest'); jEl.corr.checked = true; jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length === 2", timeout=90000); await pg.wait_for_timeout(500)
        r = await pg.evaluate("""(() => { const A = path.nodes[1], i = A.i, T = path.bod.get(J.active.k), ang = barAng(SAT_CFG, path.t0 + path.t[i]), c = Math.cos(ang), sn = Math.sin(ang);
          return [nodeAll().length, Math.hypot(c * path.x[i] - sn * path.y[i] - T[3 * i], sn * path.x[i] + c * path.y[i] - T[3 * i + 1], path.z[i] - T[3 * i + 2]) * KPC * 1000, nodeEl.exec.textContent]; })()""")
        check('Accept: two burns and a correction burn halfway (v155: and one late on; v161: and one on the final approach); the projected orbit reaches the cluster at the arrival burn (within 0.01 pc)', r[0] in (3, 4, 5) and r[1] < 0.01, r)
        # fly it
        await pg.evaluate("nodeExecute(true)")
        r = await pg.evaluate("""(async () => { const t0 = performance.now(); while (performance.now() - t0 < 300000 && (node || nodeQ.length)) await new Promise(r => setTimeout(r, 250));
          const q = bodyAtNow(J.active.k, new Float64Array(6)), w = jInert({ x: ship.x, y: ship.y, z: ship.z, vx: ship.vx, vy: ship.vy, vz: ship.vz, Om: Omega, t: flightTime }, new Float64Array(6));
          return [!!node || nodeQ.length > 0, Math.hypot(q[0] - w[0], q[1] - w[1], q[2] - w[2]) * KPC * 1000, Math.hypot(q[3] - w[3], q[4] - w[4], q[5] - w[5]) * KMS]; })()""")
        check('Execute all (the correction worked out halfway): the rendezvous flown, the ship within 1 pc of the cluster\'s centre, moving with it (under 5 km/s)', not r[0] and r[1] < 1 and r[2] < 5, r)
        # a flyby: the closest approach as asked
        # (from the Sun again: from the cluster's core the projected orbit's points cover too little time to reach the flyby)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 104'), true); jOpen(true); jEl.corr.checked = false"); await pg.wait_for_timeout(200)
        await pg.click('[data-jg="flyby"]'); await pg.fill('#jOff', '20'); await pg.select_option('#jOffU', 'pc'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=120000)
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.ok); jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length === 1", timeout=90000); await pg.wait_for_timeout(500)
        r = await pg.evaluate("[nodeAll().length, closestApproach() && closestApproach().d * KPC * 1000]")
        check('a flyby of NGC 104: one burn; the projected orbit passes at 20 pc (within 2%)', r[0] == 1 and r[1] and abs(r[1] - 20) < 0.4, r)
        # the factfile's button
        await pg.evaluate("jOpen(false); openFind(); findSelect({ kind: 'body', k: SAT_DATA.findIndex(o => o.name === 'NGC 104') })")
        await pg.wait_for_timeout(300)
        has = await pg.evaluate("!!findFact.querySelector('[data-fact=journey]')")
        if has: await pg.click('#findFact [data-fact=journey]'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[jEl.panel.hidden, targetBody === SAT_DATA.findIndex(o => o.name === 'NGC 104')]")
        check('a factfile\'s "Plan a journey here": targets it and opens the planner', has and r[0] is False and r[1], [has, r])
        check('no page errors', not errs, errs[:3])
        await b.close(); print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
