"""v167.24: the glow in the relativistic view on the graphics card. From the Sun's place, the ship moving towards the centre at a given
speed (km/s, at rest in the galaxy), looking at the centre (or along +/- the motion's side): which glow draws it, PNGs of the glow,
and the WebGL glow against the CPU's. Usage: v167_24_rel.py <port> <prefix> [speeds...]"""
import asyncio, sys, base64, os
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PNG = """(() => { const I = glowImage(), c = document.createElement('canvas'); c.width = I.w; c.height = I.h; const g = c.getContext('2d'), im = g.createImageData(I.w, I.h);
  for (let i = 0; i < I.data.length; i += 4) { const a = I.data[i + 3] / 255; im.data[i] = I.data[i] * a; im.data[i + 1] = I.data[i + 1] * a; im.data[i + 2] = I.data[i + 2] * a; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL('image/png').slice(22); })()"""
PLACE = """((v, look) => { const x0 = ship.x, y0 = ship.y, n = Math.hypot(x0, y0), ex = -x0 / n, ey = -y0 / n, s = v / KMS;
  ship.vx = Omega * ship.y + ex * s; ship.vy = -Omega * ship.x + ey * s; ship.vz = 0; shipJumps++; setSas('off');
  const c = Math.cos(look), si = Math.sin(look), f = [ex * c - ey * si, ex * si + ey * c, 0], u = [0, 0, 1], r = [f[1] * u[2] - f[2] * u[1], f[2] * u[0] - f[0] * u[2], f[0] * u[1] - f[1] * u[0]];
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: 0, uy: 0, uz: 1, rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; })"""
ST = "[GLG.usedDrawn, REL.on, +REL.b.toFixed(4), glowImage().w, +(Math.hypot(ship.vx - Omega * ship.y, ship.vy + Omega * ship.x) * KMS).toFixed(0), NEB.nDrawn]"
async def main():
    port, pre = sys.argv[1], sys.argv[2]; sp = [float(x) for x in sys.argv[3:]] or [600, 1100, 30000]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: print('console:', m.text[:200]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text else None)
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; setWarp(WARP_ONE)")
        look = float(os.environ.get('LOOK', '0'))
        if os.environ.get('RK'): await pg.evaluate(f"(() => {{ const k = {os.environ['RK']} / KPC / Math.hypot(ship.x, ship.y); ship.x *= k; ship.y *= k; shipJumps++; }})()"); await pg.wait_for_timeout(15000)
        for v in sp:
            for gpu in ([1, 0] if not os.environ.get('GPUONLY') else [1]):
                await pg.evaluate(f"GLG.want = {'true' if gpu else 'false'}; ({PLACE})({v}, {look})"); await pg.wait_for_timeout(int(os.environ.get('WAIT', '12000')))
                await pg.evaluate(f"({PLACE})({v}, {look})"); await pg.wait_for_timeout(4000)
                print(v, 'gpu' if gpu else 'cpu', await pg.evaluate(ST), flush=True)
                open(f'/tmp/{pre}_{int(v)}_{"gpu" if gpu else "cpu"}.png', 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
