"""Frame rate in the pilot's view near ω Cen and inside the LMC, with the clusters and dwarfs on and off;
time per sstTick / sstDraw / sstGlow and the background sky map's compute time."""
import asyncio, json
from playwright.async_api import async_playwright
PLACE = open(__file__.replace('sst_perf.py', 'sst_test.py')).read().split('PLACE = r"""')[1].split('"""')[0]
MEASURE = r"""async () => {
  const wrap = (name) => { const f = window[name]; let tot = 0, n = 0; window[name] = function (...a) { const t0 = performance.now(); const r = f.apply(this, a); tot += performance.now() - t0; n++; return r; }; return () => { window[name] = f; return n ? +(tot / n).toFixed(3) : null; }; };
  const u = ['sstTick', 'sstDraw', 'sstGlow'].map(wrap);
  const n0 = performance.now(); let fr = 0; await new Promise(res => { const f = () => { fr++; if (performance.now() - n0 < 3000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
  const ms = u.map(g => g());
  return { fps: +(fr / 3).toFixed(1), ms_tick_draw_glow: ms, n: sst.n, mapLatency_s: +skyGlow.latency.toFixed(3) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for on in [True, False]:
            pg = await b.new_page(viewport={'width': 900, 'height': 600}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
            await pg.evaluate("setView('pilot')")
            for args in [['NGC 5139', 50, [1, 0.3, 0.2], '1 kyr/s', None], ['LMC', 2000, [1, 0, 0], '100 kyr/s', None]]:
                if not on: await pg.evaluate("document.getElementById('satCheckbox').checked = true; satSync(); sst.key = ''")
                await pg.evaluate(PLACE, args)
                if not on: await pg.evaluate("document.getElementById('satCheckbox').checked = false; document.getElementById('satCheckbox').dispatchEvent(new Event('change'))")
                await pg.wait_for_timeout(1500)
                r = await pg.evaluate(MEASURE); print('sats' if on else 'off ', args[0], json.dumps(r))
            print('errors', errs); await pg.close()
        await b.close()
asyncio.run(main())
