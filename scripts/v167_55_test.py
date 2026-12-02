"""v167.55: a planet's disc where its marker is when flying relativistically (aberration); Saturn's kept image: drawn again only when the
view changes, at the screen's pixels once still, and quick to reuse."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        await pg.evaluate("openMenu(); selectLP('pld:3'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1000)
        await pg.evaluate("""setView('pilot'); setSas('kill'); setWarp(0); const q = PLF.list.find(q => q.p.name === 'Mars'), d = Math.hypot(...q.D), u = q.D.map(x => x / d);
          const e = [u[1], -u[0], 0], n = Math.hypot(...e), v = 0.2 * 299792 / KMS; ship.vx += e[0] / n * v; ship.vy += e[1] / n * v; setNose([u[0] + 0.3 * e[0] / n, u[1] + 0.3 * e[1] / n, u[2]]);""")
        await pg.wait_for_timeout(2000)
        a = await pg.evaluate("""(() => { const q = PLF.list.find(q => q.p.name === 'Mars'), lens = bhLens(pilotFocal()), C = plAppC(q, lens), d = Math.hypot(...C), T = [0, 0, 0]; relApparent(q.D[0], q.D[1], q.D[2], lens, T, Math.hypot(...q.D));
          const raw = Math.acos(Math.min(1, (q.D[0] * T[0] + q.D[1] * T[1] + q.D[2] * T[2]) / Math.hypot(...q.D))), got = Math.acos(Math.min(1, (C[0] * T[0] + C[1] * T[1] + C[2] * T[2]) / d)); return [REL.on, raw * 180 / Math.PI, got * 180 / Math.PI]; })()""")
        check('at 0.2 c across the line to Mars: its disc drawn where it is seen (with its marker), not where it is at rest (~10 deg off)', a[0] and a[1] > 3 and a[2] < 0.01, a)
        await pg.evaluate("ship.vx = ship.vy = 0; openMenu(); selectLP('pl:5'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(800)
        await pg.evaluate("setView('pilot'); setSas('kill'); setWarp(0); const q = PLF.list.find(q => q.p.name === 'Saturn'); setNose(q.D.slice())"); await pg.wait_for_timeout(1500)
        try: await pg.wait_for_function("PRDS.full", timeout=40000, polling=250)
        except Exception: pass
        r = await pg.evaluate("""(() => { const q = PLF.list.find(q => q.p.name === 'Saturn'), f = pilotFocal(), S = ship, Rp = q.p.R / AU_KM * AU_U(), sx = q.S[0] - q.P[0], sy = q.S[1] - q.P[1], sz = q.S[2] - q.P[2], rS = Math.hypot(sx, sy, sz);
          const t0 = performance.now(); for (let k = 0; k < 10; k++) plRayDisc(q.p, q.D[0], q.D[1], q.D[2], Rp, sx / rS, sy / rS, sz / rS, f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz);
          return [PRDS.full, PRDS.w * PRDS.h, (performance.now() - t0) / 10]; })()""")
        check("Saturn held still: its image at the screen's pixels, kept (redrawing it costs under 2 ms)", r[0] and r[1] > 300000 and r[2] < 2, r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
