import asyncio, math
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':600,'height':600},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        print('warp at launch:', await pg.evaluate("[Dt, document.getElementById('warpValue').textContent, warpIdx]"))
        print('handedness r = u x f ?', await pg.evaluate("(()=>{const S=ship; const c=[S.uy*S.fz-S.uz*S.fy, S.uz*S.fx-S.ux*S.fz, S.ux*S.fy-S.uy*S.fx]; return [c[0]-S.rx,c[1]-S.ry,c[2]-S.rz].map(v=>+v.toFixed(3))})()"))
        print('pool:', await pg.evaluate("(()=>{let r=0,vis=0,c=[0,0,0,0,0,0,0]; const L=[0,1,2,3,4,5,6.5]; for(let i=0;i<sky2.n;i++){ const d2=(sky2.r[3*i]**2+sky2.r[3*i+1]**2+sky2.r[3*i+2]**2)/(PC*PC); const m=sky2.M[i]+2.5*Math.log10(Math.max(d2,1e-4)/100); if(sky2.real[i]) r++; L.forEach((l,j)=>{if(m<l)c[j]++}); } return {n:sky2.n, real:r, cum:c, readout: document.getElementById('readout').textContent.replace(/\\n/g,' | ')} })()"))
        print('   real sky brighter than 0,1,2,3,4,5,6.5: ~4, 14, 52, 185, 550, 1720, 9100')
        # point at Orion (l=199.8, b=-9) and at Sgr/centre and Cygnus, north up
        for name,l,bb in [('orion',200,-14),('big_dipper',140,55),('scorpius_centre',355,8),('cygnus',80,2)]:
            await pg.evaluate(f"""(()=>{{ const l={l}*Math.PI/180, b={bb}*Math.PI/180; const X=Math.cos(b)*Math.cos(l), Y=Math.cos(b)*Math.sin(l), Z=Math.sin(b);
              const R=Math.hypot(ship.x,ship.y), sx=ship.x/R, sy=ship.y/R, tx=-sy, ty=sx;
              const f=[-X*sx+Y*tx, -X*sy+Y*ty, -Z]; let u=[0,0,-1]; const d=u[0]*f[0]+u[1]*f[1]+u[2]*f[2]; u=u.map((v,k)=>v-d*f[k]); const n=Math.hypot(...u); u=u.map(v=>v/n);
              const r=[u[1]*f[2]-u[2]*f[1], u[2]*f[0]-u[0]*f[2], u[0]*f[1]-u[1]*f[0]];
              Object.assign(ship,{{fx:f[0],fy:f[1],fz:f[2],ux:u[0],uy:u[1],uz:u[2],rx:r[0],ry:r[1],rz:r[2],wy:0,wp:0,wr:0}}); }})()""")
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=SH+f'real_{name}.png')
        # 30 s at 1x: still mostly real
        await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(3000)
        print('after 3 s at 1x: real', await pg.evaluate("(()=>{let r=0; for(let i=0;i<sky2.n;i++) r+=sky2.real[i]; return [r, sky2.n]})()"))
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(100 * YR))"); await pg.wait_for_timeout(4000)
        print('after 4 s at 500x: real', await pg.evaluate("(()=>{let r=0; for(let i=0;i<sky2.n;i++) r+=sky2.real[i]; return [r, sky2.n, +(Math.hypot(ship.x-sunPos().x, ship.y-sunPos().y)*KPC*1000).toFixed(0)]})()"))
        print('errors', errs); await b.close()
asyncio.run(main())
