"""The orbital data panel with the target's rows: same size with no target, a short name and a long one
(portrait and short landscape); the map's target marker (a dwarf's ring and label in orange)."""
import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for vw in [(390, 844), (844, 390), (1280, 800)]:
            pg = await b.new_page(viewport={'width': vw[0], 'height': vw[1]}, device_scale_factor=2)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
            sizes = []
            for name in [None, 'Draco', 'Canes Venatici I']:
                await pg.evaluate(f"targetBody = {('SAT_DATA.findIndex(o => o.name === ' + repr(name) + ')') if name else -1}; pathDirty = true; readoutTime = 0")
                await pg.wait_for_timeout(1500)
                r = await pg.evaluate("(() => { const b = $('readout').getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })()")
                sizes.append(r)
                bb = await pg.evaluate("(() => { const b = $('readout').getBoundingClientRect(); return { x: b.x, y: b.y, width: b.width, height: b.height }; })()")
                await pg.screenshot(path=f'{OUT}/panel_{vw[0]}x{vw[1]}_{name or "none"}.png'.replace(' ', '_'), clip=bb)
            print(vw, 'panel w x h for none / Draco / Canes Venatici I:', sizes)
            if vw == (1280, 800):
                await pg.evaluate("setView('map'); userZoom = 0.15; scale = fitScale * userZoom; targetBody = SAT_DATA.findIndex(o => o.name === 'Draco')")
                await pg.wait_for_timeout(800)
                await pg.screenshot(path=f'{OUT}/map_target_dwarf.png')
            await pg.close()
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
