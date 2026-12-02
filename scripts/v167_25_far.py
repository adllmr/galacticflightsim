"""v167.25: each WebGL pass's time (gl.finish after it) with the ship at rest far above the disc (kpc list), looking at the centre;
REL off (v = 0 at rest in the galaxy) unless REL=1 (1,100 km/s outward). Usage: v167_25_far.py <port> [z kpc ...]"""
import asyncio, sys, os
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
WRAP = """(() => { window._T = {}; const W = (n) => { const F = window[n]; window[n] = function () { const gl = GLG.gl, t = performance.now(); const r = F.apply(this, arguments); if (gl) gl.finish(); (_T[n] = _T[n] || []).push(performance.now() - t); return r; }; };
  ['glgDustMarch', 'glgRender', 'nebRender', 'glgDraw'].forEach(W);
  window._S = []; const D = window.glgDraw; window.glgDraw = function () { const t = performance.now(); const r = D.apply(this, arguments);
    if (window._S.length < 4000) _S.push([+(performance.now() - t).toFixed(0), NEB.nDrawn, NEB.w, NEB.h, !!NEB.pending, (NEB.act || []).length, NEB.lastNss, GLD.marches || 0, (NEB.lastBox || []).map(x => Math.round(x)).join(' ')]); return r; }; })()"""
async def main():
    port = sys.argv[1]; zs = [float(x) for x in sys.argv[2:]] or [1, 20, 200, 2000, 20000]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 2; NEB.qFix = 2")
        await pg.evaluate(WRAP)
        if os.environ.get('PZ'): await pg.evaluate(f"window.PZ = {os.environ['PZ']}")
        for z in zs:
            v = 1100 if os.environ.get('REL') else 0
            await pg.evaluate(f"""(() => {{ ship.x = 8.2 / KPC * 0.3; ship.y = 0; ship.z = {z} / KPC; ship.vx = Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = {v} / KMS; shipJumps++; setSas('off');
              const n = Math.hypot(ship.x, ship.y, ship.z), F = [-ship.x / n, -ship.y / n, -ship.z / n], u0 = [1, 0, 0], d = F[0], u1 = u0.map((x, i) => x - d * F[i]), un = Math.hypot(...u1), U = u1.map(x => x / un), R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
              Object.assign(ship, {{ fx: F[0], fy: F[1], fz: F[2], ux: U[0], uy: U[1], uz: U[2], rx: R[0], ry: R[1], rz: R[2], wy: 0, wp: 0, wr: 0 }}); pilotZoom = +(window.PZ || 1); relUpdate(); glowAtt = null; }})()""")
            await pg.evaluate("_S.length = 0"); await pg.wait_for_timeout(15000); print('S', await pg.evaluate("_S.slice(0, 60)"), flush=True); await pg.evaluate("_T = {}; setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(8000)
            r = await pg.evaluate("[GLG.usedDrawn, REL.on, Object.fromEntries(Object.entries(_T).map(([k, a]) => { a = a.slice().sort((x, y) => x - y); return [k, [a.length, +a[a.length >> 1].toFixed(1), +a[a.length - 1].toFixed(1)]]; }))]")
            await pg.evaluate("setWarp(WARP_ONE)")
            print(z, r, flush=True)
            for js in os.environ.get('SPLIT', '').split('|'):
                if not js: continue
                await pg.evaluate(js + "; glowAtt = null; _T = {}"); await pg.wait_for_timeout(8000)
                print('  ', js, await pg.evaluate("Object.fromEntries(Object.entries(_T).map(([k, a]) => { a = a.slice().sort((x, y) => x - y); return [k, [a.length, +a[a.length >> 1].toFixed(1)]]; }))"), flush=True)
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
