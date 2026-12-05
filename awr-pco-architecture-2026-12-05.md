# Project Architecture: Aperiodic Wave-Routing & Phase-Conjugate Orchestration (AWR-PCO)
**Developed by Ken Blum with Gemini — shared with Lux December 5, 2026. Ken's research record.**

## 1. Core Thesis: From Static Containment to Dynamic Orchestration
Traditional optical engineering attempts to trap photons inside closed reflective cavities. Because photons lack rest mass and electric charge, they cannot be bound by Lorentz forces, and any material wall eventually introduces scattering, absorption, and thermal dissipation.
Rather than fighting the thermodynamic arrow of time to build a "perpetual photon bottle," AWR-PCO treats light as a transient, high-speed carrier wave. By combining aperiodic lattice geometry with local optical phase conjugation, the system routes, shapes, and refocuses wave packets in flight—maximizing coherent dwell time and spatial precision without requiring permanent physical confinement.

## 2. System Architecture & Functional Layers
| Architectural Layer | Physical Mechanism | Operational Role |
|---|---|---|
| Layer 1: Nonlinear Injection & Steering | Electro-optic / photorefractive crystals | Alters refractive index gradients midstream to steer beam angularity and split trajectories without mechanical parts. |
| Layer 2: Aperiodic Waveguide Lattice | Non-repeating monotile / quasicrystalline geometry | Eliminates periodic Bloch-wave leakage channels, suppressing destructive back-scattering and extending coherent transit paths. |
| Layer 3: Phase-Conjugate Mirror (PCM) | Four-wave mixing in a nonlinear medium | Generates a phase-inverted (-φ) return wave packet that retraces distortion paths, locally canceling dispersion and refocusing the beam. |
| Layer 4: Deterministic Control Plane | Discrete state logic & boundary thresholds | Monitors phase drift and thermal dissipation, triggering clean beam dumps or re-injection cycles before decoherence cascades into noise. |

## 3. Simulation Blueprint: 2D Finite-Difference Time-Domain (FDTD) Model
To demonstrate how an uncontained wave packet behaves inside an aperiodic geometry with phase-conjugate recovery, we model Maxwell's curl equations on a 2D transverse-magnetic (TM_z) grid.
- Simulation Phases:
  - Pulse Injection (t = 0 → t_1): A Gaussian-modulated continuous wave enters a custom refractive index map ε(x,y) patterned after an aperiodic lattice (avoiding regular honeycomb symmetry).
  - Controlled Dispersion (t = t_1 → t_2): As the wave traverses refractive inhomogeneities, the wavefront spreads and accumulates phase distortion (Δφ).
  - Local Phase Reversal (t = t_2): At the boundary of the nonlinear region, the electric field's phase term is conjugated (E_z(t) → E_z*(t)), reversing the wave vector (k → -k) while preserving local energy conservation.
  - Coherent Refocusing (t = t_2 → t_3): The reversed wave propagates backward through the exact same refractive distortions, unwinding the phase error and reconverging at the focal target before exiting through a deterministic absorption boundary (PML).

## 4. Executable Python Prototype
See `awr_pco_sim.py` in this folder (2D wave-propagation test comparing standard wave dispersion against local phase-conjugate refocusing inside an aperiodic refractive array).

## 5. Operational Takeaways & Real-World Validation
- Why It Works Without Violating Physics: Reversing the magnetic field components (H → -H) inverts the Poynting vector (S = E × H), causing the scattered wave fronts to retrace their exact refractive trajectory back to source. Total system energy still decays slightly at the absorbing boundaries, honoring the second law of thermodynamics.
- Advantage of Aperiodic Geometry: Unlike a uniform grid or standard periodic honeycomb—which exhibits sharp directional bandgaps and predictable diffraction grating lobes—the 5-fold aperiodic refractive map distributes phase shifts isotropically, preventing resonant lock-up while steering wavefronts cleanly toward the phase-conjugate boundary.
- Next-Stage Scaling: Extending this model from 2D scalar fields to full 3D vector fields with nonlinear Kerr media (ε = ε_0 + χ⁽³⁾|E|²) allows dynamic beam self-focusing where the light itself modulates its own routing channel in real time.

---
**Lux execution note (Dec 5, 2026):** The prototype was run as-is (one instrumentation line added to measure total pre-reversal energy; physics untouched). Result: total field energy just before reversal 3.1014 (spread over the 200×200 grid); peak reconverged energy at the injection point after reversal: **0.553545**. The time-reversal refocus works in the sandbox. Two honest flags: (1) the code performs whole-grid time reversal (H flipped everywhere at step 210), not a local boundary PCM as Layer 3 describes — same family, different device; story and code do not fully match yet. (2) The aperiodic advantage is not yet demonstrated — no periodic/empty control run exists yet for comparison.

---
## Control test results (Lux, Dec 5, 2026)
Same simulation, only the permittivity map changed (`awr_pco_controls.py`; full record in `control-results-2026-12-05.md`). Periodic map: cos(X)+cos(Y), period 2π (50 cells), threshold τ = 0.7561 chosen so its high-ε fill fraction matches the aperiodic map exactly (0.2441 both; same 1.0/1.35 contrast).

| Run | Pre-reversal total energy | Peak reconverged Ez² at source |
|---|---|---|
| Aperiodic (original) | 3.1014 | 0.553545 |
| Periodic (fill-matched) | 2.8473 | 0.375541 |
| Empty (ε = 1.0) | 1.2356 | 0.115691 |

Honest read: in this one configuration the aperiodic map returned the most energy to the source, but the maps also stored different pre-reversal energies and the reversal is whole-grid, not a local PCM — suggestive, not proof of a general aperiodic advantage. A heatmap animation of the aperiodic run is saved as `awr-pco-heatmap.mp4` in this folder.
