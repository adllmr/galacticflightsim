# Galactic Flight Simulator

A flight simulator in a realistic Milky Way, for PCs (keyboard and mouse; not meant for phones). One page, `www/index.html`, runs in any modern browser and can be installed as a PWA from an HTTPS host (GitHub Pages, Netlify, university web space). It works offline after the first visit.

## Quick start

```bash
npm run serve            # play in a browser at http://localhost:8080
```

Bump `VERSION` in `www/sw.js` whenever you redeploy, so browsers pick up the new files. (v154: the Capacitor phone-app shells, `capacitor.config.json` and their dependencies were removed; the project folder is now `galactic-flight`.)

## Icons

`scripts/make_icons.py` renders the icon from the simulator's own effective potential (L5 orbit + ship). Edit and run it, which writes `assets/icon.png` and the PWA icons in `www/icons/`.

## What changed from the desktop version

- **Touch controls**: a flight stick (bottom left) for pitch and yaw: push up = nose down, pull down = nose up, left/right = yaw. It springs back to the centre; response is |d|^1.6 with a small dead zone, so small movements give fine control. Hold ⟲ / ⟳ beside it to roll left/right. Thrust is a slider on the right: drag up to fire, and it springs back to zero when you let go. It goes up to **4× the original main-engine thrust** (0.002 instead of 0.0005). The response is quadratic so the bottom of the slider gives fine control: the old FINE thrust (0.0001) is about 22% of the way up and the old main engine (1×) is halfway; notches mark 1×, 2× and 3×. Multi-touch, so you can steer and fire together. To change the maximum, edit `THRUST_MAX` in `www/index.html`.
- **Keyboard (Kerbal Space Program style)**: W/S or ↑/↓ pitch (W = nose down), A/D or ←/→ yaw, Q/E roll, all at 0.075 rad per tick (the 2D rotate rate); hold Shift to raise the throttle and Ctrl to lower it (0 to full in 1.5 s); Z = full throttle, X = cut. The throttle stays where you leave it and the on-screen slider shows its level; launching or resetting cuts it to zero. Ctrl+W/A/S/D/Q/E/X/Z are kept from triggering browser shortcuts where the browser allows it (e.g. Ctrl+D = bookmark), but no page can block Ctrl+W (close tab) in Chrome, so use the arrow keys to pitch while holding Ctrl. On a Mac, Ctrl+←/→ switches desktops at system level.
- **Fits any screen**: buttons scale with screen width, the view is fitted so the L5 region clears the top bar, and landscape uses the full height. Checked on 13 sizes from a 320×568 iPhone SE to a 13" iPad, portrait and landscape, with no overlaps.
- **UI**: sliders and toggles moved into a settings sheet (⚙); start menu (☰) with Lagrange point choice, instructions and physics; reset-to-start (↺); respects notches and home indicators; pauses while help is open.
- **View**: physics now runs in fixed "world" coordinates (1 unit = 1 desktop pixel, Rc = 50) centred on the galaxy, and the view is scaled to fit the screen. Pinch or scroll to zoom, double-tap to reset. HiDPI rendering.
- **Timing**: fixed 60 Hz simulation tick, so 90/120 Hz phones fly at the same speed as a 60 Hz monitor.
- **Performance** (same numbers, less work):
  - gravitational force is reused between the end of one leapfrog step and the start of the next (it's at the same position) – 4× fewer force evaluations;
  - the 50,000-step projected orbit is only fully recomputed when something changes (thrust, sliders, toggles); while coasting, one interval is added to the end each tick;
  - contour grid is cached and only recomputed when the bar or zoom changes; dots are drawn in one batched path.
- **Display fix**: in the inertial (non-rotating) view the ship's nose is now rotated with the frame, so it points in the direction the thrust is actually applied.

Physics check: with η = 0, from identical initial conditions, the mobile integrator matches the desktop `predictPath()` to ~1e-11 after 50,000 steps (rotating and inertial frames). See the Euler-force fix below for η ≠ 0.

## Start menu and Lagrange points

The app opens on a menu where you choose the starting Lagrange point (L1–L5). The galaxy stays visible above the menu, or beside it in landscape, with all five points marked; tap a row or a marker to pick one, and the ship jumps there as a preview. Each point is labelled stable or unstable, with a one-line explanation. ☰ reopens the menu mid-flight: **Resume flight** carries on where you were, **Launch** restarts from the chosen point, and ↺ returns to it at any time. The markers can be hidden in Settings.

How the points are found (`lagrangePoints()` in `www/index.html`): they are the stationary points of Φ_eff, where gravity plus centrifugal force is zero for a ship at rest in the rotating frame.
- L4/L5: on the minor axis at exactly ±R_CR, because that's how Ω is defined from R_CR.
- L3: the centre.
- L1/L2: on the major axis at ±x_L, found by bisection on `gX(x, 0) + Ω² x = 0`. For the default bar, x_L = 211.2 versus R_CR = 180.
- Stability: on the axes Φ_xy = 0, so the linearised equations with the Coriolis terms give λ⁴ + (Φ_xx + Φ_yy + 4Ω²) λ² + Φ_xx Φ_yy = 0. A point is stable when both roots for λ² are real and negative. L1/L2 come out unstable (saddles). L3 is stable (minimum). L4/L5 are stable maxima, held by the Coriolis force.
- Everything is recomputed every frame, so the points and their labels follow the sliders, including a bar that changes with η.

Checks: the residual force at each point is ~1e-18. Over five bar settings, nudging the ship 0.7 units and coasting for t = 20,000 gives drift of 1–3 units for L3/L4/L5 and 200–500 units for L1/L2, matching the stability test.

Placing the ship exactly on L1 or L2 balances it so precisely that the instability (e-folding time ≈ 350 time units) takes a few minutes at speed 1.0 to grow rounding errors into visible drift. A small thrust sends it away at once.

## Elliptical galaxy

Choose **Elliptical** at the top of the start menu. It's a non-rotating galaxy with a flattened logarithmic potential (Binney & Tremaine):

  Φ = ½ v₀² ln(R_c² + x² + y²/q²)  [+ optional softened black hole −GM/√(r² + ε²), ε = 3]

It uses the same units as the bar (R_c = 50, v₀ = 1). There is no rotation, so there are no Coriolis or centrifugal forces and no Lagrange points.
- **Settings** (shown only for this galaxy): axis ratio q from 0.71 to 1 (default 0.85), black-hole mass GM / v₀²R_c from 0 to 1 (default 0, off), and starting radius from 0.5 to 8 R_c (default 3.6 R_c = 180, the same radius as the bar's L4/L5).
- **Why q ≥ 0.71:** below 1/√2 the density implied by the potential goes negative (checked numerically). I avoided the simpler flattened-potential Hernquist model because its implied density is negative beyond a few scale lengths at any flattening.
- **Starting orbits:**
  - *Loop*: launched from the short axis at the local circular speed.
  - *Box*: released at rest off the axes, with zero angular momentum.
  - *Long-axis* and *short-axis*: released at rest on each axis.
- **Stability labels:** each start is integrated next to a copy displaced by 0.001 units for t = 8000. If they separate by more than 5 units, it's labelled unstable. Regular orbits stay within about 0.1 units; unstable ones separate by hundreds. Without a black hole, the short-axis orbit is the only unstable one. With GM = 0.3, the box and both axis orbits become unstable. The check reruns when you change q, the black hole or the radius.
- **Checks:** energy is conserved to ~1e-8 for loop and box orbits, and ~4e-4 for a box orbit plunging through a GM = 1 black hole. Switching back to the barred spiral restores its physics; it still matches the desktop original to ~1e-11.

## Lensing seam fix

- Lines of sight were bent by the full fly-by deflection α(b) up to 90° from the hole and not at all beyond, so at 30 r_s the sky jumped by ~4° across the plane perpendicular to the hole's direction (a vertical seam when looking prograde or retrograde). Now `bhBendAngle(θ, D)` = α · (1 + cos θ)/2: the deflection of a ray from an observer at distance D to infinity (exact in the weak field), with b = D sin θ below 90° and the closest approach D beyond; the whole sky is bent smoothly (thMax = π when D < 3e4 r_s). The image table now runs from the shadow's edge to 180° (1,200 points, starting 0.1% outside the shadow so it is finite and monotonic). `scripts/disc_test.py` (stars per screen column, smooth).
- **Escaping Sgr A\* (ship and projected orbit integrated alike):** there is no switch between potentials: the force is always the hole (Paczyński–Wiita) plus the galaxy. What changes near the hole is the time handling (the clock's timeScale and sub-steps). The projected orbit used steps of dt × timeScale (1/3,760 of the local orbit), but the ship's ticks split steps only to 1/400 of an orbit (1/940 at 100×), and when Dt ≥ dt took round(Dt/dt) steps of dt, so its time differed from the clock's. Near the hole the orbital energy is ~10⁴ v0², so relative errors of ~1e-5 became ~0.3–0.9 v0² by the time the ship reached the galaxy: an unpowered escape lost 0.27 v0² at 100× and 0.9 at 2,500×, and every rebuild of the projected orbit (e.g. on a warp change) moved its position 150 Myr ahead by up to ~9 kpc. Now `integrate` splits steps to dt × timeScale wherever timeScale < 1 (the projected orbit's step, so it is unchanged), and a tick covers exactly Dt in max(1, round(Dt/dt)) equal steps (exactly dt where Dt is a multiple of it, so far from the hole nothing changes). Escape energy at 1×–2,500× now within 0.02 v0² of a fine-step reference; the 150 Myr prediction moves < 0.1 pc between rebuilds. A tick at 2,500× near the hole costs ~100 sub-steps (was 11), the same as far out. `scripts/escape_test.py`, `scripts/escape_app.py`. (`scripts/sun_test.py` fixed: it divided by Dt, now 0 at launch.)
- **Globular clusters and dwarf galaxies on their real orbits (stage 1: orbits, gravity, markers):**
  - **Data** (`scripts/build_satellites.py` → `data/satellites.json`, embedded as `SAT_DATA`): the Local Volume Database (Pace 2024, OJAp 8, 142; github.com/apace7/local_volume_database, cloned; its cluster proper motions are Vasiliev & Baumgardt 2021). Objects with distance, proper motion and line-of-sight velocity: 180 globular clusters (Harris list + new ones; 8 lacked a radius or mass) and 55 dwarf galaxies (13 without full 6D left out). Converted to heliocentric Galactic positions/velocities with the standard ICRS→Galactic matrix (k = 4.74047), then into the game with the real-star mapping (to the centre = −ŝ, l = 90° = t̂, north = +z) and the game's Sun (`sunState`: position and inertial velocity). Check: LMC galactocentric (−1.1, −40.6, −27.5) kpc, (−56, −229, 217) km/s.
  - **Mass models:** clusters Plummer, M = 10^mass_stellar, a = projected (spherical) half-light radius. Dwarfs Hernquist haloes: a from Amorisco & Evans (2011, MNRAS 411, 2118, arXiv:1009.1813) NFW scale radii (geometric mean of their two concentrations, converted with a = r_s √(2[ln(1+c) − c/(1+c)]), c = 20) for the 22 they fit, else the median a/R_e of those (6.0); normalised so M(< 4/3 R_e) = the Wolf mass (from the velocity dispersion; for the 10 without, log M½ = 0.59 log M* + 3.64 from the others); truncated at the tidal radius at the present distance (point mass of the bound mass beyond). LMC: Erkal et al. (2019) 1.38 × 10¹¹ M☉ Hernquist with v_c(8.7 kpc) = 91.7 km/s → a = 16.1 kpc, untruncated. Overrides (`OVERRIDE` in the script): Sagittarius, being torn apart, came out with 4.5 × 10⁷ M☉ bound; now normalised to its bound mass 4 × 10⁸ M☉ (Vasiliev & Belokurov 2020): M = 4.1 × 10⁹, a = 3.5 kpc, r_t = 1.6 kpc. The SMC came out at 9 × 10⁹ bound; now 2.4 × 10⁹ M☉ within 4 kpc (Stanimirović et al. 2004) with its tidal radius in the LMC's field: M = 1.65 × 10¹⁰, a = 6.5 kpc, r_t = 7.5 kpc, 4.7 × 10⁹ bound.
  - **Dynamics** (physics script, shared with the worker): integrated in the *inertial* frame (the bar's gravity rotated into place; the rotating-frame leapfrog runs away for fast, distant orbits) with kick-drift-kick on a fixed grid per object, step h = 0.08 r_p/v_p at the estimated pericentre (0.2–8 time units); positions between grid points by cubic Hermite. The LMC: Milky Way + Chandrasekhar friction (ln Λ = ln(r/ε) with ε from Jethwa et al. 2016, see below; σ = v_c/√2, ρ = stars + halo) − reflex. Others: Milky Way + LMC + friction (dwarfs) − reflex, where reflex = the Milky Way centre's acceleration towards the LMC (0.14 km/s/Myr today, ~32 km/s of reflex velocity after 500 Myr). The ship feels the LMC everywhere, the reflex term, and each other object within its reach `rinf` (where its pull is 10⁻³ of the Milky Way's; 20 a to 20 kpc); its step is ≤ 1/50 of the local dynamical time near them (`satStepLimit`), and the warp cap includes an orbit around them.
  - **Engines** (`satMake`): the LMC's track is kept whole and shared (`cfg.trk`); other objects keep a 16-point ring. Eager engine (`satNow`, every object up to date: the map, the ship) and lazy ones (the worker's projected orbit): an object is moved on only when the ship might be within its reach (it can't move faster than 4 v0), plus a conservative candidate list (`satCandidates`). All give identical results: `scripts/sat_det*.py`; the ship follows its projected orbit to 0 pc over 420 Myr with warp changes (`scripts/sat_follow.py`). Bug found on the way: computing an object's force could extend the LMC track, which reused the force accumulator, so engines differed (30 pc drift); the LMC is now looked up first.
  - **Accuracy** (`scripts/sat2_test.py`, 3 Gyr vs steps 4× finer): LMC, SMC, Sgr, Fornax, Draco, Leo I, ω Cen, 47 Tuc within 0.03 kpc; median of all 0.013 kpc; the 10% in the inner galaxy differ by 1.5–5.7 kpc, as much between 4× and 16× finer (`scripts/sat3_test.py`): chaotic orbits through the bar. With the NFW halo the LMC (first infall) swings out to 154 kpc after 1.2 Gyr and back to 34 kpc at 2.5 Gyr (it went out to ~290 kpc with the Hernquist halo). Orbits around objects (`scripts/sat_orbit.py`): 20 pc from ω Cen 41 orbits within 18.1–20.0 pc; 47 Tuc 9.8–10.0 pc; 1 kpc from Fornax 0.82–1.19 kpc over an orbit; 8.7 kpc from the LMC stays bound for 3 Gyr (1.8–43 kpc, tidally stretched).
  - **Cost:** first version 357 ms of CPU per simulated Gyr for the eager engine; now 155 ms (`scripts/sat_cost.py`) from: each step's end acceleration cached in the ring (SATF = 10 values per sample) and reused as the next step's start (one force per step, not two); inner clusters (apocentre < 30 kpc) feel the LMC through its tidal tensor along the stored track (linearly interpolated, used while |x| < 0.3 d_LMC; skipping the LMC altogether moved ω Cen 1.6 kpc in 3 Gyr, the tensor 0.08 kpc); h = 0.08 r_p/v_p, minimum 0.2 (accuracy unchanged, `scripts/sat2_test.py`: median 0.014 kpc after 3 Gyr). The main thread no longer extends the projected orbit's tail (that needed a second lazy engine): with satellites on it drops passed points and asks the worker for a new orbit when fewer than 90% remain; at 1 Gyr/s in the halo a rebuild takes ~0.4 s and at least 17% of the path is always left (`scripts/path_refresh.py`). Headless frame rates at 100 Myr/s are now about the same with and without satellites (`scripts/sat_perf2.py`).
  - **Bug fixed:** the worker built its satellite engine with the default galaxy parameters (the `satcfg` message didn't carry them), so its projected orbit could differ from the ship's; `satcfg` now includes `physicsParams()`. Worker and main thread now give bit-identical paths (`scripts/sat_det5.py`).
- **NFW dark halo (replaces the Hernquist halo):** the Hernquist halo (8.33 × 10¹¹ M☉, a = 28 kpc) had only 6.4 × 10¹¹ M☉ within 200 kpc, so v_c fell too fast far out; the LMC swung out to ~300 kpc and took ~23.5 Gyr to sink by dynamical friction (literature: ~2–3 Gyr, e.g. Cautun et al. 2019). The NFW halo is fitted to the same two local constraints: the dark mass within 8.2 kpc (4.27 × 10¹⁰ M☉) and the local dark density (0.36 GeV/cm³), so the solar neighbourhood is unchanged (v_c 231.2 km/s at 8.2 kpc, as before). Further out: v_c 199 km/s at 50 kpc, 178 at 100 kpc; M200 = 1.02 × 10¹² M☉, c = 12.4 (typical of a Milky Way-mass halo). Speed: the NFW force needs a logarithm, so m(x)/x² is tabulated against s = r/(r + r_s) (8,192 intervals, linear interpolation, exact formula in the last 256 where the table would be coarse): 36 vs 34.3 ns per force evaluation (+5%; `scripts/nfw_speed.py`), relative error of the tabulated force ≤ 2 × 10⁻⁹ within 10 kpc, 7 × 10⁻⁸ to 100 kpc, 8 × 10⁻⁶ to ~520 kpc, where the exact formula takes over (`scripts/nfw_acc2.py`). The potential (for energies and the Jacobi constant) uses the exact formula. LMC with the NFW halo (`scripts/lmc_long.py`): apocentre 154 kpc at 1.2 Gyr, pericentre 34 kpc at 2.5 Gyr, within 10 kpc by ~7 Gyr, 1 kpc at 16.9 Gyr (no friction: 47–182 kpc, period 3.1 Gyr). Still slower than the literature, because ln Λ = ln(r/1.6a) with the LMC's large a (16 kpc) made the friction weak (now calibrated: below).
  - **Display:** map and minimap markers (clusters warm dots, dwarfs blue rings sized by R_e, labels for M* ≥ 10^5.5 or when zoomed in past 60 px/kpc); pilot's view rings with name and distance (dwarfs when bright or within 20 kpc, clusters within 2 kpc). Display toggle "Globular clusters and dwarf galaxies" (Milky Way only; off removes their gravity too). Also fixed: a projected orbit requested before a relaunch could be installed after it (reset now cancels requests).
- **Orbital data panel** (replaces the readout above the attitude controls, `#readout`, a grid): in the frame chosen with the Frame button, position R, φ, z and velocity v_R, v_φ, v_z in cylindrical coordinates (φ and v_φ positive in the direction of the galaxy's rotation, which is counter-clockwise in the simulation's x, y: the Sun has v_φ ≈ +243 km/s; rotating frame: φ from the bar's long axis; inertial: from a fixed direction, the bar's at θ = 0), |v|, the spherical radius r (= distance to Sgr A\*, which replaces the old "Sgr A\*" line), and the next pericentre and apocentre in r with the time until each (`nextApsides`: first local minimum/maximum of r along the projected orbit after the ship, refined by a parabola through the three points around it; "—" where there is none within the projection or the orbit is hidden). Distances `fmtLen`: kpc ≥ 0.1 kpc, then pc, AU (≥ 100 AU), and below that r_s. Short landscape screens: three column pairs, 4 rows (apsides in the third pair); otherwise two pairs, 6 rows. Check (`scripts/orb_test.py`): at the Sun, panel peri 8.1198 kpc in 13.49 Myr and apo 9.7063 kpc in 108.05 Myr vs a direct integration 8.1198 kpc / 13.52 Myr and 9.7063 kpc / 108.05 Myr. No overlaps at the five test sizes.
- **Second chord cause (fixed):** while a new projected orbit was being computed (after every burn tick), the one shown stopped dropping the points the ship had passed (and `path.elapsed` was reset at the request), so the line from the ship ran back to where it was when the request went out. At 1 day/s near the hole, where an orbit takes 0.7 s, a few frames' delay is a large arc: in `scripts/chord2_test.py` (short burns at 1 day/s at the start orbit) 92–103 of ~260 frames had the path's first point > 10% of the radius from the ship, up to the whole diameter. Now the orbit shown keeps its own `path.elapsed` and keeps dropping passed points until it is replaced; the pending one's clock is `pendElapsed` (from `traj.lag` at the request), taken over on install. Now 0 frames (worst 1.8% of the radius).
- **SAS lock (as KSP in time warp):** the SAS target (`sasTarget`: direction and its own turning rate ff per tick) is shared by the wheel controller (`sasTorque`) and a lock. When the target turns faster than SAS_LOCK_ON = 0.6 rad per real second (released below SAS_LOCK_OFF = 0.4), the SAS stops applying torque, sets the angular velocity to the target's and, at the end of the tick (after the ship has moved), aims the nose exactly at the target (`sasSnap`, keeping the roll). Manual input releases it; it re-engages when the input stops. A green ring round the active SAS button shows it (`body.sas-locked`). While locked the ship has no spin of its own (the lock aims it); on release because the target slowed (lower warp, further out) it takes the target's present turning rate, and on release by the stick none. (At first it kept the target's rate while locked, ~9 rad/s at 1 day/s at the start orbit, so dropping to 1 h/s left it spinning: `scripts/unlock_test.py`, now ≤ 0.38 rad/s and 0° off prograde.) Ordinary flight (e.g. the Sun at ≤ 10 Myr/s) never locks, so free rotation and wheel-steered SAS are unchanged. `scripts/lock_test.py`: at the Sgr A\* start orbit at 1 day/s the prograde hold drifted up to 40° and the centre hold up to 180° before; now 0° (pro, retro, centre); the Sun at 100 Myr/s locks (0°, was 0.04° with the wheels), at 1 Myr/s it doesn't; stick → released, let go → locked again.
- **Linear throttle, fuel gauge, faster warp near the hole:** the slider is now linear (acceleration = 1 g × position; notches at 0.25, 0.5, 0.75 g). A blue fuel gauge (`#fuelBar`, red below 10%, hidden when fuel is unlimited, tooltip with km/s left) sits beside the throttle; the fuel line left the readout. `WARP_ORBIT_S` = 0.5 s (was 2): one local orbit may take half a real second, so the caps are now 30 r_s and 200 r_s 1 day/s, 1,000 AU 10 yr/s, 1 pc 10 kyr/s, 100 pc–1 kpc 10 Myr/s, the Sun 100 Myr/s, 20 kpc and beyond 1 Gyr/s. With 1 g at the start orbit: ~850 km/s per real second (the engine cap and the orbit cap are both 1 day/s there).
- **1 g engine; flights start in real time:** full throttle is now 1 g (`THRUST_MAX = G_ACC`, ten times Daedalus's peak; slider label up to "1.00 g"). At the 1 day/s burn cap: ~850 km/s per real second; at the Sgr A\* start orbit (1 h/s): ~35 km/s per real second. The 1 g spiral escape from the start orbit takes 37 game days, ~5.6 real minutes (`scripts/spiral_real.py`); the whole Daedalus tank lasts ~42 s at full throttle far out. Launch and reset now set 1 s/s (`WARP_ONE`) instead of pausing. `scripts/approach_test.py`: capture from the 200 r_s fly-by with ~2,000 km/s in 2.4 s.
- **Fixed warp levels, warp caps and the time panel:**
  - **Levels** (`WARP_LEVELS`, game seconds per real second, the same everywhere): pause, 1 s/s (real time, `WARP_ONE`), 1 min/s, 1 h/s, 1 day/s, 1 yr/s, 10 yr/s, 100 yr/s, 1 kyr/s, 10 kyr/s, 100 kyr/s, 1 Myr/s, 10 Myr/s, 100 Myr/s, 1 Gyr/s. (The old 1× was ~32 kyr/s, 2,500× ~80 Myr/s.) Keys , . / as before (/ = real time).
  - **Cap** (`warpCap`): the highest level at which one local circular orbit, 2π√(r/g_r) from the full gravity at the ship (Sgr A\* included), takes at least `WARP_ORBIT_S` = 2 real seconds. Measured: 30 r_s 1 h/s, 200 r_s 1 day/s, 1,000 AU 1 yr/s, 1 pc 10 kyr/s, 100 pc–1 kpc 10 Myr/s, the Sun 100 Myr/s, 60 kpc 1 Gyr/s. While the engine fires (with fuel): at most 1 day/s (`WARP_BURN`; 0.1 g gives 85 km/s per real second). The level chosen (`warpIdx`) is kept; the level in use (`warpEff`) is the lower of it and the caps, so the warp climbs back on the way out. The panel says "orbit limit" or "engine limit" (tooltip: the level set). This replaces the automatic slowdown near Sgr A\* (the 50 Myr rule) and the 4 h/s burn clock; `timeScale` survives only as the integrator's step rule in `canonH`.
  - **Consequence:** burns near the hole run at most at the orbit cap, e.g. 1 h/s at the start orbit (3.5 km/s per real second at 0.1 g). A 0.1 g spiral escape from the start orbit (405 game days, ~34,000 km/s) takes ~57 real minutes; at 1.6 g ~3.5 min (`scripts/spiral_real.py`).
  - **Time panel** (top right, `#timePanel`): analogue clock of the time since launch/reset (short green hand Gyr, a turn = 10 Gyr; long white hand hundreds of Myr, a turn = 1 Gyr; thin orange hand tens of Myr), the digital time, the warp control and the limit note. The rate and time lines left the readout. On short landscape screens the panel is a compact two-column block (236 px wide) clear of the throttle.
  - **Top bar:** the four round buttons sit between the insets and the panel, centred on the screen where possible (`layoutTop`), as a row of four or, where that doesn't fit, a 2 × 2 block; the insets shrink if needed (96 px on a 360 px wide phone). No overlaps at 390×844, 360×740, 844×390, 640×360, 1280×800 (`scripts/layout_test.py`).
  - Tests now map the old warp factors to the nearest new level with an injected `oldWarp(W)` helper. Checks: `scripts/warpcap_test.py`, `scripts/engine_test.py` (85 km/s per real second from the Sun, 3.5 at the start orbit, 0.1 g in game time); `scripts/approach_test.py`: the 200 r_s arrival is now captured (bound) with ~1,060 km/s in 12.5 s, since burns run at 1 day/s near periapsis.
- **Real engine (constant acceleration in game time) and fuel:**
  - **Acceleration:** full throttle = 0.1 g in game time (`THRUST_MAX = 0.1 G_ACC`), the peak of Project Daedalus (BIS 1978: 7.54 MN, ~54,000 t at ignition → ~0.014 g, ~8,000 t at stage-1 burnout → ~0.1 g; ~0.03 g average; 2.05 + 1.76 yr burns to ~0.12 c). Quadratic slider as before; its label now shows g. No more scaling by the clock or by the hole's orbital speed (`THRUST_BOOST` removed).
  - **Clock while firing:** far out a tick is centuries, so while the engine fires (with fuel) Dt = min(normal, `burnDt()`) = `BURN_HOURS` (4 h) of game time per real second at 1×, in proportion to the warp (400 h/s at 100×, 1.1 yr/s at 2,500×). Full throttle: ~14 km/s per real second at 1×, 1,400 at 100×. Near Sgr A\* the automatic clock is already slower (40 s/s at 1× at 30 r_s, 1.1 days/s at 2,500×), so burns there take long: ~97 km/s per real second at 2,500× at 30 r_s, where the orbital speed is 40,000 km/s.
  - **Fuel:** total speed change, set in the menu's settings (slider: 1,000 / 3,000 / 10,000 / 36,000 km/s (Daedalus, default) / unlimited), refilled at launch and reset, shown in the readout (`fuel`). Empty: no thrust and no burn clock.
  - **Rate readout** now goes down to min/s and s/s.
  - **Checks** (`scripts/engine_test.py`): 0.100 g in game time at 1×, 100×, 2,500× from the Sun and at Sgr A\*; fuel used = Δv; empty tank leaves the clock alone. `scripts/approach_test.py` (burns at 2,500× now): from the 200 r_s fly-by (~0.07 c) the whole Daedalus tank is spent in ~1.5 s of real time (625 game days) without capture: a realistic engine cannot brake a fast fly-by of Sgr A\*; approach slowly instead.
  - **Known issue (not fixed):** the rotating-frame leapfrog's Coriolis kick slowly adds speed to fast, unbound motion far out: a ship leaving at 0.12 c gains ~40% in inertial speed over 2.7 Gyr (`scripts/farfield.py`). Bound orbits are unaffected in practice (Jacobi drift ~6e-4 per 10,000 time units, as before).
- **Chord across the projected orbit (fixed) and no thrust boost:**
  - *Chord:* the trajectory kept its own time `traj.t` and compared it with `simTime`, which keeps counting over all flights. Near Sgr A\* a tick is as short as ~1e-13 time units (1× at 30 r_s), below the rounding of a `simTime` of ~10⁴ (after a long flight), so ship and projected orbit fell out of step and the drawn line from the ship jumped ahead along the orbit (a chord). Now `traj.lag` holds only how far the ship shown is ahead of its trajectory state (always under one step), and the flight timer is its own sum `flightTime` (reset at launch/reset). `scripts/chord_test.py` (sets simTime = 6e4 first): no frames with the path starting > 20% of the radius from the ship (was 1–149 per phase).
  - *Thrust boost off* (`THRUST_BOOST = false`): the engine near the hole is no longer scaled up by the hole's orbital speed; the push per real second is the same km/s per second as anywhere (Δv per tick = accel × DtUser, so it scales with the warp setting). Capture from a 200 r_s fly-by now takes ~780 s of full thrust in `scripts/approach_test.py` (was 9.8 s; cap raised to an hour). Set `THRUST_BOOST = true` to restore it.
- **Rate and flight timer (readout, always shown):** `rate` is simulated time per real second (Dt × 60 ticks/s: h/s, days/s, yr/s, kyr/s, Myr/s; "paused", or "stopped" after the event horizon); it was shown only near Sgr A\*. `time` is the simulated time since launch or reset (`flightT0`, set in `resetShip`; resuming from the menu keeps it), in days, yr, Myr or Gyr. It is the simulation's (Newtonian, coordinate) time, i.e. what clocks far from the hole, such as at the Sun, count; the ship's own clock (gravitational and velocity time dilation) is not modelled. Fits on 640 × 360 landscape without overlapping the controls. `scripts/timer_test.py`, `scripts/timer_small.py`.
- **One trajectory, whatever the warp (`canonH`, `canonStep`, `traj`):** after escaping Sgr A\* onto a bar-scale orbit, the projected orbit changed whenever the time warp did. A warp change rebuilt it from the ship, the point interval (and so the step sizes near the hole, where each point used the clock rate at its start) depended on the warp, and the ship's ticks used yet other steps. Built from one state, the orbit 600 Myr ahead differed by 15 pc (100×) to 1 kpc (2,500×) from the 1× one. These orbits are nearly radial and pass within 0.1–8 pc of the hole on each return, so they are chaotic: even halving the step four times leaves 2–5 kpc differences after 300–600 Myr (`scripts/conv_test.py`), and no step is accurate enough to make the prediction converge. What can be made exact is consistency:
  - **Canonical step** `canonH(s)`: dt × timeScale, and within r < 4 (~130 pc) at most 0.02 r/|v| (fast plunges through the centre); a function of the state only. `canonStep` takes it; the projected orbit's point is `PATH_IV` = 2 of them, at every warp (22,550 points, 600 Myr), so a warp change no longer rebuilds it.
  - **The ship** keeps its trajectory state `traj.s` at time `traj.t`, advanced each tick in whole canonical steps up to the clock; the ship shown is that state carried on by the remaining fraction of a step (smooth at low warp). Thrust changes `traj.s`. Anything that sets the ship directly (launch, reset, resume, tests) is detected (the shown state no longer matches) and the trajectory restarts from it. The projected orbit is built from `traj.s` (`trajState`), with `path.elapsed` = simTime − traj.t.
  - **Results:** the prediction 120 Myr ahead moves 0.0 pc across seven warp changes (was 11–25 pc, `scripts/follow_test.py`); over 1.1 Gyr with warp changes and repeated close passes, the ship's trajectory matches the original projected orbit's points to 1e-6 pc (`scripts/follow_exact.py`). Far from the hole the step is dt as before. At 500× the ship's distance to the next projected point is 2 pc (was 25). Frame rates unchanged (`scripts/perf_canon.py`). The path is still exact only for the game's physics: physically, orbits through the centre are chaotic, and a small burn changes them a lot.
- **Dust on lensed stars:** stars behind Sgr A\* within the lensing cone (θ < asin(3e4 r_s / D), the whole sky within 3e4 r_s ≈ 2,500 AU) are drawn by `lensStar`, which left out dust extinction and reddening. Looking through the central dust, that showed as a sharp-edged disc of extra stars around the hole (12° across at 12,000 AU, shrinking with distance; a sphere-like edge when flying through). Now the same A_V and colour shift as for directly seen stars (along the unbent line of sight) are applied to their images. At the Sgr A\* start the whole sky is lensed, so it was undimmed before; it now shows the dust like everywhere else. `scripts/cone_test.py`. (Checked and ruled out: the streak cut-off for fast-moving star groups, which near the hole switches faint groups off at a radius set by the warp, but they hold ≤ 2 stars there: `scripts/fast_check.py`.)
- **No drawn photon ring:** the shadow used to have a 35%-opacity warm-white stroke at 1.02 × its radius, which read as a grey boundary. A real photon ring is higher-order images of the whole sky: as bright per unit area as the sky itself and far thinner than a pixel, so against the glow it is invisible and against stars it shows only as stretched images piled at the edge, which the lens table already draws. The shadow is now a hard black disc. The softer, lighter glow around it is physical: near the edge the rays come from widely different directions, including the brighter sky towards the poles (screen value ~110 vs ~65 in the dusty plane), so lensing fills in the dust-darkened centre (~90 next to the shadow at 1 kpc vs 65 unlensed). `scripts/edge.py`, `scripts/edge2.py`.

## Contour levels with Sgr A*

- The unsoftened black hole made Φ_eff at the centre enormously deep, so the 10 levels (spaced evenly from the centre's value up) were all squeezed near the top and the small map showed a single contour. The lowest level now comes from the galaxy without the black hole (`phiMW(…, false)`). Zoomed in where the black hole dominates (the top level, Φ_eff at the edge of the view, lies below that), the levels are placed at radii spaced evenly in log from a tenth of the view's radius to its edge. The "spread the levels over what it shows" rule now applies to the main map when zoomed in too, not only the small map. `scripts/cont_check.py`.

## Sgr A*: black hole, time scaling, lensing

- **Gravity:** the MW black hole is now unsoftened, Paczyński–Wiita: Φ = −GM/(r − r_s) (floored at r − r_s ≥ 0.5 r_s), r_s = 2GM/c² = 1.235e-8 units = 0.085 AU (c = 1223.6 v0). ISCO 3 r_s, marginally bound 2 r_s. Crossing r_s sets `shipLost` (clock stops, warp → pause, readout says so) until reset. (Was softened over 0.1 kpc; galaxy-scale orbits unchanged.)
- **Clock:** Dt = DtUser × timeScale, timeScale = min(1, t_orb,BH(r)/50 Myr), t_orb,BH = 2π√(r³/GM) — only within ~107 pc of the centre. An orbit around the hole at any radius takes ≥ 1,570 s real at 1× (100×: 16 s). `DtUser` is the warp setting; everything per-tick uses the effective `Dt`. Readout adds "Sgr A* <distance>" within 100 pc (pc / AU / r_s) and "clock <rate>" when slowed.
- **Integrator:** steps within 4 units (133 pc) of the centre are split so each sub-step is < t_orb,BH(r)/400 (≤ 100,000). One orbit at 30 r_s: radius constant to 3e-5.
- **Engine:** Δv per tick = accel × DtUser × max(1, √(GM/r)) — the same push per real second however slowed the clock, scaled up by the hole's circular speed where that exceeds v0 (≈ 1,000 km/s per second at 30 r_s). Capturing from a fly-by at 200 r_s: ~10 s of full thrust (`scripts/approach_test.py`).
- **Projected orbit:** each point is interval·dt × timeScale (at the point) on, with its time stored (`path.t`); points are dropped when `path.elapsed` (the ship's time since the request, kept separately so tiny steps aren't lost in `simTime`'s precision) passes them; the worker catch-up drops by time too; `shipAhead` binary-searches the times. Near the hole the 22,550 points cover ~12 orbits.
- **Start "Orbiting Sgr A*"** (Milky Way, in L3's place, key 3; map marker at the centre labelled Sgr A*): circular orbit at 30 r_s (2.55 AU, 0.134 c) in the plane, nose to the hole, paused; the map zooms to 2.5× the orbit. Map zoom range now 0.3–1e10 (pinch/scroll; double-tap resets); the event horizon is drawn black and the ISCO dashed when > 0.4 px. Insets zoom (in log, ~2 s from galaxy to hole) down to 10 r_s and reset on jumps.
- **Rendering (no ray tracing):** deflection α(b) = max(weak-field 2/b + 2.945/b² + 5.333/b³, strong-deflection −ln(b/b_c − 1) − 0.4002) (b in r_s, b_c = 3√3/2). Glow: each glow pixel's line of sight within the lensed cone is bent by α (shows the sky at angle θ − α from the hole's direction); captured rays keep their direction (no dark halo), and the shadow (radius asin(b_c √(1 − 1/D)/D)) is drawn sharp on top as a plain black disc (see below). Stars behind the hole: β(θ) = θ − α(D sin θ) tabulated per frame (600 points packed towards the photon ring), inverted for ±β → two images with magnification |sin θ / sin β / (dβ/dθ)|. Active only when the Einstein angle √(2/D) exceeds ¼ pixel (within ~1 pc at default zoom). Sgr A* has no visible disc (realistic: its ring is radio). Pilot frame at 30 r_s ≈ 5 ms. `scripts/sgra_shots.py`.

## Dust

- **Model** (physics script, so the worker has it): optical depth per unit length, V band. Disc τ0 e^{−(R−R0)/3.5 kpc} e^{−|z|/130 pc} (1 − e^{−(R/2.5 kpc)³}), τ0 = 0.92/kpc (A_V = 1 mag/kpc at the Sun); bar lanes 18 τ0 along y = ±0.2a (leading edges: +y at +x), Gaussian width 0.08a, envelope e^{−((|x|−0.55a)/0.38a)²}, h_z 67 pc; CMZ 25 τ0, σ_R 200 pc, h_z 50 pc. Disc and lanes × clouds: exp(2.0 n − 0.55), n = value-noise fBm at 500/170/60 pc (amplitudes 0.6/0.3/0.15; the finest octave only on steps < 200 pc). None in the elliptical.
- **Sky maps:** each ray step adds τ_step from `dustSeg` (vertical part integrated exactly between the step's ends, horizontal factors and clouds where the step is nearest the plane; skipped if > 8 h_z from it) and attenuates emission by e^{−(τ + τ_step/2)}. Steps near the ship and the dust layer ≤ max(1.5, 0.15 s) (≈ 50 pc, growing 15% per step); approaching the plane, ≤ max(2, |z|/2)/|d_z|, which also removed ring artefacts from rays stepping over the thin stellar disc when seen from above. Cost per 288×144 map: 140 → ~500 ms at the Sun, 115 → 240 ms 3 kpc above (worker; frame rate unaffected).
- **Stars:** each map also stores τ to 100 pc, 333 pc, 1 kpc, 3.3 kpc per pixel (`tau`); `dustTauTo` interpolates in distance, and model stars get A_V = 1.086 τ and E(B−V) = A_V/3.1 (colour classes shifted). Real stars (catalogue magnitudes include extinction) are not dimmed again. SKY_LOGK raised 0.08 dex to compensate: model sky at the Sun brighter than 0…6.5 now 4, 10, 49, 136, 457, 1,532, 4,887, 8,580 (real 4, 15, 49, 174, 511, 1,593, 4,928, 8,647). Pilot frame 3.66 → 3.92 ms.
- **Side view:** seen from −Y with the dust in front absorbing (`dustAt`, coarse clouds). ~18 ms per regeneration (every 250 ms at most when the view changes).
- Views (`scripts/dust_shots2.py`): from the Sun the band is split and mottled and the bulge is mostly hidden; from 5 kpc above, clouds and lanes across the bar and disc.

## Model sky tuned to look like the Sun's

- The real sky near the Sun has about twice as many bright stars (brighter than ~3) as the model gave from the HYG per-bin densities (2, 6, 25, 94 brighter than 0…3 against 4, 14, 52, 185): Hipparcos parallaxes underestimate the distances of distant luminous stars (pushing them into fainter M bins), and the Sun sits among nearby luminous stars (Gould Belt).
- `SKY_LOGK`: per-bin log factors on the thin and young discs' φ (old populations unchanged), fitted (`scripts/cmat.py` computes the model's expected counts per bin and magnitude at the Sun from the app's own densities; `scripts/fitk4.py` fits) to the whole-sky counts brighter than 1…7 and the colour-class mix (B 17, A 22, F 13, G 4, K 31, M 13%), smooth in M, with the faint end (M ≥ 6) trimmed 0.07 dex. Factors: ×30 at M = −6 falling to ×1 at M ≈ −1, ×0.5–0.6 at M = 1–4.
- Result (`scripts/modelsky.py`, a model-only sky 2 pc from the Sun vs the real one): brighter than 0…6.5: model 2, 10, 49, 173, 470, 1,578, 5,068, 9,154; real 4, 15, 49, 174, 511, 1,593, 4,928, 8,653. Colour mix model 13/16/12/8/34/17% vs real 13/23/15/6/32/11%. So flying away from the Sun the sky keeps the same character; elsewhere it scales with the local star density as before (1 kpc inwards 12,250 visible, 1 kpc out 7,600, 300 pc up 4,700).

## The real night sky at the Sun; pause

- **Real stars:** on a Milky Way Sun start (ship within 0.5 pc of the Sun's starting point at a refill), the pool starts with the 14,989 HYG v3 stars with V < 7 (Hipparcos new reduction parallaxes and proper motions; radial velocities where known, the other 4,178 drawn from N(0, 20 km/s)). Embedded as base64 Int16 (`REAL_STARS_B64`, 320 kB): galactic X, Y, Z (0.1 pc), heliocentric U, V, W (0.1 km/s), M_V×100, (B−V)×1000. Mapping: X (to the Galactic centre) → −ŝ (ŝ = the Sun's outward direction in the model), Y (rotation) → ẑ×ŝ, Z (north) → +ẑ; velocities relative to the local flow = UVW + (11.1, 12.24, 7.25) km/s. Model stars are then added (to each bin's target) only where they would be fainter than V = 7 from the Sun; real stars are never removed by the density upkeep, only when they leave their visibility sphere.
- **Handedness:** the ship's right wing is r = u × f, so the simulation's axes plus camera are the mirror image of a right-handed set. The real-star mapping (with north = +z) has the same handedness, so the sky comes out the right way round: `scripts/hand_test.py` (orientation of Betelgeuse–Rigel–Bellatrix) and `scripts/const_plot.py` (Orion, Big Dipper, Cassiopeia, Crux/Centaurus drawn by the simulator vs. an independent gnomonic projection from RA/Dec, `scripts/const_compare.png`): identical. Seen through the same camera, the galaxy turns clockwise from the north, as the real one does.
- **Counts:** brighter than 0…6.5 at the start: 4, 15, 49, 174, 511, 1,593, 8,648 (real ~4, 14, 52, 185, 550, 1,720, 9,100). After 4 s at 500× (3.7 kpc travelled) 128 real stars remain.
- **Gaia:** the Gaia archive and VizieR aren't reachable from the build environment, and Gaia DR3 saturates at G ≈ 3 and is incomplete and less precise for the brightest stars, so Hipparcos (via HYG) remains the reference for the naked-eye sky.
- **Pause:** WARP_LEVELS now start with 0 (WARP_PAUSE; label "⏸ paused"); launch and reset set it. With Dt = 0 the physics stands still but rotation and SAS run in real time, so you can look around; thrust has no effect. ',' from ½× goes to pause; '/' still goes to 1×.

## Star colours and brightnesses from colour–magnitude diagrams

- **Local CMD from real stars:** `SKY_CMD` = counts of HYG v3 stars (Hipparcos + Yale BSC + Gliese) with V < 6.5 per absolute-magnitude bin (M_V −6…12) and B−V class (−0.35 + 0.15k, 16 classes); 8,600 stars: 17% B-type colours, 22% A, 13% F, 4% G, 31% K, 13% M (spectral letters: B 18, A 21, F 14, G 13, K 28, M 6%). `SKY_LOGPHI` refitted per bin so the model disc reproduces the HYG count in every bin (`scripts/lf3.py`; sparse bright end M ≤ −2 smoothed by a weighted straight line in log φ). The old fit (to apparent-magnitude counts only) put 2,000 naked-eye stars at M = −6; HYG has 14.
- **Four populations** (`skyComps`): thin disc (pop 0), thick disc (1), bulge + bar (2; also the elliptical's stars), young thin disc (3: the B−V ≤ 0.4 part of bins M < 3, scale height 100 pc, thin-disc midplane density). Each star's population is drawn from the populations' densities × their φ at its position; its colour from that population's part of the bin's CMD row (young: blue classes; thin: the rest; thick/bulge: B−V ≥ 0.55 above the turnoff M_V ≈ 4, i.e. giants, and the full main sequence below), thick −0.1 (metal-poor), bulge +0.05 (metal-rich). Bins without naked-eye stars (M ≥ 7) use the main-sequence B−V(M_V) of Pecaut & Mamajek. Thin-disc φ rescaled per bin (`skyNorm`) so all populations together give the local φ at the Sun.
- **Dispersions:** young (10,7,5) or (18,12,9) km/s; thin (28,18,14) for B−V < 0.6 else (35,23,20); thick (60,45,40) lagging 40 km/s; bulge (100,90,85) lagging 0.4 v_c; elliptical isotropic 150.
- **Drawing colours:** B−V → T (Ballesteros 2012) → blackbody RGB (Charity's D65 table), saturation ×1.6, normalised to full brightness; 16 colour classes × 6 brightness bands, buffers grown on demand.
- **Visibility spheres** now reach the bin's brightest stars (M − 0.5); targets integrated in horizontal slices packed around the plane (17 across the sphere + 50-pc steps within ±400 pc of the plane), 5 points per slice, because the young layer is far thinner than the brightest stars' spheres; magnitude-limit bisection on refill and every 60 ticks.
- **Results** (`scripts/cmd_test.py`): Sun 8,390 visible (HYG 8,600; catalogue total 9,100), cumulative brighter than 1…6: 5, 25, 97, 350, 1,308, 4,571 (real 14, 52, 185, 550, 1,720, 5,173: the brightest stars are under-represented by ~2×, because each bin's stars are spread smoothly while the real bright stars are partly local clustering; adding dust extinction (0.7–1 mag/kpc, `scripts/lf4.py`) barely helped, so it is not modelled). Mean B−V of visible stars: Sun 0.77, 1.5 kpc up 0.94 (thick disc ~25%), bulge 0.96 (V < 3.9), elliptical 1.26. Tick ~0.3 ms, pilot frame ~4.5 ms.

## Pilot view: the naked-eye sky

Replaces both the 14,000 galaxy point stars and the earlier local star field in the pilot's view (the map keeps the 14,000 galaxy stars). Display toggle "Stars (pilot's view)".

- **Magnitude-limited population:** every star brighter than V = 6.5. Bins M_V = −6…+12 (1 mag, stars uniform within ±0.5) with local densities φ(M) (SKY_LOGPHI, per pc³ per mag) fitted (`scripts/lf2.py`, regularised towards a standard local LF) so that, with the model's own disc density, the whole-sky counts at the Sun match Gaia/Tycho counts brighter than V = 1…7 (14, 52, 185, 550, 1720, 5173, 16064; 9,116 < 6.5). In-app at the Sun: 27, 69, 224, 697, 2086, 6354 and 9,444 < 6.5 (bright end ~25% high: in-bin spread and small numbers). φ scales with ρ★(x)/ρ★(8.2 kpc, plane). Visibility distance d = 10^((6.5 − M + 5)/5) pc (≤ 4 kpc). Above SKY_CAP = 20,000 the limit is lowered by bisection (bulge at 1 kpc: V < 3.8; inner disc 4 kpc: V < 5.6). 1 kpc above the plane ~2,400 visible, 10 kpc up ~2.
- **Types:** blue (OB), white (A), yellow (F/G), orange/red (K/M, giants) mixed by M; dispersions (σ_R, σ_φ, σ_z) = (10,7,5), (18,12,9), (30,20,16), (35,23,20) km/s. Elliptical: old types only, isotropic 150 km/s, no rotation.
- **Dynamics:** pool of stars relative to the ship, velocities relative to the local standard of rest (v_c at the ship's radius). Hill's equations in the plane (Coriolis 2Ω, tide 4ΩA x_R with Oort A from dv_c/dR; spawned with the shear −2A x_R), vertical acceleration from a 20-pc table of the model's g_z at the ship's (x, y). Semi-implicit Euler per tick (κDt ≤ 0.05).
- **Pool upkeep:** fill by density rejection on launch/jump/galaxy change; a star leaving its sphere is replaced by one entering (flux-weighted on the surface, i.e. at the faintness limit, so it fades in); every 10 ticks the per-bin targets are re-estimated from 64 fixed quasi-random points (fixed so they don't jitter) and stars are added at the edge or removed from the outer shell. Groups whose stars would cross their sphere in < 0.4 s of real time are dropped (high warp).
- **Star sizes/brightness** (BANDS, pilot view): sizes 3.8, 2.9, 2.3, 1.9, 1.6, 1.4 px and alphas 1, 1, 0.95, 0.8, 0.6, 0.42 from brightest to faintest (were 2.6–1 px, alphas down to 0.17), so the faint stars are easy to see on phones. Drawn as round dots (one arc subpath each, one fill per band and colour): no measurable cost over squares (~4.8 ms per pilot frame either way, 2,250 stars on screen at the Sun, 3,500 in the bulge).
- **Cost:** tick 0.1–1 ms; pilot frame 3.7 ms vs 5.7 ms before (the galaxy stars' orbits no longer need updating in the pilot view). `scripts/sky_test.py`.

## Nearby stars and rescaled time warp *(the local star field below was replaced by the naked-eye sky above)*

- **Why the galaxy felt small:** 14,000 galaxy stars are ~400 pc apart near the Sun, and at the old 1× (Dt 0.2, 1.6 Myr per real second) the ship covered ~400 pc/s, so stars streaked past like buoys. More galaxy stars barely help (spacing ∝ N^(−1/3)); measured pilot-view cost 9 / 13 / 22 ms per frame for 14k / 40k / 100k stars.
- **Local star field** (`drawField`, Display toggle "Nearby stars", on by default): ~3000 stars within radius R_f of the ship at number density n = 0.004 pc⁻³ × ρ★(ship)/ρ★(8.2 kpc, plane) (luminous density for the MW), R_f = (3N/4πn)^(1/3): ~57 pc at the Sun, ~16 pc in the bulge, ~160 pc 1 kpc above the plane, capped at 2 kpc. Procedural: octave cell grids (level l: cells 0.5 pc × 2^l, 8 stratified candidates each, shown if (i + hash)/8 < n/n_l), cross-fading over the top fifth of each octave; edge fade over 0.3 R_f; brightness L·(0.35 R_f)²/d² with L from the galaxy stars' luminosity function, tints hashed. The field moves with the local standard of rest (circular speed at the ship's radius, averaged over azimuth; none in the elliptical): `fieldQ` advances by the ship's velocity relative to it (Sun: 18 km/s). Fades out when the flow exceeds ~R_f/2 per real second (gone by 100× warp). Cost: no measurable change (~0.5 ms or less). `scripts/field_test.py`.
- **Time warp rescaled:** WARP_BASE 0.2 → 0.004, levels ½, 1, 5, 10, 50, 100, 500, 2500× (Dt 0.002…10; the old 1× is now 50×, the old 50× is 2500×). At 1× a real second is 32 kyr; the Sun drifts 0.6 pc/s past its neighbours.
- **Sub-step ticks:** when Dt < dt (0.1), each tick is one leapfrog step of size Dt (`integrate(s, n, h)`); the projected orbit keeps dt steps with points every max(2, Dt/dt) steps (22,550 points at ≤50×), and `pathClock` drops points as the ship passes them (and counts them for the worker catch-up). `shipAhead` indexes the path by its point spacing. The ship and its projected orbit now use slightly different step sizes at low warp, so they agree to ~1e-3 units rather than exactly. `scripts/warp_test.py`.
- **Engine 50× stronger** (THRUST_BASE 0.0005 → 0.025) so a burn at 1× changes the speed by the same km/s per real second as before (full throttle ≈ 6 km/s per second).

## Sun start: Milky Way only

- The Sun (option 6, key 6) is offered only in the Milky Way; the barred (Williams & Evans) galaxy has just L1–L5 (its bar is too strong at the Sun's radius for a meaningful solar orbit). The menu map marks the Sun only in the Milky Way, and the view fit no longer reserves room for it in the barred galaxy.
- Fixed a double Sun symbol on the menu map: the marker was drawn as ☉ *and* labelled "☉ Sun"; the label is now "Sun". `scripts/sunmenu_test.py`.

## SAS targets, anti-centre marker, inertial default

- **"Turn with the bar" (R) removed**: holding the attitude in the rotating frame only made sense on corotating orbits. R now does nothing (still not reset).
- **New SAS modes**, buttons in a second row (4 × 2 grid above the stick, `--sasrow` 106 px; landscape: 4 × 2 beside the stick): **centre** (C), **anti-centre** (O, outwards), **north pole** (N), **south pole** (U, under). Icons match the HUD markers (yellow diamond, crossed diamond, cyan N/S circles). Same shortest-arc controller as prograde; feed-forward is the target's own turning rate: for the centre line r × v_inertial / r², for the poles zero (fixed in space). Roll follows the target's rate.
- **Prograde/retrograde feed-forward** now includes the velocity's turning, v × acc / v² (gravity, plus Coriolis and centrifugal in the rotating frame, plus Ω), not only the frame's rotation. Previously they lagged by ~0.2–0.3° at 1× and could not hold at 50× warp; now 0° at 1×, and within 0.03° at 50× in the inertial frame. (In the rotating frame at 50× the target's angular acceleration exceeds the reaction wheels' and it cannot hold.) `scripts/sas2_test.py`.
- **HUD anti-centre marker:** a yellow crossed diamond, labelled, shown when in view (no edge arrow: the centre's arrow points the other way).
- **Inertial frame by default** (map, speed readout, prograde markers); the Frame button / F switches to the rotating frame. The physics still integrates in the bar's frame.

## Map contours and inset zoom

- **Contours are lines** on both the full map and the small map (marching squares on the same 200 × 200 grid of Φ_eff, one segment per crossed cell, saddles resolved by the cell-centre value), yellow at 55% opacity. On the full map they are drawn into a cached layer redrawn only when the contours or the view change (or every frame in the inertial frame, as the bar turns): ~10 ms per map frame in headless Chromium vs ~15 ms for the old points.
- **Insets zoom to the projected orbit:** the small map's half-width is 1.1 × the projected orbit's farthest point from the centre (sampled, ≤2000 points), the side view's height fits the orbit's greatest |z|; they zoom out at once and in gently (8% per frame); minimum 0.5 kpc. With the orbit hidden they fall back to the galaxy's features. When zoomed inside corotation the small map spreads its 10 contour levels over what it shows.

## Milky Way model (third galaxy, now the default)

A multi-component mass model, added as a third galaxy (**Milky Way / Barred / Elliptical** in the menu); it is the default, starting at the Sun. All forces are closed-form, with no logarithm or branch in the force: ~41 ns per force evaluation, vs ~78 ns for the Williams & Evans bar (and 46 ns for the first version of this model).

| Component | Model | Parameters |
|---|---|---|
| Thin disc (stars + gas) | Miyamoto & Nagai (1975) | 5.5 × 10¹⁰ M☉, a = 3.2 kpc, b = 0.25 kpc |
| Thick disc | Miyamoto & Nagai | 0.65 × 10¹⁰ M☉, a = 2 kpc, b = 0.8 kpc |
| Boxy/peanut bulge | Long & Murali (1992) needle, Plummer-softened | 45% of bar mass, half-length 0.2a, softening 0.5 kpc |
| Long bar | same | 55% of bar mass, half-length a, softening 0.5 kpc |
| Bar mass | slider 0–3 × 10¹⁰ M☉ | default 1.0; mass below 1.0 goes into a round Hernquist bulge (scale 0.5 kpc), so v_c barely changes |
| Halo | NFW (Navarro, Frenk & White 1996), force tabulated | K = 4πρ_s r_s³ = 6.118 × 10¹¹ M☉, r_s = 16.74 kpc: M200 = 1.02 × 10¹² M☉ (R200 = 208 kpc, c = 12.4); 6.6 × 10¹¹ M☉ within 100 kpc (was Hernquist 8.33 × 10¹¹ M☉, a = 28 kpc; see below) |
| Sgr A* | softened point mass (always on) | 4.3 × 10⁶ M☉, softening 0.1 kpc |

Fitted (`scripts/mwfit.py` + `scripts/fit5.py`, least squares) to:

| Quantity | Model | Measured |
|---|---|---|
| v_c at 8.2 / 12 / 20 kpc | 231 / 224 / 214 km/s | 232, falling 1.7 km/s/kpc (Eilers et al. 2019) |
| Baryons within 1.1 kpc of the plane at the Sun | 43.3 M☉/pc² | 43.8 (McKee et al. 2015) |
| Baryon density in the plane at the Sun | 0.085 M☉/pc³ | 0.084 (McKee et al. 2015) |
| Dark matter at the Sun | 0.0095 M☉/pc³ = 0.36 GeV/cm³ | 0.49 ± 0.13 (McKee); 0.3–0.5 typical |
| Thick disc share of local stars (surface density) | ~12% | ~12% (Bland-Hawthorn & Gerhard 2016) |
| Mass in the bulge box ±2.2 × 1.4 × 1.2 kpc | 1.85 × 10¹⁰ M☉ | 1.85 ± 0.05 (Portail et al. 2017) |
| Long bar mass | 0.55 × 10¹⁰ M☉ | 0.54 (Portail et al. 2017) |
| Dark mass within 100 kpc | 5.1 × 10¹¹ M☉ | ~5.5–6 (disputed) |

- v_c at 2, 4, 6, 8.2, 12, 20, 50 kpc: 197, 232, 237, 231, 224, 214, 189 km/s. Q_T at 2, 4, 6, 8.2 kpc: 0.25, 0.31, 0.05, 0.013.
- **Default bar** (5 kpc, 35 km/s/kpc, within the Gaia-era 33–41): R_CR = 6.62 kpc (𝓡 = 1.32); L1/L2 at 6.88 kpc (unstable), L3–L5 stable.
- **Sun's orbit over 1 Gyr:** 8.06–9.99 kpc, |z| ≤ 119 pc (bar mass 0: 8.11–9.29 kpc). `scripts/mw_sun.py`.
- **Stars** trace the luminous components only (discs, bulge, bar). Near the Sun σ_R/σ_φ/σ_z = 17/19/26 km/s, median |z| 156 pc. Sampled vertical fractions in R = 3.5–4.5 kpc agree with direct integration to ~1% (`scripts/mw_col.py`).
- **Not modelled** (would cost speed): exponential disc edges (MN discs fall as a power law, ~50% too dense at 12 kpc), separate in-plane and vertical bar widths, spiral arms.
- **Glow:** log tone curve (black point 0.1, top 60) and gain 23 for the MW.
- `scripts/mw_test.py` (forces vs potential gradient, Laplacian vs density, v_c, Q_T, Lagrange points, Sun's orbit, cost), `scripts/mw_menu.py` (picker, bar-mass note and reset).

## Physical units and Milky Way defaults

Everything shown is in physical units; the physics still runs in the original units, so all the checks in this file still apply (numbers below that are in "units" are simulation units).

- **Scale:** 1 length unit = 1/30 kpc, so the core radius R_c = 50 units = 1.67 kpc; v₀ = 1 = 245 km/s; so 1 time unit = 0.133 Myr and 1 frequency unit = 7350 km/s/kpc. Black hole: GM = μ v₀² R_c with v₀² R_c / G = 2.33 × 10¹⁰ M☉.
- **Defaults (roughly the Milky Way):** bar half-length a = 5 kpc (the old default 3 R_c, so the model's shape is unchanged), pattern speed Ω_p = 35 km/s/kpc. Corotation then falls at 6.2 kpc (𝓡 = R_CR/a = 1.25); the azimuthally averaged circular speed is 125, 196, 229, 238, 242, 244 km/s at 2, 4, 6, 8.2, 12, 20 kpc. The elliptical's starting radius is 6 kpc (the old 3.6 R_c); projected orbit 600 Myr.
- **Settings:** the bar is set by half-length a (0.5–12 kpc) and pattern speed Ω_p (km/s/kpc), replacing 𝓡. 𝓡 = R_CR/a is derived: R_CR is found by bisection where the minor-axis circular frequency equals Ω_p. The pattern-speed slider's range follows a, from 𝓡 = 2 (slow) to 𝓡 = 1 (corotation at the bar's end; 23.3–41.5 km/s/kpc for a = 5 kpc); a note under it gives R_CR and 𝓡. Changing a keeps Ω_p (clamped into the new range) and moves corotation. η is unchanged (dimensionless, Ṙ_CR / v₀); with η ≠ 0 the bar evolves at fixed 𝓡 as before. Black hole mass is shown in 10⁹ M☉ (Milky Way: 0.004), starting radius in kpc, projected orbit length in Myr.
- **Readout:** speed in km/s, radius and height in kpc. A ship at L5 in the inertial frame reads Ω_p R_CR.
- `scripts/units_test.py` checks all of this.
- **Start at the Sun** (barred galaxy, sixth option, key 6): 8.2 kpc from the centre, 27° behind the near end of the bar (in the direction of rotation), 20.8 pc above the plane; velocity = circular speed at 8.2 kpc averaged around the circle (238 km/s) plus the solar peculiar motion (U, V, W) = (11.1, 12.24, 7.25) km/s (Schönrich, Binney & Dehnen 2010), so 251 km/s in the inertial frame; nose along the direction of travel. In the start menu its starting point is marked ☉ on the map (tap to select). `scripts/sun_test.py`. **Caveat:** this model's bar is much stronger at the Sun than the Milky Way's: the maximum tangential-to-radial force ratio at 8.2 kpc is Q_T = 0.12 (0.23 at 6 kpc, 0.06 at 12 kpc; `scripts/qt.py`), versus ~0.01–0.02 for the real Galaxy, because the needle convolution elongates the whole potential, halo included. So the Sun's orbit here wanders between 7.6 and 13 kpc over a few hundred Myr (with a 1 kpc bar: 7.9–9.1 kpc). Its vertical oscillation reaches ~220 pc (the real Sun ~100 pc), since the flattened halo is a weaker vertical restoring force than the real stellar disc.

## Settings and time warp

- **Galaxy settings live in the start menu**, before launch. A **Use default settings** box (ticked by default) hides them; untick it to show the sliders for the current galaxy (bar: corotation radius / bar length, bar length, deceleration η, vertical flattening q_z; elliptical: axis ratio q, black hole, starting radius) plus the projected orbit length. Ticking it again puts every value back to its default. Changing a setting (or the galaxy) in the menu moves the preview ship to the new start point and removes **Resume flight**, since that flight was in a different galaxy. The bar-length slider now starts at 0.01 (was 0.0001), so its 0.01 steps land exactly on the default 3.0.
- **The in-flight ⚙ sheet ("Display")** keeps only display toggles: projected orbit, potential contours, stars on the map, starlight glow, Lagrange points, and reset zoom. The rotating-frame checkbox is gone (the Frame button and F do it); the simulation-speed slider is replaced by time warp.
- **Time warp (as in KSP)**: a ◀ ▶ control at the top right, under the buttons, with KSP-style arrows, one per rate from 1× up, filled up to the current rate (at ½× the first arrow is filled at half strength), and the rate. Rates ½×, 1×, 2×, 5×, 10×, 25×, 50× of the base speed 0.2 (Dt = 0.1…10) *(rescaled since: see "Nearby stars and rescaled time warp")*. Keys **,** / **.** slower/faster (also < / >), **/** back to 1×. Reset and launch return to 1×. Rotation stays in real time at any warp. `scripts/settings_test.py` checks all of this.

## Stars on the map

The old "stars animation" (2,000 dots on circles at the circular speed) is replaced by the simulation's own 14,000 stars (the pilot's-view stars, on their guiding-centre orbits with radial and vertical epicycles), drawn from above in the frame shown on the map, faint and bright stars at two opacities, under the contours. On by default (Display settings). They're drawn into their own layer, redrawn every third frame (they move well under a pixel per frame at 1×) or when the view changes, with only the stars inside the visible circle drawn (~6,000 of 14,000 at the default zoom); `scripts/mapcost.py`. The star sample is generated when this is switched on, not only for the pilot's view.

## Defaults

- **Simulation speed 0.2** at 1× warp (was 1.0, the desktop's value): simulated time per 60 Hz tick. The projected orbit then holds projTime / Dt = 25,000 points; the map draws every ⌈n/3000⌉th point and the side view every ⌈n/1500⌉th, so drawing cost is unchanged. Thrust per tick scales with the speed (it's an acceleration), so burns take the same simulated time.
- **Vertical flattening q_z = 0.71**, the flattest the bar model allows (its density goes negative below 1/√2), so the galaxy is as disc-like as possible.

## 3D flight

The ship flies in 3D in the same models the stars use, which reduce exactly to the 2D desktop potentials at z = 0:
- **Barred galaxy:** Williams & Evans (2017) eq. 5 with T² = R_c² + y² + z²/q_z². Gravity: g_x as in 2D; ∂Φ/∂T = v₀²/(2a)[atan(χ₁/T) − atan(χ₀/T)], so g_y = −(y/T)∂Φ/∂T and g_z = −(z/(q_z²T))∂Φ/∂T. The vertical flattening slider (q_z, 0.71–1, default 0.71) now affects the ship too, and is sent to the background thread.
- **Elliptical:** prolate, Φ = ½v₀² ln(R_c² + x² + (y² + z²)/q²), with the black hole −GM/√(r² + ε²) using the 3D r.
- **Integrator:** the same kick-drift-kick leapfrog with z added. The bar rotates about z, so the Coriolis, centrifugal and Euler terms have no z part: vertical motion feels gravity only. A planar orbit stays exactly planar (z = 0, v_z = 0 after 2000 time units), so all 2D regression tests are unchanged (desktop match ~1e-11).
- **Attitude:** three unit vectors in the bar's frame (nose f, right wing r, roof u = f × r), turned about the ship's own axes and re-orthonormalised after each turn. Thrust is along f. Launch and reset give level flight along +x.
- **Rotation with inertia (reaction wheels):** the stick, keys and roll buttons apply angular acceleration (1.5 rad/s² at full deflection, in real time, independent of simulation speed); the angular velocity (yaw, pitch, roll in the ship's axes) carries on until stopped. It is rotation relative to the stars: with none, the attitude is fixed in the inertial frame, so in the simulation's frame (rotating with the bar) all three axes turn by −Ω·Dt about z every tick (`scripts/inertial_test.py`: over 600 ticks the bar-frame heading changes by exactly −Ω·Dt·600 and the inertial heading by 6e-15; a pitched nose keeps its tilt). A half turn, accelerating then braking, takes ~2.9 s.
- **SAS (as in KSP)** *(superseded in part: see "SAS targets" above; the R mode is gone)*, toggle buttons with the other attitude controls on the left: a row above the stick and roll buttons (on short landscape screens a 2 × 2 block beside them), or keys **T** (kill rotation relative to the stars), **R** (turn with the bar, R for rotating frame: matches the angular velocity Ω ẑ, in the ship's axes (Ω·Dt)(u_z, −r_z, −f_z) per tick, so the attitude stays fixed in the rotating frame; drift 1e-4 rad over 600 ticks, settles in 1–2 s even at speed 10; barred galaxy only), **P** (hold prograde), **B** (hold retrograde); tap/press again for off. R no longer resets the ship (too easy to hit next to the flight keys); use the ↺ button. Kill rotation brakes each axis at the full rate. Prograde/retrograde (in the frame shown on the map, like the markers; in the rotating frame they add the bar's rotation as feed-forward) turn the nose along the shortest arc: the angle error is split into yaw and pitch, and each axis aims for the rate min(0.8√(2αe), 0.25 e per tick), the fastest that can still brake in time, so it arrives without overshoot; roll is just damped. With the ship at rest (no velocity) they act as kill rotation. Manual input on an axis overrides SAS on that axis while held. `scripts/sas_test.py`: 1 s of input gives 1.5 rad/s, which persists; kill rotation stops it in 60 ticks; from 72° off and tumbling, prograde/retrograde lock on within ~2 s and then track the slowly turning velocity (it turns at ~2Ω in the rotating frame) to within 0.3–0.5°; also in the inertial frame. The thruster flames on the map and in the side view show which way the applied torque (pilot or SAS) is turning the nose as drawn in that view: the change of the nose direction, yaw·r + pitch·u, projected with the nose onto the view, 2D cross product. They show only above 2% of the full rate. (Previously only yaw was shown, on the map only, and any non-zero value lit a full flame, so numerical residuals ~1e-7 of full torque could keep a flame on or off arbitrarily.) Once the ship turns with the bar at the right rate no torque is needed to keep it turning, so the flames go out; they fire to spin it up, after manual steering, and when the time warp changes (rotation runs in real time, so the rate needed per real second changes). `scripts/flame_test.py`.
- **Lagrange points:** stability now also needs Φ_zz > 0 (vertical motion decouples); all five are vertically stable for these models, so the menu labels are unchanged. The elliptical starts are tested with a copy nudged by 0.001 in x, y and z; the labels are also unchanged.
- **Maps:** the main map still looks down on the plane (the ship icon shows the nose's direction in the plane, foreshortened when it points out of it). A **side view** inset shows the galaxy edge-on along the map's y axis (so in the inertial frame the bar turns in it), same scale both ways, widening to keep the ship in view. Its background is the model's 3D density summed along the line of sight on a log scale (72 px wide, 16 samples per pixel, recomputed at most 4× a second). It shows the plane, the projected orbit in (x, z), the Lagrange points, the centre and the ship. In the map view it sits top left (where the title was); in the pilot's view it sits below the small top-down map, or beside it on short landscape screens. Tap either inset to go back to the map.
- **Readout:** speed (3D), cylindrical radius and height above the plane.
- **Checks** (`scripts/phys3d.py`): gravity matches −∇Φ by finite differences to ~1e-9 in both models (with and without the black hole); the midplane force is identical to the 2D call; the Jacobi constant along an inclined orbit drifts 6e-4 over t = 10,000 for the bar, the same as a planar orbit with this integrator (the Coriolis kick is not exactly symplectic), and 1e-7 for the elliptical. `scripts/worker3d.py`: the background thread's 3D path matches an in-place integration exactly. `scripts/keys_test.py` and `scripts/pilot_func.py` check every key, the stick and the roll buttons turn the ship the right way, and that the pilot's view moves accordingly.

## Pilot's view

Launching from the start menu goes straight into the pilot's view (resuming a flight keeps the view you were in). The eye button in the top bar (or **V**, Kerbal's camera key) switches to a view out of the cockpit along the ship's nose, rolling and pitching with the ship. The faint cyan line is the galaxy's plane on the horizon (the vanishing line of the plane), and cyan **N**/**S** circles mark the directions straight out of the plane. A small top-down map and the side view sit in the corner; tap either to go back. Pinch or scroll to zoom (field of view 90° down to 15°), and double-tap to reset.

**Reference frame button** (barred galaxy; also **F**). Above the flight stick, in both views, it switches between the frame rotating with the bar and the inertial frame. This changes the map and minimap, the speed readout (inertial velocity = rotating-frame velocity + Ω × r, so a ship parked at L5 reads 0 rotating and Ω·R_CR = 0.884 v₀ inertial), and the prograde/retrograde markers. It stays in step with the Settings checkbox. It's hidden for the non-rotating elliptical. The speed and radius readout now sits in the same panel in both views.

**Markers** (KSP style), drawn at their 3D directions. An arrow at the screen edge points the way to turn towards the centre or the prograde marker when it is out of view.
- Prograde (green circle) and retrograde (crossed circle), in the frame selected for the map.
- The galactic centre (yellow diamond).
- The Lagrange points (pink ticks).

**Stars that trace the mass (3D):**
- **Models.** Each galaxy is a 3D model whose midplane (z = 0) potential is exactly the 2D potential the ship flies in, so the orbits don't change:
  - *Barred galaxy:* the full 3D potential of Williams & Evans (2017, MNRAS 469, 4414; arXiv:1705.04645), eq. 5, with T = √(R_c² + y² + z²/q²). The density comes from their eq. 7, which is positive for q > 1/√2. q is the vertical flattening, set by a slider (0.71–1; default 0.71, the flattest allowed and the closest to a disc galaxy; the paper's figures use 0.9); since the 3D update it shapes the ship's orbits too.
  - *Elliptical:* prolate, symmetric about its long axis: Φ = ½ v₀² ln(R_c² + x² + (y² + z²)/q²), with density ρ ∝ (1 + 2/q²)/D − 2(x² + (y² + z²)/q⁴)/D², where D = R_c² + x² + (y² + z²)/q². This is positive over the whole q range.
- **Sampling.** Stars are drawn from the 3D density inside a sphere of radius 5× the corotation radius. Both models are symmetric under x, y and z sign flips, so one octant is tabulated and stars get random signs. The table is a 160 × 48 polar grid in the plane with 48 z cells per column, with cells finer near the centre and the plane. Each star picks a column by cumulative mass, then a z cell, then uniform positions within cells. A fixed seed means the same stars return when the galaxy is regenerated (bar length in 3% steps, q, or the bar's vertical flattening).
- **Even brightness in every direction.** A flat (rectilinear) image's pixels cover less sky away from the centre: solid angle ∝ cos³θ off-axis. Each glow contribution is therefore divided by cos³θ so the glow shows true surface brightness. Before this fix, a uniform sky rendered at 0.12× brightness at the top of a phone screen and 0.49× at the sides; now it's flat to within sampling noise (repeat runs scatter 0.91–1.15 around 1). The glow can be turned off in Settings ("Starlight glow"), leaving only point stars.
- **What's drawn.** 14,000 stars as points, plus the unresolved glow, 112 pixels across the field of view, smoothed (three box-blur passes), with an asinh brightness stretch (as in astronomical images).
- **Glow ∝ density (exact, no sampling noise).** The glow's brightness in each direction is proportional to the density integrated along the line of sight: with N stars spread like ρ, the light per solid angle is N D₀² ⟨L⟩ ∫ρ ds / M (the s² of the volume element cancels the 1/s² of the brightness; M = mass in the sphere). `skyMap()` integrates this on the background thread for every direction from the ship (a 288 × 144 longitude–latitude map; steps of 12% of the distance from the galaxy's centre, min 3 units; ~0.03–0.16 s on a laptop) and the frame just reads the map for each glow pixel, so turning is free. As the ship moves the glow changes continuously: maps are computed ahead of time for where the ship will be (read off the projected orbit, or extrapolated for up to 30 time units when it's off), each tagged with its simulation time, and every frame blends the two maps whose times bracket the present. The spacing adapts to the measured compute time (the next map is requested ~1.5 compute times ahead) and is otherwise at most 6 units of travel. (The first version refreshed a single map every 25 units, which made visible steps on orbits through the centre, e.g. the elliptical's box orbit, where the light changes quickly with position.) A teleport (reset, new start, resumed flight) keeps the old glow until a fresh map for the new position arrives. `scripts/boxglow.py` records the glow every frame along a box orbit: the largest change between glow refreshes is 0.2% at speed 0.2 and 6% at speed 1 (the real change while crossing the core); at speeds 5–10 maps are tens of units apart and the blend becomes coarse but stays continuous. Previously the glow came from 80,000 random samples with a spread of luminosities (blotchy: each glow pixel held a few samples, and the luminosity spread doubled the noise), and samples brighter than 0.005 were left out as "resolved", which dropped the light of everything within ~640 units, including the galactic centre seen from inside. Now all of the light is in the glow (a real galaxy's stars are far too many to resolve) and the point stars are a sprinkling on top. Without a background thread the samples are still used, now also with all their light. GLOW_GAIN was re-measured (230) for the same look from L5 (~40% opacity along the plane).
- **Display stretch with a black point** (auto exposure was tried and removed: the faint halo light still made a strong glow looking out of the plane). The tone curve is asinh((x − 1.8)/2) / asinh((60 − 1.8)/2), x = light × gain, with x ≤ 1.8 black, as when displaying astronomical images. Measured x: ~2.2 looking out of the plane from L5, ~5.8 along the plane, ~31 at the centre, 14–24 at the centre seen from far outside, which map to about 5%, 35%, 83% and 60–76% opacity. So the sky away from the plane is dark, the plane is a band, and from far outside the bar is a clear ~2:1 elongated glow while the faint outer halo drops to black. That shape is the model's real surface density: the needle bar is only ~a = 150 units long, and most of the mass is the flattened isothermal halo.
- **What it looks like.** These potentials describe the total mass, mostly a flattened isothermal (dark) halo, so the stars trace the total mass. From inside, the sky is a diffuse glow brightening towards the centre rather than a thin band. From outside, the barred galaxy is a bright bar inside a rounder halo (flatter at lower q), and the prolate elliptical is drawn out along its long axis. Inside, with the flattest setting (the default), the plane shows as a band across the sky.
- **Checks.**
  - `scripts/density3d_check.py`: eq. 7 and the prolate formula match a numerical 3D Laplacian of the potentials to ~1e-5, are positive at 20,000 random points for q = 0.72–0.9, and both 3D potentials reduce exactly to the 2D ones at z = 0.
  - `scripts/stars3d_test.py`: 80,000 sampled stars compared with an independent reference (numerical Laplacian of eq. 5 on a 3D grid) over 30 regions of radius × height × direction show median differences of 1.5–3.6%. The only regions above ~3σ are inside r < 50, where the reference grid is coarse. RMS x : y : z extents match to 1–2% (bar q = 0.75: 172 : 161 : 109 vs 173 : 162 : 109; prolate q = 0.72: 184 : 132 : 134 vs 185 : 132 : 132). No negative densities.
  - Changing the vertical flattening regenerates the stars and leaves the orbit unchanged (difference 0).
- **Star orbits** (`starKinematics()` and `starOrbitPos()`; the 14,000 point stars move every frame, while the glow is the population average, which the orbits keep steady):
  - *Core fix.* The mass coordinate originally started at the innermost tabulated density contour, so the stars inside it (the core: an ellipse ~12 × 54 units along the bar, ~10 units in the elliptical) were all placed on that contour, leaving the centre empty (visible with the stars on the map). Levels now extend to the density peak (fractional level −0.5), where ln Σ is quadratic in radius, so r = r_innermost(angle) √(2 fl + 1). `scripts/hole.py`: stars within R < 10 now 63 vs 75 expected (bar) and 165 vs 180 (elliptical), previously 0 and 44; the 30-region density and dispersion checks are unchanged.
  - *Guiding centres keep the density steady.* In the frame where the galaxy's shape is fixed (the bar's frame), each guiding centre flows along a contour of the surface density Σ(x, y). The local speed is ∝ |∇ln Σ|, so time spent on each stretch is ∝ the mass there: the flow is v = (1/Σ) ẑ × ∇F(Σ), with ∇·(Σv) = 0. Each contour's circuit time is set by Ω_c(R) − Ω_bar, using the azimuthally averaged midplane circular frequency. Stars inside corotation stream forwards, those outside drift backwards. Elliptical stars go round in both directions at random (little net rotation).
  - *Radial oscillations, as large as the vertical ones.* A star's radial position is its mass coordinate S, the fraction of the galaxy's mass inside its density contour. The population is uniform in S, so it stays steady under any motion that keeps it uniform. Points spread evenly over a sphere project evenly onto its axis (Archimedes), and turning the sphere keeps them even. So S is mapped to height on a unit sphere, each star is put at a random longitude, and it turns about its own tilted axis at the epicyclic frequency κ of its guiding radius (κ² = R dΩ²/dR + 4Ω²). This gives S = c + A cos(κt + θ), which stays inside [0, 1], with amplitudes that shrink naturally near the centre and the edge. The tilt spread is independent of position, and its overall size is calibrated when the stars are generated so the radial velocity dispersion matches the vertical one. The tangential swing that goes with it (2Ω/κ times the radial one) is applied along the star's contour.
  - *Vertical oscillations.* Amplitudes come from the Abel inverse of each column's vertical density profile (stored in units of the column's rms height and rescaled to the local rms height as the star moves), p(A) = −2A ∫₀^∞ ρ′(√(A²+u²))/√(A²+u²) du, so the profile is kept exactly. With the earlier Gaussian-velocity shortcut the density drifted 20% within t = 3000. The frequency is ν = √(∂²Φ/∂z²) at the midplane for small amplitudes; large amplitudes use ν_eff = √(2[Φ(Z) − Φ(0)])/Z from the 3D potential, giving the right energy. Without this, stars near the centre reached ~9 v₀.
  - *Checks.*
    - `scripts/orbits_test.py`, with 60,000 stars: the density in 30 3D regions stays within 5–11% (median) of the model at t = 0, 3000 and 12,000, with no drift over time. Vertical periods match 2π/ν.
    - `scripts/dispersion_test.py`: velocity dispersions σ_R / σ_φ / σ_z in four radial bins. σ_R/σ_z is 0.80–1.25 for the bar at q = 0.71, 0.88–0.94 at q = 0.9, and 0.72–0.93 for the elliptical (previously the radial motion was about 5× smaller than the vertical). Dispersions are 0.45–0.95 v₀, around v₀/√2 for an isothermal halo.
  - *Cost.* Generating 94,000 stars with orbit tables for 14,000 takes ~0.2 s on the background thread (~1.2 s on a 4×-throttled CPU), with amplitude tables shared across 2 × 4 blocks of columns. Moving the stars costs ~11 ms per frame on the throttled CPU.
  - *Simplifications.* These are guiding-centre-plus-epicycle approximations, not integrated orbits. A star keeps the shape of the vertical amplitude distribution of the column it started in, scaled to the local thickness. The black hole adds no stars.
- **Performance.** Sampling takes ~0.1 s on the background thread (~0.4 s on a 4×-throttled CPU). The view costs ~22 ms per frame coasting and ~31 ms turning on a CPU throttled 4× in a software-rendering browser; the glow is recomputed every other frame unless the ship is turning.

## Performance notes: is WebAssembly worth it?

I benchmarked the hot loop (the 50,000-step projected orbit, same equations) in Node 22, which uses Chrome's V8 engine:

| | Time for 50,000 steps | Result |
|---|---|---|
| JavaScript (the app's loop) | 6.9 ms | reference |
| WebAssembly (AssemblyScript, -O3) | 4.9 ms | identical to 8 decimal places |

That's about 1.4× faster. The loop is dominated by `log` and `atan2`, which V8 already compiles to fast machine code, so WebAssembly has little to win. Rust or C would land in the same range; I couldn't build Rust here because its WebAssembly toolchain download was blocked.

The real cost is *when* the work happens. While coasting, a tick costs ~0.02 ms because the orbit is extended incrementally. While thrusting, the whole projected orbit is recomputed every frame: ~8 ms on a desktop, roughly 35 ms on a phone-speed CPU, which can drop frames. A Web Worker or spreading the rebuild over several frames fixes that regardless of language.

### Background thread (implemented)

The projected orbit and the elliptical-galaxy stability check now run on a Web Worker, so thrusting no longer stalls the animation.
- **One copy of the physics.** The equations live in `<script id="physics">`, which has no DOM access. The page runs it, and the worker is built from the same text (a `blob:` URL), so there is no second copy of the physics to keep in sync.
- **How a rebuild works.** The worker integrates from a snapshot of the ship. When its result arrives, the ship has flown on a few ticks, so that many points are dropped from the front of the path and the same number added at the end.
- **Exact.** For both galaxies, the worker's path after catch-up matches one computed in place exactly (difference 0). While coasting, the ship lands exactly on each successive path point.
- **During a burn,** the cyan line can lag the ship by a frame or two.
- **Fallback.** If a device can't create the worker, the app falls back to computing on the main thread, as before (tested with `Worker` removed).
- **Timing.** On a CPU throttled 4× (roughly phone speed), in a headless browser that draws in software and tops out at ~30 fps:

| | Coasting | Thrusting |
|---|---|---|
| Before (main thread) | 30 fps | 15 fps |
| With the background thread | 29 fps | 24 fps |

The 27 ms rebuild is gone from the main thread. A real phone draws with the GPU and has more cores, so the coasting ceiling will be higher (typically 60 fps) and thrusting should stay close to it.

## Physics fix: Euler force

The desktop `totalForce()` had the y-component of the Euler force as `- OmegaDot * dy`; it should be `- OmegaDot * dx`, so the fictitious force is `-dΩ/dt × r = (Ω̇ y, -Ω̇ x)`, the same sign convention as the Coriolis term already in the code. This is corrected in `integrate()` in `www/index.html`. It only matters when the bar is speeding up or slowing down (η ≠ 0).

Check (`scripts/euler_check.py`): a force-free particle integrated in a frame with time-varying Ω and mapped back to the inertial frame should move in a straight line. With the original term it is off by ~400 units after t = 600; with the corrected term the deviation is ~6e-9.

With η = 0 the mobile and desktop trajectories agree to ~1e-11 after 50,000 steps. With η ≠ 0 they now differ, because of this fix.

## Dynamical friction calibrated on N-body simulations

- **Coulomb logarithm:** ln Λ = ln(r/ε) with ε from Jethwa, Erkal & Belokurov (2016, MNRAS 461, 2212, eq. 7), fitted to GADGET-3 simulations of LMC-like haloes falling into a 10¹² M☉ Milky Way: ε = 2.2 r_s − 14 kpc for r_s ≥ 8 kpc, else 0.45 r_s, r_s the NFW scale radius. Our objects are Hernquist (M, a); r_s is that of the NFW halo with M200 = M (200 × critical density, h = 0.7) whose Hernquist match a = r_s √(2 m(c)) (Springel et al. 2005) has this a (`satDFEps`, main thread; sent to the worker in the config). LMC: c ≈ 12, r_s = 8.9 kpc, ε = 5.5 kpc (was 1.6a = 25.7 kpc, so at 50 kpc ln Λ is now 2.2 instead of 0.67, and it no longer vanishes inside 26 kpc). Dwarfs: ε = 0.45 r_s (Sagittarius 0.8 kpc).
- **Result** (`scripts/lmc_long.py`): the LMC swings out to 124 kpc at 0.9 Gyr, comes back to 22.5 kpc at 1.9 Gyr and is within 10 kpc at 2.36 Gyr (1 kpc at 3.0 Gyr). Cautun et al. (2019, MNRAS 483, 2185; same friction prescription, 2.5 × 10¹¹ M☉ LMC, 10¹² M☉ Milky Way) find a merger (within 10 kpc) in 2.4 (+1.2/−0.8) Gyr. No friction: 47–182 kpc, period 3.1 Gyr. (After that the LMC sits in the centre as a 1.4 × 10¹¹ M☉ Hernquist halo: no tidal stripping is modelled.)
- **LMC step:** its grid step was set from its estimated pericentre (47 kpc), too coarse once friction brings it to the centre (0.46 kpc error at 3 Gyr, passed on to everything through its pull and the reflex term: median 0.28 kpc). Now `SAT_HLMC` = 1 time unit (0.13 Myr; 7,500 track samples per Gyr, ~0.8 MB): LMC within 0.03 kpc of 4× finer steps, median of all objects 0.04 kpc after 3 Gyr (`scripts/sat2_test.py`; the 10% in the bulge differ by up to ~11 kpc, chaotic orbits, now also stirred by the LMC passing through).

## Stars of the clusters and dwarf galaxies (stage 2)

- **Populations** (`scripts/build_populations.py` → `data/populations.json`, embedded as `POP_DATA`): MIST v2.5 isochrones (Park et al. 2025; Dotter et al. 2026; the files shipped with FSPS, github.com/cconroy20/fsps `ISOCHRONES/MIST`, [α/Fe] = +0.4 for clusters, +0.2 for dwarfs, 0 for the metal-rich SFHs), Kroupa IMF 0.08–100 M☉, every isochrone point weighted by the IMF between its neighbours' midpoints (pre-main-sequence stars included: at young ages they are the low-mass stars; white dwarfs from the isochrones' cooling sequences; neutron stars 1.4 M☉ and black holes 0.1 m_i as remnant mass). M_V from log L and T_eff with the Torres (2010) bolometric corrections (Rayleigh–Jeans slope above 50,000 K, Pecaut & Mamajek's slope below 3,550 K); B − V from T_eff by inverting Flower (1996). Output: stars per L☉,V per bin M_V = −10…+12 and B − V class (the app's 16). Populations: old (12.5 Gyr) at [Fe/H] = −2.25, −1.75, −1.25, −0.75, −0.25 for clusters (M/L_V 1.96, 2.13, 2.46, 3.11, 4.50: measured globular clusters ~2) and dwarfs; star-formation histories: LMC and SMC constant over 12.5 Gyr ([Fe/H] −0.5, −1.0; Harris & Zaritsky 2004/2009), Sagittarius 4–12.5 Gyr (−0.5), Fornax 1–10 Gyr (−1.0). Each object: the population at its catalogue [Fe/H] (dwarfs without one: Kirby et al. 2013, [Fe/H] = −1.68 + 0.29 log(L_V/10⁶ L☉)), scaled to its catalogue M_V.
- **Where the stars are and how they move** (`sstProfilePos`, `sstVelocity`): clusters: the Plummer sphere (a = half-light radius) with the exact isotropic distribution function (Aarseth, Hénon & Wielen 1974) in the cluster's own potential; dwarfs: a Plummer tracer of scale R_e in the truncated Hernquist halo, isotropic Gaussian velocities with σ(r) from the Jeans equation (tabulated per object), below 0.95 v_esc; the LMC: exponential disc (R_d = 1.5 kpc; van der Marel 2001), Gaussian vertical profile with rms √2 × 0.5 kpc, oriented as measured (inclination 26.2°, line of nodes PA 154.5°, near side north-east, clockwise on the sky: van der Marel & Kallivayalil 2014; normal computed in `build_satellites.py`), mean rotation = the halo's v_c less the asymmetric drift (v_φ² = v_c² − σ_R² R/R_d), σ_R = 25, σ_φ = 20 km/s, σ_z = ν z_rms (ν = v_c/R, the vertical frequency of a spherical potential near the plane; ≤ 40 km/s), so the layer is in equilibrium. Equilibrium check (`scripts/sst_equil.py`, 2,000 stars for 8 dynamical times): ω Cen, 47 Tuc, Draco, Sculptor, SMC Lagrangian radii and rms speed within ~5%; Fornax r10 −9%; LMC disc r50 +3%, z_rms +10% (it was +35% with constant σ_z and an exponential layer).
- **Pool** (`sst*`, main thread; like the Milky Way's naked-eye sky): an object is active when its brightest stars could be seen (distance < their visibility distance + 12 a, or + 8 R_d). Per object and bin: a ball around the ship of radius d_b where the bin's brightest stars reach the limit, holding N_b × F stars, F the fraction of the object's stars in the ball: exact for Plummer (`plumInBall`: shells of the ball's offset sphere, 16-point Gauss–Legendre in enclosed mass) and by slices for the disc (`discInBall`: each slice's circle integrated over rings in enclosed mass). One magnitude limit for all, lowered by bisection when more than SST_CAP = 8,000 would be visible (ω Cen from 50 pc: V < 4.2; from its core: V < 0). New stars are drawn from the whole object or uniformly in the ball weighted by density, whichever is likelier to succeed; stars leaving their ball are replaced in its outer shell (within 0.5 mag of the limit, so they fade in); targets every 10 ticks, active objects every 30. Orbits: kick-drift-kick in the object's gravity (`satPull`), sub-stepped to 1/40 of the dynamical time at the stellar scale; when a tick exceeds 8 of those (warp too high to follow the orbits), the stars are left still, since the population is in equilibrium and looks the same at any moment. Bins whose stars would cross their ball in < 0.4 s (fast ship or fast stars) are dropped, as for the Milky Way's sky. Energy conservation over 8 core dynamical times: median 10⁻⁷ (`scripts/sst_orbits.py`). Drawn into the same brightness bands as the sky's stars, dimmed and reddened by the Milky Way's dust (towards each object's centre when it spans < 10°, else per star).
- **Glow:** all of their light, as for the Milky Way (the point stars are a sprinkling on top). Units: the Milky Way model's glow is its stellar + gas mass; light = mass / 2.35 (the local disc: 43.8 M☉/pc² shining 18.6 L☉/pc² in V, Flynn et al. 2006). The LMC and SMC are added to the sky maps in the worker (`skyMap(..., sats)`: their density along each line of sight through their extent, steps max(0.3 scale, 0.2 r), dimmed by the Milky Way's dust table; positions extrapolated to each map's time); from the Sun the LMC's centre reaches the brightness of the Milky Way's band towards the anticentre (2.0 vs 1.86 in light × gain), as its measured surface brightness (~21.3 mag/arcsec²) implies. The others are added per frame (`sstGlow`): as one point when smaller than half a glow pixel, otherwise exactly per glow pixel: the Plummer line-of-sight integral from the ship outwards is closed-form (a⁵ [G(∞) − G(−s₀)], G(u) = u(2u² + 3A²)/(3A⁴(A² + u²)^{3/2}), A² = a² + p²). (400 fixed sample points were tried first: blotchy close up.) Sky maps are recomputed when the satellites change.
- **Cost** (`scripts/sst_perf.py`, headless): ω Cen from 50 pc, 7,800 stars: 1.0 ms tick, 1.2 ms draw, 1.1 ms glow, 42 fps (60 without; the rest is drawing ~6,000 extra dots); inside the LMC, 8,000 stars: 60 fps; the worker's sky map 0.13 s instead of 0.04 s there. Screenshots: `scripts/sst_test.py`.
- **Not (yet) shown:** the stars on the map (the map stays centred on the galaxy, so a cluster is never more than a dot there); tidal tails; the LMC's bar; the SMC's irregular shape; Sagittarius's stream.
- **Fixed on the way:** the embedded SAT_DATA hadn't been refreshed with the new LMC disc data; the sky maps weren't recomputed when the satellites appeared, so the first map at the Sun lacked the LMC.

## The LMC–SMC pair

- **Before:** the MW–LMC pair was (and is) a reduced two-body problem: the LMC feels the Milky Way's full potential and the reflex term −a_MW, a_MW being the LMC's (extended, Hernquist) pull at the Milky Way's centre, as in Gómez et al. (2015) and Erkal et al. (2019). The Milky Way is rigid (no wake or deformation), and the friction's momentum is not given back to it; for momentum balance the reflex would correspond to a rigid Milky Way of 7.9 × 10¹¹ M☉ (between its mass inside the LMC's distance, ~4.5 × 10¹¹, and M200 = 1.0 × 10¹²). The SMC felt the Milky Way, the LMC's gravity, the reflex term and the Milky Way's friction, but not the LMC halo's friction, and the LMC felt nothing from the SMC. Result: the SMC (starting bound: 96 km/s relative to the LMC at 23 kpc, escape speed 174 km/s) passed the LMC at 8.6 and 11 kpc, then was flung out to ~200 kpc when the LMC sank into the Milky Way.
- **Now** (`satPairAcc`, `satPairKDK`, `satDFHost`): the SMC is integrated together with the LMC on the LMC's track (`cfg.trk.s`, the LMC's 0.13 Myr step; looked up with `satSMC`; `satAt`, `satNear`, `satCandidates`, `satObjTo` special-case it). One kick-drift-kick for both: the SMC feels the Milky Way, the LMC's gravity, the reflex term, the Milky Way's friction and Chandrasekhar friction in the LMC's halo (its Hernquist density, σ = v_c/√2 of the LMC, ln Λ = ln(r/ε_SMC), ε from the same Jethwa et al. calibration: 1.5 kpc); the LMC feels the Milky Way, the reflex term, its friction, and the exact reaction to the LMC's pull and drag on the SMC (× m_b,SMC/M_LMC), so the pair's momentum is conserved. (First version: the LMC felt the SMC's own field, a near-point mass, while the SMC felt the LMC's extended field: at 8 kpc the LMC got ~9× the reaction Newton's third law allows, and that alone delayed the LMC's merger from 2.36 to 3.25 Gyr; `scripts/lmc_var.py`. A ±3 km/s change of the LMC's velocity, the size of the pair's barycentre offset, moves the merger by < 0.1 Gyr: `scripts/lmc_sens.py`.) Not included: the SMC's pull on the Milky Way's centre (3% of the LMC's), the SMC's tidal stripping (its bound mass is kept, so it sinks somewhat too fast once close).
- **Result** (`scripts/lmc_smc.py`): the SMC passes the LMC at 8 kpc (0.45 Gyr) and 2 kpc (0.9 Gyr) and has merged with it (within ~1–2 kpc) by 1.1 Gyr; it then stays with the LMC as it sinks. The LMC is within 10 kpc of the Milky Way's centre at 2.37 Gyr (was 2.36), 1 kpc at 2.9 Gyr. Accuracy (`scripts/sat2_test.py`): SMC within 0.17 kpc of 4× finer steps after 3 Gyr (it ends inside the LMC), median of all objects 0.039 kpc.
- **Warp cap and ship step near dwarfs** (`satStepLimit`): the local dynamical time was the Plummer one, sqrt((r² + a²)^{3/2}/m_b), exact for clusters but ~3× too long inside a dwarf's Hernquist scale radius (1.5 kpc from the SMC: 744 Myr per orbit estimated, 225 Myr real), so orbits there could take 0.15 s at 1 Gyr/s. Now sqrt(r³/M(<r)) with the Hernquist mass: sqrt(r (r + a)²/m) inside the tidal radius (r ≥ a/20), r³/m_b outside. A ship 1.5 kpc from the SMC is now capped at 100 Myr/s and stays in orbit (1.46–1.63 kpc); Draco at 300 pc 291–318 pc; Fornax at 1 kpc 0.81–1.25 kpc.


## Reference frames: bar, Sgr A*, and every cluster and dwarf galaxy

- **Frames:** "bar" (was "rotating": the simulation's own frame), "Sgr A*" (was "inertial": not rotating, centred on the galaxy's centre) and one per globular cluster or dwarf galaxy: not rotating, centred on it, axes as the Sgr A* frame's (`frameBody`, `FR`, `frameUpdate`). In an object's frame the map is centred on it, the projected orbit, the side view and the small map are relative to it, the orbital data (R, φ, z, velocities, the next pericentre and apocentre) are about it, and the SAS prograde/retrograde (relative velocity; its turning rate from the object's pull plus the galaxy's tide between it and the ship) and centre/anti-centre (towards the object) markers use it. The potential's contours (meaningful only in the bar's frame) are hidden there.
- **The projected orbit relative to an object:** the background thread records the object's inertial position at every point's time while building the orbit (`buildPath(..., each)`; the lazy engine keeps only the object's last few grid points, so it is moved on point by point; the LMC and SMC come from their track), and the map draws point − object(t_point) turned into the map's axes (`pathRel`). Until the orbit for the new frame arrives (~0.1–0.4 s) none is shown. Check (`scripts/frames_test.py`): 60 pc from ω Cen at 1 Myr/s, the ship's position relative to ω Cen 50 Myr later matches the projected point to 0.11 pc (the last tick's 10 kyr overshoot × 11 km/s). (Bug on the way: `buildPath` moves its start state on, so the start time had to be read before it.) Seen from ω Cen, the projection shows the ship stripped from the cluster after a few hundred Myr, at ω Cen's pericentre ~1 kpc from the galaxy's centre.
- **Choosing:** tap an object on the map (or Sgr A*, for its frame) or in the pilot's view (or the centre marker); the Frame button (and F) returns from an object's frame to the galaxy's (bar or Sgr A*, as last used) or switches between bar and Sgr A*. Taps are told from drags (6 px, 0.5 s).
- **Spheres of influence** (`soiRadius`, `soiCheck`, every 6 ticks): Laplace's r = d (m/M)^{2/5}, m the object's bound mass, d its distance from its host's centre and M the host's mass inside d (the Milky Way: M = g d² from its pull there; the SMC's host is the LMC: its Hernquist mass), at most d/2. The innermost sphere containing the ship sets the frame (5% hysteresis on leaving); the frame changes only when that changes, so a frame picked by hand stays until the next crossing. Today: ω Cen 106 pc, LMC 24.7 kpc (d/2), SMC 9.3 kpc.
- **Map panning:** drag with one finger (or the mouse) to pan (`mapPan`, in map units, so zooming keeps the point at the centre); double-tap resets zoom and pan; changing frame re-centres. Implementation: `lcx, lcy` is where the frame's centre sits on the screen; `cx, cy` (what all the drawing uses) is the galaxy's centre, moved back by the pan and the frame body's position (`placeView`), so every existing drawing follows; the small map is centred on the frame's centre likewise. The side view is centred on the frame body too (its galaxy image rendered around that point).
- **Renamed:** the Frame button reads "Frame: bar", "Frame: Sgr A*" (Milky Way; "inertial" in the other galaxies) or the object's name.

## Targets (instead of tap-to-frame) and the face-on starlight map

- **Targets:** tapping an object (map or pilot's view) no longer changes the frame; it makes the object the target (`targetBody`; tap again to clear; cleared on reset or with the satellites off). The background thread records the positions of all the bodies the view needs (frame body and target: `pathBodies()`, sent as `bodies`, returned as `bods`/`arr`, kept in `path.bod`) at every projected-orbit point's time, and the map and side view draw the target's orbit over the same span, dashed orange, in the current frame (`tgtAt`: bar frame = turned back by the bar's angle at that time; Sgr A* = the satellites' inertial axes turned into the map's; an object's = minus that object then). Target marker: an orange ring (map), orange ring with side brackets (pilot's view; an edge arrow when off screen). Orbital data: "target NAME: distance, closest X in T" (`closestApproach`: the minimum over the projected orbit of |ship − target|, both from the recorded points). Check (`scripts/frames_test.py`): the target's predicted position 50 Myr ahead matches its real one to 2–3 pc, within what it moves during the final tick's overshoot.
- **Frame button:** bar → Sgr A* → (the object whose sphere of influence the ship is in, if any) → bar. Object frames are otherwise entered and left automatically at sphere-of-influence crossings.
- **Face-on starlight and dust on the map** (`faceOnImage` in the physics script, run on the background thread; replaces the 14,000 moving stars on the map, which are now used only for the pilot's glow without a background thread): each pixel integrates the stars' density vertically (27 heights, dense near the plane, trapezoid), each height dimmed by the dust between it and the viewer, exactly for the exponential layers (H h e^{z/h} below the plane, H h (2 − e^{−z/h}) above), the disc and bar-lane components times the cloud pattern in the plane (`dustClouds` at z = 0), the central zone without. Colours: Milky Way thin disc (0.80, 0.88, 1) and thick disc + bulge + bar (1, 0.86, 0.66); dust extinction ×0.78 / 1 / 1.32 in R / G / B (reddened edges). Exposure per image: white at its 99th percentile (≥ 30 × the face-on surface brightness at 8.2 kpc, so an all-outer-disc view stays dark), black at its 3rd percentile, 1.5–3.3 decades below; brightness^1.6, alpha ≤ 240. Layer (`faceOn`, `maybeFaceOn`, `drawFaceOn`): computed in the bar's frame over a square 1.4× the view's half-diagonal, ~3 screen px per pixel (≤ 480 across), drawn with the world transform (so it turns with the bar in the Sgr A* frame without recomputing); requested again when the view leaves the square, the pixels grow beyond ~4 screen px (or 1.3× the best possible), or the square is > 3× too big. A third-resolution image is requested first, then the full one. Cost (headless): ~1.4 s for a full 480² image on the worker (~0.15 s for the quick one), no measurable main-thread cost (60 fps at 10 Myr/s). The elliptical shows a smooth warm glow; the Williams & Evans barred galaxy, whose stars trace its total (mostly halo) mass, a diffuse disc with dust. `scripts/faceon_test.py`. Display toggle renamed "Starlight and dust (map)".
- **Fixed:** the face-on reference used `KPC`, which only the main script defines (the worker died; it fell back to the main thread); the frame button's label wasn't refreshed on changing galaxy.

## Plain map, zoom out further, map follows the target

- **Look:** the map is drawn like the small map (dark blue, contours, orbits, markers): the face-on starlight layer is off by default ("Starlight and dust (map)" in Display settings still turns it on; while off, none of its images are computed). (A pyramid of face-on images on a second worker, and a 2× faster `faceOnImage` using the z-symmetry of the stars and the dust, were added for it: zooming out was instant with them. They remain for when the layer is on.)
- **Zoom:** out to `MAP_ZOOM_MIN` = 0.01 of the fitted view (~1,100 kpc across half the screen), so the furthest dwarfs fit; 60 fps there.
- **Following the target** (choosing a target centred the map on it and followed it) was tried and removed: choosing a target leaves the map where it is. The target's label is no longer drawn twice.
- **Target drawing:** its orbit on the map is a solid orange line (as in the small map; it was dashed). In the pilot's view its two brackets are drawn as separate arcs (the left one used to start with a stray line from the arc's middle, so the two looked different), 5 px outside its ring, and its label starts 13 px out, clear of them.

## The target in the orbital data panel; target markers on the map

- **Panel:** the target has its own rows in the grid, like the apsides: `tgt` name, `d` distance now, `close` closest approach along the projected orbit and `in` when (labels orange, values white). With no target they show dashes, so the panel keeps its shape and size. Layouts: two pairs per row (portrait, desktop): "tgt NAME | d X" and "close X | in T" below the apsides (8 rows); short landscape: a fourth column pair beside the apsides (tgt / d / close / in). The name never widens its column (`width: 0; min-width: 100%`): font 100% down to 70% for names longer than 10 characters, then cut with an ellipsis (full name in the tooltip); the target's values have a minimum width of 10 characters, so choosing one doesn't widen the panel (`scripts/panel_target_test.py`: 239 × 149 px portrait, 452 × 83 px short landscape, the same with no target, "Draco" and "Canes Venatici I"; no overlaps, `scripts/layout_test.py`).
- **Map:** the target is drawn in orange in place of its usual marker (a dwarf's ring turns orange, rather than an orange ring inside the blue one; a cluster's dot turns orange with an orange ring round it), and its label is always shown, in orange (labels already shown turn orange too).

## SAS target hold; frame changes keep the map and the projected orbit

- **SAS "point at target"** (`sasMode` 'target', orange button in the free slot of the SAS grid's first row, key G; disabled without a target, and switched off when the target is cleared): the nose to the target, with the line of sight's turning rate r × v_rel / r² (relative inertial velocity) fed forward, as for the centre. `scripts/frame_keep_test.py`: 0° off after 5 s, 400 pc from ω Cen.
- **The map stays put on a frame change** (`keepView`): the point at the screen's centre, in the bar's frame, is kept there (bar ↔ Sgr A* turns the axes; an object's frame moves the origin), instead of re-centring on the galaxy; only a double-tap re-centres. Test: the centre moves 0.002 kpc across a toggle at 1 Myr/s (the bar turning meanwhile) and not at all on entering ω Cen's sphere of influence.
- **No recomputing between bar and Sgr A*:** the projected orbit is the same trajectory in either; only its drawing differs. `integrate` now accumulates the bar's angle `th` in every frame (it used to only in the non-rotating one), and in the Sgr A* frame each point is drawn at `path.th + pathThOff()`, the offset making the angle at the ship's present time equal to theta, so an orbit computed in either frame fits the other. The frame toggle no longer clears or re-requests it, so the apsides and the closest approach no longer blank and flicker (test: no request, values continuous, the drawn orbit still starts within 0.6 px of the ship). The closest approach is computed in the satellites' inertial frame (frame-independent). Switching into an object's frame recomputes only if the orbit didn't record that object's positions; the recorded bodies now include the sphere-of-influence body, so the Frame button's step into it doesn't either.

## Pilot's view: no zooming out; dwarf labels beside their rings

- **Zoom:** the pilot's view can no longer zoom out past the default field of view (pinch and wheel: 1–6×; it went down to 0.6×, too fish-eyed).
- **Labels:** an object's label in the pilot's view was placed at most 40 px from its centre, so the names of nearby dwarfs with larger rings sat inside the ring (a target's extra 9 px moved some of them out). Now it starts just outside the ring at any size (13 px out for the target, clear of its brackets); when a ring spans more than a third of the screen, beside the object's centre. `scripts/pilot_label_test.py` (Sculptor from 2 kpc, ring 50 px).
- **The real cause of labels on their markers:** with a target off screen, its edge arrow (`edgeArrow`) set the text alignment to centred and left it so, and every object labelled after it was drawn centred on its marker. `edgeArrow` now restores the alignment, and each object's label sets its own. `scripts/pilot_label_test.py` also checks Sculptor's label with the LMC targeted off screen.

## More starting points: round any cluster or dwarf galaxy; an exact rotating-frame integrator

- **Menu (Milky Way):** the Sun first, then Sgr A*, then three rows that open lists in the menu: *Lagrange points* (L1, L2, L4, L5), *Globular clusters* (180) and *Dwarf galaxies* (55). The lists have a Back button, a search box and Nearest / A–Z ordering (distance from the Sun, mass shown); Escape closes a list. The row shows the current choice. Tapping a cluster or dwarf on the map behind the menu also chooses it. Number keys still pick the old starts (6 Sun, 3 Sgr A*, 1/2/4/5 Lagrange points). Start keys are `sat:<index>`.
- **The orbit** (`satStartState`): circular, at the circular speed of the object's own mass inside the radius, parallel to the Galactic plane, going round the opposite way to the object's own orbit (sign of its L_z; less disturbed by tides), starting between the object and the Galactic centre (in projection), with the nose pointing at the object (roof north). Radius: 2.5 scale radii (Plummer a; dwarfs the half-light radius), at most 35% of the sphere of influence and half a dwarf's tidal radius, and then small enough that the tides (Milky Way, host dwarf, and any neighbouring objects within 4 radii: 2 m r/D^3) are at most 2% of the object's pull; where that would need an orbit under 1/20 of the first choice, 5% or 10% is allowed, or the least disturbed radius down to that (Sagittarius, whose centre in this model is dominated by M54 136 pc away: 305 pc, 17%). The hint gives the radius, sphere of influence, speed, period, and warns when the tides exceed 3%.
- **Launch:** the frame switches to the object, the map is centred on it and zoomed to show the orbit (relative to the flight view's fit, as the view eases from the menu's).
- **Hosts:** an object today inside the sphere of influence of a dwarf at least 10× its mass has its sphere measured against that dwarf (`C.host`, `soiOf`): M54 in Sagittarius (68 pc, was 157), five ultra-faints and a cluster in the LMC, and (as before) the SMC.
- **Integrator fix (all flights):** `integrate` did kick-drift-kick in the rotating frame with the velocity-dependent Coriolis force split across the half kicks — a first-order error that grows with the rotating-frame speed (Ω r: ~3,000 km/s at 75 kpc). Far out it was an error of a few % of gravity: a ship comoving with Draco drifted 24 pc from it in 50 Myr. Now each step is kick-drift-kick in the inertial frame written in rotating axes (u = v + Ω×r; kicks by gravity alone; the drift a straight line seen from axes turned by the mean Ω h), so the fictitious forces are exact (same drift test: 0.08 pc). Nothing else changes: the projected orbit uses the same step.
- **Tested** (`scripts/start_menu_test.py`): orbits over 3 periods, r_min/r_max relative to the start radius — ω Cen 0.993/1.002, 47 Tuc 1.000/1.005, Draco 0.987/1.014, Fornax 0.98/1.02, SMC 0.96/1.03, Antlia II 0.95/1.04, LMC 0.87/1.15 (the Milky Way's dynamical friction acts on the LMC but not on the ship: 6% of the LMC's pull at the orbit), Crater II 0.44/1.65 and Palomar 5 0.70/1.42 (both heading for pericentre; tides grow), Sagittarius 0.84/1.55. Every object's start radius is inside its sphere of influence (≤ 35%). Regression suite passes.

## Centre marker follows the frame; start orbits in the Galactic plane

- **Pilot's view centre marker:** in a cluster's or dwarf's frame the yellow centre (and anti-centre) marker is that object's centre, matching the SAS centre/anti-centre hold; the galactic centre is then drawn as a dimmer, smaller diamond labelled Sgr A* (no edge arrow).
- **Start orbits** round clusters and dwarfs are now parallel to the Galactic plane (z = const), starting on the Milky Way's side of the object, nose at the object (it was in the object's orbital plane, on the far side, nose prograde). Retrograde sense kept. Over 3 periods: ω Cen 0.997/1.001, 47 Tuc 0.994/1.000, Draco 0.988/1.010, Fornax 0.988/1.007, SMC 0.96/1.03, LMC 0.93/1.14, Sagittarius 0.85/1.06.

## The Milky Way of Hunter et al. (2024) — now the default

- **Model:** Hunter et al. (2024), the version with the bar and no spiral arms, as built by Agama's `py/example_mw_potential_hunter24.py` (bar of Sormani et al. 2022 fitted to Portail et al. 2017; thin and thick stellar discs with a central hole; atomic and molecular gas discs; nuclear stellar disc and cluster; Einasto halo), without its 1 pc Plummer black hole (the app keeps its Paczynski–Wiita Sgr A*, 4.3e6 Msun). v_c(8.2 kpc) = 229 km/s; bar 1.8e10 Msun; dark 0.31 GeV/cm^3 at the Sun, 5.8e11 Msun within 100 kpc; bar's tangential/radial force at the Sun 1.1%.
- **Build:** `scripts/build_hunter24.py` (needs Agama: here built from github with GSL; `PYTHONPATH=<Agama>:<Agama>/py python3 scripts/build_hunter24.py data/hunter24.json [check]`). Tables: Phi = T0(R,|z|) + sum_{m=2..8 even} Tm(R,|z|) cos(m phi), on grids uniform in asinh(R/R0)/h, asinh(|z|/Z0)/h (h = 0.1; T0: R0 = Z0 = 5 pc to 3,000 kpc, 141 x 141; Tm: R0 = 0.1, Z0 = 0.05 kpc to 60 kpc, 72 x 79, faded to zero over the last 5 nodes), each node holding f, f_u, f_v, f_uv from Agama's potential, forces and force derivatives (Fourier-projected over 32 azimuths). Beyond 3,000 kpc a point mass. Float32, base64, embedded in index.html as `HUNTER_DATA` (~0.9 MB) with the density parameters and a 16-bit table of the bar's ln rho (octant, asinh grid, 61 x 61 x 60, 0.6 MB).
- **Evaluation** (`scripts/hunter24_eval.js`, copied into the physics script): bicubic Hermite patches, so the potential is C1 and the force is exactly its gradient. Against Agama at 2,500 points from 10 pc to 2,000 kpc: force median 1e-5, 99% < 1.4e-3 (worst near the thin gas layers), potential < 1e-5. ~370 ns per force in the browser (simple model ~65 ns); the projected orbit costs ~1.35x (no satellites) to ~1.7x (with), the satellites' integration ~2x.
- **Densities** (stars, sky, face-on map; gas and halo too for dynamical friction): analytic copies of the model's (checked equal to Agama's to 1e-6), except the bar (~20 powers: 2.2 µs) from its table (0.3% median error, 2% at 99%, mass 0.998). The nuclear cluster's cusp is capped at 0.1 pc (an infinite density at the centre hung the Sgr A* start's sky map).
- **Settings:** "Milky Way model" in the start menu's settings: Hunter et al. 2024 (default) or Simple (the old analytic model, adjustable bar). In Hunter's the bar length (5 kpc, used only for the pattern-speed range and corotation ratio), mass and deceleration are hidden and fixed (aDot = 0); the pattern speed defaults to 37.5 km/s/kpc (corotation 5.9 kpc, L4/5 at 5.95 kpc, L1/2 at 6.28 kpc). With default settings each galaxy gets its own default pattern speed (Simple MW and barred: 35). `mwModel` goes to the workers with the other parameters and is part of every cache key (sky, glow normalisation, face-on, satellites).
- **Consequences:** the Sun's orbit 7.95–9.69 kpc, |z| ≤ 113 pc over 1 Gyr. LMC (with friction): first apocentre 154 kpc at 1.2 Gyr, merges after ~3.5 Gyr (was 2.4 Gyr with the NFW halo); SMC stays bound to the LMC. Start orbits round clusters and dwarfs as circular as before (ω Cen 0.997/1.000, Draco 0.99/1.01, Fornax 0.99/1.005, LMC 0.94/1.13). Regression suite passes (frames, start menu, Sgr A*, settings, keys, lock, warp caps, sky, layout, panel, labels).

## Satellite orbits computed once (store engine); sky jobs on the second thread

- **Before:** every projected-orbit rebuild (after each burn, frame change, and whenever a tenth of the orbit had been flown) cloned the background thread's eager engine and re-integrated the clusters' and dwarfs' future orbits over the whole projection (~525,000 kick-drift-kick steps for 600 Myr, ~65% of the rebuild's ~510 ms); the background thread also advanced its own eager copy of every object.
- **Now** (`satStoreMake`, `satStoreTrim`; `E.st` branches in `satObjTo`, `satAt`, `satNear`, `satCandidates`): the background thread keeps a *store* engine: lazy like before, but it keeps every grid point it has computed (positions Float64, as the reach tests use them; velocities Float32, used only for interpolation; the full state and force at the newest point to step on from), dropping points before each request's start. Each object's orbit is integrated once, ahead of the clock, however often the projected orbit is rebuilt. Grid points are identical to the main thread's (same steps from the same start): `sat_det5` now reports identical object positions on both threads. A request starting earlier than the store (a reset, a resumed flight) or a new configuration starts a new store.
- **Sky maps and star samples** go to the second background thread (the face-on map's), so projected orbits no longer queue behind them.
- **Measured** (Sun start, 600 Myr projection): a rebuild's computation 514 → 67 ms when the store is warm (the first, cold, 760 ms); round trip from request to new orbit shown at 10 Myr/s ~1,000 → ~220 ms. Memory: ~28 MB for a 600 Myr projection (~115 MB at the maximum 2,500 Myr). The main thread still advances all objects itself (0.6 ms per Myr; only noticeable at the top warps).

## Manoeuvre planner

- **Panel** (`#nodePanel`, button "Manoeuvre" beside Frame, key K): burn time (number + unit h/days/yr/kyr/Myr; quick buttons: next pericentre, apocentre, closest approach to the target, taken from the orbit *without* the burn: `preburnScan`), three Δv components (km/s; − / + buttons with a step of 0.1/1/10/100) in orbital (prograde, normal ∝ r × v, radial out = prograde × normal), cylindrical (R, φ, z) or spherical (r, θ from the north pole, φ) axes; summary (Δv, burn time at 1 g, fuel after, countdown, warnings: not enough fuel, beyond the projected orbit, long burn near Sgr A*); automatic / manual; Point (SAS 'node', key H); Clear. Placed above the orbital data, else beside it, else left of the throttle, below the time panel and top buttons; a compact layout when space is short.
- **Frame:** the directions are computed at the burn, relative to the frame body when the node was set (`node.body`: -1 the galaxy's centre, or the cluster/dwarf), using inertial velocities (non-rotating) — `nodeBases`, `nodeVector` (physics script, shared with the worker).
- **Exact burn:** `canonStep(s, nd)` ends the canonical step that contains the node exactly at its time and applies the impulse (`nodeBurn`), for the projected orbit (worker; `buildPath(…, nd)`) and for the ship (tick loop) alike, so the ship follows the prediction to round-off (node_test: 0.0008 pc after 104 Myr, linear-interpolation error between points; 1e-6 pc in ω Cen's frame). `buildPath` also follows the orbit without the burn from the node (`old`, with its bodies recorded) for the dashed line; it returns the burn vector and all three bases at the node (switching axes converts the components).
- **Readout:** with a node in the projected orbit, peri/apo are those after it (blue labels).
- **Automatic:** fuel limits the burn (scaled); approaching it each tick covers at most 1/30 of the time left (floor 1 day/s). **Manual:** the clock slows the same way (floor: a quarter of the burn's duration per real second); from half the burn's duration before the node (or when firing within twice that) the remaining change is a fixed inertial vector; thrust (per tick capped at 1% of the burn) uses it up; done at < 0.5% left or on overshoot, and the engine is cut. node_test: 19.8 km/s applied for 20 planned (the rest: gravity during the measurement), 0.00 km/s left, nose on the marker to 0.04°.
- Tests: `scripts/node_test.py` (panel, path with node + old orbit, basis round trip 50,0,0 → cyl → sph → 50,0,0, automatic follow, manual burn, ω Cen frame). Regression suite passes.

## Planner: Execute and Warp buttons, draggable panel, closest-approach markers

- **No more instant automatic burn** (the "automatic" tickbox and the impulsive ship-side burn in the tick loop are gone; the projected orbit still shows the burn as an instant change at the node). **Execute** (`nodeExecute`): warp to the burn's start (node − half the burn at full throttle), SAS 'node' points along it, at the start the remaining change is fixed in space (armed), the warp goes to 1 day/s (WARP_BURN; each tick's thrust ≤ 1% of the burn), full throttle once the nose is within 1° (eased on the last tick so as not to overshoot), done at < 0.2% left or on overshoot: engine cut, back to 1 s/s; Abort stops it; out of fuel stops it with a message. **Warp** (`nodeWarpTo`): warp up as far as the orbit cap allows, each tick covering at most 1/6 of the time left and never passing the start (~3 s from 1 Gyr away), then 1 s/s; arrival within max(1 ms, 8e-16 × flightTime) (the clock's own precision: ~0.1 s at 20 Myr — a tighter tolerance never arrived). The warp buttons cancel it. Editing the node stops both.
- **Measured** (node_test): Execute of 50 km/s prograde at 20 Myr from the Sun: fuel used 50.000 km/s, 0.00 km/s left; 30 Myr later 0.43 pc from the predicted (instant-burn) orbit, out of 4.9 kpc travelled. Warp to: arrives at 1 s/s, armed. By hand: 399.5 of 400 km/s, 0.02° off.
- **Panel placement** (`nodePlace`): the spot covering least, weighted: the pilot's-view minimap 30 (so never), time panel and top buttons 5, Frame/Manoeuvre buttons 5, flight controls and throttle 4, side view 4, the middle of the pilot's view (nose) 2, the orbital data 1; candidates down the screen at the left, left of the throttle, the middle and beside the orbital data; compact rows if that covers less. Desktop: bottom right, left of the throttle; phone portrait: below the minimap, over the orbital data; landscape: right of centre under the time panel. Re-placed on opening, resizing and switching views. **Dragging** by the title bar; the position is kept (localStorage `gfs.nodePos`, clamped to the screen); double-tap the title to return to automatic placement.
- **Closest approach on the map** (`drawCloseApproach`; `closestApproach` now refines around the strided minimum and returns the point index): the ship's position on its projected orbit (cyan ring) and the target's then (orange ring), a dotted line between them, and "closest d / in t" beside them (full-size map).

## Execute you can watch; target frame; planner panel tweaks

- **Execute** is staged (`node.exec`: 'warp', 'align', 'up', 'burn', 'down'): the warp steps one level at a time (each held ≥ 0.5 s, `NODE_DWELL` = 30 ticks) up while there is time to come back down (`nodeBrake(L)`: the game time to come down from level L to 1 s/s holding each level a dwell; up when left > 1.2 brake(L+1), down when left < 1.05 brake(L-1)), and a tick never passes the point to come down a level (or the burn's start) (`nodeDtCap`); at 1 s/s the SAS turns the ship (on when within 0.5° and not turning), the throttle opens over 1.5 s, the warp steps up and down through the burn against the burn time left (up to the engine's 1 day/s), and back at 1 s/s the throttle closes as e^(-t/0.6 s) (throttle = burn time left / 0.6 s), done below 1%. Sun, 50 km/s prograde at 20 Myr: ~12 s warping there (1 s/s → 10 Myr/s → 1 s/s), 1.2 s turning, 1.5 s opening, the burn (up to 1 h/s), ~3 s closing; fuel 50.000 km/s, 0.00 km/s left; 30 Myr on, 0.42 pc from the predicted orbit (4.9 kpc travelled). **Warp** uses the same ladder.
- **Target frame:** the Frame button cycles bar → Sgr A* → the sphere-of-influence object (if any) → the target (if any, and a different object) → bar, wherever the ship is (`toggleFrame`; `scripts/frame_cycle_test.py`).
- **Panel:** default burn time 1 yr; − / + buttons for the time (one unit of the chosen unit; the browser's spinners hidden on all fields); labels of the time and Δv rows a fixed 92 px (86 compact) so the buttons line up in every set of axes; panel 292 px wide.


## Eye adaptation (exposure) and no double-counting of drawn stars (v82)

- **Exposure.** Each sky map now also returns the whole sky's mean brightness (all stars' light, weighted by solid angle). The exposure is E = (REF / mean)^0.85 when the mean exceeds REF = 1.1e-6 (1.5x the mean seen from the Sun, 7.2e-7), otherwise 1; Milky Way model only. It is smoothed in log space with a 1 s (real-time) time constant, and snaps after a jump (`skyExpo`, `skyExpoTick`). It multiplies the glow gain and dims the stars drawn as points by dm = -2.5 log10 E (they are drawn if m + dm <= 6.5). Because it uses the whole sky's mean, it is the same in every view direction. Measured: Sun 1 (unchanged); 1 kpc from the centre dm = 2.6 mag; orbiting Sgr A* at 30 r_s dm = 8.3 mag (sky mean 12,000x the Sun's), so the shadow shows against a dark-grey, star-filled sky instead of white.
- **Drawn stars removed from the glow.** `skyMap` takes `und` (`skyUndrawn(mlimEff)`): bin b of the star pool is drawn out to d_b = min(4 kpc, distance where M_b - 0.5 reaches mlimEff = min(pool limit, 6.5 - dm)). Along each ray the glow takes only the light of the bins with d_b below the current distance, per population (thin, thick, bulge/bar, young), weighted by the populations' densities there (`skyPopComps`). At the Sun the glow is ~15-25% fainter as a result (the bright stars now carry that light as points); the look is otherwise unchanged and GLOW_GAIN_MW stays 23.
- Ray steps within ~0.8 kpc of the centre are now 12% of the distance from it (or 10% of the distance from the ship), so the nuclear disc and cluster are resolved; a map round Sgr A* takes ~1.6 s instead of ~0.85 s.


## Smoother, faster stars near the centre (v83)

- **Fading instead of popping.** Stars (and lensed images, cluster stars) within 0.5 mag of the magnitude limit are drawn with their opacity ramping down to 0 at the limit, in 5 steps (`starPush`, `STAR_FADE`, `NFADE`; the band buffers are per brightness band, fade level and colour). Stars entering their visibility sphere, images brightened or dimmed by Sgr A*'s lensing as you orbit, and changes of the exposure or of the pool's limit now fade in and out.
- **Lensing cost.** `lensStar` culls cheaply first: per frame `lensView` tabulates, on a grid in cos(beta), the widest angle from the view axis the primary image can reach (half-diagonal + the deflection) and the largest magnification of the secondary image (which lies within the Einstein ring); stars whose images cannot be in view or bright enough are skipped before any trigonometry. The image itself is a lookup in an inverse table th(beta) (`lensTab.inv`), dust is worked out only for an image that shows, and the glow's bending uses tabulated cos/sin of the deflection. The tables are rebuilt only when the distance to the hole changes by 1e-4. Pilot frame round Sgr A* (desktop): 26-30 ms -> ~11-13 ms (the Sun: ~7 ms).
- **Pool limit.** The bisection for the pool's magnitude limit may now go down to -14 (it stopped at -2, so near the centre the pool filled to its 30,000 maximum brightest bin first and the fainter bins were cut off). Round Sgr A* the limit is now about -4.3 with ~19,400 stars, a complete sample. After the first time it searches within 0.4 mag of the last limit.
- **Exposure from the start.** After a jump or new start a quick 32 x 16 sky map is computed on the main thread (~25-80 ms) to set the exposure at once, instead of waiting seconds for the worker's first map.
- Sky-map ray steps within ~0.8 kpc of the centre are 40% of the distance from it (or from the ship): the mean changes by <1% against 12%, and a map round Sgr A* takes ~1.4 s (v82: ~1.6 s, v81: ~0.85 s).


## Passing through the centre at speed (v84)

Measured by dropping in from 1.5 kpc on a free-fall line (impact parameter 20 pc) at 100 kyr/s and 1 Myr/s.
- **Fast groups go into the glow, and fade.** Bins of the star pool whose stars would cross their sphere in under 0.4 s of real time are left out (they would be streaks); before, their light was lost altogether and through the centre at 1 Myr/s the sky emptied to ~5 stars. Now `skyUndrawn` gives their light to the glow (threshold 0). The flag has hysteresis (back below 0.6 s); a group going fast fades out over 0.4 s (`SKY_GONE_MS`); one coming back is refilled throughout its sphere at once (at most 400 stars a tick, `SKY_FILL_TICK`, `sky2.pend`), each new star fading in over 0.6 s (`sky2.born`, `SKY_BORN_MS`), instead of only trickling in at the sphere's edge.
- **Glow maps keep up.** When the distance travelled while a full map is computed exceeds 15% of the distance from the centre (at least 50 pc), maps are made at half or a quarter of the resolution (`skyMapRes`; latency 1-2 s -> 0.2-0.5 s through the centre). Maps carry their own size (blending, dust lookups). Maps asked for before a jump are dropped.
- **No once-a-second hitch.** The pool's magnitude-limit bisection is a generator run one count per tick (`skyBisect`), instead of ~8 counts (up to ~50 ms) in one tick. `skyPlace` tests the density before drawing the star's properties and reuses the populations' densities (half the cost per added star).


## The centre's glow in the right place when moving (v85)

The bright spot of the nuclear star cluster in the glow was offset from Sgr A* when moving near the centre: the glow is blended from maps made (one at a time, ~1.5 s each at full resolution) where the ship was predicted to be, and between maps it shows the centre as seen from the last map's position. In a circular orbit at 100 pc the spot was offset by a median 2.6 degrees at 10 kyr/s and 30 degrees at 100 kyr/s. `skyMapRes` now picks the map resolution (full, half, quarter) that minimises the error: the angle the view turns through while a map is made (distance travelled over the distance from the centre, at most 3 kpc) against half a pixel. Measured: 1.5 degrees at 10 kyr/s, 2.6 at 100 kyr/s (quarter resolution); at 30 pc, 10 kyr/s: 9.7 -> 1.1 degrees; stationary 0.5 (one glow pixel).


## The glow after a new start (v86)

After flying at the Sun with time warped, a start in orbit round Sgr A* often showed no glow, which then crept in only with warp. Causes and fixes:
- **Time precision.** The sky maps were timed on `simTime`, the stars' clock, which is never reset: after ~100 Myr of warp it is ~30 units, whose last bit (~7e-15) is larger than a tick round Sgr A* (4e-15). Maps then got the same time stamp, and the guard that keeps them in order pushed the next one 1e-6 units (weeks of real time at 1 s/s) into the future, so the view took that long to blend over to it. The maps now run on `flightTime` (reset at each start, so precise), and the guard is relative (1e-13 of the time).
- **The first map after a jump** is asked for only after the star pool has been rebuilt there (it sets which stars the glow leaves out; before, the pool from the old place was used, halving the glow round Sgr A*), and at a quarter of the resolution (~0.1 s), so the glow is there within half a second; full maps follow.
- **A thread of their own.** The sky maps now have their own background thread (`skyMapW`), instead of queuing behind the face-on images and star samples (seconds after a launch).


## Cluster and dwarf markers (v87)

The clusters and dwarf galaxies are always simulated now (their gravity, stars, glow and start points); the display setting "Globular clusters and dwarf galaxies" is replaced by two: "Globular cluster markers" (`gcMarkCheckbox`) and "Dwarf galaxy markers" (`dwMarkCheckbox`), which hide their markers and labels in the pilot's view, on the map and on the minimap (`satMarked`). The target and the object whose frame you are in stay marked; hidden objects cannot be tapped.


## Development workflow (from v88)

Changes are tested by what they touch, and released in batches:
- **Purely visual** (layout, colours, labels, help text): a screenshot check only.
- **UI wired into the simulation** (settings, menus, frames, the planner): `scripts/smoke_test.py` plus the one or two detailed tests for that area.
- **Physics or rendering** (gravity, star pool, glow, lensing): the smoke test and the full regression suite (sky_test, cmd_test, real_test, sun_test, sgra_test, sst_test, node_test, start_menu_test, frame_cycle_test, settings_test).
- **Releases** (version bump, zips, test page, these notes) when asked for or at a natural stopping point, not after every change.

`scripts/smoke_test.py` (~25 s, needs the test server on localhost:8765; exit code 1 on failure): Sun start (position, real stars, glow), frame cycle with a target, manoeuvre planner, map view, 3 s at 1 Myr/s, Sgr A* start after the Sun (orbit, glow within 1.5 s, exposure, lensing), cluster start (frame, its stars), barred and elliptical launches, no page errors.

## Fixes found by the smoke test (v88)

- Switching to the barred or elliptical galaxy while a cluster's stars were shown threw an error for a frame (`sstDraw` used the Milky Way's satellite set after it was cleared); now guarded.
- The first glow after loading the page took ~5 s (and the first map, asked for under the start menu, was then dropped as being from before the launch). Every jump, and having no map yet, now asks at once for a quarter-resolution map, without waiting for one still being made for the old place (`skyGlow.pending`, `reqJumps`; such leftovers are dropped when they come, fresh or not). The glow now appears ~1-2 s after the first launch.


## Menu map, clock, short times, contours (v89)

- **Start menu map**: opening the menu or changing the choice zooms the map out to the whole galaxy (further for a distant dwarf: `viewTarget`), centred on the galaxy whatever the frame (`menuZoomOut`); it can still be zoomed in. Resume flight restores the flight's zoom and pan.
- **Times** (`fmtYears`, used by the clock and the orbit data): at most 9 characters (s, min, h, days, yr, kyr, Myr, Gyr), so the clock never overflows its box, and short orbits round Sgr A* read in hours, minutes and seconds.
- **Contours precomputed, one set for every zoom.** Levels: the effective potential along the bar's minor axis at radii spaced by 1.4, from just below L4/L5 (the potential's peak) down to 1.5 r_s; outside corotation, levels at radii spaced outwards the same way, each level drawn only on its own side. Traced on nested grids (128 cells across, each half the size of the last, from 4 Mpc down to Sgr A*'s horizon, 45 grids), each keeping its outer ring; computed when first needed (~15-30 ms) or while idle, and kept until the galaxy changes. Grids smaller than ~10 px are skipped and rings fade in as they grow, so there is no hole in the middle and no switch between the galaxy's and Sgr A*'s contours. While the potential keeps changing (evolving bar, slider drags) the next set is built a grid a frame and swapped in when complete. (`ctLevels`, `ctGrid`, `ctVisible`, `ctIdle`.)


## Sky maps no longer flood where the sky is empty (v90)

Round the most distant dwarfs (Eridanus II, 370 kpc) a sky map takes ~20 ms, and the scheduler (whose only lower limit on the spacing was the worker's throughput) asked for one every couple of ticks: ~27 maps a second, ~22 MB/s of new arrays, the worker busy all the time, probably what brought down the Claude app there. Maps are now at least 0.25 s of real time apart unless the view turns quickly (spacing at least ~0.2 degrees of the view's motion relative to the centre): ~4 a second there, unchanged near the centre at speed.


## The Milky Way's bar slows down; the old model removed (v91)

- **Old model removed.** The analytic Milky Way (Miyamoto-Nagai discs, NFW halo, needle bar) and its settings (model choice, bar length, bar mass) are gone; `mwModel` is the constant 'h24' (kept in cache keys). The barred galaxy (Williams & Evans) keeps its own length and deceleration settings.
- **Slowing bar** (`etaMW`, slider "Bar deceleration eta", 0-0.01, default 0.003): dOmega_p/dt = -eta Omega_p^2 (Chiba, Friske & Schoenrich 2021: eta ~ 0.003, ~ -4.5 km/s/kpc per Gyr), the bar's shape fixed. Omega_p(t) = Omega_0 / (1 + eta Omega_0 t), angle ln(1 + eta Omega_0 t) / eta, both exact over each step in `integrate` (the inertial kick-drift-kick already makes the Euler force exact). The pattern speed slider sets today's value; each flight starts with today's bar (`barToday` in `startState`). During flight corotation and the Lagrange points are updated every 20 ticks.
- **Satellites**: `barAng(C, t)` / `barOm(C, t)` replace `C.Om * t` everywhere (their forces, frame conversions, the path's bodies, closest approach); `SAT_CFG.eta`; their orbits are recomputed when eta changes (in the satSync key).
- **Checked**: projected orbit vs the ship after ~100-350 Myr at 100 Myr/s: 0.6 pc (eta 0), 0.4-3 pc (eta 0.003, 0.01); pattern speed after the flight equals the formula exactly; corotation 5.95 -> 6.05 kpc after 135 Myr at eta = 0.003; an inner cluster (NGC 6528) ends 0.5 kpc from its constant-speed position after 500 Myr, the LMC unchanged. (The old model's projected orbits with a slowing bar were already exact, ~1 pc; what changed with time there was the growing bar and the prediction reaching into a changing future.)


## Map jumping after ~4 Gyr (v92)

Reproduced (Sun start, map, bar frame, 100 Myr/s): from ~3.7 Gyr the frame kept switching to the SMC and back, and each switch (keepView) left the map panned. After the LMC (with the SMC) has sunk to the inner galaxy by dynamical friction, (1) the SMC's sphere of influence was measured against the LMC alone (its host), not capped by the Milky Way's, and grew to cover the centre (1.8 kpc at 2 kpc, 2.3 kpc at 0.8 kpc); (2) the LMC's sphere was half its distance (its whole 1.4e11 Msun against the Milky Way's mass within a few kpc), sweeping over the inner galaxy; and (3) the SMC was flung out to ~800 kpc at ~6 Gyr by a close pass with Sgr A* (an unsoftened point mass, too coarse a step). Fixes: every sphere is also capped by the Milky Way's (never reaching the centre); the LMC's and SMC's spheres use their mass within the sphere (`soiSolve`, `satMenc`; LMC today 20 kpc instead of 24.5, 0.4 kpc at 4 Gyr; other objects unchanged, so the start orbits are as before); Sgr A*'s pull on a cluster or dwarf is softened over its scale radius (`satMW(..., k)`). Over 3.7-10 Gyr at 100 Myr/s the map now stays put.


## Stars no longer reload with a slowing bar (v93)

The star pool's cache key (`skyTick`) included the pattern speed to 4 digits, so with the bar slowing (eta = 0.003: 0.01 km/s/kpc every ~2.3 Myr) the whole pool was thrown away and refilled every ~2 Myr (4 times in 7.5 Myr at 1 Myr/s). The key now holds only the settings (not the pattern speed, nor the bar length while it evolves); a new flight or a changed setting still refills it through shipJumps. Now: no refills.


## SAS pointing at Sgr A* without an offset (v94)

The SAS's estimate of how fast the line to the centre (or target) turns, r x v / r^2, had r^2 padded with 1e-12 against division by zero; in orbit round Sgr A* at 30 r_s, r^2 = 1.4e-13, so the rate was underestimated 8.3x and the wheels settled with the nose lagging by a constant 3.3 degrees (at 1 h/s). The padding is now 1e-40: offset 0 at 1 min/s and 1 h/s.


## SAS keeps the nose on target through warp changes (v95)

The ship's spin is kept per tick (so it handles the same at any warp), but a tracked direction's turn per tick scales with the time per tick: stepping the warp from 1 min/s to 1 h/s round Sgr A* left the nose up to 2.5 degrees behind the centre while the wheels caught up. When the warp (Dt) changes and the SAS is tracking a direction (not off, kill or locked), the tracking part of the spin (the direction's own turn per tick, ff, proportional to Dt) is rescaled, w += (1 - Dt_old / Dt_new) ff; the steering on top is left alone, and fixed directions (manoeuvre node, north/south) are unaffected. Offset now 0 throughout (was 0.3-2.5 degrees for ~25 ticks); node_test's burns unchanged.


## Pausing with the SAS on (v96)

v95's warp-change correction divided by the new Dt: pausing (Dt = 0) made the spin infinite and the attitude NaN, frozen for good. The correction is now the difference of the tracked direction's turn per tick at the old and new Dt (computed both ways with sasTarget), so pausing and resuming are handled; and a NaN or infinite spin or attitude is reset (safety net). Checked round Sgr A* (centre, 1 h/s) and at the Sun (prograde, 1 Myr/s): 0 degrees off before, during and after a pause (v95: 7-67 degrees, spin NaN). The smoke test now covers it (14 checks).


## Full contour rings close to Sgr A* (v97)

Zoomed in to tens of pixels per r_s, only arcs of the rings round Sgr A* were drawn (the diagonal parts missing). The contour data were complete (every grid had its rings in all eight octants); the canvas was drawing them with a world transform of scale ~1e10 on coordinates ~1e-8, and its single-precision transform dropped parts of the paths. `strokeContours` now maps every point to screen pixels itself, in double precision, and draws with the plain pixel transform.


## Contour rings evenly bright (v98)

Small rings fade in as they grow; the fade was set per grid (by the grid's size), and a ring crossing from one nested grid into the next (its parts along the axes in the outer grid, the diagonal parts in the inner one) came out in four brighter and four fainter arcs. The fade is now by each segment's own distance from the centre on the screen (in 6 steps of opacity, one path each), so a ring is evenly drawn whichever grids it was traced on.


## Relativity: aberration, Doppler shifts, time dilation; lensed markers (v99)

- `relUpdate` (each tick and frame): the ship's velocity relative to the galaxy's centre as a static observer there measures it (coordinate velocity / sqrt(1 - r_s/r)), beta, gamma; the gravitational blueshift of incoming light 1 / sqrt(1 - r_s/r); the clock rate dil = sqrt(1 - r_s/r) / gamma. On only above ~900 km/s or near Sgr A* (below, shifts < 0.2 deg, < 1%).
- `relAberr` (rest direction -> apparent, returns F = blueshift x gamma (1 + b.n)) and `relSource` (inverse, for the glow's pixels); stars and lensed images, cluster stars, the glow (x F^4, tinted bluer/redder) and the cluster glow use them; brightness x F^4 (-10 log10 F mag), colour temperature x F (`relColour`, Ballesteros 2012 blackbody B-V). Lensing first (static frame), then aberration. Sgr A*'s shadow is drawn as its aberrated outline (72 points).
- `relApparent`: Sgr A*'s main image (if the point is behind the hole) then aberration: the pilot's markers (`place(..., app)`: clusters, dwarfs, Lagrange points 2; centre, anti-centre, poles 1; prograde and the burn direction unchanged), and the SAS's 'centre', 'anti' and 'target' aims (where they appear).
- Proper time `properTime` (+= Dt x dil); warp rates are in the ship's time (Dt = warpDt / dil); the time panel shows the ship's time and, when they differ by >0.1%, the galaxy's beneath (`#galaxyTime`).
- Measured at 30 r_s (0.136 c): dil 0.974 (galaxy 4.92 h for 4.79 h of ship time); stars ahead 5,035 vs 1,574 behind, red fraction 8% vs 46%; glow brighter ahead; aligned source imaged at the Einstein radius (16.3 deg); smoke test's SAS check now measures against the apparent centre (0 deg). Draw cost round Sgr A* higher (more stars visible ahead).

## Clock box margins (v100)

- The galaxy time (shown when time dilation is significant) now has its own full-width row below the clock, instead of squeezing into the text column beside it, so it's back at the normal label size and stays well inside the box (≥23 px clear at "galaxy 9.990 Gyr").
- The ship's time has more room too: clock face 52 → 46 px, panel 136 → 142 px, leaving ≥13 px between the unit and the box edge at the widest value ("999.9 Myr"), while keeping 8 px clear of the buttons on a 360 px-wide phone.
- Landscape: the galaxy time is its own line beside the clock, under the ship's time.

## Stars on a fast dive through the inner Galaxy (v101)

Diving from the Sun straight through the centre at ~0.12 c, three things in the star pool showed:

- **Stars popping in ahead.** Since v99 the Doppler boost brightens stars ahead by up to 0.5 mag at 0.12 c (F⁴), so stars entering at the edge of their visibility sphere were already above the limit (~1,000 pops a second, all ahead). Each bin's stars are now kept inside the surface where they actually reach the limit, d·F(n)², further out ahead and nearer behind (`skyS`, `skySMax`). Stars are placed and removed against it, and the counts include its volume, the mean of F⁶ (`skyKvol`).
- **Repetitive bursts and shells.** The top-up for a rising star density was added all at once every 10 ticks, as a cap of stars at the edge. These caps travelled together, giving a burst every 10 ticks and sheets of stars streaming past. The top-up is now spread over the 10 ticks (`sky2.owe`).
- **Concentric spheres looking back.** Leaving the centre, the magnitude limit rises in steps. Each step pushed the visibility distance out, and the new stars were added only at the new edge, leaving a gap inside. The previous edge's stars then brightened as the limit went on rising, so you saw a sphere for each step. When a bin's distance grows, its stars for the new outer shell are now spread through the shell (`sky2.shellN` / `shellIn`, within the per-tick fill budget). The limit as drawn (`sky2.mlimDraw`) also rises by at most 0.6 mag a second, so the stars a raised limit brings into view fade in rather than appearing together. It still drops at once with the pool's.
- Excess stars dropped from the outer shell are now only ones too faint to see (within 0.1 mag of the drawn limit), so visible stars no longer vanish.

Measured on the dive at 10 kyr/s (stars appearing at over 40% brightness in one frame / visible stars removed, over 30 s): before 31,900 / 2,100, now 0 / 28. Distances of the stars behind the ship after the centre: before, a step in density at 0.56–0.68 of the bin's distance for each bin; now smooth.

## Stellar streams, phase 1 (v102)

Four stellar streams: the Sagittarius stream, Palomar 5's tails, GD-1 and Orphan–Chenab.

- **How they're made** (`scripts/streams/`). The streams are made by particle spray (Fardal, Huang & Weinberg 2015), run inside the game's page by `build.js`, so the forces are exactly the game's: the Hunter et al. (2024) Milky Way with its slowing bar, the LMC and SMC (integrated back in time with the game's own pair step), the reflex term, and friction on dwarf progenitors.
  - **Release:** stars leave the progenitor's two tidal points with Fardal's offset distributions, alternately leading and trailing, uniformly over the stripping time. They then feel the Milky Way, the LMC and reflex, and the progenitor.
  - **Progenitors still in the game:** Sagittarius (bound mass 4×10⁸ M☉, last 3 Gyr) and Palomar 5 (LVDB mass, 3 Gyr).
  - **Progenitor-less streams:** GD-1 (a 2×10⁴ M☉ Plummer cluster, 3 Gyr) and Orphan–Chenab (a 5×10⁶ M☉ Plummer dwarf, 4 Gyr) are given a progenitor placed on the observed track, at 50% and 60% of its length, with the track's 6D phase-space values there. It dissolves 100 and 300 Myr ago respectively.
  - **Scripts:** `tracks.py` converts the galstreams tracks (Mateu 2023: Sgr Antoja et al. 2020; Pal 5 and GD-1 Ibata et al. 2021; Orphan–Chenab Koposov et al. 2023) to the game's heliocentric Galactic coordinates. `build_streams.py` runs the spray and writes `streams.json`, whose `b64` fields go into `STREAM_DATA`. `plot.py` draws `streams_vs_observed.png`.
- **Agreement today** (median angle from each observed track point to the nearest particle / median distance error):

  | Stream | Angle | Distance |
  |---|---|---|
  | Sgr | 0.56° | 13% |
  | Pal 5 | 0.22° | 3% |
  | GD-1 | 0.49° | 3% |
  | Orphan–Chenab | 0.47° | 9% |

  The model streams run longer than the observed parts, as real streams do below the surveys' limits.
  - Sgr's distant arms differ most: its observed distances need a halo shape and Sgr mass history fitted to them (Vasiliev, Belokurov & Erkal 2021), whereas the model keeps the game's halo and a fixed mass.
- **In flight** (`stAdvance` etc. in the physics script, run on the streams' own worker `stW`).
  - **Integration:** about 8,500 particles (up to 11,000) move on from today in the same forces: kick-drift-kick on a 1 Myr grid, the progenitor's position from the satellites' engine.
  - **Continued shedding:** Sagittarius and Palomar 5 keep shedding stars at their build rate. Each stream holds up to 1.5× its particles today, the newest replacing the oldest.
  - **Display:** the main thread shows the latest positions, carried on in a straight line between replies.
  - **Keeping up:** when more than 20 or 60 steps behind (fast warp), the worker takes steps of 2 or 4 Myr. In tests it keeps within a few Myr at 10 Myr/s, and within ~60 Myr at 100 Myr/s.
  - **Resets:** streams reset with the satellites (a new flight or changed settings) and exist only in the Milky Way.
- **Display.**
  - **Map:** faint coloured dots with each stream's name, drawn in about 3 ms with everything on screen.
  - **Pilot's view:** faint dots where the particles appear (through the aberration), with the name and distance, drawn in about 0.5 ms.
  - **Settings:** a "Stellar stream markers" option hides them. The streams themselves are far too faint to see by eye, so phase 2 adds their light to the glow and resolved stars inside them.
- **Tests:** `scripts/stream_test.py` (15 checks).
  - Each stream today is within 1° (median) of its observed track.
  - The worker keeps up at 10 Myr/s and catches up after a pause.
  - After ~500 Myr, Sgr and Pal 5 are still inside their streams (nearest particle within 0.5 kpc) and still shedding, within the cap.
  - The markers option works, a new flight resets the streams, they're off in the other galaxies, and there are no page errors.

## Stellar streams, phases 2 and 3 (v103)

**Phase 3: five more streams.** NGC 5466's tails (its progenitor is in the game), plus Jhelum, ATLAS–Aliqa Uma, Phoenix and Indus, each given a progenitor placed on its observed track.

- Track sources: Ibata et al. 2021 for NGC 5466, Shipp et al. 2019 for Jhelum, Phoenix and Indus, and Li et al. 2021 for ATLAS and Aliqa Uma, joined end to end.
- Agreement with the observed tracks (median angle from each track point to the nearest particle / distance error):

  | Stream | Angle | Distance |
  |---|---|---|
  | NGC 5466 | 0.44° | 6% |
  | Jhelum | 0.44° | 4% |
  | ATLAS–Aliqa Uma | 0.11° | 1% |
  | Phoenix | 0.12° | 3% |
  | Indus | 0.30° | 7% |

- About 12,500 particles today; at most about 15,500 once the three surviving progenitors have shed up to 1.5 times their particles.
- `scripts/streams/streams_vs_observed.png` shows all nine streams against their tracks.

**Phase 2: light and stars.** `STREAM_DATA` now carries each stream's V-band luminosity `L`, its light's smoothing `w` and its stars' population `pop`.

- **Luminosities:** Sagittarius is 70% of 1.1×10⁸ L☉ (Niederste-Ostholt et al. 2010). Orphan–Chenab uses its progenitor's 3.8×10⁵ L☉ (Koposov et al. 2019). NGC 5466 is 2×10⁴ L☉. The others are from Patrick et al. 2022 (observed parts).
- **Smoothing `w`:** the observed width, or 1.5 times the particles' median spacing if that is larger (Sagittarius 1.5 kpc).
- **Light in the glow** (`skyMapStreams`, in the sky maps' worker):
  - Each particle is a Plummer sphere whose line-of-sight integral from the ship is closed-form, summed over the pixels within 4 scale radii.
  - When well away, a particle is rescaled to its whole light so that no light is lost between pixel centres. If it is smaller than a pixel, all its light goes into one pixel.
  - It is dimmed by the dust towards its centre.
  - Sagittarius uses every 8th particle, with 8 times the light (its light is smoothed over 1.5 kpc and its particles are about 0.3 kpc apart).
  - Cost: about 15–25 ms per 128×64 map.
- **Resolved stars** (`ssp`: `sspUpdate` a few times a second in the pilot's view, `sspDraw`):
  - Each particle carries L/n of its stream's light as stars of its population, using the nearest-[Fe/H] cluster or dwarf population from `POP_DATA`, in a Plummer sphere of radius `w`, moving with the particle.
  - As with the other stars, only those within each magnitude bin's visibility sphere are kept, capped at 2,500.
  - New stars are drawn as a Poisson number of the expected count in the part of each sphere newly reached since the last update, relative to each particle. So they enter at the edge (at the limit), a stream with less than one visible star per sphere still shows its occasional star, and nothing flickers.
- **Realism:** the streams stay almost invisible to the eye, as in reality. The Sagittarius stream is about 29–30 mag/arcsec² even from inside, and only a handful of its stars are brighter than 6.5 there. GD-1 has essentially none. The markers stay the way to find them.

**Tests.** `stream_test` now has 24 checks:
- All nine streams lie on their tracks.
- The stream light shows in the sky maps from inside the Sagittarius stream, within the map-time budget.
- Stream stars appear inside the Sagittarius stream and none appear far from the streams.

## Long exposure, and the minimap's contours (v104)

**Long exposure** (a setting, pilot's view; off by default). It shows the sky as an astrophotograph would rather than as the eye sees it, with a "LONG EXPOSURE" label under the clock while it's on.
- **Stars:** 8 times brighter (`LONG_GAIN`; `skyExpo.E`).
- **Glow:** gets its own stretch (`glowStretch`), based on what is in view:
  - logarithmic from a black point at 0.6× the view's 30th-percentile brightness to a white point at its 99.8th (at least 30× the black);
  - both points eased over about 0.5 s so turning doesn't flicker.
- **What it shows:** faint structure that stands above its background.
  - From out in the halo: the streams (the Sagittarius and Orphan–Chenab streams as broad bands of light), the dwarfs, and the Milky Way's full extent.
  - From the Sun: the disc's dust lanes.
  - A stream seen against the far brighter disc still doesn't show, as in real images (real streams are found by counting stars).
- **Smoothing for the streams' light and stars:** each particle now has its own, half the distance to its 8th-nearest neighbour, at least the stream's `w` and at most 5 kpc (a 9th Int16 per particle in `STREAM_DATA`). So a stream seen from close by is a band, not a string of blobs.
  - New particles use `w`.
  - The Sagittarius particles used for the glow (every 8th) are widened by ∛8.

**Minimap contours fixed.** `ctVisible` worked out the view from the screen's centre, which put the minimap's view far from the inset, so no contours were drawn there (most likely since the precomputed contours of v89). It now takes the view's centre, the inset's own for the minimap. The smoke test checks it (15 checks).

**Tests:** `stream_test` has 26 checks, including long exposure on and off. The Sagittarius proximity check now allows 1 kpc, since it sheds stars at about 2 tidal radii (about 2.5 kpc).

## Exposure inside clusters and dwarfs (v105)

The eye adaptation (the exposure, `skyExpoTick`) only saw the sky maps' whole-sky mean: the Milky Way, the LMC and SMC, and the streams. The clusters and small dwarfs are added to the glow later, straight onto the screen (`sstGlow`), so their light never reached the exposure. Inside a dense cluster the sky burnt out to white. In Omega Centauri, with the exposure stuck at ×0.97:

| Distance from its centre | Glow at full white (before) |
|---|---|
| 50 pc | 3% |
| 10 pc | 80% |
| 3 pc | 100% |

**The fix.** `sstSkyMean` adds the clusters' and small dwarfs' share to the mean, in the maps' units: m4 ⟨1/s²⟩ / (4π) × g/M.
- ⟨1/s²⟩ is 1/D² for an object more than 30 scale radii away.
- Nearer, it is taken over the object's Plummer profile in 256 shells of equal light, a shell of radius r at distance D averaging ln((r+D)/|r−D|) / (2rD).
- The base mean is kept separately (`skyExpo.base`), so a fallback reuses it rather than the total.

**Results.**
- Omega Centauri: the exposure now goes ×0.50 at 50 pc, ×0.058 at 10 pc and ×0.023 at 3 pc, with no glow at full white. The core shows as a grey, star-filled sky that brightens towards the centre.
- 47 Tuc at 5 pc: ×0.048.
- At the Sun the extra is 0.1% of the mean (no change), and inside the Sagittarius dwarf (1 kpc) and Fornax (300 pc) the exposure stays at 1.
- Cost: about 0.05 ms per frame.

**Tests.** The smoke test (16 checks) now flies into Omega Centauri's core and checks the exposure drops below 0.1 with under 20% of the glow at full white.

## Lagrange points and streams as targets and frames; settings tidied (v106)

**New targets and frames (Milky Way).**
- **What you can target:** the Lagrange points L1, L2, L4 and L5, and stream particles. L3 is the centre (Sgr A*), so it isn't included.
- **How:** tap a Lagrange point's marker or a stream on the map or in the pilot's view.
  - A stream tap targets the particle nearest the tap, and that particle stays the target.
  - Tapping the same stream again clears it, as tapping a cluster does.
  - The frame button then steps to the target's frame, as for clusters and dwarfs.
- **Frames:**
  - A particle's frame is like a satellite's: not rotating, centred on the particle and moving with it.
  - A Lagrange point's frame turns with the bar, centred on the point, so tadpole and horseshoe orbits round L4 and L5 show as they are. In code: `FR.rot`, `rotatingFrame` on; `pathRel` and `relOf` give positions in the bar's axes at each time; `frameVelocity` is the bar-frame velocity relative to the point; the SAS centre uses the inertial relative velocity (`frameVelInertial`).
- **Marking:**
  - A targeted Lagrange point gets an orange ring (shown even with the Lagrange points hidden), and its frame a cyan bracket.
  - A targeted particle gets an orange ring with its stream's name and distance, and an arrow at the screen edge when out of view, even with the stream markers hidden.

**How it works.** These are "bodies" past the satellites' indices: `cfg.n` to `cfg.n + 3` for L1, L2, L4, L5, then `cfg.n + 4 +` the particle's slot.
- `bodyAt`, `bodyAtRot` and `bodyTo` in the physics serve satellites, Lagrange points and particles alike, so the projected orbit's record, the target's orbit, the closest approach and nodes relative to the frame body work as for the satellites.
- **Descriptions** (`vbDesc`) go to the background thread with each projected-orbit request, and are kept on the main thread's engine by `vbSync`:
  - a Lagrange point's place in the bar's frame, moving out in proportion to 1/Ω as the bar slows (corotation, for a flat rotation curve);
  - a particle's state, followed in the streams' own forces and 1 Myr steps (`vbTrace`, the same as the streams' thread), kept every step and interpolated between.
- **Consistency:** a GD-1 particle's predicted path matches the streams' thread to 0.0005 pc after 26 Myr. L4 along a 600 Myr projection matches the main thread exactly and moves out from 5.95 to 6.36 kpc as the bar slows.
- **Guards:** a frame body's own pull (in the SAS prograde turn rate) applies only to satellites. A targeted particle whose slot is taken by a newly shed star is dropped.

**Settings.**
- The "Starlight and dust (map)" option is removed: its face-on map background is no longer drawn (`drawFaceOn` is left unused).
- The map options now come first: projected orbit, contours, Lagrange points, then the cluster, dwarf and stream markers, followed by long exposure, glow and stars.
- "Long exposure (pilot's view)" is shortened so its box is the same size as the others.

**Tests.** `scripts/target_test.py` (11 checks):
- the settings order;
- tapping L4: target, recorded path, matching the main thread and moving out;
- L4's frame: turning, with a ship at rest at its centre staying within 0.03 kpc for 30 Myr;
- a GD-1 particle: target, predicted path matching the streams' thread, its frame, and a node relative to it;
- tapping a stream targets it, tapping again clears it;
- no page errors.

## Starting in a stream, the nose at launch, lensed stream markers (v107)

**Starts in the streams.** The start menu has a fourth category, "Stellar streams" (≈), listing the nine streams with their distance, luminosity and progenitor.
- **Where you start:** at the stream's marked particle (the one its name is shown at: trailing, released about a quarter of the stream's age ago), moving with it (`streamStartState`, from `STREAM_DATA` by the satellites' mapping).
- **Frame and target:** the frame is Sgr A* (in the particle's own frame the ship would be at rest), and the particle is the target.
- The hint gives its distance from the Sun and the centre, its speed, and when its stars left the progenitor.

**The nose at launch** (`launchAttitude`, in `resetShip`). The SAS is set to kill rotation on every launch, so a SAS mode from the last flight no longer carries over. The nose points:
- at the galactic centre from the Sun or a Lagrange point (both barred galaxies);
- at Sgr A* where it appears from the orbit round it, through the aberration (about 8° from the true direction at 0.13 c; the old start pointed at the true direction);
- at a cluster's or dwarf's centre where it appears, including lensing when behind the hole;
- in a stream, the way it goes (its inertial velocity: prograde in the Sgr A* frame).

The elliptical galaxy's orbits keep the nose as set. `setNose` builds the attitude (roof as near +z as possible).

**Stream markers lensed.** In the pilot's view the stream markers, and a targeted particle's ring, now go through Sgr A*'s lensing and then the aberration (`relApparent`), as the stars and the other markers do. Seen near the hole from the Sgr A* orbit, a particle's marker moves about 9°.

**Tests.** `scripts/launch_test.py` (9 checks):
- the Sun, L1, L4 and L5 point at the centre with kill rotation, even after another SAS mode;
- Sgr A* where it appears (0.002°);
- Omega Centauri's centre;
- each of the nine stream starts: at its particle, moving with it, nose along it, Sgr A* frame, particle targeted;
- the lensed markers;
- no page errors.

## Long exposure and the streams' diffuse light removed (v108)

- **Long exposure is removed:** the setting, the auto-stretched glow (`glowStretch`), the stars' ×8, and the label. It mostly pushed whatever was in view to full contrast; it showed the streams only from out in the halo, and even there they looked blotchy.
- **The streams' diffuse light is removed** (`skyMapStreams`, `streamMapData`, the sky maps' `strm`). At realistic brightness it never showed (the Sagittarius stream is about 30 mag/arcsec², far below the display's threshold even from inside it). Each sky map is now 15–25 ms quicker.
- **What stays:**
  - each stream's individual stars when inside it (`ssp`: its luminosity `L` and population `pop`);
  - their per-particle spread: the stars of each particle scattered in a Plummer ball whose size is half the distance to its 8th-nearest neighbour, at least the stream's width (the 9th Int16 per particle; `w` for new particles), so a stream flown through is a band rather than clumps;
  - the markers, targets, frames and starts.
- **Tests:** `stream_test` (23 checks) has lost its long-exposure and sky-map light checks. `target_test` checks that the long-exposure option is gone.

## SAS lock round a cluster (v109)

**The bug.** Round a cluster or dwarf at a high time warp (e.g. NGC 104 at 1 Myr/s, SAS on the centre), the nose wandered 10–40° round the centre instead of staying on it. The locked SAS snaps the nose onto its marker after each tick (`sasSnap`), but it did so:
- before the clock moved on, so the ship's new position was paired with the old time;
- using the frame body's position from the last frame (`FR`, updated only per frame in `placeView`).

At 1 Myr/s a cluster moves several pc a frame through the galaxy, about as far as the ship is from it.

**The fix.**
- The snap now comes after the clock update, with the frame body refreshed (`frameUpdate`) and the relativity state too (`relUpdate`).
- `sasTarget` (the unlocked steering) also refreshes the frame body first.
- The target mode's body (`bodyAtRotNow`, at `flightTime`) is now at the right time too.

Result: the nose stays on NGC 104's centre to within 0.000° at 1 Myr/s (before: 8–40°). `launch_test` checks it (10 checks).

## Lag through the inner parsec (v110)

**Symptom.** On a free-fall trajectory through Sgr A*, frames took seconds (or froze) inside ~1 pc.

**Cause.** The local star pool (`sky2`) places new stars on the edge of its visibility ball by rejection sampling, weighted by density and by inward speed. The density bound used was the maximum over the whole ball, which near the centre is set by the cusp at the ball's centre, far above the density on its surface; and the inward-speed test came after the density test. Each accepted star cost 16–32 density evaluations, and at plunge speeds thousands of stars are needed per second. Measured: skyTick took up to 0.9 s per second of wall time at 0.075 pc (~8 fps), worse closer in, with no time limit.

**Fixes** (`skyPlace`, `skyTick`):
- Two-stage inward-speed rejection: a cheap bound `u·n + SKY_WMAX` (no star moves faster than 500 km/s against the local flow) rejects most candidates before any density evaluation; the exact inward speed is tested after.
- A surface density bound `rhoEdge` per bin (max over 26 directions on the sphere ×1.6, computed lazily, raised automatically if ever exceeded) replaces the whole-ball bound for edge placement.
- A 3 ms per-tick budget (`SKY_TICK_MS`) on all fill loops; unfinished work carries over (owed count capped).

**Result.** ~3 ms per tick through the plunge, worst ~13 ms; 25–35 fps headless versus 5–8 before; pool stays at 10–17k stars. The Sun-to-centre dive still shows no pops or jumps.

**Test.** `scripts/plunge_test.py`: start 3 pc out, impact parameter 0.1 pc, 1 kyr/s; checks pericentre < 0.2 pc, skyTick mean < 8 ms and worst < 40 ms inside 1 pc, pool > 3,000, no page errors.

## Execute ignoring clicks (v111)

**Symptom.** In Safari, pressing Execute in the manoeuvre planner often did nothing (no warp, the button still said Execute); pressing it a few times eventually worked.

**Cause.** The planner panel is refreshed 10 times a second (`nodeUI`, from `updateReadout`), and it rewrote every button's state each time, including `nodeEl.exec.textContent = 'Execute'`. Assigning `textContent` replaces the button's text node even when the text is unchanged. Safari (WebKit) drops a click if the node under the pointer is replaced between mouse down and mouse up, so any press longer than the gap to the next refresh (usually ~100 ms or less) was lost. Chromium keeps the click, which is why the headless tests never saw it.

**Fix.** `nodeUI` writes only what has changed: helpers `setProp(el, k, v)` and `setAttr(el, k, v)` for the buttons' text, `disabled` and `aria-pressed`, the frame label and the input values; the summary's HTML is compared with the last written (`nodeEl.sum.dataset.html`).

**Test.** `smoke_test.py` (now 17 checks): with a −200 km/s node, no DOM mutations in the panel's button row over 1.5 s, and a slow (250 ms) click on Execute starts it.

## Planner reset on launch, hidden in the menu (v112)

- **New flight:** `resetShip` calls `nodeReset()`: the node is cleared, the planner closed and its fields back to the defaults (in 1 yr, no change, orbital axes, steps of 10 km/s); the toast is hidden. (The dragged position of the panel is kept.)
- **Menu:** `openMenu` closes the planner (CSS also hides `.nodepanel` and `.nodetoast` under `body.menu-open`). If it was open, Resume flight reopens it with its plan (`nodeWasOpen`); a launch doesn't.
- **Test:** `scripts/planner_reset_test.py` (6 checks).

## PC focus: start menu as a sidebar, no stick (v113)

The simulator now targets PCs (phones still load it, but layouts are designed for a mouse and keyboard).

- **Sidebar** (`@media (min-width: 900px) and (min-height: 561px)`, `wideMenuMQ` in JS): the menu is a 420 px full-height panel on the left. Title with the How to play / The physics / Display links in a header (`.menu-head`), galaxy tabs, description, start list, Use default settings (galaxy sliders open below it), and the Launch button pinned at the bottom.
- **Map:** `viewTarget` fits and centres the galaxy in the space right of the sidebar (`left = menuEl.offsetWidth`).
- **Picking on the map:** `menuHitAt(x, y)` finds what's under the pointer: a marked point (Sun, Sgr A*, Lagrange points), a cluster or dwarf (`mapHits`), or a stream particle (`stTapMap`). A click chooses it (`menuPick`, which also refreshes the list); hovering shows its name in `#mapTip` with a pointer cursor (`menuHover`).
- **Start card** (`#startCard`, bottom right of the map, PC layout only): the category (with the Lagrange point's description or the object's distance from the Sun), the name, and the hint text that used to sit under the list (`refreshMenu`). The in-list hint is hidden in this layout.
- **No stick:** the flight stick and roll buttons (`.attitude`) are hidden; the keyboard steers (W/S, A/D, Q/E). `--stick` is 0, so the orbital data sit just above the SAS buttons. Help text updated. The throttle stays.
- **Test:** `scripts/menu_layout_test.py` (9 checks).

## Throttle lever; panning the menu's map (v114)

- **Throttle behaviour:** the lever stays where it is left (no spring back). Pointer down anywhere on it jumps the lever there and drags it; the wheel over it steps 1% (Shift: 10%); a double-click cuts it (as X does). A small dead zone at the bottom still means off.
- **Throttle look:** a square-cornered instrument panel: a narrow track with an orange fill to the lever, labelled notches at 0, ¼, ½, ¾ and 1 g (`#throttleTicks i[data-f]`), and a flat rectangular lever with an orange grip line. The lever's travel is set by `--thr-pad` (`thrTravel()`). The fuel gauge and the g readout have square corners to match. The old spring-back classes (`.release`) are gone.
- **Menu map pan:** in the start menu the map can be dragged (`panStart` now also in the menu; `placeView` offsets the galaxy-centred view by `mapPan`). A click without dragging chooses what's under the pointer, on release (`panStart.hit`), and choosing on the map keeps the zoom and pan (`menuPick`); choosing from the list still re-centres. Double-click on the map resets the view.
- Help text updated. **Test:** `menu_layout_test.py` (now 12 checks: pan, and the throttle staying put, the wheel and the double-click).

## Throttle tidy-up (v115)

- The track is centred under the lever (`.trk { left: calc(50% + 9px) }`, with the lever 31 px to 3 px from the panel's edges); the lever starts right of the labels.
- Notches every 0.1 g with decimal labels (0, 0.1 … 0.9, 1), built in JS; those at 0, 0.5 and 1 are longer and brighter. If the track is short (under 13 px a notch), only every other label shows.
- The g readout sits in a column with the throttle (`.thr-col`), centred over it and as wide as it, rather than over the fuel gauge too.
- The throttle panel is 66 px wide (`--thr-w`) to fit the labels.
- `menu_layout_test.py`: 13 checks (lever on the track, readout width, labels).

## The Sun as a real body (v116)

Step 1 of orbiting real stars: the Sun has gravity.

- **Physics:** the Sun is appended to the satellites' engine (`satConfig`: `cfg.sun`, after the clusters and dwarfs; `SUN_OBJ`): a Plummer sphere of 1 M☉ with the Sun's radius as its scale (a point mass outside the Sun), on its own galactic orbit from today's state (`sunState`), integrated on a 1-unit (0.13 Myr) grid like the other objects (Milky Way, LMC). The store engine keeps its velocities in Float64 (Float32 would put its interpolated position ~0.1 AU off). Its pull counts within its reach (1/1000 of the galaxy's pull: ~0.9 pc); its sphere of influence (Laplace) is ~0.34 pc. Everything else (frames, targeting, the step limit, the warp limit, the projected orbit) comes from the satellites' machinery.
- **Step and warp:** `satStepLimit` floors per object (clusters and dwarfs 1e-6 units as before; the Sun 1e-13), and `canonH` no longer floors at 1e-6. Near the Sun the step is 1/50 of the local dynamical time (~300 steps an orbit at 1 AU) and the warp is held to ~2 orbits a second (1 yr/s at 1 AU).
- **Precision:** no special relative integration was needed. Positions at 8 kpc carry ~30 km of rounding, but tested over 1,000 orbits at 1 AU (60,000 ticks at 1 yr/s) the semi-major axis wanders by only ~2×10⁻⁵ (random walk), and the energy over 12 years by ~10⁻⁵.
- **Cost:** ticks at the neighbourhood start at 1 kyr/s, 1 Myr/s and 100 Myr/s cost the same as before within noise (~0.9, 1.5, 4.7 ms). Orbiting at 1 AU at 1 yr/s: ~0.8 ms a tick.
- **Starts:** 'sun' is now **Solar neighbourhood** (`neighbourState`): 1 pc ahead of the Sun along its motion, moving with it (outside its reach), Sgr A* frame, nose at the centre. New **Orbiting the Sun** (`'earth'`, key 7, `earthState`): 1 AU, circular (29.8 km/s), in the ecliptic (ecliptic → equatorial → galactic, IAU matrix), prograde, at Earth's mean longitude today; the Sun's frame, the map zoomed to the orbit, the nose at the Sun. Escape needs ~12 km/s more.
- **Real stars:** loaded when the ship is within 2 pc of the Sun (was 0.5 pc), placed as seen from the ship (the catalogue is heliocentric: offset by sun − ship).
- **Drawing:** pilot view `sunDraw`: a star at its apparent magnitude (M_V 4.83, B−V 0.65) through the aberration and Sgr A*'s lensing; brighter than −1 as seen (after exposure), a glare halo and a disc (at least 2.5 px). The Sun is a point source and is left out of the exposure (which follows the diffuse sky), so stars stay visible near it. `sunMarker`: name and distance within 10 pc, ring and brackets as frame or target, tappable. Map: a pale yellow disc labelled Sun (always marked). `fmtLen` uses AU rather than Sgr A*'s Schwarzschild radii outside the Sgr A* frame.
- **Test:** `scripts/sun_body_test.py` (7 checks: Earth's orbit start, the projected orbit, 1,000 orbits, escape, the Sun drawn, the neighbourhood start, no errors). The menu layout test now expects "Solar neighbourhood".

## The Sun's glare (v117)

The v116 glare was a radial gradient with a low plateau out to a fixed edge, so from afar it looked like a see-through disc. Now (`sunDraw`, stage 'glare', brighter than −1 as seen):
- **Profile:** a point-spread sprite (`sunSprite`, made once): a bright core (1 + (25r)²)^−1.5 with faint wings 0.15 (1 + (6r)²)^−1, tapered by (1 − r²)² so it fades to nothing at its edge.
- **Size and strength grow with brightness** (b = −1 − m): radius 12 px × 10^(0.08 b) (at most 0.45 of the screen's shorter side), opacity 0.3 + b/18 (at most 1). Radii: 1 AU at the cap (~390 px on a 860 px-high window), 100 AU ~220 px, 10,000 AU ~34 px, 0.3 pc ~17 px (the wings are faint, so the visible glow is much smaller).
- **Disc:** the Sun's true angular size, at least 1.6 px (only resolved close in).
- The marker's distance is always in AU (pc beyond 0.1 pc), whatever the frame.

## Reset keeps the start's view (v118)

**Bug:** after the reset button, a start round the Sun (or round a cluster or dwarf) had the map centred on Sgr A* but still zoomed in to the orbit's scale. `resetShip` puts the frame back to Sgr A*'s and the pan to zero; only `launch` then set the start's frame, target and zoom.

**Fix:** that part of `launch` is now `startView()`, called by `launch` and by the reset button. A reset now restores the start's frame (Sun, cluster or dwarf), its target (a stream's particle) and the zoom on its orbit, as at launch. **Test:** `scripts/reset_view_test.py` (3 checks).

## Stars as bodies (v119)

Step 2: other stars have gravity and can be orbited.

- **Catalogue** (`scripts/stars/build_stars.py` → `stars.json` → `STAR_DATA`, 187 kB): every star system within 20 pc and every star with a proper name within 1 kpc, from HYG v3.8: 2,020 systems, 2,277 stars. Multiple stars (HYG's `comp_primary` groups) are one body: total mass at the mass-weighted position and velocity. Positions and velocities rotated to Galactic. Unknown radial velocities (rv = 0 in HYG, about half within 20 pc): another member's if known, else drawn from N(0, 25 km/s) seeded by the star's id (flagged; the hint says so).
- **Masses:** 75 published (`MASS_LIT`, system totals); otherwise white dwarfs 0.6 M☉, supergiants L_V^0.31, giants by spectral letter, main sequence from M_V (after Pecaut & Mamajek). Radii and luminosities from M_V, B−V (Teff) and a bolometric correction.
- **Engine:** stars are bodies of the satellites' engine after the Sun (`cfg.sun + 1 + j`; `C.star`, `C.nSat`; `starObjs()`, `satObj(k)`), point masses (Plummer, their radius), on their own galactic orbits from today, grid h = 32 units (4.3 Myr; the Sun keeps 1) — the interpolated track's acceleration is within ~0.15% of the galaxy's pull. Their reach: 1/1000 of the galaxy's pull (~1 pc for a Sun-like star).
- **Which stars to test (`starSched`, one schedule per engine):** testing thousands of stars at every step would be far too slow, so each star is looked at (moved on to time t: position and velocity relative to the ship) at its own next time and is *active* (tested exactly by `satNearStar` every step) while within twice its reach. Its next look is the latest time it could get within twice its reach: along the straight relative line, give or take 0.5 a s² with a = K (D + W s) + twice the bodies' pull on the ship + 1e-5, K = 10 g/r (the galaxy's tides), at most 34 Myr; or, for stars that are behind and over 0.5 kpc away by their speed bound (energy: `C.vmax`), from that bound and the speed of light (no need to move them on). Everything is looked at afresh when the ship's velocity or position jumps (thrust, burns, launches), its time goes back (a new projected orbit) or the bodies' pull on it doubles. Calls off the trajectory's sequence (the ship shown a partial step ahead, the sphere-of-influence test, the warp limit) only read the schedule (`starReadOnly`). The schedule only chooses whom to test, so every engine finds the same stars within reach.
- **Bug fixed (v116–v118):** the reach test used an object's position at the grid point before t. For the Sun (grid 0.13 Myr; it crosses its reach in ~3,000 years) the Sun's pull switched off ~3,000 years into a flight. Stars and the Sun are now tested where they are at t (`satNearStar`, interpolated: identical in every engine since the store engine now keeps velocities in Float64 for every object).
- **Starts:** a **Stars** category in the menu (search, nearest/A–Z, the first 300 shown): `star:j`, `starStartState`: a circular orbit where a planet gets Earth's sunlight (√L AU; at least 5 radii, at most a third of its sphere of influence), parallel to the galaxy's plane, in the star's frame, the nose at it; the card and hint give distance, type, mass (measured or estimated), luminosity, orbit and escape speed.
- **Drawing:** `starsFrame` (once a frame: offsets of the stars within three times the distance where they fade below the limit; stale positions carried on in a straight line, brought up to date when over 2 Myr old and possibly visible), `starsDraw` (points; glare and disc when brighter than −1, as the Sun), `starMarkers` (tappable when visible; named when the target, the frame or within 1 pc). The stars that are bodies are left out of the real-star pool (`starNearCat`, 438 of the V < 7 stars) and drawn as bodies instead, so faint nearby ones (Proxima, Barnard's Star…) now appear when close. Map: coloured dots when zoomed in to under ~5 kpc across, names under ~30 pc, the target and frame always.
- **Menu preview:** the projected orbit in the start menu leaves the stars out (`noStars`; they only matter in flight), so the preview doesn't hold up the first projected orbit after a launch.
- **Cost:** ticks near the Sun at 1 kyr/s and 1 Myr/s as before within noise; at 100 Myr/s about +1 ms a tick (~25%: the stars' orbits being moved on), frame rates within noise. The first projected orbit after a launch near the Sun takes ~1 s longer in the background (the stars' orbits along it).
- **Precision:** orbits kept to ~10⁻⁵ (Sirius 5 AU, Vega 7.6 AU over 500 years); Earth's orbit to 10⁻⁵–2×10⁻⁴ over 1,000 orbits (depending on where it starts: rounding at 8 kpc, a random walk) and 4×10⁻⁴ over 6,000; Proxima at 0.026 AU ~5×10⁻⁴ over 12 orbits. (sun_body_test now allows 3×10⁻⁴ over 1,000 orbits.)
- **Test:** `scripts/stars_test.py` (9 checks).

## Star colours and closer starts (v120)

- **Missing colours:** 268 of the systems (mostly faint red dwarfs) had no B−V in HYG and were drawn with the Sun's (0.65). Now (`bv_of` in `build_stars.py`, flag 4): from the spectral type (class and subclass, e.g. M5.5 → 1.75) where there is one, else from the main sequence at the star's M_V. Their radius, luminosity and the giant test use it too. The hint says when the colour is estimated.
- **Glare in the star's colour:** `sunSprite(col)` is made once per colour class: the wings in the star's colour, whiter towards the core (as an overexposed star looks). Discs over 3 px are drawn in the star's colour.
- **Closer starts:** a star start is now 20 of its radii out (it fills ~5.7° of the sky; at least 0.01 AU, at most a third of its sphere of influence), not where Earth's sunlight would be. E.g. Sirius 0.16 AU (13 days an orbit), Betelgeuse 47 AU (79 years), Arcturus 2.6 AU, Proxima 0.01 AU (25 hours; 4°). The Sun's start (Earth's orbit) is unchanged. The hint gives the radii and angular size.
- **Pilot view:** in a star's frame the yellow "centre" diamond and label are not drawn over the star (its own ring marks it); off screen, the edge arrow is still there.
- **Precision:** the tightest orbits feel the positions' rounding at 8 kpc (~30 km a step): Proxima at 0.01 AU drifts ~3×10⁻³ in size over 50 orbits (a random walk); Sirius at 0.16 AU ~2×10⁻⁴. `stars_test.py` allows 6×10⁻³ for Proxima.

## Brighter stars and famous binaries (v121)

**Brightness.** Close up, a star was a flat coloured circle (Sirius looked like a blue disc). Now (`starDisc`):
- a **bloom** round the disc, from 0.95 to 5 radii, fading 0.9 → 0.55 → 0.22 → 0.06 → 0;
- a **white-hot, limb-darkened disc**: white in the middle, shading to the star's colour at the edge;
- the glare reaching at least 8 disc radii.

The bloom's strength grows with brightness, so faint discs stay modest.

**Binaries (`BIN_DATA`).** Seven pairs are now two stars on their real orbits rather than one body:

| Pair | P | a (AU) | e | Stars (M☉) | Source |
|---|---|---|---|---|---|
| α Centauri AB | 79.76 yr | 23.30 | 0.519 | A 1.079 (Rigil Kentaurus), B 0.909 (Toliman) | Akeson et al. 2021 |
| Sirius | 50.13 yr | 19.8 | 0.591 | A 2.063, B 1.018 (white dwarf) | Bond et al. 2017 |
| Procyon | 40.84 yr | 15.14 | 0.398 | A 1.478, B 0.592 (white dwarf) | Bond et al. 2015 |
| 70 Ophiuchi | 88.13 yr | 23.23 | 0.500 | A 0.883, B 0.732 | Wikipedia (orbit fits) |
| 61 Cygni | 707 yr | 86.8 | 0.442 | A 0.677, B 0.629 | Wikipedia |
| Capella | 104.02 d | 0.743 | 0.001 | Aa 2.569, Ab 2.483 (giants) | Torres et al. 2015 |
| Spica | 4.0145 d | 0.131 | 0.12 | Aa 11.43, Ab 7.21 | Tkachenko et al. 2016 |

- **Elements and today's positions.** Each pair has its full visual-orbit elements (i, Ω, ω, T) as well. These set the orientation on the sky and where the stars are today.
- **Spica's orientation.** Its node Ω is not known (it is a spectroscopic pair), so it is set to 0.
- **Consistency.** For every pair, a³/P² equals the total mass to within 0.5%.

**Engine**
- **Barycentre body.** The pair's row in the catalogue becomes a massless barycentre (`bary`), which carries the pair's galactic orbit.
- **Component bodies.** The two stars are extra bodies (`comp`), placed at the barycentre plus their mass share of the relative Kepler orbit (`binRel`: Kepler's equation solved by Newton; `C.bel` holds n, M₀, e and the Thiele–Innes vectors P, Q in the simulation's inertial axes; `C.bsys`, `C.bfac`, `C.boff`). `satAt`, `satObjTo`, the star schedule (reach plus the star's furthest offset), `satNearStar` and the drawing all follow this.
- **Cost.** Nothing new is integrated; the extra cost is one Kepler solve per star per use.

**Starts**
- **Round a pair** (e.g. "α Centauri AB"): a circumbinary orbit in the pair's frame, at 3·a(1+e) or 20 radii of the larger star, whichever is further, using the total mass. α Centauri AB is 106 AU out (about 770 years an orbit); it stays within ±2% in radius over 50,000 years.
- **Round one star** (e.g. Sirius B): 20 radii out (at least 0.01 AU), but no more than 0.2·a(1−e) so the companion doesn't take over. Capella's giants are 0.74 AU apart, so a start at Capella Aa is 0.15 AU out (2.7 radii, filling 41° of the sky), and Ab's tide visibly changes the orbit by a few percent.
- **Hint.** The hint gives the pair's period, separation and eccentricity, or the companion's distance today.

**Frame rule (`soiCheck`)**
- Among the stars whose sphere of influence the ship is in, the frame is the one pulling hardest (m/d²), with 10% hysteresis for the current frame.
- A binary's star gives way to its barycentre when the ship is more than 1.5·a(1+e) from it.
- Before this rule, a start round α Centauri AB showed "Frame: Proxima Centauri" and a start at Capella Aa showed "Gl 195A".

**Other changes**
- **Map.** A pair's barycentre is drawn as a hollow ring, with its name above the stars' names. Under 14 px apart the two stars share one name (the pair's), and when their names would overlap the left-hand star's name goes on its left.
- **Tapping.** Tapping Sirius in the pilot view targets Sirius A (the barycentre is drawn only as the target or frame).

**Tests**
- New: `scripts/binaries_test.py` (10 checks). It covers Kepler's third law, separations within a(1±e), the stars about the barycentre, Sirius B moving, frames, circumbinary orbits kept bound, and orbits round Sirius B, α Cen A and Capella Aa.
- Updated: `stars_test.py` now uses Sirius A, and `start_menu_test.py` only checks clusters and dwarfs (`nSat`).
- Full suite: everything else passes. `keys_test`, `follow_test` and `unlock_test` already failed on v118. `faceon_test`, `field_test`, `escape_test` and `warpjump_test` are obsolete: they use globals that have since been removed.
- Precision as for Proxima: an orbit 0.01 AU round Sirius B drifts a few ×10⁻⁴ per few orbits from rounding at 8 kpc.

## Systems menu, α Centauri's three stars, prograde starts, orbit-length slider (v122)

**Start menu: one entry per multiple star.** In the Stars list, each binary or triple is now a single entry ("α Centauri ›", "Sirius ›").
- **The system's small menu:** tapping the entry opens a small menu: all the stars (or both), any pair inside it, then each star. Back returns to the list.
- **Search:** searching by any member's name finds the system ("toliman" shows "α Centauri · with Toliman (α Cen B)").
- **Which entry is ticked:** a system's entry is ticked when one of its stars is the chosen start.
- **Code:** `startSys`, `sysMembers`, `data-sys` buttons.

**α Centauri as a hierarchical triple (`TRI_DATA`).**
- **The model:** Proxima is on a Kepler orbit around α Cen AB's centre of mass, and AB's centre of mass moves the opposite way around the centre of mass of all three. A and B are on their own Kepler orbit within AB, as before. All three are analytic, with no three-body integration.
- **The data:** the orbit is built from Proxima's position and velocity relative to AB today, from Kervella, Thévenin & Lovis 2017, Table B.1 (Galactic X, Y, Z = −0.05622, −0.00198, −0.02785 pc; U, V, W = −0.099, +0.173, +0.187 km/s). The conversion is `keplerFromState`.
- **The result:** with our masses (2.110 M☉) this gives a = 8,729 AU, e = 0.48, P = 561 kyr, close to the paper's 8.7 kAU, 0.50 and 547 kyr. Proxima is near apastron, 12,950 AU from AB.
- **Why the state vector:** the paper's Table 3 angles (i, Ω, ω) don't say which convention they use. Applied the standard visual-orbit way, they put Proxima 5,800 AU from α Cen on the sky instead of the observed 10,400 AU at position angle 211°. The state vector avoids the question.
- **Checks:** the frame conversion used for the binaries' sky orientation was checked separately. Proxima's catalogue offset comes out at PA 211°, separation 2.13°, matching the sky.
- **Positions:** AB keeps its catalogue position, and the three's centre of mass is placed from it.
- **Engine:** members are nested: `C.bsys` is the parent and `C.broot` is the outermost centre of mass, which carries the galactic track. `binOff` adds each level's Kepler offset. `boff` sums each level's furthest offset. `soiCheck` gives way level by level (a star → its pair → the three).

**Two physics fixes, found through the 0.19 pc orbit around all three stars.** That orbit (5.3 Myr per orbit) used to break up within a few orbits.
1. **The LMC on stars:** star tracks used the LMC's tide linearised about the galactic centre (`C.inner`), but the ship gets the LMC's exact pull minus the reflex. At 8 kpc the difference (~0.06% of the Milky Way's pull) is a near-uniform force of 1–2% of a star's own pull 0.1–0.2 pc out, and it pumped the eccentricity. Stars now use the exact term too, at no measurable cost to tick times.
2. **The outermost centre of mass's grid:** a binary's or triple's outermost centre of mass is on the 1-unit (0.13 Myr) grid, like the Sun, not 32 units. The interpolation error was a few percent of the pull at that distance.

With both fixes, the orbit around α Centauri stays within ±2% in radius for 250 Myr (about 47 orbits).

**Prograde starts.** Every orbit start now goes round in the sense the disc rotates (anticlockwise seen from the north):
- **Clusters and dwarfs:** these used to go the opposite way to the object's own orbit, which tides disturb less. They are now prograde too.
- **Already prograde:** stars, pairs, triples and Sgr A*.
- **Unchanged:** "Orbiting the Sun" stays on Earth's orbit, in the ecliptic.

**Projected orbit length in orbits (Settings: 0–20 in steps of 0.5, default 3; 0 = no projected orbit).** The length is now counted in orbits around whatever the frame is centred on (`orbitPeriodNow`):
- **A star, pair or triple:** the Kepler period from the ship's energy relative to it and the total mass of its stars.
- **A cluster or dwarf:** the period using the mass within the ship's distance.
- **The galactic centre:** 2π√(r/g).
- **On an escape orbit:** the time to go once round a circle of the current distance at the current speed.

`buildPath` stops at that span. Its buffers are sized from the step at the start, with at least 600 points per orbit, up to 100,000 points. A frame change rebuilds the path. The slider's label also shows the time, e.g. "3 orbits (≈ 26.1 hours)" at Sirius B.

| Start | 3 orbits ≈ |
|---|---|
| Earth's orbit | 3 years |
| Sirius B | 26 hours |
| α Cen AB | 2.3 kyr |
| α Centauri | 16 Myr |
| NGC 5139 | 15 Myr |
| LMC | 373 Myr |
| Sun's neighbourhood | 658 Myr (about the old 600 Myr default) |

**Insets.** In a star's frame the minimap and side view now zoom to the orbit, down to 3 stellar radii. Before, they never zoomed in closer than 2 pc.

**Labels for multiple stars.**
- **Pilot view (`mergedName`):** when a pair's stars are under 14 px apart on screen, they share one name (the pair's, on its first star), moving up the levels while those are also that close. A star gets no name when its partner or the pair's centre is the frame or target, since that one is named. A member of the frame's own system less than 14 px from the frame's marker is left unnamed.
- **Map:** a pair's centre is drawn only when it is the frame or target.

**Tests.**
- `binaries_test.py` now has 13 checks. New ones: the three's data, Proxima at Kervella's position and relative velocity, the system menu, and the α Centauri start kept within 25% over 250 Myr.
- `stars_test.py` now finds Proxima through α Centauri's menu.

## The target's own orbit, Greek-letter search, test clean-up (v123)

**The target's projected orbit, over its own periods (`buildTTrack`, `ttReq`, `targetPeriod`, `path.tt`).**

Before, the target's orbit was recorded at the ship's projected-orbit points, which gave two problems:
- **A faster target was jagged:** from α Cen AB, star A got 29 of its periods at 371 points.
- **A slower target barely showed:** Proxima got 2.3 kyr of a 561 kyr orbit.

Now the background thread computes the target's own track, sampled finely:
- **Length:** as many of its own periods in the frame as the ship's orbit has (Settings), at 600 points per orbit, 200–6,000 points, up to 3 Gyr.
- **Two stars of one multiple system:** the period is that of the smallest system holding both. A seen from AB uses AB's 79.8 years; Proxima seen from AB, or from A, uses 561 kyr.
- **Otherwise:** the Kepler period from the target's motion relative to the frame's body and their masses, or, in the galaxy's frames, 2π√(r/g) where the target is.
- **Drawing:** it is drawn from now on, on the map and in the side view, and a new one is asked for once half of it has passed.
- **Unchanged:** the closest approach still comes from the ship's projected orbit. Lagrange-point and stream-particle targets keep the old way.

**Search in the launch menu (`searchNorm`, `searchKeys`).**
- Greek letters match their English names: "tau cet" finds τ Cet.
- Constellation abbreviations match their genitives: "tau ceti", "epsilon indi", "61 cygni", "ursae majoris".
- A Bayer letter's number is optional: "zeta ret" finds ζ1 and ζ2 Ret.
- Case, spaces, accents and punctuation are ignored.
- This applies to the Stars, Globular clusters and Dwarf galaxies lists.

**Tests.**
- **Deleted:** `faceon_test`, `field_test`, `escape_test` and `warpjump_test` used globals since removed, and `unlock_test` needed an `old.html` comparison page that no longer exists.
- **`keys_test`:** the section for the flight stick and roll buttons (removed in v113) is gone.
- **`follow_test`, rewritten:** from the Sun's neighbourhood, the predicted position 100 Myr ahead is unchanged by five warp changes (0.0 pc). The integrated ship stays within 0.001 pc of its projected orbit, and arrives within 0.002 pc of the first prediction.
- **New:** `target_track_test.py` (4 checks).
- **Added to `stars_test`:** the search checks.

## Fast flybys: pericentre and closest approach (v124)

**Bug.** Start in the Sun's neighbourhood, target Aldebaran (20 pc away), and plan a burn in its frame's spherical axes: vr = −555, vθ = 6, vφ = 16 km/s.
- **At −555 km/s:** the pericentre came out as −8,507 AU, while the closest approach said 13,919 AU.
- **At −1,355 km/s:** there was no pericentre at all, and the closest approach was 2.78 pc.
- **The truth:** the actual miss distances are about 3,990 AU and 1,500 AU.

**Three causes and their fixes.**
1. **Stepping over a star (`starStepCap`):** the star schedule works out when each star could next come within twice its reach, but the step never stopped there. At 1,355 km/s a 13 kyr step is 18 pc, so the ship crossed Aldebaran's whole reach between two looks and went through it unpulled.

   Now each star the ship is heading for (its straight-line closest approach is within twice that 2-reach distance) gets a deadline: its next look plus its reach ÷ the speed it was last seen closing at. No step may run past the earliest deadline. To find it, the heap is walked from the top, dropping branches whose next look is later than the step's existing limit.

   This applies to the step only, not to the warp limit (`satStepLimit(…, noCap)`); without that, the warp cap at the Sun had dropped from 100 Myr/s to 100 kyr/s.
2. **Fitting the apsides (`nextApsides`):** the parabola treated the three points as evenly spaced in time, but the steps are adaptive. It now fits r² (exactly quadratic in time for a straight pass, however far apart the points) at the real times, keeps the result between 0 and the middle point, and takes the time from the fit as well.
3. **Closest approach (`closestApproach`):** it was just the nearest path point. It is now refined the same way, by a d² parabola.

**Strong encounters.** Inside a star's reach the step is also limited to 1/20 of the time to cross the distance at the relative speed. This applies only where the star bends the path, GM/(r·W²) > 10⁻³; for a circular orbit it is looser than the dynamical-time limit. A fast pass like these is bent by only about 10⁻⁷ and is placed by the fit instead.

**Results.**

| vr (km/s) | Straight-line miss distance | Pericentre = closest approach |
|---|---|---|
| −555 | 3,864 AU | 3,992 AU |
| −1,355 | 1,483 AU | 1,500 AU |
| −5,000 | 389 AU | 390 AU |

(The straight-line value is estimated from the first two points after the burn.)

**Cost.** Tick times and path-build times are within noise of the old build. Paths near the Sun take about 50% more steps (small red dwarfs passed within a few of their reaches), but the worker's time didn't measurably change.

**Test.** New: `scripts/flyby_test.py` (4 checks).

## Planner: "at next" buttons and Reset (v125)

**Bug.** With a burn towards Aldebaran (as in v124), "peri" or "closest" set the burn 38 kyr away, the time of the projected-orbit point nearest the burn's own flyby (the refined pericentre was at 40.0 kyr).

**Cause.** The buttons place the burn on the orbit without it (`preburnScan`): the projected orbit up to the burn's point, then `path.old`. To find that split it used `pathNodeK()`, which returns −1 when the path's burn id doesn't match the current one. That is the case from every edit until the new projected orbit arrives (seconds, near the Sun). In that window it scanned the orbit with the burn, and it took the nearest point's time, unrefined.

**Fix.**
- **The split:** the orbit without the burn doesn't depend on the burn, so the last path's split (`path.node.i`, any id) is used. Once its point has passed, only `path.old` from now on is used.
- **The times:** they are refined like the readout's (`fitExtremum`, shared with `nextApsides`): a parabola in r² or d² at the points' own times.
- **The message:** with a burn planned, it says "on the orbit without the burn".

**Reset** (was "Clear"): no burn, its time back to 1 yr, its components to 0. The axes and the step are kept.

**Test.** New: `scripts/planner_quick_test.py` (5 checks).
- From the Sun's neighbourhood, "peri" puts the burn at the readout's pericentre (13.771 Myr).
- Just after an edit, "peri" finds none on the orbit without the burn (the burn stays at 1 yr), and "closest" finds 1.75 kyr.
- Reset behaves as described.

## Closest approach "now", and the map on a body's frame (v126)

**Closest approach at and past it.** After the burn towards Aldebaran and a warp to the pericentre, the readout said "close 1.61 pc in 3.1 kyr". That was the first projected-orbit point ahead, because the search only looked at the points ahead, never at the ship itself.
- **Now:** `closestApproach` also considers the ship. A parabola in d² through the ship, the first point and the second (`vertex3`) shows whether the closest approach lies between the ship and the first point (a fast flyby, where the points are kyr apart), is already past, or is at the first point.
- **When it's past:** the readout gives the distance now and "now", and the map's closest-approach rings aren't drawn (the ship and target markers are there).
- **Readout apsides:** `nextApsides` finds an apsis between the ship and the first point the same way.
- **The planner's "closest" button:** with `preburnScan`, a closest approach that is now puts the burn now.

**Map centred on a body's frame (`focusFrame`).** Choosing a star's, cluster's or dwarf's frame with the Frame button now centres the map on it and zooms so the ship is in view: 1.6 × its distance across half the screen, at least 3 radii of the body. Entering a sphere of influence does the same when you're not in the map view; in the map view the view stays put, so it doesn't jump while you're watching. Before, the view was kept as it was (on Sgr A*, at the galaxy's scale).

**Back to the galaxy's frame.** Going with the button from the galaxy's frame into a body's keeps the galaxy view (`galView`), and it is put back when you return to the galaxy's frame. Otherwise, cycling through the LMC's frame left the map on the LMC (`smoke_test`'s map check caught that).

**Planner change.** With your Aldebaran case, the orbit without the burn is moving away from Aldebaran, so its closest approach is now. v125's 1.75 kyr was the first-point artefact, and `planner_quick_test` now expects "now".

**Test robustness.** `frames_test` and `target_test` waited a fixed 1.5–2.5 s for the projected orbit with the target recorded, which isn't enough under load. They now wait until it has arrived.

**Test.** New: `scripts/closest_now_test.py` (5 checks).
- The Frame button centres the map on Aldebaran.
- After Execute, the closest approach is 3,994 AU in 40.0 kyr.
- 40 yr before the pericentre it is 3,988 AU in 40.03 yr (between the ship and the first point).
- Just past it, it is the distance now, "now".

## Close fast passes: the step past a star (v127)

**Bug.** The burn towards Aldebaran −555, 6.2, 15.6 km/s (spherical, its frame) passes 354 AU from it, but the pericentre and closest approach showed 0.000 AU.
- **Steps through the pass:** the integrator crossed the pass in 2.5 kyr steps (about 1.3 pc each). v124's strong-encounter limit applied only where the star bends the path, GM/(r·W²) > 10⁻³, and this pass bends it by only about 10⁻⁵.
- **A spurious kick:** one step ended about 10,000 AU from Aldebaran. The leapfrog applied the pull there for the whole step, a kick about 40 times the pass's real deflection (0.012 km/s). The path bent.
- **The fit failed:** with the bent path, the r² fit through the points either side went negative and was clamped to 0.

**Fix (`passLim` in `satStepLimit`).** For each star within twice its reach, the step is no longer than half the time to cross, at their relative speed, the least distance along the step on the straight relative line. The step is shortened until this holds, so steps shrink as the ship approaches. No step ends much nearer the star than a step's length, so the end kicks add up to the real deflection, to within a few percent.
- **Normal orbits:** on an orbit round a star this is looser than the dynamical-time limit.
- **Distant slow passes:** these are barely affected; a red dwarf at 0.5 pc and 30 km/s allows about 8 kyr.
- **Cost:** a 655 Myr path near the Sun took 74,336 steps against 74,283 before. Path and tick times are unchanged.
- **Not the warp:** like the v124 deadline, it is for the step only (`noCap`).
- **Replaces:** it replaces v124's crossing limit for strong encounters.

**Test.** `flyby_test` checks a fourth burn (−555, 6.2, 15.6). All four now compare against the distance to the straight line through the points either side of the pass, which doesn't depend on the fit.

| Burn (km/s) | Pericentre = closest approach |
|---|---|
| −555, 6, 16 | 3,986 AU |
| −1,355, 6, 16 | 1,499 AU |
| −5,000, 6, 16 | 390 AU |
| −555, 6.2, 15.6 | 354 AU |

## Orbits round stars are Kepler ellipses (v128)

**Bug.** In an orbit around Aldebaran with pericentre 0.85 AU and apocentre 4.5–6.5 AU, the orbit precessed: its pericentre turned by about 16° per orbit.

**Cause.** In `satPull`, stars (kind 0, like clusters) pulled as Plummer spheres softened by their own radius at every distance, M/(r² + R²)^1.5. Aldebaran's radius is 0.2 AU, so at 0.85 AU its pull was 8% short and the orbit wasn't a Kepler ellipse. Starts 20 radii out were 0.4% short too.

**Fix.** A star is now a point mass outside its radius, M/r², and a uniform sphere inside it, M·r/R³ (continuous at the surface, no singularity). Clusters stay Plummer.

**Result** over 10 orbits (pericentre 0.85 AU, e = 0.74, P = 5.5 yr):

| | Pericentre turned | a and e |
|---|---|---|
| Before | −157.5° | kept to 10⁻⁴ |
| Now | 0.10° | kept to 10⁻⁴ |

The 0.01° per orbit that remains is numerical: the leapfrog's step varies with the distance from the star.

**Test.** New: `scripts/kepler_test.py`.

## Planner paths: Sun collision course, escaping a star, faster schedule; quick tests (v129)

**−200 km/s prograde from the Sun's neighbourhood: the projected orbit vanished.** The neighbourhood start puts the ship 1 pc directly ahead of the Sun, moving with it, so a retrograde burn heads almost exactly back at the Sun: the miss distance is about 0.004 AU, inside its radius. Two bugs turned that into a stall: the path filled its 100,000 points within 1,150 years, which is invisible on the map.
- **The pass limit (`passLim`) is solved exactly.** While the closest point lies beyond the step, h = 0.5 |p + u·h| / W, a quadratic, so steps shrink by a third each heading for a star. Past the closest point, h = 0.5·b / W. The distance used is at least the star's radius, since inside a star the pull is smooth. v127–128 used a loop that could jump straight to the closest point's limit and stop there.
- **Massless barycentres are left out of the star schedule.** They pull nothing, but with no reach they were looked at constantly and, in v124–v128, held every step to about 10 years anywhere in the galaxy.
- **The step deadline (`dl`) is now absolute.** For a star outside 2·reach whose straight relative line enters it, the deadline is when it gets there plus reach ÷ speed. v124–v128 used the next look plus reach ÷ speed for any line within 4·reach. The look being pessimistic, a fast ship crossing the star field had its steps held to about 300 years, star after star.
- **Result:** with the burn, the path is 658 Myr long and takes 0.9 s.

**Escaping a star.**
- **Reaching the burn.** With a burn, the projected orbit runs at least to it, and from it for the slider's number of periods of the new orbit round the frame's centre: `buildPath(…, after)`, `periodRel`, now in the physics script for the worker too. The orbit without the burn ends at the same time. Before, the span was counted from now in the current orbit's periods, so a burn a year away in a 13-day orbit was never reached and the planner showed nothing after it.
- **Slow path in the galactic frame (40 s).** The schedule's acceleration bound (`aUsed`) only ever rose. Escaping from 0.16 AU round Sirius A, it stayed at the pull felt there, so every star's next look was pessimistically near and the stars were looked at nearly every step. Now the schedule also resets when the bodies' pull falls below a tenth of the bound in use. Escaping from Sirius A at +60 km/s, the 658 Myr galactic path takes 3.5 s (on the main thread, 16 s → 1.4 s).
- **The burn's new velocity.** `canonH` now passes the ship's velocity to `satStepLimit` and the schedule. After a burn, the next step was chosen with the old velocity, and at 5,000 km/s that 13 kyr step carried the ship past Aldebaran.

**Tests: `scripts/run_tests.py`.**
- **Quick set (default, about 6 minutes, one at a time):** smoke, follow, kepler, flyby, planner_quick, closest_now, node, target_track, binaries, frames, frame_keep, menu_layout, settings, warpcap.
- **`full`:** every test, about 25 minutes, for broad engine changes.
- **Reruns:** a failing test is rerun once; passing on the rerun is reported as flaky.
- **Why not in parallel:** running two at a time on this 2-core machine was no faster and made the tests timed in real seconds flaky.
- **Fix:** `planner_quick_test` no longer requires catching the moment before the new projected orbit arrives, since paths with a burn are now quick.

## The Sun's neighbourhood start: a circular orbit, away from the Sun (v130)

**Before.** The ship was 1 pc ahead of the Sun along its velocity, moving with it. A burn against the motion (−200 km/s prograde) headed straight back at the Sun.

**Now (`neighbourState`).**
- **The orbit:** near-circular round the galaxy's centre, with v_R = v_z = 0 and v_φ the circular speed where the ship is (from the galaxy's pull in the plane, the bar's included): 229.7 km/s.
- **The placement:** 1 pc from the Sun, on the side away from the direction the Sun drifts relative to such an orbit. That drift is its peculiar motion, about 17 km/s, mostly along the rotation, a little inwards and upwards. So the ship is 0.65 pc behind the Sun, 0.64 pc further out and 0.42 pc below it, at z = 20 pc.
- **The Sun only moves away:** the closest approach on the straight relative line was 56 kyr in the past.
- **Nearly circular:** because of the bar, the orbit isn't exactly circular; it goes between 8.20 and 8.69 kpc.
- **The hint:** the Sun is about 50° to the left of the view (towards prograde) and a little up, just out of view, facing the galaxy's centre.
- **Test update:** `closest_now_test` no longer has the burn's miss distance fixed. From this start the same burn passes Aldebaran 0.31 pc off, so the test compares the closest approach with the readout's pericentre instead.

## A burn's projected orbit at its full length round the galaxy (v131)

**Bug.** Plunge from the Sun into the galactic centre and plan a burn at pericentre: unless the new orbit was a closed ellipse round Sgr A*, its projected orbit stopped before apocentre, and no apocentre was shown. From the burn on, the length was the slider's number of periods of a circular orbit at the burn's radius, 2π√(r/g). Deep in the centre that period is tiny.

**Fix (`galPeriod`, used by `periodRel` and `orbitPeriodNow`).** An orbit's period round the galaxy is now the larger of:
- **Its radial period**, from pericentre to pericentre:
  - computed in the spherically averaged potential (the pull averaged over the three axes, integrated in ln r on a grid from 10⁻⁶ to 10³ times the radius);
  - the turning points are where v_r² = v² + 2(Φ(r₀) − Φ(r)) − L²/r² = 0;
  - the time between them uses r = mid − half·cos u, which removes the singularities at the ends (64 points).
- **A circular orbit's period** at its radius. This keeps near-circular orbits, such as the Sun's start, as before (219 Myr).

Unbound orbits (no apocentre within 1000 times the radius) still get the circular period. The slider's label recalculates at most once a second.

**Examples.**

| Plunge | Its orbit | After a 0.5 km/s burn at pericentre (45 Myr) |
|---|---|---|
| v_φ cut to 8 km/s | pericentre 0.11 kpc | path to 315 Myr, apocentre 7.78 kpc shown |
| v_φ cut to 0.5 km/s | pericentre 22 pc | path to 309 Myr (about 3 × 88 Myr), apocentre 7.57 kpc shown |

Path times: 0.5–0.9 s.

## More multiple stars, black holes, and fewer names on the map (v132)

**New systems** (`SYS_DATA`, built by `sysBuild`). Each is a tree of pairs: every pair is a massless centre of mass carrying its two members on their Kepler orbit, and a member can itself be a pair. So a system can now have any number of stars, not just two or three.

| System | Members | Orbits | Source |
|---|---|---|---|
| Gaia BH1 | 9.27 M☉ black hole + G dwarf | 185.6 d, e 0.43 | El-Badry et al. 2023a; Nagarajan et al. 2024 |
| Gaia BH2 | 8.94 M☉ black hole + red giant | 1,277 d, e 0.52 | El-Badry et al. 2023b |
| Gaia BH3 | 32.7 M☉ black hole + metal-poor giant | 11.6 yr, e 0.73 | Gaia Collaboration, Panuzzo et al. 2024 |
| A0620-00 | 6.6 M☉ black hole + K dwarf (V616 Mon) | 7.75 h, circular | Cantrell et al. 2010; González Hernández & Casares 2010 |
| Cygnus X-1 | 21.2 M☉ black hole + O9.7 supergiant | 5.6 d | Miller-Jones et al. 2021; Gies et al. 2003 |
| V404 Cygni | 9 M☉ black hole + K giant | 6.47 d, circular | Khargharia et al. 2010; Miller-Jones et al. 2009 |
| Castor | Aa–Ab and Ba–Bb, round each other | 459 yr; 9.2 d; 2.9 d | Torres et al. 2022; Mason et al. 2017 (WDS 6th orbit catalogue) |
| Algol | Aa1–Aa2 (eclipsing) and C | 680 d; 2.87 d | Baron et al. 2012 |
| 40 Eridani | Keid (A) and B (white dwarf)–C | BC 230 yr; A–BC circular | Mason et al. 2017 |
| Luyten 726-8 | BL Ceti and UV Ceti | 26.4 yr | Kervella et al. 2016; Mason et al. 2017 |
| ξ Ursae Majoris | Aa–Ab and Ba–Bb | 59.9 yr; 1.83 yr; 3.98 d | Mason et al. 1995; Scardia et al. 2007 |
| Porrima (γ Vir) | two F0 stars | 169 yr, e 0.88 | Scardia et al. 2007 |
| Polaris | Aa (the Cepheid) and Ab | 29.4 yr | Evans et al. 2024 |
| ε Indi | A and Ba–Bb (brown dwarfs) | Ba–Bb 11.0 yr; A–B circular | Chen et al. 2022; Dieterich et al. 2018 |

Positions come from the catalogue row where one exists (Castor, Algol, 40 Eri, Luyten 726-8, ξ UMa, Porrima, Polaris, ε Ind, and Cygnus X-1, which is moved to Miller-Jones's distance). Otherwise they come from Gaia DR3 or VLBI astrometry and radial velocities (the Gaia black holes, A0620-00, V404 Cyg).

**Assumptions** (the hint says when one applies):
- The orientation on the sky (Ω) is unknown for the three X-ray binaries and for ξ UMa B; it is set to 0. V404 Cyg's phase is arbitrary.
- The outer orbits of 40 Eri A–BC and ε Ind A–B have not been measured. They are circular, through where the pair is seen today, in the plane of the sky.
- Left out: Castor C (YY Gem, 70″ away) and Polaris B.

**Black holes.**
- Each is a body like a star, with mass and no light. It is not drawn in the pilot's view, but it is marked when it is the target or frame, or within 1 pc. On the map it is a dark disc with a violet ring.
- A ship that comes within 2 r_s (`bhHit` in `satPull`; about 55 km for 9 M☉) is captured, as at Sgr A*: the clock stops and the readout says "lost inside the event horizon".
- `passLim`'s floor is 10⁻¹⁷ near a black hole, against 10⁻¹³ near a star. Without this, a dropped ship stepped over the black hole and was flung out at thousands of km/s.

**Start menu.**
- A new category, **Black holes**, holds Sgr A* (moved out of the top level; the keyboard numbers are unchanged) and the six black-hole binaries, each with its own small menu ("Both bodies", the black hole, the star). These systems are no longer in Stars.
- System rows and the launch button now count the members: "All four stars of Castor", "Both bodies of Gaia BH1".
- Starts round one star of a close pair are never inside that star, at least 1.5 radii out. Before, this placed Spica's and Algol's starts inside the star.

**Map names.**
- A star is named on the map only if it has a proper name; otherwise only as the target or frame (once clicked).
- The catalogue's "proper" names that are really catalogue numbers count as designations: Wolf 359, Ross 128, Lalande 21185, Lacaille 9352, Groombridge 1830, Kruger 60, Struve 2398, EZ Aqr, 82 G. Eri and the like (flag 8 in `build_stars.py`; 415 stars named). A binary's stars follow their system's row; 61 Cygni and 70 Oph are designations, Sirius is a name.
- Close stars of a multiple system now merge into one name up all the levels, as in the pilot's view (`mergedName`). For example, Castor's four stars and ξ UMa's four show as one name from far off.

**Performance.** Tick and frame times are unchanged: the neighbourhood start takes 9.0–9.5 s for 1,500 ticks at full warp in v131 and v132 alike, at 60 fps.

**Tests.**
- New: `blackholes_test.py`, covering the menus, orbits, distances, starts, capture and map names.
- `binaries_test.py` now counts 29 orbits.
- `run_tests.py` now fails a test that prints FAIL even if it exits with 0. Several older tests only print.
- `blackholes_test` is in the quick set.
- `engine_test`, `orb_test` and `warpcap_test` now start Sgr A* through `selectLP`, because it has moved into the Black holes menu.
- Full suite: 63/63 passed.

## The start menu's orbit for a star, zoom about the cursor, names on hover, Bayer names (v133)

**The start menu, a start round a star.** The menu's projected orbit is computed without the stars' pull, as before, since they only matter in flight. It used to follow the ship. Round a heavy body that meant the ship's speed round it was added to the body's own: 1,400 km/s round Cygnus X-1's black hole, or 900 km/s round Gaia BH1's. So the galactic orbit shown was wildly eccentric. Now:
- **Orange** is the body's own galactic orbit (`pathStartState`), from its system's centre of mass (`sysTopOf`). For Cygnus X-1 it is near circular, 6.9 to 8.9 kpc from the centre.
- **Cyan** is the ship's start orbit round the body: a circle in the galaxy's plane, drawn once it is over 1.5 px across.

In flight, the projected orbit is the ship's again, with the stars' pull.

**Zoom about the cursor** (`mapZoomAt`). The mouse wheel, and a pinch about the fingers' midpoint, keep the point under the cursor where it is, on the map in flight and in the start menu. Before, the map zoomed about its middle.

**Names on hover in flight** (`flightHitAt`). On the map, hovering over a cluster, dwarf, star, black hole, system or Lagrange point shows its name and kind (for a star, its spectral type), as in the start menu.

**Map names.**
- Stars with Bayer or Flamsteed designations are named again: τ Ceti, 61 Cygni, ε Indi, δ Pav and so on (530 stars). Many are bright.
- Only the minor catalogue stars are left unnamed until targeted: GJ/Gl, HIP, HD, Wolf, Ross, Lalande, Lacaille, Groombridge, Kruger, Struve, EZ Aqr, the Gould numbers (82 G. Eri).
- The black holes and their companions are always named.
- `build_stars.py` also fixes three Bayer names: Pi-11 UMa is π1 UMa, and Nu-22 Lup and Nu-22 CMa are ν2 Lup and ν2 CMa.

**Tests.** New: `map_hover_zoom_test.py`, in the quick set. The quick set passes 16/16, along with the menu, star, launch and Sgr A* tests.

## Stellar black holes up close, systems as targets, a plunging orbit round Sgr A*, position precision (v134)

**Starts round a stellar black hole: 500 r_s.** About 14,000 km out for Gaia BH1, at 3% of the speed of light, once round in ~9 s.
- Their lensing and shadow are now drawn. `bhLens` picks whichever black hole has the largest Einstein angle seen from the ship, Sgr A* or a stellar one, and the scale-free lens table serves both.
- Before, starts were 0.01 AU out (54,000 r_s), where nothing could be seen.
- The readouts and markers give km under 0.01 AU near a stellar black hole, and under 0.001 AU elsewhere. The hint gives the distance in Schwarzschild radii.

**Paczyński–Wiita pull for stellar black holes.** Their pull is M/(r − r_s)², as Sgr A*'s already was. This gives the innermost stable orbit (3 r_s), capture within 2 r_s, and the pericentre's advance close in. Starts are circular in this potential. Before, they were Newtonian point masses: no softening (that went in v128), but no relativistic precession either.

**Position precision (`integrate`).** 8 kpc from the centre, a double's last digit is ~55 km.
- **The bug.** Round a black hole a step is a fraction of a second, so each step moved the ship only a few of those digits. The axes' turn in a step (~10⁻¹⁶ of the position) was rounded away altogether, losing the frame's ΩR ≈ 300 km/s. A 500 r_s orbit came out at e ≈ 0.1.
- **The fix.** The drift and the turn are now added as one small displacement. The position keeps a low-order part (`xl`, `yl`, `zl`, compensated by Fast2Sum), so positions accumulate to ~32 digits.
- **Result.** The 500 r_s orbits hold to ~0.5% over ten orbits. The forces still use the high part, which is good to ~27 km. Every ship orbit benefits slightly.

**Targets.** Targeting any star of a binary or multiple targets its system's centre of mass (the outermost one), so relative velocities and closest approaches are the system's. This includes Proxima, whose system is α Centauri. A star's own frame is still chosen automatically, by its pull.

**Plunging orbit round Sgr A*** (the Black holes menu: "Sgr A*: plunging orbit"; `sgraEccState`).
- It starts at apocentre 2,000 AU out, about S2's, in the plane and prograde.
- Its speed comes from energy and angular momentum in the full potential, putting pericentre at 3 r_s (0.25 AU).
- Measured: pericentre 3.000 r_s, at 0.707 c, 7.6 years after the start (period ~15 yr).

**Tests.** `blackholes_test.py` adds checks for:
- the 500 r_s start kept to 3%;
- targeting a member star giving its system;
- the plunging orbit's pericentre and speed;
- no drawing errors after a capture (the lens is off within 2 r_s).

`stars_test` and `target_track_test` were updated for system targets; a member's own track is still tested by setting the target directly. Full suite: 64/64.

## Black-hole stalls, the plunging orbit's projection, Sgr A*'s menu, bodies' orbits in the menu, stars on the launch map (v135)

**Stalls round stellar black holes.** These could not be reproduced here, where frames are steady at ~30 fps in software rendering, the same as round Sgr A*. Two things that run every frame round a stellar black hole, and not round Sgr A*, were changed:
- **The lens table.** It was quantised in steps of 10⁻⁴ in ln D, so a 500 r_s orbit, swinging ~0.5% every few seconds, rebuilt it every frame, and the lensed sky with it. It is now quantised in steps of 3×10⁻³ (0.3%, invisible), so it rebuilds ~1/s.
- **`bhLens`.** It was asked ~7 times a frame and looked up the 6 black holes each time. It is now computed once a frame.

There is also a **frame-timing panel** (Shift+T). It lists the slowest frames of the last 30 s, with the time spent in tick, view, path, draw and readout, plus the gap since the previous frame and the steps taken. If a stall continues, it shows where the time goes.

**The plunging orbit's projection near pericentre.**
- **The bug.** Inside ~10 r_s the projected orbit shrank to ~30 min, so the apocentre was not shown.
- **The cause.** `galPeriod` integrated the averaged potential, Sgr A*'s Paczyński–Wiita term included, by trapezia. Near the hole on this orbit the binding energy is ~10⁻⁴ of the potential's depth, and the trapezia's error in that steep term made the orbit unbound, falling back to a circular period of minutes. Also, its grid only reached 1,000 r₀, while the apocentre is 2,000 AU, ~2,000 r₀ at 12 r_s.
- **The fix.** The hole's term is now exact and the rest still by trapezia, and the grid reaches 10⁶ r₀.
- **Result.** The period comes out at 15.0–15.5 yr from anywhere on the orbit, so the projection always reaches 2,000 AU.

**Sgr A*'s own small menu** (Black holes › Sgr A* ›): a circular orbit (30 r_s) and the plunging orbit. A click on Sgr A* on the map opens it.

**The start menu's orbits** (`menuObjK`, the menu's `ttReq`).
- **Which starts.** Every start round a body: a star, a multiple star, a cluster, a dwarf, and Earth's orbit (round the Sun).
- **Orange.** The body's own galactic orbit, as the simulation computes its track (`buildTTrack`). This includes a cluster's or dwarf's dynamical friction and the LMC's pull. It runs for 3 of its periods (the slider), from `galPeriod` of its state.
- **Cyan.** The ship's orbit round the body: a circle in the galaxy's plane.
- **Before.** The ship's own galactic orbit was shown instead. The ship's path itself is no longer computed in the menu then, only 16 points.

**Launch map.**
- **The Sun's marker.** It now picks *Orbiting the Sun*. The Solar neighbourhood start, 1 pc away, gets its own marker once the two are over 16 px apart.
- **Stars.** The stars are on the launch map, as in flight: from ~5 kpc across, named by the same rule, with names on hover.
- **Black holes.** The black holes' binaries are on the map at any zoom, in the menu and in flight.
- **Clicking a star.** A star alone is chosen, and the Stars list opens filtered to it. A multiple star or black-hole binary chooses the whole system and opens its small menu.
- **Priority.** A marker within 32 px wins only if no star, cluster or dwarf is nearer the cursor.

**Tests.**
- `blackholes_test.py`: Sgr A*'s small menu, and the projected orbit from 6 r_s reaching 2,000 AU (45.6 yr, 3 orbits).
- `map_hover_zoom_test.py`:
  - ω Cen's own orbit in the menu (540 Myr);
  - Cygnus X-1's from its track;
  - the Sun's marker → Earth's orbit;
  - a star picked from the zoomed-in launch map.

Full suite: 64/64.

## Safari's stalls round stellar black holes: far-off geometry cut before drawing (v136)

**What the timing panel showed.** The screenshot of the Shift+T panel from Safari showed each frame's own work at 22–27 ms. The stalls, 8–15 s, were in the gap *between* frames, where the browser draws what the page queued.

**The cause.**
- Zoomed in on Gaia BH1 (the map ~14,000 km across), the rest of the galaxy lies ~10¹⁵ px off the screen.
- Sgr A*'s horizon disc and its dashed 3 r_s circle were drawn whenever the zoom was high enough, wherever Sgr A* was. That made arcs with radii and centres up to ~10¹⁵ px, the dashed one ~10¹⁴ dashes long, in the main map and in the small map every frame.
- Chrome's canvas culls these. Safari strokes and dashes the whole curve.
- It was worst round Gaia BH1 because that is where the zoom is highest. In v133 and earlier the starts there were 0.01 AU out, ~100× less zoomed.

**The fix.**
- Sgr A*'s horizon is drawn only when it is on the screen.
- `guardCanvas` wraps the main canvas's `arc`, dashed `lineTo` and `fillText`. It applies only above 4,000 px, so the common case costs one comparison.
  - **An arc** wholly off the screen is dropped.
  - **One covering the whole screen** becomes a rectangle just beyond it: the same as a fill, unseen as a stroke.
  - **One whose edge crosses the screen** becomes the part of it near the screen, as a polyline, closed well inside it for a full circle so a fill is unchanged.
  - **Dashed segments** are clipped to the screen (Liang–Barsky).
  - **Text** far off the screen is dropped.
- The timing panel's columns are now separated, with a note on what "gap" means.

**Tests.**
- New: `canvas_guard_test.py` (quick set). Orbiting Gaia BH1's black hole, in the pilot's view and the map, no arc over 16,000 px in radius or centred over 10⁶ px off, and no dashed line far off the screen, reaches the canvas. Before this fix: arcs of 1.2×10¹⁵ px. Sgr A*'s horizon is still drawn at its own start.
- `blackholes_test` now records the map's names from the canvas's own `fillText`.

Full suite: 65/65.

## A close star's disc by its true outline (v137)

**The bug.** A resolved star (over 1.5 px in radius) was drawn as a circle of radius f·α round its centre's image. But the pilot's view is a rectilinear projection, which stretches everything away from the middle of the view.
- A star's cone (half-angle α) projects to an ellipse, with semi-axes f·sin α·cos α / (cos(θ+α)·cos(θ−α)) radially and f·sin α / √(cos(θ+α)·cos(θ−α)) across, at θ from the middle.
- Round Vega at its start (0.23 AU, α = 2.9°), looked at 38° off the middle, that is 58 × 46 px against a 36 px circle.
- So the stars just outside the circle but behind the star showed past it.

**The fix (`starDiscTrue`).**
- The star's edge is followed round: 96–256 directions on its cone.
- Each passes through the same mapping as every star, `relApparent`: the aberration and the black hole's lensing (its main image).
- Each is projected as the view projects everything. Directions behind the pilot's side plane go far off in their own direction, so a disc wrapping round the pilot still covers the right part of the screen.
- The disc is filled inside that outline exactly. Its shading (limb darkening) and bloom follow the ellipse fitted to the outline (its centre and first Fourier terms), and the glare is as before.
- A disc whose centre is behind the pilot but whose edge is in view is now drawn.
- The target or frame marker ring follows the fitted ellipse (`discFit`).
- One exception: when a black hole lies within the star's disc as seen, the star's image is a ring, not an outlined disc, so it is drawn as before.

**Tests.**
- New: `star_disc_test.py` (quick set). Round Vega, at 0° and 38° off the middle, the disc's axes match the projected cone's to 1% (36.0 × 36.0 px; 58.1 × 45.8 px).
- `sun_body_test` (the Sun's glare from Earth's orbit) passes with the glare as before.

Full suite: 66/66.

## Stars behind a black hole: both images and the Einstein ring (v138)

**Was the Cygnus X-1 brightening lensing?** No: it was glare. From the black-hole start, the supergiant (22 R☉ at 0.24 AU) is 51° across, a 31,000 K surface. It comes within 32° of the hole (its limb 7°) but never behind it. Lensing cannot brighten a resolved surface (surface brightness is kept), only move and stretch it. The flattening of its limb nearest the hole (~2° of bending) was real.

**What was missing: the second image and the ring.** Every point behind a black hole has two images:
- **the main one**, outside the Einstein ring, on its own side;
- **a second one**, inside the ring (just outside the shadow) on the far side.

A star's disc therefore has a main image and a thin crescent by the shadow. When the hole lies within the disc as seen, the two join into a ring, the Einstein ring.

**How (`starDiscTrue`).** Each point of the disc's edge, as before, goes through the main image (relApparent).
- Now, for a star behind the hole, it also goes through the second: the lens table's inverse at minus its angle from the hole (as `lensView` uses for the sky's stars), on the opposite side.
- **The hole outside the disc as seen:** two outlines, two images. The crescent is shaded as the disc is, by an ellipse fitted to its outline by its length and second moments (`fitOutline`; the points bunch along a lensed outline).
- **The hole inside the disc:** the main image's outline is the ring's outer edge and the second's its inner edge, filled even-odd. The glare and bloom are kept off the hole's side of the inner edge, with a soft inward fringe, so the shadow and the sky inside stay dark.
- Up to 512 points per outline near the hole.
- A star nearer than the hole is no longer passed through its lensing. Before, every disc's outline was.

A pixel-by-pixel ray trace round the hole was tried first. It got the crescent but undersampled thin rings (a dotted ring at 3.75 px per sample), so the outline method replaced it. The outline method is exact at any thinness and cheaper.

**Measured.**
- **Gaia BH1 star, lined up:** a ring 46–48 px (Einstein radius √(2 r_s/D) = 3.6°, 46 px).
- **3.4° off the line:** the main image outside, the second inside, on the far side.
- **Cygnus X-1's supergiant, lined up:** a ring with outer edge 347 px and inner edge 8 px. The second image of its limb 25° away is θ_E²/β ≈ 0.5° plus strong-field bending; the shadow is 4 px.
- **Cost:** drawing the stars takes 0.3–0.8 ms a frame (95th percentile).

**Tests.** New: `lensed_star_test.py` (quick set), covering the ring, the two images' sides, and the time. Full suite: 67/67.

## Black-hole starts lined up with their companions; the start menu's contours always shown (v139)

**Starts round a stellar black hole with a companion** (`starStartState`). The ship is 500 r_s out, as before, but now on an orbit whose plane holds the line from the hole to its companion. It starts a quarter of an orbit from the point opposite the companion, moving towards it. So once an orbit, first a quarter of an orbit in (2–8 s), the companion is right behind the hole as seen from the ship, and its light makes an Einstein ring round the shadow. The nose starts on the hole.
- **The plane:** that line plus the part of the Galactic pole across it, so the orbit is as near the Galactic plane's tilt as it can be. Before, the orbit was in the Galactic plane, and round Gaia BH1 the companion stayed 84–96° from the hole.
- **Measured at 1 s/s:** closest line-up 0.20° (Gaia BH1, its star 0.16° in radius), 0.04° (Gaia BH3) and 0.02° (Cygnus X-1). Each was reached at 0.250 orbits.
- The start's hint says so.

**The start menu's effective-potential contours.** They are now drawn whatever the flight's frame. Before, opening the menu mid-flight in a body's frame (a star, a cluster) left them off, since they were drawn only in the Milky Way's frames.

**Tests.**
- `lensed_star_test`: the line-up for Gaia BH1, BH3 and Cygnus X-1.
- `map_hover_zoom_test`: the contours in the menu over a flight in Cygnus X-1's frame. This check fails on v138.
- Full suite: 67/67.

## A star behind the pilot no longer fills the view; its light bent right round the hole (v140)

**The bug.** Looking at a black hole with the ship between it and its star (3/4 of an orbit on the v139 starts), the view flashed white.
- A star's outline points behind the pilot used to be put "far off, that way" on the screen.
- For a big disc behind the pilot (Cygnus X-1's supergiant, 51° across), or a small one crossing the side plane, those points could ring the whole screen, so the disc was drawn over everything.
- Measured on v139: A0620-00, mean screen brightness 249 of 255 at that point.

**The fix (`starDiscTrue`).**
- Each outline (main and second image) is now cut at the pilot's side plane, just in front of it, before it is projected. Sutherland–Hodgman on the loop of directions: the cut projects far out the right way, and directions behind are dropped.
- With nothing of the main image in front, it is not drawn, and neither is its glare or bloom.
- After v140, A0620-00 and Cygnus X-1 at that point measure mean brightness 18 and 15.

**What is real there.** The star's light bent right round the hole, ~180°, comes back to the pilot: its second image.
- When the point opposite the hole lies within the star's disc, this image is a thin ring hugging the shadow: 3.88 px against a ~3.7 px shadow at 500 r_s.
- It is drawn, with the shadow drawn again over its middle.
- It is as bright per area as the star's surface but very thin, so it is no flash.

**Tests.** `lensed_star_test`: between A0620-00 or Cygnus X-1 and its star, looking at the hole, the view is not filled, and the second image's ring is by the shadow. Full suite: 67/67.

## A close star's glare comes in smoothly at the edge of the view (v141)

**The bug.** Turning so that a close, bright star came into view, its glare appeared all at once when its disc reached the edge of the screen. Before v140 there was also a white flash as it crossed the pilot's side plane.
- The bloom was drawn in the projected ellipse's own space (five of its radii). Towards the edge of a wide view that ellipse is stretched ~1/cos², so the bloom spread across the screen.
- The bloom was drawn only once the disc's outline touched the screen, so it came on at once.

**The fix (`starDiscTrue`).** The glare sprite and the bloom are now drawn whenever the star is in front of the pilot, round the middle of its main image (`discCX`, `discCY`), whether or not its disc is on the screen.
- The bloom is a circle in the screen's own measure, 5 αf, with its stops at the same angles as before. It is not stretched with the disc.
- Both reach in from off the edge and grow smoothly. The disc itself is still drawn by its true, stretched outline.

**Measured.** Round Vega, the view turned so that Vega is 90° down to 3° off the middle. Its own contribution to the screen's mean brightness (drawn less not drawn, of 255):
- **v141:** 0 until 54°, then 0.04, 0.35, 2.0, 3.2, 3.4, … steady at 3.3.
- **v140:** +49 at 84°: the bloom of the hugely stretched ellipse filled the screen, a flash with the star well outside the view.
- **v139:** also +210 at 87°.

**Tests.** New: `glare_edge_test.py` (quick set). Nothing at 70° off and more, and no step over 4 between 3° steps. v140 and v139 fail it. Full suite: 68/68.

## A lensed star's glare no longer jumps as the hole crosses it (v142)

**The bug.** Orbiting a stellar black hole and looking at it, the star's glare and bloom jumped sideways as the hole passed in front of the middle of the star.
- The glare was centred on the lensed image of the disc's centre point.
- As the hole crosses that point, its image flips from one side of the Einstein ring to the other, so the whole glare jumped. The star's images themselves moved smoothly.

**The fix (`starDiscTrue`).** When the star is lensed close up, the glare and bloom are centred on the area-weighted middle of all its images (main plus second image; for a ring, outer outline less inner). Their size follows the images' total area, √(A/π), and is never less than the unlensed disc. Since surface brightness is kept under lensing, this is the middle of the light.

**Measured.** Cygnus X-1, the nose held on the hole, the star swept across behind it in 13 steps:
- **v142:** largest step of the light's middle between frames 2.4 px.
- **v141:** a jump of 42 px as the hole crossed the star's centre.

**Tests.** `lensed_star_test` now includes this sweep (under 6 px per step). v141 fails it. Full suite: 68/68.

## A star's edge stays smooth as a black hole crosses it; black-hole symbols on the map (v143)

**The bug.** Orbiting Cygnus X-1 and looking at the hole, the star's image was jagged (long straight edges) as the hole crossed the limb.
- The edge was followed at up to 512 evenly spaced points.
- The few points nearest the hole are spread round the Einstein ring, so the image there was a handful of long straight segments.
- Right on the limb, the image of the edge point nearest the hole sweeps half-way round the ring over a tiny stretch of the edge.

**The fix (`starDiscTrue`).** Near the hole, each step of the edge is halved wherever its image (main or second) is over 2 px long on the screen, as finely as needed. Steps wholly off one side of the screen are left alone. The total is capped at 4,096 points (about 1,200 used at Cygnus X-1).

**Measured.** With the hole at 0.97, 1.00 and 1.03 of the star's radius from its centre, the longest outline step on the screen is:
- **v143:** 2.0 px.
- **v142:** 8–17 px, and far more in the real view.

The star drawing still takes 2.4 ms (median).

**Map.**
- Every stellar black hole now has its own symbol: a dark disc, ringed in violet, with a dot at its middle. It is drawn after the stars.
- Before, the hole's dark disc covered whichever of its binary's stars was drawn first, so Cygnus X-1 (its star listed first) showed an empty ring while the others showed their companion's dot inside.
- Sgr A* now uses the same symbol, larger, with its symbol and label in the black holes' violet instead of the Lagrange points' pink. It is shown whether or not the Lagrange points are, and has no Lagrange tick in the side view.

**Tests.** `lensed_star_test` adds the hole on the limb (no outline step over 8 px). v142 fails it. Full suite: 68/68.

## The S stars round Sgr A* (v144)

**What's new.** The 46 S stars with measured orbits are now bodies, each going round Sgr A* on its orbit.

**Sources.**
- Gillessen et al. (2017, ApJ 837, 30), Table 3.
- S2, S29, S38 and S55 from GRAVITY Collaboration (2022, A&A 657, L12).
- S62 and S4711–S4716 from Peißker et al. (2020, ApJ 899, 50; 2022, ApJ 933, 49). Their orbits are disputed, which their hints say.
- S111 is unbound and left out.

**How they move (`SST_DATA`, `sstAt`).**
- Each is a Kepler orbit round Sgr A*, placed in the galaxy from its measured orientation on the sky (the visual-binary convention, z away from us). The periods follow from each a and the app's 4.3 million solar masses.
- The pericentre turns at general relativity's rate, 3π r_s / (a(1 − e²)) per orbit: 12.2′ for S2 (GRAVITY 2020 measured 12.1′).
- Epochs are as seen from Earth now.
- **Check:** S2's radial velocity runs from +3,980 to −1,880 km/s through its 2018 pericentre, as measured.

**What they're like.** Brightness, colour, mass and size are estimated from each star's K magnitude:
- A_K = 2.46 and a distance modulus of 14.59.
- Early types are scaled from S2's measured values (Habibi et al. 2017).
- Late types are treated as K–M giants.

**Gravity.** They pull on the ship. Near Sgr A*, each is checked every step within its reach, where its pull is over 1/1000 of Sgr A*'s. A shell test (pericentre to apocentre) rules most out cheaply. They also take part in choosing the frame.

**Lensing.** A star just behind a hole is bent less than one at infinity: its Einstein angle is smaller by √(D_ls/D_s). `relApparent` and the star-disc images now scale the lens table by this. Distant stars are unchanged.

**Starts (Sgr A*'s menu).**
- Round any S star: a circular orbit at most 20 stellar radii out and within 0.15 of its Hill sphere at pericentre. For S2 that's 0.18 AU, once round in 7.7 days.
- "On S2's orbit": where S2 will be half a year before its 2034 pericentre.

**Map.** Zoomed in on Sgr A* (from about 3×10⁵ px per kpc), the S stars and their orbits are drawn.

**Finding: the ship's Sgr A* turns orbits two-thirds as much as GR.** The ship feels Sgr A* through the Paczyński–Wiita potential. An S2-like orbit in it turns 8.05′ per orbit, two-thirds of GR's 12.2′. The galaxy's own mass adds nothing measurable. The potential still gives the right innermost stable orbit (3 r_s) and capture radius. I haven't changed this.

**Tests.** New: `sstars_test.py` (quick set), with 12 checks:
- S2's radial-velocity curve, pericentre, period and precession;
- the Paczyński–Wiita 8.05′ figure;
- the menu;
- a ship round S2 held at 0.18 AU for an orbit;
- the S stars in the pilot's view, the lens scaling and the map.

Separately, a ship round S2 stays bound at 0.177–0.187 AU through S2's 2034 pericentre (9 years flown). Full suite: 69/69 (`glare_edge_test` now lets the sky settle for 4 s first: its 87-degree reading caught a background sky update).

## Black holes' gravity as general relativity's; orbit lines in multiple systems; contours in every frame (v145)

**Gravity near black holes.** Sgr A* and the stellar black holes now follow the generalised Newtonian law of Tejeda & Rosswog (2013, MNRAS 433, 1930, eq. A.5), in place of Paczyński–Wiita:

a = −GM x (1 − r_s/r)²/r³ + r_s (x·v) v / (r²(r − r_s)) − 1.5 r_s |x×v|² x / r⁵

Here v is the velocity relative to the hole, and time is the hole's coordinate time (as seen from far away). Its conserved energy and angular momentum give u″ + u − 1.5 r_s u² = GM/h², which is exactly Schwarzschild's orbit equation. So:
- orbits turn as general relativity predicts;
- the innermost stable orbit is at 3 r_s and the marginally bound one at 2 r_s;
- close passes zoom and whirl.

**How it's built.**
- **The position term** is in `gravMW` (Sgr A*) and `satPull` (the stellar holes).
- **The velocity terms** (`bhVelTerm`) are in the ship's kicks. The first half-kick is solved for its end velocity in three passes and the second is explicit, which keeps the step time-symmetric.
- **Which holes:** Sgr A* within 10⁷ r_s, and the stellar holes that `satShipAcc` finds within reach (it now records them).
- **Capture** happens inside 1.5 r_s (the photon sphere), where anything can only fall in. In coordinate time the horizon itself is never quite reached.

**Starts and estimates updated to the law.**
- Circular speeds: (r − 1.5 r_s) φ̇² = g_r.
- The plunging orbit's speed, from the law's conserved quantities.
- The orbital-period estimate (`galPeriod`): the law's radial speed, with the hole's pull separated out exactly.
- The pilot's speed and clock now come from the exact Schwarzschild expressions.

**Measured, with the app's own integrator.**
- **S2-like orbit:** turns 12.23′ per orbit at both step sizes (Paczyński–Wiita gave 8.05′; GR's leading term is 12.21′).
- **Circular orbits:** 30 r_s keeps its radius to 10⁻⁵. A slightly nudged orbit at 3.2 r_s stays; at 2.9 r_s it falls in within 4 orbits.
- **The plunging orbit:** pericentre 3.000 r_s, whirling 160° round on each pass. Pericentre speed is 0.47 c in coordinates and 0.58 c to an observer at rest (Paczyński–Wiita gave 0.71 c).
- **Gaia BH1 at 500 r_s:** kept within 0.4% for two orbits.
- **Cost:** ticks near the holes are unchanged within noise (Sgr A* 30 r_s: 2.46 → 2.38 ms; plunging: 1.00 → 1.09; Gaia BH1: 3.38 → 3.15).

**Map.**
- The orbits within binaries and triples are now drawn as thin lines, as the S stars' are: each member's ellipse round its pair's centre of mass (`drawBinOrbits`).
- The effective-potential contours are drawn in every frame, not only Sgr A*'s and the bar's. Their segments are cut to a box round the screen, because zoomed in on a star a coarse grid's segment can run to ~10⁸ px.

**Tests.** New: `gn_test.py` (quick set). Updated:
- `blackholes_test`: the plunging orbit's pericentre speed is now 0.47 c (coordinate).
- `sstars_test`: the app's own S2-like orbit is now 12.2′, not Paczyński–Wiita's 8.05′.

Full suite: 69/70. `target_test` failed only under the full suite's load: it read the projected orbit after a fixed 2.5 s, before the background thread had recorded the target. It now waits for that, and passes 11/11.

## Sgr A*'s shadow close in; patched projected orbits round stars (v146)

**The shadow bug.** On the plunging orbit, 77 s before the 3 r_s pericentre (0.575 c to an observer at rest there), turning the view in the plane made the shadow jump to a disc far too big, with stars inside it, then vanish.
- `drawBHShadow` traced the shadow's edge through the aberration. If any edge point was behind the pilot, it fell back to a disc of a rough size round the shadow's moved centre, and drew nothing if that centre was behind.
- Close in, the shadow is ~80° across, so it nearly always straddles the pilot's side plane.

**The fix.**
- The edge (180 points) is cut at the side plane before projection, as the star discs' outlines are (v140), then filled.
- Whether the polygon or the rest of the screen is the shadow is decided by whether the view's centre, traced back to rest (`relSource`), lies within the shadow's cone.
- The aberration's direction now uses the velocity as an observer at rest there sees it (radial part scaled by 1/f, the rest by 1/√f), matching the speed (v145).
- **Measured** (5° steps): the shadow's share of the screen changes smoothly, with no step over 0.05. It is present from −20° to 140° off prograde, as aberration of the 45° shadow predicts for this view.

**Patched projected orbits (stars only, in the Galactic frames).**
- **Why:** round a star, every loop was stepped through, so the projected orbit's point budget ran out after a few years. The result was a short, jagged stub, and an escape burn's Galactic orbit was never shown.
- **How (`patchStep`):** while the ship is well bound to a star, its orbit round that star is treated as a Kepler ellipse carried along the star's own Galactic track. The projected orbit steps at the Galaxy's own pace, and each point is drawn at the star (at Galactic scale the loops are under a pixel).
- **Well bound means:**
  - the Galaxy's tide and other stars' and clusters' tides at apocentre are under 1/1000 of the star's pull;
  - in a binary, either the apocentre is under 0.15 of the pair's closest approach (round one star), or the pericentre is over 4 times their widest separation (round both, using the pair's total mass).
- **Exclusions:** black holes, S stars and triples are excluded, as are clusters and dwarfs (by your choice: there the ship's path does differ).
- **Hand-over:** a burn, an encounter or any failed condition hands back to full integration at once.
- **Cost:** the star schedule runs from the host's own position, or its system's centre of mass, so the ship's swings round its orbit don't read as jumps. That brings a point to 0.07 ms.
- **Measured:**
  - In Earth's orbit or round Sirius A, the Sgr A* frame now shows ~3 Galactic orbits (658 Myr, 7.7–10.2 kpc). Before, it showed under 600 years.
  - The orbital readout gives the Galactic pericentre and apocentre (7.87 and 10.19 kpc round Sirius A).
  - The first request takes ~5 s (the stars' Galactic tracks computed); later ones take 0.2–0.4 s.
  - Over 100 orbits round the Sun, the patched radius matches the full integration to 5×10⁻⁷ AU. The full integration itself drifts ~0.1 rad in phase at 314 steps an orbit; the patch is Kepler's exact ellipse.
  - A 60 km/s burn a year on frees the ship, and its 300 Myr Galactic orbit is followed.

**Tests.** New: `shadow_test.py` and `patch_test.py` (quick set). Full suite: 72/72.

## S-star and lensed-star fixes; side view; the (L_z, E) panel; Find (v147)

**The S stars jumped round Sgr A*'s pericentre.**
- **Cause:** v144's near-source lensing took D_ls as the source's distance beyond the hole along the line of sight. That is zero or less at right angles to the hole, so a star crossing 90° from it switched between unlensed and fully lensed, jumping 10–45° (23 S stars in the 5 minutes round pericentre).
- **Fix:** D_ls is now the source's own distance from the hole, |s − h|, which is smooth in every direction. For sources much further than the hole, s ≈ 1, as at infinity.
- **Result:** the largest step of any S star's image between ticks is 0.56°.

**Cygnus X-1's star brightened and whitened as the hole came over it.**
- **Cause 1:** v142 centred and sized the glare and bloom on the lensed images' area in screen pixels, and only once the hole was near. A 50°-wide disc's projected area is stretched, so the bloom jumped from 268 to 455 px and the mean screen brightness from 45 to 101.
- **Fix 1:** both now come from the images' solid angle on the sky (van Oosterom–Strackee triangles; ring = outer − inner; second image added), at every distance. The bloom holds at 274–279 px, and the brightness rises smoothly (no step over 8 per 0.1 star radii) as the disc comes into view.
- **Cause 2:** a ring was shaded by a separate gradient with no white middle.
- **Fix 2:** a lensed star's images are now shaded cell by cell (up to 48×48, at least 4 px). Each line of sight is traced back through the aberration (`relSource`) and the lens (`bhBend`) to the point on the star it shows, then given the plain disc's limb darkening (`discPixShade`). The ring shows the star's white middle and blue limb, continuously across the limb.
- **Cost:** drawing the stars round Cygnus X-1 takes 3.4–3.8 ms median (95th percentile 4.3–6.3 ms), within the test's budget.

**Side view.** It now has the top-down inset's dark background. The Galaxy's edge-on glow is no longer drawn.

**The (L_z, E) panel** (Display: "Energy–angular momentum panel", on by default).
- **Quantities:** E = |u|²/2 + Φ(x) (inertial velocity; the Galaxy's full potential, bar and Sgr A* included) and L_z = x u_y − y u_x, in (km/s)² and kpc km/s, on linear axes.
- **What it shows:**
  - the circular orbits' curve (from the potential averaged round the axis), both senses, with the region below it shaded;
  - the 180 clusters and 55 dwarfs;
  - the Jacobi line, slope Ω_p, through the ship;
  - the ship's triangle, pointing as a burn along the nose moves it (ΔL_z = (x × n)_z, ΔE = u·n);
  - the projected orbit (the one without a planned burn dashed, the burn a blue dot).
- **The projected orbit now carries velocities** (inertial, in the bar's axes; for patched stretches, the host star's).
- **Using it:**
  - a small inset under the side view; tap it for the large panel;
  - the wheel or a pinch zooms, a drag pans, a double tap or "fit" refits;
  - tap a cluster or dwarf to target it; ✕, Esc or a tap outside closes it.
- **Fitting:** to the inner Galaxy's clusters up to Sagittarius's energy, the ship, its orbit and the target.

**Find** (a new top button, or L or Ctrl+F; / stays the time warp's 1×).
- **What's listed:** every object, in categories (stars, black holes including Sgr A* and the S stars, clusters, dwarfs, Lagrange points, streams), searched by name (a system's stars by its name too), nearest first or by name, with type and distance.
- **Actions:**
  - a pick targets it: a binary's star targets its system; a stream targets its live particle nearest the ship; Sgr A* sets its frame;
  - "frame" makes it the reference frame;
  - "centre" centres the map on it.
- **Time runs on** while it's open.

**Tests.**
- New: `elz_find_test.py` (quick set).
- `shadow_test`: the S stars' images through pericentre.
- `lensed_star_test`: the hole over Cygnus X-1's limb and in (bloom, brightness, white middle).
- `target_test`: the new Display toggle.

Full suite: 73/73.

## (L_z, E) panel corrections; layout; Find window and factfiles; Restart flight; SAS default (v148)

**The (L_z, E) panel.**
- **Burn direction:** the ship's triangle now points along the change a burn along the nose makes, to second order (ΔE = u·n Δv + ½Δv²), so it turns smoothly; a burn straight north raises E without changing L_z. The triangle is larger.
- **The planned burn:** a cyan line joins the orbit before the burn to the orbit after it (the blue dot stays).
- **Axisymmetrised energy:** E uses the Galaxy's potential averaged round its axis (a table in ln R × asinh(z / 50 pc), 16 azimuths) plus Sgr A*'s −GM/r. Nothing then lies below the circular orbits' curve.
- **Bound to a star or black hole:** the ship (and its projected orbit) is shown at that object's outermost system's (L_z, E), not at its own, whose loops round the body would be huge.
- **Display:** centred on L_z = 0 by default; the z of L_z is a subscript; the tick labels no longer overlap the axis titles.

**Layout.** The minimap, side view and (L_z, E) inset are now as wide as the orbit readout (as far as the screen's height allows). The manoeuvre planner opens to their right, next to the orbit information.

**Find.**
- **Window:** a window in the middle of the screen, with the categories on one line (scrolling sideways on narrow screens).
- **Multiple systems:** a system is one row (searching for one of its stars finds it, "with …"); it opens its own list, as in the launch menu: the centre of mass first (chosen by default), then each pair and star.
- **Factfile:** choosing a row shows its factfile beside the list (on phones, in its place, with a back button):
  - properties: stars' mass, radius, luminosity, spectral type, M_V and B−V; black holes' mass and Schwarzschild radius; clusters' mass, scale radius, tidal radius (Jacobi, estimated where it is now), M_V, [Fe/H], age, dispersion; dwarfs' mass, stellar mass, radii; Lagrange points' kind and stability; streams' luminosity and progenitor. Estimated values are marked "est.";
  - the orbit in its system (period, semi-major axis, eccentricity, inclination; a member's own orbit round the centre of mass), or an S star's orbit round Sgr A*;
  - the Galactic orbit: pericentre, apocentre, eccentricity, greatest |z|, radial and azimuthal periods, E and L_z, with a thumbnail from above (turned as the map) and edge-on. It is integrated on a background thread of its own in the Galaxy's potential, the bar turning steadily, until 8 pericentres or 14 Gyr, and cached.
- **Buttons:** Target, Frame and Centre map. Browsing no longer changes the target. Target on a star of a system targets that star itself.

**Launch menu.** The card on the map now shows the chosen start's factfile (no thumbnail), ending with the description of the starting orbit.

**Tapping a multiple system's star** (pilot's view or map) targets that star itself when it is resolved from its companion (12 px or more apart on screen); otherwise the smallest pair holding it that is resolved, or the whole system.

**Restart flight.** The reset button has left the top bar. The launch menu has "Restart flight" next to "Resume flight": it starts the flight again from its own start.

**SAS default.** Starting in orbit round anything (Earth's orbit round the Sun, Sgr A*, a star, a cluster or a dwarf), the SAS now holds the nose on that object ("centre"). The Solar neighbourhood start keeps its orientation towards the Galactic centre.

**Fixes found on the way.**
- The axisymmetrised potential's table read the main thread's bar-length variable, which the background threads don't have, so the projected-orbit thread stopped and every orbit was computed on the main thread, without the target's or frame's recorded positions. It no longer needs it.
- With the SAS now on from the start, a relaunch took the previous flight's time per tick for a warp change and set the ship spinning. A launch now starts the SAS's record of the time per tick afresh.

**Tests.** New `v148_test` (restart, SAS default, burn direction, layout, Find's window, system lists, factfile, member targeting, Galactic orbit, tap resolution, launch card). `elz_find_test` updated for the new Find; the tests that pressed the reset button now call `restartFlight()`.

## Fixed map axes; coordinate button; factfile orbits from the game; thumbnails for everything; planner near Sgr A* (v149)

**Map axes.**
- **Sun on the left:** the map is drawn with +x to the left and +y up. The Sun starts on the left of the centre, and the Galaxy turns clockwise as seen from its north pole, as in the usual face-on pictures. The game's own coordinates are unchanged: they are a mirror image of astropy's (a left-handed set, with v_φ positive in the direction of rotation), with the Sun at x = +8.2 kpc. The Sun's peculiar velocity was checked against this: U towards the centre, V with rotation, W north.
- **Sgr A* frame:** the axes are fixed in space, with x through the Sun's position today, whatever frames you have switched through. Before, the map's angle was restarted at each switch to the bar frame and back.
- **Bar frame:** the bar always lies along x.
- **Object frames:** fixed axes, the same as the Sgr A* frame's.
- **Launch menu:** always shows the Sgr A* frame's axes.
- **Everywhere else:** the side view, minimap and factfile thumbnails follow.

**Coordinates.**
- **New button** next to Frame (with Manoeuvre above both): it cycles the orbital data through cylindrical (R, φ, z), spherical (r, θ from the north pole, φ) and Cartesian (x, y, z), with the velocities alongside. The choice is remembered.
- **Readout order:** the fourth row is now r | |v| (R | |v| in spherical).
- **Fixed widths:** the readout's columns have a fixed width that fits the widest value, so the panel, and the insets above it, no longer change width. The Frame and coordinate buttons are also fixed; long frame names are cut short and shown in full on hover.

**Factfile.**
- **Galactic orbit:** the object's own track in the game's satellite calculation, from the current time with the current settings: the bar as set and slowing, dynamical friction, the LMC, a cluster's host dwarf. It runs on its own background thread for 2 Gyr or 8 pericentres. It shows the next pericentre and apocentre with the time to each, the greatest |z| and the average radial and azimuthal periods; eccentricity has gone. The result is recalculated after the object passes the next apsis, or when the settings change.
- **Thumbnails** for every object, drawn as the map is (from above, +x to the left, and edge-on):
  - Galactic orbits fade into the future;
  - an S star shows its orbit round Sgr A*, and Sgr A* shows all of the S stars' orbits;
  - a Lagrange point shows its circle round the centre;
  - a stream shows its progenitor's orbit, or its stars where the progenitor has dissolved.
- **Multiple systems** get their own orbits, face-on, one panel per level (α Centauri: Proxima round A+B, then A and B), with each member's current position marked.
- **Find:** the window is wider, and the categories fit on one line (two on narrow screens) without scrolling sideways. The S stars are now among the stars. The note under the thumbnail has gone.
- **Launch menu card:** the heading no longer repeats the distance. "Your starting orbit" is now short: radius, speed, period and eccentricity (or pericentre and apocentre), with a warning where one matters.

**(L_z, E) panel.**
- **Burn line:** the cyan line now joins the ship's current point to the orbit after the burn when the burn is now. Before, a burn at the projected orbit's first point drew nothing.
- **Arrow fix:** the ship's arrow took the planned burn's km/s as the game's velocity units (245 times too large), so with a burn planned it pointed almost straight up.

**Planner near Sgr A\*.** From 0.2 pc down to 5 Schwarzschild radii, a change to the burn took 11 s to show, and one sending the ship into the hole took 4 minutes. Now they take 2–2.5 s and 0.5 s. Accuracy is unchanged:
- **The orbit's period** is now the longer of the radial period and the shorter of the azimuthal period and a circular orbit's at the current radius. Before, it was the longer of the radial period and the circular one. Near Sgr A* the azimuthal period equals the radial one, while from the apocentre of an eccentric orbit the circular period is 2.8 times longer, so the projected orbit after a burn there ran to about 8 orbits, not 3. In the Galaxy's disc, where orbits turn less than once per radial period, nothing changes.
- **Capture:** a projected orbit that falls into a black hole now ends there. Before, it went on in tiny steps to the buffer's end (100,000 points).
- **S stars:** each S star's reach test first rules the ship out using where the star was when last placed, plus its fastest possible movement since. That avoids solving Kepler's equation for every S star at every step. The answers are the same.

**Background threads.** A factfile's orbit now waits while the projected orbit is being calculated, since on two cores the two calculations only slow each other down.

**Tests.** New `v149_test`. `v148_test`, `stars_test`, `sgra_test` and `target_test` were updated for the factfile's new fields, the launch card and the map's new orientation.

## Orbit analysis window; smoother projected orbits; markers hidden behind stars; no Esc (v150)

**Projected orbits.**
- **Full buffer:** a projected orbit always gets the whole point buffer. After a burn to a 7 r_s pericentre round Sgr A*, the orbit used to stop just after the pericentre, so no pericentre, apocentre or close approach was shown. Now the whole orbit is shown, out to the apocentre again.
- **Smooth growth:** the orbit is computed 30% further ahead than it is shown and revealed as the ship goes, so it grows steadily instead of jumping each time it is recalculated.
- **Faster responses:** the calculation runs in short slices on its background thread. A newer request (a changed burn) drops the old one between slices instead of waiting behind it, and a first look is posted after 0.3 s. After a burst of quick changes, the last answer arrives about one calculation later. The first projected orbit at start-up appears in about 2 s.

**Map at high warp.** The Sun, the stars and the black holes now follow their own orbits on the map. At 10 Myr/s they used to run outwards along a tangent and snap back whenever something refreshed them.

**Orbit analysis window** (tap the E–L_z panel, or press Y). It replaces the large E–L_z panel and has four views of the ship's orbit and projected orbit, beside the clusters, dwarfs and the Sun:
- **E–L_z.**
- **Surface of section:**
  - **Bar frame:** crossings of x = 0 in a steadily rotating bar at today's pattern speed, without the LMC. It shows the current orbit's character, so corotating orbits trapped round L4 and L5 appear as islands.
  - **Other frames:** (R, v_R) at z = 0 in the axisymmetric part of the potential.
- **Frequency map:** (Ω_φ − Ω_p)/Ω_R against Ω_z/Ω_R, with the main resonances drawn as lines. Frequencies come from a windowed Fourier analysis of the orbit.
- **Action diamond:** J_φ/J_tot against (J_z − J_R)/J_tot, using the Stäckel fudge (Kepler close to Sgr A*). An inset shows J_R, J_z and L_z along the projected orbit.

For the Sun: Ω_R 36, Ω_φ 24, Ω_z 65 km/s/kpc; J_R 5.9, J_z 0.38 kpc km/s. It closes with its ✕ (as Find's) or Y.

**E–L_z panel.**
- **Inset:** no inner margin, and a larger label (as is the side view's).
- **Steady view:** refitted only when the ship's point or its projected orbit leaves the inner 85% of the panel, so it no longer jiggles as the clusters move.
- **Near Sgr A\*:** the view zooms out only a little below the deepest cluster. A ship deeper than that is shown by an arrow at the bottom.
- **The Sun** is marked in every space.

**Settings** open in a centred window in Find's style.

**Factfile thumbnails.** They now keep clear of a scrollbar, labels near the edge flip inwards (Proxima's name), and the Galactic orbit is zoomed out a little so its label strip stays clear of the orbit.

**Pilot's view markers.**
- **Hidden behind stars:** an object's marker is hidden, and cannot be tapped, while the object lies behind a resolved star's disc.
- **Black holes:** a black hole's shadow hides markers in the same way. An object behind the hole that is doing the lensing is marked at its main image, outside the Einstein ring, so it stays visible.

**Solar units.** M☉, R☉ and L☉ are written with ☉ as a subscript everywhere.

**Keys.** Esc is no longer used anywhere.
- **Windows:** close with their ✕.
- **Find:** L or Ctrl+F toggles it.
- **New keys:** Y opens and closes the orbit analysis window; R cycles the coordinates.
- **Menu:** M opens the menu in flight and, pressed again in the menu, resumes the flight. Backspace goes back from a launch list (when you are not typing).
- **Tooltip fix:** the Manoeuvre button's tooltip now says K.

**Help.** New entries cover the orbit analysis window, the coordinate button, Find's factfiles, the fixed map axes, the hidden markers and the keys.

**Tests.**
- **New:** `v150_test` covers the keys, the settings window, the analysis window's data, the steady E–L_z view and its arrow, the map's stars at 10 Myr/s, the smooth reveal, marker occlusion (behind the Sun, and behind Gaia BH1), the ☉ subscript, a burn to 7 r_s, and rapid changes.
- **Updated:** `elz_find_test`, `start_menu_test`, `v148_test` and `v149_test` no longer press Esc. `lensed_star_test`'s drawing-time limits now allow for a busy machine. `blackholes_test` and `target_track_test` measure the part of the projected orbit or track that is shown (30% more is computed ahead). `v148_test` waits for the factfile's orbit itself. Full suite: 76/76.

## Faster, longer orbit analysis; streams in the analysis window; ten new streams; bound E–L_z for clusters and dwarfs (v151)

**Projected orbit at high warp.**
- **No early result on refills:** a mid-flight refill no longer shows the quick early result, which was shorter than the orbit on screen and made it shrink back until the full one arrived. The early result is still used at the start and after a burn change.
- **Smooth end:** the shown end now moves smoothly. Each refill's length comes from its own period estimate, which differs a little each time, so the end used to jump by tens of Myr. It now moves towards its new place at no more than twice the rate time passes.

**Launch menu.** The Lagrange points are now described by the bar's ends rather than by screen direction, which no longer matches the flipped map:
- L1: near end of the bar
- L2: far end of the bar
- L4: 90° ahead of the near end
- L5: 90° behind the near end

**E–L_z when bound to a cluster or dwarf.** The ship's point, and its projected orbit's track, are now the object's own when the ship is bound to it. Before, this applied only to stars and black holes, so inside a cluster the ship's point looped round with each orbit. Bound means:
- negative energy in the object's own extended potential (Plummer for clusters, truncated Hernquist for dwarfs);
- inside its tidal (Jacobi) radius, against the Galaxy and any host dwarf.

The LMC is always a candidate. If the ship is bound to several, the innermost (the smallest radius) is used.

**Orbit analysis: frequencies.**
- **Run length:** each orbit is integrated in the steady bar for at least 10 Gyr and 50 radial periods. If the first and second halves' frequencies differ by more than 1%, the orbit is run again four times as long and that result is used.
- **Ω_φ:** now the azimuth's mean rate, weighted by a smooth (Hann) window. That is the orbit's true mean rate whatever it does. Before, the strongest spectral line was taken; for a large libration, like NGC 104's, the side lines are stronger, so it was 4–6 km/s/kpc off. NGC 104 now sits on the corotation line ((Ω_φ − Ω_p)/Ω_R ≈ 10⁻⁵). Ω_R and Ω_z still come from the windowed Fourier analysis.
- **Integrator:** fourth order (Yoshida's composition, three forces a step), with steps 0.1 of the local dynamical time. The bar's angle is carried by rotation rather than a sine and cosine per force evaluation. In practice the step is mostly limited by the sampling, so this gives accuracy rather than speed.
- **Background threads:** a pool of up to six, one fewer than the machine's cores, each taking one object at a time.
- **Never wiped:** an object keeps its values until new ones arrive. Objects are refreshed in turn when the settings change, when the pattern speed moves by 0.5% (the bar slows), or 200 Myr on. Each object is placed against the pattern speed its frequencies were found in.
- **Computed beforehand:** values for the default settings at t = 0 ship with the page (`AN_PRE`, made by `scripts/build_an_pre.py`; rerun it when the potential or the objects change), so the window fills at once. Results for other settings are cached on the device.
- **No force grid:** I left out the stored force grid. The model's force already comes from 2D tables (the axisymmetric part and the bar's harmonics), so a 3D grid would cost about the same per evaluation.

**Orbit analysis: the window.**
- **Text:** the page's own font (Courier), with proper subscripts (Ω_R, J_tot, v_y) in every title, label and readout.
- **E–L_z:** the clusters' and dwarfs' points are recomputed every frame. Before, they were updated every 300 ms, so they jumped at high warp.
- **Actions:** computed on the page thread, a few dozen objects a frame, so they follow the objects as they move. The inset showing actions along the projected orbit, and its background calculation, are removed.
- **Surface-of-section limit:**
  - computed once per integration, from that integration's own energy;
  - its turning points found exactly (bisection), with points packed towards them so the curve stays smooth;
  - drawn in separate pieces where the reachable region splits (near corotation);
  - it's the limit with no vertical motion, so a 3D orbit's crossings fall inside it.
- **Streams:** up to 300 stars a stream in E–L_z and 40 in the actions, refreshed continuously. Each stream gathers into a clump or a short line there.
- **Linked highlighting:** pointing at (or tapping) an object or a stream picks it out in every panel. An object gets a white ring and its name; a stream is shown brighter, with the others fainter.

**Ten new streams** (19 in all), built with `scripts/streams/build_streams.py` in the game's own forces. Tracks are from galstreams (Mateu 2023).

| Stream | Kind | Track source | Median offset from the track |
|---|---|---|---|
| Fimbulthul | ω Cen tails | Ibata et al. 2021 | 0.9° |
| Gjöll | NGC 3201 tails | Palau & Miralda-Escudé 2021 | 0.6° |
| Fjörm | M68 tails | Palau & Miralda-Escudé 2019 | 0.6° (distances 26% further than the track's) |
| M5 tails | cluster tails | Ibata et al. 2021 | 0.5° |
| M92 tails | cluster tails | Ibata et al. 2021 | 0.35° |
| Tucana III | dwarf stream | Shipp et al. 2019 | 0.06° |
| Ophiuchus | dissolved cluster | Caldwell et al. 2020 | 0.26° |
| C-19 | dissolved cluster | Martin et al. 2022 | 0.7° |
| Cetus–Palca | dissolved dwarf | Thomas & Battaglia 2022 | 0.55° (distances 17% nearer) |
| LMS-1 | dissolved dwarf | Malhan et al. 2021 | 0.27° |

- **Release times:** M92's tails are released over 0.6 Gyr and Tucana III's over 0.5 Gyr; Fimbulthul's and M5's over 1.5 Gyr. Released earlier, they spread round the whole orbit.
- **Fitting the dwarf streams:** Cetus–Palca's and LMS-1's anchor points and masses were chosen from a small grid of trial runs.
- **Kept as they were:** the existing nine streams' data are unchanged.

**Tests.**
- **New:** `v151_test` covers:
  - the launch labels;
  - the 19 streams;
  - subscripts;
  - bound E–L_z for NGC 104 and Fornax;
  - the precomputed values;
  - NGC 104 on corotation;
  - the Sun's frequencies;
  - the 10 Gyr runs;
  - streams in the window;
  - the fixed, smooth limit;
  - linked highlighting;
  - values kept while warping;
  - E–L_z every frame;
  - the projected orbit never cut short at 100 Myr/s.
- **Updated:** `v150_test` reads the actions from their new place. `stream_test` now waits (up to 20 s) for the stream thread to catch up after a pause: with twice the particles it needs longer on a busy machine.
- **Full suite:** 77/77.

## Resume that resumes; cleaner streams on the map; a steadier orbit analysis; faster stream threads (v152)

**Launch menu.**
- **Resume flight** now returns to the flight exactly as it was: ship, time, fuel, manoeuvre node, frame, target, satellites and the streams (the stream thread stashes its state while the menu previews a start). Before, the menu's preview of the picked start replaced the flight. Only **Launch** and **Restart flight** begin a new flight.
- **Buttons:** Resume and Restart are equal halves of the Launch button's width.
- **Frame:** the menu's map is always in Sgr A*'s frame; the bar-frame choice is kept for the flight.
- **Multiple stars:** while a system's members can't be told apart, hovering and clicking give the system (its centre of mass). Zoomed in far enough (the members over 12 px apart), each member and the centre of mass can be hovered and picked separately; clicking Proxima selects "Launch from Proxima".
- **Streams:** click anywhere along a stream to start with the star there (`st:j:n`). The stream's label sits on a leading star released a quarter of the stream's age ago, so it is no longer on the ship at a stream start (it used to flicker there).
- **Labels:** "(the Sun's side)" removed from the Lagrange points.

**Streams on the map.**
- **Lines:** each stream is a thin muted line. Its stars, its own colour and its name appear on hover, when it holds the target or frame, or when zoomed in (150 px/kpc). The names of Sagittarius, Orphan–Chenab and GD-1 show at galaxy scale.
- **How the lines are made** (`streamLinesCalc`, on the stream thread, at most every 0.7 s):
  - the stream's orbital plane from its stars' mean angular momentum;
  - each star's angle along it unwrapped by its release time, so different wraps are never averaged;
  - a robust local linear fit (40 nearest stars, tricube weights, stars over 2.5 deviations rejected and refitted), every 1°;
  - breaks where the stars thin out, where the fit spans over 30°, or at an outlier step;
  - "broad" streams (median deviation over 2.5% of the distance: Sagittarius, Fimbulthul, M5, Ophiuchus, Cetus–Palca) drawn as a soft band.
- **Setting:** Off / Lines / Stars (stored in `gfs-stmode`). The pilot's view uses the same muted colours and labels.
- **Observed tracks:** each stream's factfile has a thumbnail with its galstreams track dashed, the model's median distance from it today, and a "Track on map" button.

**Stream threads.**
- **Block steps:** each particle steps at a power of two (up to 32) of the grid step, 1/16 of its dynamical time: the Galaxy's sqrt(r/|a|), or the progenitor's own sqrt((d² + a²)^{3/2}/m) if shorter, with the grid step for each particle's first 50 Myr and for the target's or frame's particle. Every-step versus block-step positions after 600 Myr differ by a median 0.1–0.7% (M92, chaotic, aside). 2.5× faster. (η = 1/10 was 2× faster again but up to 2% median and 16% p95 off: not used.)
- **Several threads:** the streams are shared between up to three threads (cores − 2), balanced by particle count over mean distance. The main thread merges each reply by the streams' ranges. A thread that is behind is asked again at once rather than at the next frame, with a 60 ms budget. On this 2-core machine at 100 Myr/s the streams went from ~30 to ~50 Myr/s on one thread (lag growing to 600 Myr) to keeping within ~180 Myr on three; with more cores they keep pace.

**Orbit analysis.**
- **Frequencies:** with samples, the steps are set by accuracy alone (0.1 of the local dynamical time; the samples between steps by Hermite). Halving the step repeatedly never converged below a median ~1% and p95 ~20% between any two step choices: that spread is the orbits' own chaos (inner clusters in the bar), not step error. So the fastest choice was kept (15 s for all 236 objects, was 18–21 s), and `AN_PRE` was regenerated.
- **Surface of section view:** kept steady. It is refitted only when the latest crossings leave its inner 85%, or when those of the last four integrations together fill under a third of it; then it is fitted to those four. The user's zoom is kept across integrations; both reset at a launch or when the section changes kind (bar or axisymmetric).
- **Energy limit:** adaptive, with points added until each segment is within half a pixel of the curve at the view's scale; recomputed after a twofold zoom.
- **Action diamond:** the corner names sit outside the diamond (the default view is widened to fit them). "circular, prograde" is now "prograde", and "(prograde right)" is gone from the axis label.
- **Actions:** on a thread of their own, all objects every ~0.15 s; each point glides from where it was shown to its new place over the interval. Each object has a fixed Stäckel focal distance: the median of the local estimate over about two orbits. Measured wobble in the diamond: median 0.013 → 0.008. Averaging over the last orbit was measured and not used: the large moves left (p90 ~0.1) are near-radial inner orbits whose J_R/J_z really change at each pass through the centre.

**Integrator near the black holes: measured, not adopted.**
- **Kepler test:** in a pure Kepler problem, Yoshida's 4th-order composition reaches KDK's accuracy (3,760 steps per local period) with 2× (e = 0.9) to 5× (circular) fewer force evaluations.
- **In the game:** on S2's orbit it was 3–6× *slower* per orbit. Its middle substep runs backwards in time, and the satellites' and stars' lookups, built for time moving forwards, are rebuilt every substep.
- **Round stars and stellar holes:** the step is already 1/50 of the dynamical time, and the gain there would be about 1.5×.
- **Result:** the integrator is kept as it was.

**Housekeeping.** The 54 trial-run files are gone. `scripts/streams/run.py` and `build_streams.py` write and read under `STREAM_OUT` (default `.`). `scripts/streams/sweep.py` runs grid searches in a temporary folder. `scripts/streams/embed_tracks.py` embeds the observed tracks (every third point) and the medians into `STREAM_DATA`.

**Help text:** stream lines and setting, starts anywhere along a stream, observed tracks, picking a multiple star's members, Resume.

**Tests.**
- **New:** `v152_test` (in the quick set) covers:
  - the precomputed frequencies;
  - multiple-star hover and click;
  - the menu's frame;
  - button widths;
  - Resume;
  - the stream setting;
  - lines and bands;
  - a click along a stream and its start;
  - the label away from the ship;
  - observed tracks;
  - the stream threads at 100 Myr/s;
  - the section's limit and steady view;
  - the diamond's view;
  - the actions thread.
- **Updated:** `stream_test` uses the new setting; `map_hover_zoom_test` expects the menu in Sgr A*'s frame; `v151_test` allows the limit's longer straight segments.
- **Full suite:** 78/78.

## Journey planner; several burns; stream stars only, matched to their observed lengths; thrust taken at the right moment (v153)

**Journey planner.**
- **Access:** a **Journey** button beside **Manoeuvre**, or Alt+K. Shift+K was the plan, but Shift raises the throttle, so holding it to open the planner would have started a burn. A target's factfile in Find also has **Plan a journey here**, which targets it and opens the planner. The button is dimmed without a target, and journeys are planned in the Milky Way only.
- **Goals:**
  - **Flyby:** one burn, passing at a chosen distance (default 10 pc, or twice a cluster's or dwarf's scale).
  - **Rendezvous:** a second burn matches the target's velocity.
  - **Orbit:** the second burn leaves the ship on a circular orbit round a star, cluster or dwarf, at the radius a start round it would have (adjustable).
- **Limits:** the time to arrive within (default: the distance at 30 km/s, rounded up), and optionally a Δv limit (the fuel left, otherwise).
- **Search** (`journeyRun`, on threads of its own; one per core less one, at most 6):
  - **Grid:** six departure times (from two days on, to half the time allowed) × ten flight times (log-spaced, from the distance at 3,000 km/s to the time allowed).
  - **Each cell:** the burn that puts the ship at the target's centre then, found by shooting in the game's own forces (`jSolve`: Newton's method with Broyden updates, from the straight-line guess). It uses four times the usual steps and no stars (`jMul`, `starsOff`).
  - **Cost:** the burn, plus the speed to cancel on arrival (rendezvous) or the difference from circular speed (orbit).
- **Display:**
  - **Porkchop plot:** the total Δv over departure and flight time (green the least, grey no route). Clicking a square works that route out.
  - **Three routes:** the fastest within the budget, the cheapest, and the best balance (smallest Δv × time). Each is worked out in full with the usual steps and the stars, aimed off the centre for a flyby or an orbit (perpendicular to the approach). The chosen one is drawn dashed on the map in Sgr A*'s frames.
- **Accept:** replaces the manoeuvre plan with the route's burns (orbital axes, about Sgr A*). Execute all then flies them.
- **Correction burn halfway** (optional): worked out from where the ship actually is when the burn before it is done, and dropped if under 0.01 km/s.
- **Re-plan:** works the burns out again from now (two days on) to arrive at the planned time.
- **Measured** (from the Sun to NGC 6397, 2.5 kpc):
  - planned in ~3 s on this 2-core machine (60 cells), with routes from 0.8 Myr for 6,000 km/s to 34 Myr for 270 km/s;
  - the projected orbit reaches the cluster within 0.0001 pc at the arrival burn;
  - flown with Execute all, the ship ends 0.0001 pc from the centre at its velocity;
  - a 20 pc flyby of NGC 104 passes at 20.0002 pc.

**Fix: thrust applied at the right moment.**
- **The bug:** the ship's trajectory state (`traj.s`) is kept on whole canonical steps, up to one step (13 kyr, far from Sgr A*) behind the ship shown. Thrust was added to that state, so a change of velocity moved the ship shown by the change times the lag.
- **Effect:** small for ordinary burns, but the first journey test's 3,000 km/s arrival burn put the ship 11 pc from the cluster it had reached.
- **Now:** while thrusting, the trajectory is first taken up to the ship shown (`traj.s = shipState()`, lag 0).

**Fix: the stars' schedule far out in the halo.**
- **The problem:** the stars' schedule (`starSched`) looks at every star afresh when the ship's position or velocity departs from its extrapolation by more than a bound set by the pulls on it. Far out (250 kpc), with the bodies' pull small, that check could fail call after call. Each failure reset the bound to the pull then, smaller still, so all 2,000 stars were looked at every few steps.
- **Symptom:** after a 400 km/s burn, a projected orbit took ten times as long (25-45 s instead of 3-5 s). The more exact thrust exposed it: the ship's slightly different history left a smaller bound in place than before.
- **Fix:** both checks are now widened by a factor `S.loose`, doubled when they fire (at most 64×) and easing back by 2% a call otherwise. A burn still sets it off, and the schedule only chooses which stars to test. The same orbit now takes 4.4 s.

**Fix: tiny burns far into a flight.** A burn's ticks were capped at 1% of the burn (at least 1/60 s), which can fall below the clock's own precision far into a flight: a correction burn of 0.0001 km/s at 17 Myr never moved the clock. The cap is now at least twice the clock's precision.

**Several burns.**
- **Queue:** `node` is the first burn; `nodeQ` holds up to four more, in order of time.
- **Projected orbit:** makes them all in turn (`nd.next`; `ndCur` in `canonStep`/`pathStep`), each scaled to the fuel left after those before it, and returns every burn's point (`path.nodes`).
- **Panel:** numbered buttons choose the burn shown, with **+ burn** (after the last, by the time unit shown) and **remove**. Later burns are numbered markers on the map. The "at next" buttons for a later burn search the orbit after the burn before it.
- **Execute all:** once a burn is done, the next takes its place and is executed in turn. Reset clears all of them.
- **Default:** "Burn in" is now 1 day (was 1 yr), on opening and on Reset.

**Streams.**
- **Lines removed:** the lines and broad bands are gone (`streamLinesCalc`, `stLines`, the `stLines` messages). The muted stars are the default; the setting is Off / Stars. A stream is picked by its nearest star (10 px).
- **Release windows matched to the observed tracks** (`scripts/streams/tune.py` scans each stream's release start; `run.py` now reports `in_track`, the share of particles within 2° of the observed track):

  | Stream | Release start (Myr ago) | Stars within 2° of the track | Median offset |
  |---|---|---|---|
  | Sagittarius | 3000 → 2000 | 0.32 → 0.37 | 0.56 → 0.44° |
  | Pal 5 | 3000 → 2000 | 0.90 → 0.97 | 0.22 → 0.21° |
  | NGC 5466 | 3000 → 1000 | 0.27 → 0.73 | 0.44 → 0.54° |
  | GD-1 | 3000 → 2000 | 0.83 → 0.96 | 0.49 → 0.49° |
  | Orphan–Chenab | 4000 → 1500 | 0.58 → 0.84 | 0.47 → 0.33° |
  | Jhelum | 3000 → 350 | 0.10 → 0.88 | 0.44 → 0.22° |
  | ATLAS–Aliqa Uma | 3000 → 1500 | 0.94 → 0.99 | 0.11 → 0.14° |
  | Phoenix | 3000 → 500 | 0.32 → 1.00 | 0.12 → 0.06° |
  | Indus | 3000 → 350 | 0.10 → 0.91 | 0.30 → 0.11° |
  | Fimbulthul | 1500 → 350 | 0.06 → 0.24 | 0.93 → 0.47° |
  | Gjöll | 3000 → 700 | 0.30 → 0.76 | 0.58 → 0.42° |
  | Fjörm | 3000 → 1500 | 0.49 → 0.84 | 0.60 → 0.43° |
  | M5 | 1500 → 700 | 0.06 → 0.11 | 0.51 → 0.31° |
  | M92 | 600 → 500 | — → 0.55 | 0.35 → 0.40° |
  | Tucana III | 500 → 350 | 0.82 → 0.94 | 0.06 → 0.05° |
  | Ophiuchus | 1500 → 700 | 0.33 → 0.68 | 0.26 → 0.14° |
  | C-19 | 4000 → 1500 | 0.10 → 0.46 | 0.70 → 0.40° |
  | Cetus–Palca | 3000 → 2000 | 0.23 → 0.36 | 0.55 → 0.42° |
  | LMS-1 | 3000 → 1000 | 0.26 → 0.67 | 0.27 → 0.19° |

  - **Kept longer than the track where surveys limit what is seen:** Fimbulthul (behind the bulge; 350 Myr), NGC 5466 and M5. Fimbulthul and M5 stay low on this measure because their observed tracks are short (30° and 5°).
  - **Ophiuchus:** keeps 700 Myr of release, so the bar fans its older stars out round its short core.
  - **Coverage:** each stream still covers its observed track (`covered_1deg` as before, or better).
  - **New scripts:** `scripts/streams/embed_streams.py` puts `streams.json` into `STREAM_DATA` (then `embed_tracks.py` refreshes the tracks' medians).
  - **Living progenitors** keep shedding at their build rate, now faster for the shorter windows, so their streams keep these lengths as they evolve.
- **Stray stars** (`stStrays`, on the stream threads, every 2 s at most):
  - **Definition:** a stray has fewer than three others of its stream within ten times the stream's typical distance to a star's eighth nearest.
  - **Count:** about 160 of 22,000 today, ~300 after 500 Myr (was ~320 today before the tuning).
  - **Handling:** strays are drawn, and can be picked, only when their stream is picked out (hovered, targeted or the frame), on the map and in the pilot's view. Objects already take priority over stream stars on hover and tap.

**Help:** How to play covers several burns and the journey planner, and the stream text describes the stars-only display.

**Tests.**
- **New:** `v153_test` (in the quick set, 15 checks) covers:
  - the stream setting and the lines gone;
  - the release windows and every stream within 0.6° of its track;
  - strays found and not picked;
  - the 1-day default;
  - two burns made in turn, and remove;
  - the Journey button dimmed without a target, and Alt+K;
  - a rendezvous planned (fastest < balanced < cheapest in time, the reverse in Δv);
  - Accept with a correction burn, the projected orbit at the cluster within 0.01 pc;
  - the rendezvous flown to within 1 pc and 5 km/s;
  - a 20 pc flyby within 2%;
  - the factfile button.
- **Updated:**
  - `v152_test` and `stream_test`: the stars-only setting. `stream_test`'s resolved-stars update now allows 50 ms (was 30), the Sagittarius stream being denser.
  - `planner_quick_test` and `planner_reset_test`: the 1-day default.
  - `flyby_test`: sets its burns a year ahead, as before.
  - `node_test`: waits up to 120 s for a projected orbit, and clamps a cosine now exactly 1.
  - `target_test`: closes the manoeuvre planner (a row taller, it covered the middle of a phone's map) and taps whichever stream has the most stars on screen.
  - `v151_test`: waits for the streams' actions on a busy machine.
- **Full suite:** 79/79. `v150_test` failed once (a marker behind the Sun's disc), then passed on its rerun and twice more on its own.

## On-rails warp round stars; journey-planner fixes; markers on their tracks; the clock far into a flight; the menu at time 0; PC-only project (v154)

**The target's marker during time warp.**
- **The bug:** `bodyAtRotNow` and `bodyAtNow` (the target's map marker, the start of its orange orbit line, the closest approach, the frame and the SAS target) used `satAt`, which for a star stale on the main thread's engine extrapolated its last step's Hermite cubic past its end. At 10 Myr/s Arcturus's marker ran ~0.9 pc ahead of the star, then snapped back.
- **Fix:** `starFresh(k)` first brings the star up to date along its own track (`satObjTo`), as `starPosRot` has done since v150. Measured: 0 pc off (was 0.94 pc).

**On rails (as in Kerbal Space Program).**
- While the engine is off and the ship is bound to a star (`patchStep`'s conditions: not a black hole or S star; the Galaxy's tide, and any other body's, under 1/1000 of the star's pull; for a binary, close to one star or well outside the pair), the trajectory (`traj.s`) rides the star's Kepler ellipse along the star's track, one Galaxy step (`railH`, as the patched projected orbit's) at a time. The ship shown between steps is the same ellipse at the time shown (`patchStep(s, null, rem)`, a step of the given length).
- `railsOn` tests the conditions on a copy of the state every 10 ticks; `warpCap` returns the top level while `traj.rail` holds, so the orbit limit no longer applies.
- The full integration takes over at once when the engine fires, or when a step finds the conditions gone (a star comes near, the tide grows).
- **Measured:** Earth's orbit at 100 Myr/s reaches ~1.1 Gyr in 12 s, still 1.00 AU from the Sun after 275 Myr (1.01 AU after 1.1 Gyr, from passing stars).

**Projected orbits round stars, patched in a star's frame too.** In the Galactic frames as v146. In a star's frame (PATCH_SHIP), patching starts only after the loops shown (`PATCH_T`: the slider's periods, and again after the last burn), its points are the ship's own, and they are marked (`path.pf`, `old.pf`) so the drawing leaves out the chords between them. Before, a burn 50 Myr ahead in Earth's orbit meant integrating 50 million loops: Accept never got a projected orbit.

**Journey planner.**
- **Kepler coasting:** `jCoast(s, t1, patch)` uses `patchStep` while the ship is bound to a star (stars on), so the departure state and the route's points up to the burn come from the patched step; after the burn the full integration as before. Earth's orbit to NGC 5139 (orbit) is now planned in 3 s (was ~3 minutes, from the wrong state).
- **A coast that stops short** of its time (the 2-million-step cap) marks the state `short`; `jSolve` and `journeyRun` then report no route (before: worked out from wherever it stopped, and marked ok).
- **The star's well in the coarse grid:** a start bound to a star is coasted on its ellipse to each departure (`jHostOf`), and the row is shot from the star's own state (stars off) for the excess speed v∞; the burn is then |û·√(v∞² + 2μ/r) − w| (w: the ship's orbital velocity then), and that vector is the fine solve's first guess. Cheapest from Earth's orbit to NGC 5139: estimated 411 km/s, worked out 405 km/s (v153: 406 → 515).
- **Accept** is enabled for the chosen route as soon as it is worked out, while the others go on (not while re-planning); the first route worked out is chosen.
- **The burn a point of the projected orbit:** `pathStep` ends a point at a burn made within it, and the drawing (`pathKs`: every stride-th point, ~3,000) always includes each burn's point and two either side. Before, at a stride of 16 the drawn line joined points either side of the burn, missing its marker by a wide corner (Solar neighbourhood to Draco II, orbit, Cheapest; reproduced, fixed at zooms 100 to 10⁶).
- **Flown end to end:**
  - Earth's orbit to NGC 5139 (orbit, Cheapest, correction burn): on rails to the departure at 50 Myr, then the three burns; ends 18.901 pc from the centre (asked: 18.9 pc) at 22.657 km/s (asked: 22.657) in 87 s.
  - The Solar neighbourhood to NGC 104 (rendezvous, Balanced, Execute all): ends 0.0008 pc from the centre, 0.00006 km/s from its velocity.

**The clock far into a flight.** `flightTime` and `simTime` are compensated (Kahan) sums (`clockC`, `simC`), so ticks below the clock's spacing (~0.09 s at 13 Myr) accumulate instead of being rounded away or up. At 60 Myr, 1 s/s now runs 5.01 s in 5.00 s (before: stopped, or ~1.8× fast, beyond ~4 Myr). `nodeTol` is now ~12 of the clock's spacings (2.7×10⁻¹⁵ × the time; was ~4), so a warp to a burn far into a flight never waits forever just short of it.

**The launch menu shows today's Galaxy.** Opened mid-flight, the menu now resets to time 0 (`resetShip`: clock, satellites, stars, streams, bar), as a launch would start; the whole flight is kept in `flightSnap` and comes back on Resume. Before, its map showed the bodies where the flight had taken them.

**The (L_z, E) plane's zoom** (and the frequency and action panels') is reset on a launch, as the surface of section's was.

**Factfiles with missing values.** All 2,388 Find entries (and every multiple system's members) now open. A missing value shows as "unknown" instead of throwing. Literature [Fe/H] added, with the source shown:
  - LMC −0.5 and SMC −1.0 (McConnachie 2012);
  - Carina III −1.97 (Li et al. 2018, ApJ, from its brightest red giant).
  - BH 140's [Fe/H] and age are still unknown: no measured value was found this session.

**PC-only project.** The folder is now `galactic-flight` (zip `galactic-flight.zip`). The Capacitor shells were removed: `capacitor.config.json`, `package-lock.json`, the Capacitor dependencies and scripts in `package.json` (only `serve` is left), the splash images and their code in `make_icons.py`, and the `window.Capacitor` check before the service worker. The old screenshots from the project's root are in `shots/`. `scripts/srv.sh` finds `www/` from its own folder.

**Help:** the time warp's text describes flying on rails.

**Not in this release (still on the roadmap):** open clusters, gravity assists in the planner, the guided tour, the visual update and the Help rewrite.

**Tests.**
- **New:** `v154_test` (quick set, 12 checks): every factfile; a targeted star's marker at 10 Myr/s; the clock at 1 s/s at 50 Myr; the menu at time 0 and Resume; the (L_z, E) zoom reset; on rails in Earth's orbit; Earth's orbit to NGC 5139 planned (time, estimate), Accept while the others are worked out, the burn a point drawn; that route flown end to end; NGC 104 flown (Balanced).
- `run_tests.py`: each test may take 15 minutes (was 10).
- **Updated:** `binaries_test` holds its starts to 1 Myr/s (on rails there is no orbit limit, and at 1 Gyr/s for 3,000 ticks the clock reaches 50 Gyr, where its spacing alone moves a 0.01 AU orbit by a few per cent). `sun_body_test` expects Earth's orbit on rails (1 Gyr/s; it was held to 1 yr/s).
- **Found while testing:** at 1 Gyr/s the rails' steps, summed one by one, let the trajectory's time drift 0.2 yr behind the clock after 16 Gyr (the ship shown 7 AU from Sirius B); the lag is now taken afresh from the clock at each rails step. Also, when the rails end within a tick, the rest of that tick is not flown, so the full integration never inherits a tick's worth at 1 Gyr/s. And opening the menu mid-flight keeps the manoeuvre planner's settings (`resetShip(true)`).
- **Full suite:** 79/80, quick set 31/32 (`node_test` passed on its rerun). `v152_test`'s first check (the Sun's precomputed frequencies at t = 0, `AN_PRE`) fails by 1.6×10⁻⁴ here, on v153's code too, so it depends on this environment, not on v154. It is queued for v155.

## The orbit round the Sun after warping; tau Ceti's insertion; units; hover in multiple systems; planner defaults; the globulars' common names; 68 open clusters (v155)

**The projected orbit round the Sun after warping.**
- **The bug:** in a star's frame on rails, the trajectory's state is up to a Galaxy step (~27,000 yr) behind the ship shown. A projected orbit asked for then began at that state and showed its loops for years already flown: after ~2.5 yr of warp in Earth's orbit nothing was left of it. Also, the refill waited on the last point's time, a patched point a Galaxy step ahead, so it never came in time.
- **Fix:** on rails the projected orbit begins at the ship shown (the same Kepler ellipse, `pathStartState`). The refill watches the last point that is not patched. At a high warp, when the loops shown pass within a frame, the last loop is kept until the refill comes (`advancePath`), with no line drawn from the ship to its start (`pathStale`), and the apsides' times are carried on by whole periods. The side view leaves out chords into patched points, as the map does.
- **Measured:** Earth's orbit, 10 years at 1 yr/s: 361 points, 1.0000 to 1.0002 AU. At 100 Myr/s on rails: a loop of ~160 points is always drawn (before: none).

**Orbit insertion at tau Ceti (1 AU).**
- **The bug:** the fine solve's tolerance was 1e-5 length units, which is 69 AU. Cheapest was aimed 12 AU off, the insertion burn fired after closest approach, and the orbit failed. Behind that, a point a fixed distance off the centre, perpendicular to the approach, is not the closest approach when the star bends the path, so a circular speed there gave no circular orbit.
- **Fix (`journeyRun`):** the centre is now aimed at loosely (only the approach's direction is wanted from it), and the point off it to 1/500 of the distance. That point is turned in the orbit's plane until the velocity there is perpendicular to it, so it is the pericentre at the arrival time (a few solves; `peri` returns the cosine left). The insertion burn is along the velocity's part perpendicular to the radius.
- **Flying it:** each burn ends within ~0.06 m/s of its change (the engine's closing), and over half of a 110,000-yr trip that is ~1 AU. So a second correction burn now comes late on, 1% of the trip before arriving, and a correction is dropped only below 0.1 m/s (it was 10 m/s, ~60 AU over 55,000 yr). Small changes show in m/s.
- **Measured:** every route is aimed within 0.0007 AU, at its pericentre. Flown (Cheapest, two corrections, Execute all), it ends at r = 0.993 AU, a = 0.993 AU, e = 0.0009 (v154: an escape orbit, 11.6 AU out).

**Units.** `fmtLen(r, k)` measures from body k (by default, the frame's). Schwarzschild radii are used only for a black hole, its own (Sgr A*'s in the Galactic frames, a stellar hole's round it). Round a star, including the Sun, distances under 0.1 AU are in solar radii (R☉). The target's distance and the closest approach are measured from the target, so 1 AU from tau Ceti no longer reads "11.8 rₛ". A star start's text gives its radius in R☉.

**Hover in multiple systems.** On the map in flight, hovering now names what a click would target (`tapResolved`, setTarget's rule from v134 and v148): the whole system from afar, the star itself where its pair is told apart.

**Journey planner.** The flyby's passing distance and the orbit's radius both default to the radius of the start round that body in the launch menu (`jInsertion`), checked for a star, a globular cluster, a dwarf, an open cluster and the Sun. A body without mass gets 10 pc. The labels show in full: "Arrive within" was cut to "Arrive with…" because the node panel's 92 px rule came later in the CSS than the planner's.

**The globular clusters' common names.** All 29 Messier globulars and three proper names (47 Tucanae, ω Centauri, the Intergalactic Wanderer) are shown as "47 Tucanae (NGC 104)" or "M4 (NGC 6121)": on the map, in hover text, Find, the launch menu, factfiles, the frame button and the planner. `SAT_DATA[k].name` stays the catalogue name (`disp` is the name shown, through `satDisp` and `bodyName`). Find and the menu's search match the common name, the M-number and the NGC number (`keys`). Sorting by name sorts by the name shown.

**Open clusters (68).**
- **Which:** the nearest (the Hyades, the Coma Star Cluster, the Pleiades, IC 2391, IC 2602, the α Persei Cluster, Praesepe, Blanco 1, IC 4665, NGC 2451A, Stock 2, M7, M39, NGC 2516, Ruprecht 147, NGC 2232, IC 348, Collinder 135, η Chamaeleontis, NGC 2547, NGC 6633); the Messier clusters (M6, M11, M16, M21, M23, M25, M26, M29, M34–M38, M41, M46–M48, M50, M52, M67, M93, M103); and others well known (NGC 3532, NGC 7789, IC 4756, NGC 752, NGC 2264, NGC 2244, NGC 6530, NGC 6231, NGC 3766, NGC 457). Also the iconic ones: the Double Cluster, the Jewel Box, Westerlund 1 and 2, NGC 3603, Trumpler 14 and 16, RSGC1, Stephenson 2, the Arches, the Quintuplet, NGC 6791, NGC 188 and Berkeley 17.
- **Names:** the same rule as the globulars, e.g. "Pleiades (M45)", "Praesepe (M44)", "Jewel Box (NGC 4755)", "M35 (NGC 2168)".
- **Data** (`scripts/build_open_clusters.py` → `data/open_clusters.json`, embedded as `OC_DATA` and appended to `SAT_DATA`, kind `oc`):
  - Hunt & Reffert (2024, J/A+A/686/A42) for the 62 in their catalogue: position, proper motion, distance, radial velocity (where it rests on enough stars), age, total mass and r50. VizieR was read through the user's browser this session (the cloud workspace can't reach it). NGC 7092 is their Theia 517.
  - Literature ages and masses where their isochrone fit fails (class < 0.5): Westerlund 2, NGC 3603, NGC 6611 and Trumpler 14 and 16.
  - Literature values for the six Gaia can't see: Westerlund 1, RSGC1, Stephenson 2, the Arches and the Quintuplet. The last two have motions relative to Sgr A*; the red supergiant clusters' motions across the sky are the Galaxy's rotation.
  - [Fe/H] comes from a rough compilation (HR24 gives none). Each cluster's source is shown in its factfile.
- **As bodies:** Plummer spheres (m: present mass, a: r50), like the globulars (`C.oc` marks them). You can orbit them, target them, use them as a frame, plan journeys to them (orbit goal), and see their Galactic orbits in their factfiles. They have a new list in the launch menu, a category in Find, pale green markers ("Open cluster markers" in Display settings) and a colour in the E–L_z panel.
- **Bright members:** 15 of the game's stars are cross-matched by sky position, proper motion, distance and radial velocity: the Pleiades' 8 (Alcyone, Atlas, Maia, Merope, Taygeta, Electra, Celaeno, Asterope), the Hyades' 4 (Ain, Chamukuy, Prima and Secunda Hyadum), Mirfak and Meleph.
  - They are placed at the cluster's Gaia distance along their own direction: the Hipparcos parallaxes put the Pleiades' at ~118 pc, 17 pc in front.
  - They move with the cluster plus a velocity drawn from its Plummer distribution function (seeded), because their measured motions differ by more than its ~1 km/s escape speed through errors alone.
  - They feel its pull (`satForce`: `C.chost`, the cluster's track kept whole and Hermite-interpolated, `ocTrkAt`), on steps of 1/40 of an orbit through its core. Their factfiles say "Member of …".
  - Measured: after 100 Myr the Pleiades' members are 0.8–3.8 pc from its centre. Pleione's catalogued motion is 30 km/s off the cluster's, so it isn't matched.
- **Appearance: resolved stars only, no glow.** Each cluster's stars are drawn in the pilot's view by the globulars' machinery (SST). The populations are new MIST single ages, log age 6.0–10.0 by 0.25 dex at [Fe/H] −0.25, 0 and +0.25 (`build_populations.py`, now 65 populations; the old 14 are unchanged), and each cluster takes the nearest. Its light is its mass times the population's light per solar mass. The bright members already in the game are taken out of their magnitude bins. There is no diffuse glow (`sstGlow`). So the Pleiades are blue-white, M67 has its red giants, and Westerlund 1 fills the sky round it with blue supergiants. Too faint to see from far off, they fade out as real stars do.
  - **Map:** a marker and label. Once zoomed in (r50 over 4 px), its brightest ~400 stars are drawn as points (`ocMapStars`).
- **The real Gaia member lists** are not used (they're too big to bring through the browser in this session; the user chose sampling). Queued.

**Found while testing: the reach test.** `satNear` decided whether a cluster or dwarf pulls the ship by where the object was at its last grid point. An object that moves further in a step than its reach was dropped by a ship moving with it: Westerlund 1 (250 pc a 1.1-Myr step, reach 143 pc) stopped pulling a ship in orbit round it for most of each step, and a 2.75 pc orbit flew out past 4 pc. The grid point is now carried on to the time by its stored velocity (the same numbers in every engine, so the choice is still the same in each). An orbit round Westerlund 1 now stays within 3% over 1 Myr (Westerlund 2: was 2.26 → 3.86 pc, now 2.30 pc max). The same fix applies to any globular cluster or dwarf fast enough to have been affected.

**AN_PRE** was recomputed for the 303 objects (`build_an_pre.py`), which also clears `v152_test`'s first check.

**Help:** a paragraph on the open clusters ("Star clusters and dwarf galaxies"), and the correction burns.

**Not done:** BH 140's [Fe/H] and age are still unknown; no measured values were found in this session's searches either.

**Tests.**
- **New:** `v155_test` (quick set, 16 checks; 17 from v155.1): the orbit round the Sun after 10 years of warp, and at 100 Myr/s on rails; units; hover in a multiple system; the planner's defaults and labels; the globulars' names and search; the open clusters as bodies (menu, Find, factfiles, Alcyone a member); the Pleiades' stars in the pilot's view; its members bound after 100 Myr; an orbit round Westerlund 1; its stars on the map; tau Ceti aimed at its pericentre within 0.01 AU, then flown to 1 AU (within 3%).
- **Updated:** `v153_test` and `v154_test` accept the late correction burn (4 burns); `smoke_test` and `reset_view_test` expect the frame named "ω Centauri (NGC 5139)" and "47 Tucanae (NGC 104)"; `v149_test` and `v150_test` find NGC 104's Find entry by its index. Find's categories were shortened ("Dwarfs", "Lagrange") to keep them on one line with Open clusters added.
- **Full suite:** 81/81 (`node_test`, `smoke_test` and `v150_test` passed on their reruns; the run was split in two after the session restarted). `v152_test`'s first check passes with the recomputed `AN_PRE`.

## v155.1: open clusters' bright stars seen from afar

**The bug** (reported after v155): seen from afar (from Earth's orbit, say), at 1 Myr/s the Pleiades' bright stars drifted up to 15 pc out of the cluster and snapped back every ~2 Myr. Their orbits were right (the cluster's pull held them, within 0.2–8.8 pc of its centre over 450 Myr), but the pilot's view drew them wrongly. For the stars it doesn't step every frame, `starPosRot` carried each on in a straight line from its last grid point, for up to 15 time units (2 Myr), before bringing it up to date. That left out both the cluster's pull and the Galaxy's, which bends a path by ~13 pc in 2 Myr. Close to the cluster the stars were updated every step, so the fault showed only from far off.

**Fix:** an open cluster's members are now brought up to date along their own tracks once over a step stale, as on the map. The other stars are carried on with their last acceleration (a parabola) instead of a straight line. Measured from Earth's orbit: Maia is drawn on a smooth orbit, 0.8–2.9 pc from the centre over 10 Myr (before: out to 15 pc and back every ~2.2 Myr).

**Tests:** `v155_test` gains a check (17 checks): the Pleiades' six brightest stars drawn within 6 pc of its centre from Earth's orbit at 1 Myr/s. Rerun: `v155_test`, `v154_test`, `stars_test` (passed on its rerun), `sun_test`, `star_disc_test`, `smoke_test`, `binaries_test`, `target_track_test`: all pass.

## v155.2: the projected orbit's end while warping

**The bug** (reported after v155.1): from the Solar neighbourhood, warping forward, the projected orbit's end jumped forward at intervals. In the bar's frame it also receded, then jumped forward again. There were two causes:
- **The span shown was estimated afresh at every refill.** Each refill (asked for as the ship flies on, once the part computed beyond the end shown falls under half its margin) took its span from the orbit's period estimated from the ship's state then. On a Galactic orbit that estimate changes along the orbit: 658 → 703 Myr in the Sgr A* frame, and 632–714 Myr from one refill to the next in the bar's frame. The end shown then slid on, or back, by tens of Myr. It moves at twice the speed of time, so at a high warp it looked like a jump.
- **Refills came too late at a high warp.** A refill was asked for when 0.15 of the span (~100 Myr) was left beyond the end shown, but here it took 1–2 s of computing, 100–200 Myr at 100 Myr/s. The end ran into the last point computed, receded, and jumped on when the refill came.

**Fix (`requestPath`, `advancePath`):**
- A refill of the same orbit (no burn planned, not a capture) keeps the span shown.
- A refill is asked for ahead by 1.5 times the time the next one will take at the present warp. That time comes from `pathCost`, the background thread's seconds per unit of time computed, measured from the last whole projected orbit.
- A refill is computed far enough beyond the end to last until the next one comes back: mg = 1/(1 − 1.5 × warp × cost), at least 1.3, at most 2 when the computing can't keep up.
- A new orbit (a burn, another frame, the slider) still estimates its span afresh.

**Measured** (10 Myr/s, 16 s, Solar neighbourhood): in both frames the span stays at 658.1 Myr through the refills, and the end drawn stays within 0.03 Myr of now + span (before: it slid 658 → 703 Myr, and in the bar's frame back and forth). At 100 Myr/s in this environment (2 cores, software rendering) a projected orbit takes ~4 s to compute, slower than the warp, so the end still runs out before some refills there. A faster PC computes it several times faster.

**Tests:** `v155_test` gains two checks (19 checks): the projected orbit's end at 10 Myr/s in the Sgr A* and the bar's frames (span kept, end within 2 Myr of where it should be). Rerun: `v155_test`, `v150_test`, `v151_test`, `patch_test`, `follow_test`, `frames_test`, `node_test` (passed on its rerun), `smoke_test`, `v154_test` (passed on its rerun, and then alone 12/12), `closest_now_test`: all pass.

## v155.3: E–L_z spikes when the LMC is in the inner Galaxy

**The bug** (reported): from the Solar neighbourhood at ~3.5 Gyr, the projected orbit's track in the E–L_z panel spiked to L_z ≈ 0 and back, though the orbit on the map was well behaved. By then dynamical friction has brought the LMC to within ~10 kpc of the centre. `elzState` shows the point of a cluster or dwarf the ship is bound to (energy negative in its potential, and within its Jacobi radius). The Jacobi radius, d (m / 3M(<d))^(1/3), assumes a satellite much lighter than the Galaxy inside its distance, which the LMC (1.4 × 10^11 M☉) no longer is there: its "Jacobi radius" took in the Sun's neighbourhood. Whenever the ship came within a few kpc of the LMC, slowly enough relative to it, its point jumped to the LMC's own (L_z ~ 0). It happened 8 times in one projected orbit, with the LMC 4–10 kpc from the centre and 3–8 kpc from the ship.

**Fix:** a body is now also required to pull the ship harder than the Galaxy's differential pull between the ship and it (the Galaxy's whole force at both points, not its linear tide). In orbit round the LMC, or round a cluster or a dwarf, nothing changes.

**Measured:** at 3.5 Gyr the projected orbit's 24,733 points show no jumps (minimum L_z 1,157; before, down to −63). In orbit round the LMC the track is still the LMC's point (within 6.3 of L_z = 2,041).

**Tests:** `v155_test` gains two checks (21): the track at 3.5 Gyr without spikes, and in orbit round the LMC its point. The hover check now launches its own start, since the new checks change the state before it. Rerun: `v155_test`, `v154_test`, `v151_test`, `v150_test`, `v148_test`, `elz_find_test`, `smoke_test`, `patch_test`, `sun_body_test`, `frames_test`: all pass.

## v156: fixes and clusters

**Fixes:**
- **The target's projected track at refills.** v155.2 kept the ship's projected orbit steady but not the target's own track (`path.tt`): its span came from a fresh period estimate (`targetPeriod`) at each request, and its refill was asked for when half its margin was left. Now (`ttReq`, `ttMgFor`, `ttLead`, `ttFirst`) a refill of the same target in the same frame keeps the span shown, is asked for ahead by 1.5 times the time the last projected orbit took to come back at the present warp, and is computed far enough beyond (up to 3 times the span shown) to last until then. Measured: the Pleiades' and 47 Tucanae's tracks at 10 Myr/s and 47 Tuc's at 100 Myr/s (13 refills in 16 s) keep their span exactly, the end within 0.37 Myr of now + span.
- **The frame cycle in Earth's orbit.** Entering a body's frame from the galaxy's saved the map's pan as it was, and leaving it put it back in whichever of the galaxy's frames came next: after Sgr A* → Sun → bar the bar's axes are turned from Sgr A*'s by the bar's angle, so the Sun was off the centre from the 4th click on, further each pass. The galaxy's view is now kept in the bar's axes relative to the body whose frame is entered (`toggleFrame`, `viewBar`): 10 clicks round the cycle, the Sun centred (0.0 px) at each.
- **Streams' lattice.** STREAM_DATA stores positions in 10 pc and velocities in 0.1 km/s steps (Int16); decoding (`stDecoded`) now adds a random offset within each cell, seeded per stream (the same at every start). M92's tails no longer lie on a grid; the offsets within cells are uniform (each tenth of a cell holds 0.95–1.08 of its share).
- **Orbit analysis:** open clusters pale green in the frequency and action panels (`anObjDot`), as on the map and in the E–L_z panel.
- **Start symbols:** Orbiting the Sun has the Sun's ☉ in the side menu (as on the map); the Solar neighbourhood has a dotted circle ◌, drawn on the map as a dashed ring (it was a circled cross that read as the Earth's ⊕).

**Glare for the sampled cluster stars.** Stars drawn from a cluster's or dwarf's population (`sstDraw`) brighter than magnitude −1 as seen now get the full stars' glare halo (`sstGlareDraw`, drawn after `starsDraw`'s glare stage), and are drawn as a dot in their own colour, larger the brighter (1.9 + 0.3 per magnitude above −1, at most 4.2 px across the radius) with a white core. (The full stars' white 1.6 px core alone lost the colour: RSGC1's supergiants came out as white dots smaller than the B stars' band dots.) The coolest colour classes (B − V > 1.45, under ~3,900 K) are a little warmer and more saturated: orange, not deep red. Inside RSGC1: its 14 sampled red supergiants (M_V < −5) stand out in orange among the blue stars, 60 stars with glare; from the Solar neighbourhood none (the globulars' far stars stay fainter than −1).

**Globular clusters and dwarf galaxies in detail on the map** (`satMapDetail`), as the open clusters are: once a cluster's half-light radius is over 4 px (a dwarf's over 30 px, with the map zoomed in past ~1.5 times the galaxy's view, so that view is drawn as before), a soft glow of its unresolved light in its population's colour (a Plummer sphere's surface brightness; the LMC an exponential disc tilted as it is, `sstDiscAxes`), faded out once its core outgrows the screen, and its brightest stars as points (300 for a cluster, 400 for a dwarf, 600 for the LMC; the population's brightest bins first, seeded offsets, cached per object). The markers stay. The inner Galaxy zoomed in with every marker on: 16.2 ms a frame against 16.7 ms without.

**Open clusters: velocities and distances by a Bayesian estimate** (`build_open_clusters.py`, `map_estimate`). The maximum of the posterior of each cluster's distance and 3D velocity:
- **Likelihood:** Hunt & Reffert 2024's measurements with their errors, read through VizieR in this session (`data/hr24_errors.tsv`): the radial velocity's e_RV, with a jitter of 10 km/s per star under 100 Myr (OB binaries; 2 km/s otherwise) over √n_RV and 0.5 km/s for zero points; the proper motions' errors with 0.02 mas/yr of Gaia systematics; the parallax from dist16–dist84 with 0.015 mas of systematics. Every RV of HR24 is now used (before, those from under 5–10 stars were replaced by the rough compilation's). Westerlund 1: its proper motion is now the median of 140 Gaia DR3 members (−2.246, −3.728 mas/yr), RV −40 ± 10 km/s (the spread of published values), distance 4.1 kpc with σ(ln D) = 0.2 (2.6–5 kpc in the literature). RSGC1 and Stephenson 2: their RVs (±2, ±1 km/s) and kinematic distances; no proper motion (the prior supplies the motion across the sky).
- **Prior:** the velocity relative to circular rotation (the game's axisymmetric v_c(R), `data/vcirc_game.json`, less an asymmetric drift σ_R²/80) Gaussian in (R, φ, z) with dispersions from Aumer & Binney (2009)'s age–velocity relation with floors of (8, 6, 4) km/s, 2.5 times as wide within 5 kpc of the centre; p(D) ∝ D².
- **Solution:** for each distance the velocity in closed form; the distance by a 1D search. The Arches and the Quintuplet are left as they were.
- **Result:** the well-measured are unchanged (the Pleiades' RV by 0.17 km/s); poorly measured young ones are pulled within their errors (NGC 6913 −44 ± 20 → −19 km/s, NGC 869 −68 ± 11 → −46, NGC 3603 −25 ± 17 → +12); old ones keep their orbits (NGC 6791 e 0.34, Berkeley 17 0.27). In the game's potential (`engineOrbit`, 1.5 Gyr): Westerlund 1 0.43 → 0.28 (2.1–5.1 → 3.0–5.3 kpc), NGC 3603 0.21 → 0.08, NGC 6913 0.24 → 0.12, NGC 6611 0.14 → 0.09, Westerlund 2 0.10 → 0.07. Still above 0.15 under 50 Myr: Stephenson 2 (0.35), Westerlund 1 (0.28), RSGC1 (0.17), NGC 4755 (0.17), NGC 6231 (0.15), and the Arches and Quintuplet (in the nuclear disc). In the axisymmetric part alone (`scripts/oc_ecc_check.py`) all of these are under 0.13: the rest comes from the bar (the three at 3–5 kpc are at its end), which the prior, in the axisymmetric part as agreed, does not see. The measurements pin the motions (Westerlund 1's Gaia motion is ±0.6 km/s at 4 kpc).
- **Factfiles** show the adopted distance, RV and proper motion with the measured values and errors, and a note where they were adjusted.

**Ages:** HR24 stays the source, except 11 clear outliers against the literature (cited in each factfile's source): Praesepe 670 Myr (Douglas et al. 2019; HR24 346 Myr), M67 ~4 Gyr, NGC 188 6.2 Gyr, NGC 6791 8.3 Gyr, Berkeley 17 8.5 Gyr, Ruprecht 147 2.67 Gyr, M11 300 Myr, and the lithium-depletion-boundary ages of IC 2391 (50 Myr), IC 2602 (46), NGC 2547 (35) and α Persei (90).

**[Fe/H]:** Netopil et al. (2016)'s homogenised values (high-quality spectroscopy, else lower-quality, else photometric) for the 40 clusters they cover (`data/oc_feh_netopil16.tsv`); the factfile names the source. The other 28 (mostly young and southern) keep the rough compilation's.

**Pleione:** HYG's entry has no motion (velocity ~0.2 km/s). Its Hipparcos proper motion (18.07, −47.20 mas/yr, van Leeuwen 2007) and RV (+5.1 km/s, Gontcharov 2006) now go in (`build_stars.py`'s KIN_FIX; STAR_DATA patched): it is matched to the Pleiades (now 9 bright members).

**Tests:** `v156_test` (14 checks): the target's track at 10 and 100 Myr/s; the frame cycle; the streams' offsets; the start symbols; glare in RSGC1 and none from the Sun; the map detail and its frame time; the open clusters' estimates, ages, [Fe/H], Pleione and factfile.

## v157: real dust, the telescope, Sgr A* as a target

**Fix: Sgr A\* as a target.** Its factfile had no Target button (Target set the frame instead), and it could not be targeted from Find, the map or the pilot's view, so no journey could be planned to it. It is now a body (`LPB`, `sgraBody()`: index `cfg.n + 4`, after the Lagrange points; stream particles moved to `cfg.n + 5 + slot`): a fixed point at the centre, described to the background thread as a Lagrange-type point at the origin (`vbDesc`, `lpPos`). Its factfile has Target, Frame, Centre map and Plan a journey here; the map's Sgr A\* marker and the pilot view's centre marker (when the frame is the galaxy's) target it on a click. Its frame is the galaxy's non-rotating one (`setFrame` redirects). The journey planner can put the ship in orbit round it (`jMass`, `jInsertion`: 0.1 pc by default, circular from the pull there; Kepler scaling within its sphere of influence). From the Solar neighbourhood (`scripts/v157_test.py sgra`): Cheapest 222 km/s out + 450 km/s insertion, 99 Myr; Fastest 2,994 + 2,683 km/s, 2.7 Myr; Balanced did not converge (a fall through the inner Galaxy; it is shown disabled). Accepted, the projected orbit reaches 0.100 pc from Sgr A\* at the arrival burn.

**Real dust near the Sun** (Vergely, Lallement & Cox 2022, A&A 664, A174; the EXPLORE G-Tomo maps, downloaded by the user from CDS, which blocks automated access):
- **Data** (`scripts/dust/build_dust.py` → `data/dust_cubes.json`, embedded as `<script id="dustdata">`, 2.7 MB): the 25 pc map (6 × 6 × 0.8 kpc) every 20 pc, and the 50 pc map (10 × 10 × 0.8 kpc) every 40 pc; log levels 6.6% apart from 0.05 mag/kpc (100 levels), delta-coded along X, deflate, base64. The 10 pc map (3 × 3 kpc, 233 MB) could not be copied in (the transfer timed out); it would sharpen the nearest kiloparsec if split first.
- **Decoding** (`dustLoad`, main thread, DecompressionStream) once; the cubes go to the sky-map threads (`dustcube` message) and the physics script's `dustCubeSet`. Within the boxes they replace the model's disc dust, blended over their outer 400 pc (near into far, far into the model); above |Z| = 400 pc nothing. Their frame (`dustFrameAt(t)`) is centred where the Sun is today and carried round at the circular speed there (the simulation's frame turns with the bar: `barAng`), so the Sun stays among its clouds.
- **Checks:** the tests: `scripts/v157_test.py` (22 checks; in the quick set). The axes against Taurus, Ophiuchus, Orion A and the Coalsack (dense where they are, not at mirrored positions). The A_V from the Sun to the 68 open clusters against Hunt & Reffert's (and the literature's for the five Gaia cannot see): rms of log(ratio) 0.39 (v156's model 0.68). RSGC1 A_V 22.4 (literature ~23; v156: 15, and only 3.3 applied: see below). Under-predicted: embedded or distant clusters beyond the maps' resolution or reach (IC 348 0.64 vs 2.5, Westerlund 1 5.9 vs 11.6, Westerlund 2 2.3 vs 4.5, the Arches 17 vs 30); Stephenson 2 over (19.8 vs 12).
- **Distances recorded to 33 kpc:** the sky maps recorded the optical depth only to 3.3 kpc (`DUST_D`), so everything further, stars, clusters and dwarfs, was dimmed only by the dust to 3.3 kpc (RSGC1 by 3.3 mag, which is why its supergiants glared in v156). Now also at 10 and 33 kpc.
- **Filamentary procedural dust elsewhere** (the model's clouds, `dustClouds`): the round value-noise blobs replaced by the 500 pc complexes times a ridged pattern (1 − |n|)^4 on ~170 pc and, for short steps, ~70 pc scales, flattened 2.2× along z; from a periodic 64³ table (`DN_T`, trilinear) so it costs less than the old noise; normalised to a mean of 1 (`dustNorm`). The cube's own statistics for comparison: ln ρ varies by 1.18 (s.d.) at 25 pc, midplane mean 0.80 mag/kpc, scale height ~110 pc (the model's 1.0 mag/kpc and 130 pc kept).
- **Sharper rendering:** a fine map of the optical depth to the nearest 3 kpc (`dustNearMap`, its own thread `dustNearW`; 864 × 432, 0.42°, 3× the glow map; points every 10 pc nearby, 2% of the distance further, with the finest clouds and a mild texture below the real maps' 25 pc, `dustSub`), at 50 pc … 3 kpc (`DUSTN_D`). The glow is the coarse map's light times this map's transmission over its average across the coarse pixel, so dark lanes are as sharp as the fine map. The glow canvas went from 112 columns and three blurs to 256 columns and one (its stretch scaled by the pixels' solid angle). Through a black hole's lens or the pilot's aberration, where every glow pixel is bent exactly, it stays at 112 (`lensed_star_test`: Cygnus X-1's stars drawn in 3.1 ms, as in v156; 256 columns made it 5.1). Stars use the fine map's optical depth within 3 kpc (`dustTauTo`; `dustTauLo` beyond). The fine map takes ~2.5 s (headless) and is asked for again after 2 pc of travel.
- **Cost** (headless Chromium, 1440 × 900, at the Sun): pilot frame 5.6 → 7.7 ms (glow map coordinates now interpolated between every 4th pixel, `glowGrid`; diffuse objects' glow only in their box on screen and not at all when below 1/50 of the black point).
- **Open clusters dimmed by the dust:** their stars already took the dust towards them; with the real maps and the distances beyond 3.3 kpc, RSGC1 is invisible in visible light (V ~ 28 for its supergiants).

**The telescope** (`SCOPE`, `scopeFrame`, `scopeDraw`): the pilot's zoom goes to 1,000× (`SCOPE_ZMAX`), the faintest magnitude 6.5 + 5 log10(zoom) up to 20 (`scopeLimit`; shown under the top buttons), every star brightened by as much (`SCOPE.dm`: the pools' fade near their 6.5 limit then off), the glow's surface brightness unchanged. Manual turning slows as zoom^−0.7 (1/125 at 1,000×).
- **Slices and cells:** magnitudes in slices 1.5 mag (5 log10 2) wide from 6.5; slice j's stars in cells of the sky (a cube map, 11° / 2^j) or of an object's projected plane (the same angle at its distance), each seeded by its cell, so the same stars come back at any zoom and when looking back. Field cells: the line of sight's integral (72 points, 1 pc … 80 kpc) of each magnitude bin's density (`skyComps`, `SKY_PHIN`: the naked-eye pool's populations), with the dust; colours as the pool's (`scopeCol`), reddened. Object cells: the population's bins (`SST.nb`) times the profile's share in the cell (Plummer's projected profile integrated exactly over the rectangle, `plumRect`; the LMC and SMC as inclined exponential discs). Made as time allows (6 ms a frame), kept while the ship stays within 5 pc and 20 kyr (objects: 1% of their distance). At most `SCOPE_CAP` = 15,000 drawn (the faintest dropped).
- **The glow** loses the light of the stars drawn: the field's share at the view's centre (the slices' light against all light fainter than 6.5 along that line), each object's from its bins (`SCOPE.objF`, in `sstGlow`).
- **Checks** (`scripts/v157_test.py scope`): M67 at 100×: 644 stars, 25 brighter than 11.5 (23 red giants), 74 at the turnoff (12.5–13.3); M4 at 1,000×: 23,000 in its cells, 8,400 drawn, 97% of its light in stars; the same stars after zooming out and back; towards Baade's window at 1,000×: 5,300 stars, glow 35%, frame 47 ms vs 33 ms at 1× (headless).

**Cluster markers in the pilot's view:** an open cluster is ringed only when its brightest star (its population's brightest bin or its brightest catalogue member), dimmed by the dust, is within the present limit (`ocSeen`), or when it is the target or the frame. Towards l = 30° at 1×: 9 of the 18 in view. They come back as you zoom in. (The globular clusters and dwarfs are unchanged.)

## v157.1: round cluster glows, smooth dust while warping, frame timings

- **Globular clusters' glow from afar was square** (47 Tucanae from the Sun). A cluster or dwarf smaller than a glow pixel put its light in the four nearest pixels (`glowSplat`); v156's glow (112 columns, three blurs) spread that into a round blob, v157's (256 columns, one blur) left a hard-edged square ~10–20 px across. Now such objects are drawn as a round Gaussian (`glowGauss`), sigma at least 1.2 glow pixels (their own size if larger); with the coarse glow (through a lens) as before. The large dwarfs' per-pixel glow is evaluated in blocks of at most 2 × 2 pixels (was up to 4 × 4), under a quarter of their scale, so no blocks show. Check: the light 1, √2 and 2 glow pixels from 47 Tuc's centre falls 0.75, 0.56, 0.31 (a round profile).
- **The sharp dust stuttered while warping.** It was one map at a time (~2.5 s each), swapped in at once when the next came and asked for only after 2 pc of travel, so nearby clouds jumped with the parallax. Now (`dustHi.maps`, `dustHiBlend`, `maybeDustNear`) as the glow's maps:
  - kept in pairs and **cross-faded by time** (the glow's transmission and the stars' optical depths, `dustTauTo` → `dustTauHi`);
  - each **asked for ahead**, at the point of the projected orbit where the ship will be ~3 pc on (in the dust's own frame, `dustLoc`: the boxes turn with the Sun's circular motion) from the last, no sooner than the thread can make it;
  - **coarser when fast** (`dustHiRes`: the finest whose making the ship crosses in under 3 pc; the ship's speed through the dust from its own velocity);
  - a map that comes late, or a finer one at rest, **fades in over 0.4 s** instead of being switched to;
  - where the two maps blended lie more than ~4 pc apart (or the ship has run past the last), **the sharp detail fades out** (by 30 pc; eased over 0.5 s, `al`): at 10 Myr/s and above the dust is the glow map's smooth dust, sharp again as the ship slows.
  - Measured (the optical depth to 500 pc on a 20 × 20 grid in view, frame to frame): v157 changed in 1 frame of 185 at 0.1 Myr/s (a jump of 62‰) and 7 of 200 at 1 Myr/s (up to 156‰); now a little most frames, at most 0.2‰ and 2‰. The whole glow's largest frame-to-frame change: 0.1 Myr/s 7 → 1.7‰, 1 Myr/s 40 → 14‰, 10 Myr/s 65 → 47‰.
- **Frame timings** (Shift+T, or Display settings → Frame timings): the last 5 s of intervals between frames, separately while the view turns and while it is still (median, 95%, worst, share over 20 ms), and the glow's redraw time in the pilot's view, above v135's list of the slowest frames. For judging the stutter on turning (the glow is redrawn every frame while turning, and since v157 has ~5× the pixels): to decide between a lower-resolution glow while turning and drawing the glow with WebGL.
- Tests: `scripts/v157_test.py v1571`.

## v158: the glow on the graphics card, the planner's routes named by their real costs, open clusters' light, the streams checkbox

**The glow drawn with WebGL** (`GLG`, `glgInit`, `glgRender`; the stutter on turning). The user's Frame timings (Safari, v157.1): the glow alone ~12 ms each turning frame, over a 60 Hz frame with the rest. Where the glow is plain (from the sky maps; not through a black hole's lens or the pilot's aberration, which stay on the CPU code), it is now drawn per screen pixel on the graphics card (WebGL2, one full-screen triangle):
- the sky maps and the sharp dust's maps (transmission and coarse-pixel mean) are uploaded as half-float textures once, when they arrive (each scaled by its largest value; dropped when no longer blended); each frame only the view, the blend weights, the tint, the gain and the sharp detail's strength are sent;
- per pixel: its direction, the two maps blended (bilinear, as `sampleMap`), the sharp dust's ratio (as `sharp()`), the clusters' and dwarfs' light (still made by `sstGlow` on the CPU at 256 columns, blurred once and uploaded, only when there is some), the tone curve and the capped alpha of `glowCompute`; no blur pass (the maps are sampled smoothly);
- into an offscreen WebGL canvas of up to 1,024 columns (was 256), then onto the main canvas; the stars, markers and labels unchanged;
- falls back to the CPU code without WebGL2 or on a lost context (and back to WebGL when it is restored); **Display settings → "Glow on the graphics card (WebGL)"** (on by default; remembered) switches it off.
- **Checks** (`scripts/v158_test.py glow`): against the CPU glow pixel by pixel (the WebGL image averaged over each of the CPU's 256-column pixels, the tone's largest channel, 0-255), in six directions (the centre, Cygnus, the anticentre, the pole, Orion, Ophiuchus): median differences 0.6-2.5, 95% under 7.5, the means within 1.4. The frame time on a graphics card cannot be measured headless (SwiftShader draws WebGL on the CPU): **to be checked in Safari** with Frame timings (Shift+T), the setting on and off.

**Journey planner: routes named by their real costs** (reported by the user: "Cheapest" could cost more than the others).
- The orbit's arrival burn on the coarse grid is now estimated from energy (`jArrEst`): the ship falls into the target's well to the orbit's radius, v_peri = sqrt(v_rel^2 + 2 v_circ^2), less v_circ (was |v_rel - v_circ|). From the Sun to an orbit of 0.1 pc round Sgr A*: estimates 5,704 / 3,105 / 637 km/s against real totals 5,677 / 3,110 / 672 (all within 6%).
- Once all three are worked out (`jRename`), they are named by their real totals and arrival times: Cheapest the least total, Fastest the soonest of the others (one that is both: "Cheapest and fastest"), Balanced the rest; one that failed is shown disabled as "No route"; the chosen route stays chosen.

**Open clusters' light scaled to their measured integrated V** (the roadmap's "young, massive clusters too faint"; agreed with the user: both ways, the light only where too bright).
- **Data:** Kharchenko et al. 2009 (A&A 504, 681; J/A+A/504/681, 650 clusters' integrated magnitudes, read through VizieR in the user's in-app browser: `data/oc_integrated_k09.tsv`): 57 of the 68 (not the Hyades, Westerlund 1 and 2, NGC 3603, RSGC1, Stephenson 2, the Arches, the Quintuplet, NGC 6791, NGC 188, Berkeley 17).
- **Compared** (`scripts/oc_light.py` → `data/oc_light_game_v1571.json`): the light of each cluster's stars as drawn (whole stars per magnitude bin, with its catalogue members), against the intrinsic M_V the measurement implies at the game's distance with Hunt & Reffert's A_V. The Double Cluster was 3.4 and 3.9 mag too faint, the Jewel Box 0.6, NGC 457 1.2, NGC 581 1.0, NGC 6913 2.1; but ~30 were 0.7-2.4 mag too **bright** (M34 2.4, M6 2.3, Blanco 1 2.2, NGC 2516 1.8, the Pleiades 0.9): with Hunt & Reffert's masses, the MIST population's average light is more than these real clusters have (they lack the B stars the average expects, so the game also drew extra sampled bright stars beside the real catalogue members). rms over the 57: 1.53 mag.
- **Changed** (`build_open_clusters.py`, `v158_light`; where off by more than 0.6 mag): too bright within 1 kpc: the population's light (`lsc` < 1, its star counts scaled; the mass, for gravity, kept); too faint beyond 1 kpc (Gaia's members miss much of a distant cluster): the mass with the light, by at most 5x (NGC 457 5,475 → 17,014 Msun; NGC 581 1,262 → 3,159; NGC 6913 455 → 2,275; the Jewel Box 3,926 → 7,076), the rest as light; the Double Cluster's mass from Currie et al. 2010 (ApJS 186, 191: at least 20,000 Msun in all, split as Hunt & Reffert's: 11,838 and 8,162, was 2,402 and 1,656), the rest of its light (4.5x and 7.1x) as `lsc`. A second pass (`data/oc_light_game_pass1.json`) corrects for the stars being drawn in whole numbers. Left: beyond 1 kpc and too bright (K09's photometry, to V ~ 12, misses much of a distant or crowded cluster: NGC 6231 4.7 against the 2.6 usually quoted, M11 7.9 against 5.8); within 1 kpc and too faint (Collinder 135, Ruprecht 147, Mamajek 1, NGC 752, NGC 2264: their light is one or a few bright stars, pi Pup, S Mon, eta Cha, that scaling would multiply); IC 348 (one or two B stars: the light jumps as it is scaled).
- **Result:** 26 changed, within 0.4 mag of the measured but for Melotte 20 (its catalogue members, alpha Per, alone are brighter: -0.9), Blanco 1 (-0.5) and NGC 2547 (-0.35); rms of the 26: 1.71 → 0.40 mag. The Double Cluster: 64 stars of M_V -5 or brighter between them (V ~ 8.4 there; the real pair has a dozen supergiants at V 6.5-8), was ~1 each. The Pleiades' light 0.43x (V 0.98 → 1.64; K09 1.87).

**Stellar streams: a checkbox again** in Display settings (was a drop-down Off / Stars since the lines were removed in v153).

- **A software renderer** (SwiftShader, llvmpipe: WebGL drawn on the CPU) is recognised from the renderer's name, and the WebGL glow is then off by default (it was ~3x slower than the CPU code headless); the setting can still turn it on. `glowImage()` returns the glow last drawn (either way) for the tests.

Tests: `scripts/v158_test.py` (parts streams, planner, oc, glow; 21 checks; in the quick set). `v152_test`, `v153_test` (the streams setting), `v157_test` ("Cheapest and fastest") and `smoke_test` (`glowImage()`) updated. The quick set: 35 of 36 (smoke_test, v155_test and v158_test passed on their rerun); `node_test` fails at "point, fire, cut off" (`node.remI0` undefined: the burn not yet armed), as it does on v157.1 unchanged: not from this release.

## v158.1: the WebGL glow's occasional long frame

The user's Frame timings in Safari with the WebGL glow (v158): turning median 17.0 ms, 95% 18, but now and then a frame of ~80 ms. Two likely causes, both on the main thread:
- **New arrays every redraw:** the clusters' and dwarfs' light (256 columns, RGB: ~0.5 MB) was scaled into a new array and sent as a new texture image at every redraw, i.e. every frame while turning, so the garbage collector had a lot to clear. Now the scaled copies go through one reused buffer, and that texture is updated in place (`texSubImage2D`).
- **Whole maps sent in one go:** a new sharp-dust map (864 × 432, 1.5 MB as floats, converted to half floats by the driver) was scaled and uploaded in the frame it was first needed. Now (`glgTex`, `glgMore`) a new map's rows go up in slices, 65,536 texels a frame (`GLG_SLICE`: an 864 × 432 map in 6 frames), while the map before it is still shown. A map is blended in only once all of it is there; until then the blend stays on the map before. The map shown now, or the next one once its weight passes a half, is finished at once.
- **Frame timings:** the slowest-frames table now also shows the glow's time and its uploads to the graphics card in that frame (`glow`, `upld`; part of `draw`), so a long frame can be put down to them or not. With WebGL the glow's time is recorded every frame (it draws every frame).
- Tests: `scripts/v158_test.py glow` (a new map ready after 6 frames, 75 rows a frame; the buffer and the clusters' texture reused).

## v158.2: open clusters' stars from Gaia's members, 47 Tucanae round when zoomed, the long frames broken down

**Open clusters within 1.6 kpc: their stars brighter than V = 13 from Gaia's members** (the user: M35, M36 and others looked less populated than through a telescope). v158 had scaled each too-bright cluster's whole population down to Kharchenko et al. 2009's integrated light, so its fainter stars went too: M34 had 39 stars brighter than V = 13 against Gaia's 139 members, M35 154 against 273, NGC 2516 118 against 440.
- **Data:** Hunt & Reffert 2023's members (A&A 673, A114; J/A+A/673/A114/members, read through VizieR in the user's in-app browser) of the 45 clusters within 1.6 kpc, those brighter than V = 13 counted in half-magnitude bins (V from G and BP-RP by Gaia DR3's relation): `data/oc_gaia_lf_hr23.json`.
- **Used** (`build_open_clusters.py` → `vLF`, `vDM`; `sstInit`) for the 37 of them older than 20 Myr (the youngest, embedded ones have few Gaia members: NGC 2264, NGC 2244, NGC 6530, NGC 6231, NGC 6531, IC 348, NGC 2232, Mamajek 1): the counts, placed by apparent magnitude with the distance and Hunt & Reffert's A_V, replace the population's where its stars would appear at V = 4-13 (brighter, Gaia saturates: the population's and the catalogue's stars as before); fainter, the population as its mass makes it. No other scaling for these (no `lsc`), masses unchanged.
- **Result:** stars brighter than V = 13 [game, Gaia]: M35 278 / 273, M36 71 / 62, M37 277 / 266, M38 152 / 145, M34 139 / 139, M41 185 / 185, M47 162 / 163, the Pleiades 309 / 311, NGC 2516 445 / 440, M7 370 / 368, M6 176 / 175, NGC 3532 585 / 584, Praesepe 248 / 249. (M36 has few: it is young, ~25 Myr, and sparse.)
- The distant ones keep v158's scaling to K09 (the Double Cluster, the Jewel Box, NGC 457, NGC 581, NGC 6913).

**47 Tucanae square past 3.5x zoom** (the user). v157.1 drew a cluster under half a glow pixel across as a round Gaussian; from half a pixel to ~2 its Plummer profile was sampled at the pixels' centres (nearly all its light in one pixel) and box-blurred once, a square. Now the Gaussian until 2 glow pixels across, and the single blur of the 256-column glow (and of the clusters' light for WebGL) is the 1-2-1 kernel (separable binomial, so round) instead of the 3-pixel box. Check (`v158_test.py tuc`): the light at 2 and 3 glow pixels from 47 Tuc's centre, diagonal over axis, at 1x, 3.5x, 5x and 8x: 1.00 and 1.09 (v158.1 at 3.5x: 1.28 and 2.1).

**The long frames broken down.** The user's Frame timings after v158.1: still a frame of 76 ms now and then, 72 of it in the glow with no map upload. The slowest-frames table now splits the glow's time: `clus` (the clusters' and dwarfs' light, `sstGlow`), `add` (its blur and upload), `gl` (the WebGL calls), `blit` (the copy of the WebGL canvas onto the screen's canvas), `upld` (map uploads).
- Tests: `scripts/v158_test.py` (parts streams, planner, oc, glow, tuc). The quick set: 36 of 36 (lensed_star_test passed on its rerun; node_test passed this time).

## v158.3: open clusters' unresolved light as glow; dust checked

**The user:** from the Sun, M35, M36 and M39 showed none of their bright stars, perhaps the dust. **Not the dust:** the game's A_V to them from the Sun is 0.58, 0.82 and 0.15 against Hunt & Reffert's 0.59, 0.79 and 0.07. Their brightest stars are V ~ 7-8 (M35's brightest Gaia member V 7.0, M39's ~6.7 in the game), below the naked eye's 6.5, so at 1x none is drawn, as in reality; from 3x (limit 8.9) they appear (M35: 19 at 3x, 216 at 10x). What was missing is what the eye does see: a faint patch. Since v155 an open cluster had no glow at all, its stars only.
- **Now** (`sstGlow`, `ocFaint`): an open cluster glows with the light of its stars too faint to be drawn at the present limit (the naked eye's, or the telescope's at the zoom): the share of its population's light in stars fainter than the limit, at its distance and through the dust; as the globulars' (a round Gaussian when small, its Plummer profile when larger). M35 at 1x: +87% on the sky behind at its centre; at 10x a quarter of its light is left as glow, the rest drawn as stars.
- Its light (`S.LV`) is now its population's as drawn (after v158.2's Gaia counts; it was still the mass times the light per mass), for the glow and the exposure.
- Tests: `scripts/v158_test.py ocglow`.

**The long frame** in the user's v158.2 screenshot: 54 ms, the gap (the browser busy outside the page's own work) 67, draw 36 of which the glow 17 (the clusters' light 9, its upload 2, the WebGL calls 0, the copy 1, map uploads 1). So not the WebGL glow: the browser itself (garbage collection or compositing) and the rest of the drawing; 1% of frames over 20 ms. Queued: fewer allocations per frame in the drawing.
- Tests run: v158 (passed on its rerun, with the 47 Tuc tolerance at 3 glow pixels widened to 15%), v157, v156, v155, smoke, sstars, glare_edge, lensed_star: 8 of 8.

## v158.4: the telescope's cluster stars where the cluster is; v158.3's glow removed

- **v158.3's open-cluster glow removed** (the user: the open clusters were meant to have no glow; the complaint was their look when zooming in, not to the naked eye).
- **The real fault, since v157: a cluster's or dwarf's telescope stars were spread over cells far larger than it.** The telescope's object cells are 11 deg / 2^j across for slice j (1.5 mag each from 6.5), so for the brighter slices many times a nearby cluster's size. Within a cell a star was placed at a uniform point kept with the Plummer density's odds, 12 tries, else left uniform, so in a large cell almost every star stayed uniform: M35 at 15x drew only 17 of its 216 stars within its scale radius (its profile puts ~108 there), the rest spread over a degree or more, lost among the field's. Now (`scopeObjCell`) a star is drawn from the Plummer projected profile itself (R = a sqrt(u / (1 - u)), any angle) and kept if it falls in the cell, which is exact (the cell holds the share `frac` of them); where a cell holds under 2% of the cluster (it would rarely hit), the density-weighted tries as before, 64 of them. M35 at 15x: 112 of 213 within its scale radius, 175 within twice it (Plummer: 50% and 80%). The globulars' and dwarfs' telescope stars (also Plummer) are fixed alike. Test: `v158_test.py scope`.
- Tests run: v158, v157, smoke, sstars, v155: 5 of 5.

## v158.5: clusters' stars go round within them on the map and in the telescope

**The user:** on the map, while warping, an open cluster's (or a globular's) stars did not move relative to it (only its real catalogue stars did). Both the map's stars (`ocMapStars`, `satMapDetail`) and the telescope's (`scopeObjCell`) were fixed offsets from the centre, so the cluster moved as a rigid pattern. (The pilot's view's own pool of stars, to the naked eye's limit, already moved on leapfrog orbits.)
- **Now** (`clOrbits`, `clPos`, `clOmega`): each such star goes round the centre on a circular orbit at its own radius, in a seeded random plane, at the angular speed of a circular orbit there, Omega(r) = sqrt(M(<r) / r^3): a Plummer sphere's M(<r) = m r^3 / (r^2 + a^2)^1.5 for the clusters (the physics' mass and scale), the Hernquist halo's m r^2 / (r + a)^2 for the dwarfs. Each keeps its radius, so the profile is unchanged. The LMC's and SMC's discs are left still.
- **The telescope's stars** were offsets in the plane of the sky only: each now also has a depth along the line of sight, drawn from the Plummer density at its projected radius (z = s tan t, s^2 = a^2 + R^2, t with odds cos^3 t), so it can orbit in 3D.
- **Each object's own clock** (`clClock`): it follows the game's time but advances at most 0.4 rad of the orbit at a fifth of the stars' scale radius in one frame, so at high warp the inner stars turn in slow motion rather than jumping about. Periods at the scale radius: the Pleiades 22 Myr, M35 15 Myr, 47 Tucanae 1.3 Myr.
- Tests: `v158_test.py orbits` (the Pleiades' map stars move, radii kept to 1e-16; 47 Tuc's clock held to 0.4 rad; M35's telescope stars move). `v155_test` updated (`OC_MAP`'s new form).
- Tests run: v158, v157, v156, v155, smoke, map_hover_zoom, sstars: 7 of 7.

## v159: open clusters from Gaia DR3 cone counts, cluster stars within the tidal radius, the planner's hang near Sgr A*, and the queued fixes

**Open clusters' bright stars from Gaia DR3 cone counts** (the 26 clusters v158.2 did not set from Gaia's member lists: beyond 1.6 kpc, or young and embedded).
- **Data** (`data/oc_gaia_cone_dr3.tsv`): read from the Gaia archive's TAP service (gea.esac.esa.int, `gaiadr3.gaia_source`; VizieR was too slow again) through the user's in-app browser. Per cluster: a cone of 4 Plummer scale radii (NGC 7789: 3, the larger circle timed out) and a field annulus at 8-10.6 (three times the cone's area; other clusters' cones left out, overlapping cones (h and chi Persei, Trumpler 14 and 16) shared by the nearer in scale radii); G < 13.5, V from G and BP-RP; stars kept within 1.6 x max(0.5 mas/yr, 5 km/s) of the cluster's proper motion and within ~3 sigma + 15% of its parallax, the same cut in the field (the counts with no cut agree within the noise, ~2x noisier).
- **Used** (`build_open_clusters.py`, `v159_cone`; `sstInit`): the cone's counts less the field's, over the Plummer share in the cone (16/17), as v158.2's `vLF`, from V = 0 (`vLo`; Gaia is complete there; the game's catalogue stars in a cone, Atik in front of IC 348, taken out) to `vHi` (13, or the faintest whole magnitude where the field is at most half the cone: NGC 2232 9, NGC 581 and NGC 6913 12); fainter, the population as the mass makes it. Only where the cluster stands clearly above the field (excess > 3 sqrt(field + 1)): not Westerlund 2, NGC 6791, Berkeley 17 (Gaia sees ~0 of them brighter than V = 13; left as they were). 23 clusters.
- **Replaces v158's scaling** for these: no light scaling (`lsc`) left. **Masses** (agreed with the user): the four v158 had scaled up with Kharchenko et al. 2009's light back to Hunt & Reffert's (NGC 457 17,014 -> 5,475 Msun, NGC 581 3,159 -> 1,262, NGC 6913 2,275 -> 455, the Jewel Box 7,076 -> 3,926): Gaia's counts fit those (NGC 457's scaled mass made 290 stars brighter than 13 against Gaia's 57). The Double Cluster keeps Currie et al. 2010's (its population makes ~1.4x Gaia's counts).
- **Result** (stars brighter than V = 13, game [v158.5 -> v159], Gaia): h Persei 1,106 -> 196 (190), chi Persei 1,194 -> 133 (127), the Jewel Box 242 -> 128 (127), NGC 457 290 -> 60 (57), NGC 6231 156 -> 210 (211), M11 161 -> 196 (192), the Eagle 147 -> 62 (57), NGC 3766 160 -> 211 (223), Trumpler 16 42 -> 114 (115), NGC 2264 29 -> 48 (50), NGC 7789 51 -> 91 (100). The Double Cluster's brightest: Gaia's members in the cones, V 6.4-6.7 (the real pair's other supergiants lie further out, in Per OB1).

**Cluster stars only within the tidal radius** (`clRJ`, `clU`, `plumInBallT`, `plumRectT`, `plumSigT`). The Jacobi radius r_J = (G M / (Omega^2 - d^2 Phi/dr^2))^(1/3) (in the plane 4 Omega^2 - kappa^2) at each cluster's place, in the game's axisymmetrised potential along its radius: the Pleiades 14 pc (5.2 scale radii), M35 24 pc, the Hyades 10 pc (3.0: 15% of an untruncated Plummer lies beyond), 47 Tucanae 131 pc. Each cluster's Plummer sphere is now sampled truncated there, renormalised (counts and light unchanged): the map's stars (`ocMapStars`, `satMapDetail`), the pilot view's pool (`sstFrac`, `sstProfilePos`, `sstProfRho`, `sstRhoMax`; a pool star that orbits out beyond r_J is replaced inside), the telescope's cells (the truncated sphere's projected profile over the cell: plumRect less the part beyond r_J, 16 x 16 Gauss-Legendre points; stars drawn as points of the truncated sphere, their depth from the same). Before: out to 17 (map), 27 (pool), 10 (telescope, projected) scale radii. Escapees and tidal tails are not modelled; the dwarfs and the LMC/SMC discs unchanged.

**Map: open-cluster names placed in order** (the user: they crowded the view near the Sun). The clusters' and dwarfs' names (not the target's or frame's, drawn first) are placed after the markers, brightest as seen from the ship first (big dwarfs ahead), each skipped where its text box would overlap one already placed, at most 12 open clusters' names in view (`MAP_OC_NAMES`); the rest are named on hover or as the map zooms in.

**Journey planner: a flyby of Sgr A* at 1 AU never finished** (the user). Reproduced: the grid was fine (10 s), but the Fastest route's full working-out ran for minutes (every try of the shooting integrated the whole pass at 12 r_s and ~0.4 c, then up to 8 more solves turning the pericentre) and the other two failed; `J.busy` stayed set, so the progress bar never completed and Plan stayed disabled ("Plan sometimes does nothing").
- **A pass deep inside Sgr A*'s sphere of influence** (closer than 0.025 pc, flyby or orbit; `jSgraRoute`, `jSgraGN`, `jSgraEL`): the route is shot only to an entry point 0.05 pc from the hole, at t_A - T(q -> 0.05 pc), aimed where the pass has its pericentre at q, and worked out analytically inside in the generalised-Newtonian law the ship flies by there (Tejeda & Rosswog's conserved E and L: q from 2 (E + M/r) = L^2 (r - r_s)/r^3, the time and angle to it by quadrature); iterated as the approach settles, then checked from the shot's own state. An orbit's insertion burn: to the GN circular speed at q. The panel shows the closest approach.
- **Result** (from the Sun): the three routes of a 1 AU flyby in ~10 s; flown through the pass in the game's own steps: 0.999, 1.004, 0.998 AU (pericentre times within 1e-5 of the flight). 200 AU and an orbit of 10 AU likewise.
- **Too close:** a pass within 2.2 r_s (0.19 AU) is refused with the reason (the GN law captures a slow approach within ~2 r_s); within 10 r_s a note that the pass is strongly relativistic.
- **Cancel:** while planning, Plan is Cancel (the threads stopped; the routes worked out so far kept). **Time limits:** a route's full working-out 45 s, a row of the grid 90 s (`J_JOB_S`); one that runs over, or whose thread fails, counts as failed and the panel finishes (the thread replaced). **Plan always starts or says why:** never disabled (no target: "Pick a target first").
- **A failed route replaced by the next best** (`jRetry`; the user's case from an orbit round the Sun to one round Rigel, not reproduced with the defaults, tested by forcing failures): the next cell by the grid's estimate for its kind (Cheapest the next cheapest, Fastest the next soonest, Balanced the next best balance), not tried, not held by another route, not next to a failed cell; up to 4 tries and 150 s; "No route" only when none converges. Then named by their real totals (v158).
- **The porkchop plot** marks the cells whose full working-out failed (greyed, a small x); the routes worked out are ringed.

**Targeting by clicking with the markers off:** clusters and dwarfs whose markers are off (and open clusters whose stars are too faint to be marked) are still hits on the map and in the pilot's view (`hid`), behind any drawn one (10 px).

**Find on a new launch:** back to "All", the search cleared (`findFresh`); an x at the right of the search field clears it.

**Manoeuvre planner:** Warp, Point and Reset on one row; Execute (Execute all) on its own row, full width, no taller. **Accepting a journey opens the manoeuvre planner**, beside the journey planner.

**The present and planned orbits** (the user: during a journey's first burn the projected orbit flipped between the ellipse and the escape orbit). Two causes: a burn under way was left out of the projected orbit, and the path thread's first look (v150: shown 0.3 s into a long build) has no burns, so during a burn (rebuilt every few frames) the shown orbit alternated. Now:
- the orbit with the burns to come (planned) is drawn from the first burn's point in the journey's green (#a6ff4d), the orbit without them (present: coasting from now, `path.old`) solid cyan (was dashed, faint);
- a burn under way: the rest of it is a burn at the orbit's start (`nodeForPath`, basis 'vec'), so the planned orbit includes it and the present one is the coast from now; `pathNodeK` 0 while armed;
- a first look no longer replaces an orbit shown with its burns. No extra work for the path thread (the present orbit was already computed as `path.old`).

**Between a journey's burns the ship points at the target** (SAS to the target after each of its burns while another follows), unless the pilot chooses another attitude: an SAS mode, or turning by hand (the SAS then holds the attitude turned to, 'kill'), kept until the next burn (`sasAuto`).

**E-L_z panel near Sgr A*:** `elzOf` uses the generalised-Newtonian energy and angular momentum (the velocity weighted by f = r/(r - r_s) within 1e7 r_s of the hole; unchanged far away). A pass at 2.9 r_s: E constant to 1.3e-5 of GM/q and L_z to 7e-7 (v^2/2 swung by 0.34 of GM/q).

**Roll at full speed when zoomed in:** pitch and yaw keep v157's zoom^-0.7; roll (which turns the view about its centre) does not.

Tests: `scripts/v159_test.py` (parts oc, tidal, labels, sgra, retry, cancel, ui, click, elz, roll, burn; in the quick set).
- Tests run: the quick set, 37 of 37 (v157_test passed on its rerun; `v157_test` counts only the drawn hits since v159's hidden ones, `v158_test` updated for v159's open clusters and waits for the telescope's cells to be made again after warping). node_test passed.

## v159.1: every open cluster's name that fits; the map after leaving a sphere of influence

- **The map's names:** v159's cap of 12 open-cluster names removed (the user); they are still placed brightest-first (as seen from the ship) and skipped where they would overlap one already placed. Near the Sun at ~700 px/kpc: 26 names, none overlapping.
- **The map opened very zoomed in on empty space** (the user: from Earth's orbit, a journey's flyby of a globular cluster flown, the map opened once the ship had left the Sun). On leaving a body's sphere of influence the frame goes back to the galaxy's, and the view had been kept as it was (`keepView`): zoomed in to AU scale round the Sun, fixed in the galaxy's frame while the Sun moved on. Now (`focusLeft`), unless the ship is still on the map being watched, the map is centred on the ship, at least 1 kpc across half the screen (the galaxy's frames do not follow the ship, which crosses them at ~200 km/s: zoomed in to the ~1 pc it had gone from the Sun, it was off the screen again within seconds).
- The manoeuvre planner's hint no longer says the orbit without the burn is dashed (green with the burns, cyan without, since v159).
- Tests: `v159_test.py` (labels updated; new part `leave`).
- Tests run: v159, smoke, frames, frame_keep, map_hover_zoom, v157, node, v158: 8 of 8.

## v160: the near dust drawn live on the graphics card, the procedural dust calibrated (with bubbles), round dwarfs and clusters, Earth where it is, Sgr A* clickable

**The dust while flying** (the user, 28 Oct: on a plunge from the Sun to Sgr A* the dust changed at regular intervals, with a smoothed grid showing). The dust was drawn from sky maps made every so often from points ahead on the path and cross-faded (the glow's maps and v157's sharp near-dust maps), so near clouds faded out and in at the maps' cadence instead of moving with the parallax; and the cubes and the procedural table were interpolated trilinearly (creases along the grid).
- **Marched live** (`GLD`, `glgDustMarch`, `GLD_FS`): with the WebGL glow, each frame the dust to 3.3 kpc is marched on the graphics card from the ship's own place, per pixel of a target at half the glow's resolution, through the same dust as `dustAt` (Vergely et al.'s two cubes in their turning frame; the model's disc, bar lanes and central zone, its clouds and bubbles), recording the transmission to each of 7 distances (`SH_D`: 50, 100, 200, 400, 800, 1,600, 3,300 pc).
- **The maps' light in distance shells** (`skyMap`: `sh0`, `sh1`): each pixel's light emitted between those distances, each dimmed only by the dust from its own shell's inner edge on. The glow's shader dims each shell by the live dust in front of it (`val = Σ J_k T_k`). Checked: the shells dimmed by the map's own dust add up to the map's light (within 0.5%). No cross-fading: the parallax is exact and continuous; beyond 3.3 kpc the maps' own dust (it changes slowly). Physically, light from in front of a cloud is no longer dimmed by it (v157's sharp maps dimmed all of a pixel's light by the ratio).
- **Smooth sampling:** the cubes and the procedural table (`DN_T`) are 3D textures sampled as cubic B-splines (8 linear fetches; Sigg & Hadwiger 2005) within ~700 pc (where a cell spans many pixels), trilinear beyond; no creases.
- **Fine wisps** below the cubes' 25 pc: the table's ridged pattern (thin ridges of noise on ~35-70 pc and ~10-20 pc lattices; `GLD_SUB`, a factor of mean 1), scaled by the local density and fixed in space, faded out where the steps are longer than they are; in the model's clouds (which have the coarser already) the finer.
- **Steps on planes fixed in space** (across each line of sight's main axis; 5 pc apart near the ship, doubling with distance to ~3% of it, only at planes the coarser set shares): as the ship moves the sampled points slide along those planes, so distant dust sampled coarsely doesn't shimmer. Moving 0.5 pc at a time towards Taurus: the transmission to 1.6 kpc changes by 0.8 per mille on average each step, evenly (largest 12 per mille), with no jumps.
- Marched again only when the view, the ship or the dust's frame changed; the bubbles' cells are a texture, the clouds' value noise the same integer hash as the CPU's; the march's resolution drops (to a quarter of the glow's) while the frames are slow and comes back when they are quick (`GLD.q`; shown in Frame timings).
- **Display settings → "Live dust on the graphics card"** (on by default; remembered). Without WebGL2 float targets, with it off, or through a lens, v157's maps as before. The stars' dimming still comes from the near-dust maps.
- Checks (`v160_test.py live, smooth, shells`): the GPU's optical depths against `dustAt` integrated finely along the same lines (centre, Taurus, Cygnus): within ~30% + 0.05 (B-splines and wisps); the live glow's mean brightness within 2 (of 255) of the CPU glow's. **To check in Safari:** Frame timings (Shift+T) with the setting on and off (headless, the software renderer takes seconds per march).

**The procedural dust calibrated to the real maps** (`scripts/dust/calib/`): measured within 1.5 kpc of the Sun, where the 25 pc map is best resolved (its outer parts lose dust: the box's mean 0.63 mag/kpc against 1.0 within 1.5 kpc), with the procedural field smoothed to the same resolution:
- **Bubbles** (`dustBubbles`; agreed 29 Oct): cavities blown by supernovae and massive stars' winds, nearly empty (4%), their dust swept into a wall (a Gaussian shell holding the mass taken out, ~2.1x at its peak); a large one in each 1 kpc cell (150-480 pc in radius, centred within 60 pc of the plane: the largest break out of the dust layer) and smaller ones in 60% of 333 pc cells (50-150 pc). Fixed in space.
- **Clouds:** the 500 pc complexes stronger (1.3 → 1.5), the 165 pc and 67 pc ridged patterns 2.4 → 2.8 and 1.6 → 2.2; not flattened along z (v157: 2.2x; the map's vertical correlation 0.86, 0.63, 0.41 at 20, 40, 60 pc: now 0.88, 0.66, 0.39; flattened, 0.83, 0.55, 0.26).
- **The disc:** midplane 1.25 mag/kpc (was 1.0; the map within 1.5 kpc 1.0-1.3), scale height 115 pc (was 133; the map 107-123 pc).
- **Result** (smoothed to 25 pc; the real map in brackets): ln density's spread 1.18 (1.25; v157 0.68); cavities below a tenth of the mean 12% of the volume within 100 pc of the plane (13%; v157 0.3%), 54, 14 and 6 wider than 80, 150 and 300 pc in 3 x 3 kpc (22, 11, 6), up to ~470 pc (~490); variance of ln density at 80-160, 160-320, 320-640, 640-1,500 pc 0.058, 0.26, 0.39, 0.71 (0.049, 0.14, 0.24, 0.49).
- **Seen from 8 places within 1 kpc of the Sun** (the real cubes, against the procedural field there instead; `skycmp2.py`): A_V to 800 pc in the plane 0.59 ± 0.22 (0.65 ± 0.22), to 3 kpc 1.83 ± 0.36 (1.80 ± 0.39), at |b| 15-30° 0.28 (0.29); the sky with A_V > 0.3 within 200 pc 8% (11%); the dark lanes' contrast (s.d. of ln A_V to 3 kpc along the plane) 0.54 (0.55). The nearest clouds are still smaller on the sky (correlation length 34° against 51°; the map's 25 pc smoothing widens its near clouds). Screenshots from the Sun (real and procedural), L4 and L5: `shots/v160_*.png`.

**Round dwarfs and clusters** (the user, 29 Oct: NGC 2808 square at 36x from the Sun; the SMC rectangular at many zooms):
- **The SMC and LMC** were in the sky maps (1.25° pixels, sampled bilinearly): the SMC, a few pixels across, came out a rectangle. Seen from outside them (`sstBigNear`: beyond 8 disc scale lengths, or 30 scale radii) they are now drawn per glow pixel as the other dwarfs are (`sstBigGlow`): the LMC's disc as a thin inclined exponential disc (the column Σ(R*)/|n·e| where the line crosses its plane; integrated along the line, with its Gaussian layer, when nearly edge-on; eased off to 10 scale lengths), the SMC as its Plummer sphere (`sstPlumGlow`); each map records which it holds and the glow draws the rest of the blend. Their half-light contours are ellipses within 2.6% (SMC at 1x, 10x, 36x; LMC at 1x, 3x, 10x).
- **The clusters' and dwarfs' light in the WebGL glow** (256 columns, ~5 screen pixels each) sampled as a cubic B-spline (`bspl2`) instead of bilinearly (a diamond or square): NGC 2808 at 36x, its 40% contour 12.25 px along the axes, 12.75 along the diagonals.

**Earth's orbit start: where Earth really is at launch** (`embKepler`, `earthState`). The Earth-Moon barycentre (agreed) on its osculating ellipse from JPL's approximate Keplerian elements (Standish, table 1, 1800-2050) at the moment of launch, ecliptic and equinox of J2000 → galactic → the game's axes; the velocity the Kepler orbit's in the game's Sun mass, so the orbit flown is that ellipse (0.983-1.017 AU, 29.3-30.3 km/s). Was a circle of 1 AU at the mean longitude (~2°). Checked against SOFA's `epv00` and `moon98` (the barycentre = Earth + Moon / 82.30; `scripts/earth_check.py`, 8 dates 1990-2049): within 12 arcsec, 7,200 km and 0.002 km/s. (JPL Horizons cannot be reached from the workspace.)

**Fix: Sgr A* can be clicked in the pilot's view in every frame.** In a cluster's or dwarf's frame its marker pushed no hit, so a click on it took whatever was nearest (from 47 Tucanae's frame, the Quintuplet). Its marker now pushes one in every frame, and its hits have 4 px in their favour (`pri`), so a click on its diamond takes it rather than an S star or the centre's stars beside it. Checked from the Sun, beside it (S2's orbit) and in 47 Tucanae's frame.

Tests: `v160_test.py` (parts proc, shells, live, smooth, shapes, earth, sgra; in the quick set), `earth_check.py`.
`patch_test` and `v155_test` updated for Earth's eccentric orbit (its radius 0.983-1.017 AU; the patched orbit's radius against the full integration's allows e times the phase's drift); `v158_test` compares v158's glow with the live dust off. The quick set: 38 of 38 (patch_test after its update; v155_test and node_test passed on their rerun: node_test's "point, fire, cut off" flaky as before).

## v160.1: white blocks in the glow near the LMC

- **Fix: large white blocks in the pilot's view** (the user, 31 Oct: 3.4 Gyr into a flight, ~12 kpc from the LMC, looking towards the centre). Reproduced 3.45 Gyr on from the Sun's start, the ship placed as in the screenshot, with the LMC (which has come in on its orbit) 7.5 kpc away: one sky-map pixel's light beyond 3.3 kpc came out 3,360 against ~1e-7 for its neighbours, so the WebGL glow drew it (and its neighbours through the bilinear sampling) saturated white, the blocks the size of a map pixel or two. The cause, from v160's distance shells: within `sstBigNear` (12 kpc of the LMC's disc, 30 scale radii of the SMC) the LMC and SMC are in the sky maps, integrated along each line of sight through their whole extent (12 disc scale lengths, ~18 kpc, so from nearby starting at the ship), and all of that light was put in the last shell with the dust to 3.3 kpc undone (exp(tau(3.3 kpc)), up to e^30 through the dense lanes towards the centre), although some of it came from in front of that dust. Now each step's light goes into the shell it lies in, dimmed only by the dust from that shell's inner edge on (never brightened: `shTau`, each pixel's optical depths to the shells' edges kept from the main integration).
- Checked: at that place no pixel of the march brighter than 20x the map's own light (was 4,490x); `v160_test.py shells`: with a fake LMC 6 kpc from the ship in the plane, the shells dimmed by the map's own dust add up to the map's light within 1.5% (v160 would be e^30 over).
- Tests: v160_test (all parts), smoke_test, v158_test glow.

## v161: the real dust handed over to the procedural dust; journeys flown as planned; the insets round a dwarf; smooth stream stars in warp

**The real maps handed over to the procedural dust by their reliability** (`DUST_HO`, `dustCube`, `dustMix`; mirrored in `GLD_FS`'s `rho()`). Measured first, in the plane (|Z| < 100 pc) in rings round the Sun's spot: the 25 pc map's mean against the model's 0.72, 1.22, 0.96 at 0-0.5, 0.5-1, 1-1.5 kpc, then 0.73, 0.71, 0.74, 0.67, 0.55, 0.52 out to 4.6 kpc; its spread of ln density 1.36 at 0.5-1 kpc, falling to 0.82 by 4 kpc (the model's 1.3-1.9). So the maps are now used wholly within 1 kpc of the Sun's spot and handed over to the procedural dust by 2.5 kpc (a smoothstep in the distance in the plane, and over |Z| 350-400 pc), fixed in space with the boxes (the same field from everywhere: the user's choice left to Claude, 31 Oct). Before, they replaced the model wholly over 10 x 10 kpc (blended only at 4.6-5 kpc), so a ship leaving the Sun saw the dust thin out round it.
- **Geometric blend:** exp(w ln rho_map + (1 - w) ln rho_model + k w (1 - w)), k = 1.5 restoring the mean a geometric mean of two independent clouds loses (ring means within 3% of the linear mix; k = 0: 0.70-0.81). Only the 25 pc map is used now (it reaches 3 kpc); the 50 pc map is still decoded but unused.
- **Checks from the Sun (the gold standard):** A_V within 1 kpc unchanged; at b = 10 deg to 5 kpc unchanged (mean 0.91 -> 0.94); in the plane to 5 kpc 4.3 -> 6.1 mag on average (the maps under-recovered the distant dust: l = 15-45 deg 6-7 -> 12-17 mag). Open clusters (node, the same integration as v157_test): rms of log ratio to Hunt & Reffert's for the nine with catalogue A_V 0.25 -> 0.19; of the 68, those that changed by more than 15%: NGC 6705 1.8 -> 2.4, NGC 581 1.5 -> 1.9, NGC 457 1.1 -> 1.3, Trumpler 14 and 16 0.78 -> 1.47 (literature ~1.5-1.8), NGC 3603 2.8 -> 5.7, Westerlund 2 2.3 -> 7.2 (literature ~4.5-6), RSGC1 11.5 -> 14.0 (node; 25 in the page).
- **Cost:** the procedural clouds are evaluated (pointwise, for the blend) from 1 kpc on, so near the Sun the background threads' maps take longer (headless, at the Sun: the coarse sky map 288 x 144 0.61 -> 1.13 s, the sharp near-dust map 432 x 216 0.79 -> 2.0 s; elsewhere in the disc they already cost that). On the test machine's 2 cores the timed tests got flakier (smoke_test's warp, v154's 100 Myr/s on rails: passed on their rerun). To help: the bubbles from a table of the cells (`DUST_BUBT`, as the graphics card's: ~3x faster), `dustPlane` without the bar's lanes beyond 2.2 bar lengths and the centre's beyond 40 units (below 1e-5 of the disc's). v157_test waits for the full sharp map.

**Journeys flown as planned** (the user's test flight, 31 Oct: from Boötes I back to an orbit of 1 AU round the Sun, the closest approach was over 50 AU and the ship was not left in orbit). Reproduced (`scripts/v161_test.py return`; Cheapest, 442 Myr, 515 km/s): without corrections the ship passed the Sun 130,500 AU (0.63 pc) out; with the corrections, 3 of them, 2.6, 13.5 and 93 m/s, it reached 1.03 AU. The causes, measured (the planner's free coast and the flight's agree to 1e-10 pc over 20 Myr, and the Sun's place in both to 0):
- **Turning vectors by the pattern speed times the time** (`axesTurn`): a burn's change is kept in the axes at time 0 (`remI`), turned by Omega x t; 200 Myr on (~1,500 time units), Omega moving by a millionth (the bar slows, and Omega is the trajectory's) turned the 160 km/s departure by 9e-6 rad: 1.35 m/s off its planned direction. Now by the frame's own angle (`barAng(SAT_CFG, t)`, as the planner's `jToSim`).
- **The ship shown's pattern speed** (`shipState`, `traj.shownP`): a burn restarts the trajectory from the ship shown (every tick of thrust), which took the trajectory's Om, up to a step (13 kyr) older; the inertial velocity changed by dOm x r, 2-3 m/s 60 kpc out. Now the ship shown's own Om, OmD, angle and time.
- **The trajectory's time** (`integrate`: `s.tl`, its low-order part, compensated as the clock is; the lag no longer clamped at 0): summed plainly, 13-kyr steps 200 Myr on lost up to half a spacing each, and the trajectory's time was 1,222 s behind the clock; restarting it at the clock's time moved the ship 1,222 s on against the Galaxy (~2 million km round Boötes I). Now 14 s.
- **A burn's tick centred** (kick-drift-kick: half the tick's thrust before the drift, half after on the ship shown, which becomes the trajectory's state): all before it made the burn early by half a tick, ~80 s for a 4.5-hour burn at its warp (ticks of 1% of the burn): 12,000 km at 160 km/s. Now 300 km.
- **Burns finish exactly:** what is left when the engine closes (up to 0.06 m/s, or a little overshoot; under 2% of the burn or 0.5 m/s) is added as an impulse ("Burn done (exact: the last 0.06 m/s as an impulse)").
- **A journey's burn as planned** (`jSetVec`: `jv`, the planner's vector in the simulation's axes at the burn, used when armed while its components are as planned; an edit drops it): the components along the projected orbit's axes there gave a slightly different vector when that orbit's state differed from the planner's.
- **The arrival burn from the approach as flown** (`jArrVec`, when it is armed): circular at the radius actually reached (the tangential speed from the planned one, v^2 r kept), the radial motion cancelled; a rendezvous matching the target's velocity. And **at the closest approach as flown** round a star (`jArrRetime`: the Kepler orbit's pericentre time from the ship's state now, within 0.3 pc x (M/Msun)^(1/3), while approaching).
- **A correction on the final approach** (with "correction burns"): ~1 pc out (the time to cross 1 pc at the arrival's speed; at least 8 days, at most a quarter of the time after the one before), after the halfway and the 1% ones. And **Execute all no longer stops at a correction found unneeded** when the next burn is a correction too (it is worked out in turn).
- **Result** (v161_test return): without corrections an orbit of 1.13 AU, e = 0.0004; with them 1.03 AU, e = 0.0003, the halfway and 1% corrections "not needed" (0.04 and 0.00 m/s), the final one 1.8 m/s. The 13% left without corrections was not traced (the arrival burn is 10 hours long at 385 km/s; the remaining 14 s of clock drift).

**The insets round a dwarf** (`orbitReach`): scaled to 4 of its stars' half-light radii (R_e: a start's orbit is at most 2.5 R_e), not 4 of its dark halo's scale (`C.a`, ~5x larger): round Boötes I 0.64 kpc across (was 3.3 kpc for an orbit of 0.4 kpc). With a journey planned the insets still show its whole route (~50 kpc from Boötes I).

**The planned orbit during the escape burn from Boötes I** (the user: it seemed to vanish from the minimap): not reproduced. Sampled every 0.25 s through the burn (Boötes I's frame, the Sun's journey): the projected orbit relative to Boötes I in every sample (12,800 points, all green from the burn on, reaching 55 kpc), the frame unchanged; the insets zoomed between 55 and 89 kpc as the orbit was rebuilt, where the orbit round the dwarf is under a pixel.

**Stream stars smooth in warp** (`stShow`): each particle carried on from its own thread's latest reply (`ST.tb`: the threads' replies come at different times) to the time shown along a parabola (the threads now send the accelerations, `ST.ab`), every frame, for up to 64 grid steps (`ST.x` the shown positions, `ST.xb` the replies'). Before, all were carried on in a straight line from the earliest thread's time and for at most 2 grid steps. The targeted (or frame's) particle is drawn where its own track has it (`stExactAt`, as the ship following it). Frame-to-frame motion from the Pal 5 start (90th percentile over 80 stars of the largest step over the median): 1 kyr/s 1.0 -> 1.17, 1 Myr/s 34 -> 1.08, 10 Myr/s 2.4 -> 1.96; the targeted star 1.0-1.18.

**Not done (queued): the radial pattern seen from above the disc** (the sky maps' latitude-longitude grid with its pole on the disc). The maps' pole would have to be turned (for a ship well out of the plane: horizontal, across the line to the centre), in the map threads (`skyMap`, `dustNearMap`) and every lookup (`glowGrid`, `dustTauTo`, `GLG_FS`); a map's frame then carried with it, and the A/B maps cross-faded only within one frame.

Tests: `v161_test.py` (parts dust, inset, burn, stream, return; in the quick set; 10 of 10). Updated: `v157_test` waits for the full sharp map; `v153_test`, `v154_test`, `v155_test` allow the final-approach correction (5 burns; tau Ceti's 1 AU orbit now 0.9997 AU, e = 0); `v160_test shells` within 4% (the LMC case 15%: the procedural clouds beyond 1 kpc, sampled every ~20 pc by the map and every 3 pc by the check); `patch_test` allows a phase drift of 0.2 rad (0.154 with v160.1's code too: it depends on the date, Earth's start). The quick set: 39 of 39 (smoke, v148, v150, v153, v154, v155 and node_test passed on their rerun; patch_test and v160_test after their update).

## v161.1: correction burns on by default

- **The journey planner's correction burns are on by default** (the user, 1 Nov): halfway, 1% of the flight before the arrival and on the final approach, each worked out when the burn before it is done (an unneeded one is dropped: "No correction needed"). From Boötes I to an orbit of 1 AU round the Sun: 1.03 AU with them, 1.13 AU without.
- Tests: v153_test (sets them off for its flyby, as before), v157_test sgra.

## v162: burns ended on thrust; bright globular clusters their real size at 1x; the disc seen from out of the plane as a thin sheet

**A burn's end by thrust, not an impulse** (the user, 1 Nov: v161's impulse for the last ~0.06 m/s took away from the realism). The throttle's closing now eases down to a floor (`NODE_FLOOR`, 1.5%) instead of decaying forever, and on the last tick the engine is shut off part-way through: the tick's thrust is cut to exactly the change left along the nose (the thrust block in the tick; `node.cut`), so every m/s comes from the engine and the burn still ends on its planned change. What is left is only the nose's misalignment across it (the 160 km/s test burn: under 0.01 mm/s). The toast says "Burn done (on target)" (or the change left across it). A second or two at low throttle per burn. For the last ~0.06 m/s (where v161 added the impulse) the burn's direction is held (`node.fin`): the remainder's direction wanders as it shrinks, and the nose, chasing it, could be "knocked off" (over 3 deg) and wait; now the engine keeps firing along the held direction and is cut on the change along it. Results unchanged: the 160 km/s burn 200 Myr on round Boötes I 1,462 km and 0 m/s from the burn as an impulse at its time; from Boötes I to 1 AU round the Sun 1.128 AU without corrections, 1.032 AU with them (as v161).

**Bright globular clusters their real size at 1x** (the user, 2 Nov: from the Solar neighbourhood omega Centauri's glow covered a much larger region than the cluster). Measured first (WebGL glow, the cluster's light alone, from the Sun): omega Cen at 1x 53 arcmin to half its peak and ~3 deg across to the black point (real: r_h 5 arcmin, ~0.6 deg visible). Cause: a cluster under a glow pixel (256 columns, ~0.35 deg at 1x) was drawn as a Gaussian at least 1.2 glow pixels wide, blurred once and stretched as a B-spline, ~1.5 glow pixels sigma; at 10x-36x the Plummer profile's wings (falling only as R^-4) reached ~0.9 deg across. Now (`sstCmp`, `kingNorm`; in `GLG_FS` and, for the CPU's glow, `sstCmpDraw`) the brightest 24 globular clusters that are small on the sky (tidal radius under 400 screen pixels, the ship beyond 40 scale radii) are drawn per screen pixel as King (1962) profiles truncated at the tidal radius: c = 1.5 for all (the catalogue's typical value), r_c = r_h / 3; the core widened by a third of a pixel. The same light as before. Visible diameters (8 levels over the sky round them) against the catalogues' visual diameters: omega Cen 1.61 / 1.35 / 1.32 x at 1x / 10x / 36x (v161 at 1x ~5x), 47 Tuc 1.53 / 1.20 / 1.20, M22 0.94 / 0.68 / 0.66, M4 1.12 / 0.81 / 0.75, NGC 6397 0.97 / 0.74 / 0.66: the brightest come out larger and those on the bright Milky Way smaller (the background), within ~40% when zoomed; at 1x a screen pixel is ~7 arcmin, so the cluster is ~5 pixels across. omega Cen at 1x: 9 arcmin to half its peak (one pixel), 1.2 deg to the black point.

**The disc seen from out of the plane as a thin sheet** (the user, 1 Nov; in place of turning the sky maps' pole). From out of the plane the disc came only from the sky maps (1.25 deg pixels; the live march reaches 3.3 kpc), so from 5 kpc up a map pixel was 100-200 pc of disc: blocky once the near detail faded, and spokes where the disc sat on the maps' pole. Now:
- **A face-on picture of the disc** (`sheetLevel`, on a thread of its own: `sheetW`): per point of the plane the stars' column S (FO_Z's heights to +-5 kpc), the dust's face-on optical depth tau (`dustSeg` through +-450 pc: the real maps where they reach, the model's layer exactly elsewhere; on the coarser levels the mean transmission of up to 4 x 4 lines a texel, as one point a texel speckled them) and the sandwich's mixed share zeta (Disney et al. 1989), fitted to the light seen face-on with the dust spread as exp(-|z| / 115 pc). Three levels round the point under the ship (half-widths 1.6, 6.4, 25.6 kpc, 256 x 256: 12, 50 and 200 pc a texel), coarsest first (~1-3.5 s each headless), each used as it comes; made again when the ship has moved a quarter of a level's half-width or the real dust's boxes two of its texels.
- **Read where each line of sight meets the plane** (`sheetSample`, and `sheetGlow` in `GLG_FS`, B-spline sampled): light = S g / M x the sandwich's transmission at tau / |sin b|, / |sin b|, times the share the stars drawn as points leave to the glow at that distance (`sheetFg`, from skyMap's `und`). It replaces the maps' light along those lines, faded in between 0.5 and 1.5 kpc from the plane (`sheetWt`), out for grazing lines (|sin b| 0.2 -> 0.08) and at the coarsest level's edge. The maps keep the rest (halo, dwarfs, the far sky); off where the maps hold the LMC or SMC (inside them). On the CPU's glow too (`sheetGlowCPU`).
- **Checks** (v162_test sheet; from 2, 5 and 20 kpc above the centre and the Sun, looking down): every line of sight at |sin b| > 0.2 drawn wholly from the sheet (no spokes); the mean glow within 2 levels of the maps' (77 / 79, 72 / 72, 10 / 11 above the centre; 16 / 15, 17 / 16, 10 / 9 above the Sun); in the plane off. At 1.2 kpc, oblique, the grazing far disc ~13% brighter than in the maps.
- **The bar's dust lanes** (`dustPlane`, `GLD_FS`'s `rho()`): their offset changed sign abruptly at x = 0 (`sign(x)`), a straight line across the centre seen from above; now a smooth sign (tanh over 0.1 bar lengths).
- What it shows: the model's own face-on dust (the procedural clouds and bubbles, the real maps round the Sun, the bar's lanes). The galaxy has no spiral arms yet (next).

Tests: `v162_test.py` (parts burn, gc, sheet; `return` when named; in the quick set; 10 of 10). Updated: `v160_test` (NGC 2808's roundness: the per-pixel clusters left out of the comparison render too, `GLG.cmpN = 0`); `v157_test` (47 Tuc now drawn per pixel); `v159_test leave` waits up to 240 s for the Earth flyby's burns (four with the corrections on by default since v161.1; it timed out at 90 s). Quick set: 38 of 40 on the first full run, v154 and v160 flaky (passed on rerun); `v157_test`'s "sharp dust at 1 Myr/s" check fails when run after its 'scope' and 'marks' parts, with v161.1's page too (order-dependent; passes alone: 134 frames, 102 changing); v159 fixed as above. On the CPU's glow the clusters' patches are made when the glow is and drawn every frame, at most 160 pixels of tidal radius (400 with WebGL).

## v163: each globular cluster its own profile; faster background maps near the Sun; arrivals at the pericentre as flown

**Each bright globular cluster its own profile** (from v162, where all were drawn with c = 1.5 and r_c = r_h / 3). Harris (1996, 2010 edition), Part III (the user's download, `data/mwgc.dat` in the project; the columns used are in `data/harris10_struct.tsv`): the King concentration c = log(r_t / r_c) ('c' flags core-collapsed clusters), the core radius r_c and the half-light radius r_h, for 152 clusters, 148 of them in the game (Ko 1, Ko 2, 2MASS-GC01 and GLIMPSE01 are not). `scripts/build_gc_king.py` makes `GC_KING` {name: [r_c / r_h, c, p]}, drawn per screen pixel as before (`sstCmp`, `GLG_FS`, `sstCmpDraw`) with r_c scaled from the game's own r_h.
- **A slope per cluster:** Sigma ~ [(1 + R^2/r_c^2)^-p - (1 + r_t^2/r_c^2)^-p]^2 (p = 1/2: King 1962), its light normalised exactly for any p (`kingNorm(rc, rt, p)`; checked against a numerical integral). Measured first: a King profile with the catalogue's c and r_c gives the catalogue's r_h for most clusters (median ratio 1.00), but not for the core-collapsed, whose c = 2.5 is a convention (NGC 6397: its half-light radius 0.15 of the catalogue's; NGC 6558 0.12, HP 1 0.09), nor for a few with extended halos (47 Tuc 0.62, M54 0.58, Pal 12 0.17). Where it is off by over 5% p is changed (the slope outside the core is R^-4p) until the profile's r_h is the catalogue's, r_c and r_t kept: 47 Tuc p = 0.42, omega Cen 0.56, NGC 6752 0.48, M22 0.50; NGC 6397, Terzan 1 and 2, HP 1, NGC 6544 and NGC 6558 reach the limit p = 0.25 (R^-1, near the R^-0.8 measured for NGC 6397's cusp) and their r_t is raised instead; so are a few sparse low-c clusters at the other end (Pal 5, Pal 10, Pal 11, Terzan 4 and 10, NGC 6749 at 0.25; Pal 13 at p = 1). M15's King fit already gives its r_h (p = 0.5). Not in the catalogue: the v162 default.
- **Results** (`v162_test gc`, from the Sun, WebGL glow, visible diameter / the catalogue's at 1x, 10x, 36x): omega Cen 1.61, 1.29, 1.27 (v162: 1.61, 1.35, 1.32); 47 Tuc 1.89, 1.38, 1.35 (1.53, 1.20, 1.20: its extended halo; SEDS's 30.9 arcmin, others give 50); M22 1.10, 0.69, 0.66; M4 1.17, 0.82, 0.75; NGC 6397 0.97, 0.74, 0.68 (its 3-arcsec core is below a screen pixel even at 36x); M15 (added) 1.67, 0.84, 0.77 (v162: 1.00, 0.56, 0.52). The check at 1x allows 47 Tuc 2x.

**Faster background maps near the Sun** (v161's hand-over had the procedural clouds evaluated from 1 kpc on). Profiled in the page (`scripts/v163_bench.py`, best of 3, headless, at the Sun / 1.5 kpc / 3 kpc out in the plane): the coarse sky map 288 x 144 0.86 / 1.20 / 0.57 -> 0.67 / 0.89 / 0.46 s, the sharp near-dust map 432 x 216 1.84 / 3.65 / 2.68 -> 1.51 / 2.40 / 1.79 s (-20 to -35%). The dust itself is unchanged (the maps' sums equal to the last digit):
- **The bubbles from lists per square** (`dustBubGrid`): per 10-unit square of the plane the bubbles whose walls can reach it, so a point checks one to three instead of the eight nearest cells of the two lattices; exact (2e-16), 2.4x faster; they were 14-17% of the maps' time.
- **The disc's term from a table in R** (`DUST_PLT`, every 1/16 unit from 40 to 1,500 units; within 7e-7 of the formula), and the bar's dust lanes skipped where their Gaussian across the lane is below e^-30 (round the Sun it was evaluated, ~20 lane widths out).
- **The finest ridge computed once** in the blend zone (`dustAt`: the texture below the map's resolution and the model's finest clouds use the same one).
- **The 50 pc map dropped** (unused since v161): 720 KB less in the page, not decoded or sent to the threads or the graphics card.
Not done: fewer samples in the blend zone, or the model's clouds cached on a grid: both change the dust (and the live march on the graphics card evaluates the clouds pointwise, `GLD_FS`); what remains is the model's noise itself (~35%) and the map's lookups (~12%).

**Arrivals at the pericentre as flown: the 13% left on the uncorrected journey traced** (Boötes I to 1 AU round the Sun: 1.13 AU without corrections, 1.03 with). Measured (`scripts/v163_return_diag.py`): the approach as flown passed the Sun at 0.9994 AU (the 442-Myr coast was right), but the arrival burn was made ~46 hours before the pericentre, at 1.128 AU. Cause: `jArrRetime` (v161: the burn moved to the pericentre of the Kepler orbit about the star) took the trajectory's state (up to a step, 13 kyr far out, ahead of the clock) with the star's position now: up to 5 pc apart at 385 km/s, so the pericentre's time jumped by decades from tick to tick on the way in and the last move left the burn early. Now the star at the trajectory's own time (`bodyTo`/`bodyAt` at `s.t`), the pericentre's time from it. Result: without corrections the burn at 0.9996 AU and an orbit of 0.9996 AU, e = 0.0002; with them 1.0000 AU, e = 0.0003.

Tests: `v163_test.py` (parts gc, dust, arrive; in the quick set). Updated: `v162_test gc` (M15 added; 47 Tuc up to 2x at 1x; the peaks printed), `v162_test` and `v161_test` return (within 1% of 1 AU, with and without corrections), `v157_test` (the 50 pc map no longer decoded). New scripts: `build_gc_king.py`, `v163_bench.py` (the maps' timings), `v163_return_diag.py`. Quick set: 41 of 41 on the first run (none flaky), 49 min.

## v164: the planned orbit on the side view and the minimap; the journey planner's routes worked out properly (a star's pass, more cells, the departure's phase, the cheapest refined); the sheet without a seam

**The planned orbit in green on the side view and the minimap.** The side view drew the projected orbit all cyan and had no present orbit (the one without the burns); now as on the map: from the first burn's point on the planned orbit green, over the present orbit (`path.old`, cyan). The minimap and the map did draw the green, but under two other lines: the present orbit was drawn over it (`drawNodeOld`, split from `drawNodeMap`, now drawn first), and so was the target's orbit, which the planned orbit follows once it arrives (an orbit round Vega runs along Vega's own track): from 0 green pixels in the minimap after planning an orbit round Vega to ~390. The target's orbit is now drawn under the ship's on the map, the minimap and the side view; the closest approach's markers stay on top.

**The journey planner.** Measured first (`scripts/v164_plan_bench.py <port> vega vega1au boo`, v163 against v164; `v164_fine_diag.py`, `v164_jmsg_dbg.py`):
- **A star's pass worked out in its own law.** From 1 AU round the Sun to an orbit round Vega, the grid's five cheapest cells (74.7 to 99.8 km/s estimated) all failed when worked out in full, and the route named Cheapest cost 279.9 km/s; from the Solar neighbourhood the cheapest cell (60.8) failed too, so Cheapest was a later cell at 76.4 (the 75.8 clicked in the roadmap's case was the failed cell's neighbour). Cause: a flyby or orbit of a star was aimed in one solve at a point off its centre at the arrival time; on the slow, cheap arrivals the star's pull bends the path strongly (its escape speed at an orbit's radius of ~0.2 AU is 6 times the arrival speed), the solve ran out of tries still missing by half the orbit's radius. Now `jSgraRoute` (v159's pass round Sgr A*, generalised to any point mass with r_s = 0: Newton's law, in the star's moving frame) shoots to an entry radius where the star's pull has bent the approach by ~1% (2 mu / R_e = 1% of the arrival speed squared; at least 30 times the pass's distance, at most 0.2 pc) and works the pass inside it analytically; used first where the pull is strong (escape speed at the pass over ~half the arrival speed), after the old way elsewhere, each the other's fallback. Accepted when its pericentre is within 1% of the one asked for (the entry's solve need not reach its last digits: they are the integration's noise, which depended on what the thread had worked out before: a cell solved in 1.5 s on its own failed after 135 tries after its row).
- **More cells worked out in full, and the names from the results:** besides the three routes picked on the grid's estimates, the next three cheapest cells and the next soonest (`J_XC`, `J_XF`), hidden until named. Once all are worked out (`jRename`), Cheapest is the least total, Fastest the soonest, Balanced the best balance of the rest; the extras that took no name are dropped. A route clicked on the porkchop plot takes part: it becomes Cheapest or Fastest when it beats them (the one it beats renamed by its own merits: Balanced, or Alternative), and is "Chosen" otherwise.
- **The departure's phase round a star** (`jPhaseBest`): from an orbit round a star the grid's rows had left at their fixed times, at whatever phase of the orbit those fell. Now each cell's burn is made where in the orbit it costs least: over one period of the ship's orbit round the star (or the gap to the next row, or 2% of the flight, if shorter), the burn that leaves the star's well with the excess velocity the row's solve found, from the hyperbola's own velocity at that point (`jVinfVel`: the conic through the point whose outgoing asymptote is v_inf, both senses of motion; `jKepProp` moves the ship round its Kepler orbit), less the ship's orbital velocity there; a scan of 48 phases, then golden-section; moved only where that saves at least 2% of the burn (and 0.5 km/s), so the fast routes still leave at once (a 3,000 km/s burn from 1 AU waited ~4 months, at 1 day/s near the Sun, to save ~1%). (Before, the estimate took the escape speed along v_inf, as if the burn could be made in that direction anywhere.) The porkchop plot shows each cell at its best phase.
- **The cheapest route refined in full** (`jRefine`, on a thread, after the names; at most ~40 s of work): a pattern search on the route's total over its arrival time (within half the gap to the grid's neighbouring flight times) and, unless it leaves an orbit round a star (whose phase the grid chose), its departure (within half the gap to the neighbouring rows: round a cluster or dwarf the orbit's period is comparable with the rows' spacing, so the rows sample the phase themselves and the search moves within them, each try worked out in full). Kept only if its total comes down.
- **Results** (headless, 2 cores, Cheapest's total, v163 -> v164): Solar neighbourhood to an orbit round Vega 76.4 -> 60.8 km/s (routes in ~15 s); 1 AU round the Sun to Vega 279.9 -> 66.9-67.3 (the departures now 0.4-0.7 yr on, at the right phase; ~20-60 s); from orbit round Boötes I to 1 AU round the Sun 515.4 -> 500.4 (refined: leaving at 140 Myr instead of 200; ~2 min). Fastest and Balanced as before.
- Seen, and as in v163: the corrections on the Fastest flyby of NGC 6121 from Earth's orbit (3,089 km/s) come out large (1.9, 85.9 and 695 km/s): queued.
- Not done: the departure's phase inside the coarse grid for a cluster's or dwarf's orbit (only in the refinement, for the cheapest route): each phase there needs the row solved again.

**The sheet without a seam** (from above, a sharper square under the ship with a hard edge to the coarser area round it). Five levels instead of three, twice apart (half-widths 1.6, 3.2, 6.4, 12.8, 25.6 kpc: 12, 25, 50, 100, 200 pc a texel), each blended into the next over the outer half of its half-width (was the outer 15%; the coarsest keeps its own edge, the outer 15%) and, as mipmaps are, by the footprint of a glow pixel on the plane (a level gives way once its texels are under half the footprint); each coarser level made, where a finer one covers it, from the finer one's texels averaged (`sheetBlendDown`: the stars' column, the dust's transmission, the mixed share), faded to its own over the same band, so both show the same structure where one gives way; and the dust sampled every ~12 pc on every level (up to 4 x 4 a texel; the 25 and 50 pc levels took one sample a texel). The levels are made in ~2-3 s each on their thread, the coarsest first, as before. Seen in the course of this: a straight step of ~18% in the stars' column, ~2.3 kpc from the Sun towards the centre, in every level alike (so in the model's own density, not the sheet's; not yet traced: queued).

Tests: `v164_test.py` (parts plan, green, phase, boo, sheet; in the quick set). New scripts: `v164_plan_bench.py`, `v164_fine_diag.py`, `v164_jmsg_dbg.py`, `v164_diag_green.py`, `v164_sheet_shots.py` (the sheet's glow from above, as PNGs), `v164_sheet_diag.py` (each level's values along a screen column). Updated: `v159_test` (sgra: the routes named in under 60 s, the refinement after; retry: the route retried for Cheapest may lose the name to an extra cell and be dropped), `run_tests.py` (v164_test in the quick set). Quick set (42): 38 on the first run, v158 and v162 on their rerun, v159 25 of 25 once updated; `lensed_star_test`, `v154_test` (100 Myr/s on rails) and `v155_test` (the Pleiades at 1 Myr/s) fail on this session's machine on their timings, as v163's build does there (`v164_regress.py` compares the two).

## v164.1: Execute no longer runs past a burn when the clock panel's arrows are used; a 10 days/s warp

**The bug** (reported by the user: from 1 AU round the Sun, Balanced to an orbit round Cygnus X-1, departing in ~158 days; the clock panel's up arrow during Execute ran the warp to 1 yr/s past the departure, "manoeuvre ahead" shown, and the burn never made). The arrows cancelled the burn's automatic warp (`node.warpTo`, which Execute uses in its 'warp' phase) while the keys (, and .) did not; with it cancelled, nothing slowed the clock for the burn (`nodeDtCap` caps only the automatic warp), and Execute waited in its 'warp' phase for a warp that had been stopped. Now:
- the arrows act as the keys while a burn is being executed (`warpArrow`): the automatic warp kept, a higher level held to the point it must come down from, so the burn is reached exactly; with Warp alone (not Execute) an arrow still takes the warp back by hand, as before;
- a safety net in `nodeTick`: executing with its warp stopped by anything, the warp to the burn is taken up again; if the burn's start has already passed, the burn is made at once ("The burn's time had passed: making it now") rather than waited for.

**A 10 days/s warp level** between 1 day/s and 1 yr/s (`WARP_LEVELS`; the levels above shift up by one: `real_test` now picks 100 yr/s by value). The automatic warp to a burn months away now climbs to it: the Cygnus X-1 departure in 158 days took ~158 s of real time at 1 day/s (1 yr/s is too high to come back down from in time), now ~20 s.

Tests: `v164_1_test.py` (in the quick set: the level; Execute to the Cygnus X-1 departure with no hands, and with the up arrow clicked five times, both on target; a burn whose time has passed made at once). Run with it: node_test, warpcap_test, warp_test, real_test, sstars_test, keys_test, smoke_test (on its rerun), v154_test (all but its known timing check).

## v165: the planned orbit's colours (green while a changed burn's orbit is made; the (L_z, E) inset as the map)

**Green after a click** (reported by the user): after a manoeuvre button was clicked, the planned orbit showed cyan for about a second, then turned green. Each change gives the burn a new id (`nodeChanged`), and `pathNodeK()` matched the projected orbit's burn by id, so until the new orbit arrived it found none: the whole orbit was drawn cyan, and the burn's marker and the present orbit (without the burns) disappeared. Now the drawing uses `pathNodeKDraw()`: while a new projected orbit is being made (`pathDirty || pathInFlight`), the orbit still shown is the old one, so it is green from its own burn's point; with no burn in it yet (the first change), from the edited burn's time. The map, the minimap, the side view and the (L_z, E) inset all use it; the readouts (`nextApsides`, the "beyond the projected orbit" warning) keep the strict match.

**The (L_z, E) inset shows what the map shows** (asked by the user): `elzOrbits`, drawn by `elzPanel` (the inset and the orbit analysis window's large panel alike):
- the projected orbit cyan up to the first burn, then the planned orbit green (`PLAN_COL`), the burn itself the step between its two points (from the ship's own values when the burn is at the orbit's first point or under way);
- the present orbit (without the burns) solid cyan from the burn, under the planned one (before: dashed);
- the target's orbit orange, along the projected orbit's time: its position at each point (`path.bod`) and its inertial velocity from the neighbouring points', through `elzOf` (`ELZ.tE`, `ELZ.tL`; ~1,500 points); its start agrees with the target's own point (`elzObjects`) to 0.003% in L_z; the auto view fits it too;
- the burns' markers (the first larger; the later ones numbered on the large panel) and the closest approach to the target (a cyan ring on the ship's orbit, an orange one on the target's, joined by a dotted line), as on the map.
The ship's orbit is now sampled as the map draws it (`pathKs`: each burn's point and its neighbours kept; `ELZ.pK`). Seen from near the Sun these lines are short (E and L_z change only through the bar), so the step of the burn is often the most visible part.

Tests: `v165_test.py` (in the quick set; parts click, elz). Run with it: elz_find_test, node_test, v148_test, v150_test, v151_test, v159_test, planner_quick_test, v164_test green.

## v165.1: (L_z, E) round both stars of a binary; the journey's corrections keep the plane the ship is on

**(L_z, E) round a binary** (reported by the user: launched into orbit round both stars of Cygnus X-1, the projected orbit in the (L_z, E) inset was all over the place). `elzState` puts the ship's point at the system it is bound to, but tested only the stars near it, each alone: orbiting both stars, the ship is bound to the pair but, close to one, often not to either member by itself, so the points jumped between the pair's values and the ship's own (L_z 480 to 3,000 kpc km/s against the pair's 1,743). Now each candidate's systems are tested too (a centre of mass with the pair's mass, n^2 a^3 of its orbit), so it stays on the pair's point all along.

**The corrections' plane** (reported by the user: entering orbit with the journey planner, the last correction burn was large and seemed to turn the orbit's plane, for nothing). A flyby or an orbit is aimed at a point off the target's centre, and the side was always the same: in the Galaxy's plane, perpendicular to the approach. The small errors of the burns made, grown over the flight, leave the ship passing some other way; each correction (`jReplan`) then aimed it back to that fixed side at great cost, though for an orbit or a flyby the plane is free. From Earth's orbit to an orbit round NGC 6121 (Balanced, arriving at ~1,700 km/s): corrections of 0.74 km/s, 48.7 km/s and, on the final approach, 394 km/s (mostly normal and radial). Now a correction or a re-plan (`keepPlane`) aims on the side the ship is already passing: its coast without a burn to the arrival, the part of its position off the target perpendicular to its velocity there (`m.e0`, used as the starting side both by the old solve and by a star's pass, `jSgraRoute`). The same flight: 0.35 km/s, 18 m/s and 4.5 km/s (mostly prograde: the arrival's time), arriving at 6.25 pc as planned. The corrections also get the plan's arrival speed (`vrel0`, kept in `J.active.vrel`), so a star's entry radius is chosen as the plan's was (it took 30 km/s before). Cygnus X-1 from Earth's orbit (Balanced): corrections of 0.5-3.5 m/s, the orbit 2.076 AU against 2.07 planned.

Tests: `v165_1_test.py` (in the quick set: the binary's (L_z, E)); `scripts/v165_1_fly.py <port> <start> <target expr> <route> [minutes]` plans an orbit, Executes all and logs each burn and the distance after (~4 min). Run with them: v165_test, elz_find_test, v151_test, binaries_test, blackholes_test, planner_quick_test, v161_test, v163_test, v164_test, v155_test.

## v165.2: the corrections aim at the orbit's radius alone; the arrival burn at the closest approach as flown

**Asked by the user:** only the orbit's radius matters, not the arrival's time; the insertion burn at the closest approach. Before, each correction for an orbit or a flyby re-planned the whole route (`jfine`): to reach the pericentre at the planned radius and at the planned time. Late on, at a fast arrival, the time alone cost kilometres per second (v165.1, an orbit round NGC 6121 at ~1,700 km/s: 4.5 km/s on the final approach, mostly prograde). Now a correction (`m.corrOnly`; a rendezvous still re-plans as before, it needs the target's velocity at a time) aims at the closest approach's distance alone:
- `jPeri`: the closest approach as flown from a state: round a point mass (a star, a binary's centre of mass) coasted to its entry radius, then its Kepler orbit; round a cluster or a dwarf coasted to where the ship turns from approaching to receding (p . v = 0: straight-line steps, then bisection);
- `jCorrRun`: the burn across the approach along the side the ship is already passing (`m.e0`, v165.1's keepPlane), sized by the secant method so the pericentre comes out at the orbit's radius (to 0.1%), signed by its side; the arrival burn moved to that pericentre (`J.active.tA` and the burn's time follow it), its change estimated there and, as before, worked out again from the approach as flown when it is armed (`jArrVec`). A "no correction needed" still moves the arrival burn to the pericentre.
If it fails (no pericentre found, the secant not converging) the full re-plan is used, as before.

From Earth's orbit (Balanced): to an orbit round NGC 6121, corrections 0.13 km/s, then none needed (v165.1: 0.35 km/s, 18 m/s, 4.5 km/s; v165: 0.74, 48.7, 394 km/s), arriving ~100 years before the planned time at 6.25 pc (0.6 AU off); to an orbit round Cygnus X-1, corrections of 0.3 m/s or less, the orbit 2.081 AU against 2.07 planned (its pair's pull taken as one point mass in the pericentre's Kepler orbit).

Tests: `scripts/v165_1_fly.py` (as in v165.1). Run with it: v153_test, v154_test, v155_test, v161_test, v162_test, v163_test, planner_quick_test, v164_1_test, v165_test, v165_1_test.

## v165.3: a journey leaving an orbit round a star: the planned orbit the same each time, and the burn from where the ship is

**The bug** (reported by the user: from 1 AU round the Sun, a rendezvous with L5, Balanced, before any burn: the cyan, the solid green and the dashed green lines all disagreed, and the solid green changed each time Accept was pressed, the dashed staying put). The route leaves in 10 Myr: ten million turns round the Sun. Where in its year the ship will be then is not known: the forecasts (the projected orbit's, the planner's own, the route's drawn points coasted afresh) each step through those loops their own way, and stepping out of the patched Kepler orbit whenever another star comes near, they disagree by months. The departure burn was kept as components in the orbital axes fitted to the planner's forecast, so the projected orbit made it at another point of the orbit, in another direction: a different journey each time (its arrival up to 3 kpc from L5). The route's own drawing (dashed) coasted the departure afresh too, so even it did not end at L5 (0.24 kpc out of the plane).

Now:
- **the departure by its excess velocity:** a route leaving an orbit round a star carries the hyperbola's excess velocity (`vinf`, inertial, from the planner's solve: `jVinfOf`) and the star (`J.active` / `node.jVinf`); the projected orbit makes the burn that leaves with it (`jVinfRephase`: from the cheapest point of the ship's orbit within half a period of the burn's time, as the flight will be; the time kept), and the flight works it out when the burn is armed from the ship's own Kepler orbit (`jDepVec`, `jHostRelNow`: from the ship as shown, not the trajectory's state, which on rails can be ~14 kyr behind the clock); as long as the burn's components are as planned (`jVinfOn`). Within three periods of the burn its time is moved once to the cheapest point of the orbit (`jDepRetime`, with a toast);
- **no dives:** of the two hyperbolas through a point that leave with a given excess velocity, the cheapest at most points of a 1 AU orbit first fell in to 0.001-0.2 AU (through the Sun); one with a pericentre under half the ship's distance ahead is now passed over if the other is not (`jVinfBurn`, also the planner's phase choice);
- **the route drawn from the solve's own departure state** (the dashed line): it ends at the target.
Accepted three times: the planned orbit at the arrival the same each time (within 0.1 pc) and on the route's end and L5. Flown with Execute all: the departure 62.75 km/s (planned 62.2), corrections of 2 m/s or less. (Both this build and v164.1 end ~8.4 pc from L5 as the test measures it (`bodyAtRotNow`): not looked into.)

Tests: `v165_3_test.py` (in the quick set, ~2 min); `scripts/v165_3_l5.py` (the comparison, printed); `scripts/v165_1_fly.py` takes a goal (rdv, orbit, flyby). Run with them: v153_test, v154_test, v155_test, v161_test, v163_test, v164_test, planner_quick_test, v164_1_test, v165_test, v165_1_test, node_test.

## v165.4: the planner from a binary in seconds; the date and time on the clock panel; journeys flown at a cruise rate

**The planner from an orbit round both stars of a binary** (reported by the user: from alpha Centauri AB, the cheapest route took a very long time). The start round a binary was put at three times the pair's widest separation, inside the four times beyond which the pair pulls as one mass (`patchStep`), so it was a three-body orbit, integrated loop by loop: each route coasted it afresh to its departure (from alpha Centauri AB to NGC 6121: the routes in 49 s, the cheapest refined by 93 s). Now the start round a plain pair of stars is at **five times** the widest separation (alpha Centauri AB: ~180 AU, was ~107; round a pair with a black hole, never patched, or three or more stars, whose inner pairs are integrated for the loops shown, three times as before: there the wider orbit only lengthened the integration, Castor's twice), carried on its Kepler orbit round the pair's centre of mass; and `patchStep` walks up a system's hierarchy (a triple or more was never patched): the host is the outermost system the ship is well outside (1.5 times its widest separation; pericentre over 4 times it), and inside the next one up its apocentre must stay under 0.15 of that one's closest approach. The same plan: 8 s. (With the orbit patched, v165.3's departure by excess velocity applies to it too.)

**The date and time** (asked by the user), at the top of the clock panel: the time (UTC), the weekday, day and month, and the year (`utcAt`, `utcShow`). In the Galaxy's time (`flightTime`: the clocks across the Galaxy, not the ship's own) from the moment of launch by the computer's clock (`launchMs`, set by `resetShip`). Its seconds are SI seconds (TAI): UTC is TAI less 37 s (the last leap second was 31 Dec 2016; the 28th CGPM's Resolution 5, 15 Oct 2026, ends leap seconds from 20 May 2027 and lets |UT1 - UTC| grow to an hour) and less an hour for each **leap hour** since launch. The resolution sets only the limit, not how UTC is brought back, so here an hour is repeated each time the Earth's rotation has fallen another hour behind since launch: Delta T growing as 32 s per century squared from 1820 (Morrison & Stephenson 2004's long-term parabola, the tides lengthening the day ~1.8 ms a century): the first in ~880 years, ~90 in 10,000 years, ~2 a year a million years on, one every ~5 hours a billion years on (the day ~5 hours longer). With them UTC's days follow the Sun's, so the calendar's year count falls behind the Earth's orbits (898 million years from a billion years on). The calendar is the proleptic Gregorian (leap years every 4 years, not in a century year unless divisible by 400), worked out from the days since 1970 (Hinnant's civil_from_days) at any distance; the year with separators past 9999; past ~100 Myr (a double's last digit is a few seconds) the seconds are left out. Checked against the browser's own Date over 850 years.

**Journeys at a cruise rate** (asked by the user: journeys were over in a few seconds). Executing a journey's burns (from its Accept to the arrival burn), the automatic warp is held to the journey's cruise rate (`cruiseRate`: the journey's span over `JOURNEY_S` = 40 real seconds), between the warp levels if need be (`warpDt`, `pathRate`), and goes no higher than the level at or above it; the clock panel shows the rate ("2.4 Myr/s") and "journey cruise". 1 AU round the Sun to L5 (Balanced, 95 Myr): ~43 s of cruise; the rest is the warp's steps up and down at each burn (half a second a level) and the burns themselves.

Tests: `v165_4_test.py` (in the quick set); `scripts/v165_4_acen.py <port> [target] [goal]` times a plan from alpha Centauri AB; `scripts/v165_1_fly.py` now prints the Execute's time in ticks (s at 60 fps) by phase. Run with them: v164_1_test, warpcap_test, warp_test, real_test, node_test, v161_test, v163_test, v165_3_test, v165_1_test, v165_test, v153_test, v155_test, planner_quick_test, binaries_test, blackholes_test.

## v166: spiral arms lit and dusty, ending at the bar; the bar's lanes into a nuclear ring; the dust drawn out by the shear; the glow by population

Agreed with the user step by step from views above the disc (4-5 Nov; their reference: the familiar artist's face-on Milky Way, with "don't compromise the realism just to match an artist's impression"). The arms' gravity is left out (the orbits are unchanged).

**The arms** (`ARM_DEF`, `armLine`, `armBuild`, `armTab`, `armAt`). Log spirals with a kink, as fitted to the masers of high-mass star-forming regions by Reid et al. (2019, ApJ 885, 131, Table 2: beta_kink, R_kink, the pitch inside and outside the kink, the width, the azimuths covered; read from the `spiralmap` package on PyPI, arXiv's table not being readable here), R_kink moved out by 0.05 kpc (R0 8.2 kpc here, 8.15 there). beta is the Galactocentric azimuth from the Sun, growing with the rotation: the angle -27 deg + beta in the simulation's frame at time 0. Beyond the masers each arm is carried on at a pitch of 12 deg (Norma's and the Outer arm's segments joined into one arm a turn apart; Sagittarius-Carina not carried inwards: it met the bar's side); the kinks rounded (ln R smoothed over 6 deg); faded out beyond 14.5-19 kpc; the Local arm a spur ending 25 deg past its masers. On a table of 1,024 x 1,024 texels over +-20 kpc in the arms' own frame, three factors, each 1 on average round every circle (so the disc's radial profiles, and the dust's calibration, are kept): the **young stars** (a Gaussian of the arm's width, 0.12 of the mean between the arms), the **dust** (a lane on each arm's inner edge, the arm's own broader layer, spurs leaving the outer edge every ~0.7 kpc at a pitch of 40-65 deg, 0.15 between the arms) and the **old stars** (the two major arms only, Scutum-Centaurus and Perseus, as the infrared shows them: Churchwell et al. 2009; broad, +-30%). Made at three resolutions with separable Gaussians (~0.7 s on each thread at load).

**The arms end at the bar** (asked by the user): inside an oval round the bar (half-axes 1.0 a along it, 0.75 a across, a = 5 kpc) there are no arms, the young stars are down to 0.15 of the mean, and the disc's dust to 5%: the bar has swept its gas into its lanes. Scutum-Centaurus meets the bar's near end, Perseus (carried on) its far end.

**The pattern turns with the real dust maps' frame** (`armFrameSet`, from `dustFrameSet`): the circular speed at the Sun, ~28 km/s/kpc, as the arms' pattern speed measured from Cepheids and young clusters (Dias et al. 2019: 28.2 +- 2.1), so the real maps' clouds stay on the Local arm. The disc's procedural clouds and bubbles turn with it too (the same at time 0); the bar, its lanes and the nuclear ring stay in the bar's frame.

**The bar's lanes** (`dustLane`, `DUST_LN`; asked by the user: too solid and rectangular). As in the gas flow of barred galaxies (Athanassoula 1992): thin shocks along the bar's leading edges (the +y side at +x), each a centre line 0.2 a off the bar's axis at the bar's end, curving in gently over its whole length (tanh, scale 0.35 a) to the ends of the **nuclear ring** (the Central Molecular Zone: an x2 ring of half-axes 120 x 200 pc along the bar's minor axis); 40 pc wide (sigma) at its ends and 90 pc in the middle; tapered into the ring and out over 0.8-1.0 a, where the arms' own lanes begin; broken into clumps drawn out along it (`dustLaneClump`); the ring clumpy too (`dustRingClump`), with half the old central concentration. They end at the bar's ends, ~1 kpc inside corotation (5.95 kpc): the lanes are shocks inside the bar. The disc's clouds no longer break them (`DUST_LCL` 1).

**The clouds drawn out by the shear** (`DUST_SH`): the clouds' pattern stretched 2.6 times along a direction at a pitch of 18 deg from the rotation and compressed as much across it (the same area), the direction turning round the centre in 16 sectors, each with its own fixed frame, cross-faded over the middle quarter of the step between two (in ln density, the spread restored). **Bubbles only where young stars are** (`dustBubTable`: their chance by the young stars' factor), 0.7 times as large, and drawn out 1.8 times along the shear.

**The light by population** (`POP_L`, `popKappa`, `popLightOf`; agreed with the user). The stars' mass gave the glow's light, the same everywhere; now each population's density times its own light (the luminosity functions' totals), in units of the light per mass of the column at the Sun's spot (the Sun's sky as before: its mean +2%). The old bulge and bar, with no young stars, are ~20% fainter for their mass; the young stars on the arms show from inside as from above (`skyPopComps`: the young layer times the arms' factor, the thin disc times the old stars'; each relative to the Sun's spot, and `skyNorm` / `fieldDensityRef` without the arms, so the local luminosity function is kept). Checked against Gaia DR3 (`data/gaia_isl_v166.json`: the summed G flux of all stars in 20 cones, through the archive's TAP in the in-app browser; `scripts/v166_sky.py`): the rms of log(model / Gaia) after a common scale 0.24 dex (v165.4) -> 0.17 dex; the bulge's directions against the disc's 0.35 dex too bright -> 0.12; high latitudes against the plane 0.44 -> 0.26 too bright (left for later).

**From above** (the sheet): channel 0 the light by population, channel 3 the young stars' share of it, the colour moved towards the young stars' blue or the old stars' yellow by that share (`sheetCol`); the dust **reddens** what it dims (`SHEET_KX`: blue 1.32, red 0.78 times V's optical depth; `sheetAtt`, per colour on the CPU and in `GLG_FS`). The Milky Way's tone curve rolls off above 0.75 instead of clipping (`toneShoulder`), so the bar no longer burns out to white (everything darker, most of the sky from inside, unchanged). The sheet's levels are made again as the arms turn (2 texels at their far edge).

**The live dust on the graphics card** (`GLD_FS`): the same field (the arms' dust factor as a half-float texture with the bar's oval, the shear frames, the stretched bubbles from the CPU's own table, the lanes and the ring, the clouds in the arms' frame): its optical depths match `dustAt`'s within 30% (+0.05) where the procedural dust alone is.

**A step in the stars' column** (v164's queued "18% step ~2.3 kpc from the Sun towards the centre"): the bar's density table stops at its box (|x|, |y| < 5 kpc), where the bar still held ~3% of the stars' density; now tapered over its last 0.7 kpc (0.5 kpc in z).

**Extinction** (`scripts/v166_av.py <port>`, v165.4 -> v166): Sgr A* 27.5 -> 25.5, RSGC1 24.9 -> 23.9, Arches 23.5 -> 23.7, Stephenson 2 29.1 -> 18.8, NGC 3603 10.5 -> 6.7, Westerlund 1 10.9 -> 8.2, Westerlund 2 3.7 -> 2.9; the nine open clusters near the Sun unchanged (rms 0.12). The background maps take ~25% (sky) and ~15% (sharp dust) longer (v163_bench).

**Execute all no longer stalls on a correction past the arrival** (found by v159_test, in v165.4 too): a correction leaves the closest approach's time free (v165.2), so a large one could bring it before the corrections still queued, and the next one then waited at 1 s/s for ever, its change zero ("Too close to the arrival to plan again"). Now the corrections that fall past the new closest approach are dropped, and one that comes too close to it is skipped ("Correction skipped"), Execute all going on. (The Fastest flyby of NGC 6121 from Earth's orbit still needs a 3,590 km/s mid-course correction and then misses by ~1 kpc: the fast routes' corrections, queued.) **Far open clusters' markers** (`ocSeen`) check their own line of sight when the map's pixel (0.4-1.25 deg, which averages the dust over the arms' and the bar's narrow lanes) would show them (RSGC1, A_V ~24, was marked at 1,000x). **The model's dust over long steps** (`dustSegModel`): split into pieces of at most ~200 pc in the layer (the lanes were aliased by one sample a step).

Tests: `v166_test.py` (in the quick set: arms, light, live). Changed: v160_test (a bubble's profile from the table, up through its centre; the shells' sum within 30%, the clouds narrower across), v163_test (the bubbles' grid and cells to 1e-5; the disc's term times the arms'), v158_test (the WebGL and CPU glows towards the pole, now ~20% fainter, within a median 3.5), v159_test (Execute all's wait 420 s). The quick set: 48/48 (node_test, v158_test and v159_test on their rerun). Tools: `scripts/dust/face.js` + `face.py` (face-on maps of the dust and light in node), `scripts/dust/los.js` (A_V along lines of sight), `scripts/dust/cut.js` (the physics script in node), `scripts/v164_sheet_shots.py` with `RAW=1` (the glow as on screen, not stretched).

## v166.1: the arms turning smoothly in warp, seen from above

**Reported by the user:** looking at the disc in warp, the spiral arms jumped at intervals. The arms (with the disc's clouds and the real dust maps) turn with the maps' frame, ~9.5 km/s/kpc slower than the bar, so in the bar's frame, where the sheet's levels are made, they turn backwards; each level (made on its own thread, ~1-3 s) was replaced only once the arms had moved 2 texels at its far edge, and the old one was drawn unchanged until then. Now each level is drawn turned by the angle the arms have turned since it was made (`armTurnSince`, from the dust frames' angles; `sheetTurnXY` on the CPU, `shTr` per level in `GLG_FS`): outside the bar's oval (where the arms are) by all of it, inside it (the bar, its lanes and the ring, which stay) by none, blended over e = 0.9-1.0; and a level is made again only once it has turned 0.1 rad (~10 Myr), the coarser levels made from the finer turned the same way (`sheetBlendDown`). 6 kpc above the centre, the arms turning 0.025 rad a step: the glow's mean change from frame to frame 1.1 each step, 1.5 where a level is replaced (v166: 0.03-2.3, uneven). The face-on images (`faceOnImage`, not drawn on the map since an earlier version) now get the dust frame too and are drawn turned likewise, should they come back.

## v166.2: the view from above made sooner and smoother

**Asked by the user:** flying over the disc, the view from above took a second to load, with some stutter. Measured (headless, v166.1): the sheet's levels took 1-6 s each on their one thread (the coarse levels 3-4 times v165.4's: v166's dust and light), and each new level held the main thread 40-175 ms (in v165.4 too: the blend into the coarser levels, `sheetBlendDown`, read each coarser texel 16 times with an `exp` and a small array allocated per read, over the whole level; then the whole atlas, 5 x 256 x 256 RGBA floats, copied and scaled and sent to the graphics card).
- **A level shared among threads** (`SHEET.ws`: the cores less three, at most four; `onSheetPart`): each makes a band of its rows (`sheetLevel(..., j0, j1, raw)`, S normalised by the level's largest once all are in). On a PC with 8 or more cores a level comes ~3-4 times sooner (the workspace's two cores can't show it).
- **`sheetLevel`:** the arms' factors and the young layer's midplane once a texel, not at each of the 14 heights (the same values: identical levels).
- **The blend into the coarser levels:** only over where the finer level reaches (a quarter of the level), one bilinear read a texel (the levels are twice apart, so it falls between four texels: their mean), each level's transmission kept (`L.tr`): no `exp` per read, nothing allocated. Main thread per new level: 10-25 ms (2-core headless; less on a PC).
- **To the graphics card:** the atlas made once; each changed level's block sent on its own (`texSubImage2D`, one a frame, `SHEET.dirty`), unscaled (half floats hold the values); the CPU's sampling reads each level's own array (`L.at`), no atlas copy.

## v166.3: the Milky Way's arms and bar kept at high speed

**Asked by the user:** starting above the disc and firing far past the escape speed, the Milky Way turned to a shapeless blob, with no arms or bar. Found: past ~900 km/s (b > 0.003) the view is drawn with relativity (`REL.on`: aberration, Doppler colour and F^4 brightness), the graphics card's glow is set aside for the CPU's, and the CPU's glow (1) left out the sheet altogether (only the smooth model left: the blob) and (2) dropped to its coarse 112 columns with three blurs.
- **`sheetGlowCPU` with relativity:** each pixel's direction is taken back to the source's (`relSource`), the sheet sampled there, its light times F^4 and its colour shifted (red falls, blue rises with F), as the stars and the smooth glow already were.
- **The CPU glow at its full columns** (`GLOW_COLS_MAP`) when relativistic too (~15% slower a frame headless at 0.1c).
- **The sheet's levels** centred no further out than 11-19 kpc from the centre (the coarser the level, the nearer; `sheetTick`): flying far away, the levels stay over the galaxy instead of following the ship into empty space.
- Checked (`/tmp` script, RAW): 40 and 15 kpc above the Sun at 100, 3,000 and 30,000 km/s: the bar, the arms and the lanes as at low speed, the disc a little smaller ahead at 0.1c (aberration).

## v166.4 and v166.5: the glow steady when panning zoomed in (v166.5); the live dust without seams; the view from above without streaks

**Reported by the user:** (1) from the Sun at 12x, panning round the plane, the dust changed suddenly at certain angles; (2) from above, after a warp, streaks across the arms near the top of the view for a second or two.
- **(1) The live dust's march (`GLD_FS`):** its steps lie on planes across the line of sight's main axis (fixed in space, so the dust doesn't shimmer as the ship moves); where two axes are equal (45 degrees between x and y, in the plane) neighbouring pixels sampled the dust on different planes, a seam that swept across the view as it turned (seen at 12x from the Sun: a vertical line at the switch). Now within ~3.5 degrees of a switch both marches are made and blended (equal weights at the switch; `march(d, ax, ...)`). Those pixels cost twice.
- **(2) The blend into the coarser levels (`sheetBlendDown`):** a finer level made at another turn of the arms is read turned (v166.1), but which texels it covered, and how much, was judged from the unturned place: texels beyond its turned edge read its clamped edge rows (streaks), until the finer level was made again. Now the fade from where each texel reads it, over the box round its turned footprint.
- Checked (`/tmp` scripts): the seam at 43, 45 and 47 degrees gone; the coarsest level after a 0.5 rad turn between levels without the edge rows.
- **(v166.5) (1, the real cause; reported again by the user with screenshots: zoomed in towards the centre, a slight pan dimmed the whole glow ~3 times, live dust on or off)** Zoomed in, the telescope draws fainter stars as points and the glow keeps only the light of the stars it doesn't draw (`SCOPE.glowF` = 1 - drawn / unresolved). Both came from the one sky cell holding the view's centre, so panning across a cell's edge swapped the whole glow's brightness at once (at 8.3x from the Sun towards the centre, 0.81 -> 0.95 -> 0.92 over 3 degrees). Now each is the mean over the cells in view, weighted by how much of the view each covers (`scopeViewCells` counts the grid's directions in each): the glow's light left to the undrawn stars over the screen as a whole, changing smoothly as the view turns (the same sweep: 0.990-0.992).

## v166.6: the disc as a thick layer, seen at an angle or edge-on

**Asked by the user:** the disc looked good from inside it and near face-on, but at an angle or passing through it there were blocky glows round it (e.g. just below the disc, 5 kpc below the plane). Found: the disc seen from outside was a thin sheet (v162); lines of sight meeting it at a shallow angle (|sin b| 0.2 -> 0.08) were faded over to the sky maps (1.25 degree pixels): the blocky band round the disc's edge, and near the plane most of the view.
- **The thick sheet (`sheetGlow` on the graphics card, `sheetSample` on the CPU):** each line of sight through the layer |z| < 2.5 kpc (`SHEET_ZM`, out to 60 kpc, `SHEET_SMAX`) in steps (up to 32 on the graphics card, fewer where it crosses steeply; 14 on the CPU) placed finely near the midplane (uniform in asinh(z / h_dust), mixed with uniform in distance). At each step the levels' column values (light S, the dust's tau, zeta, the young share Q; `sheetAt` / `sheetAtCPU`: only the levels with a share read) and the vertical profiles integrated exactly over the step (`sheetProf`): the dust exp(-|z| / h_dust) (DUST_HZ, 115 pc, as `sheetLevel`'s), the light the share zeta mixed with the dust and the rest exp(-|z| / h_L), h_L from the light's mean height. Each step's light dimmed per colour by the dust in front of it. Face-on it is the thin sheet's sandwich exactly (the view from above unchanged); at an angle the near side's lanes are softened by the stars above them, edge-on the dust lanes cross the bulge and the disc.
- **The light's mean height (`sheetZbar` in a thread, `SHEET.zb`, 128 x 128 over +-26.7 kpc; `sheetZAt`; texture unit 15 `shZ`):** the light-weighted mean |z| of the populations' light (as sheetLevel's, without the arms), so the bulge stands taller than the disc and the outer disc flares as in the model.
- **Its weight against the maps:** where the coarsest level covers (along the line), and fully only where the line meets a fair share of the layer (the maps keep the halo's light along lines grazing its outskirts). The fade with the ship's height (0.5 -> 1.5 kpc) as before.
- Checked (`/tmp` scripts, as on screen): 5 kpc below the disc at 13.7 kpc (the user's view), 1.2 kpc below it at 12 kpc, nearly edge-on from 18 kpc, face-on from 20 kpc above the Sun (as v166.5). Headless (no graphics card) a frame with the disc in view is 2-3 times longer than v166.5's: to be checked on a PC.
- Tests: v162_test's share of lines drawn wholly from the sheet from 20 kpc up: at least 90% (the thick layer near the coarsest level's edge shares with the maps).

## v166.7: the thick disc without ladders or glow above the plane

**Reported by the user:** (1) at very oblique angles (2 kpc above the plane at 9.4 kpc) a hazy glow with dark blobs still showed above the disc's far edge; (2) dark patches repeated at regular intervals out of the plane above the centre and along the lanes, like the rungs of a ladder.
- **(1) The glow:** lines of sight just above the plane's horizon left the thick layer (2.5 kpc) soon and were given 40-80% to the sky maps (1.25 degree pixels: the bulge's and thick disc's light above the plane, blurred); and lines grazing the far side were judged "not covered" by the coarsest level, which was centred under the ship. Now the layer is 6 kpc thick (`SHEET_ZM` 180), the coarsest level is always centred on the galaxy (it holds the whole disc; its edge a circle 20-24 kpc out, the disc's light faded out with it), and the sheet's weight no longer depends on that coverage.
- **(2) The ladders:** a long grazing line through the layer had up to 32 steps, more than half a kpc apart, so a compact feature (the centre's lanes, the bulge's light) was met by a step or not, row by row in turn. Now: the line clipped to R < 24 kpc (`SHEET_RC`); up to 64 steps (`SHEET_NSMAX`; CPU 28), at most ~270 pc apart along the plane (`SHEET_HSTEP`); each step reads the levels over its own length (its footprint); and the steps are placed finely where the light and dust are, near where the line crosses the midplane and where it passes nearest the centre (`sheetWarp`; two segments, half the steps each, when both are on the line and over 2 kpc apart).
- **The light's mean height over the centre:** a finer grid over the inner +-2.4 kpc (38 pc a cell; `SHEET_ZHI`, the second half of `shZ`, `sheetZb` / `sheetZAt`): the 420 pc cells gave the bulge's cusp the whole bulge's height, a spike above it.
- Left: above the centre a soft glow (the bulge above the disc, drawn as the disc's column stretched vertically: narrower than a true spheroid).
- Tests: the levels' waits allow for the coarsest on the galaxy's centre (v162, v164 and the sheet scripts); v164's check of the coarsest made from the finer: the dust's transmission within 15% (its texels no longer aligned with the finer level's); v162 waits 15 s a view (the thick sheet's frames are slow headless, drawn over several).

## v166.8: the disc kept near the LMC and SMC

**Reported by the user:** in a polar orbit, ~2.6 Gyr on, the disc's new look vanished and the galaxy looked as before v166 (the sky maps' blur). Found: within ~30 scale radii of the LMC or SMC (`sstBigNear`; the SMC's ~32 kpc) the sky maps hold its light, and the sheet (the disc from out of the plane) was switched off wholly while any map held one (`sheetWt`). Now the sheet gives way to the maps only towards it (`sheetBig`, `sheetBigW`; `shBig` on the graphics card): a cone round its direction of its extent's angular radius (6 disc scale lengths, or 10 scale radii), faded over a further quarter; all of the sky only from inside 1.25 times that extent.
- Checked (`/tmp` script): 24 kpc from the SMC, between it and the centre, looking at the centre: v166.7 the maps' blob, now the disc as elsewhere.

## v167: the nebulae: the Eagle with the Pillars of Creation, the Orion Nebula, the Horsehead

**Asked by the user (queued 28-29 Oct, the split agreed 6 Nov):** star-forming nebulae round the young clusters, as real 3D structures to fly between; v167 the framework, the Eagle (NGC 6611) with the Pillars of Creation, and Orion (the Orion Nebula Cluster added; M42; the Horsehead against IC 434, lit by sigma Ori, added). Each checked against photographs (ESO's eso0926a, eso1103a and eso0202a; Hubble's heic1501a and heic2507a) and approved by the user.
- **The framework (`NEB_DEF`, `nebBuild`, `nebFrame`, `nebRender`, the shader `NEB_FS`):** each nebula a volume round its cluster or star, in its sky frame (east, north, towards the Sun), turning with its orbit. Ray-marched per pixel on the graphics card into a half-float target (texture unit 7, `nbT`), composited in the glow (`GLG_FS`): the background dimmed by the nebula's transmission (reddened, `NEB_KX`), its light added, a hue-kept tone where it dominates. Drawn again only when the view or the nebula's place changes.
  - **Primitives:** a cavity (an ellipsoid with noise, open on one side: a blister), round cones chained into pillars (a density at each end, linear along them), ellipsoids, EGGs; fine 3D noise on the surfaces (octaves faded under ~3 pixels).
  - **Light:** rims where a surface faces the light, from its ionising photons (n_IF^2 ~ Q cos i / (4 pi r^2 alpha_B h), its column averaged exactly over each step, `layerMean`), the cavity's gas, starlight scattered by the dust (albedo 0.6, HG g = 0.6), shadows from the structures; colours from the lines through Johnson B, V and Cousins R against the Sun. The stars dimmed through the nebulae's dust (`nebTauTo` in `dustTauTo`); the eye's adaptation (`nebSkyMean`).
  - **Stepping:** within the noise's reach of a smooth surface fixed half-layer steps (`band`); an ellipsoid's distance estimate never past its thinnest radius (inside too: the Veil had come out zebra-striped); thin gas's edge spread over most of its radius (structures thinning out fade).
- **Painted light (`map`, M42 and M16):** the procedural bowls and walls could not match the photographs, so their light comes from survey images: a 128 x 128 map of the emission measure (EM = 2.75 R) and a 64 x 64 colour map from the photograph, de-reddened by the model's dust in front, so from Earth each is the image again; their luminosity sets the eye's adaptation.
  - **M42 (`M42_MAP_B64`):** DSS2 IR (0.7 deg) calibrated to SHASSA's H-alpha, stars removed, the plate's saturated core filled to ~9e5 R; colour from eso1103a. **A blister in 3D** (`map.blister`): 80% of the light at the Huygens region (35% outside) in a thin layer on the bowl (a paraboloid ~0.2 pc behind theta1 Ori C), the rest from the gas filling the cavity in front of it (falling off over 0.5 pc, up to below the Veil): depth seen from the side or inside. The Veil (A_V ~1.2) kept; M43 in the image.
  - **M16 (`M16_MAP_B64`):** DSS1 red (DSS2's plates there disagree across a seam) with SHASSA's brightness, 50' on W205; colour from eso0926a registered on it (correlation 0.97). **Through a volume** (`map.vol`): each line of sight's light spread along its chord through an ellipsoid round the cavity, so ~40% of the glow lies in front of the Pillars. The Pillars and the Spire cut out of the images and kept in 3D; the Pillars moved 0.9 pc south-east onto their place in the registered image.
- **The Horsehead:** the head and neck measured on eso0202a, the cloud's face lit by sigma Ori; IC 434 is ~100-200 R: at the game's exposure barely visible (the screenshots for comparison used 30x). The face's cavity flat along the line of sight and dense only near its normal (its curving front and back walls had made a dark band in IC 434).
- **Data:** the Orion Nebula Cluster added to the open clusters (Kuhn et al. 2019; theta1 Ori C its bright member); theta1 Ori C and sigma Ori added as stars. The factfiles of NGC 6611, the Orion Nebula Cluster and sigma Ori have a Nebula section: what comes from observations and what is reconstructed.
- **Fixed on the way:** the glow dropped to the CPU at high zoom while Sgr A*'s lensing was far out of view (`bhLensInView`); NaN from `pow` of a negative channel (black speckles) and from tanh of a huge argument (a black disc); rays along a wall or a sheet ran out of their 900 steps (ribbing seen from the side).
- **Left:** the Lagoon, the Rosette, Carina, the Cone, NGC 3603, RCW 49, the reflection nebulae and the dust's scattered light (v168); the maps at 256 x 256 (finer filaments); a long-exposure camera mode (later). Close up (tens of pc) the eye's exposure washes these regions out.
- Tests: `v167_test.py` (in the quick set): the nebulae built, renders from Earth (no NaN; M42's middle not orange), stars dimmed through the Veil and OMC-1, the factfiles' Nebula sections. Shots: `scripts/v167_neb_shots.py <port> <prefix> name=E,N,W@e,n,w#zoom ...` (env NEB, NEBGAIN, RAW, PRINT, JS). Changed: v155_test and v156_test (69 open clusters, 67 with measured and adopted values: the Orion Nebula Cluster); the orbit analysis's precomputed frequencies (`AN_PRE`, `scripts/build_an_pre.py`) made again for the new cluster (v150-v152 failed without). The quick set: 49/49 (v164_test on its rerun; v158_test's "M35 ... while warping" alone, as before).

## v167.1: the nebulae as impostors (the frame rate)

**Reported by the user:** after v167 the frame rate was much worse, especially in the Solar neighbourhood (Frame timings: turning, median 31 ms, the slowest ~90 ms, nearly all of it the WebGL calls); a little better orbiting the Orion Nebula. Found: every turn of the view marched each nebula in view again (the target was the screen's), and from the Sun M42, M16 and the Horsehead are small but each was supersampled 16x.
- **Impostors (`nebRender`, `NEB_CP_FS`, `nebUniforms`):** each nebula is marched into its own square half-float texture and only copied onto the screen's target each frame (texture unit 5). Two kinds: the whole nebula, its axis its centre and its up its north, when it is far (over 1.5 bounding radii) and under ~1,500 texels across; else (near, inside or zoomed in) the view's cone widened 1.6x (1.25x inside), its axis the view's when drawn, only the nebula's box in it, drawn again when the view has turned out of the margin or the zoom changed. An impostor is marched again only when the ship's place relative to the nebula, the zoom (the glow's scale), its dust in front or the gain change. Headless (software GL), turning from the Sun towards Orion: 2.2 s a frame at 1x before, 0.17 s now; at 20x 13 s, now 0.28 s. The looks unchanged (M42 from Earth at 63x, the Pillars at 200x, inside M42: the same within a level or two).
- **The Horsehead's march sphere** capped at 14 pc (`d.Rb`): v167's cavity 30 pc long along the line of sight had made it 36 pc, the whole screen at 20x.
- Tests: v167_test checks that turning the view marches no impostor again.

## v167.2: the impostors drawn again in shares (the lag at M16)

**Reported by the user:** orbiting M16 the Pillars "look really amazing" but the lag was bad (Frame timings: the page's own work ~12 ms but a gap of ~150 ms; turning median 17 ms, 95th percentile 94 ms, worst 171 ms). Found: near or inside a nebula, each time the view turned out of its impostor's margin or the ship moved, the impostor (about 760 x 760 texels round the Pillars) was marched again whole in one frame, ~150 ms of the graphics card's time.
- **Drawn again in shares (`nebRender`):** a new drawing goes into a second (spare) texture while the old one is still shown, a share a frame, and is swapped in when complete. Each share is every k-th band of 8 rows of the nebula's box, each band its own scissored draw, so every frame's share costs about the same (bands in turn cost up to ~5x more across the Pillars than elsewhere; single rows would cost their whole pixel blocks on the graphics card). k from the texels a frame (`NEB.impPx`, from 131,072), adapted every 0.5 s while drawing: fewer when those frames are over 22 ms, more under 15 ms (16k to 2M). Only the very first drawing of a nebula (nothing shown yet) is done in one frame. Every share uses the ship's place when the drawing started.
- **Drawn again less often while moving:** an impostor is marched again when the ship has moved by over 1/1000 of its distance from the nebula's centre (at least 0.001 pc), not 1/100,000.
- Headless (software GL), 3.6 pc from NGC 6611 turning 1 degree a frame: frames that draw a share now ~9.5 s each, evenly (the whole drawing ~47 s, before in one frame); other frames 0.15 s. On a graphics card that took ~150 ms for the whole, a share is ~30 ms at the start, and less as the budget adapts.
- After a sudden large turn (out of the 1.6x cone) the old impostor shows the nebula only where it covered until the new one is complete (a few frames).
- Tests: v167_test checks that inside M16 a drawing takes several frames into the spare texture and matches one drawn at once; it and the shots script fix the budget (`NEB.ipAt = 1e15`) and wait for `!NEB.pending`.

## v167.3: v167.2's shares turned off (the dust jumped)

**Reported by the user:** v167.2 fixed the frame rate but the dust moved more jerkily while warping or turning. The impostor is a picture from one place: kept for longer (drawn in shares over several frames, and again only after the ship had moved 1/1000 of its distance), the nebula jumped further each time a new one was swapped in. Put back as in v167.1: an impostor drawn again whole, in one frame, when the ship has moved ~1e-5 of its distance. The shares stay in the code (`NEB.impShare`, off; v167_test still checks them). The real fix, agreed with the user: the nebulae's fields baked into 3D textures so a nearby nebula can be marched every frame (v167.4).

## v167.4: the nebulae's fields baked; near a nebula marched every frame (no jumps)

**Agreed with the user** (after v167.2's jerky dust): near or inside a nebula an impostor is a picture from one place, so the dust jumped each time a new one was drawn; drawn again whole it cost ~150 ms of graphics-card time round the Pillars. Now:
- **Marched directly every frame when near, inside or zoomed in** (`nebRender`): impostors only for the whole nebula when it is far and small on the screen (v167.1's other kind, the view's cone, unused: `NEB.nearImp` brings it back). The resolution adapts to the frame rate as before (`NEB.q`, 1.5 to 4).
- **The structures' fields baked into 3D textures** (`nebBakeStep`, `NEB_BAKE_VOX` = 500,000 voxels a frame; done once per nebula within 4 bounding radii): over the structures' box with 0.6 pc to spare, the smooth distance on a fine grid (R16F, M16 312 x 235 x 110, 0.026 pc), and on a coarser one (0.04 pc) the density, the noise's scale and striations, the cluster's light past the structures (RGBA16F) and the striations' axis (RGBA8); the cavity wall's two coarse noise octaves and its fade's noise over the bounding sphere's cube (RG16F, 128^3). Baked by the graphics card with the march's own functions (`bake` 1-4 in `NEB_FS`). The march reads them (`structsB`) instead of working out every round cone and ellipsoid, their shadows and four noise octaves at every step; the EGGs (0.01 pc), the surfaces' fine noise and the wall's finer octaves as before. ~40 MB of textures for M16.
- The rims' normals: the smooth field's differences over at least 3/4 of a voxel (shorter, trilinear facets showed), the noise's as before. The baked field has no per-ray masks, so the faint straight seams where a structure fell out of a ray's mask are gone.
- The cavity gas's clumping noise skipped for painted nebulae (multiplied by zero there).
- Headless (software GL), 3.6 pc from NGC 6611: a frame marched directly ~7 s with the baked fields (27 s without; v167.3's impostor drawn again 47 s). The look: the same within 0.6% (mean) seen from 3.6 pc; zoomed in, smoother rims and no seams (shown to the user).
- Tests: v167_test checks the bake near M16 (done, fine voxel <= 0.03 pc), the direct march (no impostor drawn), no NaN and the image within 3% of the unbaked; the scripts bake in one frame (`NEB.bakeVox = 1e8`).

## v167.5: the graphics card's time in Frame timings; the nebulae's resolution chosen from it, steadier

**Reported by the user:** in M16 after flying from the Sun, turning still not smooth (Frame timings: turning median 17 ms, 95% 25, worst 44, 11% over 20 ms; the slowest frame 47 ms of the page's own work, 18 of it the simulation's ticks, 27 drawing (10 the glow), and a 40 ms gap). Closing the Manoeuvre panel did not help.
- **The graphics card's own time** (`GPUT`, `gpuBegin`/`gpuEnd`/`gpuPoll`; EXT_disjoint_timer_query_webgl2 where the browser has it): the nebulae's pass, the live dust's march and the glow's final pass, each shown in Frame timings (median, 95%, worst over the last 5 s), or "(this browser cannot time the graphics card)". Also shown: the nebulae's resolution.
- **The nebulae's resolution (`NEB.q`)** chosen from their own time on the graphics card when it can be timed: coarser when one frame in ten took over 9 ms, finer when the finer one should take under 6 ms (the cost goes as 1 / q^2). Without the timer, from the frames: coarser when one in ten is over 22 ms (the median alone, the old rule, left the stutter), finer when nine in ten are under 17.5 ms (the old rule, a median under 14 ms, could never be met at 60 Hz). Finer only after two such windows in a row and a wait since it was made coarser (6 s, doubled each time a finer one had to be undone within 3 s): it had been able to go back and forth every 1.5 s, the target made again each time.
- **Tried and dropped:** the rims' normals from the noise's exact gradient (one evaluation in place of four). The rims changed visibly: the noise's scale follows the nearest structure's size, which varies through space, and the differences taken before include that (the surface the rims are drawn on is the field with its varying scale); the exact gradient of the noise alone does not. Kept as before.
- Headless, the simulation's tick at M16: median ~2 ms, worst 7-21 ms (the satellites' pull, the clusters' stars, the sky maps' slices); a slow frame runs up to four ticks to catch up, so its "tick" grows with the frame before.

## v167.6: the passes' times sampled where the browser cannot time the graphics card (Safari)

**From the user's Frame timings (v167.5) in M16:** the browser (Safari) cannot time the graphics card; turning median 17 ms, 95% 22, worst 33 (8% over 20 ms); the slowest frame 43 ms, nearly all of it (39 ms) in the WebGL calls, with no gap (Safari waits for the card inside the calls); the nebulae already at 1/4 of the glow's resolution (256 x 127). So the nebula is probably no longer the main cost.
- **`gpuProbe`:** where there is no timer, while Frame timings is shown, one frame in ~2 s waits for the graphics card (`gl.finish`) before and after each pass (the live dust, the nebulae, the glow's final pass) and times it; Frame timings shows those times over the last 20 s ("one frame in 2 s, waited for"). That frame is slower; the others untouched.

## v167.7: the sampled times waited for properly in Safari

**From the user's Frame timings (v167.6), starting in M16 at 1 s/s:** turning median 17 ms, 95% 18, worst 50 (3% over 20 ms); the slow frames only in the first second (shaders made, the fields baked); the nebulae at 1/2.5 of the glow's resolution. But every sampled pass read 0-1 ms: Safari's `gl.finish` does not wait for the graphics card. Now `gpuSync` reads one pixel back from a 1 x 1 target (which does wait) before and after each sampled pass.

## v167.8: the clusters' dimming kept; the bake done on the way; the nebulae's resolution not cut for others' slowness

**From the user's Frame timings (v167.7) in M16, after arriving:** "sometimes fine, sometimes not", worst just after warping in; turning median 17 ms, 95% 30 (12% over 20); the slow frames 64 ms (the clusters' light 17 ms of it, the simulation 15, a 38 ms gap) and 47 ms (42 ms in the WebGL calls); the nebulae at 1/4 of the glow's resolution (the Pillars blocky). The sampled times still read 0: Safari's waits (even reading a pixel back) don't show the card's time from the page.
- **The clusters' light (`sstGlow`):** the dust's dimming to every cluster and dwarf (`dustTauTo`, a march through the dust map for each) was worked out again at every redraw of the glow, every frame while turning; now kept per object until the ship has moved 1/1000 of its distance or the dust map changes. Headless at M16, turning: the clusters' part from ~4-8 ms to ~0.2 ms; the whole of `sstGlow` ~1-4 ms (the LMC's and SMC's discs and the extended objects, per glow pixel, the rest).
- **The bake on the way (`nebBakeIdle`, every other frame):** a nebula's fields are baked from 12 bounding radii (was 4), whether or not the nebulae are drawn (flying fast the glow is drawn by the CPU, the relativistic view, and nothing baked), so it is done before arriving rather than on top of the arrival's own work (the sky's maps made again and sent).
- **The nebulae's resolution without a timer** (Safari) no longer made coarser than 1/2.5 of the glow's from the frames' times alone: the slow frames were mostly not the nebulae's, and at 1/4 the Pillars were blocky.

## v167.9: the nebulae can be switched off (settings)

**From the user's Frame timings (v167.8), starting in M16:** "maybe a bit better, but still not smooth": turning median 17 ms, 95% 30, worst 50 (13% over 20 ms); the slowest frames now 41-42 ms almost all in the WebGL calls (35-37 ms: waiting for the graphics card), the clusters' light no longer among them; the nebulae at 1/2.5. Safari shows no times per pass, so which pass is too slow is to be found by switching them off in turn.
- **Settings: "Nebulae (the Eagle, Orion, the Horsehead)"** (on by default; remembered, `gfs-nebulae`), next to "Live dust on the graphics card".

## v167.10: near a nebula a quarter of its pixels marched a frame, the rest carried over

**Found by the user (v167.9's switch):** in M16 "perfectly smooth when [the nebulae are] off": the remaining waits for the graphics card (35-37 ms frames) were the nebula's march.
- **A quarter a frame (`NEB_TA_FS`, `nebTaInit`, in `nebRender`):** when any nebula is marched directly (near, inside, zoomed in), it is marched into a quarter-size target, one pixel of each 2 x 2 in turn (`jit` in `NEB_FS` and `NEB_CP_FS`: the target's pixel i is the screen's 2 i + phase). A full-size pass then takes this frame's pixels from it and the rest from the last frame's image, moved to where the view now puts them (exact for turning; the ship's own motion, slow, left out), or the new quarter enlarged where there is none (the view's edge after a turn, a change of zoom or size, a jump). While the view or the ship moves, the carried-over pixels are held within the range of the new ones round them (no smears). Still, three more frames are drawn (`NEB.pending`), so every pixel is marched again: the same as all at once (headless: identical to v167.4's to 2e-4).
- Headless at 3.6 pc in M16, turning 0.34 degrees a frame: 3.3-4.5 s a frame against 12.7 s all at once; the image while turning within 0.45% of the full march's.
- Impostors only (far nebulae): all pixels, as before (their copies are cheap). `NEB.taa = false` turns it off (v167_test's bake check does).

## v167.11: v167.10's quarter march off; the stars' dimming through M16 cheaper

**From the user's Frame timings (v167.10) in M16:** no better (turning median 17 ms, 95% 29, worst 62, 15% over 20 ms), and while warping the Pillars were blocky and jittery (the carried-over pixels held to the range of the new quarter's, every frame while the ship moved). So the march's number of pixels is not what makes the stutter.
- **The quarter march off** (`NEB.taa = true` brings it back; v167.10's notes stand).
- **The stars' dimming through the nebulae (`nebTauTo`):** inside M16 every star's line crosses its sphere (~1,000 lines a frame). Lines that go right through are kept per direction (0.1 degree cells) until the ship has moved 0.001 pc relative to the nebula; the structures are skipped when the line misses the sphere round them all, the wall when both ends are inside the cavity. Headless: ~2 ms a frame for the nebulae's part of the stars (cold), under 2 ms warm.
- Headless, the page's own work per frame turning in M16 (warm) with the nebulae on is ~9 ms, ~11 ms with them off: what the nebulae cost the page itself is small; the remaining stutter with them on is on the graphics side, which Safari doesn't let the page time.

## v167.12: the Pillars' edges smoothed over frames; fewer steps by the structures

**From the user, in Chrome (which can time the graphics card):** the frames on time (turning median 16.7 ms, 95% 17.6), but the Pillars "look laggy": their edges pixelated and step-like, the steps moving about when panning. Chrome's timer: the nebulae 13.4 ms a frame (95% 17.4) at 256 x 122, 1/4 of the glow's resolution, where the resolution control had taken it; the live dust 4.7 ms; the glow 13.1 ms. (In Safari the frame timings are still bad.)
- **Smoothed over frames (`NEB_SS_FS`, `nebSsInit`, in `nebRender`):** when a nebula is marched directly, each frame's march is offset by a fraction of its pixel (Halton 2, 3; `jit` in `NEB_FS` and `NEB_CP_FS`) and blended (15%) into an image at the glow's full resolution kept from frame to frame (two textures in turn; `NEB.out`, which the glow reads), moved to where the view now puts it (turning: exact). Still, it is drawn for 24 more frames and settles to the nebula sampled at many points in each of its pixels: smooth edges, not steps. The kept pixels are held within the range of the new ones round them (no smears). Moving over 0.001 pc a frame relative to the nebula (warping), a jump, a change of zoom, size or resolution: no offset, the march alone enlarged, as before. `NEB.ss = false` turns it off. Headless at 1/4: the steps gone still and while turning (slightly softer while turning).
- **v167.10's quarter-a-frame march dropped** (off since v167.11).
- **Fewer steps by the structures:** within the band round a structure's smooth surface the steps were fixed at h/2 (0.01 pc); now the noisy field's distance over a bound on its slope (`surfL`: the noise octaves' amplitudes over their wavelengths, x2, as weighted at that footprint, plus the smooth field's 1), at least h/2: a step can't cross the surface. Headless (M16's impostor from 3.6 pc): the steps in the band halved, the longest rays 255 steps to 214 and the rays over 200 steps from 12,377 to 28. The look the same (0.08% from 3.6 pc, 1.7% zoomed in 5x).

## v167.13: the smoothing kept while the ship moves (warping); Safari's nebulae down to 1/4 again

**The user (v167.12):** smooth at 1 s/s, also turning, but step-like edges while warping (v167.12 dropped the smoothing when the ship moved over 0.001 pc a frame, since the kept image was only moved for turning); and Safari still worse than Chrome. Agreed: both below.
- **The light's depth:** the march also writes, per pixel, where the ray becomes half opaque, else its light's mean distance (pc; `oD`, a second target `NEB.td`, R16F; the impostors' copies write far). The smoothing (`NEB_SS_FS`) now works in the nearest drawn nebula's frame: each pixel's point, at the nearest depth of the new pixels round it, is found in the last view from where the ship was then, so the kept image follows the ship's motion as well as its turning. Kept up to 0.05 pc a frame (was 0.001); moving, 25% of each new frame (15% still), for less lag. Headless at 1/4, moving 0.008 pc a frame for 12 frames while turning: smooth edges, no ghosts.
- **Safari (no timer):** the nebulae's resolution can go down to 1/4 of the glow's again (v167.8 had held it at 1/2.5 because the Pillars were blocky at 1/4; now smoothed). In Chrome the timer had taken it to 1/4 for its 13 ms; at 1/2.5 Safari drew ~2.5x the pixels, the likeliest reason it was worse.

## v167.14: a benchmark of the nebulae's march on the player's graphics card; less wobble while warping

**From the user (v167.13):** in Chrome "a bit of wobble in the edges" while warping; in Safari still bad, now with the nebulae at 1/4 (turning median 17 ms, 95% 33, 32% over 20; the live dust at 1/2). Chrome's timer had put the nebulae at ~13 ms a frame at 1/4 of the glow's resolution (~31,000 pixels, ~0.4 microseconds a pixel): too costly for the frame on this card, and headless (software GL) can't say which part of the march is (its costs are a CPU's).
- **The benchmark (`nebBench`, Shift+B with a nebula in view, where the browser can time the graphics card: Chrome):** the nebulae's pass timed, 12 frames each with the view held, as drawn and with parts of the march switched off in turn (`dbgM` in `NEB_FS`): no surface noise, no rims' normals, neither, the finer noise or all of it from a texture of its lattice (`NZ`, 128^3, one filtered fetch for eight hashes; a different random pattern of the same kind), no wall noise, steps x2. Shown in Frame timings. As drawn the march is unchanged (the texture used only in the benchmark).
- **Warping:** the kept image takes 15% of each new frame while moving too (25% in v167.13): the new frames' sub-pixel offsets showed, the edges wobbled.

## v167.15: the nebulae's resolution from the frames alone; no offsets while moving fast

**From the user (Chrome, v167.14):** still, the frames on time (median 16.7 ms, 95% 17.3) while Chrome's timer read the nebulae 10.9 ms, the live dust 7.9 and the glow 10.4: ~29 ms of "graphics card time" in 16.7 ms frames, so the timer counts more than the card's own work for this page (other work on the card in those intervals); yet v167.5 took it to choose the nebulae's resolution (coarser over 9 ms), which held them at 1/4 in Chrome. The benchmark's results did not show (Shift+B seems to have reached an older page: the retrograde hold, the plain B key, was on). And the edges still wobbled at 1 Myr/s, at angles where the Pillars were against the bright Galactic centre.
- **The resolution from the frames' intervals alone** (`NEB.qByGpu = true` to use the timer again): coarser when one frame in ten is over 22 ms, finer when nine in ten are on time, as in Safari.
- **Moving fast** (over 0.005 pc a frame relative to the nebula: 1 Myr/s in an orbit round NGC 6611 is ~0.04): no sub-pixel offsets (the motion itself moves the samples about), 30% of each new frame.

## v167.16: a nebula's structures marched apart, finer; the resolution control steadier; a Nebula quality setting

**From the user (v167.15, Chrome):** the edges pixelated, the pixels crawling ("wobble") where the Pillars are in front of the Galactic centre while warping; the nebulae looked no different; still frames 17% over 20 ms at 1/2.5. The benchmark on their card (Shift+B, the nebulae at 410 x 195; Chrome's times inflated, but in proportion): as drawn 12.9 ms; no surface noise 11.4; no rims' normals 9.5; neither 9.0; the finer or all noise from a texture 12.4 / 11.6; no wall noise 12.1; steps x2 7.6. So the time goes as the march's steps, not its noise: agreed with the user to march the structures apart.
- **Split (`nebRender`, `NEB_FS` nMode 1 and 2, `nebSBall`, `nebMidTarget`):** for a nebula with structures marched directly, a low-resolution pass (1/2.5 of the nebulae's resolution; `NEB.t` in front, `NEB.tb` behind, with the far nebulae's impostors, `NEB.td` the depth; three targets) for the light in front of and behind a box round the structures (in the nebula's axes: each round cone's middle with half its length and 1.9 x its larger radius + 0.6 pc to spare, each ellipsoid's 1.9 x its largest radius + 0.6 pc), and a finer pass (the nebulae's resolution) for the light within the box only, over the box's sphere's box on the screen. One march per pass: the low-resolution pass's march keeps the light before the box apart (`gFront`) and skips the box (three marches inlined had made the shader too large for software GL to compile in minutes). Put one over the next in `NEB_SS_FS` (the smoothing over frames; the sub-pixel offsets on the finer pass only). Tried first: the union of spheres round each structure (tighter, but its chord jumped from ray to ray: seams and arcs where the two resolutions disagreed); snapping the cuts to the steps' grid (sharp jumps again). Kept: the box (its chord changes smoothly), and steps of at most 0.15 pc within 1.2 pc of each cut (at 0.6 pc the error of the step at the cut came and went with where it fell: faint arcs a step apart). The look: 0.7% from v167.15 from 3.6 pc, 1.0% zoomed in 5x, 2.1% from the side.
- **The cost (headless, software GL):** from 3.6 pc at 1x, 9.9 s a frame against 12.8 s (-23%); zoomed in 3x on the Pillars no change (the box fills the view). From the user's orbit (~3.6 pc) the box holds much of each ray, so the saving is modest: told the user.
- **The resolution control:** coarser when over 5% of the frames take over 20 ms, finer only after three windows in a row with none over 18.5 ms and 10 s since it was made coarser (doubled when undone within 3 s).
- **Settings: "Nebula quality"** (Auto, as the frame rate allows; Low 1/4, Medium 1/2.5, High 1/1.5 of the glow's resolution; remembered, `gfs-nebq`; `NEB.qUser`, `nebQ()`): on some cards the Pillars can't be both sharp and at 60 frames a second, so the player chooses. Frame timings shows both passes' sizes.

## v167.17: v167.16's split undone; the detail held to the nebulae's resolution (no steps crawling while warping)

**From the user (v167.16, Chrome, Low):** "much worse": turning median 29.9 ms (92% over 20), still 34% over 20; Chrome's timer the nebulae 25 ms at 256 x 132 (~11 ms at that size in v167.15: twice the cost a pixel); the slowest frames 87-101 ms waiting for the card; and a seam across the background (very likely an edge of the box round the structures seen edge-on, where the two passes disagreed). Likely: the steps of 0.15 pc within 1.2 pc of each cut (up to ~64 more a ray), the larger shader, and little saved from the user's orbit (near or inside the box). Headless (software GL) had shown it 23% cheaper: what is faster on the CPU need not be on the user's card. Agreed: undo it; new drawing code only as a benchmark option first, measured on the user's card (Shift+B in Chrome) before it is the default. The user: less detail is fine, but no jittery pixels while warping (the Low setting's steps crawled).
- **v167.16's split undone** (the march as in v167.15). Kept: the Nebula quality setting and the steadier resolution control.
- **The detail held to what the resolution can show (`fpK`, 2):** the footprint `fp` (from a pixel of the nebulae's own resolution) now taken as 2 pixels: the surfaces' noise octaves under ~6 pixels faded out, the rims' layers and the structures' edges at least ~1 pixel thick. At Low (1/4) the Pillars' edges were steps 4 screen pixels high that crawled as the ship moved; now soft. Less fine detail at every setting (at High, 1/1.5, little). Headless ~5% cheaper (fewer octaves, longer steps by the rims). `NEB.fpK = 1` for the old detail.

## v167.18: the context loss fixed; a Nebulae category in the launch menu; the nebulae at high speed; the nebulae from afar

**Agreed 10-11 Nov (the handover's v167.18, order 1, 2, 5, 3; the user, 11 Nov: "the appearances of all nebulae need improving from a distance", and the nebulae their own colours and symbols).**
- **1. The local dust lost after flying round M16 (a WebGL context loss):** reproduced with `WEBGL_lose_context`. On a loss the glow and the live dust were reset, but the nebulae kept their programs, textures and framebuffers from the dead context; on the new one their calls failed (~250 INVALID_OPERATION errors a loss, "too many errors"), with the units the live dust's march reads left bound to whatever they last held. Now `glgDropGpu()` forgets every WebGL object (the glow's, the live dust's with its cube, the nebulae's programs, targets, impostors, baked fields, maps and noise, the timer's queries) on a loss and whenever the context is made again; each part rebuilds itself when next used. If the browser does not restore the context within 3 s, a new canvas and context are made (`GLG.fresh`). Also: a nebula's baked fields (up to ~50 MB of the card's memory) are let go when the ship is over 2.5 x `NEB_BAKE_R` bounding radii away (less memory pressure, the likeliest cause of the loss). Checked: after a loss near M16, restored or not, and a relaunch at the Sun, the live dust's march is identical to before (`scripts/v167_18_lose.py <port> [norestore]`).
- **2. The launch menu's Nebulae (`neb:orion`, `neb:eagle`, `neb:horsehead`; `nebStartState`, `NEB_START_PC`, `NEB_START_AT`, `nebHint`):** a category after the open clusters (the clusters stay in their own list under their names). Each start is on the line from the Sun to the nebula, on the Sun's side, the nose at it, so the first view is Earth's, larger: the Orion Nebula 8 pc out (its image ~34 deg across; its bounding sphere is 6.3 pc), the Eagle 25 pc (the Spire and Pillars in the middle of a ~25 deg glow), the Horsehead 15 pc from the head (outside the 14 pc march sphere; at 10 pc the ship was inside the long cavity and saw only its wall). Moving at the circular speed round the cluster or star at that distance (0.1-1.2 km/s), but these distances are outside their spheres of influence (the Galaxy's tides 85% to several times their pull: the card says so), so the ship is put in its cluster's or star's frame with it as the target (as Find's Frame button), not its sphere's, and the SAS holds the attitude (Centre would turn the nose to the cluster, off the nebula). The card is the cluster's or star's factfile with its Nebula section.
  - **Their own colour and symbol:** H-alpha pink (`#ff9ab4`) and a hollow square (the star atlases' sign for a bright nebula) in the menu; on the map a pink hollow square the nebula's size once zoomed in, named in pink below it at the zoom that names the open clusters (or when chosen in the menu); a click on it targets its cluster or star. Find has a Nebulae category (M16, M42, Pillars of Creation, IC 434, B33 ... found by name).
- **5. The nebulae while flying fast (`glowNebCPU`):** above ~900 km/s the glow is the CPU's (the pilot's aberration) and the nebulae, drawn only in the WebGL glow, vanished: from the Sun to M16 the Eagle appeared only at the orbit insertion burn. Now wherever the glow is the CPU's (also with the WebGL glow switched off), the nebulae are still marched on the graphics card (if there is one) at the CPU glow's resolution, each pixel's line of sight taken back to the direction at rest (`relSrc` in `NEB_FS` and the impostors' copy, `NEB_CP_FS`), its light F^4 brighter and colour-shifted (R / F, B x F, as the CPU glow's maps), read back and laid into the glow before its tone (the background dimmed by their dust, their light added, the hue kept where it dominates, as `GLG_FS`). Not smoothed over frames there. From the Eagle's start at 1,000 and 15,000 km/s towards it the nebula is as at rest, a little smaller and bluer at 0.05 c.
- **3. The nebulae from afar:**
  - **The flickering white square from the Sun:** the impostor (a picture of the far nebula) was copied with one sample per pixel of the nebulae's target, which was 1/1.5-1/4 of the glow's resolution and then enlarged: a nebula a few pixels across was a soft block of 2-4 screen pixels, and its bright core was caught or missed as the view turned. Measured on M42 from Earth at 1x turned by quarter pixels: its summed glow varied 34% and its peak 147-230 (v167.17); now 8% and 228-230. Now the impostors have mipmaps and the copy averages each pixel's footprint, and when every nebula in view is far and under ~64 px in radius the target is at the glow's full resolution (the copy is cheap).
  - **The painted map's square:** its light now fades to nothing round a circle inside the square (60-97% of the half-width), not over 8 pixels from the square's edges: from nearer, the Eagle's glow ended in a sharp-edged square.
  - **The Eagle's radial streaks seen from nearer (`NEB_VLO`):** its painted light was spread along each line of sight from Earth through an 11 pc deep volume, so from 25 pc (the new start), off that line, every bright detail was drawn out into a streak: a starburst. Now the map is split: its smooth part (a lower envelope: the minimum over 5 pixels, then a Gaussian blur of 5 pixels, held under the map; 43% of its light) through the volume as before, the rest (the detail) in a thin layer (0.3 pc) at the volume's middle. From Earth the two add up to the image (the nebula's light within 1%); from the start the filaments are sharp and there are no streaks. `NEB_VLO.on = false` puts the old way back.
- **4. Orion from behind (not done; data and the user's agreement needed):** confirmed: from 8 pc behind the Trapezium the view is black (the uniform wall behind the bowl fills the 6.3 pc sphere, hiding the Milky Way too). The proposal stands (OMC-1 / Orion A as a finite cloud from a published dust map, e.g. Lombardi et al. 2014's Herschel-Planck map); the map has to come through the user's browser (VizieR, CDS and Zenodo are blocked from the workspace).
- **Seen on the way:** the Horsehead from its start (15 pc) and from Earth is near-black at the game's exposure (IC 434 is ~100-200 R), as v167 found; a long-exposure camera mode would show it (later).
- Find's categories: "Globular clusters" shortened to "Globulars" and their buttons narrower, so the nine stay on one line (v148_test, v149_test).
- Tests: the quick set 48/50 (v148_test, v149_test and node_test on their rerun; v150_test failed under load and passed alone; patch_test's "round the Sun, 100 orbits" fails on v167.17 too, today's Earth). `v167_18_test.py` (in the quick set; 13 checks: the losses, the menu's starts, Find, the relativistic view, M42 steady from Earth, the split Eagle the same from Earth). Diagnostics: `scripts/v167_18_lose.py`, `v167_18_menu.py`, `v167_18_rel.py <key>`, `v167_18_starts.py [keys]` (each nebula from its start and from Earth at the same scale; env PRE, NQ, JS), `v167_18_flicker.py <port>`, `v167_18_seq.py <start>...`.

## v167.19: the nebulae as bodies of their own, with their gas's mass; launched in orbit round them; the Trapezium's stars

**Agreed 11 Nov (the handover's v167.19); the masses agreed by the user on 13 Nov (the Orion Nebula: the local filament; the Eagle: the whole cloud, 1.3e5 Msun; the Horsehead: the head with an estimate for the L1630 ridge).**
- **The nebulae as bodies (`NEB_BODIES`, `kind: 'neb'`, after the open clusters in `SAT_DATA`):** the Orion Nebula (M42), the Eagle Nebula (M16) and the Horsehead Nebula (Barnard 33) each a body of its own with its molecular gas's mass as a Plummer sphere: their own name, factfile ("Mass of its gas", the mass within the measured radius and its source, the tidal radius, its cluster or the star that lights it, and "Its look": what is measured and what reconstructed), pink map square (a click targets the nebula; the frame's bracket round it), frame and readouts. Find's Nebulae target them; the clusters' factfiles name the nebula round them. They have no stars or light of their own (`sstInit`), and are physics bodies like the clusters (the ship feels their pull; `C.kind` 0).
  - **The Orion Nebula:** the Integral-Shaped Filament through the Trapezium (Stutz & Gould 2016: line mass 385 (w/pc)^(3/8) Msun/pc for 0.05-8.5 pc, ~470 R^1.375 Msun within R pc): 14,000 Msun, 5 pc scale (3,350 within 4 pc, 8,800 within 8.5). The rest of Orion A (~89,000 Msun, Lombardi et al. 2011 at 403 pc, ~90 pc to the south-east) left out. On the Trapezium Cluster's initial conditions (the same track).
  - **The Eagle:** the M16 giant molecular cloud, 1.3e5 Msun over 30 x 10 pc round a ~10 pc cavity (Nishimura et al. 2021, FUGIN; NANTEN2 2017), 8 pc scale, on NGC 6611's track. (The Pillars: ~200 Msun of it, White et al. 1999.)
  - **The Horsehead:** Barnard 33 is only ~27 (CO) to 43 (virial) Msun within ~0.3 pc (Pound et al. 2003); with the L1630 ridge behind it (no published mass reachable: ~5,000-10,000 Msun over ~6 x 8 pc from 2MASS extinction, an estimate, marked so): 7,000 Msun, 3 pc scale, centred on the head (3.9 pc east, 0.6 north of sigma Ori), moving with sigma Ori. Its drawing now follows its body (`nebFrame`: the body's place less its offset `at`); sigma Ori is put on the body's finer integration grid (`C.h`; on the stars' 4.3 Myr steps it drifted ~0.4 pc a Myr from the nebula); the two still move apart and together by ~1.5 pc over tens of Myr (the tides on two bodies 4 pc apart; stars do not feel the clusters' or nebulae's pull).
- **The launch menu's Nebulae now in orbit round the nebula** (its gas, with its cluster's mass where they share a place), on the Sun's side as before, well inside the tidal radius (`jacobiAt`): the Orion Nebula 8 pc (r_J ~36 pc, tides ~2% of its pull, 2.4 km/s, once round in 21 Myr), the Eagle 20 pc (was 25; r_J ~63 pc, ~6%, 4.9 km/s, 25 Myr), the Horsehead 14 pc (was 15; r_J ~28 pc, ~21%, 1.4 km/s, 61 Myr; any nearer and the ship is inside the 14 pc sphere its long cavity is marched in). The nebula is the frame and target (its sphere of influence's frame when inside it: Orion and the Eagle); the card is the nebula's factfile with the orbit's radius, tidal radius, the mass inside it, speed and period. Checked: over 64 Myr at 1 Myr/s the orbits stay bound (Orion 7.3-8.4 pc, the Eagle 18.4-20.5 pc, the Horsehead 11.1-15.3 pc).
- **Names:** the Orion Nebula Cluster is now "Trapezium Cluster (Orion Nebula Cluster)" (found by either name, and by M42 with the nebula); NGC 6611 "NGC 6611 (M16)" (strictly the cluster: the nebula is IC 4703); M16, NGC 6611, IC 4703 and Eagle find both the cluster and the Eagle Nebula (M16).
- **θ1 Ori A, B and D** added as stars beside θ1 Ori C (members of the Trapezium Cluster, riding its pull): A (B0.5V, V 6.73, ~22 Msun: A1 15.3, A2 4, A3 ~2.6), B (B1V, V 7.96, the BM Ori multiple, ~20 Msun), D (B1.5V, V 6.70, ~22 Msun: D1 16, D3 6), at the cluster's 403 pc, placed by their J2000 positions (Wikipedia's compilations; Allen et al. 2017 for the systems' totals).
- The orbit analysis's precomputed frequencies rebuilt (`scripts/build_an_pre.py`: 307 bodies). The launch menu's dwarf count is now by kind (the nebulae are not dwarfs).
- **Orion from behind: not done.** The data is found: Lombardi et al. 2014's Herschel-Planck maps are VizieR J/A+A/566/A45 (`maps.fits.gz`, 175 MB, at cdsarc.cds.unistra.fr/ftp/J/A+A/566/A45/), blocked from the workspace; the user agreed to fetch it through their in-app browser, but the session's approvals went unanswered, so it waits for the next session.
- Tests: the quick set 50/51 (v150_test failed under load and passed on its rerun, as in v167.18; v167_test's factfile check updated for the nebula's own factfile: NGC 6611's and sigma Ori's now name the nebula). `v167_19_test.py` (in the quick set; 11 checks: the bodies and their masses, Find, the names, θ1 Ori A/B/D, the menu's counts, the starts' orbits and tidal radii, launched at each, Orion's orbit kept for 20 Myr, each nebula drawn on its body, the factfiles). v167_18_test's start check now expects the nebula as the frame and target. Diagnostics: `scripts/v167_19_smoke.py`, `v167_19_orbit.py [keys]` (each start's distance from its nebula over 64 Myr), `v167_19_sig2.py` (sigma Ori against the Horsehead's body).

## v167.20: the Eagle in 3D (a shell in its cloud); the Orion Nebula sharp from the Sun; the Trapezium hidden from behind; the nebula starts on Centre

**Asked by the user (14 Nov), with screenshots: M42 pixelated from the Sun at ~2.5x; the SAS on Centre at a nebula start as at any other orbit; the Trapezium's stars still visible from behind the cloud; the Eagle a thin sheet from the side, the Pillars and Spire floating in diffuse gas, thicker dust round the edges wanted if realistic.**
- **The far nebulae at full resolution once still (`nebRender`):** a whole impostor (a far nebula's picture) was always marched at 1 / `nebQ()` of the screen's resolution and the screen's target went to full resolution only when every nebula in view was under 64 px in radius, so from the Sun at 2.5x the Orion Nebula (~70 px) was a few blocks at Auto's 1/4 (the user's screenshot). Now the screen's target is at full resolution whenever every nebula in view is a whole impostor (up to ~700 px), and the impostor is drawn again at full resolution (up to 512 px across) once the nebula has held still relative to the ship for 0.3 s (`im.pk`, `im.pkAt`; at 1 / `nebQ()` while it moves, when it is drawn every frame anyway; `NEB.refine` kept on meanwhile so the finer one follows). Drawn once, then only copied: no cost while still. `scripts/v167_20_m42.py <port> <out> [zoom]`.
- **The SAS on Centre at a nebula start** (v167.18 had it off, the nose kept on the nebula's point rather than its cluster; since v167.19 the target is the nebula itself).
- **Stars dimmed by the nebulae they are in or behind (`starNebAV`):** the catalogue's stars (bodies: θ1 Ori A-D, sigma Ori, ...) were never dimmed by any dust, as their M_V is as seen from Earth with its extinction in it; so from behind the Orion Nebula the Trapezium shone through OMC-1. Now a star inside a nebula's sphere gets the nebulae's dust along the line from the ship (`nebTauTo`) less that along the line from the Sun (`nebTauTo(..., from)`, kept per star for 0.05 Myr), as A_V and reddening: from the Sun's side unchanged (0), 8 pc behind the Trapezium ~18 magnitudes fainter (hidden).
- **The Eagle as a shell in its cloud (`map.shell`; the shader's `pmB`, `pmK`):** its painted light was spread through an 11 pc deep box with the detail in a flat 0.3 pc layer (v167.18), so from the side it was a thin bright sheet in a block of diffuse glow. Now as the Orion Nebula's blister but scaled to M16: the image's detail (the split's, `NEB_VLO`) on a layer on the cavity's back wall, curved (`sheetZ`, 0.4 pc thick, thickening to 3.6 pc beyond the cavity's rim, the rim raised 3 pc towards us), the smooth part 15% on it and 85% in the ionised gas filling the cavity in front of it (nearly even in depth, at least 4 pc deep, its top fading over 2 pc), and the molecular cloud's dust wall behind and round the cavity (2.5 pc thick, was 1.5; only behind the light's layer and as far as the image reaches, so no dark ring round it from Earth). Seen from the side: the glowing cavity with the cloud's dark lit face round its back and sides, no sheet. The M16 cloud does surround its cavity (Nishimura et al. 2021: a CO shell 1-5 pc thick round a ~10 pc cavity), so the dust is realistic. From Earth the image again, a little dimmer (the nebula's own light ~10% less than v167.19's at 15x; the cloud now dims the Milky Way behind it). `NEB_VLO.on = false` puts the whole image on the shell's split as before v167.18; restoring `map.vol` (in the comment) gives v167.19's look.
- **The pilot's view marks a nebula with a pink hollow square its size (as on the map), named below it:** its name had been drawn over its cluster's (the Trapezium Cluster's and the Orion Nebula's labels overlapped in the user's screenshot), with a globular cluster's ring.
- **Cost:** the shell's march near and inside M16 as v167.19's volume (headless, SwiftShader: inside 4.2 s against 4.3 s a frame at 1/4, from 20 pc east 3.1 against 3.5; `scripts/v167_20_time.py <port>`): its gas taken in 0.6 pc steps (the mean over each step is exact; 0.3 pc steps had made it 2.4x slower). The finer impostors once still: at most 512 px across (a one-off march; at full size v167_test's views from Earth at 63x went over its 15 minutes headless).
- Tests: the quick set 50/52 then both passed alone (v158_test on its rerun as known; node_test's "point, fire, cut off" timing failed twice in the batch and passed alone; v167_test timed out at 900 s before the impostors' cap, 13/13 in 877 s after). `v167_20_test.py` (in the quick set; 6 checks: the SAS at the nebula starts, M42 from Earth at 2.5x at full resolution, the Trapezium hidden from behind and as before from the Sun's side, the Eagle a shell, the pilot's nebula markers). v167_18_test expects the SAS on Centre. Diagnostics: `scripts/v167_20_m42.py`, `v167_20_eagle_sum.py <port>` (the Eagle's own light from Earth), `v167_20_time.py`; `v167_neb_shots.py`'s `NOPEND=1`.

## v167.21: the Orion Nebula's molecular cloud from a dust map (Orion from behind); the Eagle's Pillars and Spire emerging from its cloud

**Asked by the user (14 Nov): the Pillars' and the Spire's bases joined to the surrounding cloud, more realistic (then, after a first try with a thin connecting ridge: "they sort of emerge from the walls - have a look at the real nebula"); and Orion's dust map fetched (agreed), "unless there's an easier way, akin to the Eagle".**
- **Orion's cloud measured (`ORION_AV_B64`, `d.cloud`, `nebCloudBuild`, `nebCloudTex`, `nebCloudTau`, the shader's `pmC`; `NEB_CLOUD.on`):** the easier way: no 175 MB FITS. Lombardi et al. 2014's maps are not a HiPS and CDS's cutout service (hips2fits) answered 404; the Herschel Gould Belt maps' HiPS host refused the browser. So, as for the Eagle, SkyView through the user's in-app browser: Planck's 353, 545 and 857 GHz maps (~5', 0.6 pc at 403 pc), 2.4 deg square at 64 x 64 on theta1 Ori C, each pixel fitted in the page as a modified black body (beta 1.6; ~34 K at OMC-1, 19 K typical) for tau_850, A_K = 2640 tau_850 (Lombardi et al.'s calibration for Orion A), A_V = A_K / 0.112: ~115 at OMC-1, the integral-shaped filament running north-south through it (`data/orion_av_planck_v16721.b64`; copied out checksummed). In the shader the column (less A_V 1.5: the foreground and the Veil) is laid in a Gaussian layer 0.6 pc thick 1 pc behind the bowl, faded out 4.5-6 pc from the star, in place of the uniform procedural wall (stored in thousands: OMC-1's ~7e4 H cm^-3 pc overflowed half floats into NaN, a black square). From 8 pc behind: opaque behind the Trapezium, the background coming through the cloud's thinner parts (mean transmission 0.62 against the wall's 0.44; a quarter of the way in from the corner 0.80 against 0.29). From the Sun's side the same (all of it behind the light). The stars' dimming (`nebTauTo`) uses the same cloud.
- **The Eagle's Pillars and Spire on mounds of the back wall (`map.bumps`, `map.bumpN`; the shader's `pmM`, `pmMn`, `sheetZ0`):** the cavity's back wall (the shell's bowl) raised into a broad mound under each, 4.7 pc high and ~4 pc wide under the Pillars (their feet now just above its summit, ~5 pc in front of the rest of the wall), 1.3 pc under the Spire at the eastern rim, filled with the cloud's dust (3,000 cm^-3), so the cloud itself rises to meet them. The painted light stays on the mounds' faces (moving it into the gas in front of them, to show their dark side, washed the Pillars out). At the Pillars' feet a dense dark mass the group's width (heic1501a: the dark cloud they rise from, lit only along its top) and a broad dark foot under the Spire (heic2507a), both rough-surfaced and not de-reddened in the map (`nd`), so from Earth they are dark as in the photographs (a first try, de-reddened, showed blue-edged holes). From Earth the nebula's light otherwise as v167.20.
- **The Eagle's 3D structures as through a volume again (`pSt`):** since v167.20 made the Eagle a sheet, its Pillars and Spire had lost their surface noise and taken the Orion Nebula's soft sheet edges (smooth tubes seen close); now only a plain sheet (the Orion Nebula's) has those.
- A first try, a thin ridge of ellipsoids from the Pillars' base back to the wall, was replaced after the user's comparison with heic1501a.
- **Cost:** near and inside M16 the march ~20% longer headless than v167.20's (inside 4.0 s against 3.35 s a frame at 1/4, from 20 pc east 2.6 against 2.4; SwiftShader: relative only; `scripts/v167_20_time.py`): the Pillars' surface noise back (as v167.19 had it) and the new masses. To check on the user's card (Frame timings near M16). v167_test's views took it past 900 s: its limit in `run_tests.py` is now 1,500 s (`LONG`).
- Tests: the quick set 52/53 (v167_test past its old 900 s, twice), then v167_test alone, 13/13 in 922 s. `v167_21_test.py` (in the quick set; 7 checks: Orion's cloud built from the map, opaque behind the Trapezium and more of the sky through than the old wall, θ1 Ori C hidden from behind, from Earth the same with the cloud as with the wall, the Eagle's mounds and dark masses, from Earth the same with the mounds, no errors). Diagnostics: `v167_neb_shots.py` views used for the before/after image (`pil=9,-6,8@2.6,-2.5,-1#2.5`, `hub=2.4,-1.95,40@2.4,-2.3,0#17`, Orion `behind=0,0,-8@0,0,0#1`).

## v167.22: the Trapezium hidden behind the Orion Nebula's cloud at any time

**Reported by the user (15 Nov, screenshot 78.9 Myr on, at 1 day/s): moments when the Trapezium's stars showed through the cloud.**
- `starNebAV` (v167.20) dims a catalogue star by the nebulae's dust from the ship less that along the line it is seen by from Earth (its M_V has that in it). That second line was taken from the Sun where it is at the time: tens of Myr on the Sun is elsewhere in the Galaxy, and for some of the nebula's orbit its line came through the cloud from behind, cancelling the dimming. Now it is the nebula's W axis (towards the Sun at launch, turning with the nebula's orbit), from well outside its sphere: as at launch whatever the time.
- Tests: `v167_22_test.py` (in the quick set: 78 Myr on, from 8 pc behind, θ1 Ori A, C and D 80-110 magnitudes fainter than from Earth's side); v167_20_test, v167_21_test, smoke_test passed. Takes an optional port.


## v167.23: the local dust's loss found (a leak of the graphics card's memory); the disc from far out; the cruise at standard warp levels; corrections that fail no longer stop a journey; the planner's burns row

**Reported by the user (20-21 Nov): the local dust sometimes lost after a nebula start then the Sun's; the cruise's warp at its own tailored rate and capped; the glow bad and blocky while warping, also from above the disc (a screenshot from 75 kpc); "Re-plan: no route found" sometimes after a journey's first burn (to Algol A, Balanced; also seen to Sgr A*); with five burns the planner's 'remove' past the panel's edge.**
- **The leak (`nebRender`):** a far nebula's impostor is drawn into a spare texture; when the spare was of another size it was dropped with its texture and framebuffer still held. Every change of a far nebula's size on the screen (zooming, warping, moving; since v167.20 also between its moving and still resolutions) leaked an RGBA16F texture: counted headless, the live textures went 20, 26, 30, 35, 41, 45 over 16 zooms on M42 from Earth (v167.20), now steady. Over a session the card's memory fills and the browser drops the WebGL context, taking the live dust with it (v167.18 made everything again after a loss, but a card short of memory can fail that too). The likeliest cause of the user's lost local dust; it could not be made to happen headless otherwise (launch sequences Sun, Orion, Sun, Eagle, Sun, Horsehead, Sun, Earth: the dust's march identical each time; `scripts/v167_23_dust.py`, `v167_23_leak.py`).
- **The disc from far out (`sheetGlow`, `sheetSample`):** the thick sheet's path along a line of sight was cut SHEET_SMAX (60 kpc) from the ship, not from where it enters the disc's layer, so from over ~60 kpc out (the user's 75 kpc) the disc was not drawn at all: only the sky maps' soft blob. Now measured from the layer's entry: the inclined disc with its arms and bar from 75 kpc (`scripts/v167_23_warpglow.py <port> <prefix> [R z zoom]`). Not the nebulae; whether the glow is still blocky while warping in the disc on the user's card is to be checked (headless the WebGL glow and the sheet stay on at 1 and 10 Myr/s).
- **The cruise (`cruiseLevel`, `cruiseUp`, `cruiseNudge`):** a journey's Execute all cruises at the standard warp level nearest its tailored rate (the span over 40 s, in log: the journey ~13-130 s), shown by its usual name ("journey cruise" beside it); the arrows and the , . keys while cruising move the cruise's level up or down (no longer held to the tailored rate); the warp still comes down for each burn. (`warpDt` is a level's own rate again.)
- **Corrections that fail (`jReplan`):** a correction's solve that found no route is tried once more with a looser tolerance and without keeping the orbit's plane; if that fails too, the correction is skipped ("Correction skipped (no solution found); the next burn will make up for it") and Execute all goes on: it had stopped with "Re-plan: no route found to arrive as planned". A re-plan asked for by the pilot also gets the looser try. The failure itself was not seen headless (Solar neighbourhood to Algol A, Balanced, corrections on: all five burns made, 0.49 AU from the planned 0.32 AU orbit; `scripts/v167_23_fly.py`, with the toasts logged).
- **The planner's burns row wraps** (five burns: 'remove' on the next line, inside the panel).
- **Tests:** `scripts/v167_23_test.py` (the disc from 75 kpc, no texture leak over zooms, the cruise level and its nudge, the five-burn panel, no page errors); `v165_4_test` now expects the standard cruise level. Quick suite 55/55 (6,462 s).

## v167.24: the relativistic view on the graphics card (the blocky glow while cruising); the planner's remove button a minus sign

**Reported by the user (21 Nov): the glow blocky in the disc, reproduced from 1 AU round the Sun, a journey to an orbit round Sgr A* (Balanced, the default settings), Execute all and 1 Myr/s while cruising; and the burns row's wrap (v167.23) not liked: 'remove' as a minus sign instead.**
- **The cause:** that journey cruises at ~940 km/s, just over the relativistic view's threshold (b = 0.003, ~900 km/s; `relUpdate`). Since v166.3 the relativistic view was drawn by the CPU glow alone (`glgActive` required `!REL.on`), at 256 columns from the sky maps, without the live dust: coarse and blocky, and switching back and forth as the speed crossed 900 km/s. Not the nebulae. Reproduced headless (`scripts/v167_24_sgra.py <port> <prefix> [secs]`: the glow went from 800 to 256 columns 1.2 Myr into the cruise at 1 Myr/s).
- **Now on the graphics card:** `GLG_FS` takes each pixel's line of sight back to its direction at rest (`relSrc`, uniforms `rel`, `relG`, as `NEB_FS` since v167.18) before reading the maps and the thick sheet, and their light is F^4 brighter and colour-shifted (as `relLight`); the clusters' light (`sstGlow`) was already aberrated on the CPU. The live dust's march (`GLD_FS`) marches the lines at rest (its key includes the motion). The nebulae are drawn aberrated on this path too (`nebRender`'s `rl` = `REL.on`; no smoothing over frames then; the march's `rel` reset when off). The CPU glow stays for Sgr A*'s lens in view and deep in its well (`REL.g > 1.0001`). Across the threshold the view is now unchanged (800 against 1,000 km/s at 6.7 kpc: the same image); at 1,100 and 30,000 km/s the WebGL glow's mean light is within 6% and 1% of the CPU glow's.
- **The remove button:** a minus sign (−, its tooltip "Remove this burn"); v167.23's wrap undone: five burns, '+ burn' and '−' on one row inside the panel.
- **Tests:** `scripts/v167_24_test.py` (the WebGL glow at full resolution at 1,100 and 30,000 km/s, its light against the CPU glow's); `v167_23_test` (the five-burn row on one row, the minus sign); `v167_18_test` (the nebula above 900 km/s now drawn by the WebGL glow). Quick suite 55/56 (7,674 s): `v158_test`'s "M35 in the telescope: its stars move within it while warping" fails ([0, 0]: no telescope cells for M35 after aiming), also with v167.23's build served alone today (it passed in v167.23's run): not this change; to look at.

## v167.25: the crash flying out fast (the nebulae never culled in the relativistic view)

**Reported by the user (25 Nov): engines fired north (vz over 1,000 km/s), 1 Gyr/s, looking back at the Milky Way: the frame rate fell, then the whole computer crashed (its memory already fairly full).**
- **The cause (v167.24's):** in the relativistic view the nebulae's on-screen size check counted their box's 2 px margin (`rp = f tan(am) / cf^2 + 2`, then `if (rp < 0.3)`), so it never culled. With v167.24 drawing the relativistic view on the graphics card, from hundreds of kpc to Mpc away all three nebulae were drawn every frame as whole impostors, each marched again as the ship moved (whole-nebula marches with supersampling), and the frames took 1-2 s headless (`scripts/v167_25_north.py <port> [secs] [vz] [warp]`, env AIM=1 keeps the view on the centre: v167.24 1.0-2.0 s a frame with three nebulae drawn; now 0.2-0.3 s, none drawn, as v167.23). A graphics card held that long can freeze a Mac. No leak of the card's objects (textures, framebuffers, buffers steady over 80 s at 1 Gyr/s).
- **The fix (`nebRender`):** culled by the size itself (`rp0 < 0.3`), the margin added after. At 300 and 2,000 kpc above the disc at 1,100 km/s the frames now the same with the nebulae on and off (45 against 42 ms headless; v167.24: 678 and 1,212 ms).
- **Tests:** `scripts/v167_25_test.py` (fails on v167.24's build). `scripts/v167_25_far.py`, `v167_25_nebfar.py`: the glow's passes timed far out. Since 25 Nov `v167_18_test`'s "from Earth the split Eagle the same as before" fails (14%) on v167.24's build too: Earth's start follows today's date (the Sun ~30 degrees from the Eagle in late November); not this change. Run: v167_24_test, v167_25_test, v167_20_test pass.

## v167.26: the start menu's stray panels (the test page); a guard against long graphics-card frames; two flaky tests fixed

**From the user (25 Nov): on loading, every panel showed over the start menu; do the guard and the tests' fixes before v168.**
- **The panels over the start menu (the test page only):** `make_test_page.py` stripped the document's head and set `menu-open` from a script put before `<body>`, for the old artifact tool, which wrapped a page in its own skeleton. The artifact server used since v167.23 publishes the file as it is: `document.body` was null there (a page error), `menu-open` was never set, and the flight's panels (top bar, HUD, warp bar, pad) showed over the menu. Now the whole document is published (doctype, head, `<body class="menu-open">`), only the service worker's registration removed. The website build (`www/index.html`) was never affected.
- **The guard (`GPUG`, `gpuGuardNote` from `perfNote`, `gpuPaused`):** on a real graphics card (`!GLG.soft`), three frames in a row over 600 ms while the WebGL glow (or the nebulae for the CPU glow) draws pause the nebulae's march, their baking and the live dust's march for 30 s, with a toast; a third time, until the next launch (or the start menu). Not counted with the menu open, the page hidden, or for 3 s after a launch or the page coming back. Off with a software renderer (headless): tests force `GPUG.on = true`.
- **Tests:** `v158_test`'s "M35 in the telescope ... while warping" now waits for M35's telescope cells before its first reading (made as time allows: sometimes not there after 3 s, [0, 0]); `v167_18_test`'s "the split Eagle the same as before" reads both images the same way (impostors made afresh and still for 2 s: the first had been read still, the second at once, a coarser impostor: 14%, now 4.8%). Neither was the date. New `scripts/v167_26_test.py` (the guard; the test page's start menu). Quick suite 58/58 (4,667 s).

## v167.27: the help rewritten as one window with tabs (approved by the user, 26 Nov)

**Agreed with the user (26 Nov), for the debut (Gaia DR4):** aimed at astronomers who are not dynamicists; one help window with tabs; screenshots; a keyboard drawing for each group of controls; the barred and elliptical galaxies in a short tab of their own. **Rule from now on: every new feature updates the help.**
- **The window** (`#instructionScreen`, `aboutScreen` now the same element): a side nav. How to play: Getting started (a first-ten-minutes walkthrough), Where to go (the launch menu's categories, things to try), Flying the ship (throttle, turning, SAS, time, views and windows, the mouse: each with its keyboard), Journeys and burns, The instruments (an annotated screenshot of the pilot's view; the map; Find), Reading your orbit (frames, Lagrange points, E-L_z and the Jacobi energy, the surface of section, frequencies and actions in plain terms), Settings and speed, All the keys. The physics: The Milky Way model (with the arms: light and dust only, not gravity; the old text said "no spiral arms"), Stars glow and dust (incl. the telescope, the real dust maps, the arms' light), Clusters dwarfs streams, Nebulae, Sgr A* and relativity (incl. the relativistic view from ~900 km/s), The data and Gaia, Other galaxies.
- **Code:** `HELP`, `helpTab(tab)`, `openHelp(tab, fromMenu)` (I: 'start', J: 'mw'; the menu's buttons too), `helpPrepare()` (images and keyboards made on first opening), `helpKeyboard(el)` (an SVG keyboard from `.kb data-k="key:colour ..."`, colours 1-7 as `.c1`-`.c7`; key ids are the letters, digits, `comma period slash shift ctrl alt meta space enter bksp up down left right`...). Links between tabs: `<a data-go="tab">`. With the help open only Esc, I or J close it (any key did; now the page scrolls with the keys). The body text in a sans-serif font, headings in Courier.
- **Screenshots:** six WebP data URIs (~188 kB) in `<script id="helpimg">` (keys menu, hud, map, journey, fact, analysis), made headless at 1280 x 800 with the CPU glow; the HUD's numbered pins are placed in % over the image (move them if the HUD changes). To remake: launch a start, `page.screenshot`, crop and save as WebP (quality ~60) with PIL, then replace the JSON.
- **Tests:** `menu_test.py` passes (`#menuHelp`, `#startBtn` kept). The quick set not run (only the help changed).

## v167.28: constellation figures (for the guided tour)

**Agreed with the user (26 Nov):** the guided tour's route (provisional): in Earth's orbit round the Sun; a small burn to leave it; turn to Orion-Taurus and warp to watch the constellations deform (**with constellation lines**); to the Eagle Nebula and between the Pillars, on the way to a very close pass of Sgr A*; through omega Centauri on the way to a distant dwarf with a view down onto the disc (**Bootes I, provisionally**: 66 kpc, ~77 deg above the plane seen from the centre, from the north). Plan: the route worked out here once (a fixed launch date, burns, captions), flown by Execute with corrections planned in the game before the Pillars and Sgr A*; the Sgr A* pass shaped to send the ship towards omega Cen; a burn at omega Cen up to Bootes I; leaving the tour at any point.
- **The figures** (`CONST_LINES`, `CONST`, `constInit`, `constDraw`; setting "Constellation figures (near the Sun)", `gfs-const`, off by default; `CONST.force` for the tour): d3-celestial's `constellations.lines.json` (Olaf Frohn, BSD-3; after the IAU / Sky & Telescope figures), each vertex matched to the brightest HYG star within 0.25 deg and that star to its REAL_STARS index by position and M_V (`scripts/const/build_const.py <hyg_v38.csv.gz> <constellations.lines.json> www/index.html`; 893 vertices, 10 unmatched: HYG has no parallax for them, e.g. mu Cep; the line breaks there). Data from GitHub raw (astronexus/HYG-Database `hyg/v3/hyg_v38.csv.gz`; ofrohn/d3-celestial `data/constellations.lines.json`). (Stellarium's figures were not used: CC BY-SA.)
- Drawn between the stars where they are now: the pool's real stars by `sky2.rk` (the REAL_STARS index of each slot, -1 for model stars; kept by `skyRemove`), or the star bodies (`starNearCat` vertices: their satellite index, `starPosRot`). Gnomonic, so straight lines; clipped just in front of the pilot; aberrated in the relativistic view; not through Sgr A*'s lens; a 5 px gap at each star. Faded out between 40 and 150 pc from the Sun's place, and each segment by its stretch on the sky against its length from the Sun today (full to 1.6x, gone at 3x: near stars at high warp made long lines across the sky).
- Checked headless: from Earth's orbit towards the anti-centre (Sgr A* frame), 716 segments, 330 drawn; at 100 kyr/s over 0.4 Myr the Hyades recede from 47 to 64 pc and Taurus's V opens. (At 1 Myr/s the faint groups go "fast" and drop out, but the constellations' stars stay.)
- Help: Settings and speed, Stars glow and dust, The data and Gaia.
- Tests: menu_test passes; `stars_test.py` (not in the quick set) fails "orbit kept" for some stars at t = 5e10 yr; v167.26 fails it too (Proxima Centauri: the same check, another star): stale, not this change. smoke_test 17/17 (one flaky "Sun start: glow loaded" on the first run).

## v167.29: the guided tour (draft for the user's review)

**The route agreed with the user (26 Nov):** Earth's orbit, leaving the Sun, Orion and Taurus deforming (the constellation figures, v167.28), the Eagle Nebula and between the Pillars, a close pass of Sgr A*, through omega Centauri, to Bootes I (provisional) looking down on the disc. "Guided tour" in the launch menu's top row (`#menuTour`, `tourStart()`); a caption card at the bottom (`#tourCard`: the leg "n of 5", title, text, a progress line, Leave tour / Finish); Esc or the button hands the ship over (`tourEnd(true)`: throttle off, Execute stopped); the flight keys are the tour's meanwhile (I, J and V still work); launching any other flight ends it. ~8 minutes on a PC (headless ~25).
- **Engine** (`TOUR`, `tourSteps()`, `tourGo`, `tourTick` from `frame()` after `updateView`): each step `{ leg, title, text (string or function, refreshed), min (s), enter(), tick(dt, age) -> done }`. Everything is flown with the game's own controls: SAS (new mode `'dir'`: `SAS_DIR`, a direction fixed in space, set by the tour), throttle, warp, frames, the journey planner (`tourPlan(k, goal, off, within, route, bud)` + `tourPlanTick()`: plan, pick the route by name, Accept, a 2.5 s look at the plan, Execute all) and single burns (`tourBurn(dv, t)`: a node of basis `'vec'` (km/s components; the helper takes velocity units), Executed once the projected orbit has it; `tourBurnTick()`). `tourWarpFor(T, secs)`: the warp that covers game time T in ~secs (held once set: re-choosing each frame crept down like Zeno); `tourWarpRv(k, secs)`: r / v in ~secs each frame (into and out of passes). `tourRel(k)`: position and inertial velocity relative to body k. `galDir(l, b)`: a Galactic direction in the simulation's axes at the ship (as `skyFillReal` lays out the real sky). Tests start part-way: `tourStart(step, lp)` (leg 2 at 6, leg 3 at 12; from 'sun').
- **Leg 1:** SAS on the Sun 9 s; prograde; full thrust at 1 min/s until the Sun-relative energy gives 8 km/s at infinity (`tourEnergyKms`, ~13 km/s, ~20 s); the Sgr A* frame, figures forced on (`CONST.force`), nose at l = 192, b = -16 (Taurus-Orion); 1 kyr/s, 10 kyr/s, then 100 kyr/s for ~1.1 Myr (the Hyades 47 -> ~100 pc).
- **Leg 2:** a Balanced flyby of the Eagle's body (0.5 pc, within 2 Myr; ~2,600 km/s from the Sun). Its corrections came out "No correction needed" at once and were dropped, leaving nothing to cruise: the tour sets the warp (~20 s to 70 pc). At 70 pc the tour takes over: the plan cleared, the frame the Eagle's body, one burn at the straight-line closest approach to S (4 pc in front of the gap, along W, towards the Sun) leaving 40 km/s towards the gap (`TOUR_GAP` = [0.18, 0.92, -0.1] in the pillars' group frame: between P1's and P2's heads; `tourEaglePt` via `nb.G` and `nebFrame`); nose on the gap; a last correction at 2 pc; 10 kyr/s, 1 kyr/s inside 0.7 pc; passed 0.018 pc from the aim point headless. Views checked with `v167_neb_shots.py` (g: frame) from 4, 1 and 0.3 pc: the classic view, then the gap between P1 and P2's heads.
- **Leg 3:** a Balanced flyby of Sgr A* (2 AU, within 10 Myr); its corrections "skipped (no solution found)", so the tour's own (`tourAimDv`: aim at the centre, sideways motion cancelled, at 60 and 1 pc: a path aimed at the centre of a spherical field stays radial; `tourPeriDv`: at 0.03 pc the sideways speed for a Kepler hyperbola's pericentre of 2 AU round 4.3e6 Msun). Headless: closest approach ~23 r_s (aimed 24), ~0.3 c. Steps by distance: 60 pc, 2000 r_s (lensing), 60 r_s (closest approach), out to 1 pc. `RS_U`.
- **Leg 4:** a Balanced flyby of omega Cen (1 pc, within 30 Myr) planned 1 pc out from Sgr A* (planned at ~200 r_s it took ~80 s headless); ~1,500 km/s through the cluster.
- **Leg 5:** a Balanced orbit round Bootes I (0.5 kpc, within 300 Myr), Execute all's own cruise; the last stop: the Sgr A* frame, the nose at the Galactic centre, zoom 2.2, the markers hidden (`tourMarkers`, restored at the end); it stays until the pilot presses Finish. Fuel used ~7,200 km/s of 36,000.
- Help: Getting started (the tour), Where to go, All the keys (Esc leaves the tour).

## v167.30: the local dust lost after a nebula start (found)

**Reported by the user again (26 Nov, Safari): after a nebula start the local dust was gone, back only on reloading the page** (v167.18's and v167.23's fixes had not been it).
- **The cause:** the glow's context unpacks texture rows at alignment 1 (`glgInit`), but the nebulae's uploads (their painted maps and Orion's Planck cloud: `nebMapBuild`'s textures in `nebRender`, `nebCloudTex`) set it to 1 and then back to **4**. Once a nebula had been drawn, anything uploaded later in the same context with rows not a multiple of 4 bytes was rejected: the live dust's cube (R16F, odd sizes) when the live dust is made again (`texImage3D: ArrayBufferView not big enough`), leaving the march with no dust (its transmissions all 1) for the rest of the session. Headless, a context loss makes a new context (back at 1), which is why v167.18's test passed; reproduced by making the live dust again in the same context after the nebulae were drawn (`gldReset`).
- **Fixed:** the alignment left at 1 after those uploads, and set to 1 in `glgDustInit` before its own.
- **Also:** the live dust's problems kept and shown in Frame timings (Shift+T: `gldStatus()`: drawing / FAILED / paused, the cube, the near-dust maps, WebGL losses and new contexts, resets, the last problem with its time); a failed live dust made again on the next launch, and from nothing when its setting is turned back on (`gldReset`; before, `GLD.ok === false` was never retried).
- Tests: `scripts/v167_30_test.py` (5 checks; the nebula case gave 1, no dust, before the fix).

## v167.31: the launch menu tidied; the guided tour as a large button

**Asked by the user (26 Nov):** the categories' trailing words gone ("Stars (2,025)", not "...: orbit one"; also "fly to one", "fly with one", "Sgr A* and black holes in binaries"); **the guided tour a large button above the starting points** (`#menuTourBig`: title and a line on the route; shown only on the Milky Way's main list, hidden inside a category's list; the small top-row button removed). Help: Getting started's and Where to go's wording, and the launch menu's screenshot remade (the `menu` image in `helpimg`).

## v167.32: the launch menu shorter still

**Asked by the user (26 Nov):** "Lagrange points" without its "(L1, L2, L4, L5)"; the guided tour's button just "An eight-minute flight through some of the Galaxy's highlights". The help's launch-menu screenshot remade.

## v167.33: the hangar: real and proposed ships

**Agreed with the user (26 Nov): ships before the debut** as a hangar of presets (a builder after the debut), real proposals only (no science fiction), the default a 1 g antimatter ship. "Change" on the launch menu's ship row (`#menuShip`, under the tour's button; hidden inside a category's list) opens the hangar (`#hangarScreen`, `hangarBuild`): a card per ship with an original SVG drawing (`SHIP_PICS`, 120 x 44), its acceleration (at ignition to burnout), speed change, crew, a paragraph and sources. The choice (`SHIP_SEL`, remembered as `gfs-ship`) takes effect at the next launch (`SHIP`, the flight's; set in the launch's reset with `fuelMax`).
- **The model** (`SHIPS`, `shipAccG`, `shipStage`, `shipFuel`): stages `{ ve, dv, a0, cap }`: dv = ve ln(mass ratio) (the relativistic rocket's rapidity x c, so fuel stays the proper speed change spent, as before), constant thrust so the acceleration is a0 e^(spent / ve) up to the cap (crew); stages in turn; a sail's beam (`beam: { au, days }`: thrust only within 0.13 AU of the launch point (`shipLaunchAt`) and a day). Each tick `THRUST_MAX` (now `let`) is set to the ship's acceleration (`TICK_NOACC` when there is none: out of fuel or beam); the lever's readout follows it. **The warp while firing** (`burnWarpCap`, replacing `WARP_BURN`): the highest level at which a real second adds at most 6,000 km/s (1 g: 1 day/s as before; Daedalus 10 days/s; the sail 1 min/s; the ion drive 1 kyr/s, here capped by the orbit). The planner refuses ships with `planner: false` (the ion drive, the sail) with a toast; the burn summary says the ship's acceleration, not "1 g".
- **The ships** (numbers from the sources): Antimatter rocket (default; beamed core, ve 0.33 c (Frisbee 2003), mass ratio 4: 137,000 km/s, to 0.43 c; 1 g throttled; illustrative), Project Orion (Dyson 1968's ablation ship: 1 g, 10,000 km/s), Project Daedalus (BIS 1978: stage 1 ve 10,600 km/s, 54,000 -> 7,120 t, 7.54 MN; stage 2 ve 9,210 km/s, 5,430 -> 1,430 t, 663 kN: 33,800 km/s, 0.014 -> 0.11 g), Project Longshot (Beals et al. 1988: ve 47,600 km/s, 60,000 km/s (boost and brake), ~0.1 g), Chemical rocket (Starship-class refuelled: 380 s, 1,685 -> 185 t: 8.2 km/s, 0.83 g -> 3 g throttled), Ion drive (Dawn: 91 mN on 1,218 kg, 11.5 km/s, ve 26.8 km/s), Laser sail (Starshot: 10,000 g, 60,000 km/s within the beam), Sandbox (1 g, unlimited: replaces the menu's fuel slider, removed). **Tests (navigator.webdriver) default to a hidden 'legacy' ship** (1 g, 36,000 km/s: the old default, which the scripts' routes and fuels assume), unless gfs-ship is set. The guided tour always flies the antimatter rocket (`shipSet('am')`, the menu's choice put back at its end).
- Help: a Ships tab (How to play); Getting started, Flying the ship (the readout, the warp while firing), Settings (no fuel slider), the Milky Way model, the data table.
- Tests: the quick set 59/59 (v150_test passed on its rerun; v167_30_test added to it); the whole tour headless with the antimatter rocket (Sgr A* passed at ~23 r_s; 13,300 km/s of fuel used).

## v167.34: the laser sail without a fuel gauge

**The user (26 Nov): a laser sail has no fuel.** Its stage's speed change is now unlimited (`dv: Infinity`): the beam alone limits it (0.13 AU or a day from the launch point: ~61,700 km/s, 0.21 c, headless at full thrust from Earth's orbit). The gauge beside the throttle shows the beam's reach left instead ("BEAM": the larger of the distance's and the time's fractions used), and a toast says when the sail leaves the beam; the hangar's card says "~0.2 c (while in the beam; no fuel)" (`dvNote`). Help: the Ships tab.

## v167.35: the sail's beam by range only, and pushed along its face; the throttle's percent and actual acceleration; the ships on the maps

**Asked by the user (26-27 Nov):**
- **The laser sail's beam: range only** (the day's limit, my own addition, removed: `beam: { au: 0.13 }`). **The thrust depends on direction** for the sail (the user's question): a flat reflecting sail is pushed along its own normal (the nose) by 2P/c cos^2 of its angle to the beam (from the launch point), so full straight down the beam, a quarter at 60 deg, none edge-on or facing back (`shipAccG`; checked headless: 2,593 g at ~60 deg, 0 at 120 deg). For the rockets the engine points along the nose, so its acceleration is the same in any direction. Help and the hangar's card say so.
- **The throttle's readout shows the acceleration actually given** (0 g with no fuel or out of the beam: `TICK_NOACC`; "0 g", not "0.0e+0 g"), and **the lever's scale is in percent** (0%-100%).
- **The ships on the maps** (the main map, the small map and the side view): each ship's own drawing (`SHIP_BODY`: the hangar's pictures without their plumes, the sail edge-on; made into images once, `shipImg`), 2.6 z long, foreshortened and turned as the triangle was, with its own exhaust while the engine gives thrust (`SHIP_FX`, `drawShipExhaust`: a violet jet (antimatter), Orion's flashes behind the pusher plate, blue fusion jets, an orange flame (chemical), a faint blue ion plume, the lasers' light from behind the sail) and the turning thrusters as before. (The E-L_z panel's triangle is a direction, not the ship: unchanged.)
- Tests: `engine_test.py` (not in the quick set) used the removed fuel slider: now the Sandbox ship. smoke, v159, v167_30, menu pass; node_test's known timing flake ("point, fire, cut off") failed 2 of 4 runs, passed the others.

## v167.36: the triangles back on the maps; the sail's push by its direction, fixed

**The user (27 Nov):** the ships' drawings were not distinct enough on the maps: **the triangle again** (`SHIP_MAP_PICS = false`; the drawings and exhausts kept in the code, `SHIP_BODY`, `SHIP_FX`, `drawShipExhaust`, for the hangar or later). **The sail's readout said 10,000 g whichever way it faced, until it left the beam:** within 1.5 x 10^-5 AU (1,500 km) of the launch point any direction got the full push, and the array stayed where the flight began while the ship moved on with Earth's orbit (30 km/s), so the "beam" pointed along the orbit. Now the array is where the sail first fires (`shipLaunchAt`, set on the first thrust), moving on with the ship's motion then (`beamFrom`: Earth's, for a start in its orbit); within 10 km the beam's axis is the nose at that moment (the array beneath it); beyond, from the array to the sail. Checked headless with the yaw keys: the readout follows cos^2 (9,900 g along the beam, 0 g edge-on or facing back). The gauge shows a full beam before the first firing.

## v167.37: the laser sail launches from Earth only, its lasers following Earth

**Agreed with the user (27 Nov; option 2 of three):** Breakthrough Starshot's array is on Earth, so the sail launches only from "Orbiting the Sun" (Earth's orbit): choosing it in the hangar selects that start (with a message); with another start the launch button says "The laser sail launches from Earth: choose Orbiting the Sun" and is disabled (`launch()` refuses too). The beam comes from **Earth where it is at the flight's time** (`earthPosAt(t)`: the Sun's body then plus Earth's place on that date, launchMs + t, by `embKepler` in `earthState`'s axes; `EARTH_ST` the Sun's start state, made once a flight), not v167.36's straight line from where the sail first fired (after a year that line is ~6 AU from Earth). A ship coasting in Earth's orbit stays within 113 km of it after 2 days, 43,000 km after 2.6 years (the game Sun's year against the real one: negligible against the beam's 0.13 AU). Within 300 km the beam's axis is the nose at the first firing (absolute places are good to ~30 km, 8 kpc from the centre in doubles; v167.36's 10 km threshold read noise). Hangar card and help say so.

## v167.38: the other starts greyed out for the laser sail

**The user (27 Nov):** with the laser sail chosen, every start but "Orbiting the Sun" is greyed out and disabled in the launch menu (`sailGreyStarts`, after each list is made and on changing ship; class `lp-off`), and `selectLP` / `menuPick` refuse other starts (the map's objects, the number keys), with a message. The guided tour still runs (it flies the antimatter rocket).

## v167.39: planets (step 1: the Solar System, and the planets of the game's stars)

**Agreed with the user (27 Nov), before the debut:** step 1 of the planets. **The Solar System's eight** (`PL_SS_DATA`) on JPL's approximate elements (Standish & Williams, table 1: a, e, I, L, long. of perihelion, node with their drifts per century; ecliptic J2000; the drifts held at their 1800/2050 values outside that span, the mean longitude running on) for the date flown (`launchMs` + flight time), round the Sun's body, turned into the simulation's axes as Earth's start (`plAxes`: ecliptic -> equatorial -> Galactic -> the sim's). Checked against astropy's ephemeris (27 Nov 2026 11:00 UTC, geocentric): within 0.01 deg (Mercury to Mars, Uranus, Neptune), 0.04 deg (Jupiter), 0.07 deg (Saturn: the table's accuracy); distances within 0.05%. Earth the planet is exactly where `earthPosAt` puts it (the EMB). **The exoplanets** (`EXO_DATA`, 396 planets round 255 stars; `scripts/planets/build_planets.py`): the NASA Exoplanet Archive's composite parameters (pscomppars), queried 27 Nov 2026 through the user's in-app browser (the archive is not reachable from the workspace; saved in `scripts/planets/data/nasa_pscomppars_2026-11-27.json`: the planets within 20.5 pc, and those of hosts farther out near a game star), each matched to a STAR_DATA row by name, else by position (0.3 deg and 25%; or 0.05 deg and a factor 2.5: the archive's distances for GJ 273 and GJ 411 are off); a binary's planet goes to the component (A, or B by its host's letter). Descriptions (240) from the Open Exoplanet Catalogue (MIT licence; OEC alone is stale, ~2023: no Barnard b-e). Not in the game (no host star yet): TRAPPIST-1, Teegarden's Star, L 98-59, LHS 1678 and a few dozen more within 20 pc: step 2.
- **Orbits** (`plList`, each planet's description `p.d` as the physics' `plOffset` takes it): Kepler round the host body (no pull of their own yet). Unknowns estimated and marked "est." in the factfile: the node on the sky (always; random, shared by the star's planets so they stay coplanar), the inclination for a planet not seen to transit (isotropic, shared), w (90 deg for a transit, else random), the phase (no epoch: random; `pl_tranmid` as the time of transit/conjunction: true anomaly pi/2 - w with Z towards the Sun; `pl_orbtper`: periastron), a from P and the star's mass (or P from a), e = 0, the radius (the archive's from its mass). Seeded by the star's/planet's name (`plHash`), the same every time. Checked: GJ 1214 b five periods after its time of transit lies between its star and the Sun (cos 0.9998).
- **Bodies:** index `plBody(i)` = n + LPB.length + PL_OFF (2^22) + i (`isPlBody`; `isStBody` now stops below PL_OFF). Description `{ type: 'pl', host, ms0, msU, au, dU, el+R | a, e, nd, M0, ms0e, P, Q }` (`plDesc`, `vbDesc`); `bodyAt` (physics script, both threads) adds `plOffset` (AU, AU/day) to the host's `satAt`; `bodyTo` brings the host's track up to date. Target and frame like a stream particle; the factfile's Target/Frame/Centre map/Plan a journey.
- **Pilot's view** (`plFrame` each frame: the Sun's planets, and those of stars within 20,000 AU of the ship, re-checked every 15 frames; `planetsDraw('point' | 'glare')`, `plMarkers`): brightness by reflected light (the Sun's planets: H + 5 log(r Delta) - 2.5 log Phi; others: the host's M_V, albedo 0.3, (R/r)^2; Phi a Lambert sphere's), with the stars (`starPush`; glare over -1 mag). Resolved (over 1.5 px): a disc, its night side dark (hides the stars behind), the day side from the star's limb to the terminator ellipse (`plDisc`). **Saturn's rings** (`plRing`: 74,500-136,780 km, pole RA 40.589, Dec 83.537), projected point by point, the far half before the disc, the near half after. Not drawn within 1.02 radii (the Earth start is at Earth's centre: Earth appears once you leave). Named when the target or frame, or once 14 px from its star and bright enough (the Sun's within 60 AU); tappable.
- **Fix:** the pilot view's `place()` rejected anything with fwd < 1e-9 length units (0.006 AU from a planet is 9e-10): now relative (1e-6 of the distance).
- **Map** (`plMapDraw`, after the satellites): orbits (4 px across or more, up to 360 points from `plOffsetM` with the mean anomaly set), dots, names once their orbits are 30 px across; tappable (`mapHits`).
- **Find:** a Planets category (all 404); factfiles (`plFact`): the Sun's planets (mass, radius, day, albedo, H, orbit, now from the Sun; Earth: the barycentre, no Moon yet), exoplanets (mass or minimum mass, radius, discovery, disputed/circumbinary flags, orbit with estimates marked, the OEC's description, the source); brightness from the ship with the phase angle. A star's factfile lists its planets.
- **Help:** a Planets page (The physics), with a picture of Saturn (`helpimg` key `saturn`, 5 kB); Where to go: a thing to try (Saturn from Earth's orbit), the Stars entry mentions planets.
- **Find's categories a little smaller** (11 px, tighter padding) so the extra Planets button keeps them on one line in the wider window (v148/v149's checks).
- **The map's orbits** take the star's place once per orbit (`plOffsetM` turned by the bar's angle), not a `starPosRot` per point.
- **Checked by hand:** the journey planner to Saturn from Earth's orbit (Rendezvous: Fastest 7.1 days at 6,412 km/s, Balanced 24.8 days, Cheapest 1.1 kyr; Orbit greyed out, a planet having no mass yet).
- **Tests:** `v167_39_planets_test.py` (12 checks, first in the quick set). Quick set 59/60 (v148, v149 and menu_layout passed on rerun after the fixes; v150 and node_test flaky). `menu_layout_test` updated for v167.35's percent labels. **patch_test fails** ("round the Sun, 100 orbits": dR 1.07e-3 AU against its bound 1e-5 + 0.02 x the phase's drift, 9.6e-4): **pre-existing and date-dependent** (Earth's start is today's; v167.38's build fails it identically today): its bound to be revisited.

## v167.40: orbiting the planets (gravity, the Moon, low Earth orbit, Gaia's place)

**Asked by the user (27 Nov): "making planets orbitable is needed now".** Agreed: every planet pulls (the Sun's eight, the Moon, all 396 exoplanets); the two Earth starts become **low Earth orbit** and **where the Gaia satellite is now**; hitting a planet loses the ship; the Moon added (real orbit, gravity, orbitable, in Find).
- **Gravity** (physics script, both threads; `PL_PHYS` made at launch by `plPhysBuild`, sent to the workers in `physicsParams`): GM from JPL for the Sun's planets and the Moon; exoplanets their catalogue mass (or M sin i; 0.1 Earth if none). Sphere of influence a (m/M)^0.4 (the Moon's in the Earth's: 66,000 km; the Earth's 925,000 km). Outside the spheres (`plPullAcc`, in `satShipAcc`): the planets near the ship (the Sun's within 100 AU of it, others within max(2,000 AU, 50 a)) pull as points, the Earth and Moon as one beyond 0.02 AU. `plStepLimit` keeps steps short approaching a sphere.
- **The planet's frame** (`plFrameCheck`, `plIntegrate`): inside a sphere the ship is carried as its state relative to the planet (`s.lpK`, `s.lp`; an absolute place at 8 kpc is only good to ~50 km), leapfrog with the planet's pull, its star's tide and (Earth/Moon) the other's tide; out at 1.1 spheres; Earth to Moon and back. The absolute state is re-made each step (`plSync`); burns and other kicks carried through `s.lpV` (`plTakeKick`). **On rails** (`plKepler`) when coasting with e < 0.98, pericentre above 1.02 R, apocentre inside 0.9 of the sphere and tides under 1e-3 of the pull: LEO is stable at 10 days/s. The projected orbit's planet steps are a 48th of a period (`plPathFine`). `periodRel`, `orbitPeriodNow`, `pathSize` know the planet frames; `soiCheck` keeps the planet as the frame while the ship is in it.
- **Impact:** inside a planet's radius the flight is lost (`s.lost = -(1 + i)`); readout "crashed into <planet>", toast to restart. Caught between the trajectory's steps too (the ship shown, integrated on from the last step, becomes the trajectory when it hits: in LEO a step is ~35 s).
- **The Moon** (`plList` index 8, `moon: true`): Astronomy Engine 2.1.19's CalcMoon (MIT), ~20 km; ecliptic J2000 (of-date less precession); cached per ms. The Earth and the Moon are the barycentre's ellipse less/plus their shares of the Moon's geocentric place (`plMoonPart`, also in `bodyAt`, `plPosRot`). Find (moon · the Earth), factfile (orbit round the Earth, from the Earth now), its month-long path round the Earth on the map (`MOON_ORB`, 120 points kept for an hour of game time). Not listed among the Sun's planets (`plOfStar`).
- **Drawing:** a resolved planet whose centre is off the view or close (over 0.15 rad) is **ray-cast** (`plRayDisc`: a grid of up to 60,000 cells, Lambert-lit, the night side near black, a thin blue rim of atmosphere for the Earth and Venus), so the Earth fills the view below LEO with a real horizon; medium discs too.
- **Starts:** `earth` = **low Earth orbit** (`plStartState`: 400 km, 51.6 deg to the equator as the ISS, over the day side, prograde, SAS prograde, the Earth's frame); `gaia` = **where Gaia is** (`gaiaState`: JPL Horizons' vectors every 60 days 2025-04-01 to 2041, `GAIA_EPH`, Kepler from the nearest; against two Horizons reference vectors 15 and 437 km; the Sun's frame, the nose at the Earth); `pl:<i>` round any planet (Moon 100 km, others 0.1 R, at least 200 km); `sunorb` = the old Earth's orbit round the Sun (not in the menu; **the tests use it**: every `selectLP('earth')` in scripts became `'sunorb'`; the Earth and Moon pull nothing in such a flight (`PL_PHYS.L[i].off`), the ship being at their barycentre, inside the Earth).
- **Launch menu:** a **Planets** category (the Solar System with the Moon after the Earth, whose row is the LEO start; then exoplanets nearest first or A-Z, searchable by planet or star, first 300); hints (`plHint`, `gaiaHint`: speed, period, sphere, escape dv), cards (`startFactEntry` the planet's factfile, `startOrbitRows` height/speed/period; Gaia: from the Sun and the Earth); the launch button "Launch into orbit round X". The intro mentions the new starts.
- **The guided tour** starts at Gaia's place (its first caption says where it is; the escape "about 12 km/s"). **The laser sail** launches from LEO (texts updated; its beam from the Earth itself now: `earthPosAt` is the Earth's centre, the Moon's pull included). The chemical rocket's text: from LEO it reaches any planet but not interstellar space.
- **Rails round a star with planets:** `patchStep` works out how far it may go before a planet's sphere could be reached (`plStepLimit`: half the distance to the sphere at the relative speed; only planets whose orbits' radial range (q, Q, plus the sphere) overlaps the ship's [rp, ra] round the same star; at least `RAIL_FLOOR`, a 300th of the tick) and keeps it as `s.railCap`; `railH` takes it (a trial step on a copy when there is none yet), and the rails loop steps the trajectory exactly `railH` at a time (`patchStep(T, null, H)`), so it never runs past the clock. A planet's tide over 1/1000 of the star's pull ends the rails as before (Gaia's orbit nears the Earth's within ~12 years: then the full integration and its warp limit). Fixed on the way: a step of a given length (the ship shown between the trajectory's steps) was shortened (the ship drifted off at 1 kyr/s); and when the rails ended with a lag over the tick, the clock ran backwards (now the excess is flown in full).
- **Apsides round a planet** (`nextApsides`): the path's points are absolute positions rounded to ~50 km, so an apsis counts only once the distance turns back by over max(80 km, 0.2%) (before, every wobble was one).
- **Journey planner:** from an orbit round a planet, planned from the planet's centre moving with it, that planet's gravity (and its companion's) left out (`s0.plSkip` -> the workers' `PL_SKIP`, skipped by `plNear`): the coast in LEO would take steps of seconds for days to Myr (the first try hung). Checked: LEO to Vega (orbit: Fastest 5,909 km/s, Balanced 256, Cheapest 67 km/s, routes in 150 s headless); a flyby of Vega executed from LEO leaves the Earth on the first burn. No orbit insertion round planets yet (a toast says so: fly by, then the manoeuvre planner).
- **Help:** Where to go (Low Earth orbit, Where Gaia is, Planets; things to try), Planets page (the Moon, gravity and spheres of influence, starting round a planet, crashing, the planner's limit), the tour's start, the ships' texts.
- **Tests:** `v167_40_orbit_planets_test.py` (20 checks: LEO, warp on rails, escape, crash, the Moon's frame and apsides, Moon and Saturn starts, Gaia vs Horizons, the menu, Find, help; first in the quick set). Updated: every Earth's-orbit start in scripts is `'sunorb'` (v148's SAS centre, v164's planner from 1 AU, patch_test, stars_test and sun_body_test's key 7); `v167_39_planets_test` counts the Sun's planets without the Moon and finds Saturn's disc among a few pixels (the frame's centre marker crosses it; the ray-cast disc a little darker); `kepler_test` turns the planets off (Aldebaran b turned its orbit 8 deg in 10 orbits: real, but not what it tests); `v156_test`: the Earth start's symbol is now ⊕. Quick set 61/61 (five passed on rerun after these fixes; patch_test passes again); after the rails fixes, the 27 tests touching rails, frames and planets passed again.

## v167.41: planets hide what is behind them; a smooth, level horizon; planets in the star systems' menus, a Solar System category

**Reported by the user (27 Nov), after v167.40:**
- **Everything showed through the planets:** the pilot view's markers (clusters, stars, other planets...) now go behind a planet's disc as behind a star's (`occBuild` takes every planet in `PLF.list` as an occluding cone; `place()`'s `occHidden`), and the planets are drawn after the clusters' bright stars (`sstGlareDraw`), which showed over them. Stars and the glow were already under the disc.
- **The limb pixelated, jumping about in time warp.** Three causes: (1) the ray-cast cells (~4 px) were either in or out: now each cell's share of the disc comes from its angle to the limb (`plRayDisc`: coverage over a cell's angular size, the surface shaded at the limb point for cells just outside it, the atmosphere's rim composited behind), the cells drawn smoothed and finer (90,000 cells, was 60,000): the edge sits to a fraction of a cell and moves smoothly. (2) The SAS couldn't keep prograde in a low orbit at high warp: its turning rate for the velocity left out the planet's pull, so it never locked on and lagged by tens of degrees (the planet swung about the view); now with the planet's pull (`sasTarget`), it locks (`sasSnap`) as round a star. (3) The roll: holding prograde or retrograde round a planet, the roof is kept away from the planet (`sasSnap` while locked; a roll term in `sasTorque` otherwise; the planet starts too, `launchAttitude`), so the horizon stays level below the nose (before, the roof stayed fixed among the stars and the planet wheeled round the screen once an orbit). Found on the way: `sasSnap`'s fallback test (`n < 1e-6`) took an unnormalised position in simulation units (~1e-11) for a degenerate one.
- **The launch menu:** no Planets category. **Solar System** (☉): Where Gaia is, then the Sun's planets in order, the Earth's row being low Earth orbit, the Moon after it (`ssMenuItems`). Low Earth orbit and Where Gaia is left the top level. **An exoplanet is under its star**, as a multiple star's members are: a star with planets opens its own menu (the star, then its planets: `plRow`, from `row()` in the system menu; `sysPlanets`), in Stars or Black holes; the list shows "N planets", and searching a planet's name finds its star ("with ..."). `startCat` of an exoplanet start is its star's category (`plHostJ`, `plStartHostJ`), its system's row ticked. The laser sail's greying keeps the Solar System category open.
- **Help:** Where to go (Solar System; Stars: planets under their stars), Planets page.
- **Checked (the user's question):** the Sun-Earth L2 point (1.5 million km beyond the Earth, outside its 925,000 km sphere: the Sun's pull, the Earth's and the Moon's as point masses, all integrated): a ship put there at rest in the rotating sense stays within ~40,000 km of it for a month, then drifts off with an e-folding time of ~20 days, as L2's instability predicts (real spacecraft keep station). No halo-orbit start or planetary Lagrange-point markers yet.
- **Tests:** `v167_40_orbit_planets_test` (25 checks): the Earth hides what is behind it; LEO prograde with the roof up, locked at 1 h/s; the Solar System category and list; a planet's name found in Stars, its star's menu, an exoplanet chosen. `binaries_test` reads only the star rows of α Centauri's menu (Proxima's planets follow it). Run: v167_40, v167_39, menu_layout, v148, v149, v152, map_hover_zoom, binaries, blackholes, settings, smoke, frames, v156: all pass.

## v167.42: the planets' Lagrange points; distant orbits; each planet its own menu; the judder found; the roll free

**Asked by the user (27 Nov):** the planets' Lagrange points as targetable objects, in a menu for each planet with a distant and a low orbit; the outer planets' default orbit further out; the limb still juddering in time warp; no roll control by the SAS (to roll the ship freely).
- **Lagrange points** (bodies `pllBody(i, n)` = past the planets by `PLL_OFF` (2^20), 8 a planet: `isPllBody`, `pllOf`; description `{ type: 'pll', n, rho, d, dE }`, `pllDesc`; `pllOffset` in the physics script, so `bodyAt` serves both threads). L1-L3 on the line from the primary to the planet at `rho` times it (the collinear quintic by Newton, `pllInfo`: mu from GM, or the catalogue mass over the star's; the Moon's with the Earth: mu 0.01215); L4/L5 the planet's place and velocity turned +-60 deg about its orbit's pole: so they move as the elliptic problem's points do. Every planet has them (the Moon's are the Earth-Moon points); the Sun's planets' and the Moon's are drawn (pink crosses on the map once 8 px from their planet; in the pilot's view within a fifth of the orbit's size, or targeted/frame) and listed in Find (factfile `pllFact`: kind, distance from the planet now, mass ratio, the e-folding time of the collinear points' instability, `pllEfold` from the linearised problem, and what is there: SOHO/DSCOVR, JWST/Euclid/Planck/Gaia, Queqiao, the Trojans). Names: "Sun–Earth L2", "Earth–Moon L1", an exoplanet's "<planet> L4". Checked: Sun-Earth L1/L2 1.49/1.50 million km (from the barycentre's line); a ship started at L2 is within ~1,300 km of it after a week; at L4, within 450,000 km after 7 years (stable); Earth-Moon L1 (58,000 km from the Moon, inside its sphere: the Moon's frame).
- **Starts:** `pll:<i>:<n>` (`pllState`: at the point, moving with it, the nose at the planet, L3 at the star; SAS kill; L1/L2 in the planet's frame, the map on the planet and the point, L3-L5 in the primary's, the whole orbit; the point the target), `pld:<i>` the distant orbit (`plOrbitAlt(i, 'd')`: the Earth geostationary, 42,164 km round the equator (`plStartState`'s `equator`); others 20 radii, at most 0.3 of the sphere of influence, none under 3 radii), and the low orbit now `plOrbitAlt(i)`: **the giants (radius over 15,000 km) at 3 radii** (Saturn just outside its rings), others as before. Hints (`plHint(i, distant)`, `pllHint`), cards (`startOrbitRows`), launch texts.
- **The launch menu:** each planet (the Sun's in Solar System, the Moon after the Earth; an exoplanet under its star) opens its own menu (`startPl`, `planetSubItems`): low orbit, distant orbit, L1-L5 with where they are and stable or not. Solar System: Low Earth orbit and Where Gaia is first, then the planets.
- **The judder in time warp, found:** `plKepler` (the rails round a planet) and `patchStep` (round a star) took the eccentric anomaly from atan2 of two near-zero numbers on a circular orbit (e under 1e-9, the ellipse's axis then put along the ship), so each shown position between the trajectory's steps put the ship anywhere on its circle: the low orbit start is exactly circular, so the Earth jumped about once on rails. Now 0 there. Also the planets' places from the ship are kept as such (`PLF.list[].D`: the planet in whose frame the ship is, from its relative state; absolute places are rounded to ~50 km, a 0.2 deg wobble from a low orbit).
- **The SAS's roll removed:** no roll control towards the planet (v167.41's `sasTorque` term and `sasSnap`'s roof); instead, when the SAS locks, the roof is carried round with the nose (the rotation taking the old nose onto the new), so the roll the pilot leaves is kept; rolling no longer releases the lock (only pitch and yaw do), and the roll's rate is braked when the key is let go. The planet starts still begin with the roof away from the planet.
- **Help:** Flying (the SAS steers the nose only; rolling), Where to go (Solar System, the planets' menus), Planets (Lagrange points, starts).
- **Tests:** `v167_41_lagrange_test.py` (13 checks, first in the quick set): the points' distances, L2/L4/Earth-Moon L1 starts holding, geostationary and Saturn's orbits, the Earth's menu, Find and the factfile, targeting L2 from LEO, rolling under a locked prograde. `v167_40_orbit_planets_test` updated for the planets' menus.

## v167.43: the Earth's, the Moon's and Mars's real surfaces

**Asked by the user (27 Nov):** landmasses on the Earth in their real colours, and the same for the Moon and Mars.
- **Maps** (equirectangular, east longitude -180..180, WebP data URIs in `<script id="pltex">`, 280 kB): the Earth 2048 x 1024 from NASA's Blue Marble (cloud-free; fetched from three-globe's example copy on GitHub, the NASA hosts being closed to the workspace; its oceans' bathymetric shading toned 70% towards a deep blue (10, 24, 62), so the shelves don't glow), the Moon 1024 x 512 from NASA's LRO colour map (SVS CGI Moon Kit, via globe.gl's example copy), Mars 1024 x 512 from NASA's Viking colour mosaic (NASA 3D Resources, GitHub). All public domain. Decoded once (`PLTEX`: RGB arrays). Longitudes checked on the maps (Olympus Mons at 134 W, Hellas at 70 E).
- **Turning** (`plRotModel`, IAU WGCCRE (Archinal et al. 2018): pole RA/Dec and prime meridian W; the Moon's with its five main periodic terms; Mars's 2009 model), J2000 equatorial axes to the simulation's (`plTexAxes`, through `EQ2GAL` and the bar's angle). Checked: the subsolar point at 12:00 UTC on 27 Nov 2026 is 21.17 S, 3.0 W (the Sun's declination and the equation of time give 21.2 S, 3.1 W); the Earth seen from the Moon within 4 deg of its near-side centre (libration).
- **Drawing:** `plRayDisc` samples the map (bilinear) at each cell's surface point for the three bodies, lit as before (Lambert, limb darkening, the Earth's atmosphere over it), gain 1.1 (1.25 for the flat colours). ~20-25% more time for a disc filling the view (headless: 40 ms against 32).
- **Factfiles:** a Surface section (the map's source, the rotation model). **Help:** Planets, Surfaces.
- **Tests:** `v167_41_lagrange_test` (14 checks): the maps loaded, the subsolar point, the Moon's face. v167_40, v167_39, smoke pass.
- **Not yet:** clouds and city lights on the Earth; the other planets' surfaces (Jupiter's and Saturn's bands).

## v167.44: geostationary for real (over Greenwich), the Earth's orbits eastward, city lights at night

**Reported/asked by the user (27 Nov):** the geostationary orbit drifted over the ground; it should sit over the Greenwich meridian; lights on the Earth's night side.
- **The Earth's starts went westward:** the simulation's axes are a mirror image of the sky's (the galactic-to-simulation map `g2s` takes the galactic x towards the centre and y along the rotation: determinant -1), so a cross product with the Earth's pole as a vector pointed the wrong way: `plStartState` built the orbit's plane from the pole, and the geostationary orbit (and LEO, at 128.4 deg instead of 51.6) ran retrograde, the ground passing at 30 deg an hour. Now the normal is minus the pole there (the other planets' starts take theirs from their own orbit's r x v, which flips the same way, so they were right; the L4/L5 rotation likewise). Checked: the sub-satellite point stays at 0.0 deg E (latitude within 0.07 deg) over 11 hours; LEO's moves east.
- **Over Greenwich:** the geostationary start is put at the Earth's prime meridian at launch (`plRotModel`'s X axis): 0 N 0 E, in the Gulf of Guinea, where Meteosat's are.
- **City lights:** NASA's Earth's City Lights (DMSP, Visible Earth; from three.js's copy on GitHub), the lights taken from its blue-tinted base (min(r, g) - 0.6 b), 2048 x 1024 grey (`PLTEX.EarthNight`, 63 kB); added on the night side past the terminator (fading in over lit -0.08..0.06), warm white (1, 0.8, 0.52), not dimmed by the sunlight's shading.
- **Help, hint, factfile** updated. **Tests:** `v167_41_lagrange_test` (16): geostationary over 0 N 0 E for hours, LEO eastward, the night map loaded.


## v167.45: stream markers and the equator line behind planets and stars; the Earth's live clouds

**Asked by the user (27 Nov):** hide the stellar streams' markers and the equator line behind planets and stars; clouds, ideally as they are now.
- **Occlusion:** the stellar streams' particles (`drawStreamsPilot`'s `proj`: `lensDir` then `occHidden` at the particle's distance) and the Galactic equator line (drawn in ~3 px pieces, each tested with `occHidden(dir, Infinity)`, lifted where hidden) now go behind planets, star discs and black holes' shadows, as the other markers do. `lensP` and `occBuild` are now computed before the equator line.
- **Live clouds:** Matt Eason's Live Cloud Maps (https://clouds.matteason.co.uk, CC0, CORS open), made every 3 hours from EUMETSAT's (and partners') geostationary infrared imagery: `images/2048x1024/clouds.jpg`, grey, cold = bright. The browser fetches it 1.5 s after the page opens and again when over 3 h old (tries no oftener than every 10 min); `PLCLOUD` holds an 8-bit cover map: `(grey - th) / (250 - th)` to the power 1.3, where the threshold `th` rises from 70 equatorward of 45 deg to 210 poleward of 75 deg (ice sheets and sea ice are cold and bright in infrared too; without it the poles were solid white). Today's map: ~55% mean cover. `plRayDisc` samples it bilinearly and blends the surface toward white (k-shaded, a touch blue), and the city lights are dimmed under clouds (x (1 - 0.8 cover)). The clouds don't move during a flight (a snapshot). **Display settings: "Live clouds on the Earth (downloaded)"** (`gfs-clouds`), whose label shows the fetch time (UTC) or "unavailable here"; the Earth's factfile's Map row names the source and time. Attribution in the help: "Contains modified EUMETSAT data". Not fetched under `navigator.webdriver` (tests) unless forced.
- **No built-in fallback:** the build workspace can't reach the cloud map's host (nor EUMETSAT, NASA GIBS), so there is no snapshot inside the page; offline (or on the claude.ai test page, which blocks outside hosts) the Earth has no clouds. A snapshot could be embedded later from a downloaded copy.
- **Help** (Markers, Surfaces, a new "Live clouds on the Earth" entry with the privacy note: the request goes to clouds.matteason.co.uk). **Tests:** `v167_41_lagrange_test` (17): a 64 x 32 cloud map injected and drawn, the checkbox; smoke, streams, settings, v167_39/40 pass.

## v167.46: the other planets' surfaces; starts facing the planet; the map zoomed in to a planet; the Ecliptic view

**Asked by the user (27 Nov):** textures for the other planets; starting round a planet or at its Lagrange points facing the planet, as round a star; the map could not be zoomed back in to a planet's scale once zoomed out; a map projection on the planetary system's plane.
- **Surfaces** (`PLTEX`, `<script id="pltex">`, now ~630 kB): **Mercury** 1024 x 512 from MESSENGER's MDIS global mosaic (BDR, 166 m; NASA Solar System Treks' tiles, level 1), grey tinted to the disc colour, the polar seams blended out; **Jupiter** 1024 x 512 from Cassini's cylindrical map PIA07782 (Dec 2000), its mean scaled to the disc colour, highlights rolled off above 190; **Saturn** 1024 x 512 and **Neptune** 512 x 256 from NASA 3D Resources' maps, their luminance contrast reduced (0.6, 0.3) and chroma to 30%/20% about the disc colour (Saturn's 2010 white storm flattened to within 5% of each row's median; Neptune smoothed along longitude); **Uranus** a smooth model (256 x 128: faint bands, the bright north polar cap). **Neptune's disc colour** now pale (150, 186, 222), after Irwin et al. 2024 (Voyager's deep blue was a contrast-stretched rendering). **Venus** left plain (its cloud deck is featureless in visible light; Magellan's radar surface isn't what one sees). Rotation models (Archinal et al. 2018) in `plRotModel` for Mercury, Jupiter (System III), Saturn (System III), Uranus, Neptune. The factfiles' Surface section names each map (`PL_MAPSRC`).
- **How the maps were fetched:** the workspace can't reach NASA's hosts; the in-app browser loaded them (Treks' tiles; `assets.science.nasa.gov/.../PIA07782.jpg`), drew each 1024 x 512 map onto a page canvas shown at 1.28x CSS, and the browser tool's `zoom` screenshots (800 x 512, PNG, saved under /tmp/claude-tool-results) were stitched here (two overlapping halves; overlap differences < 2 levels). NASA 3D Resources' Saturn/Neptune from raw.githubusercontent (listed through the browser's GitHub API).
- **Facing the planet:** round a planet the SAS starts on **Centre** (was prograde), the nose on the planet's centre, the roof towards its north pole (`launchAttitude`, `plTexAxes(...)[2]`; along the motion where there is no rotation model). At a Lagrange point: Centre held on the planet (`setSas('centre', false, plBody(i))` sets `SAS_CB`; `sasCB()`: Centre on a body other than the frame's, for L3-L5 in the star's frame; `sasPlAt` gives the planet's place and velocity, as `bodyAtRotNow` knows only a targeted planet). Any SAS button clears `SAS_CB`.
- **Map zoom:** `mapZoomAt`'s limit was 1e10 (the starts round planets set ~1e12-1e13 directly, so once zoomed out the map couldn't come back); now down to ~300 km across half the screen.
- **Ecliptic view** (`ECL`, `eclHost`, `eclUpdate`, `eclP`, `relScr`, `eclStarDraw`, `eclBtnUpd`; button `#eclBtn` in the HUD's frame row, "Ecliptic" for the Sun's system, "System plane" for others; shown in a planet's, a planet's Lagrange point's or a star-with-planets' frame): the map projected along the system plane's pole about the frame's centre: the ecliptic (x to the vernal equinox), or an exoplanet system's innermost planet's orbit plane (x the simulation's x laid into it); y 90 deg on in the planets' direction of motion (anticlockwise on screen, whatever the mirrored axes). `toScreen(x, y, th, z)` takes z (bar frame, now); the frame-relative vectors (`pathRel`, `tgtAt`, `ttAt`, `relOf`, `shipRel`) go through `relScr`. Left off in it: contours, Sgr A*'s rings, streams, satellites (clusters, dwarfs, stars), the Galaxy's markers, the journey's route; the system's star drawn by `eclStarDraw`; the ship's nose projected onto the plane.
- **Help** (Surfaces, Starting round a planet, the new "The map in a planetary system", the HUD legend, map zoom), hints (LEO, the Moon). **Tests:** `v167_46_test` (11: maps and Jupiter's pole, the nose on the planet at four starts through time warp, zoom back in, the Ecliptic projection face-on and anticlockwise, the button hidden elsewhere); `v167_41_lagrange_test`'s roll check now sets prograde first.

## v167.47: low Earth orbit over the player's place

**Asked by the user (27 Nov):** start low Earth orbit over the user's current location, from their IP address.
- **The place:** `USERLOC`, `userLocFetch` (1.2 s after the page opens; geojs.io's `/v1/ip/geo.json`, else ipwho.is, else ipapi.co: all free, keyless, CORS-open; checked from the in-app browser), remembered a day in localStorage (`gfs-loc`); not fetched under `navigator.webdriver` unless forced. Setting **"Low Earth orbit over where you are (your IP address)"** (`locCheckbox`, `gfs-loc-on`, on by default), its label showing the place found or "unavailable here" (the claude.ai test page blocks outside hosts, so there it starts over the day side as before).
- **The orbit:** `leoOverUser(ms)`: the place and the heading there in the Earth's body axes (turned to J2000 by `plRotModel`), heading north-east (ascending), inclination 51.6 deg or |latitude| + 0.05 deg where higher, heading azimuth from sin A = cos i / cos(lat); `plStartState` takes the place as `e` and the heading as `f` (the same linear map for both, so the mirrored axes don't matter). The geostationary start and other planets unchanged; off: the old start over the day side.
- **Help** (Settings: the new entry with the privacy note: the IP address goes to that service; Starting round a planet), the LEO hint names the place and tilt. **Tests:** `v167_47_test` (6: Surrey, Sydney, Reykjavik injected: over the place at launch within 0.3 deg, eastward, the inclination; off; the setting).

## v167.48: the player is asked before their location is looked up

**Asked by the user (27 Nov):** a permission box when choosing the low Earth orbit start.
- **`#locAsk`** (an alertdialog over the launch menu: what is sent, to whom, what for; **Allow** / **No, thanks**), shown by `locAskMaybe(k)` when the player picks the LEO start (`isLeoLP`: `earth`, or the Earth's `pl:` low orbit; not geostationary) from the menu's lists, the keyboard, or the sail's switch to LEO, while unanswered. `locAnswer(yes)` stores the answer (`gfs-loc-on` '1'/'0'), ticks or clears the setting, and fetches on Allow. Launching without answering hides it (asked again next time). Nothing is fetched until allowed: `USERLOC.on` now starts false (was on by default); the Settings checkbox changes the answer. The LEO hint says it can start over the player's place if they allow it, or that the place is being found / couldn't be.
- Not shown in tests (`navigator.webdriver`) unless `locAskMaybe.force`. **Tests:** `v167_47_test` (8): the box only for LEO and only until answered; No and Allow remembered.

## v167.49: the journey planner within a planetary system

**Reported by the user (27 Nov):** between two objects of one system the planner offered cheap routes only thousands of years long.
- **Why:** the grid (`jrow` on the threads) shoots through the Galaxy with the stars left out (`starsOff`), the star's well taken into account only for leaving it (v154's excess-velocity treatment): right between stars, but within a system the star's pull *is* the trip, so a route to Mars looked cheap only when the Galaxy's tide had carried things round over millennia (defaults: "arrive within 10 kyr", departures up to 5 kyr on). Measured: LEO to Mars, cheapest 29 km/s arriving in 1,675 years; with 3 yr allowed, 40 km/s.
- **Now** (`jSysInfo`, `jSysGrid`, `jLambert`, `jStumpff`): when the target is a planet or a planet's Lagrange point (not the Moon's) and the ship is in a planet's orbit of the same star (`s0.plSkip`) or bound to that star, the grid is made on the main thread (30 x 30 cells, a few ms) of Lambert arcs round the star (universal variables, one revolution, prograde with the target's angular momentum) between the ship's place (the planet's, or its Kepler orbit round the star) and the target's (`plOffset`, `pllOffset`), in AU and days: departures over one synodic period (co-orbital targets: one orbit), flight times 0.3-2.2 Hohmann times (co-orbital: 0.04-1.2 periods), within the time allowed. Each cell's burn (the arc's excess velocity) starts the fine solve in the full forces (`jPick`, unchanged). **Defaults** (`jDefaults`): "arrive within" 1.6 Hohmann times plus one synodic period (co-orbital: one orbit), rounded (Mars 5 yr, Jupiter 10 yr, L2 2 yr); a **days** unit added.
- **Leaving a planet's orbit** (`jSysDepart`): the fine solve's burn (from the planet's centre, its pull left out) is the excess velocity; the route's departure burn is the one from the parking orbit that leaves with it, at its cheapest point within one orbit (`jPhaseBest`/`jVinfBurn`, the ship's Kepler orbit round the planet), so the totals include the climb out of the well (and the Oberth gain, and any plane change: LEO's 51.6 deg costs ~1 km/s to Mars). Flown as such: `node.jVinf` with `pl` (the planet index): `jDepVec`/`jHostRelNow` from the ship's own planet-frame state; in the projected orbit, `jVinfRephase` with `nd.hostPl` (the burn from the ship's place in that orbit, not rephased).
- **Arriving at a planet** (`jPlAim`, `jSysArrive`): the fine solve and the corrections leave the target planet's pull out too (`plSkip`) and aim at the impact parameter b = r_p sqrt(1 + 2 mu / (r_p v_inf^2)) that its pull bends into the wanted closest approach (aimed at its centre in its own pull, the solves didn't converge and the corrections were skipped). An **orbit round a planet** is now planned (`jMass`, `jInsertion`: its low orbit's radius): the insertion's cost `jArrEst(v_inf, v_circ)` at the pericentre; `jArrRetime` moves the arrival burn to the pericentre as flown (the ship's planet-frame state). A **rendezvous with a planet** is turned into an orbit (it would leave the ship falling in). Planet flybys default to 10 planet radii.
- **Measured** (27 Nov 2026): LEO to a low Mars orbit, Cheapest 7.6 km/s (5.1 + 2.5), leaving in 2 days, 238 days' flight; flown with Execute all: 8.2 km/s used (a 0.55 km/s first correction: the departure from LEO as flown), ending in a 200 x 860 km orbit round Mars. LEO to Sun-Earth L2 4.4 km/s in 20 days; the Earth's orbit to a Venus flyby 3.4 km/s; LEO to a 3-radius Jupiter orbit 18.8 km/s, leaving in a year (its window).
- Between stars unchanged (planner_quick, v153, v154, v164 tests pass). **Help** (Journeys: the system planning; Targets and frames). **Tests:** `v167_49_test` (6).

## v167.50: the small map round planets, Saturn's rings close in, arrivals into planetary orbit, Lagrange points on demand, low orbits prograde, journeys to the Moon

**Asked/reported by the user (27-28 Nov):** the small map at a sensible scale in the Solar System and round a planet; Saturn's rings vanishing close in; the projected orbit wrong after a journey from LEO into orbit round Saturn ("an arc with a chord"); the Lagrange points only when their body (or a point) is targeted; low-orbit starts facing prograde; the journey planner for the Moon.
- **Small map** (`orbitReach`): a planet's frame scaled to the orbit, down to 1.4 planet radii (Saturn 2.6, its rings); a Lagrange point's to 1,000 km. Before, any non-satellite frame had a floor of 200 pc (the minimap showed the Galaxy round LEO).
- **Saturn's rings** (`plRing`): drawn as quadrilaterals in the camera's coordinates, each clipped at a plane just in front of the eye (one point behind the eye dropped the whole ring before), finer close in, one path filled once; and drawn with the ray-cast planet too (close in, the resolved planet's branch skipped them), and not culled when Saturn's centre is off the screen nearby.
- **The arrival round Saturn:** reproduced (LEO to a 3-radius Saturn orbit, Cheapest): the ship ended at 328,000 km (5.6 radii), not 175,000: the final correction, solved with Saturn's pull left out and aimed at the impact parameter from 14 days out, was off by half deep in its well; the "arc with a chord" was the map at a galactic zoom after the frame switch and the minimap's 200 pc floor. Now: **corrections inside the target planet's sphere of influence are worked out from the hyperbola round it** (`jPlCorr`: the ship coasted to the burn's time with `jStateAt`, its state relative to the planet (`jPlRel`), Kepler for any conic (`jKepAny`, universal variables), a burn across the velocity in the orbit's plane giving the angular momentum r_p v_p for the planned closest approach, the energy kept); **two corrections are added inside the sphere** (at 60% and 20% of its radius from the planet: `jAccept`), and for short trips (to the Moon) one halfway; the corrections are no longer dropped within 4 days of the arrival for planets. **The burns steered as they go:** leaving a planet's orbit (`node.armedBy === 'vinf'`: the remaining change from the ship's place each tick, `jVinfBurn`) and the insertion into a planet's orbit (`'arrival'`: towards the circular orbit at the ship's radius each tick). Measured: LEO to Saturn 3 R: 175,000 km circular (18.9 km/s used of 15.8 planned: a 2.3 km/s first correction remains, the departure from LEO); LEO to Mars: 409 km circular (7.9 of 7.6 km/s).
- **Lagrange points** (`plMarkers`, `plMapDraw`): only a targeted planet's (or the Moon's) five, or a targeted point's with its siblings (and the frame's); Find still lists them all.
- **Low orbits start prograde** (`launchAttitude`: the nose along the orbit, the roof away from the planet; SAS Prograde); distant orbits and Lagrange points stay on Centre (v167.46). Hints updated.
- **The Moon** (`jMoonInfo`, `jMoonGrid`): from an orbit round the Earth (the start's real state kept: `jInputs` no longer moves it to the Earth's centre for the Moon), Lambert arcs round the Earth from the ship's own place (Kepler) to the Moon's (`plMoonPart`, as flown; or an Earth-Moon Lagrange point's, `pllOffset`), departures every 6 hours over 15 days, for each the best of 24 points round the orbit, flight times 1-6 days; the fine solve from the ship's real state in the Earth's frame with the Moon's pull left out (`PL_SKIP`: now also respected by `plLocalAcc`'s companion pull and the Earth-to-Moon frame switch in `plFrameCheck`: a skipped Moon still pulled and swallowed the trajectories, flinging them 4 AU off), with tolerances on the planet's scale (`m.plT`: the Galaxy's 1e-6 units, ~6,000 AU, had let the first solve stop at once). Default "arrive within" 20 days. Measured: Cheapest 4.06 km/s (3.2 + 0.9) leaving in 7.8 days (the Moon crossing LEO's plane), 4.1 days' flight; flown: 117 km circular round the Moon, 4.24 km/s used.
- **Help** (Journeys: to the Moon; starting round a planet; the Lagrange points). **Tests:** `v167_50_test` (7); `v167_40`'s LEO checks back to prograde, `v167_46`'s Centre starts now the distant ones.

## v167.51: the projected orbit round a planet after time warp

**Reported by the user (28 Nov, screenshot):** in geostationary orbit, after time warping, the projected orbit was an ellipse off the ship, joined to it by a line.
- **Why:** on rails the flight's trajectory state (`traj.s`) can lag the clock by a step (days at 1 day/s); `pathStartState` then sends the shown state (`traj.shown`) moved on by the lag, but kept `traj.s`'s place in the planet's frame (`lp`, `lpK`) as it was then: the worker, following the planet-frame state, put the ship where it had been days before at the later time (reproduced: path points 56,000-850,000 km from the Earth, flying off). Now `lp` is carried on by the lag along its Kepler orbit round the planet (`jKepAny`, exact on rails), `lpV` set to the shown velocity (no phantom kick). Measured: the path at 42,152-42,179 km at 1 day/s.
- **Test:** `v167_50_test` gains the check (geostationary at 1 day/s, the path within 100 km of 42,164 km).

## v167.52: Cmd+Shift (a Mac screenshot) no longer raises the throttle

**Reported by the user (28 Nov):** taking a screenshot (Cmd+Shift+4) turned the engine on. Shift (throttle up) and Ctrl (down) are now ignored with Cmd held, Cmd clears them, and every held flight key is let go when the window loses the focus (a screenshot tool or another window takes the key-up). The orbit in the user's screenshot (15,707 x 45,886 km round the Earth) was the projected orbit's figures, wrong from the v167.51 bug, not a changed orbit.

## v167.53: no flicker at a planet's centre, planets hide each other, the Milky Way smooth after a jump, Saturn's rings with their gaps

**Reported by the user (29 Nov, screenshot):** the centre marker flickering on planets; the Moon seen through the Earth; the Milky Way blocky edge-on; Saturn's rings without gaps and with a radial seam.
- **Centre marker:** `occHidden` hid a point beyond an occluder's distance; the frame's centre marker sits at the planet's centre, so it was hidden or not by rounding. Now behind means beyond the occluder's centre by its radius (`OCC.v` stride 6: the radius kept).
- **Planets hide each other** (`planetsDraw`): drawn farthest first, so a nearer disc covers a farther one; one wholly behind a nearer planet's disc not drawn at all (its point or glare showed through). Checked: from Earth-Moon L2 the Earth behind the Moon is not drawn.
- **The Milky Way blocky:** the quick quarter-resolution sky map made after a jump (72 x 36: 5 degrees a row; the disc edge-on a flat-topped band with straight sides) stayed while the clock was stopped or the ship moved slowly, and the coarse maps made ahead while warping fast stayed after slowing down (they reached far ahead): `maybeSkyMap` now asks for a full one for here and now when every map held is coarser than `skyMapRes()` wants, and `onSkyMap` puts it in their place (`refine`). Reproduced at R = 23.3 kpc, z = 0.29 kpc looking at the centre: the band's profile went from a ramped plateau to the smooth disc with its dust lane.
- **Saturn's rings** (`plRingTau`, `plRingCol`, in `plRayDisc`): ray-cast with the planet (the old two-halves drawing, whose join was the seam, kept only before the planet's map is loaded): the normal optical depth by radius (D, C with plateaus, B1-B4 with ringlets, the Huygens gap, the Cassini Division, A with the Encke and Keeler gaps, F), opacity 1 - exp(-tau / |mu|), each cell's footprint sampled three times across the radius (no stepping); the sunlit face bright, the other dim (light through the thin parts); the planet's shadow on the rings, the rings' shadow on the planet; in front of or behind the planet by distance along the line of sight. The grid finer with the rings (240,000 cells).
- **Help** (Surfaces). **Tests:** `v167_53_test` (6).

## v167.54: planets in the small map, three projections (map and side view), hibernation at high warp

**Asked by the user (29 Nov):** planets in the small map; the side view in the ecliptic projection too; the projection button with three settings (Galactic, Equatorial, Ecliptic) as the frame's; a fix for the flashing when warping in a low (or stellar) orbit (a seizure risk): the user chose an automatic fade ("hibernate").
- **Small map:** `plMapDraw` now runs in the small maps too (orbits and dots; no names or click targets there).
- **Projections** (`ECL.mode`: 'gal', 'ecl', 'equ'; `ECL.label`; the button `#eclBtn` cycles them, labelled with the current one: Galactic, Ecliptic or System plane (another star), Equatorial): Equatorial's axes are the J2000 equator's (x to the vernal equinox, y to 6h, the celestial pole up: `EQ2GAL` then `g2s`, images of real axes so no handedness fix). `ECL.nb`/`ECL.mn`: the pole in the bar's and the map's axes (minus e1 x e2: the axes are a mirror of space's). **Side view** (`drawSideView`): in the system's projections across along its x, up along its pole (`pj`), the plane line through the frame's centre, the Galaxy's centre and Lagrange markers left off, the nose projected; labelled "side · ecliptic" etc.
- **Hibernation** (`HIB`, `hibPeriodReal`, `hibDraw`, from `draw` over the pilot's view, under the small maps): the ship's orbital period round the planet whose frame it is in (`plPeriod`) or round a star frame (`periodRel`), over the warp (sim time per real second = Dt x 60), in real seconds; under 2 s the view fades to 94% dark over ~0.45 s (exponential), back above 3 s (hysteresis); a caption with the period. Setting "Fade the view at high time warp in close orbits (no flashing)" (`gfs-hib`, on). The map view is never faded. (WCAG 2.3.1: at most 3 flashes a second; the fades themselves are slow.)
- **Help** (the HUD legend, the map in a planetary system, Settings). **Tests:** `v167_54_test` (5).

## v167.55: planets where their markers are at relativistic speed; Saturn's rings sharp and cheap; Moon arrivals fixed

**Asked by the user (29 Nov):** object markers in the wrong place when flying relativistically (a light sail from LEO to Mars); Saturn's rings a bit pixelated, and the frame rate lower near them.
- **Planets under aberration** (`plAppC(q, lens)`, before `planetsDraw`): the markers were drawn through `relApparent` (lensing, then aberration) but a planet's disc from its true direction, so at 0.2 c Mars's disc sat ~10 deg from its marker. `plAppC` returns the apparent centre (the true distance along the apparent direction, scaled by the local angular magnification found by a second `relApparent` 1e-4 rad off, so the disc's size follows the aberration's stretch); both `planetsDraw` uses of `q.D` take it. A no-op below `REL.on` and without lensing.
- **Saturn's kept image** (`PRDS`, its own buffer beside `PRD`; `plRayDisc` uses `PB = RNG ? PRDS : PRD`): a signature of the view (the camera's axes, the Sun's direction, the distance) and the projected centre; while the view changes by under 2 px (distance within 1e-3, box within 3 px) the kept image is shifted and drawn again (`PB.reuse`), costing ~0 ms. Moving: a coarse render at 80,000 cells (was 240,000: ~55 ms headless, was ~135 ms). Still (or after 20 reuses): one render at the screen's own pixels (up to 1.6 M cells x dpr^2, ~250 ms headless, once), so the rings are crisp.
- **`plRingTauT`**: `plRingTau` tabulated every 2 km from 66,900 to 140,300 km (`PL_RING_TAB`), interpolated; used for the rings' opacity and their shadow on the planet.
- **Found by the tests: LEO to the Moon could end 2,300 km up, or under the surface** (it depended on the day's geometry; v167.54 too). Two causes, both fixed in `jAccept`/`jReplan`/`jPlCorr`: (1) the corrections inside the target planet's sphere (now tagged `soiF`: 0.6 and 0.2 of its radius) were dropped when a midcourse correction moved the closest approach ~10 hours earlier (the filter kept only those over 6 hours before it); they are now re-timed from the new closest approach (`A.tA - soiF * soi / vrel`) and dropped only if they fall before the current burn or after the arrival (`nodeQ` then sorted by time). (2) `jPlCorr`'s linear step across the velocity (h + d k) added d^2/2 to the energy, so a big correction (0.8 km/s at a fifth of the Moon's sphere) overshot; it now turns the velocity in the orbit's plane, its speed kept, to the flight angle whose angular momentum gives the planned closest approach (exact for the two-body hyperbola). Three different days' plans (flights of 4.2, 6.0 and 3.7 days) then ended in orbit 100-150 km up.
- **Help** (Surfaces: the rings coarser while the view moves, sharp when still; Sgr A* and relativity: the planets aberrated, discs and markers together). **Tests:** `v167_55_test` (3); `v167_53_test` now reads `PRDS`.

## v167.56: Saturn's shadow on its rings soft-edged; Venus's cloud tops

**Asked by the user (29 Nov):** the high-resolution Saturn still takes a second and its shadow is pixelated (no major changes now: the quick fix; drawing the planets on the graphics card noted for after the debut); textures for Venus, the clouds only (never the surface).
- **The planet's shadow on the rings** (`plRayDisc`): was lit-or-dark per cell (0.04 or 1), so its edge showed the grid at any resolution. Now `shade` ramps across the edge over the cell's footprint on the ring plane (`fp`) or the real penumbra if wider (the Sun's angular radius, 0.00465/a rad, times the distance behind the planet: ~50 km at Saturn's rings). **The rings' shadow on the planet** is averaged over three samples across the cell's footprint projected onto the ring plane (as the rings' own opacity), so the gaps' shadows aren't stepped.
- **Venus's clouds** (`PLTEX.Venus`, 1024 x 512, 5.6 kB WebP; `scripts/planets/venus_clouds.py`): no visible-light map exists (the clouds show only a few per cent of contrast), so a model of the morphology ultraviolet cameras see (Pioneer Venus, Venus Express VMC, Akatsuki UVI): the dark sideways Y at low latitudes, mottled convection near the equator, streaks spiralling poleward at mid-latitudes, bright polar collars (~68 deg), darker polar vortices; at blue-light contrast (the Y ~7% dark; blue darkened 1.5x, red 0.7x), mean = the disc colour. Magellan's radar surface (NASA 3D Resources) deliberately not used. **Turning:** `plRotModel` 'Venus': the IAU pole (272.76, 67.16) with the clouds' super-rotation, W = 160.20 - 90.0 d (westward, ~4 days, ~100 m/s at the equator), not the surface's 243 days. Brightness gain 1.08 (the sunlit centre just short of white, so the markings aren't clipped). The factfile's Surface section and the help (Surfaces) say what it is.
- **Tests:** `v167_56_test` (2).

## v167.57: zooming in on Saturn without the lag

**Reported by the user (29 Nov):** past ~20x, Saturn took a long time to follow the zoom.
- **Cause:** with Saturn filling the screen, its box is the screen and its centre doesn't move as the zoom changes, so v167.55's test kept the old image (the zoom not seen) for up to 20 frames, then made the sharp one in one go (~1 s on the user's Mac).
- **Fix** (`plRayDisc`): the focal length is part of the test (`PB.f`: a change of over a pixel across the box draws again at once, coarse). The sharp image (after 12 still frames) is made as a job (`PRDS.job`) a band of rows a frame (~150,000 cells) into a second buffer (`PRDS_J`), the kept image shown meanwhile, then swapped in; a job whose view drifts by over half a pixel is begun again. No frame waits for it.
- **Tests:** `v167_57_test` (4: each zoom step drawn at the new focal length within two frames; the sharp image made again; the slowest frame headless 117 ms).

## v167.58: no hibernation when escaping; the ship's name gone; steady city lights; planets in the side view

**Asked by the user (29 Nov).**
- **Hibernation only on bound orbits:** `plPeriod(s, bound)` and `periodRel(E, s, fr, M, bound)` return Infinity for an unbound orbit when `bound` (otherwise, as before, its crossing time r/v, which made an escape from the Solar System at high warp look like a fast orbit); `hibPeriodReal` passes it. Help (Settings) says so.
- **"RSS Lynden-Bell" removed** everywhere: the menu's heading ("Welcome aboard"), the galaxy descriptions ("Choose where your ship starts"), the tour's first caption ("Your ship is where ESA's Gaia satellite is today"), and the help's menu screenshot (taken again, 1440 x 900 -> 900 x 562).
- **The Earth's city lights steady** (they twinkled and shifted when warping or turning: a map of point-like towns point-sampled): `plMips(T)` (box-filtered halvings of a map's first channel, wrapping in longitude; cached on the texture) and `plMipAt(T, u, w, L)` (trilinear); in `plRayDisc` the level from the cell's footprint on the ground in texels (`tP * cA / max(0.15, mu) / Rp` over a texel's angle, log2, less 0.5 to keep them crisp). Turning from GEO at 3x: the lights' frame-to-frame change median 0.010 -> 0.004, worst 0.053 -> 0.020.
- **The side view's planets as the small map's** (the user asked why they differed: the side view, made for Galactic orbits, never drew them): `plMapDraw(T, S, side)` takes a projection and scale (the main map's by default); `drawSideView` passes its own (the frame-relative rotated axes, Galactic or the system's projection `pj`), so the planets (discs at scale, at least 2.2 px), their orbits, the Moon's path, the targeted Lagrange points, the target's orange ring and the frame's cyan square appear there too; the frame's centre circle only for a non-planet frame. Help: the small map and the side view show the planets.
- **Tests:** `v167_58_test` (5).

## v167.59: Sun-Earth L4 holds; steady Lagrange markers and planets; Lagrange points grouped in Find

**Reported by the user (29 Nov):** after a rendezvous with Sun-Earth L4 the projected orbit (in L4's non-rotating frame) was a spiral filling the Earth's orbit; the Lagrange point's marker flickered when sitting on it; the Earth (and other planets) juddered slightly when warping; Lagrange points to be grouped in Find.
- **Why L4 didn't hold:** (1) the rails (`patchStep`: a Kepler ellipse round the star when the tides are under 1e-3) took the Earth's pull at L4 as negligible (~6e-6), so the ship flew a pure Kepler orbit and drifted off L4 (~30,000 km a year, then round the orbit: the spiral). (2) Without rails the ship felt Jupiter's (and the others') pull but the Sun didn't (the game's Sun has no wobble), a force ~15x the Earth's at L4: the ship still escaped (70 million km in 60 years). **Fixes:** no rails on an orbit sharing a planet's (`patchWhy` 12: the ship's semi-major axis within 3%, or 3 Hill radii, of a planet's of the same star; not the Moon); and the **indirect term** in `plPullAcc`: each planet's pull on its star taken off the ship's acceleration (the heliocentric equations), tapered as 1/(1 + (r/3a)^4) of the ship's distance from the star over the planet's (far out the ship sees the barycentre). Now a ship started at Sun-Earth L4 librates (~4 million km at 30 years, turning back after ~50; the tadpole's period is ~200 years), the projected orbit with it.
- **Also found:** the game's constants make the Sun's pull 1.9e-5 weaker than the planets' mean motions imply (G = 4.3009e-3 and 3.0857e16 km/kpc in `MW_MU`/`MYR`; JPL's approximate elements add 7.7e-6 more). Exact values (4.30091727e-3, the IAU parsec) cut L4's libration by ~25%; not changed (it touches every mass and time conversion and the orbit analysis's tables): for after the debut, if wanted.
- **Steady markers and planets** (`relSteady(key, D)`, an alpha-beta filter): a body's place from the ship made from two absolute places is rounded to ~30 km (x) and ~15 km (y) at the Sun's distance from the centre, and that rounding changes frame by frame: sitting on L4 its direction was noise, and zoomed in on a planet from afar it shook. Within 6 roundings, or a milliradian of its direction, of the prediction (place + drift) it is smoothed (0.2, 0.02); any larger change taken at once. The milliradian also smooths the trajectory's own steps (from Gaia's place at 1 day/s the full integration's steps are days long, and the ship shown jumped at each: the Earth's frame-to-frame kinks there 5x smaller, the largest 8e-4 -> 1e-4 rad). Used for the Lagrange points' markers (and, within 3 roundings of the point, the last direction held, or the nose's) and for the planets wherever their place isn't exact (outside a planet's frame).
- **Find** (`plFindEntries`, `findRender`, `FIND.grp`): Lagrange points in groups (`kind: 'grp'`, `e.grp = { id, name, members }`): under Lagrange, one per system ("Sun–Earth Lagrange points", ..., "Earth–Moon", "The bar's Lagrange points"), opening its five; under Planets (and All) each of the Sun's planets and the Moon opens its list (the planet, then its five; the Earth's with the Earth–Moon five too). The points themselves (`sub: true`) appear at the top level only when searching ("L4" lists every L4).
- **Help:** On rails (not on an orbit shared with a planet); the Lagrange points (L4/L5 libration; the indirect term; Find's groups); Find.
- **Tests:** `v167_59_test` (5). `patch_test`'s 100-orbit comparison now has the planets off (the rails have none); it still fails today by the date (dR 1.6e-3 AU against ~1e-3; v167.56 the same now, 5e-4 an hour earlier): its bound to be revisited (as noted 27 Nov).

## v167.60: exact G and parsec; the orbit analysis with action space

**Asked by the user (29 Nov):** the constants corrected (offered in v167.59); the frequency and surface-of-section panels replaced by two projections of action space (J_R and J_z against J_phi), in the bottom row, the action diamond in the top row (the frequencies' precomputed table not to be rebuilt).
- **Constants** (`G_PC_EXACT` = 4.30091727e-3 pc (km/s)^2/Msun = GM_sun / pc, `KPC_KM` = 3.0856775814913673e16, the IAU parsec; at the top of the physics script): `MW_MU`, `MSUN_BH`, `MYR`, `AN_TU_MYR`, `R_SUN_KPC`, `G_PC`. Every mass ~4e-6 larger, the time unit ~7e-6 shorter. The Sun's pull against the Earth's elements: n^2 a^3 / GM - 1 = 1.07e-5 (was 2.9e-5; the rest is JPL's approximate elements' own 7.7e-6 and the Earth-Moon's mass). Display-only uses of 206265 left (1.6e-6).
- **The orbit analysis** (`anLayout`, `anDraw`): top row (L_z, E) and the action diamond; bottom row `jr` and `jz`: J_R and J_z against J_phi = L_z (kpc km/s), the actions on a log scale (floor `AN_JFLOOR` 0.01: a planar orbit's J_z), J_phi linear with a dashed line at 0; objects, the ship (triangle), the Sun, streams (their stars' actions now kept raw in `ANS.act`, 3 a star; the diamond's places made from them), highlight and targeting as in the other panels; the default view the middle 96% of the objects with the ship (zoom, pan, double-click to refit as before). Objects glide with the diamond's (`anActJAt`: `G.ja`/`G.jb`). The frequencies' and section's integrations (`anRequest`) are no longer asked for (their code and `AN_PRE` left, unused). Help (Reading your orbit) and its screenshot redone.
- **Find:** a Lagrange group's card (it has no factfile of its own: `renderFact`); `v154_test` skips groups.
- **Tests:** `v167_60_test` (3); `v151_test` and `v152_test` moved to the new panels (their frequency and section checks dropped). The whole guided tour headless with the new constants: Sgr A* passed at ~26 r_s (sampled every 2.5 s; ~23 before), through omega Cen at 1.0 pc, into orbit round Bootes I at ~480 pc. The quick set: 73/74 (v150, v154, v167_26 on their rerun; `patch_test`'s date-dependent 100-orbit check as before).

## v167.61: steady planets after a journey to L2; smooth orbit curves; the map's projection by itself; orbits in front of planets

**Reported by the user (29 Nov):** after a Balanced rendezvous from geostationary orbit with Sun-Earth L2, the planets juddered even at 1 s/s; there and at L4 the orbits (the ship's, L2's track) drawn as sparse straight chords when zoomed in; the map to switch to Ecliptic on entering a system; planets hid orbits passing in front of them.
- **The judder was v167.59's filter** (`relSteady`): a change beyond its gate was taken with half the jump as the drift, which fed a swing ~1e-3 rad wide that never settled (Mercury, Venus, the Earth, the Moon after the journey's burns). Now a change beyond the gate is taken with the drift of the last two raw places (`f.raw`), and the smoothed place is never left more than the gate from the raw one. After the journey: the planets' frame-to-frame kinks ~1e-3 -> ~4e-6 rad (raw, unfiltered: ~3e-5).
- **Smooth orbits** (`splineRun(g)`): the projected orbit (in a body's frame) and the target's track drawn as Catmull-Rom curves through their points where a segment is over 6 px on the screen (the points are a step apart, ~2 days near the Earth's orbit, ~5 million km: zoomed in to thousands of km the chords were straight lines up to ~30,000 km off the curve); a neighbour over 4 times further than the segment not used for its tangent.
- **The projection by itself** (`eclUpdate`, `ECL.autoK`): on entering a planetary system (a frame in it, the ship within its planets' reach, `PL_PHYS.reach`: 100 AU round the Sun) Ecliptic (another star's: its system plane), on leaving Galactic; the button still changes it; set afresh at each launch.
- **Orbits in front of planets** (`PLDISC`, `plFrontOrbits`): after the planets, each disc 3 px across or more is clipped to and the orbits (the ship's, the target's track) redrawn over it where they lie on the viewer's side of its centre (depth along -(m1 x m2) in the map's axes: the Galaxy's +z on the Galactic map, the system's pole in Ecliptic).
- **Also found:** in Ecliptic the map's click targets (`mapHits`) were never cleared (only `drawSatellites`, skipped there, cleared them): they piled up frame on frame; now cleared there too.
- **Help** (the map's projections). **Tests:** `v167_61_test` (4); `v167_46_test` and `v167_54_test` start their button checks from Galactic.

## v167.62: Lagrange-point arrivals; frames follow an escape; one orbit in a system; no spokes; LEO over Greenwich

**Reported and asked by the user (30 Nov).**
- **Arrivals at Lagrange points** (`jAccept`, `jReplan`): GEO to Earth-Moon L1, Balanced (2 days) had no corrections (the usual ones start for flights over ~8 days) and arrived ~700-1,400 km off, drifting away. To a Lagrange point now three corrections, at 50%, 85% and 96% of the flight (each a re-plan from there, the arrival burn with it; not added where one is already within 5% of that time); and a correction in a planetary system may now come up to half an hour before the arrival (was `J_LEAD`, 2 days: they were all "skipped: at or past the closest approach"). GEO to Earth-Moon L1: 5 km off at the arrival (16 and 4 m/s corrections); GEO to Sun-Earth L2: 60 km (was 640).
- **Frames follow an escape** (`planEscapeFrame`, from `installPath`): a plan whose orbit escapes the frame's body (on a hyperbola from it at the plan's end, or beyond 1.5 of its sphere) moves the frame to the parent's at once: a planet's to its star, the Moon's to the Earth (if still in its sphere) else the Sun, a star's to Sgr A* (non-rotating); once per plan. The flight itself already changed frame on leaving a sphere (`soiCheck`); leaving a star's sphere now goes to Sgr A*'s frame (was the galaxy's frame as last chosen). The projection follows (v167.61's automatic projection).
- **One orbit in a planetary system** (`pathSize`): within a system's reach (`ECL.autoK`) the projected orbit is one orbit long (elsewhere `projOrbits`, 3). `orbitPeriodNow`: a Lagrange point's frame takes its pair's period (the planet's year, the Moon's month; was the Galaxy's, ~220 Myr: the whole buffer of loops round the Sun); a planet's frame when the ship isn't in it (or escapes it) the planet's year (was from `bodyAtRotNow`, zeros for an untargeted planet).
- **No spokes through the Sun** (`path.pfAll`): cycling the frames from Gaia's place back to the Sun drew the last path computed for Sgr A*'s frame, whose patched points lie at the Sun, joined up to the Sun for a few seconds (its patched flags were kept only for a star's frame's own paths; the first look's flag was missing too). Patched points are now never joined in a body's frame (map, side view, the near-side redraw); the first look carries its flag.
- **LEO over Greenwich** (`USERLOC` fixed: the Royal Observatory, 51.477 N, 0.0005 W; `leoOverUser`): the location lookup (geojs.io etc.), its permission box (`#locAsk`), its setting and help entry removed; the start heads east on the ascending pass, 51.6 deg. The launch card and help say so. `v167_47_test` (the lookup's) removed. A consequence: the old start (over the day side) put the anti-Sun direction in the orbit's plane, so journeys to Sun-Earth L2 cost ~4.4 km/s; over Greenwich the plane is set by the time of day, and the same journey costs 4.4-8 km/s (a plane change); `v167_49_test`'s bound relaxed.
- **Tests:** `v167_62_test` (7).

## v167.63: orbits over planets in the side view; the star in the small maps; journeys within the Earth's system keep its frame

**Reported by the user (30 Nov).**
- **The side view** (`plFrontOrbits(DL, proj, rgt, up)`, `PLDISC_S`): the orbits in front of a planet drawn over its disc there too (its right and up in the map's axes: x and z, or Ecliptic's m1 and its pole; the viewer's side -(right x up), as on the map).
- **The star in the small map and side view** (`plMapDraw`): while the frame is in a planetary system, its star as a disc at scale (at least 3 px, yellow).
- **Journeys within the Earth's system** (`planEscapeFrame`): v167.62's escape rule moved the frame to the Sun's for a journey to Earth-Moon L1 (near the Moon the Earth-relative energy can be positive without leaving). Now no switch for a journey whose target is in the frame body's own system (the body, its moon, their Lagrange points), and an escape hyperbola counts only away from its moon (beyond 3 of the Moon's spheres); beyond 1.5 of the body's sphere still counts.
- **Tests:** `v167_63_test` (4).

## v167.64: the guided tour dropped for now

- **The guided tour dropped for now** (the user: it needs the planets; people can find the highlights themselves): its button in the launch menu, the help's tip and mentions (Getting started, Where to go, Ships, the keys' Esc row) removed, and the help's menu screenshot taken again. Its code (`TOUR`, `tourSteps`, the caption card `#tourCard`, hidden) is kept, unreached, for when it comes back; `scripts/v167_29_tour.py` still runs it.

## v167.65: GEO to orbit round Barnard b; cruising points at the star; frames by spheres of influence only

**Reported by the user (30 Nov).**
- **GEO to Barnard b (Balanced) ends in orbit.** Two causes. (1) Corrections were worked out straight after the burn before them, hundreds of years early, and found "not needed": a correction node (`node.corr`, zero dv) is now kept for its own time (`jCorrDefer`, `jCorrNext`), warped to by Execute (`nodeExecute`/`nodeWarpTo` allow a zero-dv correction) and worked out ~6 h before (`nodeTick` calls `jReplan` then). (2) An interstellar arrival can't be timed to a planet with a three-day year: after the last burn, `jLeg2Maybe` plans the last leg in the star's system (the in-system planner, the goal an orbit) and `jLeg2Tick` accepts Balanced (with corrections) and executes it. SAS goes to the target for that leg.
- **Cruising** (`sasTarget`): targeting a planet (or one of its Lagrange points) over 50 of its orbit radii from its star, SAS points at the star (a multiple system's centre of mass, `C.broot`), not at the planet swinging round it. The targeted planet is always in `PLF.list`, so its marker shows however far away (it was missing beyond 20,000 AU).
- **Frames** (`installPath`): v167.62's planned-escape switch reverted (`planEscapeFrame` kept, unused): frames change only on crossing a sphere of influence; leaving a star's still goes to Sgr A*.
- **Tests:** `v167_65_test` (5); `v167_62_test`'s escape check now expects the frame kept.

## v167.66: the ship held relative to its star within a planetary system (fix B)

**Reported by the user (30 Nov):** at Sun-Earth L2 after a journey from GEO, the distance flickered 0.5 / 15 / 29 / 33 km.
- **Cause:** the ship's state was absolute, ~8 kpc out, where a double resolves ~15-30 km; bodies' places from the ship were differences of two such places, rounded differently each frame (`relSteady`, v167.58, only smoothed it).
- **The state** (`spCheck`, `spIntegrate`, `spAcc`, `spSync`, `spValid`, `spDrop`; physics script): within a planet host's reach (`PL_PHYS.reach`: 100 AU for the Sun) and outside the planets' spheres the state is `s.sp` (inertial axes, relative to star `s.spK`), integrated kick-drift-kick: the star's pull, its planets' (`plOff`, exact offsets, with the indirect term and taper as `plPullAcc`), the Galaxy's tide (`grav` at ship less at star) and the other bodies' within reach (satShipAcc's list, and the LMC: pull on ship less pull on star). The absolute state is made from it each step (`spSync`); a burn's kick is taken in from the velocity change (`spValid`, as `plTakeKick`); a moved absolute place drops it. Into a planet's sphere the planet-frame state is made from it exactly (`plFrameCheck`), and back out the reverse; the rails (`patchStep`) start from it and leave it. Carried by `shipState` and `traj.shownP`; a Lagrange-point start sets it exactly (`pllState`).
- **The display** (`spRel(k)`, `relFromShip(k)`): the star's, its planets' and their Lagrange points' places from the ship from those offsets: target distance and closest approach, the planets' and Lagrange points' markers (`relSteady` no longer used for them), `frameShipPos`, SAS on a target.
- **Found by the quick suite:** the journey planner's coarse rows shoot from a star's own state with the stars' pull off (`starsOff`); the star-relative state must be off then too (it added the Sun's pull at the Sun's centre: from 1 AU round the Sun every first-row route failed). A Lagrange point's marker within 100 m of the ship is drawn straight ahead (the ship now sits on L4 to within metres, its direction meaningless). `satShipAcc` skips the planets when `spAcc` sums them (`SP_NOPL`). The star's track is brought up to date (`bodyTo`) before it is read, as `patchStep` does (the threads' engines keep it lazily). **The map's curves (`splineRun`): a segment wholly off the canvas is a move, not a Bézier**: in the Sun's frame at an AU's scale (kept now while planning, v167.65), a route to NGC 5139 was ~9,000 curves millions of pixels long each frame, 0.75 fps headless (v167.64 in Sgr A*'s frame: 31); now 25. Earth's orbit to NGC 5139 (v154_test) now needs no correction at all (v167.64: 80 km/s after the departure) and arrives 18.906 pc out at 22.653 km/s (planned 18.9, 22.657).
- **SAS when a journey's execution begins** (`nodeExecute`, `J.active.exStarted`): to the target (automatic), unless it is on the burn or the target already: the start's own setting (Centre round the Earth) counted as the pilot's choice and stayed through the cruise if the switch at the first burn was missed (seen twice with the machine busy).
- **Tests changed:** `v159_test` leave (waits for the frame to leave the Sun's during the cruise; v167.62-64 switched at planning), `v155_test` (the hover check sets the map to the Galaxy's projection: in the Ecliptic, automatic in the Sun's system since v167.61, the stars' markers are off), `v154_test` (clicks made in the page; the flight given 800 s, as corrections now stop Execute all at their times); `v167_65_test` (cruise samples from 1 Myr/s up, not during a burn). Pre-existing, unchanged: `patch_test`'s two Sun checks (fail on v167.64 too).
- **Tests:** `v167_66_test` (6): on L2 under 1 m at 1 s/s; warping off it smoothly; matches the absolute places within their rounding; the Sun start held; escaping the Earth carried over.

## v167.67: exact distances in a planet's frame too (Earth-Moon L1)

**Reported by the user (30 Nov):** at Earth-Moon L1 the distance still flickered by 33 km. The ship there is in the Earth's (or the Moon's) frame (`s.lp`), which v167.66's `spRel` didn't cover: it fell back to the absolute places. `spRel` now also works from the planet-frame state: the body's offset from the star less the frame planet's (both exact, ~1 AU apart, so their difference is good to ~1 cm), less `lp`. So the Earth-Moon Lagrange points, the Moon and the Earth (and any planet's moon or points from its frame) are exact for the target distance, markers, SAS and `frameShipPos`. Test: `v167_66_test` (7): at Earth-Moon L1 the distance steps under 1 km at 1 h/s (the absolute places jump by up to ~30 km).

## v167.68: rendezvous with a Lagrange point aimed exactly

**Reported by the user (30 Nov):** GEO to Earth-Moon L1 (rendezvous) stopped ~25 km from L1.
- **Causes:** the planner's solves (`jSolve`) measured the miss between two absolute places (each rounded to ~15-30 km ~8 kpc out), and a rendezvous (no passing distance) was solved only at the coarse tolerance, 1e-5 AU (1,500 km); the last correction (~5 h out) then came out under the 0.1 m/s threshold ("No correction needed", 0.07 m/s: ~1.3 km at L1, more after the instability).
- **Fix:** `bodyRel(E, k, t, out)` (a planet's or Lagrange point's place relative to its star, exact) and `jShipRel(s, k)` (the ship's, from its planet-frame state `s.lp` or its star-relative `s.sp`); `jSolve`'s aim may carry `aim.rel` (and `aim.tolRel`): where both are available the miss is measured from them, else from the absolute places at the old tolerance. `jfine` sets them for planets and Lagrange points (`m.plT`), a rendezvous aimed to 1e-9 AU (150 m). A correction to a Lagrange point is made down to 1 cm/s (was 0.1 m/s).
- **Result (headless, today's date):** GEO to Earth-Moon L1 Balanced 7.6 km (was 25.4), Cheapest 2.1 km, Fastest 35 km. What remains is the arrival burn itself: it's finite (Fastest's ~9 km/s takes ~15 min at 1 g, the ship moving thousands of km meanwhile) and the last correction is ~5 h out on an unstable point. Possible next step: a final trim after the arrival burn (a small two-burn hop onto the point).
- **Test changed:** `v167_49_test` waits for the projected orbit, not its burns. Today the Mars window from LEO is ~2 years off, and the projected orbit from LEO (48 points an orbit, 100,000 points) runs out first; pre-existing (v167.64 the same), and the burns then aren't shown on the map until nearer the departure.

## v167.69: the next correction's time shown; km in the planner; orbit-radius warnings

**Asked by the user (30 Nov).**
- **A correction waiting to be worked out at its time** (v167.65) has no velocity change yet, so the manoeuvre panel showed only "Set a time and a velocity change". Now `nodeUI` gives it its own lines: "a correction, worked out from where the ship is a few hours before it", "in 524.9 yr: executing (warping to it)" ("working it out" while `corrBusy`). Warp and Execute (Abort) stay enabled for it (Point doesn't: no direction yet). After the burn before it, the toast says "next, a correction in ... (worked out then)".
- **km among the journey planner's units** (`jOffU`, `J_UNIT_PC.km`); a planet's default orbit radius or passing distance (under 0.1 AU) is set in km (a star's stays in AU) (`jGoalUI`'s `setOff`).
- **A planet's orbit radius or passing distance checked** (`jOffCheck`, `#jOffWarn`, on input and on goal/target changes): under its radius ("under Barnard b's surface (its radius 4,590 km): measured from its centre"), or for an orbit beyond its sphere of influence (`PL_PHYS.L[i].soi`: "no orbit round it there, its star's pull is stronger"). The help's journey steps updated.
- **Test:** `v167_69_test` (5).

## v167.70: the maps exact in a planetary system (part 1)

**Reported by the user (30 Nov):** in a low orbit round Mercury the planet juddered in the small map.
- **Cause:** the maps (main, small, side view) drew the planets, their orbits, the star and the Lagrange points from absolute places (`plPosRot`, `starPosRot`, `pllPosRot`), and the ship from `ship - FR.orot`, each rounded to ~15-30 km ~8 kpc out; at a low Mercury orbit's zoom (radius ~2,700 km) that's pixels, and Mercury's 47 km/s round the Sun changes the rounding every frame.
- **Fix:** `frExact(k, out)` (a body's place from the frame's centre in the map's axes, from `spRel`'s exact places from the ship, the frame body's taken off); `shipRel` exact the same way (so the ship marker, the projected orbit's start and the side view's ship); `plMapDraw(T, S, side, TR)` takes a frame-relative transform `TR(v)` (the main and small maps: `relScr` from the frame's centre; the side view: its own) and draws from exact places where it can (each planet, its orbit from its star's exact place, the Moon's path from the Earth's, the star's disc, the Lagrange points); the ship icon on the map via `relScr(shipRel())`. Mercury from the ship: the largest frame-to-frame second difference 0.14 km (was 26 km).
- **Not done (part 2):** the projected orbit's points are still recorded as absolute places (rounded once per rebuild).
- **Tests:** `v167_70_test`; `v167_39_planets_test` relaunches before its Saturn check (it pins the date for its comparison with astropy after launching, leaving the physics' planets ~3 days apart; the maps now place things from the ship's own state).

## v167.71: each frame drawn at its own moment (fix A)

**Reported by the user (30 Nov):** in a low orbit round Mercury the planet, the ship and the orbit juddered on the map, in Safari and Chrome (not in the Claude app's view).
- **Cause:** the clock runs in fixed ticks of 1/60 s (`TICK_MS`), as many as fit in the time since the last frame (`frame()`'s accumulator), and the frame was drawn at the last tick. At 120 Hz (ProMotion) every other frame had no tick, and with the frames' timing wobbling some had two: the ship moved in uneven jumps (under time warp a long way along a 97-minute orbit), and the orbit line, the Sun's direction and the other planets with it. At 60 Hz (the Claude app's view, headless) nearly always one tick a frame, so it didn't show.
- **Fix** (`DSP`, `dispBegin(f)`, `dispEnd()`; `frame()`): each frame is drawn at its own moment, `f = acc / TICK_MS` of a tick after the last: the ship shown is carried on from the trajectory (`traj.s`) by `traj.lag + f Dt` exactly as a tick does it (Kepler on rails via `patchStep`, else a step of `integrate`), `traj.shown`/`shownP` set to it (so `spRel` and the maps stay exact), the clock (`flightTime`, `simTime`, `properTime`), the map's axes (`thetaAcc`, `setTheta`) and `path.elapsed` moved on with it, and the attitude turned on by `f` of the last tick's turn (`DSP.att`, recorded at each tick's start; not across a jump over 0.6 rad). After drawing everything is put back, so the ticks, the controls and the physics are unchanged. The projected orbit is now asked for before (it starts from the trajectory's own state). Headless at 120 Hz (requestAnimationFrame driven by a timer at 8.3 ms with jitter), low Mercury orbit, the map: the ship's angular rate per frame now even to 0.00% (v167.64: 52 of 120 frames without motion, others up to 14x the mean). The orbit line at a fixed time ahead moves at most 0.05 px between frames, through rebuilds: part 2 (the projected orbit's points exact) not needed.
- **Note:** when a frame takes over four ticks (66 ms) the game still runs in slow motion rather than catching up (a slow device), as before.
- **The orbit analysis window** is drawn after the state is put back: its objects' orbits start from the clock's own time. Near a resonance (NGC 104) the frequencies depend on the moment the orbit starts (Omega_R ~48-61 km/s/kpc), and drawn at the display moment v150_test's NGC 104 check came out ~61.
- **The version shown** in the launch menu, beside the title (`#appVer`; bump it with `sw.js`'s VERSION).
- **The full quick suite:** all pass or pass on their rerun except `patch_test` (as v167.64) and `v167_49_test` (LEO's plane is set by the time of day: its LEO to Mars and to L2 bounds fail at some hours on v167.64 too).
- **Test:** `v167_71_test` (4).

## v167.72: the maps' frame origin kept exact (the remaining judder)

**Reported by the user (30 Nov):** after v167.71 the planet, the ship and the orbit still juddered together on the map and the small map in Chrome and Safari: stopping when paused, faster with warp, a few pixels, more zoomed in; not in the Claude app's browser pane.
- **Found with a built-in probe on the user's Mac** (`gfsProbe(m)`, answering a `{ type: 'gfs-probe', ... }` message from the embedding page, so it can be run from the test page's console without choosing the game's frame; it optionally launches a start and sets the view, zoom and warp, then records per frame: the time, the ticks run, whether drawn between ticks, the map's anchor, the Ecliptic origin, the frame body's and the ship's places as drawn, the frame body's colour's centroid in the canvas, whether exact, the clock; no code is taken from the message). In the user's Chrome (957 x 778 at 2x, ~30 frames a second) the Ecliptic origin `ECL.fx` alternated between 95 and 96 px (it should be 95.5), and Mercury and the ship jumped ~1 px together.
- **Cause:** the frame's centre on the screen was made again as `cx + scale * FR.D` everywhere (`cx` itself `lcx - scale * (pan + FR.D)`). FR.D, the frame body's place, is ~246 units from the galaxy's centre; zoomed in to a low orbit round Mercury the scale is ~2e13 px a unit (the small map's) to ~2e16 (the map zoomed in), so each product is ~5e15 px or more: past 2^52, a double holds whole pixels only (2, 4, ... further in), and the rounding flipped as Mercury moved. Whether it showed depended on the window's size (the pane's narrower window, and the tests', stayed under the next power of two).
- **Fix:** `fox`, `foy`, the frame's centre on the screen, kept as such (`placeView`: `lcx - scale * pan`; the small map: its centre; saved and restored with `cx`, `cy`, `scale`), used for everything drawn relative to the frame (the planets, their orbits and Lagrange points, the ship, the projected orbit and the target's track, the closest approach, the Ecliptic projection's origin). In the user's window size headless: the small map's Mercury steady to 0.03 px (was 1 px), the map's to 0.004 px, and 0 at 64x zoom.
- **Test:** `v167_72_test` (4).

## v167.73: credits and licences

**Asked by the user (30 Nov), before going public:** an audit of the sources' terms and a full credits list. **New working rule:** keep the credits up to date whenever new data, images or code are added.
- **A new help tab, Credits and licences** (after Other galaxies; linked from the end of The data, and Gaia): the nebulae's images (DSS with its required acknowledgement and plate copyrights, CC BY-NC-SA 4.0, the game's painted maps of the Eagle and Orion shared under the same licence; SHASSA, Gaustad et al. 2001; Planck's acknowledgement; SkyView; the ESO photographs eso0926a, eso1103a, eso0202a and Hubble's heic1501a, CC BY 4.0, with their credits as links and what was modified); the planets (JPL's elements, Astronomy Engine, the IAU rotation models, Horizons, the NASA Exoplanet Archive's acknowledgement, the Open Exoplanet Catalogue, the NASA surface maps, EUMETSAT's clouds via Matt Eason's CC0 maps); the stars and the Galaxy (Gaia's acknowledgement and CC BY-NC 3.0 IGO, HYG v3.8 CC BY-SA 2.5, d3-celestial, the catalogues; MIST adds Park et al. 2025); the MIT (Astronomy Engine, OEC) and BSD-3 (d3-celestial) texts in full.
- **Finding:** DSS and Gaia are non-commercial licences, so the game as it stands is for non-commercial use (said at the top of the tab).

## v167.74: the projected orbit reaches a burn far ahead from a low orbit

**Before going public, item 4 (found in v167.68):** from low Earth orbit a burn a year or two ahead (a departure to Venus or Mars when its window is far off) was never reached by the projected orbit: round a planet it takes a point every 1/48 of an orbit (so its ellipse is drawn), and the 100,000 points ran out after ~2,000 orbits (~4 months from LEO). The burn, the route after it and the readouts for it (the apsides after the burn, the closest approach) showed only in the last months before departure; Execute flew it anyway.
- **Fix** (`patchStep`'s planet branch, `PATH_FAR_T`, `PATH_JUMP`): past the loops shown (the span the orbit is computed for, set around each step by `buildPathG`), on rails (an exact Kepler ellipse) and with the next burn more than two orbits ahead, one step straight to two orbits before it; that point is marked (`pf`) so no chord is drawn into it. The loops shown, the two before the burn and everything after it as before.
- **Checked:** a burn 0.2 yr ahead from LEO: the same state at the end as stepping every loop (1.2e-5 km apart; 323 points against 54,800, ~25x faster). A burn 2 years ahead: reached (364 points; before: 100,000, ending at 0.37 yr). LEO to Venus (Cheapest, departing in 1.31 yr, 30 Nov): the route drawn at once (571 points, 1.2 s), escaping to the Sun's frame, the apocentre and the closest approach to Venus (115,457 km in 1.60 yr) shown.
- **Help:** The physics, On rails (round a planet with a burn far ahead).
- **Test:** `v167_73_test` (4; also the Credits tab). Rerun: smoke, v155, v167_40, 49, 59, 61, 62, 66, 69, 72 pass; `patch_test` 3/5 as on v167.73 (two pre-existing failures, on the roadmap).

## v167.75: Lagrange-point arrivals within ~20 km (GEO to Sun-Earth L4)

**Reported by the user (30 Nov):** GEO to Sun-Earth L4 finished ~2,000 km short. Reproduced (Balanced: 1,994 km, steady).
- **Not the arrival burn nor the corrections' flying:** the coast before the arrival burn already missed by 1,971 km (fitted from the ship's exact place relative to L4, `spRel`); the last correction (8 days out, 0.86 m/s) was flown to 0.2% and 0.1 deg of its plan; the planner and the flight place L4 identically (`pllOffset`, the same clock).
- **Cause 1, the planner's coasts:** they were integrated step by step at 1/50 of the dynamical time round the Sun (`satStepLimit`, ~1 day at 1 AU; leapfrog), while the flight rode the exact Kepler ellipse on rails: the same forces (the planets 36 km of it), ~1,500-2,000 km apart over 8 days. **Fix:** within a star's planetary system (`s.sp`) the step is at most `SP_ETA` = 1/700 of the dynamical time (~2 h at 1 AU; 8 days: 8 km from the exact ellipse, was 1,516); and the planner's shots to a Lagrange point (`jfine` with `m.pll`, `J_RAILS`) ride rails where the flight would (`jShoot`; the miss from `s.prel` on rails, `jShipRel`). L4: 1,994 km -> 104 km (steps) -> 69 km (rails). (Rails for planet targets too were tried: GEO to Barnard b then took 26 min headless and ended inside the planet; kept to Lagrange points.)
- **Cause 2, long burns started late:** the warp ended at the burn's start and the ship turned only then, and the throttle's 1.5 s ramp moved its impulse later: the arrival burn (13.7 km/s, ~23 min at 1 g) centred 3.35 s late, 46 km at that speed. **Fix** (burns over 5 s): the warp ends 15 s before the start (`nodeWarpEnd`, `NODE_PAD`), the throttle opens half its ramp early (`nodeOpenAt`). The wait for the start is judged on the trajectory's own time (`nodeNowT`: 200 Myr on the clock's display is ~14 s from it; judged on the display, v161_test's 160 km/s burn round Bootes I landed 2,118 km from its impulse; now under 1 km, v167.74: 276). The pad is for Execute only (Warp by hand still arrives at the start). Now centred within 1 s: L4 ends **21-47 km** off (three runs), the coast's own miss (the last correction's cut-off, ~0.03 m/s over 8 days: the roadmap's final trim would take it).
- **Cost:** off rails inside a planetary system ~12x more steps (holding at a Lagrange point at high warp).
- **Help:** The physics (finer steps in a planetary system); Journeys and burns (Execute: centred burns, the warp ending 15 s early).
- **Tests:** `v167_75_test` (3). Rerun: smoke, node, planner_quick, flyby, kepler, v159, v161, v164_1, v165, v165_1, v165_3, v165_4, v167_40, 41 (Lagrange), 49, 50, 55, 59, 62 (Earth-Moon L1: 15 km), 65 (Barnard b), 66, 69, 73 pass.

## v167.76: a planet's Lagrange point's frame turns with the planet

**Asked by the user (30 Nov):** do the Lagrange points' frames corotate? Only the Galaxy's (the bar's, `FR.rot`); a planet's (`isPllBody`) was centred on the point and moved with it, its axes fixed: a halo orbit or a tadpole round L4 was drawn wound into a spiral by the frame's yearly turn.
- **Now** (`FR.pll`, `pllTurn`, `pllAxesAt`; in `pathRel` and `relOf`): a track's point at its own time t (relative to the point, inertial) is shown turned by E(now) E(t)^T, where E(t) are the axes from the primary to the planet (or the Earth to the Moon), their orbit's pole and the third (the planet's own orbit, ellipse included); the axes cached per time (`PLLR`). Things drawn at the present time are unchanged, so the planet stays put on the map. Distances unchanged (the apsides, the closest approach). The projected orbit, the orbit without the burn, the small map and the side view with it. The physics and the readouts unchanged.
- **Checked:** from Sun-Earth L2, the drift's year: the direction to the ship swept by -99 deg (not turning: -457, wound round); the drift falls back to the Earth and loops round it, the Earth and L1 fixed on the map.
- **Found:** an escape from GEO passing ~27,000 km from the Moon leaves the Moon's sphere into the Sun's frame for one step, then the Earth's (exact conversions: no effect on the flight); `v167_66_test`'s escape check failed at some times of day (also on v167.75): it now follows the ship until it is out. On the roadmap.
- **Help:** Reading your orbit's frames (a planet's Lagrange point's frame turns with the planet).
- **Test:** `v167_76_test` (2). Rerun: smoke, v167_41 (Lagrange), 59, 61, 62, 66, 70, 72 pass.

## v167.77: the launch menu's labels

**Asked by the user (30 Nov):**
- **"Bar Lagrange points (4)"** (was "Lagrange points"; the count as the other categories, `lpCount()`: the starts in that category).
- **"Gaia's current location"** (was "Where Gaia is"; the menu, the card's start name, the help).
- **Low Earth orbit only in the Earth's own menu** (removed from the Solar System list, `ssMenuItems`); the Solar System's count now 10 (Gaia, the eight planets, the Moon; it never counted the Moon).
- **The launch button just "Launch"** (with the laser sail and another start chosen it is disabled, its tooltip saying why).
- **Help:** Where to go (the Solar System entry: Gaia first, LEO in the Earth's menu; "Bar Lagrange points"), the menu's screenshot taken again (the antimatter rocket chosen, 1440 x 900 -> 900 x 562).
- **Tests changed:** `v167_40_orbit_planets_test` (the Solar System list and the button), `menu_layout_test`, `stars_test` (the button; tau Ceti's '›' since it has planets (v167.41); the Sun's pull over 6,000 years stepped at `jMul` 12, v167.75's steps in a planetary system being 12x finer). Rerun: menu, sgra, menu_layout, start_menu, sun, v152, smoke, stars, v167_40 pass.

## v167.78: the map's view kept, the planned orbit's length, coordinates by projection, zooming out to the Galaxy

**Reported by the user (30 Nov-1 Dec):**
- **The menu and Resume kept the map's view** (it came back ~8 kpc off: `resumeFlight` put the saved pan back before restoring the flight, whose frame change converted it again); now after, with the projection (`savedMapView[2]`).
- **The small map's star as the map's** (`starMapR`: its disc at scale, at least 4.5 px; the map's was a fixed 4.5 px, the small map's at least 3).
- **The projection button beside Manoeuvre and Journey** (`#eclBtn` in `.hudrow2`), so the frame's name has its row (with the coordinates) in full.
- **A planned burn's projected orbit as long as the new orbit** (from GEO, a few 0.1 km/s prograde showed one GEO period after it): in a planet's frame the burn reaches `s.lp` only at the next step, so the period after it was the old orbit's. `pathAfterP`: the burn taken in (`plTakeKick`), a bound orbit's period round the frame's body; an escape: one period round the parent (a planet's star; the Moon's Earth; else the Galaxy's). GEO + 0.3 km/s: 33.7 h shown (its period 33.9 h; was ~24 h); + 1.5 km/s: an escape, ~1.8 yr round the Sun. Also `nodeBases` in a planet's frame from `s.lp` (the satellites' engine has no velocity for a planet: on the main thread "prograde" was along the ship's ~230 km/s round the Galaxy; the background thread's paths had it right).
- **Coordinates by projection** (agreed: standard sky coordinates): in Ecliptic (system plane) and Equatorial the readouts are λ, β, r (or α in hours and minutes, δ, r) from the frame's centre with v along each, then R λ z in that plane, then x y z (x to the vernal equinox, z to the pole); `skyMode`, `SKY_COORDS`, `ECL.k1/k2/kn` (the standard axes). GEO: δ -0.0°, α at Greenwich's sidereal time.
- **The projections' azimuths matched** (agreed: the Sun-Galactic centre line): the Ecliptic and Equatorial maps turned about their poles so the Galactic centre is in the same screen direction as in the Galactic map (`eclUpdate`); the readouts keep the standard axes.
- **Zooming out from a planetary system:** once its reach (100 AU round the Sun) is under ~5% of the screen, the projection goes Galactic by itself (the Galaxy's markers back), and returns on zooming in past 1.5 times that (`ECL.zoomPrev`; the button or a new flight forget it).
- **SAS memory on a new flight:** not reproduced (each start sets its own SAS, also after Execute all); skipped with the user's agreement.
- **Help:** The physics' planetary-system map entry (the projections matched, the zoom switch), the orbital data (coordinates by projection), the instruments' legend (the projection button with the planners).
- **Test:** `v167_78_test` (9). Rerun: smoke, v167_40, 41, 46, 49, 50, 54, 58, 59, 61, 62, 63, 66, 69, 70, 72, 73, 75, 76, node, v155, menu, start_menu pass.

## v167.79: the barred and elliptical galaxies removed from the menu; a short welcome; no orbit-length slider

**Asked by the user (1 Dec):**
- **The barred and elliptical galaxies removed** (well below the Milky Way's standard): the menu's galaxy picker, the help's "Other galaxies" tab and its mention in Where to go. Their code is kept, unreachable from the menu (as the guided tour's; `setGalaxy('bar' | 'ell')` still works, and the tests that use them switch that way).
- **The menu's text a short welcome** (a sentence on the simulator, then: choose your ship and where to start below, then launch).
- **The projected orbit's length slider removed** (its length now follows the orbit: one orbit in a planetary system, the period after a burn or round the parent after an escape; `projOrbits` fixed at 3 elsewhere; `projOrbLabel` a no-op).
- **Help:** the menu's screenshot taken again.
- **Tests changed:** `frame_test`, `settings_test`, `sun_test`, `units_test` (the other galaxies via `setGalaxy`). Rerun: smoke, frame, settings, sun, units, mw, menu, start_menu, menu_layout, v167_78 pass.

## v167.80: the frame button steps out from where the ship is; Lagrange points as frames

**Asked by the user (1 Dec):**
- **The frame cycle** (`frameChain`, `frameParent`, `toggleFrame0`): the body the ship orbits, each above it (a moon's planet, a planet's or a Lagrange point's star, the Earth for the Moon's points, a binary star's pair), the target, Sgr A*, the bar, and round again. The target comes before Sgr A* if it is in the ship's own system (the same star at the top), after it if not. Round a planet: planet -> star -> Sgr A* -> bar; round the Moon: Moon -> Earth -> Sun -> Sgr A* -> bar; GEO with Mars targeted: Earth -> Sun -> Mars -> Sgr A* -> bar; with Sirius A: Earth -> Sun -> Sgr A* -> Sirius A -> bar. (Before: bar -> Sgr A* -> the sphere's object -> the target -> bar.)
- **A planet's Lagrange points as frames by themselves** (`pllSoi` in `soiCheck`): a sphere of half the planet's Hill radius (Sun-Earth ~750,000 km, Earth-Moon ~31,000 km) round each of the ship's own system's points (from `spRel`, exact); inside, the point is the frame, as a planet's sphere is; where it overlaps a planet's sphere the smaller wins. A Lagrange-point start is in the point's frame (`startView`; the map fitted as before).
- **Help:** Reading your orbit's frames (the cycle; the points' spheres).
- **Tests:** `v167_41_lagrange_test` (the starts in the points' frames; L2's days waited for in game time; the SAS roll moved to LEO with longer waits: headless frames ~6 a second since the workspace's restart), `v167_63_test` (the Sun in the small map from the Sun's frame at L4), `v167_78_test` (an escape's period round the Sun depends on the burn's direction; declination J2000 within 0.3 deg). Rerun: smoke, v167_40, 41, 59, 61, 62, 63, 66, 75, 76, 78, frame pass. **`v167_65_test`** (GEO to orbit round Barnard b) fails today on v167.79 too (the last leg: not bound / inside the planet; it passed on 30 Nov): date-dependent, on the roadmap.

## v167.81: the Gaia start's SAS

**Found by the user (1 Dec):** starting at Gaia's location after another flight kept that flight's SAS. `launchAttitude` set the SAS to Kill rotation at its end, but the starts that return early (Gaia's, its nose at the Earth; the planets' and Lagrange points', whose SAS `startView` then sets) skipped it. Now it is set first. Checked by hand: GEO (Retrograde set), then Gaia: Kill rotation. No long tests run (the change only moves the reset).

## v167.82: SAS Centre at a Lagrange point steady again

**Found by the user (1 Dec):** at Sun-Earth L2 under time warp, SAS Centre (on the Earth) pointed roughly at the Earth but juddered: v167.80 put the start in L2's own frame, so Centre's body (the Earth, `SAS_CB`) went through the target's branch of `sasTarget`, whose relative velocity came from absolute velocities (~8 kpc out) and its place from absolute places (only the target's used `spRel`). The nose ~0.05 deg (up to 0.15) off the Earth from frame to frame at 1 day/s (the Earth's disc 0.24 deg in radius); v167.79 (the Earth's frame) 0. **Fix:** Centre's body from `spRel` as the target's, and for a planet of the ship's own star the relative velocity exact (`P0.sp` less `plOff`'s). Now 0 at 1 h/s and 1 day/s. Smoke test only.

## v167.83: SAS at a Lagrange point; no marker on top of the point

**Asked by the user (1 Dec):**
- **Centre at a planet's Lagrange point** (its frame) points at the true centre of that sphere: the star (the Earth at the Moon's points), not the point (`sasCB`: `frameParent(FR.k)`); Anti-centre away from it. Before, a start set Centre on the planet (`SAS_CB`), and pressing Centre again switched it to the point.
- **A start at a point:** the nose on its planet (as before, `launchAttitude`), the SAS on Kill rotation.
- **The point's marker hidden while the ship is within 100 m of it** (before: drawn straight ahead, wherever the ship turned).
- **Exact rates for Centre's or the target's body** (`sasTarget`): the ship's velocity relative to its star from `s.sp`, or from its planet's frame (`s.lp` plus the planet's offset), less the body's (a planet of that star, or the star itself). At 1 day/s: Sun-Earth L2 and L4 on the Sun 0.0000 deg off; Earth-Moon L1 on the Earth 0.0002 deg (1.9 deg before this last part).
- **Help:** Flying the ship (the SAS at a Lagrange point). Smoke test only.

## v167.84: no pause before each burn; the planned orbit green while cruising

**Reported by the user (1 Dec), GEO to M4 (Cheapest):**
- **A pause of several seconds at 1 s/s before each burn:** the ship turned to the burn only once the warp was down (`align`), and since v167.75 a long burn's warp ended 15 s early for that turn. Now, under Execute, the SAS points along the burn during the last 5 days of game time before it (or 4 half-burns), as the warp comes down (`nodeTick`), and a long burn's warp ends 2 s early once the nose is on it (`nodeAligned`), 15 s otherwise. GEO to Sun-Earth L4: from 1 s/s to the engine 1.2-1.4 s a burn (was 14.3-14.5); the arrival 38 km off.
- **The planned orbit cyan while cruising** (green only from the arrival burn): a journey's corrections are worked out at their times, with no change until then, so the projected orbit (which skips burns without one) started at the arrival burn and `pathNodeK` (the next burn's id) never matched. Now the first burn with a change (`pathNodeK`). L4 journey: green 99% of the cruise's frames (was 0%).
- **Found by the tests:** from a Lagrange-point start (in its own frame since v167.80) the projected orbit ran 3 orbits, not 1: whether the ship is in a planetary system (`ECL.autoK`, which `pathSize` uses) is set when a map is first drawn, after the launch's path; now the path is made again when it changes.
- **Not yet done:** the black blotches round the Galactic centre (the user's screenshot from 76 AU of Sgr A*): the near dust dims only light beyond 50 pc, so the faint light close in (the nuclear star cluster's unresolved stars, the nuclear disc's) looks missing there; to look into, with images for the user's agreement.
- **Tests:** rerun smoke, node, v161 (burn), v167_41, 50, 62, 75, 76 pass; v167_49's LEO to L2 bound fails at this time of day (known, on the roadmap); v167_65 not rerun (fails since 1 Dec, known).

## v167.85: the departure's plane in the planner; a safe capture at Barnard b; the flight no longer stalls on rails near a planet

**Reported by the user (1 Dec):**
- **LEO to Sun-Earth L2 cost 11-13 km/s (the usual ~3.5-5):** the planner's grid (`jSysGrid`) costed each departure as if the parking orbit could point anywhere; a route leaving steeply out of its plane needs a plane change too. Now each cell's departure cost includes the turn out of the parking orbit's plane (the excess velocity's angle to the plane, against the hyperbola's own reach out of it: `Y.park`), so the cheap windows are found. LEO to L2 Cheapest 4.9 km/s (was 11.4); LEO to Mars 8.74; GEO to L4 unchanged (24.58). The plane of LEO follows the launch time (over Greenwich), so the costs change with it.
- **GEO to an orbit round Barnard b sometimes crashed or ended unbound:** the last leg's arrival burn is long (~10-15 min at 12-14 km/s) and steered, and the default orbit (R + 0.1R, ~460 km up) left no room for the dip during it. Now (`jLeg2Tick`), when the burn's length times the closest approach's speed would take the ship too low, the orbit is raised (to at most half the planet's sphere of influence) and the leg planned again, with a message. `v167_65` passes.
- **Found while checking LEO to Mars (Execute all used 12.2 km/s for 8.8 planned):** on rails (a Kepler ellipse round the Sun), the trajectory waits for the clock until a whole rails step is due; once Mars's tide passed 1/1000 the rails could no longer be taken, but the trajectory sat unmoved for 22 days while the ship shown was carried on from it in one leapfrog step of up to 22 days, ~300,000 km along its orbit from where it should have been. The corrections, worked out from the trajectory, aimed off by that, and the one inside Mars's sphere cost 3.1 km/s. Now the rails are tested each tick over the lag, and the full integration takes over as soon as they fail. LEO to Mars, Execute all: 9.02 km/s used for 8.74 planned; the correction inside Mars's sphere 0.36 m/s.
- **Help:** Planners (the departure's plane; the raised orbit at another star's planet).
- **Tests:** the quick set: 82/86 pass. v167_46, v167_59 and v167_18 updated for v167.83 and v167.79 (a Lagrange-point start: Kill rot, looking at the parent body; the point's marker hidden when on it; the button just Launch). patch_test, v155_test (100 Myr/s on rails) and planner_quick_test (peri, closest) fail the same way on v167.84: older, on the roadmap.

## v167.86: no black patches round the Galactic centre

**Reported by the user (1 Dec, a screenshot at 963 r_s from Sgr A*), agreed from before/after images:** big black patches with stars over them, along the plane near Sgr A*. The model's light there is nearly all the nuclear star cluster's, within a few pc (the same in every direction along the plane; the dust to 50 pc tau ~0.7), but the sharp dust's contrast (its fine transmission to 3 kpc over the coarse pixel's mean, `sharp()` in `glowFromMap` and `GLG_FS`'s non-live branch) was laid over all of a pixel's light: a central-zone cloud 100-200 pc off (tau ~40 to 2 kpc) took the glow there to ~e^-30 of its neighbours'. Now the contrast applies only to the light from beyond 50 pc: the first shell's light (`skyFront`: sh0's first channel; in the shader jA0/jB0 bound in the non-live branch too) is kept as it is. From the Sun: unchanged (WebGL glow mean 24.039 against 24.042). The live-dust path already dimmed by shells.
- **Help:** Stars, glow and dust (only the light behind a cloud is dimmed; near Sgr A*).
- **Tests:** smoke, v157, v160, v167_24 pass.

## v167.87: no crash at another star's planet; Kill rotation between burns; Auto-warp

**Reported by the user (1 Dec), GEO to an orbit round Barnard b, Cheapest: the flight ended by crashing into the planet.** Cheapest arrives at ~100 km/s; the interstellar arrival burn (~2.8 h at 1 g) is centred on the closest approach, which was aimed at the orbit asked for (5,049 km from the centre, ~460 km up), so the ship hit the planet in the burn's first half (v167.85's raise is only on the last leg, which never started). Now, from outside the planet's star's system (`jStageOf`; kept for the journey's corrections as `J.active.stage`), `jPlAim` aims the arrival clear of the planet: at least half the distance flown in the burn (v_rel^2 / 2a) and 1.2 times its sphere of influence; the last leg (`jLeg2Maybe`) then plans the orbit from beside it. Cheapest from GEO: ends in orbit 4,709 km up (the last leg raised to 1,910 km up and planned again; a 1.78 km/s correction on it).
- **Between a journey's burns the SAS is on Kill rotation** (the user: the turns to the target were distracting), not the target; the pilot can still choose another mode, kept until the next burn (`nodeExecute`, `nodeClear`, `jLeg2Maybe`).
- **Auto-warp** (the user): a tickbox in the manoeuvre planner (`#nodeAutoWarp`, ticked by default); unticked, Execute never raises the warp between burns (`nodeTick`: the top level capped at the current one), but still brings it down for each burn. Burns themselves still warp as before.
- **Found, not changed (the user: later):** before a burn the ship turns only in the last 5 days of game time; at a journey's cruise warp that is under a second of real time, so a big turn is made at 1 s/s (14 s before the GEO departure to Barnard b).
- **Help:** Planners (the arrival aimed clear of another star's planet; Kill rotation between burns; Auto-warp).
- **Tests:** v167_65 (cruising on Kill rotation; the marker check dropped: the nose is no longer on the target), the new v167_86 (Auto-warp), node, smoke pass; Cheapest to Barnard b flown (bound orbit).

## v167.88: whole projected orbits round the Moon and the Sun; warping in a distant lunar orbit; the capture flown ahead

**Reported by the user (1-2 Dec):**
- **A distant orbit round the Moon: the projected orbit not a whole circle** (~20 degrees short): the span shown was the osculating period, and there the Earth's tide makes the orbit come round ~5% later. Now, without a burn in a planet's frame, it is shown until the ship has gone once round the body (`pathAzSpan`, the angle swept in the orbit's plane, from `installPath`).
- **Gaia's start: the orbit round the Sun ~60 degrees short:** the rails' last stretch (7 points a Galaxy step apart, ~90 days) is drawn without chords. In a planetary system, within the projected orbit's shown span (`PATH_FAR_T` finite: only while the path is made, so the planner's coasts keep the Galaxy's steps; v154_test caught that), the rails take steps of 1/96 of the orbit and draw them as ordinary points (`fineSys` in `patchStep`).
- **Distant lunar orbit to M22 (Cheapest): ~1 frame/s while warping to the first burn, and no projected orbit.** (1) Off rails (the Earth's tide) every step in the Moon's frame is integrated and nothing held the warp: at 1 yr/s ~20,000 steps a second. `warpCap` now allows at most `WARP_PL_STEPS` (4,000) planet-frame steps a real second off rails (10 days/s there; ~25 s to the departure, ~25-30 fps headless, was 0.7). (2) The projected orbit's jump to a burn far ahead (v167.74) was refused off rails (`plKepler`'s tide test): now forced for the jump (`plKepler(..., force)`). (3) The orbit without the burn was stepped on for the whole journey's length (~22,000 off-rails steps, ~40 s a path headless, so under warp it was always being made again): now at most its own shown orbits past the burn (`ToMax` in `buildPathG`). The projected orbit now shows throughout.
- **The capture flown ahead (agreed: a general check in the planner):** `jCaptureMin` flies the insertion into an orbit round a planet (two-body, the planned hyperbola, the burn centred on the closest approach at the ship's thrust and steered as `nodeThrust` steers it) and `jSafeOff` raises the orbit if it would come within 5% of the radius (30 km at least) of the surface; `jAccept` raises and plans again with a message. **Finding:** the steered burn never takes the ship below the planned closest approach (it rises: Mars at 1 g +32 km, Barnard b at 10.8 km/s +170 km; at 0.02 g Mars +2,400 km), so this check seldom acts; the crashes come from the flight's own errors at a fast arrival (closest approach and timing; v167.87's Cheapest run ended 2,800 km higher than planned). The last leg at another star keeps v167.85's rule (0.3 v_p T_burn) as well.
- **Help:** Settings and speed (the warp's cap off rails round a planet).
- **Tests:** smoke, v167_86, v167_78, v167_76, v167_62, v167_59, v167_49, v167_40, v154, node pass.

## v167.89: LEO to Gaia BH3 and to S2 end in orbit

**Reported by the user (2 Dec): LEO to Gaia BH3's black hole, the corrections kept failing; LEO to S2 ended unbound.** Found and fixed:
- **The departure crashed into the Earth (some launch times):** a burn far longer than the orbit (1,460 km/s from LEO: 1.7 days at 1 g against 92 minutes) is held in one direction from its start, half its length early; where the orbit had taken the ship by then, that direction could point straight down (99% radially inwards): it hit the Earth 9 minutes in. Now `nodeLongPhase` (from `nodeTick`, once, within three orbits of the start) moves such a burn by up to half an orbit so it starts where the ship's velocity is most nearly along it, with a message. Also: a steered planet departure never thrusts inwards within 3 radii, and `jDepRetime` starts a long burn at its cheapest point.
- **Every correction "skipped (no solution found)":** (1) `jCorrRun`'s tolerance was 1/1000 of the orbit's radius (48 km round the black hole) from 160 kyr out (1.4e16 km): now no finer than 1e-10 of the distance to go. (2) The departure left a 3.4 pc miss, partly across the one direction the secant moves along (it bottomed out at ~24 AU): now a 2D Newton across the approach first, then the secant. Mid-course corrections now ~9 km/s (were skipped), the next 0.17 m/s (was 808 km/s).
- **Unbound at the end (BH3: 7 AU, 4,900 km/s; S2: 0.43 AU, unbound):** the arrival burn at a star was held in the direction planned for an instant one at the closest approach; arriving at ~1,800 km/s it takes days, and that direction was across the approach. Now steered each tick to the circular orbit at the radius the ship is at (`nodeSteerStar`, as at planets; its first direction the burn's reference). BH3: in orbit 1.38 AU out (asked: 48,000 km); S2: 0.39-0.42 AU (asked 0.18 AU).
- **Not done (to agree with the user):** reaching the radius asked for after a long arrival (a two-burn transfer round the target from where the braking ends).
- **Testing faster:** a whole BH3 journey takes ~4 minutes headless; earlier runs took 25-40 minutes because leftover test runs were still competing for the 2 cores (the apparent clock stall at 319 kyr did not recur with them stopped, 8 replays from a snapshot and 4 full flights). `flightSnapshot`/`flightRestore` (cloning node, nodeQ, J.active and the satellites' store) replay a moment of a flight in seconds.
- **Help:** Planners (long burns moved; the steered arrival at a star). **Tests:** new v167_89 (BH3 and S2, ~8 min); v159 updated (Kill rotation between burns); smoke, node, v161, v163, v164, v165*, v167_49, 50, 65, 86, v154 pass; v155 fails as before (100 Myr/s on rails).

## v167.90: to the orbit's radius after a long arrival; Gaia DR4's 23 new black holes

**Agreed with the user (2 Dec): "the easy option".** After a steered arrival at a star or a stellar black hole (`nodeSteerStar`, v167.89) the ship is in a circular orbit where the braking left it; `jTrimMaybe` (after the last burn, as `jLeg2Maybe`) then plans a two-burn transfer to the radius asked: a burn along the orbit now onto the ellipse that reaches it half an orbit later, and there a second burn steered to the circular orbit (a `jArr` node, so `nodeSteerStar` steers it), and flies it (Execute). Repeated (at most 4 in all) while each gains a fifth or more; otherwise a message says the ship's thrust is too low for the radius asked and it stays. LEO to S2 (Balanced): 0.415 AU after the arrival, 0.177-0.178 AU after one transfer (0.182 asked). LEO to Gaia BH3: 1.38 AU, then 0.50 and 0.41 AU and stopped (48,000 km asked: its second burn, ~3,900 km/s, would take 4.6 days at 1 g against a ~3-day fall).

**Asked by the user: the new black holes of Gaia DR4** (Gaia Collaboration, Mazeh et al. 2026, A&A, doi:10.1051/0004-6361/202662927; the PDF the user attached). Gaia BH4-BH26 added to `SYS_DATA` as binaries (black hole + luminous star): masses, bias-corrected parallaxes, G, BP-RP and M_G from the paper's Table 1; positions, proper motions and the orbits (period, e, i, node, the luminous star's periastron argument, periastron from J2017.5) from the Gaia DR4 archive, `gaiadr4.nss_two_body_orbit` and `gaia_source`, queried through ARI Heidelberg's TAP service from the user's in-app browser (ESA's archive refused anonymous jobs, its queue full); systemic velocities from the orbits' centre-of-mass velocity or gaia_source's mean RV, none known for 12 (`rvU`, taken as 0). BH4 (spectroscopic orbit only): i = 74.2 deg from the mass function and the paper's masses, its node unknown (`as`). The luminous stars' V, B-V, L, R estimated from G, BP-RP, M_G; the two sdB stars and the white dwarf typical values. BH1-3 kept as they were. `scripts/build_an_pre.py` rerun (`AN_PRE`). The launch menu's Black holes now lists 30.
- **Help:** Where to go (Black holes), Planners (the transfer), The data and Gaia (table row), Credits and licences (the paper; DR4 via ARI; Gaia's licence as before). **Tests:** v167_89 (S2 within 10% of the radius asked; BH3 under 0.7 AU), blackholes_test (counts: 30 in the menu, 44 systems), smoke, v149, v151, v152, map_hover_zoom, stars, v155 (as before) ; v150's Find check fails as on v167.89; lensed_star timing flaky.

## v167.91: the expected radial velocities for 12 of Gaia DR4's black holes

**Agreed with the user (2 Dec):** the 12 Gaia DR4 black-hole binaries with no measured radial velocity (v167.90: 0) now take the line-of-sight velocity expected if each moves with the Galaxy's rotation where it is: the game's rotation curve (circular speed from its potential, ~229 km/s at 8 kpc), the Sun's place and motion (R0 8.2 kpc, z 20.8 pc, (U, V, W) = (11.1, 12.24, 7.25) km/s), an old disc's 10 km/s lag; computed with astropy's Galactocentric frame (scripts: /tmp, gone). The expected value, not a random draw (a draw would add an error as large as the one removed). Each one's full velocity (with its measured proper motions) was checked against the disc: none halo-like (all within 150 km/s of the rotation); BH9 and BH23 move across the sky like thick-disc stars (~100 km/s from it): a 40 km/s lag for them. RVs (km/s): BH5 -14.0, BH6 -15.0, BH7 -28.5, BH9 -60.0, BH10 -13.3, BH13 +5.1, BH14 +0.6, BH19 +14.9, BH20 +32.0, BH21 +15.2, BH23 +31.7, BH24 +42.7. `rvE` in `SYS_DATA` ('disc' or 'thick disc'); the system's factfile shows the radial velocity as an estimate.
- **Help:** The data and Gaia (the table's row). **Tests:** new v167_91 (the 12 systems' Galactic velocities within 120 km/s of the disc's; the factfile's note), blackholes_test, smoke pass.

## v167.92: the transfer goes as close as the thrust allows; long departure burns moved again

**Reported by the user (2 Dec): LEO to Gaia BH21 (Balanced), the ship kept alternating between a circular orbit further out and a very eccentric one.** v167.90's transfers: the second burn at the radius asked (15,100 km round BH21: ~140+ km/s, its circular orbit there ~a minute) is far too long for the ship's 1 g, so it circularised far out, and the next transfer did the same, four times. Now `jTrimMaybe` first finds the lowest radius the thrust allows (bisection: the second burn no longer than a tenth of the orbit's period there) and makes one transfer there, with a message ("as close as this ship's thrust allows"); none from there. LEO to BH21 (Cheapest): 0.686 AU after the arrival, one transfer to 8.87 million km (0.059 AU), ended 0.063 AU. Gaia BH3: 0.11 AU (v167.90: 0.41 after three transfers).
- **Found on the way (LEO to BH21, Cheapest): "Crashed into Earth" again in the 16-hour departure burn:** v167.89's `nodeLongPhase` needed the projected orbit's burn vector, which a far-off journey's departure seldom has yet, so it never acted. Now the planned vector (`nd.jv`) when there is none; the burn moved 37 min so it starts along the ship's motion.
- **The (L_z, E) track (asked):** not changed. During the cruise the ship moves at hundreds to thousands of km/s, far above the Galaxy's escape speed (~550 km/s here), so its own (L_z, E) is far above every bound orbit; the departure burn takes it up, the arrival brings it back, and once bound to the black hole (or its system) the panel shows the system's point (`elzState`).
- **Help:** Planners (the transfer's limit). **Tests:** v167_89 (BH3 now 0.11 AU; `LONG` 1,800 s in run_tests), smoke, v167_86 pass.

## v167.93: the (L_z, E) track through a star's well; the panel zooms back in; every burn ends on Kill rotation

**Reported by the user (2 Dec):**
- **Passing through a star's system moved the (L_z, E) track** (the agreed rule: a single star's encounter keeps the energy relative to it): unbound but in a star's or black hole's well (its mu/r over 1/1000 of the ship's kinetic energy relative to it), `elzState` now takes the ship's velocity relative to it at its speed far out, sqrt(2 E_rel), in its present direction (bound: the system's point, as before).
- **After the journey to Gaia BH21 the panel stayed zoomed out** (~1.4e6 (km/s)^2 and +-10,000 kpc km/s, the cruise's extent, the ship and everything else in one corner): `elzAuto` only ever zoomed out; now, once a second, it refits when its view is over three times what is shown needs (the orbit analysis window's panel too, unless zoomed by hand).
- **Every burn ends on Kill rotation** (some burns' direction swung in their last moments and the ship finished in a spin): `nodeClear` sets Kill rotation (automatic) after any burn the SAS was pointing.
- **Help:** Reading your orbit (the panel through a star's well; zooming back in). **Tests:** smoke, node, v148, v165, v165_1 pass.

## v167.94: the projected orbit shows a journey's arrival as flown; no spike at an interstellar departure from Earth orbit

**Reported by the user (2 Dec):**
- **To Gaia BH3, the projected orbit flew past and slingshot to above the Galaxy's escape energy on the (L_z, E) panel**, which the ship never reaches: the arrival burn in the projected orbit was the planned components (the Galaxy's orbital axes) at the planned time; arriving at ~13,000 km/s, minutes off and on an approach not yet corrected (0.17 AU against the 48,000 km planned), it sent the ship anywhere. Now a journey's arrival at a star or black hole (`nd.arr`, `pathArrBurn`) is made as the flight makes it: the ship moved to the closest approach (its time kept, from the conic's elements) and a burn to a circular orbit there (rendezvous: the target's velocity). Shown as an instant burn, so a long one ends further out than shown (help says so).
- **In the transfers to the radius asked, the projected orbit escaped the system:** journey burns in the projected orbit now use the planned vector (`nd.jv`, as the flight does) rather than its components in the Galaxy's orbital axes, which round a black hole turn with the ship's orbit within minutes.
- **LEO to M13: a long spike out of the projected orbit and back:** interstellar routes from Earth orbit leave with the Sun as the excess velocity's host; at the departure the projected orbit moved the ship along its Kepler orbit round the Sun (`jVinfRephase`) to the "cheapest point", ~10 million km from the Earth, and the next step (from the Earth's frame) put it back. In a planet's frame that move is now skipped; the burn is worked out where the ship is.
- **Help:** Planners (the projected orbit's arrival burn). **Tests:** new v167_94 (arrival at BH3 bound and circular at the pass; LEO to M13 no spike); v165_3, v161, v164, v167_49, v167_75, smoke, v159 pass.

## v167.95: the pilot's warp kept under Execute; steered burns round a black hole finish

**Asked by the user (2 Dec):**
- **While Execute warps to a burn, the pilot can always set the warp, pausing included, and it is kept:** the warp keys and the clock panel's arrows (`warpByHand`) set `node.warpMan` while `node.exec === 'warp'`; `nodeTick` then never raises the warp, only brings it down as the burn comes (`nodeWarpStep` capped at the pilot's level; nothing at all while paused). Cleared with the node, so the next burn starts automatic again.
- **Burns ending in an orbit round a black hole wobbled at the end, and some never finished** (the ship chasing a marker that kept moving): a steered burn (an arrival, or leaving a planet: its change worked out afresh each tick) in a fast orbit turns faster than the ship, and at the burn's warp (up to 3,600x) each tick swung it further; the engine waited for the nose, or fired round and round. Now: (a) a steered burn's warp is held so a real second is at most 1/20 of its turn round the body (`nodeSteerT`: 2 pi r / v); (b) its direction is held (`node.fin`) for its last 5 s, or near its end (under a minute's burn or a tenth left) once the nose has waited 10 s for it; a held direction the nose still can't reach in 20 s more ends the burn; (c) a steered burn that makes no headway for 15 s (its change left never 2% below its least) is ended, with a message, and what follows (the transfer to the radius asked, the next burn) goes on from there.
- **Help:** Journeys and burns (Execute: the pilot's warp; steered burns). **Tests:** new v167_95 (the warp kept, lowered, paused and raised; a 40 km/s circularisation 0.06 AU round Gaia BH3 on target, 0.6 m/s left; round a 61 s orbit the burn ends with the message); node, v167_86, v167_94, smoke pass; v167_50 flaky (a planner bound by the time of day), v159 passed alone (its frame check failed once in the batch).

## v167.96: no spike in the projected orbit at a burn into orbit round a black hole

**Reported by the user (2 Dec, round Gaia BH17):** a spike in the projected orbit at the transfer's second burn. v167.94's projected arrival burn (`pathArrBurn`) moved the ship to the closest approach with its time kept; where the orbit flown had drifted from the planned one, the ship was jumped along its orbit and the jump was drawn. Now the burn is put off to the closest approach instead (`nd.defer`, its time from the conic; once), as `jArrRetime` does in flight, and the projected orbit runs on to it. **Tests:** v167_94 (now also: no jump at the burn), smoke pass.

## v167.97: the side view's symbols as the small map's

**Asked by the user (2 Dec):** the side view now draws the stars, black holes, clusters, dwarfs and nebulae with the small map's own code (`drawSatellites` through `MAP_PROJ`/`mapPt`, the side view's edge-on projection and scale, `drawingMini` on): the frame's cyan bracket, the target's orange ring, black holes' marks; Sgr A* as the small map's black hole (was a diamond), the bar's Lagrange points as crosses (were ticks). As on the small map, not drawn in a planetary system's projection (Ecliptic/Equatorial: the planets' own symbols, v167.58). **Tests:** smoke; checked by eye from the Sun's orbit (Sgr A* frame, M4 targeted) and in Gaia BH17's frame.

## v167.98: the map shows the journey while planning; trackpad zoom

**Asked by the user (2 Dec):**
- **From Plan to Accept, the map in the journey's frame and scale** (`jViewFit`, from `jPlan`): within a planetary system the star's frame, zoomed to the farther of the ship and the target from it; between the stars Sgr A*'s, zoomed so the ship and the target are both in view, centred in the space the planner's panel leaves. To the Moon or its Lagrange points the frame is left as it is (the Earth's). The small map takes the target in meanwhile (`orbitReach`). The view before is kept (`J.view`) and put back on Accept or on closing the planner (`jViewBack`).
- **Zooming with a trackpad was very slow** (the mouse fine): wheel events normalised by kind: a pinch (ctrlKey) 0.012 per unit, small steps (under 40 px: two fingers) 0.006, a mouse notch as before (0.0015); line-mode deltas x16. 20 steps of 8 px: x2.6 (was x1.27).
- **Help:** Getting started (Plan: the map's view while planning). **Tests:** v167_63, v167_62, smoke pass; v167_49 flaky (its time-of-day bounds, on the roadmap); checked by probe: LEO to Mars (Sun's frame while planning, the Earth's back after Accept and after closing), LEO to M4 (Sgr A*'s, both in view).

## v167.99: a reset button for the map's view

**Asked by the user (2 Dec):** a button at the top (beside the pilot's-view button, map only; key Home) puts the map back to the default for the orbit the ship is on (`viewReset`): the frame of the body it orbits (`soiBody`; Sgr A*'s between bodies), centred on it, zoomed to 2.5 times its orbit's reach (`orbitReach`, as a start round it); a journey's planning view dropped. **Help:** The instruments (Frame and coordinates), All the keys. **Tests:** smoke; by probe from the Sun's orbit and LEO (the frame and zoom back after moving both).

## v167.100: trackpad zoom twice as fast

**Asked by the user (2 Dec):** the trackpad's zoom rates doubled (a pinch 0.024 per unit, two-finger steps under 40 px 0.012; the mouse wheel unchanged, 0.0015). **Tests:** smoke.

## v167.101: the game's own domain, galacticflightsim.com

**Asked by the user (2 Dec):** the public GitHub repository is made by `scripts/make_repo.sh OUTDIR` (www/ becomes docs/, served by GitHub Pages; README becomes DEVLOG.md, the public README, LICENSE and .gitignore from `repo_README.md`, `repo_LICENSE`, `repo_gitignore`; no wheels, screenshots, test page or internal notes). `www/CNAME` (galacticflightsim.com) and `www/.nojekyll` go with it. The help's Credits and licences: the code's MIT licence and the game's home, galacticflightsim.com.

## v167.102: SAS Centre keeps up through a close pass of Sgr A*

**Reported by the user (2 Dec):** on the plunging orbit round Sgr A*, at high warp near the pass, the nose fell behind the centre marker (measured: up to 0.75 deg at warp level 6, 7 deg at level 7). The SAS locks the nose onto its target (`sasSnap`) only above a turning rate (0.6 rad/s on, 0.4 off); through the pass the rate rose and fell faster than the reaction wheels can follow below that. Now `sasTorque` also locks while the target's rate changes by over half the wheels' `ROT_ACC` in a tick, or while the nose is over 0.02 deg off a target turning at over 0.02 rad/s (`SAS_FF0`: last tick's rate). Now at most 0.075 deg (the tick after a release). **Tests:** new v167_102 (levels 6 and 7 within 0.2 deg); lock_test, v167_41, smoke pass; launch_test's "SAS locked on a cluster centre at 1 Myr/s (NGC 104)" fails about two runs in three on v167.101 too (5-9 deg; pre-existing, on the roadmap).

## v167.103: planning a journey no longer turns the ship

**Reported by the user (2 Dec):** v167.98's planning view changes the frame, and an SAS mode measured in the frame (prograde, retrograde, centre, anti-centre) then turned the ship to the new frame's (from LEO on Centre, planning to Mars: towards the Sun). Now `jViewFit` holds the SAS on Kill rotation (automatic) while planning, and `jViewBack` puts the pilot's mode back (with its centre body) on Accept or closing the planner, unless the pilot has chosen another meanwhile. **Help:** Getting started (Plan). **Tests:** probe (LEO on Centre, Plan to Mars: the nose moved 0.05 deg in 3 s; Centre back after closing); smoke.

## v167.104: for search engines and link previews

**Asked by the user (3 Dec: Google still showed an old version):** a description, canonical link and link-preview (Open Graph, Twitter) tags in the page's head, the title "Galactic Flight Simulator: fly through a realistic Milky Way"; `www/robots.txt` (all allowed, the sitemap named) and `www/sitemap.xml`. Also: the site now behind Cloudflare's proxy (the user, 3 Dec); some networks block it as a newly seen domain for now. **Tests:** smoke.
