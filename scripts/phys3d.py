import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for gal,q,mu in [('bar',0.9,0),('bar',0.72,0),('ell',0.8,0),('ell',0.8,0.5)]:
            r=await pg.evaluate(f"""()=>{{ if(galaxy!=='{gal}') setGalaxy('{gal}'); if(galaxy==='bar') qzBar={q}; else {{ qEll={q}; muBH={mu}; }}
              // 1. gradient check at random 3D points
              let worst=0; const h=1e-3;
              for(let i=0;i<300;i++){{ const x=(Math.random()-.5)*800,y=(Math.random()-.5)*800,z=(Math.random()-.5)*600;
                grav(x,y,a,z); const g=[gX,gY,gZ];
                const n=[-(Phi(x+h,y,a,z)-Phi(x-h,y,a,z))/(2*h), -(Phi(x,y+h,a,z)-Phi(x,y-h,a,z))/(2*h), -(Phi(x,y,a,z+h)-Phi(x,y,a,z-h))/(2*h)];
                const err=Math.hypot(g[0]-n[0],g[1]-n[1],g[2]-n[2])/Math.hypot(...n); worst=Math.max(worst,err); }}
              // 2. midplane identical to 2D: compare to z-free call
              let mid=0; for(let i=0;i<100;i++){{ const x=(Math.random()-.5)*800,y=(Math.random()-.5)*800; grav(x,y,a); const a1=[gX,gY,gZ]; grav(x,y,a,0); mid=Math.max(mid,Math.abs(a1[0]-gX)+Math.abs(a1[1]-gY)+Math.abs(a1[2])); }}
              // 3. Jacobi constant along an inclined orbit (constant pattern speed)
              const Om = galaxy==='bar'?Omega:0;
              const s={{x:0,y:-R_CR*0.9,z:0,vx:0.25,vy:0.1,vz:0.35,a,Om,OmD:0,th:0,gOK:false}};
              const EJ=(s)=>0.5*(s.vx**2+s.vy**2+s.vz**2)+PhiEff(s.x,s.y,a,Om,s.z);
              const E0=EJ(s); let dE=0, zmax=0;
              for(let i=0;i<200;i++){{ integrate(s,500); dE=Math.max(dE,Math.abs(EJ(s)-E0)/Math.abs(E0)); zmax=Math.max(zmax,Math.abs(s.z)); }}
              // 4. a planar orbit stays exactly planar
              const p={{x:0,y:-R_CR,z:0,vx:0.1,vy:0,vz:0,a,Om,OmD:0,th:0,gOK:false}}; integrate(p,20000);
              return [worst, mid, dE, zmax, p.z, p.vz] }}""")
            print(f'{gal} q={q} mu={mu}: grad rel err {r[0]:.1e}; midplane diff {r[1]:.1e}; Jacobi drift {r[2]:.1e} over t=10000 (|z|max {r[3]:.0f}); planar z after 2000: {r[4]}, {r[5]}')
        # Lagrange vertical stability
        r=await pg.evaluate("()=>{ setGalaxy('bar'); return LP_KEYS.map(k=>[k,LPs[k].stable,LPs[k].stableZ]) }")
        print('LP stability (planar+vertical, vertical):', r)
        print('errors', errs); await b.close()
asyncio.run(main())
