import json, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
names = sys.argv[1:]; TR = json.load(open('tracks.json'))
fig, ax = plt.subplots(len(names), 2, figsize=(13, 3.6 * len(names)), squeeze=False)
def lbd(X):
    X = np.asarray(X); D = np.linalg.norm(X, axis=1); return np.degrees(np.arctan2(X[:, 1], X[:, 0])), np.degrees(np.arcsin(X[:, 2] / D)), D
for i, n in enumerate(names):
    o = json.load(open(f"out_{n.replace(' ', '_')}.json")); P = np.array(o['P']); l, b, D = lbd(P[:, :3]); lt, bt, Dt = lbd(TR[n]['x'])
    c = P[:, 6]
    s = ax[i, 0].scatter(l, b, s=1, c=c, cmap='viridis'); ax[i, 0].plot(lt, bt, 'r.', ms=2); ax[i, 0].set_title(f"{n}: l, b (colour: release Myr) {o['cmp']}", fontsize=8)
    lo, la, _ = lbd(o['orbit']); ax[i, 0].plot(lo, la, 'k-', lw=0.4, alpha=0.4)
    ax[i, 0].set_xlim(180, -180); ax[i, 0].set_ylim(-90, 90)
    ax[i, 1].scatter(l, D, s=1, c=c, cmap='viridis'); ax[i, 1].plot(lt, Dt, 'r.', ms=2); ax[i, 1].set_xlim(180, -180); ax[i, 1].set_ylabel('D kpc'); ax[i, 1].set_ylim(0, min(150, D.max() * 1.05))
plt.tight_layout(); plt.savefig('plot.png', dpi=80)
