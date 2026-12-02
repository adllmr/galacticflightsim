import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for gal in ['bar','ell']:
            r=await pg.evaluate(f"""()=>{{ if(galaxy!=='{gal}') setGalaxy('{gal}'); const N=60000, S=sampleStars(N, skyRMax(), a, 5, N, galaxy==='bar'?Omega:0), K=S.kin;
              const edges=[0,10,20,30,40,60,80,120], h0=new Array(7).fill(0), h1=new Array(7).fill(0), buf=new Float32Array(3);
              for(let k=0;k<N;k++){{ const R0=Math.hypot(S.pos[3*k],S.pos[3*k+1]); starOrbitPos(K,k,1234,buf,0); const R1=Math.hypot(buf[0],buf[1]);
                for(let i=0;i<7;i++){{ if(R0>=edges[i]&&R0<edges[i+1]) h0[i]++; if(R1>=edges[i]&&R1<edges[i+1]) h1[i]++; }} }}
              let rin=1e9; for(let a=0;a<K.NA;a++) rin=Math.min(rin,K.rTab[a]);
              return [h0,h1,rin, Math.max(...Array.from(K.rTab.slice(0,K.NA)))] }}""")
            print(gal,'sampled per R bin [0,10,20,30,40,60,80,120]:',r[0]); print('     orbits at t=1234          :',r[1]); print('     innermost contour radius min/max', round(r[2],1), round(r[3],1))
        await b.close()
asyncio.run(main())
