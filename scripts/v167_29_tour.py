"""v167.29: the guided tour run headless, logging each 2.5 s and a screenshot at each step. Usage: v167_29_tour.py <first step> <start lp> <max s> <tag>
(e.g. 0 earth 3500 tf: the whole tour, ~25 min headless; 12 sun 2200 t3: legs 3-5 from the Sun). Shots to $OUT (default /tmp/)."""
import asyncio, time, sys
from playwright.async_api import async_playwright
import os; OUT=os.environ.get('OUT', '/tmp/')
start=int(sys.argv[1]); lp=sys.argv[2]; tmax=float(sys.argv[3]); tag=sys.argv[4]
Q="""[TOUR.on, TOUR.i, +TOUR.age.toFixed(1), WARP_NAMES[warpEff], sasMode, +throttle.toFixed(2), $('frameBtn').textContent.slice(7,30), +(flightTime*MYR).toFixed(4),
 [sgraBody(), tourSat('NGC 5139'), tourSat('Bootes I')].map(k => [+(tourDist(k)/PC).toPrecision(4), +tourSpeed(k).toPrecision(4)]), +(tourDist(sgraBody())/RS_U).toPrecision(4),
 node ? [node.exec, node.basis, !!node.corr] : null, nodeQ.length, J.busy, $("nodeToast").textContent.slice(0,80), Math.round(fuel)]"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror',lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate(f"NEB.qFix = 4; GLD.qFix = 4; tourStart({start}, '{lp}')"); t0=time.time(); last=-1
        while time.time()-t0 < tmax:
            await pg.wait_for_timeout(2500)
            r=await pg.evaluate(Q); print(round(time.time()-t0), r, flush=True)
            if r[1]!=last: await pg.screenshot(path=OUT+f'{tag}_{r[1]}.png'); last=r[1]
            if not r[0]: break
        print(errs); await b.close()
asyncio.run(main())
