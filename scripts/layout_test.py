import asyncio, json
from playwright.async_api import async_playwright
OVER = r"""() => { const els = [...document.querySelectorAll('.topbar .iconbtn, #timePanel, .hud, .pad, .sasbtn, #throttle')].filter(e => e.getBoundingClientRect().width);
  const R = e => e.getBoundingClientRect(); const hits = [];
  const boxes = [['mini', mini.x, mini.y, mini.size, mini.size], ['side', sideBox.x, sideBox.y, sideBox.w, sideBox.h]];
  for (const e of els) { const r = R(e); for (const [n, x, y, w, h] of boxes) if (viewMode === 'pilot' || n === 'side') if (r.left < x + w && r.right > x && r.top < y + h && r.bottom > y) hits.push(n + '/' + (e.id || e.className)); }
  for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) { const a = R(els[i]), b = R(els[j]); if (els[i].contains(els[j]) || els[j].contains(els[i])) continue; if (a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1) hits.push((els[i].id || els[i].className) + ' x ' + (els[j].id || els[j].className)); }
  return { inset: topLay.size, group: Math.round(R(document.querySelector('.topbar .group')).left), panel: Math.round(R($('timePanel')).left), hits }; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for vp in [(390, 844), (360, 740), (844, 390), (640, 360), (1280, 800)]:
            pg = await b.new_page(viewport={'width': vp[0], 'height': vp[1]}, device_scale_factor=2); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            await pg.evaluate("setWarp(WARP_LEVELS.length - 1)"); await pg.wait_for_timeout(1500)
            r1 = await pg.evaluate(OVER)
            await pg.screenshot(path=f'shots/layout_{vp[0]}x{vp[1]}_pilot.png')
            await pg.evaluate("setView('map')"); await pg.wait_for_timeout(500)
            r2 = await pg.evaluate(OVER)
            await pg.screenshot(path=f'shots/layout_{vp[0]}x{vp[1]}_map.png')
            print(vp, 'pilot', r1, 'map', r2)
            await pg.close()
        print('errors', errs); await b.close()
asyncio.run(main())
