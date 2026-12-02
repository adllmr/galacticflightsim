"""v167.18 diag: lose and restore the WebGL context near M16, relaunch at the Sun, report the live dust's state."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else '8765'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200])); pg.on('pageerror', lambda e: msgs.append('ERR ' + str(e)[:300]))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 3; paused = true")
        await pg.wait_for_timeout(4000)
        st = "(() => ({ dsum: (() => { if (!GLD.fb || !GLD.t0) return null; const gl = GLG.gl, a = new Float32Array(GLD.w * GLD.h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, GLD.fb); gl.readBuffer(gl.COLOR_ATTACHMENT0); gl.readPixels(0, 0, GLD.w, GLD.h, gl.RGBA, gl.FLOAT, a); gl.bindFramebuffer(gl.FRAMEBUFFER, null); let s = 0; for (const v of a) s += v; return +(s / a.length).toFixed(5); })(), fresh: GLG.fresh || 0, glg: GLG.ok, lost: !!GLG.lost, gld: GLD.ok, cN: !!GLD.cN, marches: GLD.marches || 0, neb: NEB.ok, nebR: NEB.renders || 0 }))()"
        S0 = await pg.evaluate("JSON.stringify({x: ship.x, y: ship.y, z: ship.z, fx: ship.fx, fy: ship.fy, fz: ship.fz, rx: ship.rx, ry: ship.ry, rz: ship.rz, ux: ship.ux, uy: ship.uy, uz: ship.uz})")
        print('start', await pg.evaluate(st), flush=True)
        # near M16
        await pg.evaluate("""(() => { const nb = nebBuild().find(n => n.d.key === 'eagle'), F = nebFrame(nb, {}), c = F.c, p = [0, 1, 2].map(i => c[i] - 6 * PC * F.W[i]);
          ship.x = p[0]; ship.y = p[1]; ship.z = p[2]; shipJumps++; const f = F.W.slice(), u = F.N.slice(), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
          Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2] }); pilotZoom = 1; })()""")
        await pg.wait_for_timeout(15000)
        print('M16', await pg.evaluate(st), flush=True)
        await pg.evaluate("window._lc = GLG.gl.getExtension('WEBGL_lose_context'); _lc.loseContext()")
        await pg.wait_for_timeout(3000)
        print('lost', await pg.evaluate(st), flush=True)
        if 'norestore' not in sys.argv: await pg.evaluate("_lc.restoreContext()")
        await pg.wait_for_timeout(5000)
        print('restored', await pg.evaluate(st), flush=True)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); paused = true; Object.assign(ship, JSON.parse(" + repr(S0) + ")); pilotZoom = 1; shipJumps++"); await pg.wait_for_timeout(8000)
        print('relaunched', await pg.evaluate(st), flush=True)
        import collections; c = collections.Counter(m[:160] for m in msgs if 'warn' in m or 'error' in m or 'ERR' in m); print('\n'.join(f'{n} x {k}' for k, n in c.most_common(40)))
        await b.close()
asyncio.run(main())
