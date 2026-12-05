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

The aperiodic run reproduces the verified baseline exactly (0.553545). A heatmap animation of the aperiodic run is in `awr-pco-heatmap.mp4`; `reconvergence-check.png` is a still frame from near the reconvergence peak, showing the field collapsed back onto the source point.

## How to run

Requires Python 3 and numpy.

```bash
python3 awr_pco_sim.py        # baseline aperiodic simulation; prints peak reconverged energy
python3 awr_pco_controls.py   # three-way control test (aperiodic / periodic / empty)
python3 awr_pco_heatmap.py    # renders the heatmap animation (awr-pco-heatmap.mp4)
```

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
