import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vp in [{'width': 667, 'height': 375}, {'width': 640, 'height': 360}]:
            pg = await b.new_page(viewport=vp, device_scale_factor=2)
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
            r = await pg.evaluate("""() => { const ro = document.getElementById('readout').getBoundingClientRect(); const hits = [];
              for (const el of document.querySelectorAll('.hud button, .pad, .stick, #stick, .rotbtn, .sasbtn')) { const q = el.getBoundingClientRect(); if (!q.width) continue;
                if (q.left < ro.right && q.right > ro.left && q.top < ro.bottom && q.bottom > ro.top) hits.push(el.id || el.className); } return [Math.round(ro.bottom), hits]; }""")
            print(vp, r); await pg.screenshot(path=f"shots/timer_{vp['width']}.png"); await pg.close()
        await b.close()
asyncio.run(main())
