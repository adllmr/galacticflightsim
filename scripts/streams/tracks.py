"""Observed stream tracks (galstreams, Mateu 2023: github.com/cmateu/galstreams) -> heliocentric Galactic
X (to the centre), Y (l = 90), Z (north), kpc, and U, V, W (km/s, relative to the Sun; None where the track has no
proper motions or radial velocities), resampled to N points in order along the track. Output: tracks.json
(The .ecsv files: galstreams-1.2.1/galstreams/tracks/ from PyPI, `pip download galstreams`; not kept here, 7 MB.)"""
import json, math, sys
import numpy as np
K = 4.740470446
A_G = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
                [ 0.4941094278755837, -0.4448296299600112,  0.7469822444972189],
                [-0.8676661490190047, -0.1980763734312015,  0.4559837761750669]])
SRC = {'GD-1': ('track.st.GD-1.ibata2021.ecsv', 'Ibata et al. 2021'), 'Orphan-Chenab': ('track.st.Orphan-Chenab.koposov2023.ecsv', 'Koposov et al. 2023'),
       'Pal 5': ('track.st.Pal5.ibata2021.ecsv', 'Ibata et al. 2021'), 'Sagittarius': ('track.st.Sagittarius.antoja2020.ecsv', 'Antoja et al. 2020'),
       'NGC 5466': ('track.st.NGC5466.ibata2021.ecsv', 'Ibata et al. 2021'), 'Jhelum': ('track.st.Jhelum-a.shipp2019.ecsv', 'Shipp et al. 2019'),
       'ATLAS-Aliqa Uma': (['track.st.AAU-AliqaUma.li2021.ecsv', 'track.st.AAU-ATLAS.li2021.ecsv'], 'Li et al. 2021'),
       'Phoenix': ('track.st.Phoenix.shipp2019.ecsv', 'Shipp et al. 2019'), 'Indus': ('track.st.Indus.shipp2019.ecsv', 'Shipp et al. 2019'),
       # (v151)
       'Fimbulthul': ('track.st.OmegaCen-Fimbulthul.ibata2021.ecsv', 'Ibata et al. 2021'), 'Gjöll': ('track.st.NGC3201-Gjoll.palau2021.ecsv', 'Palau & Miralda-Escudé 2021'),
       'Fjörm': ('track.st.M68-Fjorm.palau2019.ecsv', 'Palau & Miralda-Escudé 2019'), 'M5': ('track.st.M5.ibata2021.ecsv', 'Ibata et al. 2021'),
       'M92': ('track.st.M92.ibata2021.ecsv', 'Ibata et al. 2021'), 'Tucana III': ('track.st.TucanaIII.shipp2019.ecsv', 'Shipp et al. 2019'),
       'Ophiuchus': ('track.st.Ophiuchus.caldwell2020.ecsv', 'Caldwell et al. 2020'), 'C-19': ('track.st.C-19.martin2022.ecsv', 'Martin et al. 2022'),
       'Cetus-Palca': ('track.st.Cetus-Palca.thomas2021.ecsv', 'Thomas & Battaglia 2022'), 'LMS-1': ('track.st.LMS-1.malhan2021.ecsv', 'Malhan et al. 2021')}
DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
def load1(f):
    rows = [l for l in open(f'{DIR}/{f}') if not l.startswith('#')]; hdr = rows[0].strip().split(',')
    return {h: np.array([float(r.split(',')[i]) for r in rows[1:]]) for i, h in enumerate(hdr)}
def load(f):                 # a list: tracks joined end to end (the second's nearer end next to the first's end)
    if isinstance(f, str): return load1(f)
    A, B = load1(f[0]), load1(f[1])
    def xyz(d, i):
        ra, dec = np.radians(d['ra'][i]), np.radians(d['dec'][i]); return d['distance'][i] * np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    best = min(((ra, rb) for ra in (False, True) for rb in (False, True)),
               key=lambda o: np.linalg.norm(xyz(A, 0 if o[0] else -1) - xyz(B, -1 if o[1] else 0)))
    if best[0]: A = {h: v[::-1] for h, v in A.items()}
    if best[1]: B = {h: v[::-1] for h, v in B.items()}
    return {h: np.concatenate([A[h], B[h]]) for h in A}
out = {}
for name, (f, ref) in SRC.items():
    d = load(f); ra, dec, D = np.radians(d['ra']), np.radians(d['dec']), d['distance']
    r = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    ea = np.stack([-np.sin(ra), np.cos(ra), 0 * ra]); ed = np.stack([-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)])
    X = (A_G @ (D * r)).T
    has_pm = np.any(d['pm_ra_cosdec'] != 0); has_rv = not np.all((d['radial_velocity'] == 0) | (d['radial_velocity'] == 999))
    V = (A_G @ ((d['radial_velocity'] if has_rv else 0 * D) * r + K * D * (d['pm_ra_cosdec'] * ea + d['pm_dec'] * ed))).T if has_pm else None
    # order along the track: the points are a polyline; check the steps, sort by arc if needed
    step = np.linalg.norm(np.diff(X, axis=0), axis=1)
    n = 160; idx = np.linspace(0, len(D) - 1, n).round().astype(int)
    l = np.degrees(np.arctan2(-X[:, 1] * 0 + (A_G @ r)[1], (A_G @ r)[0]))  # (unused)
    out[name] = {'ref': ref, 'n_raw': len(D), 'max_step_kpc': float(step.max()), 'median_step_kpc': float(np.median(step)),
                 'x': X[idx].round(4).tolist(), 'v': V[idx].round(2).tolist() if V is not None else None, 'rv': bool(has_rv)}
    print(name, len(D), 'steps median/max kpc', round(float(np.median(step)), 4), round(float(step.max()), 3), 'pm', has_pm, 'rv', has_rv, 'D', round(D.min(),1), round(D.max(),1))
json.dump(out, open('tracks.json', 'w'))
