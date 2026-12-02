"""v167.72: the frame's centre on the screen kept as such (fox, foy), not made again as cx + scale * FR.D: zoomed in to a low orbit round
Mercury those products are ~5e15 px (past 2^52: whole pixels only), and in the user's 957 x 778 window the small map's Mercury (and its
ship and orbit) jumped by 1 px as Mercury moved (the Ecliptic origin 95 or 96 px, not 95.5). Checked with the built-in probe (gfsProbe)."""
import asyncio, sys
from playwright.async_api import async_playwright
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
J = """(R) => { const o = R.out, c = k => o.map(x => x[k]), j = k => { const v = c(k); let m = 0; for (let i = 1; i < v.length; i++) if (v[i] != null && v[i-1] != null && !isNaN(v[i]) && !isNaN(v[i-1])) m = Math.max(m, Math.abs(v[i] - v[i-1])); return +m.toFixed(3); }; return [j(11), j(12), c(11).filter(x => !isNaN(x)).length, o.length]; }"""
MINI = """new Promise(res => { const out = []; const d0 = draw; draw = function (...a) { const v = d0.apply(this, a);
  const b = insetSize(), c = plList()[0].rgb, g = ctx.getImageData(Math.round(b.x * dpr), Math.round(b.y * dpr), Math.round(b.size * dpr), Math.round(b.size * dpr)); let sx = 0, sy = 0, n = 0;
  for (let i = 0; i < g.data.length; i += 4) if (Math.abs(g.data[i] - c[0]) < 14 && Math.abs(g.data[i + 1] - c[1]) < 14 && Math.abs(g.data[i + 2] - c[2]) < 14) { const q = i / 4; sx += q % g.width; sy += Math.floor(q / g.width); n++; }
  out.push([n ? sx / n / dpr : NaN, n ? sy / n / dpr : NaN, ECL.fx]); if (out.length >= 90) { draw = d0; res(out); } return v; }; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 957, 'height': 778}, device_scale_factor=2); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("gfsProbe({ lp: 'pl:0', view: 'pilot', hib: false, warp: 3, frames: 5 })")
        r = await pg.evaluate(MINI)
        jx = max(abs(r[i][0] - r[i-1][0]) for i in range(1, len(r))); jy = max(abs(r[i][1] - r[i-1][1]) for i in range(1, len(r)))
        check("957 x 778, low Mercury orbit, 1 h/s: the small map's Mercury steady (was 1 px jumps), its origin where it should be", jx < 0.2 and jy < 0.2 and len(set(round(x[2], 6) for x in r)) == 1, (round(jx, 3), round(jy, 3), sorted(set(x[2] for x in r))))
        for z, nm in [(1, 'the map'), (64, 'the map zoomed in 64x')]:
            q = await pg.evaluate(f"gfsProbe({{ view: 'map', zoom: {z}, frames: 90, pix: 150 }}).then({J})")
            check(f'957 x 778, low Mercury orbit, 1 h/s, {nm}: Mercury\'s disc steady', q[2] > 80 and q[0] < 0.2 and q[1] < 0.2, q)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
