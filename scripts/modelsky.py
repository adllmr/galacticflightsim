import asyncio
from playwright.async_api import async_playwright
STAT="""()=>{ const r=sky2.r, c=[0,0,0,0,0,0,0,0], lims=[0,1,2,3,4,5,6,6.5]; const col=new Array(6).fill(0); let real=0;
  for(let i=0;i<sky2.n;i++){ const d2=(r[3*i]**2+r[3*i+1]**2+r[3*i+2]**2)/(PC*PC); const m=sky2.M[i]+2.5*Math.log10(Math.max(d2,1e-4)/100);
    lims.forEach((l,j)=>{ if(m<l) c[j]++; }); if(m<6.5){ const bv=SKY_BV0+(sky2.col[i]+0.5)*SKY_BVSTEP; col[bv<-0.02?0:bv<0.3?1:bv<0.58?2:bv<0.81?3:bv<1.4?4:5]++; } real+=sky2.real[i]; }
  const t=col.reduce((a,b)=>a+b,0); return {mlim:+sky2.mlim.toFixed(2), counts:c, mix_BAFGKM:col.map(v=>Math.round(100*v/t)), real} }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        print('real sky at the Sun   ', await pg.evaluate(STAT))
        for name,dx in [('model at the Sun',[0.06,0,0]),('model 1 kpc in',[-30,0,0]),('model 1 kpc out',[30,0,0]),('model 300 pc up',[0.06,0,9])]:
            await pg.evaluate(f"(()=>{{ const p=sunPos(); ship.x=p.x+{dx[0]}; ship.y=p.y+{dx[1]}; ship.z=p.z+{dx[2]}; shipJumps++; }})()"); await pg.wait_for_timeout(1500)
            print(f'{name:22}', await pg.evaluate(STAT))
        await pg.evaluate("(()=>{ ship.x=30; ship.y=0; ship.z=0; shipJumps++; })()"); await pg.wait_for_timeout(1500)
        print('bulge 1 kpc           ', await pg.evaluate(STAT))
        print('target counts 4,14,52,185,550,1720,5173,9116; mix 17,22,13,4,31,13'); print('errors',errs); await b.close()
asyncio.run(main())
