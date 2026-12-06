# AWR-PCO Run 10 — The Toroidal Loop Test (Dec 6, 2026)

Code: `awr_pco_run10_toroidal.py`. Loss is zero throughout.
**Status: executed, NOT pushed, NOT published — queued behind
Run 9 for Linear's review.**

---

## Pre-committed design (fixed in the script header before execution)

- **The one change vs Runs 4–9:** the boundary. The damping
  border is removed and the field updates wrap on all four
  edges — what exits right re-enters left, same top/bottom.
  The flat grid is the torus. The wrapped update is the
  established stencil with rolled differences: identical on
  every interior cell; the seam cells take the wrapped
  difference instead of sitting frozen.
- **Maps:** aperiodic primary + periodic fill-matched control
  (fill 0.2441 at grid 200, 0.2444 at grid 300, both maps).
- **Geometry:** the primary case — source at the domain
  centre, aperture strip on the right at the Runs 4–8
  column, strip widths **40 and 80** (the two known
  regimes). One forward pass per (grid, map) records the
  width-80 strip; the width-40 recording is its central
  slice. Each replay injects the recording time-reversed
  for the standard duration, then circulates freely.
- **Trip, defined operationally:** the refocus is expected
  at replay step t0 = (steps − 1) − int(pulse centre) (the
  established expected-return step; t0 = 394 at grid 200,
  592 at grid 300). A trip is one full domain crossing,
  T = 2N steps. Trip k is the established dwell window
  (40 steps at 200, 60 at 300) centred at t0 + (k−1)·T,
  k = 1..10. Per trip: the **normalized focal dwell index**
  (window-mean focal energy in the standard focal disk /
  pre_true, the established normalization), the in-window
  peak and its step, and the total field energy (window
  mean and centre sample).
- **Form A — circulation alone:** no intervention after the
  replay injection.
- **Form B — circulation sustained:** after each trip window
  k = 1..9 closes, the source re-injects the original drive
  pulse shape scaled by the pre-committed amplitude fraction
  **f = 0.25**, over the standard pulse duration. Added
  energy is accounted by differencing against Form A
  (see V4 — two local metering formulas were tried first
  and failed; that failure is part of this record).
  **Linear's correction (Dec 6 review):** that differencing
  yields a **net energy difference** (Form B − Form A),
  not an independent measurement of source work; where the
  per-push values and the final-energy difference come from
  the same energy traces, their ≤2.5% agreement is an
  accounting consistency check, not independent validation.
- **Floor (reporting flag, fixed in advance):** a trip whose
  index falls below 1% of its configuration's trip-1 index
  is flagged "below floor."
- **Grid 300** was included by the mechanical rule fixed in
  the header (projected total 46 s vs the 600 s budget).
- Supplementary only: focal energy sampled every 10 steps
  across each replay (the "trace"), to show where the
  largest returns actually land relative to the windows.

## Verification (before any Run 10 number)

- **V1 — regression.** The Run 8 code path (definitions
  exec'd from `awr_pco_run8.py`) replicated Run 4's width-80
  primary matched numbers exactly (inward 0.7565 / 0.5116;
  matched focal sums 33.0352 / 32.3705). Pass.
- **V2 — the wrap.** On the empty map, a delta initial
  condition and the same delta translated by half the grid
  in axis 1 were evolved 160 steps with the wrapped solver.
  Max deviation between the shifted run and the exact roll
  of the base run: **0.0** — the wrap is exact to machine
  precision (the solver is linear; the empty map is
  translation invariant). Pass. (The delta run's naive
  energy sum read 1.000 → 1.374 over those 160 steps: that
  sum is the staggered scheme's oscillating energy measure
  and a broadband delta samples its swing, it is not
  growth — the shifted run is bit-identical, and in the
  actual narrowband runs the window-mean energy is flat
  to 0.1–0.2%, see V3.)

## Sanity checks

- **V3 — Form A energy.** With no boundary and no loss,
  the total field energy must not drain or grow. Window-mean
  total energy across all 10 trips: spread **0.1–0.2%** in
  every one of the 8 Form A configurations (e.g. grid 200,
  width 80, aperiodic: 8.799–8.804 around a mean of 8.80).
  Energy is conserved essentially exactly — nothing leaves,
  because there is nowhere for it to leave. The centre
  samples oscillate ±~10% around the window means (trip
  centres are not phase-locked to the field period, so a
  centre sample catches the staggered sum at a random
  phase); the window means are the conservation measure
  and they are flat. **Pass.**
- **V4 — Form B energy accounting.** Closed **by
  differencing**: Form B is identical to Form A until the
  first push and the homogeneous scheme conserves energy
  (V3), so per-push added energy = Form B window-mean
  increment − Form A increment over the same interval.
  Per-push added energies are steady (**+0.4 to +0.9**;
  means ≈ +0.65 at grid 200, ≈ +0.52 at grid 300), and the
  differenced totals match the final-energy differences
  E_B(final) − E_A(final) to **≤ 2.5%** in all 8
  configurations (totals **+4.5 to +6.6**). **Pass, by
  differencing** — with Linear's Dec 6 qualification: the
  per-push values are **net energy differences**, and the
  ≤2.5% agreement is an **accounting consistency check**
  on the same traces, **not independent validation**. Both local metering formulas FAILED as
  standalone meters and their failure is recorded, not
  hidden: replay8's work convention (inj · Ez_after) reads
  a consistent **3.39–3.54× low** in all eight
  configurations (metered totals 1.33–1.86 against true
  4.5–6.6) — it belongs to the strip-replay bookkeeping
  and does not transplant to a point source; and the local
  Ez²-difference formula, expected to be exact, is
  **sign-indefinite** here (per-configuration totals −0.37
  to −4.48 while the energy rose), because in this
  staggered scheme a soft source's energy enters through
  the same-step H coupling and the cross-time structure
  of the conserved energy, not through the local Ez² jump.
  The design (fraction, timing, waveform) was never
  touched — metering does not feed back into the field —
  and the script header documents the correction.

## Results

### Trip 1 — the torus refocus, in the known regimes

Trip 1 is the standard phase-conjugate refocus, measured
the established way, on the torus. (Same drive for both
maps, each normalized by its own pre_true — these are
**not** the matched-inward-energy ratios of Runs 4–8 and
must not be quoted as such.)

| Grid | Width | Aperiodic | Periodic | A/P |
|---|---|---|---|---|
| 200 | 40 | 0.0215 | 0.0886 | 0.24 |
| 200 | 80 | 0.1684 | 0.1221 | 1.38 |
| 300 | 40 | 0.0192 | 0.0821 | 0.23 |
| 300 | 80 | 0.1464 | 0.1101 | 1.33 |

The known pattern, restated in the new geometry: at
width 40 the periodic map's trip-1 refocus is ~4× the
aperiodic map's; at width 80 the aperiodic map leads by
~1.3–1.4×. Nothing about trip 1 is new — it is the control
that says the torus rig is measuring the same system.

### The headline — the refocus does not survive one trip

At trip 2, the dwell index collapses in **every**
configuration — by ÷7.4 (periodic, width 40, grid 200) to
÷105 (aperiodic, width 80, grid 200). Trips 2–10 do **not**
form a decay curve: they are **background-level
fluctuations with occasional periodic bumps** (Linear's
wording, Dec 6) — values 0.0004–0.013 with no monotone
trend, in-window peaks scattered across the full window
width, and per-trip A/P ratios scattering 0.03–1.64 with
no stable ordering. The level is of the order of the
equipartition estimate (total energy × focal-disk area
fraction / pre_true ≈ 0.001–0.002) — not every value
lands in that band — i.e. trips 2–10 are the conserved
energy sloshing through the focal disk as **background**,
not returning as a focus. The supplementary
trace agrees: the largest focal event of the entire replay
is the trip-1 refocus in 14 of 16 configurations (the two
exceptions are Form B pushes radiating from the source
inside the focal disk — direct deposit, not a return).

The energy, meanwhile, is all still there (V3: conserved
to 0.1–0.2% over all 10 trips). **The focal dwell
collapses after one circuit, consistent with loss of
phase alignment at the focus** (Linear's wording, Dec 6 —
this is a negative result about focal dwell, not a direct
measurement of phase coherence): after one crossing,
lattice dispersion and the multiplicity of path lengths
have scrambled the phases past any spontaneous
re-formation of the focus at the pre-committed return
times. The one partial exception is
the periodic map, whose regular path lengths re-phase
occasionally — visible as isolated bumps (grid 300, trips
3 and 9, both widths, index ≈ 0.012–0.013, ~15% of its
trip-1 value; grid 200 width 40, trip 7, 0.0104). The
aperiodic map shows no such bumps above its floor.

**So the toroidal test's answer is negative, and cleanly
so: closing the loop preserves the energy essentially
perfectly, and there is no sustained refocus after a
single trip — occasional partial returns (the periodic
bumps) aside — for both maps. There is no aperiodic
circulation advantage in trips 2–10, because there is no
sustained refocus there to have an advantage in.**

### Form B — the pushes raise the floor; they do not restore the focus

The nine pushes add a steady, fully accounted +0.4 to
+0.9 energy each (V4), raising total field energy by
+60% to +270% by trip 10 depending on configuration. The
focal consequence is exactly what the accounting predicts
and no more: later-trip indices sit higher than Form A's
(trip-10 retention ×0.030–0.225 of trip 1 in Form B vs
×0.015–0.069 in Form A), tracking the raised background
energy density. Trip 2 collapses in both forms
(Form B's trip-2 index equals Form A's to ~3 decimals in
most configurations — the first push's energy has spread
around the torus long before trip 2's window). An energy
push at the source is not a re-phasing: **sustaining the
energy does not sustain the focus.** What a per-trip
restoration would have to restore is the phase
relationship — e.g. a fresh phase-conjugation per trip —
which is a different mechanism from the one tested here
and remains untested.

### Tables

Normalized focal dwell index per trip (trips 1–10).
A = circulation alone, B = circulation sustained.

**Grid 200, width 40**

| Trip | A: aper | A: per | A ratio | B: aper | B: per | B ratio |
|---|---|---|---|---|---|---|
| 1 | 0.0215 | 0.0886 | 0.24 | 0.0215 | 0.0886 | 0.24 |
| 2 | 0.0004 | 0.0119 | 0.03 | 0.0004 | 0.0120 | 0.03 |
| 3 | 0.0006 | 0.0037 | 0.16 | 0.0007 | 0.0037 | 0.19 |
| 4 | 0.0004 | 0.0017 | 0.23 | 0.0008 | 0.0018 | 0.43 |
| 5 | 0.0007 | 0.0027 | 0.26 | 0.0017 | 0.0029 | 0.58 |
| 6 | 0.0012 | 0.0054 | 0.23 | 0.0035 | 0.0080 | 0.43 |
| 7 | 0.0006 | 0.0104 | 0.06 | 0.0028 | 0.0129 | 0.21 |
| 8 | 0.0007 | 0.0043 | 0.16 | 0.0015 | 0.0066 | 0.23 |
| 9 | 0.0008 | 0.0045 | 0.17 | 0.0028 | 0.0111 | 0.25 |
| 10 | 0.0008 | 0.0061 | 0.14 | 0.0048 | 0.0092 | 0.53 |

**Grid 200, width 80**

| Trip | A: aper | A: per | A ratio | B: aper | B: per | B ratio |
|---|---|---|---|---|---|---|
| 1 | 0.1684 | 0.1221 | 1.38 | 0.1684 | 0.1221 | 1.38 |
| 2 | 0.0016 | 0.0119 | 0.13 | 0.0016 | 0.0120 | 0.13 |
| 3 | 0.0017 | 0.0036 | 0.48 | 0.0020 | 0.0035 | 0.56 |
| 4 | 0.0029 | 0.0023 | 1.24 | 0.0040 | 0.0024 | 1.64 |
| 5 | 0.0025 | 0.0028 | 0.88 | 0.0036 | 0.0030 | 1.20 |
| 6 | 0.0040 | 0.0066 | 0.60 | 0.0053 | 0.0092 | 0.57 |
| 7 | 0.0017 | 0.0106 | 0.16 | 0.0045 | 0.0125 | 0.36 |
| 8 | 0.0028 | 0.0047 | 0.61 | 0.0025 | 0.0068 | 0.36 |
| 9 | 0.0023 | 0.0055 | 0.42 | 0.0058 | 0.0123 | 0.47 |
| 10 | 0.0044 | 0.0058 | 0.76 | 0.0084 | 0.0087 | 0.96 |

**Grid 300, width 40**

| Trip | A: aper | A: per | A ratio | B: aper | B: per | B ratio |
|---|---|---|---|---|---|---|
| 1 | 0.0192 | 0.0821 | 0.23 | 0.0192 | 0.0821 | 0.23 |
| 2 | 0.0011 | 0.0020 | 0.52 | 0.0011 | 0.0020 | 0.52 |
| 3 | 0.0004 | 0.0129 | 0.03 | 0.0005 | 0.0125 | 0.04 |
| 4 | 0.0004 | 0.0021 | 0.17 | 0.0008 | 0.0016 | 0.48 |
| 5 | 0.0003 | 0.0022 | 0.14 | 0.0009 | 0.0031 | 0.28 |
| 6 | 0.0005 | 0.0022 | 0.23 | 0.0020 | 0.0029 | 0.70 |
| 7 | 0.0006 | 0.0027 | 0.21 | 0.0020 | 0.0029 | 0.67 |
| 8 | 0.0011 | 0.0063 | 0.18 | 0.0018 | 0.0084 | 0.22 |
| 9 | 0.0012 | 0.0115 | 0.11 | 0.0029 | 0.0102 | 0.29 |
| 10 | 0.0005 | 0.0035 | 0.13 | 0.0022 | 0.0056 | 0.39 |

**Grid 300, width 80**

| Trip | A: aper | A: per | A ratio | B: aper | B: per | B ratio |
|---|---|---|---|---|---|---|
| 1 | 0.1464 | 0.1101 | 1.33 | 0.1464 | 0.1101 | 1.33 |
| 2 | 0.0028 | 0.0023 | 1.21 | 0.0028 | 0.0023 | 1.24 |
| 3 | 0.0014 | 0.0135 | 0.10 | 0.0016 | 0.0131 | 0.12 |
| 4 | 0.0023 | 0.0028 | 0.84 | 0.0029 | 0.0022 | 1.34 |
| 5 | 0.0015 | 0.0022 | 0.69 | 0.0019 | 0.0028 | 0.67 |
| 6 | 0.0014 | 0.0020 | 0.72 | 0.0029 | 0.0027 | 1.06 |
| 7 | 0.0030 | 0.0030 | 1.00 | 0.0035 | 0.0032 | 1.11 |
| 8 | 0.0032 | 0.0069 | 0.46 | 0.0028 | 0.0089 | 0.31 |
| 9 | 0.0047 | 0.0116 | 0.40 | 0.0074 | 0.0102 | 0.72 |
| 10 | 0.0022 | 0.0040 | 0.55 | 0.0044 | 0.0060 | 0.73 |

Total field energy (window mean) per trip — Form A is
flat by V3; Form B climbs by the accounted push energy.
Grid 200, width 80 (the other seven configurations are in
the run's JSON output and follow the same pattern):

| Trip | A: aper | A: per | B: aper | B: per |
|---|---|---|---|---|
| 1 | 8.801 | 6.762 | 8.801 | 6.762 |
| 2 | 8.803 | 6.759 | 9.452 | 7.404 |
| 3 | 8.799 | 6.758 | 10.269 | 8.307 |
| 4 | 8.799 | 6.766 | 10.906 | 8.853 |
| 5 | 8.802 | 6.768 | 11.691 | 9.476 |
| 6 | 8.802 | 6.762 | 12.486 | 10.146 |
| 7 | 8.804 | 6.758 | 13.272 | 10.609 |
| 8 | 8.799 | 6.764 | 13.998 | 11.115 |
| 9 | 8.801 | 6.761 | 14.737 | 11.987 |
| 10 | 8.804 | 6.761 | 15.362 | 12.470 |

Form B accounting summary (all configurations): per-push
net energy difference +0.4 to +0.9 (Form B − Form A); totals +4.59 to
+6.56 against final-energy differences +4.54 to +6.40
(agreement ≤ 2.5%); convention-metered totals 1.33–1.86
(true/metered 3.39–3.54); local Ez²-difference totals
−0.37 to −4.48 (failed meter, see V4).

Below-floor trips (index < 1% of trip 1): grid 200,
width 80, aperiodic — trip 2 (both forms); grid 300,
width 80, aperiodic, Form A — trips 3 and 6. (All other
trips 2–10 sit at 1–15% of trip 1 — at the background
floor, mostly just above the 1% flag line because trip 1
at width 40 starts low.)

## Honest conclusion — Run 10

- The toroidal rebuild works exactly as a rig: the wrap
  is machine-exact (V2), the energy bookkeeping closes
  (V3, V4), and trip 1 restates the known width regimes
  in the new geometry. The instrument is not in doubt.
- The phenomenon the theses hoped circulation would show
  — a refocus that persists, loop after loop, in a system
  that feeds itself — **does not occur in this sandbox**.
  Circulation is a near-perfect energy keeper, and the
  focal dwell collapses after one circuit, for the
  aperiodic and periodic maps
  alike. Energy restoration (Form B) raises the
  background and nothing else. If the flowing system is
  to hold its focus, the thing restored each loop must
  be the **phase**, not the energy — a per-trip
  re-conjugation is the untested mechanism that this
  result points at, and pointing is all it does.
- Nothing here touches any standing claim from Runs 1–9:
  those were measured in the damped, single-pass rig and
  stand as measured there. Run 10 adds a new, negative,
  well-instrumented fact about a different rig.

## Caveats

- 2D scalar (TMz) simulation, small grids (200/300),
  single configuration family: primary case only, right
  strip, centre source, one drive. No generality beyond
  the tested family is claimed.
- Trip-1 A/P ratios use identical drive and per-map
  normalization; they are **not** matched-inward-energy
  ratios and are not comparable to the Runs 4–8 headline
  numbers.
- The trip definition is the pre-committed one (returns
  at t0 + k·2N in the established window). Returns at
  other phases would appear only in the supplementary
  trace; its global peak is the trip-1 refocus in 14 of
  16 configurations, so no large return was missed, but
  small off-phase structure is not resolved by this run.
- Form B's push is an idealized re-drive of the source
  pulse at 25% amplitude — a bookkeeping-clean energy
  restoration, not a model of any physical amplifier.
- **This run is not the off-centreline symmetry-break
  candidate from the Run 9 brief.** That test — the one
  that would probe generality of the Runs 4–9 results —
  remains unrun. Run 10 answers the toroidal question
  the theses posed; it does not advance Linear's
  generality question.

Total compute time: 42.0 s (including both verifications
and the accounting pass; three executions were run in
development — the first two caught the V4 metering
failures documented above; all reported numbers are from
the final execution, whose field values are identical to
the first execution's, metering being read-only).

---

## Linear review — received and applied (Dec 6, 2026)

Linear accepted the negative result for the tested rig (with the
periodic-bump qualification), accepted the corrected Form B
accounting (net energy difference; ≤2.5% = internal consistency
check), and struck three phrases — all applied above:
"circulation destroys phase coherence" → "focal dwell collapses
after one circuit, consistent with loss of phase alignment at
the focus"; "trip 2 collapses identically" → "trip 2 collapses
in both forms"; later values are "background-level fluctuations
with occasional periodic bumps." Full review:
`linear-review-run10-2026-12-06.md`. His Run 11 design
(per-trip re-conjugation vs phase-scrambled control, trip 2 as
primary endpoint, a positive outcome to be called **active
refocusing**) is recorded in that review. Status unchanged:
executed, NOT pushed, NOT published — queued behind Run 9.
