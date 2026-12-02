import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,w,h in [('iphone15',393,852),('se1',320,568),('landscape',852,393),('ipad',820,1180)]:
            ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True)
            pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(700)
            await pg.screenshot(path=SH+f'menu_{name}.png')
            # all five markers visible and not under the menu panel?
            vis=await pg.evaluate("""()=>{const m=document.getElementById('startMenu').getBoundingClientRect(); const o={};
               for(const k of LP_KEYS){const [x,y]=toScreen(LPs[k].x,LPs[k].y,theta);
                 const under = x>m.left&&x<m.right&&y>m.top&&y<m.bottom; o[k]=(x>12&&x<innerWidth-12&&y>12&&y<innerHeight-12&&!under)?'ok':'HIDDEN';} return o}""")
            print(name, 'markers:', vis, 'errors:', errs)
            await ctx.close()
        # flow test
        ctx=await b.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True); pg=await ctx.new_page()
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
        r={}
        r['paused_in_menu']=await pg.evaluate('paused')
        r['resume_hidden_first']=await pg.evaluate("document.getElementById('resumeBtn').hidden")
        await pg.click('.lp[data-cat="lp"]'); await pg.wait_for_timeout(200)
        await pg.click('.lp[data-lp="L1"]'); await pg.wait_for_timeout(200)
        r['after_L1']=await pg.evaluate("[startLP, +ship.x.toFixed(2), +ship.y.toFixed(2), document.getElementById('launchBtn').textContent, document.getElementById('lpHint').textContent.slice(0,40)]")
        r['chips']=await pg.evaluate("[...document.querySelectorAll('.lp .chip')].map(c=>c.textContent).join(',')")
        await pg.click('#launchBtn'); await pg.wait_for_timeout(4000)
        r['L1_drift_after_4s']=await pg.evaluate("+Math.hypot(ship.x-LPs.L1.x, ship.y-LPs.L1.y).toFixed(3)")
        await pg.screenshot(path=SH+'menu_flight_L1.png')
        # open menu mid-flight, change nothing, resume -> state restored
        before=await pg.evaluate("[ship.x,ship.y]"); await pg.click('#menuBtn'); await pg.wait_for_timeout(200)
        r['resume_visible']=await pg.evaluate("!document.getElementById('resumeBtn').hidden")
        await pg.click('#resumeBtn'); await pg.wait_for_timeout(50)
        r['resumed_same_pos']=await pg.evaluate(f"Math.hypot(ship.x-({before[0]}), ship.y-({before[1]}))<5")
        # tap marker L3 on the map while menu open, then launch from it via keyboard
        await pg.click('#menuBtn'); await pg.wait_for_timeout(400)
        xy=await pg.evaluate("toScreen(LPs.L3.x,LPs.L3.y,theta)"); await pg.mouse.click(xy[0]+6, xy[1]+4); await pg.wait_for_timeout(100)
        r['tap_marker']=await pg.evaluate("startLP")
        await pg.keyboard.press('4'); r['key4']=await pg.evaluate('startLP')
        await pg.evaluate("document.activeElement.blur()"); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        r['launched_L4']=await pg.evaluate("[menuOpen(), paused, +ship.y.toFixed(1), +R_CR.toFixed(1)]")
        await pg.evaluate('restartFlight()'); r['reset_to_L4']=await pg.evaluate("[+ship.x.toFixed(1), +ship.y.toFixed(1)]")
        # settings change -> L1 position and chips update
        await pg.click('#menuBtn'); await pg.wait_for_timeout(100)
        r['L1 x (kpc), default bar']=await pg.evaluate("+(LPs.L1.x*KPC).toFixed(2)")
        await pg.evaluate("const s=document.getElementById('patternSlider'); s.value=30; s.dispatchEvent(new Event('input'))"); await pg.wait_for_timeout(100)
        r['L1 x (kpc), pattern 30 km/s/kpc (slower bar: further out)']=await pg.evaluate("[+(LPs.L1.x*KPC).toFixed(2), document.getElementById('resumeBtn').hidden]")
        # help from menu returns to menu
        await pg.click('#menuHelp'); await pg.wait_for_timeout(100); await pg.click('#startBtn'); await pg.wait_for_timeout(100)
        r['back_to_menu_paused']=await pg.evaluate("[menuOpen(), paused]")
        for k,v in r.items(): print(f'  {k}: {v}')
        print('errors', errs)
        await b.close()
asyncio.run(main())
