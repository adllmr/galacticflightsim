const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.argv[2], 'utf8');
const a0 = html.indexOf('<script id="physics">'), b0 = html.indexOf('</script>', a0);
const ctx = { atob, btoa, console, Math, Float32Array, Float64Array, Uint8Array, Uint16Array, Int8Array, Int32Array, Uint32Array, Uint8ClampedArray, Array, Object, JSON, Number, performance: { now: () => Date.now() } };
vm.createContext(ctx);
vm.runInContext(html.slice(html.indexOf('>', a0) + 1, b0) + '\n;galaxy = "mw"; globalThis.X = this;', ctx);
const X = ctx.X; module.exports = X;
if (require.main === module) eval(process.argv[3]);
