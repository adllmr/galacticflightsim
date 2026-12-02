import asyncio, json, numpy as np
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
JS = """((real, dx) => { const F = dustFrameAt(flightTime); dustFrameSet(real ? F : null);
  const w = 360, h = 180, S = sunState(); const px = S.x + dx[0], py = S.y + dx[1], pz = S.z + dx[2];
  const r = dustNearMap(px, py, pz, w, h, a, 120, 60); const K = DUSTN_D.length, out = [];
  for (let k of [2, 4, 6]) { const m = new Float32Array(w*h); for (let i = 0; i < w*h; i++) m[i] = r.tau[i*K + k] / 1000; out.push(Array.from(m)); }
  dustFrameSet(F); return out; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.wait_for_function("dustReady", timeout=60000); await pg.evaluate("paused = true")
        res = {}
        import random; random.seed(3); pts = [[0,0,0]] + [[random.uniform(-30,30), random.uniform(-30,30), 0] for _ in range(7)]
        L = [('real%d' % i, True, d) for i, d in enumerate(pts)] + [('proc%d' % i, False, [d[0], d[1], 0]) for i, d in enumerate(pts)]
        for name, real, dx in L:
            res[name] = await pg.evaluate(JS + "(%s, %s)" % ('true' if real else 'false', json.dumps(dx)))
            print(name, 'done', flush=True)
        json.dump(res, open('skycmp2.json', 'w'))
        await b.close()
asyncio.run(main())
