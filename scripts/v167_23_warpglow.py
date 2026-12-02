"""v167.23: the glow from above the disc (as the user's screenshot: R 55.7 kpc, z +49.8 kpc, looking at the centre) at rest and while
warping: which glow draws it (WebGL / CPU), the sheet's weight and levels, saved as PNGs. Usage: v167_23_warpglow.py <port> <prefix> [R kpc, z kpc]"""
import asyncio, sys, base64
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PNG = """(() => { const I = glowImage(), c = document.createElement('canvas'); c.width = I.w; c.height = I.h; const g = c.getContext('2d'), im = g.createImageData(I.w, I.h);
  for (let i = 0; i < I.data.length; i += 4) { const a = I.data[i + 3] / 255; im.data[i] = I.data[i] * a; im.data[i + 1] = I.data[i + 1] * a; im.data[i + 2] = I.data[i + 2] * a; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL('image/png').slice(22); })()"""
PLACE = """(() => { const R = (+(window.PR ?? 55.68)) / KPC, ph = 102.5 * Math.PI / 180, z = (+(window.PZ ?? 49.75)) / KPC; ship.x = R * Math.cos(ph); ship.y = R * Math.sin(ph); ship.z = z; ship.vx = Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0; shipJumps++; setSas('off');
  const n = Math.hypot(ship.x, ship.y, ship.z), f = [-ship.x / n, -ship.y / n, -ship.z / n], up = [0, 0, 1], d = f[2], u0 = up.map((x, i) => x - d * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = (+(window.PZOOM ?? 1.5)); })()"""
ST = "[GLG.usedDrawn, REL.on, +sheetWt().toFixed(2), SHEET.have, !!SHEET.zb, SHEET.lv.map(L => !!L.img).join(''), skyGlow.stale, WARP_NAMES[warpIdx] || warpIdx, +(flightTime * MYR).toFixed(1), NEB.act ? NEB.act.length : null, NEB.w, typeof GLOW_COLS !== 'undefined' ? GLOW_COLS : null]"
async def main():
    port, pre = sys.argv[1], sys.argv[2]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        pg.on('console', lambda m: print('console:', m.text[:200]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text else None)
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4")
        if __import__('os').environ.get('JS'): await pg.evaluate(__import__('os').environ['JS'])
        if len(sys.argv) > 3: await pg.evaluate(f'window.PR = {sys.argv[3]}; window.PZ = {sys.argv[4]}; window.PZOOM = {sys.argv[5] if len(sys.argv) > 5 else 1.5}')
        await pg.evaluate(PLACE); await pg.wait_for_timeout(int(__import__("os").environ.get("WAITR", "20000")))
        print('rest', await pg.evaluate(ST), flush=True)
        open(f'/tmp/{pre}_rest.png', 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
        if __import__('os').environ.get('REST'): await b.close(); return
        for lvl in ['1e6', '1e7']:
            await pg.evaluate(f"setWarp(WARP_LEVELS.indexOf({lvl} * YR))")
            for i in range(3):
                await pg.wait_for_timeout(5000); print('warp', lvl, await pg.evaluate(ST), flush=True)
            await pg.evaluate(PLACE)   # (back above the centre, still warping)
            await pg.wait_for_timeout(4000); print('warp+place', lvl, await pg.evaluate(ST), flush=True)
            open(f'/tmp/{pre}_warp{lvl}.png', 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
        await b.close()
asyncio.run(main())
