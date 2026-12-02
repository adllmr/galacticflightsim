import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.add_style_tag(content='.pad,.hud,.warpbar,.topbar{display:none!important}')
        for au in [12000, 40000]:
            r = await pg.evaluate("""async (au) => { const R = au / 206265 * PC; ship.x = 0; ship.y = -R; ship.z = 0; ship.vx = ship.vy = ship.vz = 0; setSas('centre');
                await new Promise(r => setTimeout(r, 3000));
                const L = bhLens(400); return { D: Math.round(L.D), thMax_deg: +(L.thMax * 180 / Math.PI).toFixed(2) }; }""", au)
            print(au, r)
            await pg.screenshot(path=f'shots/cone_{au}.png')
        # star counts by angle from the hole (all sky): with the lens's cone vs direct
        r = await pg.evaluate("""() => { const L = bhLens(400), out = {}; const dmap = skyGlow.maps[0];
            let inL = 0, inD = 0, outD = 0; const rr = sky2.r;
            for (let i = 0; i < sky2.n; i++) { const k = 3 * i, dx = rr[k], dy = rr[k+1], dz = rr[k+2], ds = Math.hypot(dx, dy, dz), c = (dx*L.bx + dy*L.by + dz*L.bz)/ds;
              if (c > Math.cos(L.thMax)) { if (ds > L.Dl) inL++; else inD++; } }
            return { lensedCandidates: inL, directInCone: inD, dustOn: dustOn() }; }""")
        print(r)
        await b.close()
asyncio.run(main())
