"""v167.24: the user's blocky glow: 1 AU round the Sun (earth start), Sgr A* in orbit, Balanced, Execute all, 1 Myr/s while cruising;
logs which glow draws (WebGL / CPU, REL), the ship's speed, and saves the glow as PNGs. Usage: v167_24_sgra.py <port> <prefix> [secs]"""
import asyncio, sys, base64, os
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(__file__))
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PNG = """(() => { const I = glowImage(), c = document.createElement('canvas'); c.width = I.w; c.height = I.h; const g = c.getContext('2d'), im = g.createImageData(I.w, I.h);
  for (let i = 0; i < I.data.length; i += 4) { const a = I.data[i + 3] / 255; im.data[i] = I.data[i] * a; im.data[i + 1] = I.data[i + 1] * a; im.data[i + 2] = I.data[i + 2] * a; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL('image/png').slice(22); })()"""
ST = """[GLG.usedDrawn, REL.on, +(REL.b || 0).toFixed(4), WARP_NAMES[warpEff], warpWhy, +(flightTime * MYR).toFixed(2), +(Math.hypot(ship.x, ship.y, ship.z) * KPC).toFixed(2), +(ship.z * KPC * 1000).toFixed(0),
  +(Math.hypot(ship.vx, ship.vy, ship.vz) * KMS).toFixed(0), +sheetWt().toFixed(2), skyGlow.stale, typeof GLOW_COLS !== 'undefined' ? GLOW_COLS : null, glowImage().w, glowImage().h, node ? node.exec : null]"""
async def main():
    port, pre = sys.argv[1], sys.argv[2]; secs = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        pg.on('console', lambda m: print('console:', m.text[:200]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text else None)
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("GLD.qFix = 4; NEB.qFix = 4")
        await pg.evaluate("setView('map'); setTarget(sgraBody(), true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
        await pg.wait_for_function("J.pruned && J.routes.some(r => r.name.startsWith('Balanced') && r.ok)", timeout=500000, polling=500)
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name.startsWith('Balanced')); jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
        await pg.evaluate("jOpen(false); nodeOpen(false); setView('pilot'); nodeExecute(true)")
        await pg.wait_for_function("warpWhy === 'cruise'", timeout=600000, polling=500)
        await pg.evaluate("GLG.want = true; GLD.qFix = 4; NEB.qFix = 4"); await pg.wait_for_timeout(8000)
        print('cruise', await pg.evaluate(ST), flush=True)
        open(f'/tmp/{pre}_cruise.png', 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
        await pg.evaluate("warpArrow(WARP_LEVELS.indexOf(1e6 * YR) - warpIdx)")
        for i in range(secs // 5):
            await pg.wait_for_timeout(5000); print(i, await pg.evaluate(ST), flush=True)
            if i % 3 == 2: open(f'/tmp/{pre}_w{i}.png', 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
        await b.close()
asyncio.run(main())
