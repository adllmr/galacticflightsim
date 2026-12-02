"""Run the browser tests (v129). Needs the test server on localhost:8765 (bash srv.sh, or: cd docs && python3 -m http.server 8765).

  python3 scripts/run_tests.py            the quick set (~6 min): planner, flybys, orbits round stars, frames, menus, the smoke test
  python3 scripts/run_tests.py full       every *_test.py (~25 min)
  python3 scripts/run_tests.py -j 2 ...   two at a time (on 2 cores, no faster, and the tests timed in real seconds get flaky);
                                          or name tests: run_tests.py flyby_test kepler_test

Tests run one at a time; any that fails is rerun once (several are timed in real seconds, and a busy machine slows them):
failing twice is a failure, failing once then passing is reported as flaky. Logs in /tmp/gfs-tests/."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
QUICK = ['v167_102_test', 'v167_95_test', 'v167_94_test', 'v167_86_test', 'v167_78_test', 'v167_76_test', 'v167_75_test', 'v167_73_test', 'v167_72_test', 'v167_71_test', 'v167_70_test', 'v167_69_test', 'v167_66_test', 'v167_65_test', 'v167_63_test', 'v167_62_test', 'v167_61_test', 'v167_60_test', 'v167_59_test', 'v167_58_test', 'v167_57_test', 'v167_56_test', 'v167_55_test', 'v167_54_test', 'v167_53_test', 'v167_50_test', 'v167_49_test', 'v167_46_test', 'v167_41_lagrange_test', 'v167_40_orbit_planets_test', 'v167_39_planets_test', 'v167_30_test', 'smoke_test', 'sstars_test', 'gn_test', 'shadow_test', 'patch_test', 'elz_find_test', 'v148_test', 'v149_test', 'v150_test', 'v151_test', 'v152_test', 'v153_test', 'v154_test', 'v155_test', 'v156_test', 'v157_test', 'v158_test', 'follow_test', 'kepler_test', 'flyby_test', 'planner_quick_test', 'closest_now_test', 'node_test',
         'target_track_test', 'binaries_test', 'blackholes_test', 'map_hover_zoom_test', 'canvas_guard_test', 'star_disc_test', 'lensed_star_test', 'glare_edge_test', 'frames_test', 'frame_keep_test', 'menu_layout_test', 'settings_test', 'warpcap_test', 'v159_test', 'v160_test', 'v161_test', 'v162_test', 'v163_test', 'v164_test', 'v164_1_test', 'v165_test', 'v165_1_test', 'v165_3_test', 'v165_4_test', 'v166_test', 'v167_test', 'v167_18_test', 'v167_19_test', 'v167_20_test', 'v167_21_test', 'v167_22_test', 'v167_23_test', 'v167_24_test', 'v167_25_test', 'v167_26_test']
LOG = '/tmp/gfs-tests'
LONG = {'v167_test': 1500, 'v154_test': 1800, 'v167_89_test': 1800}   # (v167.21: its marches near M16 now ~20% longer headless: over 900 s)
def run(name):
    t0 = time.time()
    with open(f'{LOG}/{name}.txt', 'w') as f:
        try: code = subprocess.run([sys.executable, os.path.join(HERE, name + '.py')], stdout=f, stderr=subprocess.STDOUT, timeout=LONG.get(name, 900)).returncode
        except subprocess.TimeoutExpired: code = 'timeout'
    # (v132: a test that prints FAIL fails, whatever its exit code: several older ones only print)
    if code == 0 and any(l.startswith('FAIL') for l in open(f'{LOG}/{name}.txt', errors='replace')): code = 'FAIL lines'
    return name, code, time.time() - t0
def main():
    args = sys.argv[1:]; jobs = 1
    if '-j' in args: i = args.index('-j'); jobs = int(args[i + 1]); del args[i:i + 2]
    if args == ['full']: names = sorted(f[:-3] for f in os.listdir(HERE) if f.endswith('_test.py'))
    elif args: names = [a.replace('.py', '') for a in args]
    else: names = QUICK
    os.makedirs(LOG, exist_ok=True); t0 = time.time()
    with ThreadPoolExecutor(jobs) as ex: first = list(ex.map(run, names))
    failed = [n for n, c, _ in first if c != 0]
    second = {n: run(n) for n in failed}                      # (again, on its own)
    bad = [n for n in failed if second[n][1] != 0]; flaky = [n for n in failed if second[n][1] == 0]
    for n, c, dt in first: print(f"{'ok   ' if c == 0 else 'FLAKY' if n in flaky else 'FAIL '} {n} ({dt:.0f} s)")
    print(f"{len(names) - len(bad)}/{len(names)} passed in {time.time() - t0:.0f} s" + (f"; flaky (passed on rerun): {', '.join(flaky)}" if flaky else '') + (f"; FAILED: {', '.join(bad)} (logs in {LOG})" if bad else ''))
    sys.exit(1 if bad else 0)
main()
