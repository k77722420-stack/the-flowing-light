# The Flowing Light — AWR-PCO (Aperiodic Wave-Routing & Phase-Conjugate Orchestration)

Developed by Ken Blum with Gemini. Simulation verified by execution by Lux.

## What this is

AWR-PCO is a research architecture and working simulation exploring a different way to handle light: instead of trying to trap photons inside closed reflective cavities — where any material wall eventually introduces scattering, absorption, and thermal dissipation — it treats light as a transient, high-speed carrier wave. By combining aperiodic lattice geometry with optical phase conjugation, the system routes, shapes, and refocuses wave packets *in flight*, maximizing coherent dwell time and spatial precision without requiring permanent physical confinement.

This repository contains the architecture document, a self-contained 2D FDTD (finite-difference time-domain) simulation of wave propagation and phase-conjugate refocusing inside an aperiodic refractive array, a fill-matched control test comparing aperiodic vs. periodic vs. empty media, and a heatmap animation of the aperiodic run.

## Honest status

Read this before the claims:

- **This is a working 2D sandbox, not a proven device.** It demonstrates wave behavior in a simplified numerical model.
- **The simulation performs whole-grid time reversal, not a local phase-conjugate mirror.** At the reversal step the code flips the sign of the magnetic field everywhere at once (H → −H), inverting the Poynting vector so the scattered wavefront retraces its path to the source. The architecture's Layer 3 describes a *local* phase-conjugate mirror at a boundary (four-wave mixing in a nonlinear medium) — same family of physics, different device. The story and the code do not fully match yet.
- **Run 1's control result is one configuration — and Run 2 showed it does not generalize.** Run 1 was one source position, one pulse, scored by a single-point peak, and the three maps also stored different amounts of energy before reversal. Run 2 (below) retested the claim across source positions and lattice alignments with a stricter energy metric: the whole-grid aperiodic lead does not hold in general. The Run 1 lead didn't generalize to the configurations Run 2 tested.
- **A narrower lead survives in the device-relevant mode.** Run 2's local aperture test — a time-reversal mirror on one boundary strip, the closest this sandbox gets to the architecture's Layer 3 — favors the aperiodic map in 5 of 6 configurations on the normalized focal dwell index (4 of 6 on the unnormalized focal sum), and the primary-case ranking persisted under grid refinement and damping changes — a sensitivity check, not validation across the full matrix. Absolute recovery through one edge is far lower than whole-grid reversal for both maps.
- **Run 3 narrowed the surviving claim further — and found its mechanism.** With two aperture locations, raw and equal-drive replay, and a fixed full 40-step window, the primary-case aperture lead turns out to be primarily a refocusing-per-squared-drive effect — not better coupling — and the primary ranking repeated on the two tested edges. But the lead is width-dependent (at aperture width 40 the ranking reverses completely, in the periodic map's favor) and case-dependent (the periodic map wins both channels in the shifted case, and one case is a genuine dead heat). See the Run 3 section below.
- **Run 4 replaced the drive-norm bookkeeping with physical energy — and the large refocusing claim did not survive it.** With Poynting-flux bookkeeping and replay energies matched physically, the primary-case wide-width aperiodic advantage shrinks to 0.6–2.4% (ratios 1.006–1.024 at widths 70–80), the primary crossover is observed, not robust, the width bracket does not transfer to the other cases, and strip position matters at least as much as strip width. What survives is the raw rankings and the narrow-aperture periodic win at widths 40–50. See the Run 4 section below.
- **Status: promising, not proven.** Still a 2D sandbox with an Ez-only soft-source replay from zero fields. With physical bookkeeping, neither lattice owns the aperture regime — some per-unit-energy differences are substantial (0.67 at primary width 40; 1.66 on the flip case's left edge) — and cases remain where the periodic map wins outright. Loss (uniform absorption) is the next test and is still untested. Nothing here is a device claim.

## Run 1 — control test results (December 5, 2026)

Identical simulation (`awr_pco_sim.py`: 200×200 FDTD TMz grid, 420 steps, H-field sign flip at step 210, same source, same damping border). Only the permittivity map changed between runs. The periodic map was constructed with the same ε contrast (1.0 / 1.35) and a threshold chosen so its high-ε fill fraction matches the aperiodic map exactly (0.2441 both). Script: `awr_pco_controls.py`. Full record: `control-results-2026-12-05.md`.

| Run | Pre-reversal total energy | Peak reconverged Ez² at source |
|---|---|---|
| Aperiodic (original) | 3.1014 | **0.553545** |
| Periodic (fill-matched) | 2.8473 | 0.375541 |
| Empty (ε = 1.0) | 1.2356 | 0.115691 |

The aperiodic run reproduces the verified baseline exactly (0.553545). **Baseline run** (`awr_pco_sim.py`, aperiodic map): total field energy just before reversal **3.1014**; peak reconverged Ez² at the source after reversal **0.553545**. The aperiodic run was also rendered as a heatmap animation (`awr-pco-heatmap.mp4`); `reconvergence-check.png` is a still frame from near the reconvergence peak, showing the field collapsed back onto the source point.

## Run 2 — Linear's test round (December 5, 2026)

Run 2 was designed from an independent review of Run 1 — see [Linear's review](linear-review-2026-12-05.md) — and executed the same day. Script: `awr_pco_run2.py`. Full record: [run2-results-2026-12-05.md](run2-results-2026-12-05.md).

Run 2 compares three reversal modes — no reversal, whole-grid reversal, and local aperture reversal (a time-reversal mirror on one boundary strip, which only ever sees the field that reaches it — the device-relevant test) — across 3 source positions × 2 lattice alignments, aperiodic vs. the same fill-matched periodic map. The metric is true energy (ε·Ez² + H²): the energy returned into a focal disk of radius 5 cells around the source, integrated over a 40-step window, divided by the total true energy just before reversal — a ratio called the **normalized focal dwell index** (renamed from "efficiency" following Linear's Run 2 review; see [linear-review-run2-2026-12-05.md](linear-review-run2-2026-12-05.md)).

- **Whole-grid mode: the Run 1 lead does not generalize.** Aperiodic/periodic normalized focal dwell index ratios run 0.92–1.01 — near parity across the six tested configurations — and the aperiodic map wins only 1 of 6. The Run 1 lead didn't generalize to these configurations.
- **Aperture mode: an aperiodic lead appears.** The aperiodic map wins 5 of 6 configurations on the normalized index, with ratios of 1.10–1.99 (on the unnormalized focal sum it wins 4 of 6 — at source (70,130) unshifted, which map wins depends on the denominator). The primary-case ranking persisted under grid refinement to 300×300 (ratio 1.505) and under halved (1.515) and doubled (1.630) boundary damping — a sensitivity check on the primary case, not a convergence result or validation across the full matrix. One configuration goes the other way: source (140,80) with the shifted lattice, ratio 0.73.
- **Absolute recovery through one edge is far lower.** In aperture mode both maps return much less energy than in whole-grid mode — the aperture replay produced a lower focal index. The aperture result is about the aperiodic-vs-periodic ranking, not about high absolute recovery.
- **The no-reversal control returned ≈ 0**, confirming the refocus is caused by the reversal, not by the lattice alone.

Status: promising, not proven — 2D, one aperture width, idealized soft-source mirror.

## Run 3 — placement, coupling, or refocusing? (December 5, 2026)

Run 3 was designed from Linear's review of Run 2 — see [linear-review-run2-2026-12-05.md](linear-review-run2-2026-12-05.md) — and executed the same day. Script: `awr_pco_run3.py`. Full record: [run3-results-2026-12-05.md](run3-results-2026-12-05.md).

Run 2 left one question open: the aperture lead could come from the aperiodic map sending more signal to the mirror strip (coupling), from where the strip sits (placement), or from refocusing better for the same replayed energy. Run 3 separates the three. It tests two aperture locations — the Run 2 right-edge strip and a centered strip on the opposite (left) edge, same width 80 — across three cases (primary: source (100,100), unshifted; shifted: source (140,80) with lattice shift (17,11); flip case: source (70,130), unshifted), each under raw replay and equal-drive replay (both maps rescaled to the same squared replay drive norm — the quantity Run 3 originally called “inward replay energy”; per Linear's Run 3 review it is a squared drive norm, not physical energy, so Run 3's comparison is described as focal dwell per squared replay drive). The focal window is a fixed, full 40 steps at the expected arrival — no clipped windows.

- **Primary case: refocusing, not coupling, not placement.** The aperiodic map couples only slightly more signal into the strip (recorded strip-energy ratios 1.06 right edge / 1.05 left), but refocuses far better per squared replay drive: focal dwell per squared drive ratios 1.42 (right) / 1.40 (left), and the equal-drive focal sums confirm the same 1.42. The primary ranking repeated on the two tested edges.
- **Shifted case: the periodic map wins both channels.** At the near edge the periodic map captures 22% more strip energy *and* refocuses better per squared replay drive (0.5815 vs. 0.5078); equal-drive replay narrows its lead but does not remove it. This periodic win is real, not a normalization artifact. At the far edge the two maps are near parity (1.02 / 1.02), and both capture little.
- **Flip case, right edge: a genuine dead heat.** Coupling ratio 0.983, refocusing-per-squared-drive ratio 1.003. The periodic map wins the raw focal sum; the aperiodic map wins the pre-reversal-normalized index only because its forward pass stored less energy. Run 2's flip in this configuration was purely the denominator, as Linear suspected. (On the left edge, which captures about 2.3× more signal for both maps, the aperiodic map leads modestly: 1.05 coupling / 1.12 refocusing.)
- **Width sweep: the ranking follows aperture width.** At width 40 the result reverses completely — the periodic map captures ~1.8× more strip energy *and* refocuses better per squared replay drive (0.4300 vs. 0.2777), on both edges. At width 120 — tested in the primary case only — the aperiodic lead persists (refocusing ratios 1.28 / 1.27).

**Summary (Linear's wording, from his Run 3 review):** In the primary configuration, the aperiodic map produced more focal dwell per squared replay drive at widths 80 and 120 on both tested edges; the periodic map led at width 40 on both. At width 80, the aperiodic map also led modestly on the left edge of the denominator-flip case, while the right edge was near parity. In the shifted case, the periodic map led on the near edge and the far edge was near parity.

Still promising, not proven: the replay is an Ez-only soft source starting from zero fields, "incident energy" is recorded Ez² on the strip rather than a true Poynting flux, and everything is 2D.

## Run 4 — physical bookkeeping and the width bracket (December 5, 2026)

Run 4 was designed from Linear's review of Run 3 — see [linear-review-run3-2026-12-05.md](linear-review-run3-2026-12-05.md) — and executed the same day. Script: `awr_pco_run4.py`. Full record: [run4-results-2026-12-05.md](run4-results-2026-12-05.md).

Run 3's replay comparison was normalized by a squared drive norm, which is not physical energy. Run 4 replaces that bookkeeping with Poynting flux: inward and outward energy flux integrated at a face one cell inside the mirror strip (S_x = −Ez·Hy), with the discrete source work logged as a cross-check. Each map's replay is then rescaled so both maps deliver the *same measured inward energy* before their refocusing is compared; every matched-energy rescale hit its target within ±0.001% (a check on how closely the energy targets were matched, not an uncertainty bound on the focal ratios). Run 4 brackets the aperture-width crossover in the primary case (widths 40, 50, 60, 70, 80, both edges), tests whether that bracket transfers to the shifted and flip cases, shifts the strip ±20 cells along the edge at width 60, and records the full focal trace.

- **Primary case: a crossover is observed — not robust — and the margins collapse.** In raw replay the winner changes between widths 50 and 60 on both edges. At matched inward energy the crossover moves to between 60 and 70: the periodic map wins width 40 (ratio 0.67), width 50 (0.84–0.86), and width 60 narrowly (0.977 / 0.994); the aperiodic map wins only widths 70–80, and only by 1.006–1.024. Run 3's headline number — 1.42 focal dwell per squared replay drive — becomes **1.02 per unit of inward Poynting energy**. Most of the raw wide-width aperiodic lead was energy delivery, not refocusing: the aperiodic replay delivers 1.43–1.48× more inward energy through the same strip, on only a ~1.10× advantage in the incident flux that reaches the strip.
- **The bracket does not transfer.** In the shifted case, the periodic map's raw win at every width on the near edge *reverses* at matched energy (aperiodic ratios 1.03–1.07 at all widths). In the flip case there is no width crossover at all: the periodic map wins every width on the right edge (0.85–0.92) and the aperiodic map wins every width on the left edge (1.05–1.66). Outside the primary case, the winner is set by the case and the edge, not by the width.
- **Strip position matters at least as much as strip width.** At width 60 in the primary case, shifting the strip ±20 cells along the edge flips the raw winner from aperiodic (centered) to periodic on both edges, and flips the incident-flux ranking with it (1.05 centered → 0.80 shifted); at matched energy the periodic map wins at all three positions. Which part of the wavefront the mirror samples matters at least as much as how much of it.
- **Focal window check.** All six focal traces (widths 40/60/80, both maps, primary case, right edge) peak at step 395 — the expected arrival step — with the focus entirely inside the fixed 40-step window; the largest out-of-window value is under 10% of peak. In other words, the window contains the main arrival and its full above-half-max interval in all six traces. The trace plot (`run4-focal-trace.png`) is not in this repo yet: the connector push path carries text only, so the PNG still has to be added another way.

What survives: the raw rankings, and the narrow-aperture periodic win — at widths 40–50 the periodic map's per-unit-energy lead is the most solid per-unit-energy result in the run. What does not survive: the large refocusing-per-unit-energy claim. With physical bookkeeping, neither lattice owns the aperture regime; the outcome is a joint function of case, edge, width, and strip position. Some per-unit-energy differences are substantial (0.67 at primary width 40; 1.66 on the flip case's left edge); it is the primary wide-width aperiodic advantage specifically that shrinks to 0.6–2.4% after matching inward energy. In Linear's wording: in the primary case, periodic replay has the clearest advantage per unit inward energy at widths 40–50, the measured ordering reverses between widths 60 and 70 on both edges, and the large Run 3 advantage does not survive inward-energy normalization. Loss remains untested — uniform absorption, identical in both maps and applied in both passes, is next in Linear's ordering.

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
