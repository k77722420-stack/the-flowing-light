# AWR-PCO Run 8 — Bracket the Wide-Width Crossover (Dec 5, 2026)

Code: `awr_pco_run8.py`. Numerics and physical-setup machinery
copied from `awr_pco_run7.py` (identical solver, maps, damping,
focal mask, flux and dwell code; loss is zero throughout this
run). Before anything new ran, a verification run on the 200
grid at zero loss replicated Run 4's width-80 primary
matched-energy numbers exactly: right edge — aperiodic raw
inward energy 0.7565, matched focal sum 33.0352; periodic
0.5116 / 32.3705; left edge matched sums 31.9588 / 31.2148.

## Why this run exists

Linear's Run 7 review accepted Thread A within its tested
scope and the width-40 ranking as robust, and set the next
priority: **the wide-width regime**. The narrow-width ranking
is strong enough to carry forward; the consequential open
question is whether the apparent crossover — the width where
the matched-energy focal ordering flips from periodic (narrow)
to aperiodic (wide) — survives refinement. His prescription:
bracket it with a few fixed physical widths on either side,
hold the drive-matching rule fixed, and track delivery and
focal ratios separately at matched physical faces. His verdict
standard: if the near-unity ratios remain within grid and face
variation, report a **crossover interval** or an **unresolved
ordering**, not a threshold. A third geometry is the next test
of generality, not a substitute for resolving the current
cases.

## Method

- **Primary case only** (source (100,100) scaled, unshifted
  lattice), both edges, both maps. Zero loss.
- **Fixed physical widths 60, 70, 80, 90** (200-grid cell
  units; strip width in cells scales with N/200 — 60/70/80/90
  at 200, 90/105/120/135 at 300, 120/140/160/180 at 400), so
  the physical width is held fixed across grids. These bracket
  the apparent crossover of Run 4 (between 60 and 70 at 200)
  and Run 5 (between 70 and 80 at 300).
- **Grids 200 / 300 / 400**, Runs 5–7 refinement convention:
  physical domain [−4π, 4π]² at every N; step count, pulse and
  dwell window scale with N/200; pulse frequency scales with
  200/N; dt scaled at fixed CFL = 0.5; same physical duration.
- **Faces:** the standard physical face plus the faces one
  coarse (200-grid) cell deeper and shallower, tracked at the
  same physical positions on each grid (face x positions are
  listed with each grid's tables).
- **Drive-matching rule FIXED throughout:** matched inward
  Poynting energy — the Run 4 rule — applied per width, grid
  and face: each map's replay is rescaled so both deliver the
  same measured inward energy at that face before focal sums
  are compared.
- **Delivery ratio and matched focal ratio are reported
  separately** for every width × grid × face × edge. The
  delivery ratio is the raw-replay inward flux (aperiodic /
  periodic) at that face. Matched focal ratios at the standard
  face come from actual rescaled re-runs; at the neighbour
  faces they are computed from the raw multi-face replay
  (exact under the solver's linearity in drive amplitude).
  The standard-face re-runs check the identity: the analytic
  and re-run matched ratios agree at the standard face in all
  24 configurations (largest difference 4.4×10⁻¹⁶ — the
  identity is algebraic, not fitted). That agreement
  validates the normalization calculation in the cases
  checked; it does not validate the choice of face.
- Fill fractions (total inclusion area): aperiodic 0.2441
  (200), 0.2444 (300), 0.2445 (400), periodic matched on each
  grid — the same steady areas as Run 7.

## Tables

Ratios are aperiodic / periodic. A ratio > 1 favours the
aperiodic map; < 1 favours the periodic map.

### Grid 200

Faces (physical x): deeper = ±10.104, std = ±10.230, shallower = ±10.356.

Delivery ratio (raw-replay inward flux A/P):

| Width | Edge | Deeper face | Std face | Shallower face |
|---|---|---|---|---|
| 60 | right | 1.3532 | 1.4830 | 1.4760 |
| 60 | left | 1.3214 | 1.4276 | 1.4574 |
| 70 | right | 1.4702 | 1.6050 | 1.6422 |
| 70 | left | 1.4297 | 1.5416 | 1.5869 |
| 80 | right | 1.3766 | 1.4786 | 1.5233 |
| 80 | left | 1.3456 | 1.4332 | 1.4717 |
| 90 | right | 1.3017 | 1.3855 | 1.4319 |
| 90 | left | 1.2774 | 1.3507 | 1.3867 |

Matched focal ratio (matched inward Poynting energy A/P):

| Width | Edge | Deeper face | Std face | Shallower face |
|---|---|---|---|---|
| 60 | right | 1.0711 | 0.9774 | 0.9820 |
| 60 | left | 1.0743 | 0.9944 | 0.9740 |
| 70 | right | 1.0977 | 1.0055 | 0.9828 |
| 70 | left | 1.0975 | 1.0178 | 0.9888 |
| 80 | right | 1.0961 | 1.0205 | 0.9905 |
| 80 | left | 1.0905 | 1.0238 | 0.9971 |
| 90 | right | 1.0739 | 1.0090 | 0.9762 |
| 90 | left | 1.0685 | 1.0105 | 0.9843 |

### Grid 300

Faces (physical x): deeper = ±10.087, std = ±10.255, shallower = ±10.339.

Delivery ratio (raw-replay inward flux A/P):

| Width | Edge | Deeper face | Std face | Shallower face |
|---|---|---|---|---|
| 60 | right | 1.2534 | 1.3579 | 1.3548 |
| 60 | left | 1.2352 | 1.3200 | 1.3586 |
| 70 | right | 1.4190 | 1.5353 | 1.5637 |
| 70 | left | 1.3929 | 1.4879 | 1.5391 |
| 80 | right | 1.3675 | 1.4597 | 1.4878 |
| 80 | left | 1.3462 | 1.4231 | 1.4624 |
| 90 | right | 1.3186 | 1.3966 | 1.4269 |
| 90 | left | 1.3028 | 1.3696 | 1.4047 |

Matched focal ratio (matched inward Poynting energy A/P):

| Width | Edge | Deeper face | Std face | Shallower face |
|---|---|---|---|---|
| 60 | right | 1.0167 | 0.9385 | 0.9406 |
| 60 | left | 1.0222 | 0.9565 | 0.9294 |
| 70 | right | 1.0627 | 0.9822 | 0.9644 |
| 70 | left | 1.0663 | 0.9982 | 0.9650 |
| 80 | right | 1.0713 | 1.0037 | 0.9847 |
| 80 | left | 1.0721 | 1.0142 | 0.9869 |
| 90 | right | 1.0659 | 1.0063 | 0.9850 |
| 90 | left | 1.0660 | 1.0140 | 0.9887 |

### Grid 400

Faces (physical x): deeper = ±10.078, std = ±10.204, shallower = ±10.330.

Delivery ratio (raw-replay inward flux A/P):

| Width | Edge | Deeper face | Std face | Shallower face |
|---|---|---|---|---|
| 60 | right | 1.2277 | 1.2273 | 1.3648 |
| 60 | left | 1.2090 | 1.2084 | 1.3639 |
| 70 | right | 1.3890 | 1.3837 | 1.5539 |
| 70 | left | 1.3615 | 1.3556 | 1.5263 |
| 80 | right | 1.3388 | 1.3323 | 1.4741 |
| 80 | left | 1.3158 | 1.3089 | 1.4465 |
| 90 | right | 1.2925 | 1.2866 | 1.4138 |
| 90 | left | 1.2754 | 1.2694 | 1.3899 |

Matched focal ratio (matched inward Poynting energy A/P):

| Width | Edge | Deeper face | Std face | Shallower face |
|---|---|---|---|---|
| 60 | right | 1.0253 | 1.0257 | 0.9223 |
| 60 | left | 1.0287 | 1.0292 | 0.9119 |
| 70 | right | 1.0623 | 1.0663 | 0.9495 |
| 70 | left | 1.0650 | 1.0696 | 0.9500 |
| 80 | right | 1.0684 | 1.0736 | 0.9704 |
| 80 | left | 1.0693 | 1.0748 | 0.9726 |
| 90 | right | 1.0599 | 1.0647 | 0.9689 |
| 90 | left | 1.0605 | 1.0655 | 0.9731 |

## Verdict

**Delivery: there is no delivery crossover anywhere in the
bracket.** All 72 delivery ratios (4 widths × 3 grids ×
3 faces × 2 edges) are above 1 — range 1.2084–1.6422,
smallest observed ratio 1.208. The aperiodic map delivers
more inward energy than the periodic map at every tested
width, on every grid, at every face, on both edges. The
delivery **ranking** is thereby strengthened across the
tested grids, faces, widths and edges. The delivery
**magnitude** is not established as converged, and the
coupling interpretation is not strengthened. (These are
the verified delivery measurements of Runs 5–6, here
extended across the bracket; they are not converged
estimates.)

**Focal: the ordering flips with the measurement face at
every width.** The face structure is systematic, not noisy:

- At the **deeper face**, all 24 matched focal ratios are
  above 1 (1.0167–1.0977): aperiodic ordering.
- At the **shallower face**, all 24 matched focal ratios are
  below 1 (0.9119–0.9971): periodic ordering.
- At the **standard face**, the ordering flips with width —
  but where it flips depends on the grid. At 200 it flips
  between widths 60 and 70 (0.977/0.994 → 1.006/1.018). At
  300 it flips between widths 70 and 80 (0.982/0.998 →
  1.004/1.014). At 400 it does not flip inside the bracket at
  all: width 60 is already 1.026/1.029 and the ratios rise to
  ≈ 1.07 at widths 70–80.

The face variation within a single width, grid and edge
(observed spread across the three faces) is 0.08–0.12 — for
example width 60, right edge: 0.977–1.071 at 200 (spread
0.094) and width 60, left edge: 0.912–1.029 at 400 (spread
0.117). That spread is larger than the standard-face ratios'
distance from 1 at nearly every width. The grid variation at
the standard face is of the same size (observed spread
across the three grids: 0.055–0.087 depending on width) and
is non-monotone in the grid at every width — e.g. width 70,
right edge: 1.006 (200) → 0.982 (300) → 1.066 (400).

**By Linear's standard, there is no threshold.** A threshold
requires the ordering to be consistent and outside the
variation on all grids and faces. Instead, at every width in
the bracket the two neighbour faces disagree about the
ordering on every grid: the ordering is not resolved at any
single width once the face is allowed to move one coarse
cell. The reported result is therefore: **no
face-independent crossover was resolved over widths 60–90.**
Throughout the bracket, the shallower face favors the
periodic map and the deeper face favors the aperiodic map,
while the standard-face crossing does not hold its location
under refinement — it moves non-monotonically (between
60–70 at 200, between 70–80 at 300, below the bracket at
400), so refinement does not localize it; at the finest grid
the apparent standard-face crossing has left the bracket
entirely. What the bracket establishes is that, at these
resolutions, the wide-width focal ordering is a joint
function of width, grid and face — not a width threshold.

**Delivery and focal ratios do not cross at the same
widths.** The delivery ratio never crosses in the bracket
(it is one-sided, aperiodic ahead everywhere). The focal
ordering reverses after matching total inward Poynting
energy, even though the delivery ordering does not. The
matching removes the difference in total inward energy; it
does not remove differences in the energy's spatial or
temporal distribution. There is no width at which the two
ratios cross together.

## Honest conclusion — Run 8

- **The apparent wide-width crossover does not survive
  refinement as a threshold.** Bracketed at fixed physical
  widths 60–90 on three grids with the drive-matching rule
  held fixed, the matched focal ordering is unresolved at
  every width in the bracket: the deeper and shallower
  physical faces give opposite orderings everywhere, and the
  standard-face crossover moves non-monotonically with the
  grid (60–70 at 200, 70–80 at 300, below 60 at 400). The
  correct report is that no face-independent crossover was
  resolved over widths 60–90 — not a crossover width. This
  confirms, with the bracket Linear prescribed, the Run 4–5
  position: the wide-width lead and crossover location remain
  withdrawn as resolved claims.
- **Delivery remains one-sided in the aperiodic map's
  favour** across the whole bracket (ratios 1.21–1.64, all
  grids, faces and edges) — a verified measurement for the
  tested setups. The delivery ranking is strengthened
  across the tested grids, faces, widths and edges; the
  magnitude is not established as converged, the coupling
  interpretation is not strengthened, and interpretation
  stays capped at "consistent with a coupling
  contribution."
- **Unchanged caveats:** the narrow-width periodic lead
  (width 40 robust; width 50 carried as a band) is untouched
  by this run; the strip remains an idealized Ez-only source;
  the medium is still 2D. Per Linear's ordering, a third
  geometry is the next test of generality — it is not a
  substitute for the result above, which stands on the
  current cases: in the wide-width regime there is, at these
  resolutions, no resolvable ordering to generalize yet.

Total compute time: 94.9 s.
