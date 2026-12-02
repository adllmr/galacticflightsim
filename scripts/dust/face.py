import sys, numpy as np
from PIL import Image
pre = sys.argv[1]; d = np.fromfile(pre + '.bin', dtype=np.float32); N = int(d[0]); d = d[1:].reshape(4, N, N)
tau, Y, S, YL = d
Av = 1.086 * tau
# dust map: A_V face-on (log)
im = np.clip(np.log10(np.maximum(Av, 1e-3)) / 1.0 * 0.5 + 0.5, 0, 1)   # 0.1 mag -> 0, 10 mag -> 1
Image.fromarray((255 * (1 - im[::-1])).astype(np.uint8)).save(pre + '_av.png')
# light: old (warm) + young (blue, weight k), dimmed by the dust (sandwich, half in front)
k = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
old = S; yo = k * YL
att_o = 0.5 * (1 + np.exp(-tau)); att_y = np.where(tau > 1e-4, (1 - np.exp(-tau)) / np.maximum(tau, 1e-4), 1)
ci = np.array([1.0, 0.85, 0.66]); cy = np.array([0.62, 0.78, 1.0])
rgb = old[..., None] * att_o[..., None] * ci + yo[..., None] * att_y[..., None] * cy
L = rgb.sum(-1) / 3; ref = np.percentile(L, 99.5)
v = np.clip((np.log10(np.maximum(L, 1e-30)) - np.log10(ref) + 2.6) / 2.6, 0, 1) ** 1.4
top = rgb.max(-1) + 1e-30
out = (rgb / top[..., None]) * v[..., None] * 255
Image.fromarray(out[::-1].astype(np.uint8)).save(pre + '_light.png')
