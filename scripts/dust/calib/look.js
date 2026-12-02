((l, b) => { const st = sunState(); const R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx;
  const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)], F = [-g[0] * sx + g[1] * tx, -g[0] * sy + g[1] * ty, g[2]];
  let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const n = Math.hypot(...U); U = U.map(u => u / n);
  const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
  if (typeof setSas === 'function') setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; })