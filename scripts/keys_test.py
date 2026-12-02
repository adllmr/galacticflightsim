import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200)
        st = lambda: pg.evaluate("[+throttle.toFixed(3), document.getElementById('throttleRead').textContent, +input().accel.toFixed(6)]")
        r={}
        r['start']=await st()
        await pg.keyboard.down('Shift'); await pg.wait_for_timeout(750); await pg.keyboard.up('Shift')
        r['Shift held 0.75 s (expect ~0.5)']=await st()
        await pg.wait_for_timeout(1000); r['1 s later, stays']=await st()
        await pg.keyboard.down('Control'); await pg.wait_for_timeout(300); await pg.keyboard.up('Control')
        r['Ctrl held 0.3 s (expect ~0.3)']=await st()
        await pg.keyboard.press('z'); r['Z (full)']=await st()
        await pg.keyboard.press('Shift+Z'); r['Shift+Z still full']=await st()
        await pg.keyboard.press('x'); r['X (cut)']=await st()
        # attitude keys: from level flight, report the change in heading, nose height (fz) and wing tilt (rz)
        att = "(() => { const h=Math.atan2(ship.fy,ship.fx); return [h, ship.fz, ship.rz] })()"
        for key,expect in [('a','yaw left'),('d','yaw right'),('ArrowLeft','yaw left'),('ArrowRight','yaw right'),('w','nose down'),('ArrowUp','nose down'),('s','nose up'),('ArrowDown','nose up'),('q','roll left'),('e','roll right')]:
            await pg.evaluate('setAttitude(0)'); a0=await pg.evaluate(att)
            await pg.keyboard.down(key); await pg.wait_for_timeout(200); await pg.keyboard.up(key)
            a1=await pg.evaluate(att); dh,dfz,drz=a1[0]-a0[0],a1[1]-a0[1],a1[2]-a0[2]
            big=max((abs(dh),'h'),(abs(dfz),'f'),(abs(drz),'r'))[1]
            got={'h':'yaw right' if dh>0 else 'yaw left','f':'nose up' if dfz>0 else 'nose down','r':'roll right' if drz<0 else 'roll left'}[big]
            r[f'{key}']=(got, 'OK' if got==expect else 'WRONG', round(max(abs(dh),abs(dfz),abs(drz)),2))
        r['axes orthonormal after turning']=await pg.evaluate("Math.abs(Math.hypot(ship.fx,ship.fy,ship.fz)-1)+Math.abs(ship.fx*ship.rx+ship.fy*ship.ry+ship.fz*ship.rz)+Math.abs(ship.fx*ship.ux+ship.fy*ship.uy+ship.fz*ship.uz)<1e-12")
        await pg.evaluate('setAttitude(0)')
        # Ctrl+D must not trigger the browser default (bookmark)
        r['Ctrl+D default prevented']=await pg.evaluate("""() => { const e = new KeyboardEvent('keydown', {key:'d', ctrlKey:true, cancelable:true}); window.dispatchEvent(e); window.dispatchEvent(new KeyboardEvent('keyup',{key:'d'})); window.dispatchEvent(new KeyboardEvent('keyup',{key:'Control'})); return e.defaultPrevented }""")
        r['Ctrl+W default prevented (where the browser allows)']=await pg.evaluate("""() => { const e = new KeyboardEvent('keydown', {key:'w', ctrlKey:true, cancelable:true}); window.dispatchEvent(e); window.dispatchEvent(new KeyboardEvent('keyup',{key:'w'})); window.dispatchEvent(new KeyboardEvent('keyup',{key:'Control'})); return e.defaultPrevented }""")
        # up/down arrows no longer change the throttle
        await pg.keyboard.down('ArrowUp'); await pg.wait_for_timeout(200); r['ArrowUp throttle (expect 0)']=await pg.evaluate('throttle'); await pg.keyboard.up('ArrowUp')
        await pg.evaluate('setAttitude(0)')
        # thrust actually moves the ship; then reset cuts the engine
        await pg.keyboard.press('z'); v0=await pg.evaluate('Math.hypot(ship.vx,ship.vy,ship.vz)'); await pg.wait_for_timeout(500)
        r['speed gain 0.5 s at full']=round(await pg.evaluate('Math.hypot(ship.vx,ship.vy,ship.vz)')-v0,3)
        await pg.evaluate('restartFlight()'); r['after reset (button)']=await st()
        await pg.keyboard.press('r'); r['R -> nothing (no reset, no SAS)']=await pg.evaluate('[sasMode, Math.hypot(ship.x,ship.y).toFixed(0)]'); await pg.keyboard.press('t'); r['T -> kill rotation']=await pg.evaluate('sasMode'); await pg.keyboard.press('t')
        # touch slider still springs back
        box=await pg.locator('#throttle').bounding_box(); x=box['x']+box['width']/2
        await pg.mouse.move(x, box['y']+box['height']*0.3); await pg.mouse.down(); await pg.wait_for_timeout(100)
        r['slider dragged']=await st(); await pg.mouse.up(); await pg.wait_for_timeout(300); r['slider released']=await st()
        # (the flight stick and roll buttons went in v113: the keyboard does that now)
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors:', errs); await b.close()
asyncio.run(main())
