import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        r=await pg.evaluate("""()=>{ launch(); paused=true; const top=()=>{ const c=Math.cos(theta), s=Math.sin(theta); return noseTurn(v=>[v[0]*c-v[1]*s, v[0]*s+v[1]*c]) };
           const side=()=>noseTurn(v=>[v[0], -v[2]]); const out={};
           setAttitude(0); keyIn.right=true; tick(); keyIn.right=false; out['yaw right, top view (expect +1)']=+top().toFixed(2);
           setAttitude(0); keyIn.down=true; tick(); keyIn.down=false; out['nose up, side view (expect -1: anticlockwise)']=+side().toFixed(2); out['nose up, top view (expect 0)']=+top().toFixed(2);
           setAttitude(Math.PI); keyIn.down=true; tick(); keyIn.down=false; out['nose up while facing -x, side view (expect +1)']=+side().toFixed(2);
           setAttitude(0.3); setSas('north'); const seq=[]; for(let i=0;i<8;i++){ tick(); seq.push(+top().toFixed(2)); } out['north from rest, level: top-view flame per tick']=seq.join(' ');
           let on=0; for(let i=0;i<600;i++){ tick(); if(top()!==0||side()!==0) on++; } out['then, ticks with a flame shown in 600']=on;
           setWarp(oldWarp(10)); const seq2=[]; for(let i=0;i<8;i++){ tick(); seq2.push(+top().toFixed(2)); } out['warp 1x -> 10x: flame per tick']=seq2.join(' ');
           setSas('off'); return out }""")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
