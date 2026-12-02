# Tangential (prograde) constant-acceleration spiral out of a 30 r_s circular orbit, Paczynski-Wiita potential.
import numpy as np
GM = 4.3e6 * 1.32712e20; c = 2.99792458e8; rs = 2 * GM / c**2; r0 = 30 * rs
vc = np.sqrt(GM * r0) / (r0 - rs); T0 = 2 * np.pi * r0 / vc; g0 = GM / (r0 - rs)**2
def run(a):
    x, y, vx, vy = r0, 0.0, 0.0, vc; t = 0.0; ang = 0.0; dv = 0.0; prev = 0.0
    while True:
        r = np.hypot(x, y); v = np.hypot(vx, vy)
        E = 0.5 * v * v - GM / (r - rs)
        if E >= 0: return t, ang / (2 * np.pi), dv
        h = 2e-3 * r / v
        def acc(x, y, vx, vy):
            r = np.hypot(x, y); v = np.hypot(vx, vy); gm = GM / (r - rs)**2 / r
            return -gm * x + a * vx / v, -gm * y + a * vy / v
        # RK4
        k1 = (vx, vy, *acc(x, y, vx, vy))
        k2 = (vx + h/2*k1[2], vy + h/2*k1[3], *acc(x + h/2*k1[0], y + h/2*k1[1], vx + h/2*k1[2], vy + h/2*k1[3]))
        k3 = (vx + h/2*k2[2], vy + h/2*k2[3], *acc(x + h/2*k2[0], y + h/2*k2[1], vx + h/2*k2[2], vy + h/2*k2[3]))
        k4 = (vx + h*k3[2], vy + h*k3[3], *acc(x + h*k3[0], y + h*k3[1], vx + h*k3[2], vy + h*k3[3]))
        th0 = np.arctan2(y, x)
        x += h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); y += h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        vx += h/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2]); vy += h/6*(k1[3]+2*k2[3]+2*k3[3]+k4[3])
        d = np.arctan2(y, x) - th0; d = (d + np.pi) % (2*np.pi) - np.pi; ang += d
        t += h; dv += a * h
print(f"r_s={rs/1.496e11:.4f} AU, v_c={vc/1e3:.0f} km/s ({vc/c:.4f} c), period={T0/3600:.2f} h, local gravity={g0/9.80665:.0f} g")
for a_g in [1.5, 1.6, 1.7]:
    t, n, dv = run(a_g * 9.80665)
    print(f"a={a_g:5} g: escape after {n:6.1f} orbits, {t/T0:7.1f} initial periods = {t/3600/24:8.2f} days, dv={dv/1e3:7.0f} km/s")
