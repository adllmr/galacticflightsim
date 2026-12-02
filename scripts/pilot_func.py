import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852}, has_touch=True); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(200)
        r={}
        r['launch -> pilot view']=await pg.evaluate("viewMode")
        await pg.click('#viewBtn'); await pg.wait_for_timeout(200); r['button -> map']=await pg.evaluate("viewMode")
        await pg.click('#viewBtn'); await pg.wait_for_timeout(600); r['button -> pilot']=await pg.evaluate("[viewMode, !!sky, document.getElementById('viewBtn').getAttribute('aria-label')]")
        await pg.keyboard.press('v'); r['V -> map']=await pg.evaluate('viewMode'); await pg.keyboard.press('v'); await pg.wait_for_timeout(100)
        # geometry, using the ship's axes: screen position of a world point
        PROJ = """const proj=(px,py,pz)=>{ const S=ship, dx=px-S.x, dy=py-S.y, dz=pz-S.z, f=pilotFocal();
              const fw=dx*S.fx+dy*S.fy+dz*S.fz; return [W/2+f*(dx*S.rx+dy*S.ry+dz*S.rz)/fw, H/2-f*(dx*S.ux+dy*S.uy+dz*S.uz)/fw]; };"""
        r['starboard point on screen right, roof point above']=await pg.evaluate("()=>{ "+PROJ+""" const S=ship;
            const a=proj(S.x+100*S.fx+40*S.rx, S.y+100*S.fy+40*S.ry, S.z+100*S.fz+40*S.rz), b=proj(S.x+100*S.fx+40*S.ux, S.y+100*S.fy+40*S.uy, S.z+100*S.fz+40*S.uz);
            return [a[0] > W/2, b[1] < H/2] }""")
        async def turn(key, idx, sign, what):
            r[what]=await pg.evaluate("async()=>{ "+PROJ+f""" setAttitude(0); paused=false; const S=ship; const T=[S.x+300*S.fx+60*S.rx, S.y+300*S.fy+60*S.ry, S.z+300*S.fz+60*S.rz];
                const before=proj(...T); window.dispatchEvent(new KeyboardEvent('keydown',{{key:'{key}'}})); await new Promise(r=>setTimeout(r,120)); window.dispatchEvent(new KeyboardEvent('keyup',{{key:'{key}'}}));
                const after=proj(...T); return [Math.round(before[{idx}]), Math.round(after[{idx}]), {sign}*(after[{idx}]-before[{idx}]) > 0] }}""")
        await turn('d', 0, -1, 'D yaws right (target drifts left)')
        await turn('w', 1, -1, 'W nose down (target ahead moves up)')
        await turn('s', 1, 1, 'S nose up (target ahead moves down)')
        await turn('e', 1, -1, 'E rolls right (target on the right rises)')
        # thrust forward from rest: prograde ends up near the centre of view
        r['prograde after forward burn (x vs centre)']=await pg.evaluate("""async()=>{ """+PROJ+""" resetShip(); setAttitude(0.3); turnShip('pitch',0.4); resumeClock(); setThrottleFromKeys(1); await new Promise(r=>setTimeout(r,800)); setThrottleFromKeys(0);
            const [vx,vy,vz]=frameVelocity(); const p=proj(ship.x+vx*1000, ship.y+vy*1000, ship.z+vz*1000); return [Math.round(p[0]), Math.round(p[1]), Math.round(W/2), Math.round(H/2)] }""")
        # pinch-zoom equivalent and double tap
        await pg.evaluate("pilotZoom=2"); r['zoom narrows FOV']=await pg.evaluate("Math.round(2*Math.atan((W/2)/pilotFocal())*180/Math.PI)")
        # tap the small map -> back to the map
        mm=await pg.evaluate("[mini.x+mini.size/2, mini.y+mini.size/2]"); await pg.mouse.click(mm[0], mm[1]); await pg.wait_for_timeout(100)
        r['tap small map -> map']=await pg.evaluate('viewMode')
        await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(100)
        sb=await pg.evaluate("[sideBox.x+sideBox.w/2, sideBox.y+sideBox.h/2]"); await pg.mouse.click(sb[0], sb[1]); await pg.wait_for_timeout(100)
        r['tap side view -> map']=await pg.evaluate('viewMode')
        # menu from pilot view shows the map, launch returns to pilot
        await pg.evaluate("setView('pilot')"); await pg.click('#menuBtn'); await pg.wait_for_timeout(200)
        r['menu over pilot draws map (menu open, viewMode kept)']=await pg.evaluate("[menuOpen(), viewMode]")
        await pg.click('.galaxy-pick [data-galaxy=ell]'); await pg.wait_for_timeout(200); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        r['elliptical: new sky generated']=await pg.evaluate("[skyKey, viewMode]")
        await pg.evaluate("const q=document.getElementById('qSlider'); q.value=0.75; q.dispatchEvent(new Event('input'))"); await pg.wait_for_timeout(1200)
        r['q changed -> sky regenerated']=await pg.evaluate("skyKey")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors:', errs); await b.close()
asyncio.run(main())
