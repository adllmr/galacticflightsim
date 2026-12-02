import asyncio, math
import numpy as np
from playwright.async_api import async_playwright
Rc=50.0
def phi_bar(x,y,z,a,q):
    T=np.sqrt(Rc**2+y**2+z**2/q**2); F=lambda c: c*np.log(c**2+T**2)+2*T*np.arctan(c/T); return (F(x+a)-F(x-a))/(4*a)
def phi_pro(x,y,z,q): return 0.5*np.log(Rc**2+x**2+(y**2+z**2)/q**2)
def lap(f,x,y,z,h=0.5): return (f(x+h,y,z)+f(x-h,y,z)+f(x,y+h,z)+f(x,y-h,z)+f(x,y,z+h)+f(x,y,z-h)-6*f(x,y,z))/h**2
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for gal,q in [('bar',0.9),('bar',0.75),('ell',0.85),('ell',0.72)]:
            res=await pg.evaluate(f"""()=>{{ if(galaxy!=='{gal}') setGalaxy('{gal}'); if('{gal}'==='bar') qzBar={q}; else qEll={q};
                const t=performance.now(); const r=sampleStars(80000, skyRMax(), a, 11); return {{pos:Array.from(r.pos), neg:r.negative, cells:r.cells, rMax:skyRMax(), a, ms:performance.now()-t}} }}""")
            P=np.array(res['pos']).reshape(-1,3); rMax=res['rMax']; aV=res['a']
            f=(lambda u,v,w: phi_bar(u,v,w,aV,q)) if gal=='bar' else (lambda u,v,w: phi_pro(u,v,w,q))
            # independent reference: numerical Laplacian of the potential on a 3D grid (one octant, by symmetry)
            n=150; g=(np.arange(n)+0.5)*rMax/n; X,Y,Z=np.meshgrid(g,g,g,indexing='ij'); R3=np.sqrt(X**2+Y**2+Z**2)
            rho=lap(f,X,Y,Z); neg=int((rho[R3<=rMax]<0).sum()); rho=np.where(R3<=rMax,np.maximum(rho,0),0)
            def regions(x,y,z):
                r=np.sqrt(x*x+y*y+z*z); el=np.abs(z)/np.maximum(r,1e-9); az=np.arctan2(np.abs(y),np.abs(x))
                rb=np.digitize(r,[50,100,200,400]); eb=np.digitize(el,[0.3,0.7]); ab=(az>math.pi/4).astype(int)
                return rb*6+eb*2+ab
            ref=np.bincount(regions(X,Y,Z).ravel(),weights=rho.ravel(),minlength=30); ref/=ref.sum()
            smp=np.bincount(regions(*P.T),minlength=30)/len(P)
            ok=ref>0.002; sig=np.sqrt(ref*(1-ref)/len(P)); dev=np.abs(smp-ref)/np.maximum(sig,1e-12)
            rel=np.abs(smp[ok]/ref[ok]-1)
            x,y,z=P.T; rr=np.sqrt(x*x+y*y+z*z); sel=(rr>100)&(rr<400)
            m2=lambda v: np.sqrt(np.mean(v[sel]**2))
            wsel=(R3>100)&(R3<400); mref=lambda V: np.sqrt(np.sum(rho[wsel]*V[wsel]**2)/np.sum(rho[wsel]))
            print(f"{gal} q={q}: sampled {res['ms']:.0f} ms (80k)  negative cells {res['neg']}/{res['cells']} (reference grid: {neg})")
            print(f"   30 regions (radius x height above plane x direction): median |rel diff| {np.median(rel):.1%}, worst {dev[ok].max():.1f} sigma (region {int(np.argmax(np.where(ok,dev,0)))})")
            print(f"   rms x : y : z for 100<r<400   sampled {m2(x):.0f} : {m2(y):.0f} : {m2(z):.0f}   expected {mref(X):.0f} : {mref(Y):.0f} : {mref(Z):.0f}")
        print('errors', errs); await b.close()
asyncio.run(main())
