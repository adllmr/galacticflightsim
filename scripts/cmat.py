import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        C=await pg.evaluate("""()=>{ skyNorm(); const S=ship, mls=[0,1,2,3,4,5,6,6.5,7];
          // directions: Fibonacci sphere; radii: log-spaced shells
          const ND=600, dirs=[]; for(let k=0;k<ND;k++){ const z=1-2*(k+0.5)/ND, r=Math.sqrt(1-z*z), ph=k*Math.PI*(3-Math.sqrt(5)); dirs.push([r*Math.cos(ph), r*Math.sin(ph), z]); }
          const out=[];
          for(let b=0;b<SKY_NB;b++){ const M0=SKY_M0+b, row=new Array(mls.length).fill(0);
            const rmax=Math.min(4000, 10**((7-(M0-0.5)+5)/5));
            const NR=80; for(let i=0;i<NR;i++){ const r1=rmax*i/NR, r2=rmax*(i+1)/NR, r=0.5*(r1+r2), dV=4/3*Math.PI*(r2**3-r1**3)/ND;
              let w=0; for(const d of dirs) w+=skyW(b, S.x+d[0]*r*PC, S.y+d[1]*r*PC, S.z+d[2]*r*PC);
              const N=w*dV;   // stars in shell
              for(let j=0;j<mls.length;j++){ // fraction of the bin (M uniform +-0.5) with m < ml
                const Mlim=mls[j]-5*Math.log10(r/10); const f=Math.max(0,Math.min(1, Mlim-(M0-0.5))); row[j]+=N*f; } }
            out.push(row); }
          return out }""")
        json.dump(C,open('sky/C.json','w')); await b.close()
        import numpy as np; C=np.array(C); print('model cumulative counts:',np.round(C.sum(0)).astype(int).tolist())
asyncio.run(main())
