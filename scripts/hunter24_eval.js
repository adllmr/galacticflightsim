/* ---------- The Milky Way of Hunter et al. (2024): tabulated potential ----------
   (scripts/build_hunter24.py: Agama's model, without the black hole.) Phi(R, phi, z) = T0(R, |z|) +
   sum over m = 2, 4, 6, 8 of Tm(R, |z|) cos(m phi), the bar along x. Each table is on a grid uniform in
   u = asinh(R / R0) / h and v = asinh(|z| / Z0) / h, with the value and its u, v and uv derivatives at
   each node (stored together: T0[i][j][q], T1[i][j][m][q]): bicubic Hermite patches, so the potential is
   C1 and the force is exactly its gradient. Beyond the round part's grid (~3,000 kpc): a point mass.
   In the app's units (lengths 1/30 kpc, potential (245 km/s)^2). */
function hunterLoad(J) {
  const dec = (s) => { const b = atob(s), u8 = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u8[i] = b.charCodeAt(i); return new Float32Array(u8.buffer); };
  const U = 1 / (245 * 245), L = 30;
  const t0 = dec(J.T0), t1 = dec(J.T1), T0 = new Float64Array(t0.length), T1 = new Float64Array(t1.length);
  for (let i = 0; i < t0.length; i++) T0[i] = t0[i] * U;
  for (let i = 0; i < t1.length; i++) T1[i] = t1[i] * U;
  const nm = J.ms.length - 1;
  const g = (G, w) => ({ R0: G.R0 * L, Z0: G.Z0 * L, h: G.h, NR: G.NR, NZ: G.NZ, iR0: 1 / (G.R0 * L), iZ0: 1 / (G.Z0 * L), ih: 1 / G.h, w, row: G.NZ * w });
  return { G0: g(J.G0, 4), G1: g(J.G1, 4 * nm), T0, T1, nm, GMfar: J.Mfar_kms2kpc * U * L, rfar: J.rfar * L };
}
let HUNTER = null;
const hunOut = new Float64Array(12);   // per term: f, f_u, f_v (scratch)
// bicubic Hermite patches of table T (grid G: w numbers per node, nt terms of 4) at cell (i, j),
// fractions (t, s): f, f_u, f_v of each term into hunOut
function hunPatch(T, G, nt, i, j, t, s) {
  const a = i * G.row + j * G.w, b = a + G.row, a1 = a + G.w, b1 = b + G.w;   // corners (i,j), (i+1,j), (i,j+1), (i+1,j+1)
  const t2 = t * t, t3 = t2 * t, s2 = s * s, s3 = s2 * s;
  const A0 = 2 * t3 - 3 * t2 + 1, A1 = 1 - A0, B0 = t3 - 2 * t2 + t, B1 = t3 - t2;          // value / slope bases in t
  const dA0 = 6 * t2 - 6 * t, dA1 = -dA0, dB0 = 3 * t2 - 4 * t + 1, dB1 = 3 * t2 - 2 * t;
  const C0 = 2 * s3 - 3 * s2 + 1, C1 = 1 - C0, D0 = s3 - 2 * s2 + s, D1 = s3 - s2;
  const dC0 = 6 * s2 - 6 * s, dC1 = -dC0, dD0 = 3 * s2 - 4 * s + 1, dD1 = 3 * s2 - 2 * s;
  for (let k = 0, q = 0; k < nt; k++, q += 4) {
    const pa = a + q, pb = b + q, pa1 = a1 + q, pb1 = b1 + q;
    // along s at u-nodes i and i+1: f (from f, f_v) and f_u (from f_u, f_uv), and their s-derivatives
    const F0 = C0 * T[pa] + C1 * T[pa1] + D0 * T[pa + 2] + D1 * T[pa1 + 2], F1 = C0 * T[pb] + C1 * T[pb1] + D0 * T[pb + 2] + D1 * T[pb1 + 2];
    const G0 = C0 * T[pa + 1] + C1 * T[pa1 + 1] + D0 * T[pa + 3] + D1 * T[pa1 + 3], G1 = C0 * T[pb + 1] + C1 * T[pb1 + 1] + D0 * T[pb + 3] + D1 * T[pb1 + 3];
    const dF0 = dC0 * T[pa] + dC1 * T[pa1] + dD0 * T[pa + 2] + dD1 * T[pa1 + 2], dF1 = dC0 * T[pb] + dC1 * T[pb1] + dD0 * T[pb + 2] + dD1 * T[pb1 + 2];
    const dG0 = dC0 * T[pa + 1] + dC1 * T[pa1 + 1] + dD0 * T[pa + 3] + dD1 * T[pa1 + 3], dG1 = dC0 * T[pb + 1] + dC1 * T[pb1 + 1] + dD0 * T[pb + 3] + dD1 * T[pb1 + 3];
    const o = 3 * k;
    hunOut[o] = A0 * F0 + A1 * F1 + B0 * G0 + B1 * G1;
    hunOut[o + 1] = dA0 * F0 + dA1 * F1 + dB0 * G0 + dB1 * G1;
    hunOut[o + 2] = A0 * dF0 + A1 * dF1 + B0 * dG0 + B1 * dG1;
  }
}
// the gravity (into gX, gY, gZ) at (x, y, z), app units; returns the potential
function hunterGrav(x, y, z) {
  const H = HUNTER, R2 = x * x + y * y, R = Math.sqrt(R2), az = Math.abs(z), z2 = z * z;
  if (R >= H.rfar || az >= H.rfar) {             // beyond the tables: a point mass
    const r2 = R2 + z2, r = Math.sqrt(r2), k = H.GMfar / (r2 * r);
    gX = -k * x; gY = -k * y; gZ = -k * z; return -H.GMfar / r;
  }
  let G = H.G0, u = Math.asinh(R * G.iR0) * G.ih, v = Math.asinh(az * G.iZ0) * G.ih, i = u | 0, j = v | 0;
  if (i > G.NR - 2) i = G.NR - 2; if (j > G.NZ - 2) j = G.NZ - 2;
  hunPatch(H.T0, G, 1, i, j, u - i, v - j);
  let P = hunOut[0], PR = hunOut[1] / (G.h * Math.sqrt(G.R0 * G.R0 + R2)), PZ = hunOut[2] / (G.h * Math.sqrt(G.Z0 * G.Z0 + z2)), Pphi = 0;
  G = H.G1; u = Math.asinh(R * G.iR0) * G.ih; v = Math.asinh(az * G.iZ0) * G.ih;
  if (u < G.NR - 1 && v < G.NZ - 1 && R > 0) {   // the bar's terms (zero beyond their grid)
    i = u | 0; j = v | 0;
    hunPatch(H.T1, G, H.nm, i, j, u - i, v - j);
    const c1 = x / R, s1 = y / R, c2 = 2 * c1 * c1 - 1, s2 = 2 * s1 * c1;
    const eR = 1 / (G.h * Math.sqrt(G.R0 * G.R0 + R2)), eZ = 1 / (G.h * Math.sqrt(G.Z0 * G.Z0 + z2));
    let cm = c2, sm = s2, pr = 0, pz = 0;
    for (let k = 0, m = 2, o = 0; k < H.nm; k++, m += 2, o += 3) {
      P += hunOut[o] * cm; pr += hunOut[o + 1] * cm; pz += hunOut[o + 2] * cm; Pphi -= m * hunOut[o] * sm;
      const nc = cm * c2 - sm * s2; sm = sm * c2 + cm * s2; cm = nc;
    }
    PR += pr * eR; PZ += pz * eZ;
    gX = -(PR * c1 - Pphi * s1 / R); gY = -(PR * s1 + Pphi * c1 / R);
  } else if (R > 0) { gX = -PR * x / R; gY = -PR * y / R; }
  else { gX = 0; gY = 0; }
  gZ = z < 0 ? PZ : -PZ;
  return P;
}
/* Its densities (Msun / kpc^3 at (x, y, z) in kpc), analytic, as in the model: the bar of Sormani et al.
   (2022; Agama's example_mw_bar_potential.py: an X-shaped bar and two long bars), the stellar and gas discs
   (Agama's Disk: Sigma0 exp(-R/Rd - Rcut/R), vertically exp(-|z|/h)/2h, or sech^2(z/2|h|)/4|h| for h < 0),
   and the spheroids (nuclear star cluster, nuclear stellar disc, dark halo) from the table's parameters. */
const HB = { X: [3.16273226e+09, 4.90209137e-01, 3.92017253e-01, 2.29482096e-01, 1.99110223e+00, 2.23179266e+00, 8.73227940e-01, 4.36983774e+00, 6.25670015e-01, 1.34152138e+00, 1.94025114e+00, 7.50504078e-01, 4.68875471e-01],
  L1: [4.95381575e+08, 5.36363324e+00, 9.58522229e-01, 6.10542494e-01, 9.69645220e-01, 3.05125124e+00, 3.19043585e+00, 5.58255674e-01, 1.67310332e+01, 3.19575493e+00],
  L2: [1.74304936e+13, 4.77961423e-01, 2.66853061e-01, 2.51516920e-01, 1.87882599e+00, 9.80136710e-01, 2.20415408e+00, 7.60708626e+00, -2.72907665e+01, 1.62966434e+00] };
function hunterBar(x, y, z) {
  const ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z), r2 = x * x + y * y + z * z, R = Math.sqrt(x * x + y * y) + 1e-100;
  // X-shaped bar: norm, x0, y0, z0, cpar, cperp, m, rcut, alpha, c, n, xc, yc
  const [n0, x0, y0, z0, cpar, cperp, m, rcut, alpha, c, n, xc, yc] = HB.X;
  const a = Math.pow(Math.pow(Math.pow(ax / x0, cperp) + Math.pow(ay / y0, cperp), cpar / cperp) + Math.pow(az / z0, cpar), 1 / cpar);
  const ap = Math.sqrt(((x + c * z) / xc) ** 2 + (y / yc) ** 2), am = Math.sqrt(((x - c * z) / xc) ** 2 + (y / yc) ** 2);
  let rho = n0 / Math.cosh(Math.pow(a, m)) * Math.exp(-r2 / (rcut * rcut)) * (1 + alpha * (Math.exp(-Math.pow(ap, n)) + Math.exp(-Math.pow(am, n))));
  // long bars: norm, x0, y0, h, cperp, cpar, rout, rin, out strength, in strength
  for (const P of [HB.L1, HB.L2]) {
    const [nl, lx0, ly0, h, lcperp, lcpar, rout, rin, so, si] = P;
    const aa = Math.pow(Math.pow(ax / lx0, lcperp) + Math.pow(ay / ly0, lcperp), 1 / lcperp), ch = Math.cosh(z / h);
    rho += nl / (ch * ch) * Math.exp(-Math.pow(aa, lcpar) - Math.pow(R / rout, so) - Math.pow(rin / R, si));
  }
  return rho;
}
const hunterDisc = (R, z, D) => {
  const h = D.scaleHeight, e = Math.exp(-R / D.scaleRadius - D.innerCutoffRadius / (R + 1e-100));
  if (h > 0) return D.surfaceDensity * e * Math.exp(-Math.abs(z) / h) / (2 * h);
  const ch = Math.cosh(z / (-2 * h)); return D.surfaceDensity * e / (ch * ch * -4 * h);
};
const hunterSph = (R, z, S) => {
  const m = Math.max(1e-4, Math.sqrt(R * R + z * z / (S.q * S.q))), s = m / S.a;   // (the cluster's cusp capped at 0.1 pc)
  return S.rho0 * Math.pow(s, -S.g) * Math.pow(1 + Math.pow(s, S.al), (S.g - S.b) / S.al) * Math.exp(-Math.pow(m / S.rc, S.xi));
};
// the bar's density from its table (build_hunter24.py: ln rho on an octant grid uniform in asinh; trilinear;
// zero outside the box, where it is below ~1e-9 of the disc's)
function hunterBarLoad(B) {
  const b = atob(B.data), q = new Uint16Array(b.length >> 1);
  for (let i = 0; i < q.length; i++) q[i] = b.charCodeAt(2 * i) | (b.charCodeAt(2 * i + 1) << 8);
  const L = new Float32Array(q.length), k = (B.LMAX - B.LMIN) / 65535;
  for (let i = 0; i < q.length; i++) L[i] = B.LMIN + k * q[i];
  return { L, NX: B.NX, NZ: B.NZ, iX0: 1 / B.X0, iZ0: 1 / B.Z0, ih: 1 / B.h, xmax: B.xmax, zmax: B.zmax, floor: B.LMIN + 1e-3 };
}
function hunterBarT(T, x, y, z) {
  const ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
  if (ax >= T.xmax || ay >= T.xmax || az >= T.zmax) return 0;
  const u = Math.asinh(ax * T.iX0) * T.ih, v = Math.asinh(ay * T.iX0) * T.ih, w = Math.asinh(az * T.iZ0) * T.ih;
  let i = u | 0, j = v | 0, k = w | 0; if (i > T.NX - 2) i = T.NX - 2; if (j > T.NX - 2) j = T.NX - 2; if (k > T.NZ - 2) k = T.NZ - 2;
  const fu = u - i, fv = v - j, fw = w - k, NZ = T.NZ, NYZ = T.NX * NZ, L = T.L, o = i * NYZ + j * NZ + k;
  const c00 = L[o] + fw * (L[o + 1] - L[o]), c01 = L[o + NZ] + fw * (L[o + NZ + 1] - L[o + NZ]);
  const c10 = L[o + NYZ] + fw * (L[o + NYZ + 1] - L[o + NYZ]), c11 = L[o + NYZ + NZ] + fw * (L[o + NYZ + NZ + 1] - L[o + NYZ + NZ]);
  const c0 = c00 + fv * (c01 - c00), c1 = c10 + fv * (c11 - c10), l = c0 + fu * (c1 - c0);
  return l <= T.floor ? 0 : Math.exp(l);
}
// [thin disc, thick disc, bar, nuclear cluster + nuclear disc, gas, dark halo], Msun / kpc^3, into out
// (stars only, gas and dark halo left 0, unless all)
function hunterDensities(x, y, z, P, out, all) {
  const R = Math.sqrt(x * x + y * y);
  out[0] = hunterDisc(R, z, P.disk[0]); out[1] = hunterDisc(R, z, P.disk[1]);
  out[2] = P.barT ? hunterBarT(P.barT, x, y, z) : hunterBar(x, y, z);
  out[3] = hunterSph(R, z, P.NSC) + hunterSph(R, z, P.NSD[0]) + hunterSph(R, z, P.NSD[1]);
  if (all) { out[4] = hunterDisc(R, z, P.gas[0]) + hunterDisc(R, z, P.gas[1]); out[5] = hunterSph(R, z, P.dark); } else out[4] = out[5] = 0;
  return out;
}
