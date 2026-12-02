"""v166: A_V from the Sun to Sgr A* and to distant clusters (the procedural dust), for comparing builds. Usage: v166_av.py <port>"""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
NAMES = ['Westerlund 1', 'Westerlund 2', 'NGC 3603', 'RSGC1', 'Arches', 'Quintuplet', 'Stephenson 2', 'NGC 6791', 'Berkeley 17', 'NGC 2244', 'NGC 6611', 'NGC 6530']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.goto(f'http://localhost:{sys.argv[1]}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        r = await pg.evaluate("""((names) => { dustFrameSet(dustFrameAt(flightTime)); const st = sunState(), R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx, out = {};
          const av = (g) => { const d = Math.hypot(...g), v = [(-g[0] * sx + g[1] * tx) / d, (-g[0] * sy + g[1] * ty) / d, g[2] / d];
            let tau = 0; const N = Math.ceil(d * 100), L = d / KPC; for (let i = 0; i < N; i++) { const s0 = L * i / N, s1 = L * (i + 1) / N; tau += dustSeg(st.x + v[0] * s0, st.y + v[1] * s0, st.z + v[2] * s0, st.x + v[0] * s1, st.y + v[1] * s1, st.z + v[2] * s1, a); }
            return +(1.086 * tau).toFixed(2); };
          out['Sgr A*'] = av([SUN.R, 0, -SUN.z]);
          for (const nm of names) { const o = SAT_DATA.find(q => q.name === nm || (q.disp || '').startsWith(nm)); if (o) out[nm] = av(o.x); }
          return out; })""" + "(" + str(NAMES).replace("'", '"') + ")")
        print(r); await b.close()
asyncio.run(main())
