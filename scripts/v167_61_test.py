"""v167.61: the planets steady at Sun-Earth L2 after big changes (the rounding filter no longer swings); the map in Ecliptic by itself in a
planetary system; the orbits drawn over a planet's disc on its near side; smooth orbit curves (no errors)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
JERK = """new Promise(res => { const S = {}; let n = 0; function tick() { for (const q of PLF.list) { if (!q.p.ss) continue; const d = Math.hypot(...q.D); (S[q.p.name] = S[q.p.name] || []).push(q.D.map(x => x / d)); } if (++n < 40) requestAnimationFrame(tick); else {
  let m = 0; for (const k in S) { const A = S[k]; for (let i = 2; i < A.length; i++) m = Math.max(m, Math.hypot(...[0,1,2].map(c => A[i][c] - 2 * A[i-1][c] + A[i-2][c]))); } res(m); } } requestAnimationFrame(tick); })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('pll:2:2'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        await pg.evaluate("setView('pilot'); HIB.on = false; resumeClock(); setWarp(4)"); await pg.wait_for_timeout(2500)   # (1 day/s: big frame-to-frame changes, the filter snapping)
        await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(1500)
        j = await pg.evaluate(JERK)
        check("at Sun-Earth L2, 1 s/s after warping: the planets' directions steady (frame-to-frame kinks under 1e-5 rad; v167.60 ~1e-3)", j < 1e-5, j)
        await pg.evaluate("openMenu(); selectLP('earth'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[ECL.mode, ECL.act]")
        check('low Earth orbit: the map in Ecliptic by itself', r[0] == 'ecl' and r[1], r)
        n = await pg.evaluate("""new Promise(res => { const o = plFrontOrbits; let c = 0; plFrontOrbits = () => { if (PLDISC.some(D => D.r >= 1.5)) c++; return o(); }; setTimeout(() => { plFrontOrbits = o; res(c); }, 1000); })""")
        # the orbit over the Earth's disc: some cyan pixels inside it
        px = await pg.evaluate("""(() => { const q = PLF.list.find(q => q.p.name === 'Earth'), R = q.p.R / AU_KM * AU_U() * scale, c = toScreen(q.P[0], q.P[1], theta, q.P[2]), g = ctx.getImageData(0, 0, canvas.width, canvas.height).data, d = dpr; let n = 0, m = 0;
          for (let y = c[1] - R; y < c[1] + R; y += 2) for (let x = c[0] - R; x < c[0] + R; x += 2) { if (Math.hypot(x - c[0], y - c[1]) > 0.9 * R) continue; const i = 4 * (Math.round(y * d) * canvas.width + Math.round(x * d)); m++; if (g[i] < 90 && g[i + 1] > 200 && g[i + 2] > 200) n++; } return [n, m, Math.round(R)]; })()""")
        check("the ship's orbit drawn over the Earth's disc on its near side (cyan pixels on the disc)", n > 10 and px[0] > 5, [n, px])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
