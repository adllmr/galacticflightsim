"""v167.23 (from v165_1_fly.py, with the toasts logged):  plan an orbit round a target from a start, accept a route (corrections on), Execute all, and log each burn as it is
made (its change and components). Usage: v165_1_fly.py <port> <start lp> <target js expr> <route name prefix> [minutes] [goal: orbit, rdv, flyby]"""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port, lp, tgt, rn = sys.argv[1:5]; mins = float(sys.argv[5]) if len(sys.argv) > 5 else 8; goal = sys.argv[6] if len(sys.argv) > 6 else 'orbit'
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("window._toasts = []; const nt0 = nodeToast; nodeToast = function (m) { _toasts.push([+tToYr(flightTime).toFixed(3), String(m).slice(0, 120)]); return nt0.apply(this, arguments); }")
        await pg.evaluate(f"setView('map'); setTarget({tgt}, true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click(f'[data-jg="{goal}"]'); await pg.click('#jPlan')
        await pg.wait_for_function(f"J.pruned && J.routes.some(r => r.name.startsWith('{rn}') && r.ok)", timeout=400000, polling=250)
        print(await pg.evaluate("(() => { jCancel(); return J.routes.map(r => [r.name, r.ok, +jTot(r).toFixed(2), +tToYr(r.tD - flightTime).toFixed(3), +tToYr(r.tA - flightTime).toFixed(1), r.passQ]); })()"), flush=True)
        await pg.evaluate(f"J.sel = J.routes.findIndex(r => r.name.startsWith('{rn}')); jEl.corr.checked = true; jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
        print('burns', await pg.evaluate("nodeAll().map(n => [+tToYr(n.t - flightTime).toFixed(4), n.dv.map(v => +v.toFixed(3)), !!n.corr, !!n.fin, !!n.jArr])"), flush=True)
        await pg.evaluate("""window._log = []; const ex0 = nodeExecute; window._seen = new Set();
          setInterval(() => { for (const n of nodeAll()) if (n.exec === 'burn' && !_seen.has(n.id)) { _seen.add(n.id); _log.push([tToYr(n.t), n.dv.map(v => +v.toFixed(3)), n.basis, !!n.fin, !!n.jArr, !!n.jr]); } }, 50);
          window._tx = performance.now(); window._cr = 0; window._tk = 0; const tk0 = tick; tick = function () { window._tk++; if (cruiseRate > 0 && warpWhy === 'cruise') window._cr++; const kk = (node ? node.exec + (node.corr ? '/corr' : node.jArr ? '/arr' : node.jr ? '/dep' : '') : 'none') + ' ' + WARP_NAMES[warpEff]; (window._ph = window._ph || {})[kk] = (window._ph[kk] || 0) + 1; return tk0.apply(this, arguments); };
          jOpen(false); nodeOpen(false); nodeExecute(true)""")
        for i in range(int(mins * 30)):
            await pg.wait_for_timeout(2000)
            r = await pg.evaluate("[nodeAll().length, node ? node.armedBy : null, node && node.jVinf ? [jVinfOn(node), (() => { try { const c = { ...node, t: Math.max(node.t, flightTime + 1e-12) }; const v = jDepVec(c); if (v) return Math.hypot(...v) * KMS; const P = jStateAt(c.t, c.jVinf.k); if (!P) { const s0 = trajState(); return ['noP', tToYr(s0.t - c.t), tToYr(s0.t - flightTime)]; } const x = [0,1,2].map(i => P.w[i] - P.q[i]), w = [3,4,5].map(i => P.w[i] - P.q[i]); return ['P', Math.hypot(...x) * KPC * 1000 * 206265, Math.hypot(...w) * KMS, jVinfVel(x, c.jVinf.V, c.jVinf.mu).length]; } catch (e) { return String(e); } })()] : null, node ? [+tToYr(node.t - flightTime).toFixed(4), node.exec, !!node.corr, !!node.fin, node.dv.map(v => +v.toFixed(3))] : null, WARP_NAMES[warpEff], $('nodeToast').textContent, _log.length]")
            print(i, r, flush=True)
            if r[0] == 0: break
        print('Execute all: real s here, game ticks / 60 (s at 60 fps), of which cruising', await pg.evaluate("[+((performance.now() - _tx) / 1000).toFixed(1), +(_tk / 60).toFixed(1), +(_cr / 60).toFixed(1)]"))
        print('phases (s at 60 fps)', await pg.evaluate("Object.entries(_ph).filter(e => e[1] > 30).map(e => [e[0], +(e[1] / 60).toFixed(1)])"))
        print('LOG', await pg.evaluate("_log")); print('errors', errs[:3]); print('TOASTS', await pg.evaluate("_toasts"))
        d = []
        for i in range(6):
            d.append(await pg.evaluate("(() => { const q = bodyAtRotNow(targetBody, new Float64Array(6)); return [+(uToPc(Math.hypot(q[0] - ship.x, q[1] - ship.y, q[2] - ship.z)) * 206265).toFixed(3), +(uToPc(J.active ? J.active.off : 0) * 206265).toFixed(3)]; })()"))
            await pg.wait_for_timeout(1500)
        print('distance (AU) from the target after, and the planned', d)
        await b.close()
asyncio.run(main())
