"""v166: the sky's surface brightness from the Sun (all the stars' light, dimmed by the dust: skyMap's `all`) in chosen directions, for
comparing builds and with measurements. Usage: v166_sky.py <port>. Prints, per direction (l, b in degrees), the light relative to the
mean over the sky, and the mean (skyMap's units)."""
import asyncio, sys, json
from playwright.async_api import async_playwright
DIRS = [(0, 0), (1, -3.9), (0, -6), (0, -10), (0, 10), (5, -5), (-5, -5), (30, 0), (60, 0), (90, 0), (120, 0), (180, 0), (240, 0), (300, 0), (330, 0), (180, -10), (0, -20), (0, -30), (90, 30), (0, 90)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.goto(f'http://localhost:{sys.argv[1]}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.wait_for_function("dustReady", timeout=60000); await pg.wait_for_timeout(3000)
        r = await pg.evaluate("""((dirs) => { if (typeof physicsParams === 'function') physicsParams(); dustFrameSet(dustFrameAt(flightTime));
          const W = 360, H = 180, st = sunState(), m = skyMap(ship.x, ship.y, ship.z, skyRMax(), a, W, H, 0, STAR_D0 * STAR_D0, skyExpo.mass || massInSphere(skyRMax(), a), [], skyUndrawn(skyMlimEff(sky2.mlim)));
          const A = m.all, R = Math.hypot(st.x, st.y), ex = st.x / R, ey = st.y / R, tx = -ey, ty = ex;
          let mean = 0, wsum = 0; for (let j = 0; j < H; j++) { const w = Math.cos(Math.PI / 2 - Math.PI * (j + 0.5) / H); for (let i = 0; i < W; i++) { mean += w * A[j * W + i]; wsum += w; } } mean /= wsum;
          const out = {};
          for (const [l, bb] of dirs) { const L = l * Math.PI / 180, B = bb * Math.PI / 180, d = [Math.cos(B) * (-Math.cos(L) * ex + Math.sin(L) * tx), Math.cos(B) * (-Math.cos(L) * ey + Math.sin(L) * ty), Math.sin(B)];
            let lon = Math.atan2(d[1], d[0]); if (lon < 0) lon += 2 * Math.PI; const lat = Math.asin(d[2]);
            const i = Math.min(W - 1, Math.floor(lon / (2 * Math.PI) * W)), j = Math.min(H - 1, Math.floor((Math.PI / 2 - lat) / Math.PI * H));
            out[l + ',' + bb] = +(A[j * W + i] / mean).toFixed(3); }
          return { mean, out }; })""" + "(" + json.dumps(DIRS) + ")")
        print(json.dumps(r))
        # against Gaia DR3's summed starlight (data/gaia_isl_v166.json): the rms of the log ratio after the best common scale
        import math, os
        G = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'gaia_isl_v166.json')))['all']
        d = [math.log10(r['out'][k] / G[k]) for k in G if k in r['out']]; c = sum(d) / len(d)
        print('vs Gaia DR3: rms', round((sum((x - c) ** 2 for x in d) / len(d)) ** 0.5, 3), 'dex'); await b.close()
asyncio.run(main())
