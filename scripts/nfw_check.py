import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""() => {
  const R = 8.2 / KPC; grav(R, 0, a, 0); const vcx = Math.sqrt(-gX * R) * KMS; grav(0, R, a, 0); const vcy = Math.sqrt(-gY * R) * KMS;
  // halo density at the Sun (from the force's divergence, numerically) and halo-only circular speeds
  const vc = (r) => { let g = 0; for (let m = 0; m < 16; m++) { const p = m * Math.PI / 8; grav(r * Math.cos(p), r * Math.sin(p), a, 0); g += -(gX * Math.cos(p) + gY * Math.sin(p)); } return Math.sqrt(g / 16 * r) * KMS; };
  const t0 = performance.now(); let s = 0; for (let i = 0; i < 2e6; i++) { grav(100 + (i % 97), 50 - (i % 89), a, (i % 13) - 6); s += gX; } const ns = (performance.now() - t0) / 2e6 * 1e6;
  return { vc_8_2_bar_x: +vcx.toFixed(1), vc_8_2_bar_y: +vcy.toFixed(1), vc_avg: [4, 8.2, 12, 20, 50, 100].map(r => [r, +vc(r / KPC).toFixed(1)]), grav_ns: +ns.toFixed(1) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name in sys.argv[1:]:
            pg = await b.new_page(); await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            print(name, json.dumps(await pg.evaluate(JS))); await pg.close()
        await b.close()
asyncio.run(main())
