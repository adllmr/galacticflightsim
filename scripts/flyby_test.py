"""Fast flybys (v123 bug): from the Sun's neighbourhood, Aldebaran targeted and the frame, a burn 1 yr on in its frame's
spherical axes (vr = -555, -1355, -5000 km/s; vtheta 6, vphi 16) sends the ship past it at 0.5-5,000 km/s. Before, the
pericentre came out negative (-8,500 AU: a parabola through unevenly spaced points taken as even) or not at all (the ship
crossed Aldebaran's whole reach in one 13 kyr step, between two looks at it), and the closest approach was the nearest point
of the projected orbit (10 times too far). Now pericentre = closest approach = the straight line's miss distance (the pull
bends a pass this fast by ~1e-7)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
STRAIGHT = r"""(() => { const k = targetBody, O = path.bod.get(k), i0 = path.node.i, AU = AU_KPC / KPC;
  const rel = (i) => { const t = path.t0 + path.t[i], ang = barAng(SAT_CFG, t), ca = Math.cos(ang), sa = Math.sin(ang), x = path.x[i], y = path.y[i];
    return [ca * x - sa * y - O[3 * i], sa * x + ca * y - O[3 * i + 1], path.z[i] - O[3 * i + 2], t]; };
  const a = rel(i0 + 1), b = rel(i0 + 2), v = [0, 1, 2].map(c => (b[c] - a[c]) / (b[3] - a[3])), r = a.slice(0, 3);
  const cr = [r[1] * v[2] - r[2] * v[1], r[2] * v[0] - r[0] * v[2], r[0] * v[1] - r[1] * v[0]];
  const ap = nextApsides(), ca = closestApproach();
  // (and the distance to the line through the points either side of the nearest one: the pass, locally straight)
  let bj = -1, bd = Infinity; for (let j = i0 + 1; j < path.count; j++) { const q = rel((path.head + j) % path.n), d = Math.hypot(q[0], q[1], q[2]); if (d < bd) { bd = d; bj = j; } }
  const p1 = rel((path.head + bj - 1) % path.n), p2 = rel((path.head + bj + 1) % path.n), dd = [0, 1, 2].map(c => p2[c] - p1[c]);
  const cx = [p1[1] * p2[2] - p1[2] * p2[1], p1[2] * p2[0] - p1[0] * p2[2], p1[0] * p2[1] - p1[1] * p2[0]];
  return { line: Math.hypot(...cx) / Math.hypot(...dd) / AU, b: Math.hypot(...cr) / Math.hypot(...v) / AU, peri: ap.peri ? ap.peri.r / AU : null, close: ca ? ca.d / AU : null, tp: ap.peri ? ap.peri.t : null, tc: ca ? ca.t : null }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(4000)
        k = await pg.evaluate("SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Aldebaran')")
        await pg.evaluate(f"setTarget({k}); setFrame({k})"); await pg.wait_for_timeout(3000)
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(300); await pg.click('[data-b="sph"]'); await pg.wait_for_timeout(200)
        await pg.select_option('#nodeUnit', 'yr'); await pg.fill('#nodeTime', '1')      # (v153: the planner's default is now a day ahead; these passes were set for a year)
        # (v127: -555, 6.2, 15.6 passes 354 AU from it: its pericentre and closest approach came out 0, its pass taken in 2.5 kyr steps)
        for vr, vt, vp in [('-555', '6', '16'), ('-1355', '6', '16'), ('-5000', '6', '16'), ('-555', '6.2', '15.6')]:
            await pg.fill('#nodeV0', vr); await pg.fill('#nodeV1', vt); await pg.fill('#nodeV2', vp); await pg.evaluate("document.activeElement.blur()")
            await pg.wait_for_timeout(500); await pg.wait_for_function("path.node && !pathInFlight && !pathDirty", timeout=30000); await pg.wait_for_timeout(300)
            r = await pg.evaluate(STRAIGHT)
            ok = r['peri'] is not None and r['close'] is not None and r['peri'] > 0 and abs(r['peri'] / r['close'] - 1) < 0.01 and abs(r['peri'] / r['line'] - 1) < 0.03 and abs(r['peri'] / r['b'] - 1) < 0.2 and abs(r['tp'] / r['tc'] - 1) < 0.01
            check(f'{vr}, {vt}, {vp} km/s: pericentre = closest approach = the pass\'s line\'s distance (AU), at the same time', ok, {kk: round(v, 6 if kk in ('tp', 'tc') else 0) for kk, v in r.items() if v is not None})
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
