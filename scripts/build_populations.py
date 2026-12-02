"""Stellar populations for the globular clusters, dwarf galaxies and (v155) open clusters, from MIST v2.5 isochrones
(Park et al. 2025; Dotter et al. 2026; the files shipped with FSPS: github.com/cconroy20/fsps,
ISOCHRONES/MIST). For each population: the number of stars per solar mass of its present stellar
mass (living stars + white dwarfs + neutron stars/black holes) in absolute-magnitude bins
M_V = -10 .. +12 (1 mag) and colour classes B - V = -0.35 + 0.15 k (k = 0..15, the app's SKY classes),
and its V luminosity per solar mass (H is stored per solar luminosity in V).

Kroupa (2001) IMF, 0.08-100 Msun. Each isochrone point stands for the stars between the midpoints
of its initial mass and its neighbours'. Stars more massive than the isochrone's last point are
remnants: 1.4 Msun neutron stars (8-25 Msun initial), black holes of 0.1 m_i above. M_V from
log L and T_eff with the bolometric corrections of Torres (2010, from Flower 1996; M_bol,sun = 4.74);
B - V from T_eff by inverting Flower's (1996) relation.

Populations: single old ones (12.5 Gyr) for the clusters and most dwarfs on a metallicity grid
([alpha/Fe] = +0.4 for the clusters, +0.2 for dwarfs), and star-formation histories for the
large dwarfs (LMC, SMC, Sagittarius, Fornax): weights over the isochrone ages.
Usage: python3 build_populations.py <MIST dir> <out.json>
"""
import sys, json, math, os
import numpy as np

MIST = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ext/fsps/ISOCHRONES/MIST'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'data/populations.json'
MV0, NB, NCOL, BV0, BVSTEP = -10, 23, 16, -0.35, 0.15

def kroupa(m):
    m = np.asarray(m, float)
    return np.where(m < 0.5, (m / 0.5) ** -1.3, (m / 0.5) ** -2.3)
def kroupa_int(m1, m2, moment=0):            # integral of m^moment xi(m) dm (piecewise power laws)
    def seg(a, b, p, k):
        a, b = max(a, m1), min(b, m2)
        if b <= a: return 0.0
        q = p + moment + 1
        return k * (b ** q - a ** q) / q
    return seg(0.08, 0.5, -1.3, 0.5 ** 1.3) + seg(0.5, 200, -2.3, 0.5 ** 2.3)

def bc_v(lt):   # Torres 2010; above 50,000 K the Rayleigh-Jeans slope, below 3,550 K Pecaut & Mamajek's
    if lt > 4.7: return bc_v(4.7) - 7.5 * (lt - 4.7)
    if lt < 3.55: return bc_v(3.55) - 20 * (3.55 - lt)
    if lt < 3.70: c = [-0.190537291496456e5, 0.155144866764412e5, -0.421278819301717e4, 0.381476328422343e3]
    elif lt < 3.90: c = [-0.370510203809015e5, 0.385672629965804e5, -0.150651486316025e5, 0.261724637119416e4, -0.170623810323864e3]
    else: c = [-0.118115450538963e6, 0.137145973583929e6, -0.636233812100225e5, 0.147412923562646e5, -0.170587278406872e4, 0.788731721804990e2]
    return sum(ci * lt ** i for i, ci in enumerate(c))
FL = [3.979145, -0.654499, 1.74069, -4.608815, 6.7926, -5.39691, 2.19297, -0.359496]
BVG = np.linspace(-0.4, 1.95, 2000); LTG = np.array([sum(c * b ** i for i, c in enumerate(FL)) for b in BVG])
def bv_of(lt):                                 # Flower's log T(B - V) is monotonic over this range
    lt = min(max(lt, LTG[-1]), LTG[0])
    return float(np.interp(-lt, -LTG, BVG))

def load(feh, afe):
    tag = ('m' if feh < 0 else 'p') + '%03d' % round(abs(feh) * 100)
    fn = os.path.join(MIST, 'isoc_feh_%s_afe_%s_vvcrit0.4_full.dat' % (tag, afe))
    iso = {}
    for line in open(fn):
        if line.startswith('#') or not line.strip(): continue
        p = line.split()
        iso.setdefault(round(float(p[0]), 3), []).append([float(v) for v in p[1:8]])
    return {k: np.array(v) for k, v in iso.items()}

def single(iso, lage):
    """counts [NB, NCOL] per Msun formed, V luminosity per Msun formed, present mass per Msun formed"""
    A = iso[round(lage, 3)]
    mi, mact, ll, lt, ph = A[:, 0], A[:, 1], A[:, 2], A[:, 3], A[:, 6]
    keep = ph >= -1;   # (pre-main-sequence stars too: at young ages they are the low-mass stars)
    mi, mact, ll, lt = mi[keep], mact[keep], ll[keep], lt[keep]
    o = np.argsort(mi, kind='stable'); mi, mact, ll, lt = mi[o], mact[o], ll[o], lt[o]
    edges = np.concatenate([[0.08], 0.5 * (mi[1:] + mi[:-1]), [mi[-1]]])
    edges = np.maximum(edges, 0.08)
    norm = kroupa_int(0.08, 100, 1)            # mass formed per unit IMF normalisation
    H = np.zeros((NB, NCOL)); LV = 0.0; mass = 0.0
    for j in range(len(mi)):
        n = kroupa_int(edges[j], edges[j + 1], 0) / norm
        if n <= 0: continue
        Mv = 4.74 - 2.5 * ll[j] - bc_v(lt[j])
        LV += n * 10 ** (-0.4 * (Mv - 4.83)); mass += n * mact[j]
        b = int(math.floor(Mv - MV0 + 0.5))
        if 0 <= b < NB:
            k = min(NCOL - 1, max(0, int((bv_of(lt[j]) - BV0) / BVSTEP)))
            H[b, k] += n
    mtop = mi[-1]                              # remnants of the stars already gone
    mass += (kroupa_int(max(mtop, 8), 25, 0) * 1.4 + kroupa_int(max(mtop, 25), 100, 1) * 0.1) / norm
    if mtop < 8: mass += kroupa_int(mtop, 8, 0) / norm * 0.6      # white dwarfs past the isochrone's end
    return H, LV, mass

def composite(iso, weights):                  # weights: {log age: mass formed}
    H = np.zeros((NB, NCOL)); LV = 0.0; mass = 0.0
    for la, w in weights.items():
        h, l, m = single(iso, la); H += w * h; LV += w * l; mass += w * m
    return H / mass, LV / mass                  # per Msun of present mass

def sfh(t1, t2, shape=lambda t: 1.0):          # ages t1..t2 Gyr, rate shape(t) per Gyr
    w = {}
    for k in range(0, 66):
        la = round(7.0 + 0.05 * k, 3)
        if la > 10.1: break
        t = 10 ** la / 1e9; lo, hi = 10 ** (la - 0.025) / 1e9, 10 ** (la + 0.025) / 1e9
        if hi < t1 or lo > t2: continue
        w[la] = shape(t) * (min(hi, t2) - max(lo, t1))
    return w

pops = []
FEHS = [-2.25, -1.75, -1.25, -0.75, -0.25]
for afe, kind in [('p4', 'gc'), ('p2', 'dwarf')]:
    for feh in FEHS:
        iso = load(feh, afe)
        H, LV = composite(iso, {10.1: 1.0})
        pops.append({'name': '%s %+.2f' % (kind, feh), 'kind': kind, 'feh': feh, 'H': H, 'LV': LV})
# star-formation histories (simplified, from the literature's broad picture):
#  LMC: roughly constant from 12.5 Gyr ago to now, [Fe/H] ~ -0.5 (Harris & Zaritsky 2009)
#  SMC: likewise, [Fe/H] ~ -1 (Harris & Zaritsky 2004)
#  Sagittarius: mostly 4-12 Gyr old, [Fe/H] ~ -0.5 (Siegel et al. 2007 dominant population)
#  Fornax: mostly 1-10 Gyr old, [Fe/H] ~ -1 (de Boer et al. 2012)
for name, feh, w in [('LMC', -0.5, sfh(0.01, 12.6)), ('SMC', -1.0, sfh(0.01, 12.6)),
                     ('Sagittarius', -0.5, sfh(4, 12.6)), ('Fornax', -1.0, sfh(1, 10))]:
    iso = load(feh, 'p2' if feh < -0.6 else 'p0')
    H, LV = composite(iso, w)
    pops.append({'name': name, 'kind': 'sfh', 'feh': feh, 'H': H, 'LV': LV})
# (v155) the open clusters: single populations at their ages (log age 6.0-10.0 by 0.25 dex) and [Fe/H] -0.25, 0, +0.25 (solar-scaled);
# each cluster takes the nearest (H per Lsun, scaled by its mass times LV)
for feh in [-0.25, 0.0, 0.25]:
    iso = load(feh, 'p0')
    for la in np.arange(6.0, 10.001, 0.25):
        la = round(float(la), 3); H, LV = composite(iso, {la: 1.0})
        pops.append({'name': 'oc %+.2f %.2f' % (feh, la), 'kind': 'oc', 'feh': feh, 'lage': la, 'H': H, 'LV': LV})
# the Milky Way disc for reference (constant SFR over 10 Gyr, solar): its V luminosity per Msun
iso = load(0.0, 'p0'); _, LVdisc = composite(iso, sfh(0.01, 10))

out = {'MV0': MV0, 'NB': NB, 'NCOL': NCOL, 'BV0': BV0, 'BVSTEP': BVSTEP, 'LVdisc': round(LVdisc, 4), 'pops': []}
for p in pops:
    # H: stars per solar luminosity in V (the app scales by each object's catalogue M_V)
    out['pops'].append({'name': p['name'], 'kind': p['kind'], 'feh': p['feh'], **({'lage': p['lage']} if 'lage' in p else {}), 'LV': round(p['LV'], 4),
                        'H': [[float('%.4g' % (v / p['LV'])) for v in row] for row in p['H']]})
    H = p['H']; nb = H.sum(1)
    vis = sum(nb[b] for b in range(NB) if MV0 + b <= 1.5)
    bvm = sum(H[b, k] * (BV0 + (k + .5) * BVSTEP) for b in range(NB) if MV0 + b <= 1.5 for k in range(NCOL)) / max(vis, 1e-30)
    print('%-12s M/L_V %.2f  stars/Msun M_V<=1.5: %.2e  (mean B-V %.2f)  M_V<=4.5: %.3f  all<=12: %.3f' % (
        p['name'], 1 / p['LV'], vis, bvm, sum(nb[b] for b in range(NB) if MV0 + b <= 4.5), nb.sum()))
print('disc M/L_V %.2f' % (1 / LVdisc))
json.dump(out, open(OUT, 'w'), separators=(',', ':'))
print('wrote', OUT, os.path.getsize(OUT), 'bytes')
