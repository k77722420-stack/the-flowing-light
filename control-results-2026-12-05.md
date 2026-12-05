# AWR-PCO Control Test Results — December 5, 2026

Identical simulation to `awr_pco_sim.py` (200×200 FDTD TMz grid, 420 steps, H-field sign flip at step 210, same source, same damping border). Only the permittivity map changed between runs. Script: `awr_pco_controls.py`.

| Run | Permittivity map | Total field energy just before reversal (step 209) | Peak reconverged Ez² at source after reversal |
|---|---|---|---|
| (a) APERIODIC | Original 5-fold quasicrystal approximation | 3.1014 | **0.553545** |
| (b) PERIODIC | Regular repeating lattice (see construction note) | 2.8473 | 0.375541 |
| (c) EMPTY | ε_r = 1.0 everywhere | 1.2356 | 0.115691 |

The aperiodic run reproduces the verified baseline exactly (0.553545).

**Periodic-map construction:** s(x,y) = cos(X) + cos(Y), period 2π in both axes (50 grid cells) — the same fundamental wavelength as the plane waves that build the aperiodic pattern. A threshold τ = 0.7561 on s was chosen numerically so the high-ε cell fraction matches the aperiodic map. Fill fraction (ε = 1.35 cells): aperiodic 0.2441, periodic 0.2441 — matched. Same ε contrast in both maps (1.0 / 1.35).

**What this shows, in one sentence:** In this single 2D sandbox configuration the aperiodic map returned the highest peak reconverged energy at the source (0.5535, vs 0.3755 periodic and 0.1157 empty), but because this is one source position, one pulse, a whole-grid time reversal rather than a local phase-conjugate mirror, and the maps also stored different amounts of energy before reversal (3.10 vs 2.85 vs 1.24), the comparison is suggestive only and does not by itself prove a general aperiodic advantage.
