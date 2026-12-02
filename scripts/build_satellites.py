"""Build the satellite table (globular clusters and dwarf galaxies) for the game from the
Local Volume Database (Pace 2024, github.com/apace7/local_volume_database, data/*.csv).
Output: heliocentric Galactic positions (kpc; X to the Galactic centre, Y towards l = 90 deg, Z to
the north Galactic pole) and velocities relative to the Sun (km/s; U, V, W along the same axes),
plus the mass models:
  globular clusters: Plummer spheres, M = 10^mass_stellar, a = projected half-light radius;
  dwarf galaxies: Hernquist dark haloes, scale radius a from Amorisco & Evans (2011, MNRAS 411,
  2118; arXiv:1009.1813) NFW fits where available, else a typical a / R_e; mass normalised to the
  Wolf et al. (2010) mass inside the 3D half-light radius (4/3 R_e); truncated at the tidal
  radius at the present distance. The LMC: Erkal et al. (2019) 1.38e11 Msun Hernquist with
  v_c(8.7 kpc) = 91.7 km/s."""
import csv, json, math, sys, statistics
import numpy as np
LV = sys.argv[1]           # path to local_volume_database/data
OUT = sys.argv[2]
G = 4.30091e-6             # kpc (km/s)^2 / Msun
K = 4.740470446            # km/s per (mas/yr kpc)
A_G = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
                [ 0.4941094278755837, -0.4448296299600112,  0.7469822444972189],
                [-0.8676661490190047, -0.1980763734312015,  0.4559837761750669]])
ok = lambda v: v not in ('', 'nan', '--', 'None', None)
f = lambda d, k: float(d[k]) if ok(d.get(k)) else None

def helio(d):
    ra, dec, D = math.radians(f(d, 'ra')), math.radians(f(d, 'dec')), f(d, 'distance')
    if D > 1000: D /= 1000      # LVDB distances: kpc for dwarfs and GCs (guard against pc)
    pa, pd, vr = f(d, 'pmra'), f(d, 'pmdec'), f(d, 'vlos_systemic')
    r = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
    ea = np.array([-math.sin(ra), math.cos(ra), 0.0])
    ed = np.array([-math.sin(dec) * math.cos(ra), -math.sin(dec) * math.sin(ra), math.cos(dec)])
    x = A_G @ (D * r); v = A_G @ (vr * r + K * D * (pa * ea + pd * ed))
    return [round(c, 5) for c in x], [round(c, 3) for c in v], D

# Amorisco & Evans (2011) Table 4: NFW scale radius r0 (pc) at the low and high concentration
AE = {'Carina': (640, 285), 'Draco': (1030, 460), 'Fornax': (1090, 580), 'Leo I': (970, 450), 'Leo II': (730, 340),
      'Sculptor': (950, 440), 'Sextans': (1060, 525), 'Ursa Minor': (970, 470), 'Bootes I': (620, 265),
      'Canes Venatici I': (805, 490), 'Canes Venatici II': (560, 160), 'Coma Berenices': (570, 210), 'Hercules': (500, 250),
      'Leo IV': (300, 70), 'Leo V': (150, 60), 'Segue 1': (920, 130), 'Segue 2': (250, 90), 'Ursa Major I': (1150, 400),
      'Ursa Major II': (730, 180), 'Willman 1': (700, 200), 'Sagittarius': (2250, 1325), 'Bootes II': (3600, 1200)}
# NFW -> Hernquist (Springel, Di Matteo & Hernquist 2005): a = r_s sqrt(2 [ln(1 + c) - c / (1 + c)]), c ~ 20
NFW2H = math.sqrt(2 * (math.log(21) - 20 / 21))

def mw_mass(r):            # the game's Milky Way mass inside r (kpc), spherical approximation (discs + bar as points, NFW halo)
    x = r / 16.74
    return 5.5e10 + 0.65e10 + 1.0e10 + 6.118e11 * (math.log1p(x) - x / (1 + x))
# literature masses that the dispersion-based estimate gets wrong: (mass, inside radius kpc or None = bound mass, reference)
OVERRIDE = {'Sagittarius': (4e8, None, 'bound mass: Vasiliev & Belokurov 2020'),
            'SMC': (2.4e9, 4.0, 'M(<4 kpc): Stanimirovic, Staveley-Smith & Jones 2004')}
LMC_M, LMC_A = 1.38e11, None

objs = []
gcs = list(csv.DictReader(open(f'{LV}/gc_harris.csv'))) + list(csv.DictReader(open(f'{LV}/gc_mw_new.csv')))
seen = set()
for d in gcs:
    if d['key'] in seen or not all(ok(d.get(k)) for k in ['ra', 'dec', 'distance', 'pmra', 'pmdec', 'vlos_systemic']): continue
    seen.add(d['key'])
    rh = f(d, 'rhalf_sph_physical') or f(d, 'rhalf_physical'); lm = f(d, 'mass_stellar')
    if rh is None or lm is None: continue
    x, v, D = helio(d)
    objs.append(dict(name=d['name'], kind='gc', x=x, v=v, m=round(10 ** lm), a=round(rh / 1000, 6),
                     MV=f(d, 'M_V'), feh=f(d, 'metallicity'), age=f(d, 'age'), sigma=f(d, 'vlos_sigma')))

dws = list(csv.DictReader(open(f'{LV}/dwarf_mw.csv')))
full = [d for d in dws if all(ok(d.get(k)) for k in ['ra', 'dec', 'distance', 'pmra', 'pmdec', 'vlos_systemic'])]
# a / R_e for the galaxies in Amorisco & Evans, to use for the others
ratios = []
for d in full:
    if d['name'] in AE:
        Re = (f(d, 'rhalf_sph_physical') or f(d, 'rhalf_physical')) / 1000
        ratios.append(NFW2H * math.sqrt(AE[d['name']][0] * AE[d['name']][1]) / 1000 / Re)
RATIO = statistics.median(ratios)
# Wolf mass vs stellar mass, for the dwarfs without a velocity dispersion
pairs = [(f(d, 'mass_stellar'), f(d, 'mass_dynamical_wolf')) for d in full if ok(d.get('mass_dynamical_wolf')) and d['name'] not in ('LMC', 'SMC')]
Xs, Ys = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
slope, icpt = np.polyfit(Xs, Ys, 1)
full.sort(key=lambda d: d['name'] != 'LMC')
for d in full:
    x, v, D = helio(d)
    Re = (f(d, 'rhalf_sph_physical') or f(d, 'rhalf_physical')) / 1000
    name = d['name']
    if name == 'LMC':
        M, vc, r = 1.38e11, 91.7, 8.7                       # Erkal et al. 2019
        aa = r * (math.sqrt(G * M / r) / vc - 1)            # v^2 = G M r / (r + a)^2
        Mh, rt, src = M, None, 'Erkal+2019'
    else:
        a_src = 'A&E2011' if name in AE else f'median a/Re = {RATIO:.2f}'
        aa = NFW2H * math.sqrt(AE[name][0] * AE[name][1]) / 1000 if name in AE else RATIO * Re
        lw = f(d, 'mass_dynamical_wolf')
        if lw is None: lw = slope * f(d, 'mass_stellar') + icpt; a_src += ', M_1/2 from M*'
        r12 = 4 / 3 * Re
        Mh = 10 ** lw * (r12 + aa) ** 2 / r12 ** 2          # Hernquist M(<r) = M r^2 / (r + a)^2
        dgc = float(d['distance_gc']) if ok(d.get('distance_gc')) else D
        # the tidal radius: in the Milky Way's field at the present distance; for the SMC, in the LMC's
        host_d, host_m = dgc, mw_mass
        if name == 'SMC':
            lmc = [o for o in objs if o['name'] == 'LMC'][0]
            host_d = math.dist(x, lmc['x']); host_m = lambda r: 1.38e11 * r * r / (r + lmc['a']) ** 2
        if name in OVERRIDE:
            Mo, Ro, ref = OVERRIDE[name]
            if Ro: Mh = Mo * (Ro + aa) ** 2 / Ro ** 2
        rt = D
        for _ in range(200):
            m_in = Mh * rt * rt / (rt + aa) ** 2
            if name in OVERRIDE and OVERRIDE[name][1] is None: m_in = OVERRIDE[name][0]   # the bound mass itself is known
            rt = host_d * (m_in / (3 * host_m(host_d))) ** (1 / 3)
        if name in OVERRIDE and OVERRIDE[name][1] is None: Mh = OVERRIDE[name][0] * (rt + aa) ** 2 / rt ** 2
        src = a_src + ('; ' + OVERRIDE[name][2] if name in OVERRIDE else '')
    objs.append(dict(name=name, kind='dwarf', x=x, v=v, M=round(Mh, -3), a=round(aa, 5), rt=round(rt, 4) if rt else None,
                     Re=round(Re, 5), ell=f(d, 'ellipticity'), MV=f(d, 'M_V'), mstar=f(d, 'mass_stellar'), feh=f(d, 'metallicity'),
                     feh_sig=f(d, 'metallicity_spectroscopic_sigma'), sigma=f(d, 'vlos_sigma'), src=src))
# The LMC's stellar disc (for the stars drawn in it): exponential, scale length 1.5 kpc (van der Marel
# 2001: 1.3-1.5), scale height 0.5 kpc; orientation from van der Marel & Kallivayalil (2014): inclination
# 26.2 deg, line of nodes at position angle 154.5 deg (north through east), near side to the north-east;
# it turns clockwise on the sky, so its spin points away from us. Normal (along the spin) in the same
# heliocentric Galactic axes as the positions.
lmc = [o for o in objs if o['name'] == 'LMC'][0]
dl = [d for d in full if d['name'] == 'LMC'][0]
ra, dec = math.radians(f(dl, 'ra')), math.radians(f(dl, 'dec'))
s_ = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])   # line of sight (away)
e_ = np.array([-math.sin(ra), math.cos(ra), 0.0])                                              # east
n_ = np.cross(s_, e_)                                                                          # north
inc, th = math.radians(26.2), math.radians(154.5)
l_ = math.cos(th) * n_ + math.sin(th) * e_                       # line of nodes
q_ = math.cos(th - math.pi / 2) * n_ + math.sin(th - math.pi / 2) * e_   # towards the near side (PA 64.5)
inplane = math.cos(inc) * q_ - math.sin(inc) * s_                 # in the disc: the near side is closer to us
nrm = np.cross(l_, inplane); nrm /= np.linalg.norm(nrm)
if nrm @ s_ < 0: nrm = -nrm                                       # clockwise on the sky: spin away from us
assert abs(math.degrees(math.acos(nrm @ s_)) - 26.2) < 1e-6
lmc['disc'] = dict(n=[round(c, 6) for c in A_G @ nrm], Rd=1.5, hz=0.5, sig=[25, 20, 20],
                   src='van der Marel & Kallivayalil 2014 (i, PA); van der Marel 2001 (scale length)')
print('LMC disc normal (helio Galactic):', lmc['disc']['n'])
json.dump(objs, open(OUT, 'w'), separators=(',', ':'))
print(len([o for o in objs if o['kind'] == 'gc']), 'clusters,', len([o for o in objs if o['kind'] == 'dwarf']), 'dwarfs; a/Re median', round(RATIO, 2),
      '; log M1/2 =', round(slope, 2), 'log M* +', round(icpt, 2))
for o in objs:
    if o['name'] in ('LMC', 'SMC', 'Sagittarius', 'Fornax', 'Draco', 'Sculptor', 'Segue 1', 'NGC 5139', 'NGC 104', 'Leo I'):
        print(o['name'], {k: o[k] for k in ('x', 'v', 'M', 'm', 'a', 'rt', 'src') if k in o})
