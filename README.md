# The Flowing Light — AWR-PCO (Aperiodic Wave-Routing & Phase-Conjugate Orchestration)

Developed by Ken Blum with Gemini. Simulation verified by execution by Lux.

## What this is

AWR-PCO is a research architecture and working simulation exploring a different way to handle light: instead of trying to trap photons inside closed reflective cavities — where any material wall eventually introduces scattering, absorption, and thermal dissipation — it treats light as a transient, high-speed carrier wave. By combining aperiodic lattice geometry with optical phase conjugation, the system routes, shapes, and refocuses wave packets *in flight*, maximizing coherent dwell time and spatial precision without requiring permanent physical confinement.

This repository contains the architecture document, a self-contained 2D FDTD (finite-difference time-domain) simulation of wave propagation and phase-conjugate refocusing inside an aperiodic refractive array, a fill-matched control test comparing aperiodic vs. periodic vs. empty media, and a heatmap animation of the aperiodic run.

## Honest status

Read this before the claims:

- **This is a working 2D sandbox, not a proven device.** It demonstrates wave behavior in a simplified numerical model.
- **The simulation performs whole-grid time reversal, not a local phase-conjugate mirror.** At the reversal step the code flips the sign of the magnetic field everywhere at once (H → −H), inverting the Poynting vector so the scattered wavefront retraces its path to the source. The architecture's Layer 3 describes a *local* phase-conjugate mirror at a boundary (four-wave mixing in a nonlinear medium) — same family of physics, different device. The story and the code do not fully match yet.
- **The control result is suggestive, not proof.** It is one configuration, one source position, one pulse. The aperiodic map returned the highest peak reconverged energy at the source, but the three maps also stored different amounts of energy before reversal, so the comparison does not by itself prove a general aperiodic advantage.

## Control test results (December 5, 2026)

Identical simulation (`awr_pco_sim.py`: 200×200 FDTD TMz grid, 420 steps, H-field sign flip at step 210, same source, same damping border). Only the permittivity map changed between runs. The periodic map was constructed with the same ε contrast (1.0 / 1.35) and a threshold chosen so its high-ε fill fraction matches the aperiodic map exactly (0.2441 both). Script: `awr_pco_controls.py`. Full record: `control-results-2026-12-05.md`.

| Run | Pre-reversal total energy | Peak reconverged Ez² at source |
|---|---|---|
| Aperiodic (original) | 3.1014 | **0.553545** |
| Periodic (fill-matched) | 2.8473 | 0.375541 |
| Empty (ε = 1.0) | 1.2356 | 0.115691 |

The aperiodic run reproduces the verified baseline exactly (0.553545). **Baseline run** (`awr_pco_sim.py`, aperiodic map): total field energy just before reversal **3.1014**; peak reconverged Ez² at the source after reversal **0.553545**. The aperiodic run was also rendered as a heatmap animation (`awr-pco-heatmap.mp4`); `reconvergence-check.png` is a still frame from near the reconvergence peak, showing the field collapsed back onto the source point.

## How to run

Requires Python 3 and numpy.

```bash
python3 awr_pco_sim.py        # baseline aperiodic simulation; prints peak reconverged energy
python3 awr_pco_controls.py   # three-way control test (aperiodic / periodic / empty)
python3 awr_pco_heatmap.py    # renders the heatmap animation (awr-pco-heatmap.mp4)
```

## The Math

The simulation is a 2D finite-difference time-domain (FDTD) solver for Maxwell's curl equations in TMz form. The only field components are the electric field Ez (pointing out of the plane) and the magnetic field components Hx and Hy (in the plane). In continuous form, the TMz curl equations are:

- ∂Hx/∂t = −(1/μ) · ∂Ez/∂y
- ∂Hy/∂t = (1/μ) · ∂Ez/∂x
- ∂Ez/∂t = (1/ε) · (∂Hy/∂x − ∂Hx/∂y)

*In plain words: each field is pushed around by how the other fields change across space — the magnetic field responds to slopes in the electric field, and the electric field responds to the "swirl" (curl) of the magnetic field. That mutual pushing is what makes a wave move.*

With the grid spacing and time step folded into one Courant number (CFL = c·dt/dx = 0.5) and μ normalized to 1, the code runs exactly these discrete updates every step:

```
Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])

curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
Ez[1:, 1:] += (CFL / eps_r[1:, 1:]) * curl_H
```

*In plain words: Hx steps down by how much Ez changes across y; Hy steps up by how much Ez changes across x; then Ez steps by the curl of H — how much more Hy grows across x than Hx grows across y — divided by the local permittivity eps_r, so the wave travels slower inside the denser material. The fields are staggered in time (H first, then E), which is the standard Yee-cell leapfrog that keeps the scheme stable.*

**The aperiodic lattice.** The refractive map is built from five plane waves at 72° to each other:

```
theta_k = k * 2π / 5,   for k = 0, 1, 2, 3, 4
pattern(x, y) = Σ_k cos( cos(theta_k) * X + sin(theta_k) * Y )
eps_r = 1.0 + 0.35   where pattern > 1.2   (so eps_r is 1.35 there, 1.0 elsewhere)
```

*In plain words: five waves crossing at five-fold angles interfere into hills and valleys that never repeat — five-fold symmetry cannot tile a plane periodically, so the pattern is a quasicrystal-style map. Where the waves pile up above the 1.2 threshold, the material is "denser" (eps_r = 1.35) and light slows down; everywhere else it is vacuum-like (eps_r = 1.0). The periodic control map uses the same recipe with a single repeating cosine pair instead, thresholded to the same fill fraction.*

**The reversal.** The direction energy flows is given by the Poynting vector:

```
S = E × H
```

At step 210 the code negates both magnetic components (H → −H, i.e. `Hx *= -1; Hy *= -1`) while leaving Ez untouched, which flips S → −S: every part of the wave instantly starts traveling back the way it came.

*In plain words: flipping H is the discrete equivalent of running the film backwards. Maxwell's equations in a lossless medium are time-reversal symmetric — the equations themselves do not care which way time runs — so the reversed wave retraces its exact path through the same refractive map, unwinding the phase distortion it picked up on the way out and reconverging on the source point. This is the same principle a real phase-conjugate mirror exploits, except a physical PCM conjugates only the wave that reaches it, while this sandbox reverses the whole grid at once.*

*Honest note: the reversal here is not perfect, and it is not free energy. Every step, all three fields are multiplied by a border damping profile (a sponge layer standing in for a true PML), which drains energy near the edges — and the source point's recovered peak (0.553545) is far below what a lossless, perfectly reversed system would return. Total energy only ever decreases, so the second law of thermodynamics is respected throughout.*

## Architecture layers

| Architectural Layer | Physical Mechanism | Operational Role |
|---|---|---|
| Layer 1: Nonlinear Injection & Steering | Electro-optic / photorefractive crystals | Alters refractive index gradients midstream to steer beam angularity and split trajectories without mechanical parts. |
| Layer 2: Aperiodic Waveguide Lattice | Non-repeating monotile / quasicrystalline geometry | Eliminates periodic Bloch-wave leakage channels, suppressing destructive back-scattering and extending coherent transit paths. |
| Layer 3: Phase-Conjugate Mirror (PCM) | Four-wave mixing in a nonlinear medium | Generates a phase-inverted (-φ) return wave packet that retraces distortion paths, locally canceling dispersion and refocusing the beam. |
| Layer 4: Deterministic Control Plane | Discrete state logic & boundary thresholds | Monitors phase drift and thermal dissipation, triggering clean beam dumps or re-injection cycles before decoherence cascades into noise. |

Full architecture document: `awr-pco-architecture-2026-12-05.md`.

## License

MIT — see `LICENSE`.
