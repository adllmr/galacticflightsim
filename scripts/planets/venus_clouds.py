"""(v167.56) Venus's cloud tops as seen in visible light: a model of the morphology seen in ultraviolet by Pioneer Venus, Venus Express
(VMC) and Akatsuki (UVI) -- the dark horizontal Y at low latitudes, mottled convection near the subsolar band, streaks spiralling poleward
at mid-latitudes, the bright polar collars and the darker polar vortices -- at the low contrast these features have in visible light
(a few per cent: the unknown UV absorber absorbs only weakly beyond ~450 nm, a little more in blue than red). Mean colour = the disc
colour. Longitude 0 at the map's centre (east longitude -180..180 across), north up. Output: WebP base64 on stdout as JSON {w, h, src}."""
import numpy as np, sys, io, base64, json
from PIL import Image
W, H = 1024, 512
rng = np.random.default_rng(7)
lon = (np.arange(W) + 0.5) / W * 2 * np.pi - np.pi
lat = np.pi / 2 - (np.arange(H) + 0.5) / H * np.pi
LON, LAT = np.meshgrid(lon, lat)
def noise(scale_lon, scale_lat, octaves=5, seed=0, stretch=1.0):
    """smooth periodic noise from random Fourier modes (periodic in longitude; latitude in sin(lat) so the poles are smooth)"""
    r = np.random.default_rng(seed); out = np.zeros((H, W)); amp = 1.0
    x, y, z = np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)
    for o in range(octaves):
        f = 2 ** o
        for _ in range(12):
            k = r.normal(size=3); k /= np.linalg.norm(k); k *= f * r.uniform(2.0, 4.0)
            k[2] *= stretch
            out += amp * np.sin(k[0] * x / scale_lon * 2 + k[1] * y / scale_lon * 2 + k[2] * z / scale_lat * 2 + r.uniform(0, 2 * np.pi))
        amp *= 0.55
    return out / np.abs(out).max()
alat = np.abs(LAT); d = np.degrees(alat)
# the dark Y: a dark equatorial band over ~half the longitudes, its arms bending poleward and westward (the clouds move westward)
band = np.exp(-((d / 14) ** 2)) * np.clip(np.cos((LON - 0.4) / 1.6), 0, None) ** 1.5
arm_lat = 10 + 25 * np.clip((LON + 1.2) / 2.2, 0, 1)   # the arms' latitude rising westward
arms = np.exp(-(((d - arm_lat) / 8) ** 2)) * np.clip(np.cos((LON - 0.1) / 1.3), 0, None) ** 2
Y = band + 0.8 * arms
# mottled convection near the equator; streaks at mid-latitudes (stretched along longitude, spiralling: lat shifts with lon)
mott = noise(0.25, 0.25, 4, seed=1) * np.exp(-((d / 30) ** 2))
LAT2 = LAT + 0.15 * np.sign(LAT) * (LON / np.pi)
streak = np.sin(LAT2 * 38 + 3 * noise(1.0, 0.6, 3, seed=2)) * np.exp(-(((d - 50) / 14) ** 2))
fine = noise(0.12, 0.12, 4, seed=3)
collar = np.exp(-(((d - 68) / 7) ** 2))            # the bright collars
vortex = np.exp(-(((90 - d) / 9) ** 2))           # the polar vortices, a little darker
L = -0.07 * Y + 0.018 * mott + 0.012 * streak + 0.008 * fine + 0.045 * collar - 0.03 * vortex   # (as in blue light, ~450 nm: the Y ~7% dark)
L -= L.mean()
col = np.array([236, 224, 196], float)
blue_w = np.array([0.7, 1.0, 1.5])                  # the absorber darkens blue a little more than red
img = col[None, None, :] * (1 + L[..., None] * blue_w[None, None, :])
img = np.clip(img, 0, 255).astype(np.uint8)
im = Image.fromarray(img, 'RGB')
if len(sys.argv) > 1: im.save(sys.argv[1]); exaggerate = Image.fromarray(np.clip(128 + L * 1200, 0, 255).astype(np.uint8)); exaggerate.save(sys.argv[1].replace('.png', '_x.png'))
buf = io.BytesIO(); im.save(buf, 'WEBP', quality=90)
print(json.dumps({'w': W, 'h': H, 'src': 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()}))
