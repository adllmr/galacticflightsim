import asyncio, math
import numpy as np
from playwright.async_api import async_playwright
Rc=50.0
def phi_bar(x,y,z,a,q):
    T=np.sqrt(Rc**2+y**2+z**2/q**2); F=lambda c: c*np.log(c**2+T**2)+2*T*np.arctan(c/T); return (F(x+a)-F(x-a))/(4*a)
def phi_pro(x,y,z,q): return 0.5*np.log(Rc**2+x**2+(y**2+z**2)/q**2)
def lap(f,x,y,z,h=0.5): return (f(x+h,y,z)+f(x-h,y,z)+f(x,y+h,z)+f(x,y-h,z)+f(x,y,z+h)+f(x,y,z-h)-6*f(x,y,z))/h**2
def regions(x,y,z):
    r=np.sqrt(x*x+y*y+z*z); el=np.abs(z)/np.maximum(r,1e-9); az=np.arctan2(np.abs(y),np.abs(x))
    return np.digitize(r,[50,100,200,400])*6+np.digitize(el,[0.3,0.7])*2+(az>math.pi/4).astype(int)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        # 2. steadiness and match to the density, 3. kinematics
        for gal,q in [('bar',0.9),('bar',0.71),('ell',0.85)]:
            res=await pg.evaluate(f"""()=>{{ if(galaxy!=='{gal}') setGalaxy('{gal}'); if('{gal}'==='bar') qzBar={q}; else qEll={q};
               const N=60000, OmB = galaxy==='bar'?Omega:0, t0=performance.now(); const S=sampleStars(N, skyRMax(), a, 5, N, OmB); const ms=performance.now()-t0;
               const out={{OmB, ms, rMax:skyRMax(), a}}; const buf=new Float32Array(3*N);
               for (const t of [0, 3000, 12000]) {{ for(let k=0;k<N;k++) starOrbitPos(S.kin,k,t,buf,3*k); out['t'+t]=Array.from(buf); }}
               // kinematics: mean angular speed of guiding centres by radius (rotating frame), from two nearby times
               const b1=new Float32Array(3*N), b2=new Float32Array(3*N); for(let k=0;k<N;k++){{ starOrbitPos(S.kin,k,1000,b1,3*k); starOrbitPos(S.kin,k,1001,b2,3*k); }}
               const bins=[[60,120],[140,170],[190,220],[260,360]], mean=[];
               for (const [r1,r2] of bins) {{ let s=0,n=0,om=0; for(let k=0;k<N;k++){{ const l=S.kin.lev[k]|0, R=Math.hypot(b1[3*k],b1[3*k+1]); if(R<r1||R>r2) continue;
                  let d=Math.atan2(b2[3*k+1],b2[3*k])-Math.atan2(b1[3*k+1],b1[3*k]); d=Math.atan2(Math.sin(d),Math.cos(d)); s+=d*S.kin.sense[k]; n++; }}
                  // expected: azimuthally averaged Omega_c(R) - Omega_bar at the bin centre
                  const R=(r1+r2)/2; let g=0; for(let m=0;m<64;m++){{ const ph=(m+.5)*Math.PI/32; grav(R*Math.cos(ph),R*Math.sin(ph),a); g+=-(gX*Math.cos(ph)+gY*Math.sin(ph)); }}
                  mean.push([r1,r2,s/n,Math.sqrt(g/64/R)-OmB]); }}
               out.mean=mean;
               // one star: radial and vertical oscillation periods vs 2 pi / kappa and 2 pi / nu
               const k=12345, K=S.kin, ts=[], rr=[], zz=[]; const o=new Float32Array(3);
               for(let t=0;t<20000;t+=5){{ starOrbitPos(K,k,t,o,0); rr.push(Math.hypot(o[0],o[1])); zz.push(o[2]); }}
               out.osc=[K.kap[k],K.nu[k],rr,zz]; return out }}""")
            P0=np.array(res['t0']).reshape(-1,3); rMax=res['rMax']; aV=res['a']
            f=(lambda u,v,w: phi_bar(u,v,w,aV,q)) if gal=='bar' else (lambda u,v,w: phi_pro(u,v,w,q))
            n=150; g=(np.arange(n)+0.5)*rMax/n; X,Y,Z=np.meshgrid(g,g,g,indexing='ij'); R3=np.sqrt(X**2+Y**2+Z**2)
            rho=np.where(R3<=rMax,np.maximum(lap(f,X,Y,Z),0),0)
            ref=np.bincount(regions(X,Y,Z).ravel(),weights=rho.ravel(),minlength=30); ref/=ref.sum(); ok=ref>0.002
            print(f'{gal} q={q}: orbit tables built in {res["ms"]:.0f} ms for 60k stars (sampling included)')
            for t in [0,3000,12000]:
                P=np.array(res['t%d'%t]).reshape(-1,3); smp=np.bincount(regions(*P.T),minlength=30)/len(P)
                rel=np.abs(smp[ok]/ref[ok]-1)
                print(f'   t={t:>5}: 30 regions vs density: median |diff| {np.median(rel):.1%}, 90th pct {np.percentile(rel,90):.1%}')
            for r1,r2,m,e in res['mean']:
                print(f'   R {r1}-{r2}: mean angular speed (bar frame) {m:+.5f}, expected Omega_c - Omega_bar {e:+.5f}')
            ka,nu,rr,zz=res['osc']; dtv=5
            def period(sig):
                s=np.array(sig)-np.mean(sig); F=np.abs(np.fft.rfft(s)); fr=np.fft.rfftfreq(len(s),dtv); return 1/fr[np.argmax(F[1:])+1]
            print(f'   one star: radial period {period(rr):.0f} (2pi/kappa {2*math.pi/ka:.0f}), vertical period {period(zz):.0f} (2pi/nu {2*math.pi/nu:.0f})')
        print('errors', errs); await b.close()
asyncio.run(main())
