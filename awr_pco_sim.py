import numpy as np

NX, NY = 200, 200
STEPS = 420
REVERSAL_STEP = 210
CFL = 0.5

Ez = np.zeros((NX, NY), dtype=np.float64)
Hx = np.zeros((NX, NY), dtype=np.float64)
Hy = np.zeros((NX, NY), dtype=np.float64)

x = np.linspace(-4 * np.pi, 4 * np.pi, NX)
y = np.linspace(-4 * np.pi, 4 * np.pi, NY)
X, Y = np.meshgrid(x, y, indexing='ij')

aperiodic_pattern = sum(
    np.cos(np.cos(theta) * X + np.sin(theta) * Y)
    for theta in [k * 2 * np.pi / 5 for k in range(5)]
)

eps_r = 1.0 + 0.35 * (aperiodic_pattern > 1.2).astype(np.float64)

damping = np.ones((NX, NY), dtype=np.float64)
border = 18
for i in range(border):
    factor = (i / border) ** 2
    damping[i, :] *= factor
    damping[NX - 1 - i, :] *= factor
    damping[:, i] *= factor
    damping[:, NY - 1 - i] *= factor

source_pos = (45, NY // 2)
target_pos = (155, NY // 2)
peak_focus_energy = 0.0
pre_reversal_spread = 0.0

for t in range(STEPS):
    if t < 60:
        pulse = np.exp(-0.5 * ((t - 25) / 8.0) ** 2) * np.sin(0.35 * t)
        Ez[source_pos] += pulse

    Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
    Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])

    curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
    Ez[1:, 1:] += (CFL / eps_r[1:, 1:]) * curl_H

    if t == REVERSAL_STEP - 1:
        pre_reversal_spread = float(np.sum(Ez ** 2))

    if t == REVERSAL_STEP:
        Hx *= -1.0
        Hy *= -1.0
        print(f"[Step {t}] Phase-conjugate inversion triggered: Poynting vector reversed.")

    Ez *= damping
    Hx *= damping
    Hy *= damping

    if t > REVERSAL_STEP:
        local_energy = Ez[source_pos] ** 2
        if local_energy > peak_focus_energy:
            peak_focus_energy = local_energy

print(f"Total field energy just before reversal (spread out): {pre_reversal_spread:.4f}")
print(f"Simulation complete. Peak reconverged energy at origin: {peak_focus_energy:.6f}")
