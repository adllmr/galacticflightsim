"""The target's own projected orbit (v122): over as many of its own periods in the frame as the ship's has (Settings, 3), not
along the ship's: alpha Cen A seen from A and B's centre (3 x 79.8 years, its distances from the centre within its orbit's
range), Proxima from A and B (3 x 561 kyr, a full ellipse), omega Cen round the galaxy from the Sun's neighbourhood."""
import asyncio, json, sys
from playwright.async_api import async_playwright
# the track relative to the frame: its span (years), point count, and its distances from the frame's centre (AU), min and max
TT = r"""(() => { const P = path.tt, n = P.t.length, AU = AU_KPC / KPC; let lo = Infinity, hi = 0;
  for (let i = 0; i < n; i++) { const x = P.T[3 * i] - (P.O ? P.O[3 * i] : 0), y = P.T[3 * i + 1] - (P.O ? P.O[3 * i + 1] : 0), z = P.T[3 * i + 2] - (P.O ? P.O[3 * i + 2] : 0);
    const r = Math.hypot(x, y, z) / AU; lo = Math.min(lo, r); hi = Math.max(hi, r); }
  return { has: hasTT(), span_yr: P.span / (P.mg || 1) * MYR * 1e6, n: Math.round(n / (P.mg || 1)), lo, hi }; })()   // (v150: the span shown; 30% more computed ahead)"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('star:' + starObjs().findIndex(o => o.name === 'α Centauri AB'))"); await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        for name, P, lo, hi in [('Rigil Kentaurus (α Cen A)', 79.762, 0.4573 * 23.299 * (1 - 0.51947), 0.4573 * 23.299 * (1 + 0.51947)), ('Proxima Centauri', 561413, 4510, 12948)]:
            # (v134: setTarget gives a member's system; a member's own track is still built if it is the target: set directly)
            await pg.evaluate(f"(() => {{ targetBody = SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === {json.dumps(name)}); pathDirty = true; syncTargetBtn(); }})()")
            await pg.wait_for_function("path.tt && path.tt.k === targetBody && !pathInFlight", timeout=20000)
            r = await pg.evaluate(TT)
            check(f'{name}: its own track, 3 of its periods, within its orbit\'s range from A and B\'s centre', r['has'] and abs(r['span_yr'] / (3 * P) - 1) < 0.01 and r['n'] == 1800
                  and lo * 0.99 < r['lo'] and r['hi'] < hi * 1.01 and r['lo'] < lo * 1.05 and r['hi'] > hi * 0.95, [r, round(lo, 2), round(hi, 2)])
            await pg.evaluate("targetBody = -1; pathDirty = true; syncTargetBtn()")
        # round the galaxy: omega Cen from the Sun's neighbourhood (in the Sgr A* frame)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 5139'))")
        await pg.wait_for_function("path.tt && path.tt.k === targetBody && !pathInFlight", timeout=30000)
        r = await pg.evaluate(TT)
        check('NGC 5139 from the Sun: its own track round the galaxy (3 x 2 pi sqrt(r/g) ~ 0.5 Gyr), 1-10 kpc out', r['has'] and 3e8 < r['span_yr'] < 9e8 and 1e3 * 206264.8 < r['lo'] and r['hi'] < 1e4 * 206264.8,
              {k: (round(v / 206264.8, 2) if k in ('lo', 'hi') else v) for k, v in r.items()})
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
