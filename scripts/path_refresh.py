import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async ([lv, place]) => {
  if (place === 'halo') { ship.x = 0; ship.y = 30 / KPC; ship.z = 0; ship.vx = 0.5 + Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0.3; shipJumps++; }
  setWarp(WARP_NAMES.indexOf(lv)); await new Promise(r => setTimeout(r, 1500));
  // worker build time: time from request to result
  let minFrac = 1, samples = 0, starts = 0, lat = []; let sent = 0, lastId = pathReqId;
  const t0 = performance.now();
  await new Promise(res => { const f = () => { samples++; minFrac = Math.min(minFrac, path.count / path.n);
      if (pathReqId !== lastId) { lastId = pathReqId; sent = performance.now(); }
      if (!pathInFlight && sent) { lat.push(performance.now() - sent); sent = 0; }
      if (performance.now() - t0 < 4000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
  lat.sort((a, b) => a - b);
  return { lv, place, eff: WARP_NAMES[warpEff], min_path_fraction: +minFrac.toFixed(2), rebuilds: lat.length, median_build_ms: Math.round(lat[lat.length >> 1] || 0), max_build_ms: Math.round(lat[lat.length - 1] || 0) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        for args in [['10 Myr/s', 'sun'], ['100 Myr/s', 'sun'], ['1 Gyr/s', 'halo']]:
            print(await pg.evaluate(JS, args))
        await b.close()
asyncio.run(main())
