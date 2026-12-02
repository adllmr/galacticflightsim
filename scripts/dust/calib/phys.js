// load the physics script of index.html into a node vm context
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.env.GFS_HTML || require('path').join(__dirname, '..', '..', '..', 'docs', 'index.html'), 'utf8');
const a = html.indexOf('<script id="physics">'), b = html.indexOf('</script>', a);
const src = html.slice(html.indexOf('>', a) + 1, b);
const ctx = { atob, btoa, console, Math, Float32Array, Float64Array, Uint8Array, Uint16Array, Int8Array, Int32Array, Uint32Array, Array, Object, JSON, Number, performance: { now: () => Date.now() } };
vm.createContext(ctx);
vm.runInContext(src + '\n;globalThis.__x = { dustClouds, dustCloudsRaw, dustBubbles, DUST_CL, dustAt, dnRidge, vnoise, DN_T, skyMap, massInSphere, SH_D, setGal: (g) => { galaxy = g; } };', ctx, { timeout: 60000 });
module.exports = ctx.__x;
