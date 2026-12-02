import asyncio, json, sys
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
SIZES=[('iPhone SE 1st gen',320,568),('Galaxy A small',360,640),('iPhone SE 2/3',375,667),('Galaxy Z Fold folded',344,882),
       ('iPhone 15',393,852),('Pixel 8 Pro',412,915),('iPhone 15 Pro Max',430,932),('iPad mini',744,1133),('iPad Pro 13',1032,1376),
       ('SE landscape',667,375),('SE1 landscape',568,320),('iPhone 15 landscape',852,393),('Fold unfolded',884,1104)]
JS = """() => {
  const r = id => document.getElementById(id).getBoundingClientRect();
  const ids = ['stick','btnRollL','btnRollR','throttle','sasKill','sasPro','sasRetro','sasCentre','sasAnti','sasNorth','sasSouth','warpDown','warpUp','searchBtn','settingsBtn','menuBtn'];
  const B = Object.fromEntries(ids.map(i=>[i,r(i)]));
  const t = document.querySelector('.topbar .title').getBoundingClientRect();
  const ov = (a,b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  const issues = [];
  for (let i=0;i<ids.length;i++) for (let j=i+1;j<ids.length;j++) if (ov(B[ids[i]],B[ids[j]])) issues.push(ids[i]+'x'+ids[j]);
  const tv = getComputedStyle(document.querySelector('.topbar .title')).visibility !== 'hidden';
  if (tv && (t.right > B.searchBtn.left - 4 || t.height > 20)) issues.push('title cramped');
  for (const k of ids) { const b=B[k]; if (b.left<0||b.right>innerWidth||b.top<0||b.bottom>innerHeight) issues.push(k+' offscreen'); }
  // L5 orbit region (ship start) and corotation circle vs controls/topbar
  const R = R_CR*scale, sy = cy - R;
  const topBottom = Math.max(B.searchBtn.bottom, t.bottom);
  // L5 orbit region: ±0.6 R wide, from sy-20 to sy+0.2R; must not touch any button or visible title
  const reg = {left: cx-0.6*R, right: cx+0.6*R, top: sy-20, bottom: sy+0.2*R};
  for (const k of ids) if (ov(reg, B[k])) issues.push('L5 region under '+k);
  if (tv && ov(reg, t)) issues.push('L5 region under title');
  if (reg.top < 0) issues.push('L5 offscreen');
  // corotation circle must not be clipped at the sides
  if (cx - R < 0 || cx + R > innerWidth) issues.push('circle clipped');
  const ctlTop = Math.min(B.stick.top, B.throttle.top);
  const sb = {left: sideBox.x, right: sideBox.x+sideBox.w, top: sideBox.y, bottom: sideBox.y+sideBox.h};
  for (const k of ids) if (ov(sb, B[k])) issues.push('side view x '+k);
  if (ov(reg, sb)) issues.push('L5 region under side view');
  return {issues, side: sideBox.w+'x'+sideBox.h, scale: +scale.toFixed(2), corotationPx: Math.round(2*R), shipY: Math.round(sy), topBottom: Math.round(topBottom), ctlTop: Math.round(ctlTop), circleBottom: Math.round(cy+R)};
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name,w,h in SIZES:
            ctx = await b.new_context(viewport={'width':w,'height':h}, device_scale_factor=2, has_touch=True, is_mobile=True)
            pg = await ctx.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
            await pg.evaluate("document.getElementById('launchBtn').click(); setView('map')"); await pg.wait_for_timeout(400)
            r = await pg.evaluate(JS)
            print(f"{name:22s} {w}x{h}  side {r['side']}  scale={r['scale']}  circle {r['corotationPx']}px, bottom@{r['circleBottom']} ctlTop@{r['ctlTop']}  issues={r['issues']}")
            if len(sys.argv)>1: await pg.screenshot(path=SH+f"size_{w}x{h}.png")
            await ctx.close()
        await b.close()
asyncio.run(main())
