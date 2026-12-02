import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        print('default frame:', await pg.evaluate("[rotatingFrame, document.getElementById('frameBtn').textContent]"))
        print('buttons:', await pg.evaluate("[...document.querySelectorAll('.sasbtn')].map(b=>b.dataset.mode).join(',')"))
        await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        await pg.evaluate("paused=true")
        # angle between nose and target, per mode, after N ticks; run in each frame and at 10x warp
        js = """(o)=>{ const [mode, rot, warp] = o; if (rotatingFrame!==rot) toggleFrame();
          selectLP('sun'); launch(); paused=true; setWarp(warp); ship.wy=0.01; ship.wp=-0.006; ship.wr=0.003; setSas(mode);
          const tgt=()=>{ const S=ship; let d;
            if(mode==='centre') d=[-S.x,-S.y,-S.z]; else if(mode==='anti') d=[S.x,S.y,S.z];
            else if(mode==='north') d=[0,0,1]; else if(mode==='south') d=[0,0,-1];
            else { d=frameVelocity(); if(mode==='retro') d=d.map(v=>-v); }
            const n=Math.hypot(...d); return Math.acos(Math.max(-1,Math.min(1,(S.fx*d[0]+S.fy*d[1]+S.fz*d[2])/n)))*180/Math.PI; };
          const a=[]; for(let s=0;s<15;s++){ for(let i=0;i<60;i++) { tick(); } a.push(+tgt().toFixed(2)); }
          let mx=0; for(let s=0;s<20;s++){ for(let i=0;i<60;i++) tick(); mx=Math.max(mx,tgt()); }
          return [a.slice(0,6), +mx.toFixed(3), +Math.hypot(ship.wy,ship.wp,ship.wr).toExponential(1)] }"""
        for mode in ['pro','retro']:
            for rot in [False, True]:
                for w in [1, 6]:
                    r=await pg.evaluate(js,[mode,rot,w])
                    print(f'{mode:6} rot={rot!s:5} warp idx {w}: deg off each s {r[0]} | max over next 20 s {r[1]} | rate {r[2]}')
        await pg.evaluate("setWarp(oldWarp(1)); if (rotatingFrame) toggleFrame(); setSas('off'); paused=false")
        # keys
        for k,m in [('c','centre'),('o','anti'),('n','north'),('u','south'),('t','kill'),('r','kill')]:
            await pg.keyboard.press(k); print('key',k,'->',await pg.evaluate('sasMode'))
        # HUD shot pointing at anti-centre
        await pg.evaluate("setView('pilot'); setSas('anti')"); await pg.wait_for_timeout(5000)
        await pg.screenshot(path=SH+'hud_anti.png')
        await pg.evaluate("setSas('off')")
        await b.close(); print('errors',errs)
asyncio.run(main())
