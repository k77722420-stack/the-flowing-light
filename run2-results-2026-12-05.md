# AWR-PCO Run 2 — Linear's Test Round (Dec 5, 2026)

Code: `awr_pco_run2.py`. Numerics identical to Run 1 (verified by an exact
replication run: sum(Ez^2) pre-reversal = 3.1014 vs Run 1's
3.1014; peak Ez^2 = 0.553545 vs Run 1's 0.553545 — source
(45,100), aperiodic, whole-grid). Fill fractions: aperiodic 0.2441,
periodic 0.2441 (matched).

## Method, in plain words

Run 1 flipped the magnetic field everywhere at once — something no real
mirror can do — and measured success by the field at a single point. Run 2
keeps Run 1 as a reference and asks the harder questions Linear posed:

- **Three ways to reverse.** (1) *No reversal* — the wave just keeps going;
  whatever lands back on the starting spot in the second half is chance.
  (2) *Whole-grid reversal* — Run 1's everywhere flip. (3) *Aperture
  reversal* — a mirror that exists only on one edge of the box: during a
  first pass it records the wave arriving on a strip 80 cells tall on the
  right edge (first undamped column, 181); a second pass plays that
  recording backwards from the same strip, and we watch the original
  source point. That is the closest of the three to a real device.
- **More than one arrangement.** Each test runs on the aperiodic
  (quasicrystal) map and on the fill-matched periodic map, from three
  source positions, with the lattice in two alignments (shifted by
  (17,11) cells), so a lucky geometry can't fake the result.
- **An honest yardstick.** Energy is now the true field energy,
  eps_r*Ez^2 + Hx^2 + Hy^2 (Run 1 counted only Ez^2). "Returned energy"
  is that true energy inside a disk of radius 5 cells around the source,
  added up over the 40 steps after the focus peaks — it measures how
  much came back, how tightly, and for how long, in one number.
  The normalized focal dwell index = returned / pre-reversal total.
  (This metric was called "efficiency" in the original Run 2 write-up;
  it is renamed here following Linear's Run 2 review, because it sums
  the energy present in the disk step by step and can count the same
  energy repeatedly.) One caution about the index: the numerator adds
  focal energy up over ~40 time steps while the denominator is the
  total energy at one instant, so the index can exceed 1. It is a
  comparison index between runs, NOT a fraction of the energy
  recovered — no run recovers more energy than was sent out.
  Note: the refocus lands
  near the end of the run, so the 40-step window is sometimes cut short
  by the run's end — in the main matrix the nominal 40-step window in
  fact held only 24–26 samples (37 at 300×300). The "Steps integrated"
  column shows the true count for every row, and the clipping applies
  to all modes alike.
- **Robustness.** The primary configuration is rerun on a finer
  300x300 grid (same physical size and duration) and with the absorbing
  border's strength halved and doubled. If the aperiodic lead is real,
  it should survive both. (These reruns are a sensitivity check on the
  primary case, not a convergence study or validation across the full
  matrix.)
- The "none" mode was run only at the primary source position (both
  shifts, both maps) to keep the matrix focused; it is a control, and
  its baseline supports the conclusion at that position, not at
  untested positions.

## Results — main matrix (200x200)

#### Mode: whole-grid

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.189 | 104.5393 | 24 | 0.8655 | 11.3766 |
| periodic | (100, 100) | (0, 0) | 9.374 | 108.5618 | 24 | 0.8950 | 11.5813 |
| aperiodic | (70, 130) | (0, 0) | 2.571 | 25.1721 | 24 | 0.1265 | 9.7904 |
| periodic | (70, 130) | (0, 0) | 2.859 | 28.0227 | 24 | 0.1532 | 9.8031 |
| aperiodic | (140, 80) | (0, 0) | 2.652 | 26.4154 | 24 | 0.1365 | 9.9617 |
| periodic | (140, 80) | (0, 0) | 2.820 | 27.9158 | 24 | 0.1504 | 9.8980 |
| aperiodic | (100, 100) | (17, 11) | 4.767 | 44.9314 | 24 | 0.4224 | 9.4252 |
| periodic | (100, 100) | (17, 11) | 4.838 | 46.4378 | 24 | 0.4375 | 9.5995 |
| aperiodic | (70, 130) | (17, 11) | 4.431 | 41.7076 | 22 | 0.2115 | 9.4130 |
| periodic | (70, 130) | (17, 11) | 3.013 | 30.8887 | 24 | 0.1738 | 10.2535 |
| aperiodic | (140, 80) | (17, 11) | 2.616 | 25.1089 | 24 | 0.1267 | 9.5996 |
| periodic | (140, 80) | (17, 11) | 2.708 | 26.1947 | 24 | 0.1387 | 9.6747 |
| empty | (100, 100) | (0, 0) | 3.552 | 24.1475 | 24 | 0.2377 | 6.7977 |

#### Mode: aperture

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.189 | 23.1954 | 25 | 0.0457 | 2.5243 |
| periodic | (100, 100) | (0, 0) | 9.374 | 15.2798 | 25 | 0.0303 | 1.6300 |
| aperiodic | (70, 130) | (0, 0) | 2.571 | 1.8947 | 25 | 0.0048 | 0.7369 |
| periodic | (70, 130) | (0, 0) | 2.859 | 1.9180 | 25 | 0.0043 | 0.6710 |
| aperiodic | (140, 80) | (0, 0) | 2.652 | 17.1601 | 25 | 0.0563 | 6.4714 |
| periodic | (140, 80) | (0, 0) | 2.820 | 15.3364 | 25 | 0.0492 | 5.4377 |
| aperiodic | (100, 100) | (17, 11) | 4.767 | 8.2951 | 25 | 0.0213 | 1.7401 |
| periodic | (100, 100) | (17, 11) | 4.838 | 4.2356 | 25 | 0.0103 | 0.8756 |
| aperiodic | (70, 130) | (17, 11) | 4.431 | 9.7256 | 24 | 0.0193 | 2.1950 |
| periodic | (70, 130) | (17, 11) | 3.013 | 5.8144 | 26 | 0.0128 | 1.9301 |
| aperiodic | (140, 80) | (17, 11) | 2.616 | 13.3531 | 25 | 0.0397 | 5.1051 |
| periodic | (140, 80) | (17, 11) | 2.708 | 18.8720 | 25 | 0.0602 | 6.9702 |

#### Mode: none

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.189 | 0.1862 | 40 | 0.0005 | 0.0203 |
| periodic | (100, 100) | (0, 0) | 9.374 | 0.0965 | 19 | 0.0000 | 0.0103 |
| aperiodic | (100, 100) | (17, 11) | 4.767 | 0.0343 | 40 | 0.0000 | 0.0072 |
| periodic | (100, 100) | (17, 11) | 4.838 | 0.0026 | 3 | 0.0000 | 0.0005 |

## Results — robustness: 300x300 refinement

#### Mode: whole-grid

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (150, 150) | (0, 0) | 7.096 | 87.8504 | 37 | 0.2207 | 12.3799 |
| periodic | (150, 150) | (0, 0) | 7.246 | 85.8620 | 37 | 0.2303 | 11.8491 |

#### Mode: aperture

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (150, 150) | (0, 0) | 7.096 | 23.7447 | 37 | 0.0136 | 3.3461 |
| periodic | (150, 150) | (0, 0) | 7.246 | 16.1090 | 37 | 0.0090 | 2.2231 |

## Results — robustness: damping halved

#### Mode: whole-grid

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.385 | 110.0052 | 24 | 0.9083 | 11.7214 |
| periodic | (100, 100) | (0, 0) | 9.497 | 112.7984 | 24 | 0.9249 | 11.8770 |

#### Mode: aperture

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.385 | 22.0746 | 25 | 0.0435 | 2.3521 |
| periodic | (100, 100) | (0, 0) | 9.497 | 14.7432 | 25 | 0.0295 | 1.5524 |

## Results — robustness: damping doubled

#### Mode: whole-grid

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.034 | 100.5824 | 24 | 0.8339 | 11.1335 |
| periodic | (100, 100) | (0, 0) | 9.294 | 105.3581 | 24 | 0.8719 | 11.3359 |

#### Mode: aperture

| Map | Source | Shift | Pre-reversal true energy | Returned focal energy | Steps integrated | Peak Ez² at source | Normalized focal dwell index |
|---|---|---|---|---|---|---|---|
| aperiodic | (100, 100) | (0, 0) | 9.034 | 23.9826 | 25 | 0.0486 | 2.6546 |
| periodic | (100, 100) | (0, 0) | 9.294 | 15.1351 | 25 | 0.0303 | 1.6284 |

## Honest conclusion

- **Whole-grid reversal — the Run 1 lead does NOT survive.** With the true-energy metric, the aperiodic map beats the fill-matched periodic map in only 1 of 6 configurations, and every ratio sits between 0.92 and 1.01 — near parity across the six tested configurations, with the periodic map fractionally ahead in most arrangements. Worse for the original headline: judged by Run 1's own peak-Ez²-at-one-point metric at the new source positions, the periodic map wins 5 of 6 whole-grid configurations (e.g. at (100,100): periodic 0.895 vs aperiodic 0.866). Run 1's 47% lead was real at its one source position, (45,100) — the replication above confirms it — but the Run 1 lead didn't generalize to these configurations.
- **Aperture (local mirror) mode — a lead DOES appear here.** The aperiodic map leads in 5 of 6 configurations on the normalized index (ratios 1.10–1.99; the exception is source (140,80) with the shifted lattice, ratio 0.73, where the periodic map wins). On the unnormalized focal sum it leads in only 4 of 6: at (70,130) unshifted the periodic map's raw returned sum is slightly higher (1.9180 vs 1.8947) and the aperiodic map leads only after normalization — there, which map wins depends on the denominator. This is the opposite pattern from whole-grid: the aperiodic advantage shows up specifically in the device-relevant mode, where the mirror sees only part of the wave. One contrary configuration out of six, and an idealized mirror, keep this at "promising," not "proven."
- **The local mirror recovers far less, for both maps.** At the primary config, the aperture index is 2.52 (aperiodic) / 1.63 (periodic) against whole-grid's 11.38 / 11.58 — the aperture replay produced a lower focal index, as expected for a mirror that sees only one edge. (Incident energy on the strip was not measured in Run 2, so this says nothing directly about how much of the wave reached the strip.) The aperiodic lead in aperture mode is a lead within a much smaller recovered total.
- **No-reversal control:** with no reversal at all, returned focal energy in the second half is near zero (aperiodic index 0.0203, periodic 0.0103 at the primary config), confirming the refocus in the other modes is caused by the reversal, not by the wave wandering back on its own. The baseline was run only at the primary source position, so it supports this conclusion at that position, not at untested positions.
- **Robustness, whole-grid:** there is no whole-grid ranking to survive — the ratio wobbles around 1 under every perturbation (300x300 refinement: 1.045; halved damping: 0.987; doubled damping: 0.982, vs 0.982 at base settings). Near parity that flips sign when nudged is still near parity.
- **Robustness, aperture:** the primary-case ranking persisted under every perturbation — 300x300 refinement: ratio 1.505; halved damping: 1.515; doubled damping: 1.630 (base settings: 1.549). Same direction, similar size, finer grid and both boundary changes. This is a sensitivity check on the primary case, not a convergence result or validation across the full matrix — and it is the strongest statement Run 2 supports.
- **What remains unproven:** one aperture width and one boundary were tested; the strip is an idealized soft-source mirror with no nonlinear phase-conjugation physics; everything is still 2D, lossless-dielectric, and single-frequency-band. A surviving lead here is evidence the geometry helps in this sandbox — it is not yet evidence about a buildable device.

Total compute time: 16 s.
