import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ST = """(() => { const O = nebOutPixels(); let s = [0,0,0,0], n = 0, mx = 0; if (O) for (let i = 0; i < O.a.length; i += 4) { for (let k = 0; k < 4; k++) s[k] += O.a[i + k]; mx = Math.max(mx, O.a[i]); n++; }
  const I = glowImage(); let g = 0; for (let i = 0; i < I.data.length; i += 4) g += I.data[i] * I.data[i + 3] / 255;
  return { E: +skyExpo.E.toExponential(3), mean: +skyExpo.mean.toExponential(3), nebMean: +nebSkyMean().toExponential(3), out: O && [O.w, O.h, s.map(v => +(v / n).toExponential(2)), +mx.toExponential(2)], glow: +(g / (I.data.length / 4)).toFixed(1), nDrawn: NEB.nDrawn, gl: GLG.usedDrawn, ss: !!(NEB.SS && NEB.SS.valid), ship: [ship.x, ship.y, ship.z].map(v => +v.toFixed(5)) }; })()"""
async def main():
    seq = sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        pg.on('pageerror', lambda e: print('pageerror:', str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        for key in seq:
            await pg.evaluate(f"openMenu(); selectLP('{key}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
            await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; paused = true")
            await pg.wait_for_timeout(3000); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(5000)
            print(key, await pg.evaluate(ST), flush=True)
        await b.close()
asyncio.run(main())
