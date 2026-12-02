"""v167.57: zooming in on Saturn past ~20x: the new zoom drawn at once (the focal length in the kept image's test), and the sharp image
made a band at a time (no frame waits ~1 s for it)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('pld:5'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(800)
        await pg.evaluate("setView('pilot'); setSas('kill'); setWarp(0); const q = PLF.list.find(q => q.p.name === 'Saturn'); setNose(q.D.slice()); pilotZoom = 25"); await pg.wait_for_timeout(1500)
        await pg.wait_for_function("PRDS.full", timeout=60000, polling=200)
        # frame times while zooming in steps, then still
        r = await pg.evaluate("""new Promise(res => { const T = [], Z = []; let last = performance.now(), n = 0, f0 = 0; const zs = [28, 32, 36, 40];
          function tick(t) { T.push(t - last); last = t; n++; if (n % 6 === 0 && zs.length) { pilotZoom = zs.shift(); f0 = n; }
            if (n === f0 + 2 && n < 30) Z.push(Math.abs(PRDS.f - pilotFocal()) / pilotFocal());
            if (n < 140) requestAnimationFrame(tick); else res([T.slice(1), Z, PRDS.full, Math.abs(PRDS.f - pilotFocal()) / pilotFocal()]); }
          requestAnimationFrame(tick); })""")
        fr, zl = r[0], r[1]
        check('each zoom step drawn within two frames (the kept image at the new focal length)', all(x < 1e-3 for x in zl) and len(zl) >= 3, zl)
        check('the sharp image made again after the zoom, at the final zoom', r[2] and r[3] < 1e-3, r[2:])
        srt = sorted(fr)
        check("no frame waits for the sharp image (headless: the slowest frame under 450 ms)", srt[-1] < 450, [round(srt[len(srt)//2]), round(srt[-1])])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
