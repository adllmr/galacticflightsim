import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,w,h in [('se1',320,568),('iphone15',393,852)]:
            ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True)
            pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(700)
            await pg.click('#defaultsCheckbox')
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=SH+f'mwmenu_{name}.png', full_page=False)
            r=await pg.evaluate("""()=>{const bs=[...document.querySelectorAll('.galaxy-pick button')]; return bs.map(b=>[b.textContent, b.scrollWidth<=b.clientWidth+1])}""")
            print(name, r, await pg.evaluate("document.getElementById('barMassNote').textContent"), errs)
            # bar mass 0
            await pg.evaluate("const s=document.getElementById('barMassSlider'); s.value='0'; s.dispatchEvent(new Event('input'))")
            await pg.wait_for_timeout(300)
            print(' mass0:', await pg.evaluate("[document.getElementById('barMassNote').textContent, JSON.stringify(Object.fromEntries(LP_KEYS.map(k=>[k,[+(LPs[k].x*KPC).toFixed(2),+(LPs[k].y*KPC).toFixed(2)]]))), (R_CR*KPC).toFixed(2)]"), errs)
            await ctx.close()
        await b.close()
asyncio.run(main())
async def reset_check():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.click('#defaultsCheckbox')
        for v in ['0.4','2.0']:
            await pg.evaluate(f"const s=document.getElementById('barMassSlider'); s.value='{v}'; s.dispatchEvent(new Event('input'))")
            print('mass',v, await pg.evaluate("[+(mwBarMass*MW_MU/1e10).toFixed(2), +(mwBulgeMass*MW_MU/1e10).toFixed(2), document.getElementById('barMassNote').textContent, (R_CR*KPC).toFixed(2)]"))
        await pg.click('#defaultsCheckbox'); await pg.wait_for_timeout(200)
        print('re-ticked:', await pg.evaluate("[+(mwBarMass*MW_MU/1e10).toFixed(2), +(mwBulgeMass*MW_MU/1e10).toFixed(2), document.getElementById('barMassValue').textContent]"), errs)
        await b.close()
asyncio.run(reset_check())
