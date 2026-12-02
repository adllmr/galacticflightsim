import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.evaluate("launch(); paused=true")
        r={}
        # inertia: 1 s of yaw input, then release: keeps turning at the rate reached
        r['yaw 60 ticks: rate rad/s, then 60 ticks coasting: turned (rad)']=await pg.evaluate("""()=>{ setAttitude(0); keyIn.right=true; for(let i=0;i<60;i++) tick(); keyIn.right=false;
            const w=ship.wy*60, h0=Math.atan2(ship.fy,ship.fx); for(let i=0;i<60;i++) tick(); const h1=Math.atan2(ship.fy,ship.fx); return [+w.toFixed(3), +(h1-h0).toFixed(3)] }""")
        r['kill rot: ticks to stop (expect ~60)']=await pg.evaluate("""()=>{ setSas('kill'); let n=0; while((Math.abs(ship.wy)>1e-12||ship.wp||ship.wr) && n<1000){ tick(); n++; } setSas('off'); return n }""")
        r['manual input overrides SAS']=await pg.evaluate("""()=>{ setAttitude(0); setSas('kill'); keyIn.right=true; for(let i=0;i<30;i++) tick(); keyIn.right=false; const w=ship.wy; setSas('off'); return w>0 }""")
        # prograde / retrograde hold: give the ship a velocity, point elsewhere, tumble it, then SAS
        for mode in ['pro','retro']:
            res=await pg.evaluate(f"""()=>{{ setAttitude(2.0); turnShip('pitch',0.7); orthonormalise(); ship.vx=0.3; ship.vy=0.1; ship.vz=0.15; ship.wy=0.01; ship.wr=0.02; setSas('{mode}');
                const ang=()=>{{ const [vx,vy,vz]=frameVelocity(), v=Math.hypot(vx,vy,vz), sg={'1' if mode=='pro' else '-1'}/v; return Math.acos(Math.max(-1,Math.min(1,(ship.fx*vx+ship.fy*vy+ship.fz*vz)*sg)))*180/Math.PI }};
                const tr=[]; let peak=0; for(let i=0;i<900;i++){{ tick(); if(i%60===59) tr.push(+ang().toFixed(1)); }}
                const hold=[]; for(let i=0;i<600;i++){{ tick(); hold.push(ang()); }} setSas('off');
                return [tr, +Math.max(...hold).toFixed(3), +(Math.hypot(ship.wy,ship.wp)*60).toFixed(4)] }}""")
            r[f'{mode}: angle to target each second (deg), then max over next 10 s, final rate rad/s']=res
        # inertial frame prograde
        r['pro in inertial frame']=await pg.evaluate("""()=>{ frameCheckbox.checked=false; frameCheckbox.dispatchEvent(new Event('change')); setAttitude(0); setSas('pro'); for(let i=0;i<900;i++) tick();
            const [vx,vy,vz]=frameVelocity(), v=Math.hypot(vx,vy,vz); const a=Math.acos((ship.fx*vx+ship.fy*vy+ship.fz*vz)/v)*180/Math.PI; setSas('off'); frameCheckbox.checked=true; frameCheckbox.dispatchEvent(new Event('change')); return +a.toFixed(2) }""")
        # at rest: prograde undefined -> behaves as kill rot
        r['pro at rest (rate after 2 s)']=await pg.evaluate("""()=>{ resetShip(); ship.wy=0.01; setSas('pro'); for(let i=0;i<120;i++) tick(); setSas('off'); return ship.wy }""")
        # keys and buttons
        await pg.evaluate("paused=false")
        await pg.keyboard.press('t'); r['T']=await pg.evaluate("[sasMode, document.getElementById('sasKill').getAttribute('aria-pressed')]")
        await pg.keyboard.press('p'); r['P']=await pg.evaluate("sasMode"); await pg.keyboard.press('b'); r['B']=await pg.evaluate("sasMode")
        await pg.keyboard.press('b'); r['B again (off)']=await pg.evaluate("sasMode")
        await pg.click('#sasPro'); r['tap prograde button']=await pg.evaluate("[sasMode, document.getElementById('sasPro').getAttribute('aria-pressed')]")
        await pg.click('#sasPro'); r['tap again']=await pg.evaluate("sasMode")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
