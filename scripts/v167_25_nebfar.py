"""v167.25: a nebula's cost from far (Orion, D pc away, zoomed so it is a few pixels), warping at 1 Myr/s: the glow's GPU time
(glgDraw waits for it) with the nebulae on and off. Usage: v167_25_nebfar.py <port> D:zoom ... (env REL=1: 1,100 km/s across)"""
import asyncio, sys, os
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port = sys.argv[1]; cases = [tuple(float(y) for y in x.split(':')) for x in sys.argv[2:]]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 2; NEB.qFix = 2; window._S = []; const D = glgDraw; glgDraw = function () { const t = performance.now(); const r = D.apply(this, arguments); _S.push(performance.now() - t); return r; }")
        await pg.evaluate("""(() => { const gl = GLG.gl, P = Object.getPrototypeOf(gl), dA = P.drawArrays, uP = P.useProgram, px = new Uint8Array(4); let cur = null; window._P = {};
          P.useProgram = function (p) { cur = p; return uP.apply(this, arguments); };
          P.drawArrays = function () { const t = performance.now(); const r = dA.apply(this, arguments); if (window._sync) { this.readPixels(0, 0, 1, 1, this.RGBA, this.UNSIGNED_BYTE, px); const n = cur === NEB.P ? 'march' : cur === (NEB.CP && NEB.CP.P) ? 'copy' : cur === GLG.P ? 'glow' : cur === GLD.P ? 'dust' : 'other'; (_P[n] = _P[n] || [0, 0]); _P[n][0]++; _P[n][1] += performance.now() - t; } return r; }; })()""")
        for D, z in cases:
            for on in [1, 0]:
                v = 1100 if os.environ.get('REL') else 0
                await pg.evaluate(f"""(() => {{ NEB.on = {'true' if on else 'false'}; const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {{}}), c = F.c, n = Math.hypot(c[0], c[1], c[2]);
                  const f = [c[0] / n, c[1] / n, c[2] / n]; ship.x = c[0] - f[0] * {D} * PC; ship.y = c[1] - f[1] * {D} * PC; ship.z = c[2] - f[2] * {D} * PC;
                  ship.vx = Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = {v} / KMS; shipJumps++; setSas('off');
                  const u0 = [0, 0, 1], d = f[2], u1 = u0.map((x, i) => x - d * f[i]), un = Math.hypot(...u1), U = u1.map(x => x / un), R = [f[1] * U[2] - f[2] * U[1], f[2] * U[0] - f[0] * U[2], f[0] * U[1] - f[1] * U[0]];
                  Object.assign(ship, {{ fx: f[0], fy: f[1], fz: f[2], ux: U[0], uy: U[1], uz: U[2], rx: R[0], ry: R[1], rz: R[2], wy: 0, wp: 0, wr: 0 }}); pilotZoom = {z}; relUpdate(); glowAtt = null; }})()""")
                await pg.wait_for_timeout(10000); await pg.evaluate("_S.length = 0; setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(8000)
                await pg.evaluate("_P = {}; _sync = true"); await pg.wait_for_timeout(5000); print('  passes (count, ms)', await pg.evaluate("_sync = false, Object.fromEntries(Object.entries(_P).map(([k, v]) => [k, [v[0], Math.round(v[1])]]))"), flush=True)
                r = await pg.evaluate("(() => { const a = _S.slice().sort((x, y) => x - y); return [a.length, +a[a.length >> 1].toFixed(0), +a[a.length - 1].toFixed(0), NEB.nDrawn, REL.on, NEB.w]; })()")
                await pg.evaluate("setWarp(WARP_ONE)"); print(D, z, 'neb' if on else 'off', r, flush=True)
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
