"""v167.25: the user's crash (engines fired north, over 1,000 km/s, 1 Gyr/s, looking back at the Milky Way): in the relativistic view
on the graphics card (v167.24) the nebulae were never culled for size (their box's 2 px margin counted), so from hundreds of kpc to
Mpc all three were marched as impostors every frame (1-2 s frames headless). Checks: far above the disc at 1,100 km/s looking at the
centre the nebulae are not drawn and the frames are as quick as with them off; near the Eagle at 1,500 km/s still drawn (v167_18_test)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PLACE = """((z, v) => { ship.x = 8.2 / KPC * 0.3; ship.y = 0; ship.z = z / KPC; ship.vx = Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = v / KMS; shipJumps++; setSas('off');
  const n = Math.hypot(ship.x, ship.y, ship.z), F = [-ship.x / n, -ship.y / n, -ship.z / n], u0 = [1, 0, 0], d = F[0], u1 = u0.map((x, i) => x - d * F[i]), un = Math.hypot(...u1), U = u1.map(x => x / un), R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
  Object.assign(ship, { fx: F[0], fy: F[1], fz: F[2], ux: U[0], uy: U[1], uz: U[2], rx: R[0], ry: R[1], rz: R[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; relUpdate(); glowAtt = null; })"""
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
        await pg.evaluate("setView('pilot'); GLD.qFix = 2; NEB.qFix = 2; window._S = []; const D = glgDraw; glgDraw = function () { const t = performance.now(); const r = D.apply(this, arguments); _S.push(performance.now() - t); return r; }")
        for z in [300, 2000]:
            out = []
            for on in [1, 0]:
                await pg.evaluate(f"NEB.on = {'true' if on else 'false'}; ({PLACE})({z}, 1100)"); await pg.wait_for_timeout(8000)
                await pg.evaluate("_S.length = 0; setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(8000)
                out.append(await pg.evaluate("(() => { const a = _S.slice().sort((x, y) => x - y); return [GLG.usedDrawn, REL.on, NEB.nDrawn, a.length, +a[a.length >> 1].toFixed(0)]; })()"))
                await pg.evaluate("setWarp(WARP_ONE)")
            check(f'v167.25: {z} kpc above the disc at 1,100 km/s (WebGL glow, REL), warping, looking at the centre: no nebula drawn, frames as quick as with the nebulae off (within 2x + 30 ms)',
                  out[0][0] and out[0][1] and out[0][2] == 0 and out[0][4] < 2 * out[1][4] + 30, out)
        await pg.evaluate("NEB.on = true")
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
