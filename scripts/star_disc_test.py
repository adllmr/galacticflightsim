"""A close star's disc by its true outline (v137): round Vega (0.23 AU out, 2.9 degrees across), looking 0 and 38 degrees off it, the
disc drawn is the ellipse the view's projection makes of its cone (semi-axes along and across the line from the middle of the view:
f sin a cos a / (cos(t+a) cos(t-a)) and f sin a / sqrt(cos(t+a) cos(t-a))), not a circle of f alpha; its marker ring follows it."""
import asyncio, sys, math
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Vega')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("paused = true")
        for ang in [0, 38]:
            await pg.evaluate(f"""(() => {{ const k = SAT_CFG.sun + 1 + {j}; const o = starPosRot(k, flightTime, new Float64Array(6)); let v = [o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]; const n = Math.hypot(...v); v = v.map(x => x / n);
              const a = {ang} * Math.PI / 180; let p = [-v[1], v[0], 0]; const pn = Math.hypot(...p); p = p.map(x => x / pn); setNose(v.map((x, i) => Math.cos(a) * x + Math.sin(a) * p[i])); }})()""")
            await pg.wait_for_timeout(500)
            r = await pg.evaluate(f"""(() => {{ const k = SAT_CFG.sun + 1 + {j}, fit = discFit.get(k), f = pilotFocal(), o = starPosRot(k, flightTime, new Float64Array(6)), d = Math.hypot(o[0] - ship.x, o[1] - ship.y, o[2] - ship.z);
              const al = Math.asin(starObjs()[{j}].a / KPC / d); if (!fit) return null;
              const [Cx, Cy, Ax, Ay, Bx, By] = fit, A = Math.hypot(Ax, Ay), B = Math.hypot(Bx, By);
              return {{ f, al, axes: [Math.max(A, B), Math.min(A, B)], th: Math.atan(Math.hypot(Cx - W / 2, Cy - H / 2) / f), REL: REL.on }}; }})()""")
            if not r: check(f'{ang} deg off: a fitted disc', False, r); continue
            t, a, f = math.radians(ang), r['al'], r['f']; cc = math.cos(t + a) * math.cos(t - a)
            want = [f * math.sin(a) * math.cos(a) / cc, f * math.sin(a) / math.sqrt(cc)]
            ok = abs(r['axes'][0] / want[0] - 1) < 0.01 and abs(r['axes'][1] / want[1] - 1) < 0.01
            check(f'{ang} deg off the middle: the disc is the projected cone (axes {want[0]:.1f}, {want[1]:.1f} px)', ok, r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
