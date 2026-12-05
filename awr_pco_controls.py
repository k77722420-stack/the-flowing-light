"""
AWR-PCO control test.
Runs the identical simulation from awr_pco_sim.py three ways, changing ONLY
the permittivity map:
  (a) APERIODIC - original 5-fold quasicrystal approximation map
  (b) PERIODIC  - regular repeating lattice, same eps contrast (1.0 / 1.35),
                  fill fraction matched to the aperiodic map
  (c) EMPTY     - eps_r = 1.0 everywhere
For each: total field energy just before reversal (step 209) and peak
reconverged Ez^2 at the source point after reversal.
"""
import numpy as np

NX, NY = 200, 200
STEPS = 420
REVERSAL_STEP = 210
CFL = 0.5

x = np.linspace(-4 * np.pi, 4 * np.pi, NX)
y = np.linspace(-4 * np.pi, 4 * np.pi, NY)
X, Y = np.meshgrid(x, y, indexing='ij')

# (a) APERIODIC map (identical to baseline)
aperiodic_pattern = sum(
    np.cos(np.cos(theta) * X + np.sin(theta) * Y)
    for theta in [k * 2 * np.pi / 5 for k in range(5)]
)
eps_aperiodic = 1.0 + 0.35 * (aperiodic_pattern > 1.2).astype(np.float64)
fill_aperiodic = float(np.mean(eps_aperiodic > 1.0))

# (b) PERIODIC map: s(x,y) = cos(X) + cos(Y) has period 2*pi in both axes
# (50 grid cells), the same fundamental wavelength as the plane waves that
# build the aperiodic pattern. Threshold tau is chosen numerically so the
# fraction of high-eps cells matches the aperiodic fill fraction.
periodic_field = np.cos(X) + np.cos(Y)
target = fill_aperiodic
flat_sorted = np.sort(periodic_field.ravel())[::-1]
k = int(round(target * flat_sorted.size))
tau = flat_sorted[k - 1] if k > 0 else np.inf
eps_periodic = 1.0 + 0.35 * (periodic_field >= tau).astype(np.float64)
fill_periodic = float(np.mean(eps_periodic > 1.0))

# (c) EMPTY map
eps_empty = np.ones((NX, NY), dtype=np.float64)
fill_empty = 0.0

# Damping border (identical to baseline)
damping = np.ones((NX, NY), dtype=np.float64)
border = 18
for i in range(border):
    factor = (i / border) ** 2
    damping[i, :] *= factor
    damping[NX - 1 - i, :] *= factor
    damping[:, i] *= factor
    damping[:, NY - 1 - i] *= factor

source_pos = (45, NY // 2)


def run(eps_r):
    Ez = np.zeros((NX, NY), dtype=np.float64)
    Hx = np.zeros((NX, NY), dtype=np.float64)
    Hy = np.zeros((NX, NY), dtype=np.float64)
    peak = 0.0
    pre = 0.0
    for t in range(STEPS):
        if t < 60:
            pulse = np.exp(-0.5 * ((t - 25) / 8.0) ** 2) * np.sin(0.35 * t)
            Ez[source_pos] += pulse
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps_r[1:, 1:]) * curl_H
        if t == REVERSAL_STEP - 1:
            pre = float(np.sum(Ez ** 2))
        if t == REVERSAL_STEP:
            Hx *= -1.0
            Hy *= -1.0
        Ez *= damping
        Hx *= damping
        Hy *= damping
        if t > REVERSAL_STEP:
            e = Ez[source_pos] ** 2
            if e > peak:
                peak = e
    return pre, peak


print(f"Aperiodic fill fraction (eps=1.35 cells): {fill_aperiodic:.4f}")
print(f"Periodic  fill fraction (eps=1.35 cells): {fill_periodic:.4f}  (threshold tau = {tau:.4f} on cos(X)+cos(Y), period 2*pi = 50 cells)")

for name, eps in [("APERIODIC", eps_aperiodic), ("PERIODIC", eps_periodic), ("EMPTY", eps_empty)]:
    pre, peak = run(eps)
    print(f"{name:10s}  pre-reversal total energy = {pre:.4f}   peak reconverged Ez^2 at source = {peak:.6f}")
