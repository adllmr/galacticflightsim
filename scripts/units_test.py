import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        r={}
        r['defaults: a kpc, pattern, R_CR kpc, curlyR']=await pg.evaluate("[+(a*KPC).toFixed(2), patternKms, +(R_CR*KPC).toFixed(2), +curlyR.toFixed(3), +(Omega*KMS_KPC).toFixed(2)]")
        r['circular speed km/s at R = 2, 4, 6, 8.2, 12, 20 kpc (minor axis, azimuthal average)']=await pg.evaluate("""()=>[2,4,6,8.2,12,20].map(Rk=>{ const R=Rk/KPC; let g=0; for(let m=0;m<64;m++){ const ph=(m+.5)*Math.PI/32; grav(R*Math.cos(ph),R*Math.sin(ph),a); g+=-(gX*Math.cos(ph)+gY*Math.sin(ph)); } return +(Math.sqrt(g/64*R)*KMS).toFixed(0) })""")
        r['time unit Myr, black hole unit Msun']=await pg.evaluate("[+MYR.toFixed(4), +MSUN_BH.toExponential(2)]")
        r['pattern slider range for a=5 kpc']=await pg.evaluate("[patternSlider.min, patternSlider.max]")
        r['note']=await pg.evaluate("document.getElementById('patternNote').textContent")
        await pg.click('#defaultsCheckbox')
        await pg.evaluate("const s=document.getElementById('aSlider'); s.value=3.5; s.dispatchEvent(new Event('input'))")
        r['a=3.5 kpc: range, pattern, R_CR, L5 y (kpc)']=await pg.evaluate("[patternSlider.min, patternSlider.max, patternKms, +(R_CR*KPC).toFixed(2), +(ship.y*KPC).toFixed(2)]")
        await pg.evaluate("const s=document.getElementById('patternSlider'); s.value=30; s.dispatchEvent(new Event('input'))")
        r['pattern 30: R_CR kpc, curlyR']=await pg.evaluate("[+(R_CR*KPC).toFixed(2), +curlyR.toFixed(3), document.getElementById('patternValue').textContent]")
        await pg.click('#defaultsCheckbox'); r['re-ticked: back to defaults']=await pg.evaluate("[+(a*KPC).toFixed(2), patternKms, +curlyR.toFixed(3)]")
        await pg.evaluate("setGalaxy('ell')"); await pg.click('#defaultsCheckbox')
        await pg.evaluate("const s=document.getElementById('bhSlider'); s.value=0.2; s.dispatchEvent(new Event('input'))")
        r['ell: BH label, r0 label']=await pg.evaluate("[document.getElementById('bhValue').textContent, document.getElementById('r0Value').textContent, +(R0ell*KPC).toFixed(2)]")
        await pg.click('#defaultsCheckbox'); await pg.evaluate("setGalaxy('bar')")
        await pg.click('#launchBtn'); await pg.evaluate("toggleFrame()"); await pg.wait_for_timeout(300)
        r['readout at L5 (inertial)']=await pg.evaluate("document.getElementById('readout').textContent")
        r['projected orbit (orbits; their time now)']=await pg.evaluate("[projOrbits, fmtSpan(projOrbits * orbitPeriodNow(trajState()))]")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
