"""(v163) Each globular cluster's own King profile from Harris (2010): data/harris10_struct.tsv -> GC_KING JSON
{game name: [rc/rh, log(rt/rc), p]} with Sigma ~ [(1+R^2/rc^2)^-p - (1+rt^2/rc^2)^-p]^2 (p = 1/2: King 1962).
Where a King profile with the catalogue's c and r_c doesn't give its r_h (by over 5%: the core-collapsed, whose c = 2.5 is a
convention (NGC 6397: r_h 0.15 of the catalogue's), and a few with extended halos, 47 Tuc 0.62), p is changed (the slope outside
the core R^-4p) until the profile's half-light radius is the catalogue's, the core and tidal radius kept; p within 0.25-1; where that isn't enough (a few sparse, low-c clusters, Pal 5), the slope is kept at its limit and
the tidal radius changed instead. Usage: build_gc_king.py data/harris10_struct.tsv docs/index.html"""
import sys, re, json, numpy as np
ALIAS = {'Pal ': 'Palomar ', 'Djorg ': 'Djorgovski ', '1636-283': 'ESO 452-SC11', 'ESO-SC06': 'ESO 280-SC06', '2MS-GC02': '2MASS GC-02'}
def gname(n):
    for a, b in ALIAS.items():
        if n.startswith(a): return b + n[len(a):]
    return n
def rh_model(rc, rt, p):
    R = np.geomspace(rc * 1e-4, rt, 20001); s = (1 + (rt / rc) ** 2) ** -p
    S = ((1 + (R / rc) ** 2) ** -p - s) ** 2; L = np.cumsum(S * R * np.gradient(R)); L /= L[-1]
    return R[np.searchsorted(L, 0.5)]
P_LO, P_HI = 0.25, 1.0
def bisect(fn, lo, hi, sgn):
    """fn's root in [lo, hi] (sgn: +1 if fn rises with x); the nearer end if none."""
    if sgn * fn(lo) > 0: return lo
    if sgn * fn(hi) < 0: return hi
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if sgn * fn(m) < 0: lo = m
        else: hi = m
    return 0.5 * (lo + hi)
def main(tsv, html):
    s = open(html).read(); m = re.search(r'const SAT_DATA\s*=\s*', s); sat, _ = json.JSONDecoder().raw_decode(s[m.end():])
    names = {o['name'] for o in sat if o['kind'] == 'gc'}
    out, miss = {}, []
    for l in open(tsv):
        if l.startswith('#'): continue
        n, c, f, rc, rh = (l.rstrip('\n').split('\t') + [''] * 5)[:5]
        if not rh: continue
        g = gname(n)
        if g not in names: miss.append(n); continue
        c, rc, rh = float(c), float(rc), float(rh); rt = rc * 10 ** c; p = 0.5
        if abs(rh_model(rc, rt, 0.5) / rh - 1) > 0.05:
            p = bisect(lambda q: rh_model(rc, rt, q) - rh, P_LO, P_HI, -1)
            if p in (P_LO, P_HI):            # the slope at its limit: the tidal radius changed instead
                c = bisect(lambda lc: rh_model(rc, rc * 10 ** lc, p) - rh, 0.3, 3.5, 1); rt = rc * 10 ** c
        out[g] = [round(rc / rh, 4), round(c, 2), round(p, 3)]
        print(f'{g:14s} c={c:4.2f}{f:3s} rc/rh={rc/rh:.3f} p={p:.3f} model rh/rh={rh_model(rc, rt, p)/rh:.2f}', file=sys.stderr)
    print('unmatched:', miss, file=sys.stderr)
    print(json.dumps(out, separators=(',', ':')))
if __name__ == '__main__': main(*sys.argv[1:])
