import asyncio, json
from playwright.async_api import async_playwright
import sys
SPEED=sys.argv[1] if len(sys.argv)>1 else '0.2'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.evaluate(("setGalaxy('ell'); selectLP('box'); launch(); setWarp([1,2,5,10,25,50].indexOf(Math.round(SPEED/0.2))); setView('pilot'); setAttitude(Math.PI/2)").replace('SPEED',SPEED))
        # record the glow light at a few screen points every frame for 8 s, and the map sequence
        r=await pg.evaluate("""async()=>{ const out=[]; const t0=performance.now();
           while(performance.now()-t0<8000){ await new Promise(r=>requestAnimationFrame(r));
             if(!glow.buf) continue; const w=glow.w,h=glow.h; const at=(fx,fy)=>glow.buf[3*((fy*h|0)*w+(fx*w|0))+1]*GLOW_GAIN;
             out.push([simTime, at(.5,.5), at(.2,.5), at(.5,.2), skyGlow.maps.length, +skyGlow.wt.toFixed(3), Math.hypot(ship.x,ship.y,ship.z)]); }
           return {out, lat: skyGlow.latency} }""")
        out=r['out']; print('frames', len(out), 'map latency s', round(r['lat'],3))
        # relative frame-to-frame changes (glow is recomputed every other frame)
        import math
        worst=[0,0,0]
        for a,b2 in zip(out,out[1:]):
            for j in range(3):
                x,y=a[1+j],b2[1+j]
                if x>0 and y>0: worst[j]=max(worst[j],abs(math.log(y/x)))
        print('largest frame-to-frame change in glow (log ratio) at centre/left/top:', [round(w,3) for w in worst])
        big=[(i,o) for i,(a,o) in enumerate(zip(out,out[1:])) if a[1]>0 and o[1]>0 and abs(math.log(o[2]/a[2]))>0.05]
        for i,o in big[:4]: print('  jump at frame',i, [round(v,3) if isinstance(v,float) else v for v in out[i]], '->', [round(v,3) if isinstance(v,float) else v for v in o])
        print('ship radius range', round(min(o[6] for o in out)), round(max(o[6] for o in out)), ' maps held:', sorted(set(o[4] for o in out)))
        print('errors', errs); await b.close()
asyncio.run(main())
