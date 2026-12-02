import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async () => {
  setWarp(WARP_NAMES.indexOf('100 Myr/s')); await new Promise(r => setTimeout(r, 1000));
  paused = true;
  const wrap = (name) => { const f = window[name]; window['_t_' + name] = 0; window[name] = function (...a) { const t0 = performance.now(); const r = f.apply(this, a); window['_t_' + name] += performance.now() - t0; return r; }; return f; };
  const orig = {}; for (const n of ['tick', 'advancePath', 'satAdvance', 'satShipAcc', 'satStepLimit', 'warpCap', 'drawSatellites']) orig[n] = wrap(n);
  for (let i = 0; i < 120; i++) { window.tick(); }
  const t0 = performance.now(); for (let i = 0; i < 30; i++) draw(performance.now()); const drawMs = (performance.now() - t0) / 30;
  const out = {}; for (const n in orig) { out[n] = +(window['_t_' + n] / 120).toFixed(3); window[n] = orig[n]; }
  paused = false; out.draw_per_frame = +drawMs.toFixed(2); return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.evaluate("setView('map')")
        print('ms per tick:', await pg.evaluate(JS)); await b.close()
asyncio.run(main())
