import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        r=await pg.evaluate("""()=>{ const N=200000, S=sampleStars(N, skyRMax(), a, 7, 0, Omega); const zb=[0,0.15,0.4,1,3];
            const cnt=[0,0,0,0]; let tot=0; for(let k=0;k<N;k++){ const x=S.pos[3*k],y=S.pos[3*k+1],z=Math.abs(S.pos[3*k+2])*KPC, R=Math.hypot(x,y)*KPC; if(R<3.5||R>4.5) continue; for(let i=0;i<4;i++) if(z>=zb[i]&&z<zb[i+1]) cnt[i]++; }
            // reference: integrate density over the same annulus (R, phi, z) finely
            const ref=[0,0,0,0]; for(let iR=0;iR<40;iR++){ const R=(3.5+(iR+.5)/40)/KPC; for(let ip=0;ip<90;ip++){ const ph=(ip+.5)*Math.PI/2/90; const x=R*Math.cos(ph), y=R*Math.sin(ph);
              for(let iz=0;iz<600;iz++){ const z=(iz+.5)*0.005/KPC; const d=density3(x,y,z,a)*R; const zk=(iz+.5)*0.005; for(let i=0;i<4;i++) if(zk>=zb[i]&&zk<zb[i+1]) ref[i]+=d; } } }
            const sc=cnt.reduce((a,b)=>a+b), sr=ref.reduce((a,b)=>a+b); return [cnt.map(c=>+(c/sc).toFixed(4)), ref.map(c=>+(c/sr).toFixed(4)), sc] }""")
        print('annulus 3.5-4.5 kpc, |z| bins 0-0.15-0.4-1-3 kpc: samples', r[0], ' reference', r[1], ' n', r[2])
        await b.close()
asyncio.run(main())
