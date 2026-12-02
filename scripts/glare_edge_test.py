"""A close star's glare as it comes into view (v141): round Vega (2.9 degrees across), the view turned so Vega is 90 down to 3 degrees
off its middle, the star's own contribution to the screen's brightness (drawn, less not drawn) grows smoothly from nothing as it comes in
(no step over 4 of 255 between 3-degree steps) and is nothing while it is well out of view (70 degrees off and more). v140 flashed at
84 degrees (+49: the disc's outline, crossing the pilot's side plane, filled the screen) and brought the bloom in at once at the edge."""
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Vega')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        await pg.evaluate("paused = true; setSas('off'); window.__sd = starDiscTrue; window.__off = false; starDiscTrue = function (...a) { return window.__off ? true : window.__sd.apply(this, a); }; window.__sdr = starDisc; starDisc = function (...a) { if (!window.__off) return window.__sdr.apply(this, a); }; 0;")
        await pg.wait_for_timeout(4000)                                    # (v144: the sky's background map settled first)
        out = []
        for ang in [96, 93] + list(range(90, 0, -3)):
            v = await pg.evaluate(f"""async () => {{ const k = SAT_CFG.sun + 1 + {j}; const o = starPosRot(k, flightTime, new Float64Array(6)); let v = [o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]; const n = Math.hypot(...v); v = v.map(x => x / n);
              const a = {ang} * Math.PI / 180; let p = [-v[1], v[0], 0]; const pn = Math.hypot(...p); p = p.map(x => x / pn); setNose(v.map((x, i) => Math.cos(a) * x + Math.sin(a) * p[i]));
              const m = async (off) => {{ window.__off = off; for (let i = 0; i < 5; i++) await new Promise(r => requestAnimationFrame(r)); const d = ctx.getImageData(0, 0, W, H).data; let s = 0; for (let q = 0; q < d.length; q += 64) s += d[q] + d[q + 1] + d[q + 2]; return s / (d.length / 64) / 3; }};
              const a1 = await m(true), on = await m(false), a2 = await m(true); window.__off = false; return on - 0.5 * (a1 + a2); }}""")
            out.append((ang, round(v, 2)))
        out = out[2:]                                                      # (two to settle the sky after the first turn)
        far = max(v for a, v in out if a >= 70); steps = max(abs(out[i + 1][1] - out[i][1]) for i in range(len(out) - 1))
        check('well out of view (70 deg off and more): no glare on the screen', far < 1.5, out[:8])
        check('coming into view: its glare grows smoothly (no step over 4)', steps < 4 and out[-1][1] > 1, out)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
