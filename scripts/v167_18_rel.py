"""v167.18 diag: the Eagle from its start, at rest (WebGL glow) and moving at ~1,000 km/s and ~0.05 c towards it (CPU glow + nebulae)."""
import asyncio, sys, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PNG = """(() => { const I = glowImage(), c = document.createElement('canvas'); c.width = I.w; c.height = I.h; const g = c.getContext('2d'), im = g.createImageData(I.w, I.h);
  for (let i = 0; i < I.data.length; i += 4) { const a = I.data[i + 3] / 255; im.data[i] = I.data[i] * a; im.data[i + 1] = I.data[i + 1] * a; im.data[i + 2] = I.data[i + 2] * a; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL('image/png').slice(22); })()"""
import base64
async def png(pg, path): open(path, 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
SHOT = """(() => { const I = glowImage(), w = I.w, h = I.h, d = I.data; let s = [0, 0, 0], n = 0, c = [0, 0, 0], m = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const o = 4 * (y * w + x), a = d[o + 3] / 255; for (let k = 0; k < 3; k++) s[k] += d[o + k] * a; n++;
    if (Math.abs(x - w / 2) < w * 0.08 && Math.abs(y - h / 2) < h * 0.08) { for (let k = 0; k < 3; k++) c[k] += d[o + k] * a; m++; } }
  return { gl: GLG.usedDrawn, rel: REL.on, b: +REL.b.toFixed(4), w, h, all: s.map(v => +(v / n).toFixed(1)), mid: c.map(v => +(v / m).toFixed(1)), cpuNeb: NEB.cpuDrawn || 0, nDrawn: NEB.nDrawn }; })()"""
async def main():
    key = sys.argv[1] if len(sys.argv) > 1 else 'eagle'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:200]) if 'unavailable' in m.text or 'error' in m.text.lower() else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate(f"openMenu(); selectLP('neb:{key}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 2; paused = true")
        await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(8000)
        print('rest', await pg.evaluate(SHOT), flush=True)
        await png(pg, f'/tmp/claude-0/rel_{key}_0.png')
        for kms in [1000, 15000]:
            await pg.evaluate(f"""(() => {{ const v = {kms} / KMS; ship.vx += v * ship.fx; ship.vy += v * ship.fy; ship.vz += v * ship.fz; shipJumps++; relUpdate(); glowAtt = null; }})()""")
            await pg.wait_for_timeout(12000)
            print(kms, await pg.evaluate(SHOT), flush=True)
            await png(pg, f'/tmp/claude-0/rel_{key}_{kms}.png')
        print('errors', errs[:10])
        await b.close()
asyncio.run(main())
