// face-on maps from the physics script: node face.js <html> <out prefix> [halfKpc] [N] [cx cy kpc]
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.argv[2], 'utf8');
const a0 = html.indexOf('<script id="physics">'), b0 = html.indexOf('</script>', a0);
const src = html.slice(html.indexOf('>', a0) + 1, b0);
const ctx = { atob, btoa, console, Math, Float32Array, Float64Array, Uint8Array, Uint16Array, Int8Array, Int32Array, Uint32Array, Uint8ClampedArray, Array, Object, JSON, Number, performance: { now: () => Date.now() } };
vm.createContext(ctx);
vm.runInContext(src + '\n;galaxy = "mw"; globalThis.__x = { dustSeg, dustPlane, armAt, componentsMW, thinMidMW, ARM, density3 };', ctx, { timeout: 120000 });
const X = ctx.__x, half = +(process.argv[4] || 16) * 30, N = +(process.argv[5] || 600), cx = +(process.argv[6] || 0) * 30, cy = +(process.argv[7] || 0) * 30, aV = 150;
const tau = new Float32Array(N * N), Y = new Float32Array(N * N), S = new Float32Array(N * N), YL = new Float32Array(N * N);
let t0 = Date.now();
const c = [0, 0, 0];
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const x = cx - half + (i + 0.5) * 2 * half / N, y = cy - half + (j + 0.5) * 2 * half / N, o = j * N + i;
  tau[o] = X.dustSeg(x, y, -15, x, y, 15, aV);
  const A = X.armAt(x, y); Y[o] = A[0];
  // the stars' column (crude: a few heights) and the young layer's
  let s = 0; for (const z of [0, 3, 8, 15, 30, 60]) s += Math.max(0, X.density3(x, y, z, aV)) * (z === 0 ? 1 : 2) * (z < 5 ? 3 : z < 20 ? 6 : 25);
  S[o] = s; YL[o] = X.thinMidMW(x, y) * 6.7 * A[0];
}
console.error('ms', Date.now() - t0);
fs.writeFileSync(process.argv[3] + '.bin', Buffer.concat([Buffer.from(new Float32Array([N]).buffer), Buffer.from(tau.buffer), Buffer.from(Y.buffer), Buffer.from(S.buffer), Buffer.from(YL.buffer)]));
const sun = [8.2 * 30 * Math.cos(-27 * Math.PI / 180), 8.2 * 30 * Math.sin(-27 * Math.PI / 180)];
console.error('sun arm factors', Array.from(X.armAt(sun[0], sun[1])));
