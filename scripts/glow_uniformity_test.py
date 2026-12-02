import asyncio
from playwright.async_api import async_playwright
# An isotropic sky (stars uniform on a large sphere around the ship) must give uniform glow.
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for (w,h) in [(393,852),(1280,800)]:
            pg=await b.new_page(viewport={'width':w,'height':h}); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
            r=await pg.evaluate("""async()=>{ launch(); paused=true; setView('pilot'); await new Promise(r=>setTimeout(r,1500));
              const N=STAR_N+GLOW_N, pos=new Float32Array(3*N), lum=new Float32Array(N).fill(1), tint=new Uint8Array(N).fill(60);
              for(let i=0;i<N;i++){ const u=2*Math.random()-1, t=2*Math.PI*Math.random(), s=Math.sqrt(1-u*u), R=3000;
                pos[3*i]=ship.x+R*s*Math.cos(t); pos[3*i+1]=ship.y+R*s*Math.sin(t); pos[3*i+2]=R*u; }
              sky={pos,lum,tint}; skyKey=skyReqKey=skyKeyNow(); glowTick=0; drawPilot();
              // mean light (before blur effects matter) in a centre box vs boxes towards the edges
              const {w,h,buf}=glow; const box=(fx0,fx1,fy0,fy1)=>{let s=0,n=0; for(let y=Math.floor(fy0*h);y<Math.floor(fy1*h);y++) for(let x=Math.floor(fx0*w);x<Math.floor(fx1*w);x++){s+=buf[3*(y*w+x)+1];n++;} return s/n;};
              const c=box(.4,.6,.45,.55), side=box(.03,.15,.45,.55), top=box(.4,.6,.06,.14), corner=box(.03,.15,.06,.14);
              return [side/c, top/c, corner/c] }""")
            print(f'{w}x{h}: uniform sky, glow relative to centre:  side {r[0]:.2f}  top {r[1]:.2f}  corner {r[2]:.2f}   (should all be ~1)')
            await pg.close()
        await b.close()
asyncio.run(main())
