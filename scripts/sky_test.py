import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
COUNT="""()=>{ const r=sky2.r, c=[0,0,0,0,0,0,0,0], lims=[1,2,3,4,5,6,6.5,7]; let near=0;
  for(let i=0;i<sky2.n;i++){ const d2=(r[3*i]**2+r[3*i+1]**2+r[3*i+2]**2)/(PC*PC); const m=sky2.M[i]+2.5*Math.log10(Math.max(d2,1e-4)/100);
    lims.forEach((l,j)=>{ if(m<l) c[j]++; }); }
  return {n: sky2.n, mlim:+sky2.mlim.toFixed(2), counts:c, shown: skyInfo.shown} }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        print('Sun at launch:', await pg.evaluate(COUNT), ' target [14,52,185,550,1720,5173,9116,16064(<7: beyond limit)]')
        await pg.wait_for_timeout(5000)
        print('Sun after 5 s:', await pg.evaluate(COUNT))
        r=await pg.evaluate("""()=>{ paused=true; const res={}; let t0=performance.now(); for(let i=0;i<60;i++) tick(); res.tick=(performance.now()-t0)/60;
            t0=performance.now(); for(let i=0;i<30;i++) draw(performance.now()); res.draw=(performance.now()-t0)/30; paused=false; return res }""")
        print('ms per tick / per pilot frame:', {k:round(v,2) for k,v in r.items()})
        await pg.screenshot(path=SH+'sky_sun.png')
        await pg.evaluate("setSas('north')"); await pg.wait_for_timeout(5000); await pg.screenshot(path=SH+'sky_north.png'); await pg.evaluate("setSas('off')")
        # warp levels
        for w in range(2,8):
            await pg.evaluate(f"setWarp({w})"); await pg.wait_for_timeout(2500)
            print('warp', await pg.evaluate("WARP_LEVELS[warpIdx]"), await pg.evaluate(COUNT), 'tick ms', await pg.evaluate("()=>{ const t0=performance.now(); for(let i=0;i<20;i++) tick(); return +((performance.now()-t0)/20).toFixed(2) }"))
        await pg.evaluate("setWarp(WARP_ONE)")
        for name,pos in [('bulge 1 kpc',[30,0,0]),('inner disc 4 kpc',[0,120,0]),('above plane 1 kpc',[246,0,30]),('halo 10 kpc up',[246,0,300]),('outer disc 15 kpc',[450,0,0])]:
            await pg.evaluate(f"ship.x={pos[0]};ship.y={pos[1]};ship.z={pos[2]}; shipJumps++; pathDirty=true"); await pg.wait_for_timeout(1500)
            print(name, await pg.evaluate(COUNT), 'tick ms', await pg.evaluate("()=>{ const t0=performance.now(); for(let i=0;i<20;i++) tick(); return +((performance.now()-t0)/20).toFixed(2) }"))
            if 'bulge' in name: await pg.screenshot(path=SH+'sky_bulge.png')
        await pg.evaluate("setGalaxy('ell'); selectLP('loop'); launch()"); await pg.wait_for_timeout(2500)
        print('elliptical:', await pg.evaluate(COUNT))
        await pg.evaluate("setGalaxy('bar'); launch()"); await pg.wait_for_timeout(2500)
        print('barred L5:', await pg.evaluate(COUNT))
        print('errors', errs); await b.close()
asyncio.run(main())
