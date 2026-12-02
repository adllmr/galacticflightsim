"""v167.24: the relativistic view on the graphics card (the user: the glow blocky cruising to Sgr A* at ~940 km/s, where the CPU glow took
over): above ~900 km/s the WebGL glow still draws (aberrated, F^4, colour-shifted) at full resolution, close to the CPU glow's light;
the live dust marched along the lines of sight at rest."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PLACE = """((v) => { const x0 = ship.x, y0 = ship.y, n = Math.hypot(x0, y0), ex = -x0 / n, ey = -y0 / n, s = v / KMS;
  ship.vx = Omega * ship.y + ex * s; ship.vy = -Omega * ship.x + ey * s; ship.vz = 0; shipJumps++; setSas('off');
  const f = [ex, ey, 0], r = [ey, -ex, 0]; Object.assign(ship, { fx: f[0], fy: f[1], fz: 0, ux: 0, uy: 0, uz: 1, rx: r[0], ry: r[1], rz: 0, wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; relUpdate(); glowAtt = null; })"""
SUM = "(() => { const I = glowImage(); let s = 0; for (let i = 0; i < I.data.length; i += 4) s += I.data[i] + I.data[i + 1] + I.data[i + 2]; return [I.w, s / (I.w * I.h)]; })()"
res = []
def check(name, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else '8765'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; setWarp(WARP_ONE)")
        out = {}
        for v in [1100, 30000]:
            for gpu in [1, 0]:
                await pg.evaluate(f"GLG.want = {'true' if gpu else 'false'}; ({PLACE})({v})"); await pg.wait_for_timeout(12000)
                await pg.evaluate(f"({PLACE})({v})"); await pg.wait_for_timeout(4000)
                out[(v, gpu)] = await pg.evaluate("[GLG.usedDrawn, REL.on, +REL.b.toFixed(4), GLD.marches || 0]") + await pg.evaluate(SUM)
        print(out)
        for v in [1100, 30000]:
            g, c = out[(v, 1)], out[(v, 0)]
            check(f'v167.24: at {v} km/s (REL on) the WebGL glow draws at full resolution', g[0] and g[1] and g[4] == 800, g)
            check(f'v167.24: at {v} km/s its mean light within 35% of the CPU glow\'s', 0.65 < g[5] / c[5] < 1.35, [g[5], c[5]])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
