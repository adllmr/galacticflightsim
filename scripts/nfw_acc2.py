import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        print(await pg.evaluate("""() => { const out = []; for (const [lo, hi] of [[1e-6, 1e-3], [1e-3, 0.1], [0.1, 10], [10, 100], [100, 1000], [1000, 1e5]]) { let worst = 0;
            for (let i = 0; i <= 5000; i++) { const r = lo * Math.pow(hi / lo, i / 5000) / KPC, sh = r / (r + MW.rs) * NFW_N, ih = sh | 0, q = NFW_Q[ih] + (sh - ih) * (NFW_Q[ih + 1] - NFW_Q[ih]);
              const x = r / MW.rs, exact = nfwM(x) / (x * x); worst = Math.max(worst, Math.abs(q / exact - 1)); } out.push([lo + '-' + hi + ' kpc', worst.toExponential(1)]); } return out; }"""))
        await b.close()
asyncio.run(main())
