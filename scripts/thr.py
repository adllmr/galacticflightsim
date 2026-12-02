import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,has_touch=True,is_mobile=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=SH+'thr_help.png')
        await pg.evaluate("document.getElementById('launchBtn').click()"); await pg.wait_for_timeout(200)
        r=await pg.locator('#throttle').bounding_box(); x=r['x']+r['width']/2
        await pg.mouse.move(x, r['y']+r['height']-5); await pg.mouse.down()
        out=[]
        for frac in [0.0, 0.25, 0.5, 0.75, 1.0, 1.3]:
            y=r['y']+r['height']*(1-frac); await pg.mouse.move(x,y); await pg.wait_for_timeout(120)
            out.append(await pg.evaluate("[throttle.toFixed(2), document.getElementById('throttleRead').textContent, input().accel]"))
        v0=await pg.evaluate("Math.hypot(ship.vx,ship.vy)"); await pg.wait_for_timeout(1000)
        v1=await pg.evaluate("Math.hypot(ship.vx,ship.vy)")
        await pg.screenshot(path=SH+'thr_full.png')
        await pg.mouse.up(); await pg.wait_for_timeout(300)
        after=await pg.evaluate("[throttle, input().accel, document.getElementById('throttleRead').textContent]")
        # multi-touch-ish: hold the stick to the right while throttle up via synthetic pointer events
        both=await pg.evaluate("""()=>{const t=document.getElementById('throttle'), L=document.getElementById('stick'), r=t.getBoundingClientRect(), q=L.getBoundingClientRect();
          L.dispatchEvent(new PointerEvent('pointerdown',{pointerId:7,bubbles:true,clientX:q.right-4,clientY:q.top+q.height/2}));
          t.dispatchEvent(new PointerEvent('pointerdown',{pointerId:8,bubbles:true,clientX:r.left+10,clientY:r.top+r.height*0.3}));
          const s=input(); L.dispatchEvent(new PointerEvent('pointerup',{pointerId:7,bubbles:true})); t.dispatchEvent(new PointerEvent('pointerup',{pointerId:8,bubbles:true}));
          return [+s.yaw.toFixed(2), +s.accel.toFixed(6)]}""")
        print('slider samples [pos, readout, accel]:', out)
        print('speed gain over 1s at full:', round(v1-v0,4), ' (60 ticks x 0.002 x Dt 0.2 = 0.024)')
        print('after release:', after); print('stick (yaw) + thrust together [yaw, accel]:', both); print('errors:', errs)
        await b.close()
asyncio.run(main())
