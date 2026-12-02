# Check closed-form 3D densities against a numerical Laplacian of the potentials (4 pi G rho = lap Phi; G = v0 = 1)
import numpy as np
Rc = 50.0
def phi_bar(x, y, z, a, q):                       # Williams & Evans (2017) eq. 5
    T = np.sqrt(Rc**2 + y**2 + z**2 / q**2)
    F = lambda c: c * np.log(c**2 + T**2) + 2 * T * np.arctan(c / T)
    return (F(x + a) - F(x - a)) / (4 * a)
def rho_bar(x, y, z, a, q):                       # eq. 7, times 4 pi so it equals lap Phi
    T2 = Rc**2 + y**2 + z**2 / q**2; T = np.sqrt(T2)
    f = lambda c: (q**2 * Rc**2 + (1 - q**-2) * z**2) * c / (c**2 + T2) + ((1 + q**2) * Rc**2 + y**2 + z**2) * np.arctan(c / T) / T
    return 4 * np.pi * (f(x + a) - f(x - a)) / (8 * np.pi * a * q**2 * T2)
def phi_pro(x, y, z, q):                          # prolate logarithmic: symmetric about the long (x) axis
    return 0.5 * np.log(Rc**2 + x**2 + (y**2 + z**2) / q**2)
def rho_pro(x, y, z, q):                          # lap of the above, = 4 pi G rho
    D = Rc**2 + x**2 + (y**2 + z**2) / q**2
    return (1 + 2 / q**2) / D - 2 * (x**2 + (y**2 + z**2) / q**4) / D**2
def lap(f, x, y, z, h=0.5):
    return (f(x+h,y,z)+f(x-h,y,z)+f(x,y+h,z)+f(x,y-h,z)+f(x,y,z+h)+f(x,y,z-h)-6*f(x,y,z))/h**2
rng = np.random.default_rng(1)
P = rng.uniform(-600, 600, (20000, 3)); P[:2000] *= 0.1          # include the core region
x, y, z = P.T
for q in [0.9, 0.75, 0.72]:
    e = np.abs(rho_bar(x,y,z,150,q) - lap(lambda u,v,w: phi_bar(u,v,w,150,q), x,y,z)) / np.abs(rho_bar(x,y,z,150,q)).max()
    print(f'bar q={q}: max |eq.7 - numerical lap| / max rho = {e.max():.1e};  min rho on random points {rho_bar(x,y,z,150,q).min():.2e}')
    e = np.abs(rho_pro(x,y,z,q) - lap(lambda u,v,w: phi_pro(u,v,w,q), x,y,z)) / np.abs(rho_pro(x,y,z,q)).max()
    print(f'prolate q={q}: max |formula - numerical lap| / max rho = {e.max():.1e};  min rho {rho_pro(x,y,z,q).min():.2e}')
# midplane check: the 3D potentials at z = 0 equal the 2D potentials the ship flies in
x2, y2 = P[:, 0], P[:, 1]
T = np.sqrt(Rc**2 + y2**2); F = lambda c: c*np.log(c**2+T**2) + 2*T*np.arctan(c/T)
print('bar z=0 slice equals 2D potential:', np.allclose(phi_bar(x2, y2, 0, 150, 0.8), (F(x2+150)-F(x2-150))/600))
print('prolate z=0 slice equals 2D potential:', np.allclose(phi_pro(x2, y2, 0, 0.8), 0.5*np.log(Rc**2 + x2**2 + y2**2/0.8**2)))
