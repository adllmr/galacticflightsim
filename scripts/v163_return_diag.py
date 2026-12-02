"""v163: where the 13% comes from on the uncorrected return from Bootes I to an orbit of 1 AU round the Sun (as v161_test return):
the approach's pericentre as flown (the Kepler orbit about the Sun) when the arrival burn is armed, the radius at the burn (jArrR),
and the orbit after it. Usage: v163_return_diag.py [corr: 0/1]"""
import asyncio, sys, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
BOO = "'sat:' + SAT_DATA.findIndex(o => o.name === 'Bootes I')"
KEP = """(() => { const k = SAT_CFG.sun, q = bodyAtNow(k, new Float64Array(6)), w = jInert({ x: ship.x, y: ship.y, z: ship.z, vx: ship.vx, vy: ship.vy, vz: ship.vz, Om: Omega, t: flightTime }, new Float64Array(6));
  const mu = SAT_CFG.m[k], rx = w[0]-q[0], ry = w[1]-q[1], rz = w[2]-q[2], vx = w[3]-q[3], vy = w[4]-q[4], vz = w[5]-q[5], r = Math.hypot(rx, ry, rz), v2 = vx*vx + vy*vy + vz*vz, E = v2 / 2 - mu / r;
  const hx = ry*vz - rz*vy, hy = rz*vx - rx*vz, hz = rx*vy - ry*vx, h2 = hx*hx + hy*hy + hz*hz, AU = KPC * 1000 * 206265, e = Math.sqrt(Math.max(0, 1 + 2 * E * h2 / (mu * mu))), a = -mu / (2 * E);
  return { r_AU: +(r * AU).toPrecision(6), peri_AU: +(a * (1 - e) * AU).toPrecision(6), e: +e.toPrecision(6), v_kms: +(Math.sqrt(v2) * KMS).toPrecision(6), t_Myr: +(flightTime * UNIT_S / 3.156e13).toFixed(4) }; })()"""
async def main():
    corr = len(sys.argv) > 1 and sys.argv[1] == '1'
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate(f"openMenu(); selectLP({BOO}); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun, true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=600000)
        await pg.evaluate(f"J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); jEl.corr.checked = {str(corr).lower()}; jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
        print('route', await pg.evaluate("(() => { const A = J.active; return { off_AU: A.off * KPC * 1000 * 206265, vIns: A.vIns * KMS, nodes: nodeAll().map(n => [+(n.t * UNIT_S / 3.156e13).toFixed(3), n.dv.map(x => +x.toFixed(3)), n.jArr ? 'arr' : n.corr ? 'corr' : '']) }; })()"), flush=True)
        await pg.evaluate("""(() => { window.__rt = []; const f = jArrRetime; window.jArrRetime = function (nd) { const t0 = nd.t, A = J.active, C = SAT_CFG, k = A && A.k;
          const info = { ft: flightTime, exec: nd.exec, star: k != null && isStar(k), bsys: C && C.bsys ? C.bsys[k] : null };
          if (C && k != null) { const q = bodyAtNow(k, new Float64Array(6)), w = jInert(trajState(), new Float64Array(6)); info.r_pc = Math.hypot(w[0]-q[0], w[1]-q[1], w[2]-q[2]) * KPC * 1000; }
          f(nd); info.moved_h = (nd.t - t0) * UNIT_S / 3600; if (window.__rt.length < 4000 && info.r_pc < 0.4) window.__rt.push(info); }; })()""")
        await pg.evaluate("nodeExecute(true)")
        await pg.wait_for_function("node && node.jArr && node.armed", timeout=900000, polling=200)
        print('retime calls:', await pg.evaluate("(() => { const R = window.__rt; return { n: R.length, first: R.slice(0, 3), last: R.slice(-3), moved: R.filter(x => x.moved_h).slice(0, 5) }; })()"), flush=True)
        print('arrival armed:', await pg.evaluate("({ jArrR_AU: node.jArrR * KPC * 1000 * 206265, by: node.armedBy, dv: Math.hypot(...node.dv), tBurn_h: (node.t - flightTime) * UNIT_S / 3600 })"), 'ship now:', await pg.evaluate(KEP), flush=True)
        await pg.wait_for_function("!node && !nodeQ.length", timeout=900000, polling=500); await pg.wait_for_timeout(1500)
        print('after:', await pg.evaluate(KEP), flush=True)
        await b.close()
asyncio.run(main())
