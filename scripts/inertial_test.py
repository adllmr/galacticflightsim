import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.evaluate("launch(); paused=true")
        r={}
        # no rotation: heading constant in the inertial frame, turning at -Omega in the bar frame
        r['no input, 600 ticks: bar-frame heading change / expected -Omega*Dt*600; inertial heading change']=await pg.evaluate("""()=>{ setAttitude(0.3); let th=0;
            const h0=Math.atan2(ship.fy,ship.fx); for(let i=0;i<600;i++){ tick(); th+=Omega*Dt; } const h1=Math.atan2(ship.fy,ship.fx);
            return [+(h1-h0).toFixed(6), +(-th).toFixed(6), +((h1+th)-h0).toExponential(1)] }""")
        # with the nose pitched up: the tilt out of the plane is unchanged (rotation about z only)
        r['pitched 30 deg: fz before/after 600 ticks']=await pg.evaluate("""()=>{ setAttitude(0); turnShip('pitch',0.5236); orthonormalise(); const a=ship.fz; for(let i=0;i<600;i++) tick(); return [+a.toFixed(6), +ship.fz.toFixed(6)] }""")
        r['kill rot then: heading fixed inertially (inertial heading change over 600 ticks)']=await pg.evaluate("""()=>{ setAttitude(0); ship.wy=0.01; setSas('kill'); for(let i=0;i<60;i++) tick(); let th=0; const h0=Math.atan2(ship.fy,ship.fx);
            for(let i=0;i<600;i++){ tick(); th+=Omega*Dt; } setSas('off'); return +(Math.atan2(ship.fy,ship.fx)+th-h0).toExponential(1) }""")
        for mode in ['pro','retro']:
            for fr in [True, False]:
                res=await pg.evaluate(f"""()=>{{ frameCheckbox.checked={str(fr).lower()}; frameCheckbox.dispatchEvent(new Event('change')); setAttitude(2.0); turnShip('pitch',0.7); orthonormalise(); ship.vx=0.3; ship.vy=0.1; ship.vz=0.15; setSas('{mode}');
                    const ang=()=>{{ const [vx,vy,vz]=frameVelocity(), v=Math.hypot(vx,vy,vz), sg={'1' if mode=='pro' else '-1'}/v; return Math.acos(Math.max(-1,Math.min(1,(ship.fx*vx+ship.fy*vy+ship.fz*vz)*sg)))*180/Math.PI }};
                    for(let i=0;i<300;i++) tick(); const hold=[]; for(let i=0;i<600;i++){{ tick(); hold.push(ang()); }} setSas('off'); frameCheckbox.checked=true; frameCheckbox.dispatchEvent(new Event('change'));
                    return +Math.max(...hold).toFixed(3) }}""")
                r[f'{mode} ({"rotating" if fr else "inertial"} frame): max angle off over 10 s after 5 s']=res
        await pg.evaluate("paused=false")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
