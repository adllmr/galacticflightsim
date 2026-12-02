import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
STAT="""()=>{ const r=sky2.r, c=[0,0,0,0,0,0,0,0], lims=[1,2,3,4,5,6,6.5]; const pops=[0,0,0,0]; const col=new Array(16).fill(0); let vis=0, bvs=[];
  for(let i=0;i<sky2.n;i++){ const d2=(r[3*i]**2+r[3*i+1]**2+r[3*i+2]**2)/(PC*PC); const m=sky2.M[i]+2.5*Math.log10(Math.max(d2,1e-4)/100);
    lims.forEach((l,j)=>{ if(m<l) c[j]++; }); if(m<sky2.mlim){ vis++; pops[sky2.type[i]]++; col[sky2.col[i]]++; } }
  const bvmean = col.reduce((s,n,k)=>s+n*(SKY_BV0+(k+0.5)*SKY_BVSTEP),0)/Math.max(1,vis);
  return {mlim:+sky2.mlim.toFixed(2), counts:c, visible:vis, pops_thin_thick_bulge_young:pops, meanBV:+bvmean.toFixed(2), colours_blue_to_red: col.join(' ')} }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=3)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        print('Sun:', await pg.evaluate(STAT)); print('   targets 14,52,185,550,1720,5173,9116')
        await pg.screenshot(path=SH+'cmd_sun.png', clip={'x':0,'y':250,'width':393,'height':350})
        for name,pos in [('1.5 kpc above Sun',[246,0,45]),('bulge 1 kpc',[30,0,0]),('inner disc 4 kpc',[0,120,0])]:
            await pg.evaluate(f"ship.x={pos[0]};ship.y={pos[1]};ship.z={pos[2]}; shipJumps++"); await pg.wait_for_timeout(1500)
            print(name, await pg.evaluate(STAT))
            await pg.screenshot(path=SH+f"cmd_{name.split()[0]}.png", clip={'x':0,'y':250,'width':393,'height':350})
        await pg.evaluate("setGalaxy('ell'); selectLP('loop'); launch()"); await pg.wait_for_timeout(2500)
        print('elliptical', await pg.evaluate(STAT))
        print('palette', await pg.evaluate("SKY_RGB.join(' ')"))
        r=await pg.evaluate("""()=>{ setGalaxy('mw'); launch(); paused=true; for(let i=0;i<3;i++) tick(); const t0=performance.now(); for(let i=0;i<60;i++) tick(); const a=(performance.now()-t0)/60;
            const t1=performance.now(); for(let i=0;i<30;i++) draw(performance.now()); const d=(performance.now()-t1)/30; paused=false; return [+a.toFixed(2), +d.toFixed(2)] }""")
        print('ms per tick, per pilot frame', r)
        print('errors', errs); await b.close()
asyncio.run(main())
