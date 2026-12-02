/* Mock stellar streams by particle spray (Fardal, Huang & Weinberg 2015, MNRAS 452, 301), run in the game's page
   so the forces are exactly the game's: the Milky Way model (Hunter et al. 2024) with its slowing bar, the
   LMC and SMC (their orbits integrated back in time with the same pair integrator), the reflex term, and
   dynamical friction on dwarf progenitors. Particles feel the Milky Way, the LMC (and reflex) and the
   progenitor. Exposes window.SB. */
(() => {
  const SB = window.SB = {};
  let seed = 1;
  const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; };
  const gauss = () => { let u = 0; while (u === 0) u = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rnd()); };
  SB.setup = () => {
    galaxy = 'mw';
    const C = satConfig(); SB.C = C; SATE = null; satMake(C, true); satLMCEnsure(C, 200);   // (makes the LMC track, cfg.trk; extended now, as extending it later overwrites satAcc mid-force)
    const sun = sunState(), R = Math.hypot(sun.x, sun.y);
    SB.sun = { x: sun.x, y: sun.y, z: sun.z, vx: sun.vx - Omega * sun.y, vy: sun.vy + Omega * sun.x, vz: sun.vz, sx: sun.x / R, sy: sun.y / R };
    SB.back = null; return { n: C.n, L: C.L, S: C.S, hL: C.h[C.L] * MYR };
  };
  // heliocentric Galactic (kpc, km/s) <-> the simulation's inertial frame at time 0 (as satConfig)
  SB.fromHelio = (X, Y, Z, U, V, W) => {
    const s = SB.sun, tx = -s.sy, ty = s.sx;
    return [s.x + (-X * s.sx + Y * tx) / KPC, s.y + (-X * s.sy + Y * ty) / KPC, s.z + Z / KPC,
            s.vx + (-U * s.sx + V * tx) / KMS, s.vy + (-U * s.sy + V * ty) / KMS, s.vz + W / KMS];
  };
  SB.toHelio = (p) => {
    const s = SB.sun, tx = -s.sy, ty = s.sx, dx = p[0] - s.x, dy = p[1] - s.y, dz = p[2] - s.z, ux = p[3] - s.vx, uy = p[4] - s.vy, uz = p[5] - s.vz;
    return [-(dx * s.sx + dy * s.sy) * KPC, (dx * tx + dy * ty) * KPC, dz * KPC, -(ux * s.sx + uy * s.sy) * KMS, (ux * tx + uy * ty) * KMS, uz * KMS];
  };
  // the LMC and SMC back to time tMin (< 0): the game's pair step with a negative step
  SB.lmcBack = (tMin) => {
    const C = SB.C, h = C.h[C.L], n = Math.ceil(-tMin / h) + 3, b = new Float64Array(6 * (n + 1)), sm = new Float64Array(6 * (n + 1));
    for (let c = 0; c < 6; c++) { b[c] = C.ic[6 * C.L + c]; sm[c] = C.ic[6 * C.S + c]; }
    const P = satPair, A = satPairA;
    for (let j = 0; j < n; j++) {
      const o = 6 * j, t0 = -j * h, hh = -h;
      for (let c = 0; c < 6; c++) { P[c] = b[o + c]; P[6 + c] = sm[o + c]; }
      satPairAcc(C, t0);
      for (let c = 0; c < 3; c++) { P[3 + c] += 0.5 * hh * A[c]; P[9 + c] += 0.5 * hh * A[3 + c]; P[c] += hh * P[3 + c]; P[6 + c] += hh * P[9 + c]; }
      satPairAcc(C, t0 + hh);
      for (let c = 0; c < 3; c++) { P[3 + c] += 0.5 * hh * A[c]; P[9 + c] += 0.5 * hh * A[3 + c]; }
      for (let c = 0; c < 6; c++) { b[o + 6 + c] = P[c]; sm[o + 6 + c] = P[6 + c]; }
    }
    SB.back = { h, n, b, sm };
  };
  const tmpL = new Float64Array(6);
  SB.lmcAt = (t) => {
    if (t >= 0) return satLMC(SB.C, t, tmpL);
    const B = SB.back, h = B.h; let j = Math.floor(-t / h); if (j > B.n - 1) j = B.n - 1;
    const t1 = -(j + 1) * h, s = (t - t1) / h, o0 = 6 * (j + 1), o1 = 6 * j;     // from the earlier point to the later
    for (let c = 0; c < 3; c++) satHermite(h, s, B.b[o0 + c], B.b[o0 + 3 + c], B.b[o1 + c], B.b[o1 + 3 + c], tmpL, c);
    return tmpL;
  };
  // acceleration (inertial) into satAcc: the Milky Way (k: an object's softened Sgr A*), the LMC and reflex,
  // friction (dwarf k), and a progenitor (pr: { x, y, z, f: mass factor, k (its model) or m, a (Plummer) })
  SB.acc = (x, y, z, vx, vy, vz, t, k, pr) => {
    const C = SB.C;
    satMW(C, x, y, z, t, k);
    const p = SB.lmcAt(t); satPull(C, C.L, x - p[0], y - p[1], z - p[2], satAcc); satReflex(C, p[0], p[1], p[2], satAcc);
    if (k !== undefined && C.df[k]) satDF(C, k, x, y, z, vx, vy, vz, t);
    if (pr && pr.f > 0) {
      const a0 = satAcc[0], a1 = satAcc[1], a2 = satAcc[2], g = SB.g3; g[0] = g[1] = g[2] = 0;
      if (pr.k !== undefined) satPull(C, pr.k, x - pr.x, y - pr.y, z - pr.z, g);
      else { const dx = x - pr.x, dy = y - pr.y, dz = z - pr.z, q = dx * dx + dy * dy + dz * dz + pr.a * pr.a, f = pr.m / (q * Math.sqrt(q)); g[0] = -f * dx; g[1] = -f * dy; g[2] = -f * dz; }
      satAcc[0] = a0 + pr.f * g[0]; satAcc[1] = a1 + pr.f * g[1]; satAcc[2] = a2 + pr.f * g[2];
    }
  };
  SB.g3 = new Float64Array(3);
  // the progenitor's orbit from its state today (ic, inertial) back to tMin with step h: track points
  SB.progBack = (ic, tMin, h, k) => {
    const n = Math.ceil(-tMin / h) + 2, T = new Float64Array(6 * (n + 1));
    let [x, y, z, vx, vy, vz] = ic; T.set(ic, 0);
    SB.acc(x, y, z, vx, vy, vz, 0, k); let ax = satAcc[0], ay = satAcc[1], az = satAcc[2];
    for (let j = 0; j < n; j++) {
      const t0 = -j * h, hh = -h;
      vx += 0.5 * hh * ax; vy += 0.5 * hh * ay; vz += 0.5 * hh * az; x += hh * vx; y += hh * vy; z += hh * vz;
      SB.acc(x, y, z, vx, vy, vz, t0 + hh, k); ax = satAcc[0]; ay = satAcc[1]; az = satAcc[2];
      vx += 0.5 * hh * ax; vy += 0.5 * hh * ay; vz += 0.5 * hh * az;
      T.set([x, y, z, vx, vy, vz], 6 * (j + 1));
    }
    return { h, n, T };
  };
  SB.progAt = (P, t, out) => {
    let j = Math.floor(-t / P.h); if (j > P.n - 1) j = P.n - 1; if (j < 0) j = 0;
    const t1 = -(j + 1) * P.h, s = (t - t1) / P.h, o0 = 6 * (j + 1), o1 = 6 * j;
    for (let c = 0; c < 3; c++) satHermite(P.h, s, P.T[o0 + c], P.T[o0 + 3 + c], P.T[o1 + c], P.T[o1 + 3 + c], out, c);
    return out;
  };
  // the tidal radius for mass m at state q: (m / (Omega^2 - d2Phi/dr2))^(1/3)
  SB.rtide = (q, m, t) => {
    const r = Math.hypot(q[0], q[1], q[2]), ex = q[0] / r, ey = q[1] / r, ez = q[2] / r;
    const Lx = q[1] * q[5] - q[2] * q[4], Ly = q[2] * q[3] - q[0] * q[5], Lz = q[0] * q[4] - q[1] * q[3], Om = Math.hypot(Lx, Ly, Lz) / (r * r);
    const d = 0.01 * r, gr = (rr) => { satMW(SB.C, ex * rr, ey * rr, ez * rr, t); return satAcc[0] * ex + satAcc[1] * ey + satAcc[2] * ez; };
    const d2 = -(gr(r + d) - gr(r - d)) / (2 * d), den = Math.max(Om * Om - d2, Om * Om);
    return { rt: Math.cbrt(m / den), Om };
  };
  /* spray: cfg { ic (inertial today), k (game object, or undefined), m (Msun, for the tidal radius), a (kpc,
     phantom Plummer), tStart (Myr, < 0), tEnd (Myr, last release; a phantom dissolves then), N, hProg, h (Myr),
     mFrom (Msun at tStart: the mass falls linearly to m today), seed } -> particles today (inertial, 6N) */
  SB.spray = (cfg) => {
    const C = SB.C; seed = cfg.seed || 1;
    const tS = cfg.tStart / MYR, tE = (cfg.tEnd || 0) / MYR, h = cfg.h / MYR;
    if (!SB.back || SB.back.n * SB.back.h < -tS + 10) SB.lmcBack(tS - 50);
    const P = SB.progBack(cfg.ic, tS - 5, cfg.hProg / MYR, cfg.k), q = new Float64Array(6), w0 = performance.now();
    const mNow = cfg.m / MW_MU, mFrom = (cfg.mFrom || cfg.m) / MW_MU;
    const out = new Float64Array(6 * cfg.N), tr = new Float32Array(cfg.N), arm = new Int8Array(cfg.N);
    const pr = { x: 0, y: 0, z: 0, f: 1, k: cfg.k, m: 0, a: (cfg.a || 0.01) / KPC };
    const massAt = (t) => mFrom + (mNow - mFrom) * (t - tS) / (0 - tS);
    for (let i = 0; i < cfg.N; i++) {
      const tr0 = tS + (tE - tS) * (i + 0.5) / cfg.N, sign = i % 2 ? 1 : -1;     // alternately leading (inner point) and trailing
      SB.progAt(P, tr0, q);
      const r = Math.hypot(q[0], q[1], q[2]), ex = q[0] / r, ey = q[1] / r, ez = q[2] / r;
      const Lx = q[1] * q[5] - q[2] * q[4], Ly = q[2] * q[3] - q[0] * q[5], Lz = q[0] * q[4] - q[1] * q[3], Lm = Math.hypot(Lx, Ly, Lz);
      const zx = Lx / Lm, zy = Ly / Lm, zz = Lz / Lm, px = zy * ez - zz * ey, py = zz * ex - zx * ez, pz = zx * ey - zy * ex;
      const { rt, Om } = SB.rtide(q, massAt(tr0), tr0);
      const kr = 2 + 0.5 * gauss(), kvp = 0.3 + 0.5 * gauss(), kz = 0.5 * gauss(), kvz = 0.5 * gauss();
      let x = q[0] + sign * kr * rt * ex + kz * rt * zx, y = q[1] + sign * kr * rt * ey + kz * rt * zy, z = q[2] + sign * kr * rt * ez + kz * rt * zz;
      let vx = q[3] + sign * kvp * kr * rt * Om * px + kvz * rt * Om * zx, vy = q[4] + sign * kvp * kr * rt * Om * py + kvz * rt * Om * zy, vz = q[5] + sign * kvp * kr * rt * Om * pz + kvz * rt * Om * zz;
      // on to today (kick-drift-kick, the step shortened to land on 0)
      let t = tr0;
      const accAt = (x, y, z, vx, vy, vz, t) => {
        const g = SB.progAt(P, t, SB.q2); pr.x = g[0]; pr.y = g[1]; pr.z = g[2];
        if (cfg.k !== undefined) pr.f = massAt(t) / mNow; else { pr.m = massAt(t); pr.f = t <= tE ? 1 : 0; }
        SB.acc(x, y, z, vx, vy, vz, t, undefined, pr);
      };
      accAt(x, y, z, vx, vy, vz, t); let ax = satAcc[0], ay = satAcc[1], az = satAcc[2];
      while (t < -1e-12) {
        const hh = Math.min(h, -t);
        vx += 0.5 * hh * ax; vy += 0.5 * hh * ay; vz += 0.5 * hh * az; x += hh * vx; y += hh * vy; z += hh * vz; t += hh;
        accAt(x, y, z, vx, vy, vz, t); ax = satAcc[0]; ay = satAcc[1]; az = satAcc[2];
        vx += 0.5 * hh * ax; vy += 0.5 * hh * ay; vz += 0.5 * hh * az;
      }
      out.set([x, y, z, vx, vy, vz], 6 * i); tr[i] = tr0 * MYR; arm[i] = sign;
    }
    // the progenitor today, as integrated back (check)
    return { out, tr, arm, ms: performance.now() - w0, prog: P };
  };
  SB.q2 = new Float64Array(6);
  SB.index = (name) => SAT_DATA.findIndex(o => o.name === name);
})();
