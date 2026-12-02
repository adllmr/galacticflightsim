// cumulative A_V (model only) along lines of sight from the Sun: node los.js <html> l b dkpc ...
const X = require('./cut.js');
const fs = require('fs');
const ph = -27 * Math.PI / 180, Sx = 246 * Math.cos(ph), Sy = 246 * Math.sin(ph), ex = Math.cos(ph), ey = Math.sin(ph);
for (const spec of process.argv.slice(3)) {
  const [l, b, d] = spec.split(',').map(Number), L = l * Math.PI / 180, B = b * Math.PI / 180;
  // heliocentric: x to the centre (-e), y towards l = 90 (the rotation: (-ey, ex)), z up
  const hx = Math.cos(B) * Math.cos(L), hy = Math.cos(B) * Math.sin(L), hz = Math.sin(B);
  const vx = -hx * ex + hy * -ey, vy = -hx * ey + hy * ex;
  let tau = 0, out = []; const N = 400, Lu = d * 30;
  for (let i = 0; i < N; i++) { const s0 = Lu * i / N, s1 = Lu * (i + 1) / N;
    tau += X.dustSeg(Sx + vx * s0, Sy + vy * s0, 0.6 + hz * s0, Sx + vx * s1, Sy + vy * s1, 0.6 + hz * s1, 150);
    if ((i + 1) % 40 === 0) out.push((1.086 * tau).toFixed(1)); }
  console.log(spec, out.join(' '));
}
