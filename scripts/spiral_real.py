import numpy as np
GM = 4.3e6 * 1.32712e20; c = 2.99792458e8; rs = 2 * GM / c**2; r0 = 30 * rs
YR = 3.15576e7; LV = [1, 60, 3600, 86400, YR, 10*YR]
vc = np.sqrt(GM * r0) / (r0 - rs)
def allowed(r):    # warp level: min(1 day/s, largest level with local period >= 2 s); BH-only gravity
    g = GM / (r - rs)**2; P = 2 * np.pi * np.sqrt(r / g); best = 1
    for L in LV:
        if L <= P / 2: best = L
    return min(best, 86400)
def run(a):
    x, y, vx, vy = r0, 0.0, 0.0, vc; t = 0.0; real = 0.0
    while True:
        r = np.hypot(x, y); v = np.hypot(vx, vy)
        if 0.5 * v * v - GM / (r - rs) >= 0: return t, real
        h = 2e-3 * r / v
        gm = GM / (r - rs)**2 / r
        ax = -gm * x + a * vx / v; ay = -gm * y + a * vy / v
        vx += ax * h; vy += ay * h; x += vx * h; y += vy * h   # semi-implicit Euler (enough for timing)
        t += h; real += h / allowed(r)
for a_g in [1.0]:
    t, real = run(a_g * 9.80665)
    print(f"{a_g} g: burn {t/86400:.0f} game days, real time at the capped warp {real/60:.1f} min")
