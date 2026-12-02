"""v167.30: the live dust (lost after a nebula start in Safari: the nebulae's uploads left UNPACK_ALIGNMENT at 4, so a cube made again was rejected) made again after a failure (on launching) and when its setting is turned back on; Frame timings' dust line.
Headless with the WebGL glow (SwiftShader)."""
import asyncio
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
DSUM = """(() => { if (!GLD.fb || !GLD.t0) return null; const gl = GLG.gl, a = new Float32Array(GLD.w * GLD.h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, GLD.fb); gl.readBuffer(gl.COLOR_ATTACHMENT0);
  gl.readPixels(0, 0, GLD.w, GLD.h, gl.RGBA, gl.FLOAT, a); gl.bindFramebuffer(gl.FRAMEBUFFER, null); let s = 0; for (const v of a) s += v; return +(s / a.length).toFixed(5); })()"""
res = []
def check(name, ok, info=''): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        async def at_sun():
            await pg.evaluate("GLD.qFix = 4; openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000); await pg.evaluate("setView('pilot'); GLD.qFix = 4")
            await pg.wait_for_timeout(12000); return await pg.evaluate(DSUM)
        d0 = await at_sun()
        await pg.evaluate("gldErr('test'); GLD.ok = false"); await pg.wait_for_timeout(3000)
        st = await pg.evaluate("gldStatus()")
        check('a failed live dust shows in the status line, with its problem', 'FAILED' in st and 'test' in st, st)
        d1 = await at_sun()
        check('launching again makes it again: the same march', d0 is not None and d1 is not None and abs(d1 - d0) < 1e-4 * abs(d0), [d0, d1, await pg.evaluate("[GLD.ok, GLD.resets, GLD.resetWhy]")])
        await pg.evaluate("const c = $('liveDustCheckbox'); c.checked = false; c.dispatchEvent(new Event('change'))"); await pg.wait_for_timeout(2000)
        await pg.evaluate("const c = $('liveDustCheckbox'); c.checked = true; c.dispatchEvent(new Event('change'))"); await pg.wait_for_timeout(12000)
        d2 = await pg.evaluate(DSUM)
        check('turned off and on: made again, the same march', d2 is not None and abs(d2 - d0) < 1e-4 * abs(d0), [d2, await pg.evaluate("[GLD.ok, GLD.resets, GLD.resetWhy, gldStatus()]")])
        # (the user's case) after a nebula start (its maps and Orion's cloud uploaded), the live dust made again in the same context
        await pg.evaluate("NEB.qFix = 4; openMenu(); selectLP('neb:orion'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000); await pg.wait_for_timeout(15000)
        await at_sun(); await pg.evaluate("gldReset('test')"); await pg.wait_for_timeout(12000); d3 = await pg.evaluate(DSUM)
        check('after a nebula start, made again in the same context: the same march (v167.29: 1, no dust: the cube rejected)', d3 is not None and abs(d3 - d0) < 1e-4 * abs(d0), [d3, d0])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed')
asyncio.run(main())
