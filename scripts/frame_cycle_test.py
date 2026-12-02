"""The frame button's cycle with a target: bar -> Sgr A* -> (the sphere's object) -> the target -> bar."""
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 900, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'LMC'))"); await pg.wait_for_timeout(300)
        seq = [await pg.evaluate("$('frameBtn').textContent")]
        for _ in range(4): await pg.click('#frameBtn'); await pg.wait_for_timeout(150); seq.append(await pg.evaluate("$('frameBtn').textContent"))
        print('at the Sun, target LMC:', seq)
        await pg.wait_for_timeout(1500); print('relative orbit for the target frame computed:', await pg.evaluate("(() => { setFrame(targetBody); return new Promise(r => setTimeout(() => r(relPath()), 2500)); })()"))
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 5139')")
        await pg.evaluate(f"selectLP('sat:{k}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'LMC'))"); await pg.wait_for_timeout(300)
        seq = [await pg.evaluate("$('frameBtn').textContent")]
        for _ in range(5): await pg.click('#frameBtn'); await pg.wait_for_timeout(150); seq.append(await pg.evaluate("$('frameBtn').textContent"))
        print('in NGC 5139, target LMC:', seq)
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
