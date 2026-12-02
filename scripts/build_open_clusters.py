"""v155: the open clusters (68, chosen by hand) for the game: data/open_clusters.json, embedded in docs/index.html as part of SAT_DATA
(kind 'oc'), and their bright members among the game's stars (STAR_DATA), cross-matched.

Each cluster: [catalogue name, common name or None, RA, Dec (deg, ICRS), distance (pc), pmRA*, pmDec (mas/yr), radial velocity (km/s),
log10 age (yr), present mass (Msun), r50 (pc; the projected radius holding half its members, used as the Plummer scale), [Fe/H],
flags]. Flags: 'rv?' radial velocity poorly known; 'pm-rot' no Gaia proper motion (hidden behind dust): the transverse velocity is a
circular orbit's (225 km/s, the Galaxy's rotation there); 'gc-rel' near the Galactic centre: the transverse velocity is given relative
to Sgr A* (km/s along +l, +b) in place of pmRA/pmDec.

SOURCES. Hunt & Reffert (2024) for every cluster in their catalogue (HR24 below: read through VizieR in the v155 session), except
the ages and masses of five young massive clusters their isochrone fit cannot handle (LIT_AGE_MASS). The rows of OC are the session's
first compilation (kept for the clusters not in HR24, and for [Fe/H], which HR24 does not give; radial velocities where HR24's rest on
fewer than 5 stars). That compilation: the values are a compilation from the literature as recalled in the v155 session (Cantat-Gaudin et al. 2018, 2020 and Hunt &
Reffert 2023, 2024 for positions, motions, distances, ages and radii, all Gaia; masses from Hunt & Reffert 2024 where remembered, else
the literature; the clusters Gaia cannot see from the papers named below). The session could not reach VizieR or Zenodo to read the
Hunt & Reffert tables themselves, so every number here is approximate (distances and motions to a few per cent, ages to ~0.2 dex,
masses to a factor of ~2) and should be replaced from J/A+A/673/A114 and J/A+A/686/A42 when a session can reach them (roadmap).
  Westerlund 1: Beasor & Davies 2021 (4.1 kpc), Andersen et al. 2017 (mass), Clark et al. 2005 (age 5 Myr).
  Westerlund 2: Zeidler et al. 2015, 2017 (4.2 kpc, 3.6e4 Msun, 1-2 Myr).
  NGC 3603: Drew et al. 2019 (7 kpc), Harayama et al. 2008 (1.3e4 Msun).  Trumpler 14, 16: Sana et al. 2010; Gaia (2.35 kpc).
  RSGC1: Davies et al. 2008 (6.6 kpc, 123 km/s, 12 Myr, 3e4 Msun).  Stephenson 2: Davies et al. 2007 (5.8 kpc, 109 km/s, 17 Myr, 4e4 Msun).
  Arches: Figer et al. 2002 (95 km/s), Clarkson et al. 2012 (172 km/s along the plane relative to the field, 1.5-2e4 Msun, 2.5 Myr).
  Quintuplet: Stolte et al. 2014 (102 km/s; 132 km/s relative to the field; 4.8 Myr), Figer et al. 1999 (1e4 Msun).
  NGC 6791, NGC 188, Berkeley 17: Platais et al. 2011, Chumak et al. 2010, Krusberg & Chaboyer 2006; Gaia.
Usage: python3 build_open_clusters.py <docs/index.html> <out.json>"""
import sys, json, math, re
import numpy as np
K = 4.740470446
A_G = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
                [ 0.4941094278755837, -0.4448296299600112,  0.7469822444972189],
                [-0.8676661490190047, -0.1980763734312015,  0.4559837761750669]])
SUN_R, SUN_Z, U0, V0, W0, VC_SUN = 8.2, 0.0208, 11.1, 12.24, 7.25, 233.0   # (the game's Sun; its circular speed ~233 km/s)
OC = [
 # --- nearby (within ~400 pc)
 ['Melotte 25', 'Hyades', 66.73, 15.87, 47.5, 101.0, -28.5, 39.4, 8.81, 300, 3.5, 0.15, ''],
 ['Melotte 111', 'Coma Star Cluster', 186.0, 26.0, 85.9, -12.1, -9.0, -0.5, 8.85, 110, 3.8, 0.0, ''],
 ['Melotte 22', 'Pleiades', 56.65, 24.10, 135.8, 20.0, -45.5, 5.7, 8.10, 800, 3.0, 0.0, ''],
 ['IC 2391', 'o Velorum Cluster', 130.13, -53.03, 151, -24.9, 23.3, 14.7, 7.70, 160, 2.2, -0.01, ''],
 ['IC 2602', 'Southern Pleiades', 160.61, -64.42, 151, -17.6, 10.7, 17.5, 7.60, 170, 2.4, 0.0, ''],
 ['Melotte 20', 'Alpha Persei Cluster', 52.5, 49.0, 175, 22.9, -25.5, -0.5, 7.90, 450, 4.5, 0.10, ''],
 ['NGC 2632', 'Praesepe', 130.05, 19.62, 186, -36.1, -12.9, 35.0, 8.85, 600, 3.9, 0.16, ''],
 ['Blanco 1', None, 0.95, -29.95, 237, 18.7, 2.6, 5.8, 8.00, 250, 3.0, 0.04, ''],
 ['IC 4665', None, 266.55, 5.62, 347, -0.9, -8.5, -13.6, 7.55, 150, 2.8, 0.0, ''],
 ['NGC 2451A', None, 115.6, -37.9, 192, -21.1, 15.3, 22.7, 7.70, 120, 2.5, 0.0, ''],
 ['Stock 2', None, 33.8, 59.5, 373, 16.0, -13.7, 8.0, 8.60, 1500, 4.5, -0.07, ''],
 ['NGC 6475', 'Ptolemy Cluster', 268.45, -34.84, 279, 3.1, -5.3, -14.8, 8.35, 600, 3.0, 0.02, ''],
 ['NGC 7092', None, 322.9, 48.4, 300, -7.4, -19.7, -14.5, 8.48, 250, 3.0, 0.0, ''],
 ['NGC 2516', 'Southern Beehive', 119.53, -60.80, 409, -4.7, 11.2, 23.8, 8.08, 1500, 3.5, 0.0, ''],
 ['Ruprecht 147', None, 289.1, -16.3, 305, -1.0, -26.7, 41.8, 9.43, 300, 4.5, 0.10, ''],
 ['NGC 2232', None, 96.9, -4.75, 320, -4.7, -1.8, 25.5, 7.40, 150, 2.5, 0.0, ''],
 ['IC 348', None, 56.13, 32.16, 315, 4.5, -6.5, 15.4, 6.50, 250, 1.0, 0.0, ''],
 ['Collinder 135', None, 109.3, -36.8, 300, -10.1, 6.2, 16.0, 7.60, 150, 3.0, 0.0, 'rv?'],
 ['Mamajek 1', 'Eta Chamaeleontis Cluster', 130.4, -79.0, 94, -29.3, 27.0, 14.0, 6.90, 20, 0.5, 0.0, 'rv?'],
 ['NGC 2547', None, 122.53, -49.2, 387, -8.6, 4.3, 12.8, 7.55, 400, 2.5, 0.0, ''],
 ['NGC 6633', None, 276.85, 6.62, 390, 1.2, -1.8, -28.8, 8.78, 300, 2.5, -0.08, ''],
 # --- Messier clusters (and others famous)
 ['NGC 6405', 'Butterfly Cluster', 265.07, -32.25, 460, -1.3, -5.8, -8.3, 7.90, 400, 2.5, 0.0, ''],
 ['NGC 6705', 'Wild Duck Cluster', 282.77, -6.27, 1890, -1.57, -4.14, 34.9, 8.48, 5000, 2.6, 0.10, ''],
 ['NGC 6611', None, 274.7, -13.79, 1700, 0.1, -1.6, 10.0, 6.30, 8000, 2.0, 0.0, 'rv?'],
 ['NGC 6531', None, 271.07, -22.5, 1230, 0.5, -1.8, -0.5, 7.00, 600, 1.8, 0.0, 'rv?'],
 ['NGC 6494', None, 269.24, -19.02, 680, 1.2, -1.7, -7.7, 8.35, 800, 4.0, 0.0, ''],
 ['IC 4725', None, 277.94, -19.11, 640, -1.7, -6.1, 3.6, 7.95, 600, 3.0, 0.0, ''],
 ['NGC 6694', None, 281.32, -9.38, 1600, -0.2, -2.0, 18.0, 7.95, 600, 2.0, 0.0, 'rv?'],
 ['NGC 6913', None, 305.97, 38.49, 1700, -3.4, -7.0, -17.0, 7.00, 400, 1.5, 0.0, 'rv?'],
 ['NGC 1039', None, 40.53, 42.76, 510, 0.7, -5.7, -8.0, 8.35, 400, 3.0, 0.0, ''],
 ['NGC 2168', None, 92.27, 24.33, 860, 2.3, -2.9, -8.2, 8.18, 1600, 4.0, -0.1, ''],
 ['NGC 1960', None, 84.08, 34.14, 1150, -0.1, -3.4, -1.0, 7.40, 400, 2.0, 0.0, 'rv?'],
 ['NGC 2099', None, 88.07, 32.55, 1390, 1.9, -5.6, 8.3, 8.70, 2000, 3.5, 0.05, ''],
 ['NGC 1912', None, 82.17, 35.82, 1100, 1.6, -4.4, -1.5, 8.40, 900, 3.0, 0.0, 'rv?'],
 ['NGC 2287', None, 101.5, -20.74, 700, -4.3, -1.4, 23.0, 8.30, 700, 3.0, 0.0, ''],
 ['NGC 2437', None, 115.44, -14.84, 1500, -3.8, 0.4, 41.0, 8.40, 2000, 4.0, 0.0, ''],
 ['NGC 2422', None, 114.15, -14.49, 480, -7.0, 1.0, 30.0, 8.08, 400, 2.5, 0.0, 'rv?'],
 ['NGC 2548', None, 123.41, -5.73, 770, -1.3, 1.0, 8.6, 8.60, 700, 3.5, 0.0, ''],
 ['NGC 2323', None, 105.69, -8.37, 1000, -0.8, -0.6, 8.0, 8.18, 900, 2.8, 0.0, 'rv?'],
 ['NGC 7654', None, 351.2, 61.59, 1500, -1.8, -1.1, -33.0, 7.85, 1500, 2.5, 0.0, 'rv?'],
 ['NGC 2682', None, 132.85, 11.81, 860, -10.97, -2.94, 33.6, 9.60, 1400, 2.8, 0.0, ''],
 ['NGC 2447', None, 116.14, -23.85, 1040, -3.8, 5.1, 22.0, 8.60, 700, 2.5, 0.0, 'rv?'],
 ['NGC 581', None, 23.34, 60.66, 2900, -1.4, -0.6, -40.0, 7.40, 800, 1.6, 0.0, 'rv?'],
 ['NGC 3532', 'Wishing Well Cluster', 166.41, -58.71, 484, -10.4, 5.2, 5.4, 8.60, 1500, 4.0, 0.0, ''],
 ['NGC 7789', "Caroline's Rose", 359.33, 56.73, 2100, -0.93, -1.97, -54.6, 9.20, 4500, 4.5, 0.03, ''],
 ['IC 4756', None, 279.69, 5.43, 475, 1.3, -4.9, -25.2, 9.00, 500, 4.0, 0.0, ''],
 ['NGC 752', None, 29.2, 37.79, 440, 9.8, -11.7, 5.0, 9.17, 400, 3.5, -0.03, ''],
 ['NGC 2264', 'Christmas Tree Cluster', 100.24, 9.88, 720, -1.7, -3.7, 20.0, 6.50, 1000, 2.0, 0.0, 'rv?'],
 ['NGC 2244', None, 97.98, 4.94, 1500, -1.7, 0.2, 26.0, 6.30, 1500, 2.0, 0.0, 'rv?'],
 ['NGC 6530', None, 271.1, -24.36, 1300, 1.3, -2.0, 0.0, 6.30, 2000, 2.0, 0.0, 'rv?'],
 ['NGC 6231', None, 253.54, -41.83, 1590, -0.55, -2.2, -28.0, 6.60, 2600, 1.5, 0.0, ''],
 ['NGC 3766', 'Pearl Cluster', 174.06, -61.61, 1900, -6.7, 1.0, -15.0, 7.40, 2000, 2.0, 0.0, 'rv?'],
 ['NGC 457', 'Owl Cluster', 19.88, 58.29, 2900, -1.7, -0.55, -35.0, 7.40, 1000, 2.0, 0.0, 'rv?'],
 # --- iconic ones
 ['NGC 869', 'h Persei', 34.74, 57.13, 2280, -0.7, -1.1, -43.0, 7.15, 5000, 3.0, 0.0, ''],
 ['NGC 884', 'Chi Persei', 35.6, 57.15, 2350, -0.6, -1.1, -42.0, 7.15, 4000, 3.0, 0.0, ''],
 ['NGC 4755', 'Jewel Box', 193.4, -60.37, 1950, -5.8, -1.0, -20.0, 7.15, 2000, 1.5, 0.0, 'rv?'],
 ['Westerlund 1', None, 251.77, -45.85, 4100, -2.246, -3.728, -40.0, 6.70, 50000, 1.1, 0.0, 'rv?'],   # (v156: pm the median of 140 Gaia DR3 members)
 ['Westerlund 2', None, 156.0, -57.76, 4200, -5.2, 2.9, 0.0, 6.30, 36000, 1.0, 0.0, 'rv?'],
 ['NGC 3603', None, 168.79, -61.26, 7000, -5.6, 2.1, 0.0, 6.20, 13000, 0.7, 0.0, 'rv?'],
 ['Trumpler 14', None, 160.98, -59.55, 2350, -6.5, 2.1, -8.0, 6.00, 4300, 0.8, 0.0, 'rv?'],
 ['Trumpler 16', None, 161.17, -59.72, 2300, -6.95, 2.6, -8.0, 6.50, 2000, 2.0, 0.0, 'rv?'],
 ['RSGC1', None, 279.48, -6.88, 6600, 0, 0, 123.0, 7.08, 30000, 1.5, 0.0, 'pm-rot'],
 ['Stephenson 2', None, 279.77, -6.03, 5800, 0, 0, 109.0, 7.23, 40000, 2.5, 0.0, 'pm-rot'],
 ['Arches', None, 266.46, -28.82, 8150, 172, 0, 95.0, 6.40, 15000, 0.4, 0.0, 'gc-rel'],
 ['Quintuplet', None, 266.56, -28.83, 8150, 132, 0, 102.0, 6.68, 10000, 0.6, 0.0, 'gc-rel'],
 ['NGC 6791', None, 290.22, 37.77, 4100, -0.42, -2.27, -47.2, 9.90, 5000, 4.0, 0.30, ''],
 ['NGC 188', None, 12.11, 85.24, 1850, -2.31, -0.96, -41.6, 9.85, 2300, 4.5, 0.0, ''],
 ['Berkeley 17', None, 80.13, 30.57, 3100, 2.6, -0.3, -73.7, 9.93, 2000, 3.0, -0.10, ''],
]

# Hunt & Reffert (2024, A&A 686, A42; J/A+A/686/A42/clusters), read through VizieR in the v155 session (rounded): name ->
# (RA, Dec, r50 pc, pmRA*, pmDec, dist50 pc, RV, s_RV, n_RV, logAge50, A_V, MassTot, CMD class (0-1: how well its age fits)).
# NGC 7092 is their Theia_517; Westerlund 1, RSGC1, Stephenson 2, the Arches and the Quintuplet are not in it (from the literature).
HR24 = {
 'Berkeley 17': (80.14147, 30.57427, 3.561, 2.5366, -0.3420, 2949.8, -73.40, 4.14, 23, 9.519, 1.744, 4644, 0.72),
 'Blanco 1': (0.91498, -30.01062, 2.391, 18.7245, 2.5926, 234.39, 4.22, 12.63, 106, 8.239, 0.057, 529, 1.00),
 'Collinder 135': (109.40554, -36.92088, 3.470, -10.0779, 6.2302, 295.87, 13.17, 9.26, 66, 7.475, 0.107, 128, 0.99),
 'IC 348': (56.13726, 32.17713, 0.926, 4.4230, -6.3430, 312.96, 11.68, 24.36, 57, 6.778, 2.545, 192, 0.42),
 'IC 2391': (130.26015, -53.04170, 1.842, -24.7970, 23.2672, 150.19, 13.46, 11.58, 90, 7.437, 0.091, 204, 1.00),
 'IC 2602': (160.97308, -64.39324, 2.948, -17.7750, 10.6692, 150.55, 15.93, 20.07, 123, 7.415, 0.114, 344, 1.00),
 'IC 4665': (266.53244, 5.63474, 3.059, -0.8809, -8.5324, 343.35, -17.29, 20.15, 67, 7.515, 0.559, 279, 0.99),
 'IC 4725': (277.94249, -19.13084, 3.042, -1.6916, -6.1655, 644.94, 2.02, 19.19, 218, 7.982, 1.361, 2276, 1.00),
 'IC 4756': (279.62747, 5.43709, 3.463, 1.2843, -4.9682, 466.75, -24.88, 9.88, 221, 8.923, 0.360, 1074, 0.99),
 'Mamajek 1': (130.56421, -78.97288, 0.392, -30.1862, 26.7556, 98.23, 16.39, 2.35, 13, 6.649, 0.344, 12, 1.00),
 'Melotte 20': (51.33194, 49.11866, 4.211, 22.9182, -25.4626, 173.58, -0.87, 18.56, 220, 7.745, 0.242, 503, 1.00),
 'Melotte 22': (56.67978, 24.10845, 2.696, 19.9552, -45.4567, 134.84, 5.34, 21.89, 398, 8.085, 0.102, 985, 1.00),
 'Melotte 25': (66.70865, 16.08080, 3.473, 104.1355, -28.7323, 47.19, 39.26, 6.66, 252, 8.761, 0.165, 409, 1.00),
 'Melotte 111': (186.01720, 26.42267, 3.739, -12.1546, -8.8553, 85.25, -0.17, 4.66, 73, 8.816, 0.071, 116, 0.99),
 'NGC 188': (11.83723, 85.25146, 3.201, -2.3181, -1.0147, 1821.86, -41.13, 4.83, 65, 9.420, 0.229, 3674, 1.00),
 'NGC 457': (19.89252, 58.27566, 3.122, -1.5918, -0.7327, 2799.80, -41.49, 32.98, 4, 7.357, 1.454, 5475, 1.00),
 'NGC 581': (23.35995, 60.65581, 2.609, -1.3942, -0.5983, 2526.62, -38.14, 6.23, 2, 7.671, 1.290, 1262, 1.00),
 'NGC 752': (29.16007, 37.79272, 3.014, 9.7718, -11.8240, 433.64, 5.71, 10.26, 135, 9.152, 0.066, 520, 0.99),
 'NGC 869': (34.76551, 57.14011, 2.966, -0.6544, -1.1433, 2279.62, -67.64, 25.53, 6, 7.260, 1.577, 2402, 1.00),
 'NGC 884': (35.51933, 57.14091, 2.348, -0.6139, -1.1423, 2293.15, -43.90, 2.28, 2, 7.257, 1.579, 1656, 1.00),
 'NGC 1039': (40.54818, 42.72208, 2.598, 0.6521, -5.7909, 489.73, -7.08, 10.62, 228, 8.087, 0.143, 1390, 1.00),
 'NGC 1912': (82.16674, 35.82082, 3.523, 1.5452, -4.4300, 1085.46, -3.66, 18.83, 160, 8.431, 0.729, 3562, 1.00),
 'NGC 1960': (84.08532, 34.13423, 1.373, -0.2180, -3.4136, 1124.82, -5.13, 21.08, 45, 7.426, 0.794, 1331, 1.00),
 'NGC 2099': (88.08008, 32.54084, 2.820, 1.8805, -5.6236, 1401.57, 6.78, 24.36, 205, 8.686, 0.618, 8726, 1.00),
 'NGC 2168': (92.28381, 24.32622, 3.372, 2.2528, -2.8950, 838.53, -9.30, 19.53, 356, 8.209, 0.593, 4204, 1.00),
 'NGC 2232': (96.97754, -4.77170, 2.914, -4.7168, -1.7699, 318.04, 22.77, 10.09, 64, 7.123, 0.135, 186, 1.00),
 'NGC 2244': (97.98530, 4.92671, 2.577, -1.7368, 0.2527, 1415.24, 31.88, 38.06, 21, 6.614, 1.631, 1388, 0.88),
 'NGC 2264': (100.22707, 9.87544, 1.471, -1.6172, -3.6445, 700.38, 21.13, 46.10, 36, 6.695, 0.647, 303, 0.67),
 'NGC 2287': (101.49514, -20.70305, 3.323, -4.3687, -1.3620, 715.06, 22.95, 5.10, 256, 8.189, 0.086, 1681, 1.00),
 'NGC 2323': (105.70454, -8.35468, 2.880, -0.7166, -0.6024, 956.50, 5.08, 17.69, 190, 8.158, 0.583, 1789, 1.00),
 'NGC 2422': (114.16909, -14.49265, 2.072, -7.0690, 1.0423, 468.27, 34.31, 9.40, 197, 8.036, 0.159, 1375, 1.00),
 'NGC 2437': (115.45979, -14.83354, 4.753, -3.8714, 0.4069, 1554.54, 44.67, 25.44, 162, 8.635, 0.272, 7942, 1.00),
 'NGC 2447': (116.13458, -23.84885, 2.630, -3.5596, 5.0858, 970.91, 22.25, 7.06, 234, 8.869, 0.067, 2493, 1.00),
 'NGC 2516': (119.52150, -60.79290, 3.167, -4.6336, 11.2257, 407.09, 23.07, 7.20, 513, 8.098, 0.205, 3639, 0.99),
 'NGC 2547': (122.53348, -49.19467, 2.128, -8.5678, 4.3306, 382.38, 9.71, 17.47, 104, 7.337, 0.120, 530, 1.00),
 'NGC 2548': (123.45482, -5.76968, 4.366, -1.2938, 1.0373, 747.08, 8.03, 8.31, 205, 8.579, 0.096, 1531, 1.00),
 'NGC 2632': (130.08810, 19.66587, 3.244, -35.9435, -12.9030, 183.49, 33.94, 11.21, 348, 8.539, 0.159, 1012, 1.00),
 'NGC 2682': (132.84984, 11.81745, 2.484, -10.9652, -2.9057, 837.27, 33.77, 4.97, 387, 9.227, 0.102, 2762, 0.98),
 'NGC 3532': (166.39354, -58.69379, 3.307, -10.4024, 5.2286, 471.88, 4.62, 8.24, 826, 8.376, 0.120, 4889, 1.00),
 'NGC 3603': (168.78983, -61.26088, 3.783, -5.6118, 1.9882, 6775.23, -24.62, 37.28, 5, 6.850, 4.649, 8584, 0.04),
 'NGC 3766': (174.07144, -61.60585, 3.082, -6.7334, 0.9853, 1939.02, -22.50, 24.01, 26, 7.623, 0.610, 3522, 1.00),
 'NGC 4755': (193.41377, -60.37098, 2.107, -4.6966, -1.0708, 1978.42, -11.72, 23.13, 10, 7.370, 1.090, 3926, 1.00),
 'NGC 6231': (253.57099, -41.83645, 2.198, -0.5758, -2.1837, 1553.38, -30.80, 31.90, 57, 6.640, 1.535, 4210, 0.98),
 'NGC 6405': (265.06725, -32.22806, 1.946, -1.3684, -5.8471, 451.87, -10.53, 18.52, 215, 7.719, 0.375, 1532, 1.00),
 'NGC 6475': (268.47606, -34.82833, 3.254, 3.0800, -5.3659, 275.99, -14.55, 8.71, 387, 8.232, 0.208, 2393, 1.00),
 'NGC 6494': (269.23196, -18.99912, 3.561, 0.3141, -1.8245, 713.41, -10.87, 18.25, 317, 8.354, 1.130, 4104, 1.00),
 'NGC 6530': (271.10189, -24.37048, 1.689, 1.3332, -2.0584, 1229.50, 5.96, 47.04, 56, 6.592, 1.476, 2336, 0.43),
 'NGC 6531': (271.04222, -22.49965, 1.624, 0.5381, -1.4642, 1201.83, -5.19, 31.96, 29, 6.735, 0.800, 913, 1.00),
 'NGC 6611': (274.67527, -13.78959, 2.164, 0.2279, -1.6079, 1698.45, 20.11, 48.62, 25, 6.798, 2.508, 3549, 0.14),
 'NGC 6633': (276.80548, 6.55920, 3.143, 1.2041, -1.8037, 389.53, -27.90, 10.23, 188, 8.674, 0.387, 645, 1.00),
 'NGC 6694': (281.31922, -9.38617, 2.716, 0.1435, -1.4250, 1835.45, -2.88, 18.61, 13, 8.130, 1.769, 2645, 1.00),
 'NGC 6705': (282.76599, -6.27525, 2.460, -1.5355, -4.1655, 2233.07, 35.65, 18.08, 65, 8.119, 1.315, 13330, 1.00),
 'NGC 6791': (290.21996, 37.77428, 4.095, -0.4212, -2.2769, 4189.43, -49.79, 19.67, 81, 9.580, 0.654, 19521, 0.86),
 'NGC 6913': (305.95532, 38.49890, 1.645, -3.4064, -5.8101, 1708.85, -44.04, 32.54, 3, 6.804, 2.861, 455, 0.85),
 'NGC 7092': (322.83051, 48.34913, 4.919, -7.4004, -19.7040, 295.87, -5.36, 5.83, 87, 8.102, 0.065, 500, 1.00),
 'NGC 7654': (351.18995, 61.59926, 2.695, -1.8953, -1.1906, 1570.82, -23.91, 33.86, 27, 7.925, 1.950, 5581, 1.00),
 'NGC 7789': (359.32862, 56.72375, 4.538, -0.9140, -1.9524, 1968.52, -53.87, 20.29, 523, 9.195, 0.779, 17849, 1.00),
 'NGC 2451A': (115.97067, -38.24075, 3.146, -20.9872, 15.3272, 190.08, 25.25, 31.91, 86, 7.416, 0.044, 221, 0.99),
 'Ruprecht 147': (289.14078, -16.26885, 3.408, -0.9493, -26.6723, 302.69, 43.45, 14.08, 126, 8.949, 0.313, 229, 0.93),
 'Stock 2': (33.85004, 59.57701, 4.302, 15.8289, -13.7130, 370.25, 8.17, 7.59, 495, 8.463, 0.900, 3764, 0.99),
 'Trumpler 14': (160.98540, -59.55184, 1.358, -6.5203, 2.0366, 2389.84, -2.45, 44.59, 7, 6.678, 1.744, 892, 0.94),
 'Trumpler 16': (161.26454, -59.69697, 2.495, -6.9081, 2.6064, 2296.98, -2.88, 50.16, 14, 6.794, 1.673, 1796, 0.44),
 'Westerlund 2': (156.00348, -57.75557, 0.905, -5.3523, 2.8794, 4532.72, None, None, 0, 7.880, 4.518, 2466, 0.02),
}
# where Hunt & Reffert's fit is poor or Gaia sees only part of a young massive cluster, the literature's (age, mass) instead
LIT_AGE_MASS = {'Westerlund 2': (6.30, 36000, 'Zeidler et al. 2015, 2017'), 'NGC 3603': (6.20, 13000, 'Harayama et al. 2008'),
                'NGC 6611': (6.30, 8000, 'Bonatto et al. 2006 (approx.)'), 'Trumpler 14': (6.00, 4300, 'Sana et al. 2010'),
                'Trumpler 16': (6.50, 2000, 'literature (approx.)')}
MESSIER = {'NGC 6405': 6, 'NGC 6705': 11, 'NGC 6611': 16, 'NGC 6531': 21, 'NGC 6494': 23, 'IC 4725': 25, 'NGC 6694': 26, 'NGC 6913': 29,
           'NGC 1039': 34, 'NGC 2168': 35, 'NGC 1960': 36, 'NGC 2099': 37, 'NGC 1912': 38, 'NGC 2287': 41, 'NGC 2437': 46, 'NGC 2422': 47,
           'NGC 2548': 48, 'NGC 2323': 50, 'NGC 7654': 52, 'NGC 2682': 67, 'NGC 2447': 93, 'NGC 581': 103, 'NGC 6475': 7, 'NGC 7092': 39,
           'Melotte 22': 45, 'NGC 2632': 44}
ALSO = {'Melotte 25': ['Collinder 50', 'Caldwell 41'], 'Melotte 22': ['M45', 'Seven Sisters', 'Subaru'], 'NGC 2632': ['M44', 'Beehive Cluster'],
        'IC 2602': ['Theta Carinae Cluster', 'Caldwell 102'], 'Melotte 20': ['Collinder 39'], 'NGC 869': ['Double Cluster', 'Caldwell 14'],
        'NGC 884': ['Double Cluster', 'Caldwell 14'], 'NGC 4755': ['Kappa Crucis Cluster', 'Caldwell 94'], 'Stephenson 2': ['RSGC2'],
        'NGC 6611': ['Eagle Nebula', 'Eagle Cluster'], 'NGC 6530': ['Lagoon Nebula'], 'NGC 2244': ['Rosette Nebula'], 'NGC 2264': ['Cone Nebula cluster'],
        'NGC 2516': ['Caldwell 96'], 'IC 2391': ['Caldwell 85'], 'NGC 3532': ['Caldwell 91'], 'NGC 6231': ['Caldwell 76'], 'NGC 3766': ['Caldwell 97'],
        'NGC 457': ['ET Cluster', 'Caldwell 13'], 'NGC 752': ['Caldwell 28'], 'NGC 7789': ['White Rose Cluster'], 'Mamajek 1': ['eta Cha'],
        'Melotte 111': ['Coma Berenices Cluster'], 'NGC 2451A': ['NGC 2451'], 'Arches': ['Arches Cluster'], 'Quintuplet': ['Quintuplet Cluster'],
        'IC 4665': ['Summer Beehive'], 'NGC 6405': ['M6'], 'NGC 6475': ['M7']}

def disp(name, common):
    """the name shown: the common name with the catalogue number in brackets (a Messier number if it has one: "Pleiades (M45)");
    a Messier cluster without one as its M-number with its NGC number ("M35 (NGC 2168)"); else None (the catalogue name alone)"""
    m = MESSIER.get(name)
    if common: return '%s (%s)' % (common, 'M%d' % m if m else name)
    if m: return 'M%d (%s)' % (m, name)
    return None

def helio(ra, dec, D, pa, pd, vr):
    ra, dec = math.radians(ra), math.radians(dec)
    r = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
    ea = np.array([-math.sin(ra), math.cos(ra), 0.0]); ed = np.array([-math.sin(dec) * math.cos(ra), -math.sin(dec) * math.sin(ra), math.cos(dec)])
    return A_G @ (D * r), A_G @ (vr * r + K * D * (pa * ea + pd * ed)), A_G @ r

# ---------------------------------------------------------------------------------------------------------------------------------
# (v156) Velocities and distances by a Bayesian estimate: the maximum of the posterior (MAP) of each cluster's distance D and 3D
# velocity v, given
#   - the measurements with their errors (likelihood): the radial velocity (HR24's e_RV = s_RV/sqrt(n_RV), with a jitter of 10 km/s
#     per star for clusters under 100 Myr (OB binaries; 2 km/s otherwise) over sqrt(n_RV), and 0.5 km/s for the zero points), the proper
#     motions (e_pmRA, e_pmDE with 0.02 mas/yr of Gaia's systematics added), the parallax (from HR24's dist16-dist84, with 0.015 mas of
#     Gaia's systematics added: Maiz Apellaniz et al. 2021 find ~0.010-0.015 mas between neighbouring sources), or for the clusters not
#     in HR24 the literature's (LIT_ERR: log-normal distances);
#   - a prior on the velocity: relative to circular rotation where the cluster is (the game's axisymmetric potential: v_c(R) from
#     data/vcirc_game.json, less an asymmetric drift sigma_R^2 / 80 km/s), Gaussian in (R, phi, z) with dispersions growing with age:
#     Aumer & Binney (2009), sigma = v10 ((tau + tau1) / (10 Gyr + tau1))^beta (U: 41.9 km/s, 0.001 Gyr, 0.307; V: 28.8, 0.715, 0.430;
#     W: 23.4, 0.001, 0.445), with floors of (8, 6, 4) km/s as open clusters show at the youngest ages (Tarricq et al. 2021). Within
#     5 kpc of the centre (the bar's region: RSGC1, Stephenson 2, Westerlund 1) the dispersions are 2.5 times as large; and a prior on
#     the distance, p(D) ~ D^2 (uniform in space).
# For a given D the posterior is Gaussian in v (closed form); D by a 1D search of the joint posterior (the transverse velocity scales
# with it). The Arches and the Quintuplet (relative to Sgr A*, in the nuclear disc) are left as they are.
VC = np.array(json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'data', 'vcirc_game.json'))))
def vcirc(R): return float(np.interp(R, VC[:, 0], VC[:, 1]))
V_SUN = np.array([U0, VC_SUN + V0, W0])         # the Sun's velocity, Galactocentric (X to the centre)
def avr(tau_gyr):
    f = lambda v10, t1, b: v10 * ((tau_gyr + t1) / (10 + t1)) ** b
    return np.array([max(f(41.899, 0.001, 0.307), 8.0), max(f(28.823, 0.715, 0.430), 6.0), max(f(23.381, 0.001, 0.445), 4.0)])
# literature errors for the clusters not in HR24: (pm error mas/yr or None (no proper motion), RV error km/s, sigma of ln D)
LIT_ERR = {'Westerlund 1': (0.03, 10.0, 0.20, 'pm: the median of 140 Gaia DR3 members within 1.5 arcmin (reddened, BP-RP > 3.8, RUWE < 1.4; read through VizieR in the v156 session), 0.02 mas/yr each way, with Gaia systematics; RV: the spread of published systemic values (Cottaar et al. 2012; Ritchie et al. 2009); distance 2.6-5 kpc (Beasor & Davies 2021; Negueruela et al. 2022)'),
           'RSGC1': (None, 2.0, 0.14, 'RV and kinematic distance: Davies et al. 2008'),
           'Stephenson 2': (None, 1.0, 0.20, 'RV and kinematic distance: Davies et al. 2007')}
HR24E = {}
for l in open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'data', 'hr24_errors.tsv')):
    if l.startswith('#') or not l.strip(): continue
    c = l.rstrip('\n').split('\t'); nm = 'NGC 7092' if c[0] == 'Theia_517' else c[0].replace('_', ' ')
    f = lambda x: float(x) if x.strip() else None
    HR24E[nm] = dict(epa=f(c[1]), epd=f(c[2]), d16=f(c[3]), d50=f(c[4]), d84=f(c[5]), rv=f(c[6]), srv=f(c[7]), erv=f(c[8]), nrv=int(c[9]), la16=f(c[10]), la50=f(c[11]), la84=f(c[12]))
def gal_axes(x):
    p = np.array([x[0] - SUN_R, x[1], x[2] + SUN_Z]); R = math.hypot(p[0], p[1])
    eR = np.array([p[0], p[1], 0]) / R; ephi = np.array([p[1], -p[0], 0]) / R; return R, eR, ephi, np.array([0, 0, 1.0])
def map_estimate(ra, dec, pa, pd, rv, plx_or_lnD, lage, epa, epd, erv):
    """the MAP (D kpc, heliocentric velocity) and the measured one; plx_or_lnD: ('plx', plx0, sig) or ('lnD', lnD0, sig)"""
    tau = 10 ** lage / 1e9; S0 = avr(tau)
    ra_, dec_ = math.radians(ra), math.radians(dec)
    n = A_G @ np.array([math.cos(dec_) * math.cos(ra_), math.cos(dec_) * math.sin(ra_), math.sin(dec_)])
    ea = A_G @ np.array([-math.sin(ra_), math.cos(ra_), 0.0]); ed = A_G @ np.array([-math.sin(dec_) * math.cos(ra_), -math.sin(dec_) * math.sin(ra_), math.cos(dec_)])
    def solve(D):
        x = D * n; R, eR, ephi, ez = gal_axes(x)
        S = S0 * (2.5 if R < 5 else 1.0); B = np.array([eR, ephi, ez])          # rows: the prior's axes
        mean_g = (vcirc(R) - S[0] ** 2 / 80) * ephi; m = mean_g - V_SUN          # the prior mean, heliocentric
        Pinv = B.T @ np.diag(1 / S ** 2) @ B
        rows, ys, ws = [], [], []
        if rv is not None: rows.append(n); ys.append(rv); ws.append(1 / erv ** 2)
        if pa is not None: rows.append(ea / (K * D)); ys.append(pa); ws.append(1 / epa ** 2); rows.append(ed / (K * D)); ys.append(pd); ws.append(1 / epd ** 2)
        A = np.array(rows) if rows else np.zeros((0, 3)); Wm = np.diag(ws) if ws else np.zeros((0, 0)); y = np.array(ys)
        H = Pinv + A.T @ Wm @ A; v = np.linalg.solve(H, Pinv @ m + A.T @ Wm @ y)
        r = A @ v - y if rows else np.zeros(0)
        lp = -0.5 * (r @ Wm @ r) - 0.5 * (v - m) @ Pinv @ (v - m) + 2 * math.log(D)
        k, a0, sg = plx_or_lnD
        lp += -0.5 * ((1 / D - a0) / sg) ** 2 if k == 'plx' else -0.5 * ((math.log(D) - a0) / sg) ** 2
        return lp, v
    k, a0, sg = plx_or_lnD
    D0 = 1 / a0 if k == 'plx' else math.exp(a0); w = 6 * (sg / a0 if k == 'plx' else sg)
    Ds = D0 * np.exp(np.linspace(-min(w, 1.5), min(w, 1.5), 801)); lps = [solve(D)[0] for D in Ds]; i = int(np.argmax(lps))
    lo, hi = Ds[max(i - 1, 0)], Ds[min(i + 1, len(Ds) - 1)]
    for _ in range(60):                                                          # (golden-section refinement)
        a1, a2 = lo + 0.382 * (hi - lo), lo + 0.618 * (hi - lo)
        if solve(a1)[0] > solve(a2)[0]: hi = a2
        else: lo = a1
    D = 0.5 * (lo + hi); return D, solve(D)[1], n
# (v156) ages where HR24's isochrone fit clearly disagrees with the literature (log10 age, source); HR24 stays the source otherwise
AGE_LIT = {'NGC 2632': (8.83, 'Douglas et al. 2019 (670 Myr)'), 'NGC 2682': (9.60, 'Sarajedini et al. 2009; Bellini et al. 2010 (~4 Gyr)'),
           'NGC 188': (9.79, 'Meibom et al. 2009 (6.2 Gyr)'), 'NGC 6791': (9.92, 'Brogaard et al. 2012 (8.3 Gyr)'),
           'Berkeley 17': (9.93, 'Bragaglia et al. 2006 (8.5-9 Gyr)'), 'Ruprecht 147': (9.43, 'Torres et al. 2018 (2.67 Gyr)'),
           'NGC 6705': (8.48, 'Cantat-Gaudin et al. 2014 (300 Myr)'), 'IC 2391': (7.70, 'Barrado y Navascues et al. 2004 (lithium depletion boundary, 50 Myr)'),
           'IC 2602': (7.66, 'Dobbie et al. 2010 (lithium depletion boundary, 46 Myr)'), 'NGC 2547': (7.54, 'Jeffries & Oliveira 2005 (lithium depletion boundary, 35 Myr)'),
           'Melotte 20': (7.95, 'Stauffer et al. 1999 (lithium depletion boundary, 90 Myr)')}
# (v156) [Fe/H] on one scale: Netopil et al. 2016 (high-quality spectroscopy, else lower-quality, else photometric); the rest keep the
# first compilation's (rough)
FEH_N16 = {}
for l in open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'data', 'oc_feh_netopil16.tsv')):
    if l.startswith('#') or not l.strip(): continue
    c = l.rstrip('\n').split('\t') + [''] * 8
    for j, kind in [(1, 'HQS'), (4, 'LQS'), (7, 'photometric')]:
        if c[j].strip(): FEH_N16[c[0]] = (float(c[j]), kind); break

def build(index_html):
    out = []
    for row in OC:
        name, common, ra, dec, dpc, pa, pd, rv, lage, m, r50, feh, fl = row
        src = 'literature (approx.)'
        if name in HR24:          # (v155: Hunt & Reffert 2024's values replace the compilation's)
            h = HR24[name]; ra, dec, r50, pa, pd, dpc = h[0], h[1], h[2], h[3], h[4], h[5]
            if h[6] is not None and (h[8] >= 10 or (h[8] >= 5 and h[7] < 15)): rv = h[6]   # (their radial velocity, from enough stars)
            elif h[6] is not None and h[8] >= 3 and 'rv?' in fl: rv = h[6]
            if name in LIT_AGE_MASS: lage, m, s2 = LIT_AGE_MASS[name]; src = 'Hunt & Reffert 2024; age and mass: ' + s2
            else: lage, m = h[9], h[11]; src = 'Hunt & Reffert 2024'
            if rv != h[6]: src += '; radial velocity: literature'
        # (v156) ages: the literature's where HR24's clearly disagrees
        if name in AGE_LIT and name not in LIT_AGE_MASS: lage, s2 = AGE_LIT[name]; src += '; age: ' + s2
        if name in FEH_N16: feh, fk = FEH_N16[name]; fehsrc = 'Netopil et al. 2016 (%s)' % fk
        else: fehsrc = 'rough compilation'
        kin = None
        if fl == 'gc-rel':
            D = dpc / 1000
            x, _, n = helio(ra, dec, D, 0, 0, 0)
            el = np.array([-x[1], x[0], 0]) / math.hypot(x[0], x[1]); el = el if el[1] > 0 else -el
            v = np.array([-U0, -(VC_SUN + V0), -W0]) + pa * el + pd * np.array([0, 0, 1])
            v = v - (v @ n) * n + rv * n
        else:
            # (v156) the measurements and their errors, then the MAP estimate of the distance and velocity
            if name in HR24E:
                E = HR24E[name]; epa = math.hypot(E['epa'], 0.02); epd = math.hypot(E['epd'], 0.02)
                rvm, erv = (E['rv'], math.sqrt(E['erv'] ** 2 + (10.0 if lage < 8 else 2.0) ** 2 / E['nrv'] + 0.25)) if E['nrv'] > 0 else (None, None)
                p0 = 1000 / E['d50']; sp = math.hypot(p0 * (E['d84'] - E['d16']) / (2 * E['d50']), 0.015); dist = ('plx', p0, sp); pam, pdm = pa, pd
            else:
                le = LIT_ERR[name]; epa = epd = le[0]; rvm, erv = rv, le[1]; dist = ('lnD', math.log(dpc / 1000), le[2])
                pam, pdm = (pa, pd) if le[0] is not None else (None, None); src += '; errors: ' + le[3]
            D, vh, n = map_estimate(ra, dec, pam, pdm, rvm, dist, lage, epa, epd, erv)
            x = D * n; v = vh
            ra_, dec_ = math.radians(ra), math.radians(dec)
            ea = A_G @ np.array([-math.sin(ra_), math.cos(ra_), 0.0]); ed = A_G @ np.array([-math.sin(dec_) * math.cos(ra_), -math.sin(dec_) * math.sin(ra_), math.cos(dec_)])
            kin = dict(D=[round(D * 1000, 1), round(dpc if dist[0] == 'lnD' else 1000 / dist[1], 1), round(1000 * (dist[2] / dist[1] ** 2 if dist[0] == 'plx' else dist[2] * dpc / 1000), 1)],
                       rv=[round(float(vh @ n), 2), None if rvm is None else round(rvm, 2), None if erv is None else round(erv, 2)],
                       pm=[[round(float(vh @ ea) / (K * D), 3), round(float(vh @ ed) / (K * D), 3)], None if pam is None else [round(pam, 3), round(pdm, 3)], None if pam is None else [round(epa, 3), round(epd, 3)]])
        D = np.linalg.norm(x)
        names = [name] + ([common] if common else []) + (['M%d' % MESSIER[name]] if name in MESSIER else []) + ALSO.get(name, [])
        o = dict(name=name, kind='oc', x=[round(c, 6) for c in x], v=[round(c, 3) for c in v], m=m, a=round(r50 / 1000, 6), MV=None,
                 feh=feh, age=round(10 ** lage / 1e9, 4), sigma=None, lage=lage, src=src, disp=disp(name, common), keys=sorted(set(names), key=names.index))
        if fl: o['flag'] = fl
        o['fehsrc'] = fehsrc
        if kin: o['kin'] = kin
        out.append(o)
    # the bright members among the game's stars: on the sky within 3 r50 (or 1.5 deg for the nearest), at the cluster's distance (within
    # 30%, the Hipparcos parallaxes of the brightest), with its motion across the sky (within 2.5 km/s + 1 mas/yr) and, where measured,
    # its radial velocity (within 8 km/s)
    s = open(index_html).read(); m = re.search(r'const STAR_DATA = (\[.*?\]);\n', s)
    stars = json.loads(m.group(1))
    used = {}
    for c in out:
        X = np.array(c['x']) * 1000; Dc = np.linalg.norm(X); n = X / Dc; V = np.array(c['v'])
        r50 = c['a'] * 1000; mem = []
        for r in stars:
            P = np.array(r[1:4]); d = np.linalg.norm(P)
            if d == 0: continue
            sep = math.acos(max(-1, min(1, P @ n / d)))
            if sep * Dc > max(3 * r50, 4) and sep > math.radians(1.5) * (1 if Dc < 200 else 0): continue
            if abs(d - Dc) > 0.3 * Dc + 5: continue
            # (proper motions compared, not velocities: the Hipparcos distances of the brightest are off by up to 15% (the Pleiades'
            # at ~118 pc against Gaia's 136), which scales their transverse velocities)
            ns = P / d; Vs = np.array(r[4:7]); vts = Vs - (Vs @ ns) * ns; vtc = V - (V @ ns) * ns
            dmu = np.linalg.norm(vts / (K * d / 1000) - vtc / (K * Dc / 1000))
            if dmu > 1.5 + 2.0 / (K * Dc / 1000): continue
            if not (r[14] & 2) and abs((Vs - V) @ ns) > 8: continue
            mem.append(r[0])
        for nm in mem: used.setdefault(nm, []).append(c['name'])
        c['members'] = mem
    for nm, cs in used.items():
        if len(cs) > 1: print('WARNING: %s matched %s' % (nm, cs))
    v158_light(out)
    v159_cone(out, stars)
    return out

# ---------------------------------------------------------------------------------------------------------------------------------
# (v158) Each cluster's light scaled to its measured integrated V: Kharchenko et al. 2009 (A&A 504, 681; J/A+A/504/681, read through
# VizieR in the v158 session: data/oc_integrated_k09.tsv; 57 of the 68). The game's light (its stars as drawn, with the catalogue
# members: data/oc_light_game_v1571.json, measured by scripts/oc_light.py on v157.1's data, before any scaling) against the
# intrinsic M_V the measurement implies at the game's distance, with Hunt & Reffert's A_V (the literature's for the others):
#   M_V,target = V_K09 - 5 log10(d / 10 pc) - A_V.
# Changed only where they differ by more than V158_TOL mag (K09 against other compilations scatter by ~0.3-0.5 mag):
#   - too bright within 1 kpc (the light the MIST population's average expects is more than these real clusters have: they lack the
#     B stars it expects): (v158.2) its brightest stars thinned until the light is the measured ('MVint', in sstInit; v158 scaled all
#     its star counts down, 'lsc' < 1, which left too few fainter stars: M34 39 brighter than 13 against Gaia's 147); the mass kept. Beyond 1 kpc left
#     as they are: K09's photometry (ASCC-2.5, to V ~ 12) misses much of a distant or crowded cluster (NGC 6231: 4.7 against the 2.6
#     usually quoted, M11 7.9 against 5.8);
#   - too faint and beyond 1 kpc (Gaia's members miss much of a distant cluster): the mass scaled with the light, by at most 5x, the
#     rest as light ('lsc' > 1); the Double Cluster's mass from Currie et al. 2010 (ApJS 186, 191: at least 20,000 Msun in all, split as
#     Hunt & Reffert's masses), the rest of its light as 'lsc';
#   - too faint within 1 kpc (Collinder 135, Ruprecht 147, Mamajek 1, NGC 752, NGC 2264): left as they are: their measured light is one
#     or a few bright stars (pi Pup, S Mon, eta Cha) that the population's scaling would multiply.
V158_TOL = 0.6
# (left: IC 348's light is one or two B stars, so the drawn light jumps between whole stars as it is scaled (1.7 mag bright, or 1.6
# faint); the game's dust to it is also 2 mag short of the measured, roadmap)
V158_KEEP = {'IC 348'}
V158_MASS = {'NGC 869': (20000 * 2402 / 4058, 'Currie et al. 2010 (at least 20,000 Msun with NGC 884, split as Hunt & Reffert\'s)'),
             'NGC 884': (20000 * 1656 / 4058, 'Currie et al. 2010 (at least 20,000 Msun with NGC 869, split as Hunt & Reffert\'s)')}
def v158_light(out):
    import os
    here = os.path.dirname(__file__)
    G = json.load(open(os.path.join(here, '..', 'data', 'oc_light_game_v1571.json')))
    GLF = json.load(open(os.path.join(here, '..', 'data', 'oc_gaia_lf_hr23.json')))['lf']
    global PASS1
    p1 = os.path.join(here, '..', 'data', 'oc_light_game_pass1.json'); PASS1 = json.load(open(p1)) if os.path.exists(p1) else {}
    K9 = {}
    for l in open(os.path.join(here, '..', 'data', 'oc_integrated_k09.tsv')):
        if l.startswith('#') or not l.strip(): continue
        c = l.strip().split('|'); K9[c[0]] = round(float(c[4]) + float(c[5]), 2)
    for c in out:
        n = c['name']; dpc = np.linalg.norm(c['x']) * 1000
        av = HR24[n][10] if n in HR24 else (G[n]['AVgame'] if n in G else 0)
        if n in K9: c['Vint'] = K9[n]; c['Vintsrc'] = 'Kharchenko et al. 2009'
        # (v158.2) within 1.6 kpc and older than 20 Myr: Gaia's members (Hunt & Reffert 2023) brighter than V = 13 set the stars drawn
        # there (in sstInit, by magnitude, with this apparent distance modulus); no other scaling. v158 had scaled their light to K09's
        # integrated V, all their stars' numbers alike, which left too few: M34 39 brighter than V = 13 against Gaia's 147, M35 154
        # against 290
        if n in GLF and dpc < 1600 and c['lage'] >= 7.3:
            c['vLF'] = GLF[n]; c['vDM'] = round(5 * math.log10(dpc / 10) + av, 3); c['src'] += '; its stars brighter than V = 13: Gaia\'s members (Hunt & Reffert 2023)'
            print('v158 %-13s Gaia members to V = 13: %d' % (n, sum(GLF[n]))); continue
        if n not in K9 or n not in G: continue
        g = G[n]
        tgt = K9[n] - 5 * math.log10(dpc / 10) - av; dm = g['MVdrawn'] - tgt; f = 10 ** (0.4 * dm)
        if abs(dm) <= V158_TOL or n in V158_KEEP: continue
        if dm < 0:
            if dpc >= 1000: continue
            # (v158.2) not the whole population scaled down (that left M34 with 39 stars brighter than 13 against Gaia's 147): its
            # brightest stars taken away until its light is the measured (sstInit, o.MVint), the fainter ones as the mass makes them
            c['MVint'] = round(tgt, 2); c['src'] += '; light: its brightest stars thinned to Kharchenko et al. 2009\'s integrated V'
            print('v158 %-13s %+5.2f mag  m %6d  M_V,int %.2f (brightest thinned)' % (n, dm, c['m'], tgt)); continue
        elif dpc >= 1000:
            if n in V158_MASS: m1, ms = V158_MASS[n]; m1 = round(m1)
            else: m1 = round(c['m'] * min(f, 5)); ms = 'scaled with the light (Kharchenko et al. 2009\'s integrated V)'
            c['mHR'] = c['m']; lsc = f * c['m'] / m1; c['m'] = m1
            if abs(lsc - 1) > 0.01: c['lsc'] = round(lsc, 4)
            c['src'] += '; mass: ' + ms + ('; light: the rest as light' if 'lsc' in c else '')
        else: continue
        # a second pass: the stars are drawn in whole numbers per magnitude bin, so the light drawn is not quite in proportion to the
        # scaling (small clusters most); measured again after the first (data/oc_light_game_pass1.json: oc_light.py on the first pass's
        # data) and the light corrected once more where still off by over 0.3 mag, unless the catalogue members alone are brighter
        P1 = PASS1.get(n)
        if P1 is not None and 'lsc' in c:
            r = P1['MVdrawn'] - tgt; Lm = P1.get('Lmem', 0); Lt = 10 ** (-0.4 * (tgt - 4.83))
            if abs(r) > 0.3 and Lm < 0.8 * Lt:
                fr = 10 ** (0.4 * r) if r > 0 else max((Lt - Lm) / max(P1['Ldrawn'], 1e-9), 0.05)
                c['lsc'] = round(c.get('lsc', 1) * fr, 4); c['src'] += '' if 'light:' in c['src'] else '; light: scaled to Kharchenko et al. 2009\'s integrated V'
        print('v158 %-13s %+5.2f mag  m %6d%s  lsc %s' % (n, dm, c['m'], ' (was %d)' % c['mHR'] if 'mHR' in c else '', c.get('lsc', 1)))

# ---------------------------------------------------------------------------------------------------------------------------------
# (v159) The open clusters not set from Gaia's member lists by v158.2 (beyond 1.6 kpc, or younger than 20 Myr, or with few members):
# their stars brighter than V = 13 from Gaia DR3 cone counts (data/oc_gaia_cone_dr3.tsv: read from the Gaia archive in the v159 session;
# the method is in its header): the cone's counts less the field's, in half-magnitude bins of V, divided by the Plummer share of the
# cluster within the cone (4 scale radii: 16/17; NGC 7789's 3: 9/10), as v158.2's vLF (sstInit: those counts in place of the
# population's between vLo and vHi in apparent V, the stars fainter as the mass makes them). Used only where the cluster stands clearly
# above the field: the excess at least 3 times the field's Poisson noise, sqrt(field + 1) (not Westerlund 2, NGC 6791, Berkeley 17:
# Gaia sees ~0 of them brighter than V = 13; as before). vLo = 0 (Gaia DR3 is complete from G ~ 3; the game's catalogue stars in the
# cone, Atik in front of IC 348, taken out); vHi: the faintest whole magnitude, 7 to 13, whose last magnitude's field is at most half of
# the cone's counts (NGC 2232: 9; the others 13). Replaces v158's scaling for these: no light scaling ('lsc'), and (agreed with the user)
# the masses v158 had scaled up with Kharchenko et al. 2009's light back to Hunt & Reffert's (NGC 457, NGC 581, NGC 6913, the Jewel Box:
# Gaia's counts fit those, e.g. NGC 457 53 stars brighter than 13 against the 290 its scaled mass made); the Double Cluster keeps
# Currie et al. 2010's mass (its population makes ~1.4x Gaia's counts there).
V159_KR = {'NGC 7789': 3}
def v159_cone(out, stars):
    import os
    here = os.path.dirname(__file__)
    CONE = {}
    for l in open(os.path.join(here, '..', 'data', 'oc_gaia_cone_dr3.tsv')):
        if l.startswith('#') or not l.strip(): continue
        n, fr, dmu, R, c, f, br = l.rstrip('\n').split('|')
        CONE[n] = (float(R), [float(x) for x in c.split(',')], [float(x) for x in f.split(',')])
    for c in out:
        n = c['name']
        if n not in CONE: continue
        R, cc, ff = CONE[n]; cs, fs = sum(cc), sum(ff); ex = cs - fs
        if not (ex >= 3 * math.sqrt(fs + 1)):
            print('v159 %-13s Gaia cone: %.0f against a field of %.1f: not used' % (n, cs, fs)); continue
        kR = V159_KR.get(n, 4); share = kR * kR / (kR * kR + 1)
        X = np.array(c['x']) * 1000; dpc = np.linalg.norm(X); nX = X / dpc
        av = HR24[n][10] if n in HR24 else 0
        L = [max(0.0, a - b) / share for a, b in zip(cc, ff)]
        # the game's own catalogue stars within the cone (drawn already where the catalogue puts them; brighter than V = 7, within half the cluster's distance of it): one star less in their bin
        # (or the next with a star)
        for r in stars:
            P = np.array(r[1:4]); d = np.linalg.norm(P)
            if d == 0 or math.degrees(math.acos(max(-1, min(1, P @ nX / d)))) > R: continue
            V = r[8] + 5 * math.log10(d / 10); j = int(math.floor(2 * V))
            if V > 7 or abs(d - dpc) > 0.5 * dpc: continue      # (only bright stars near the cluster's distance: not Ross 614, 4 pc away)
            for jj in [j, j - 1, j + 1, j - 2, j + 2]:
                if 0 <= jj < 26 and L[jj] >= 0.5: L[jj] = max(0.0, L[jj] - 1); print('v159 %-13s catalogue star %s (V %.2f) taken out' % (n, r[0], V)); break
        vHi = 13
        for m in range(13, 6, -1):
            vHi = m
            if ff[2 * m - 2] + ff[2 * m - 1] <= 0.5 * (cc[2 * m - 2] + cc[2 * m - 1]): break
        for j in range(2 * vHi, 26): L[j] = 0.0
        c['vLF'] = [round(x, 2) for x in L]; c['vDM'] = round(5 * math.log10(dpc / 10) + av, 3); c['vLo'] = 0; c['vHi'] = vHi
        c.pop('lsc', None); c.pop('MVint', None)
        if 'mHR' in c:
            if n not in V158_MASS: c['m'] = c['mHR']
            del c['mHR']
        c['src'] = c['src'].split('; mass:')[0].split('; light:')[0]
        if n in V158_MASS: c['src'] += '; mass: ' + V158_MASS[n][1]
        c['src'] += '; its stars brighter than V = %d: Gaia DR3 cone counts less the field (v159)' % vHi
        print('v159 %-13s Gaia cone: %5.1f stars to V = %d (cone %.0f, field %.1f)  m %d' % (n, sum(L), vHi, cs, fs, c['m']))

if __name__ == '__main__':
    o = build(sys.argv[1])
    for c in o: print('%-14s %-28s %4d pc  %3d members %s' % (c['name'], c['disp'] or '', round(np.linalg.norm(c['x']) * 1000), len(c['members']), ', '.join(c['members'][:12])))
    json.dump(o, open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)
    print(len(o), 'clusters')
