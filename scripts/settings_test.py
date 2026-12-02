import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}, has_touch=True); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        r={}
        vis=lambda sel: pg.evaluate(f"[...document.querySelectorAll('{sel}')].filter(e=>e.offsetParent!==null).map(e=>e.id)")
        r['menu: defaults ticked, settings hidden']=await pg.evaluate("[document.getElementById('defaultsCheckbox').checked, document.getElementById('menuSettingsBlock').hidden]")
        await pg.click('#defaultsCheckbox'); r['unticked: visible sliders (bar)']=await vis('#startMenu input[type=range]')
        # change the bar length in the menu: preview moves to the new L5
        r['L5 y before (kpc)']=await pg.evaluate("+(ship.y*KPC).toFixed(2)")
        await pg.evaluate("const s=document.getElementById('aSlider'); s.value=4; s.dispatchEvent(new Event('input'))")
        r['L5 after a=4 kpc: y (kpc) = -R_CR (kpc)']=await pg.evaluate("[+(ship.y*KPC).toFixed(2), +(-R_CR*KPC).toFixed(2)]")
        await pg.evaluate("setGalaxy('ell')"); r['elliptical sliders']=await vis('#startMenu input[type=range]')
        await pg.evaluate("setGalaxy('bar')")
        await pg.click('#defaultsCheckbox'); r['re-ticked: back to defaults (a kpc, block hidden)']=await pg.evaluate("[a*KPC, document.getElementById('aSlider').value, document.getElementById('menuSettingsBlock').hidden, +(ship.y*KPC).toFixed(2)]")
        await pg.click('#launchBtn'); await pg.wait_for_timeout(200); r['starts paused']=await pg.evaluate("[Dt, document.getElementById('warpValue').textContent]"); await pg.evaluate('setWarp(oldWarp(1))')
        await pg.click('#settingsBtn'); await pg.wait_for_timeout(300)
        r['in-game sheet: sliders']=await vis('#settingsSheet input[type=range]')
        r['in-game sheet: toggles']=await pg.evaluate("[...document.querySelectorAll('#settingsSheet .toggle')].filter(e=>e.offsetParent!==null).map(e=>e.textContent.trim())")
        await pg.click('#closeSettings')
        # warp
        r['warp start']=await pg.evaluate("[Dt, document.getElementById('warpValue').textContent, document.getElementById('warpDown').disabled]")
        await pg.click('#warpDown'); r['half speed']=await pg.evaluate("[Dt, document.getElementById('warpValue').textContent, document.getElementById('warpDown').disabled, document.getElementById('warpNote').textContent]"); await pg.click('#warpUp')
        await pg.click('#warpUp'); await pg.click('#warpUp'); r['two taps up']=await pg.evaluate("[Dt, document.getElementById('warpValue').textContent, document.getElementById('warpNote').textContent]")
        await pg.keyboard.press('.'); await pg.keyboard.press('.'); await pg.keyboard.press('.'); await pg.keyboard.press('.'); r['. x4 (max 50x)']=await pg.evaluate("[Dt, document.getElementById('warpValue').textContent, document.getElementById('warpUp').disabled]")
        await pg.keyboard.press(','); r[', (25x)']=await pg.evaluate("Dt")
        await pg.keyboard.press('/'); r['/ (1x)']=await pg.evaluate("Dt")
        await pg.keyboard.press('.'); await pg.evaluate('restartFlight()'); r['reset -> 1x']=await pg.evaluate("Dt")
        # mid-flight menu: resume allowed; changing a galaxy setting removes it
        await pg.evaluate("setWarp(oldWarp(1))"); await pg.wait_for_timeout(500); await pg.click('#menuBtn'); r['menu mid-flight: resume visible']=await pg.evaluate("!document.getElementById('resumeBtn').hidden")
        await pg.click('#defaultsCheckbox'); await pg.evaluate("const s=document.getElementById('etaSlider'); s.value=0.02; s.dispatchEvent(new Event('input'))")
        r['after changing eta: resume hidden']=await pg.evaluate("document.getElementById('resumeBtn').hidden")
        await pg.click('#defaultsCheckbox'); r['eta back to default']=await pg.evaluate("eta")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
