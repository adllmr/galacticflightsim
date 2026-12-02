"""v167.23: the local dust after a nebula start then the Sun's (the user: sometimes lost). The live dust's march summed, its state, after
each start in turn. Usage: v167_23_dust.py <port> [starts...]"""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
DSUM = """(() => { if (!GLD.fb || !GLD.t0) return null; const gl = GLG.gl, a = new Float32Array(GLD.w * GLD.h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, GLD.fb); gl.readBuffer(gl.COLOR_ATTACHMENT0);
  gl.readPixels(0, 0, GLD.w, GLD.h, gl.RGBA, gl.FLOAT, a); gl.bindFramebuffer(gl.FRAMEBUFFER, null); let s = 0; for (const v of a) s += v; return +(s / a.length).toFixed(5); })()"""
ST = "[GLD.ok, !!GLD.cN, !!GLD.tl, GLG.ok, NEB.ok, dustReady, glgDustWanted(), GLG.lost || false, GLG.fresh || 0, skyGlow.maps.length, +(Math.hypot(ship.x, ship.y) * KPC).toFixed(3)]"
async def main():
    port = sys.argv[1]; starts = sys.argv[2:] or ['sun', 'neb:orion', 'sun', 'neb:eagle', 'sun', 'neb:horsehead', 'sun']
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        pg.on('console', lambda m: print('console:', m.text[:200]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text else None)
        pg.on('pageerror', lambda e: print('pageerror', str(e)[:300]))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("GLD.qFix = 4; NEB.qFix = 4")
        for st in starts:
            await pg.evaluate(f"openMenu(); selectLP('{st}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
            await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4")
            if st.startswith('neb:'):   # (a while there: warping, turning)
                await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(15000); await pg.evaluate("setWarp(WARP_ONE); ship.wy = 0.3"); await pg.wait_for_timeout(8000); await pg.evaluate("ship.wy = 0")
            await pg.wait_for_timeout(12000)
            print(st, await pg.evaluate(ST), await pg.evaluate(DSUM), flush=True)
        await b.close()
asyncio.run(main())
