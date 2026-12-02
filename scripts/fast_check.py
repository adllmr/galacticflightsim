import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        print(await pg.evaluate("""() => { const out = {d_pc: Array.from(sky2.d).map(x => +(x / PC).toFixed(3))};
          for (const W of [1, 10, 100, 500, 2500]) { const row = [];
            for (const au of [1000, 3000, 6000, 12000, 25000, 50000, 1e5]) { const r = au / 206265 * PC, h = W * WARP_BASE * timeScale(0, r, 0), v = Math.sqrt(MW.Mbh / r);
              let nf = 0; for (let b = 0; b < SKY_NB; b++) if (sky2.d[b] > 0 && (v + 30 / KMS) * h * 60 * 0.4 > sky2.d[b]) nf++; row.push(au + ':' + nf); }
            out[W] = row.join(' '); } return out; }"""))
        await b.close()
asyncio.run(main())
