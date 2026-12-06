# AWR-PCO Run 12 — Gain Control: Drive Budget + Field-Energy Ceiling (Dec 6, 2026)

Code: `awr_pco_run12_gain_control.py`. Loss is zero throughout.
**Status: executed, NOT pushed, NOT published — for Linear's review.**

Design: Linear's spec, from his Run 11 review
(`linear-review-run11-2026-12-06.md`, item 2). The design below
was fixed in the script header and in this document **before
execution**; nothing was tuned after seeing results.

---

## Pre-committed design (fixed before execution)

- **Rig:** the Run 10/11 toroidal rig, unchanged — wrapped
  boundaries on all four edges, same maps (aperiodic primary +
  periodic fill-matched control, fill 0.2441 at grid 200,
  0.2444 at grid 300, both maps), same primary geometry
  (source at the domain centre, aperture strip on the right
  at the Runs 4–8 column), same record-and-replay protocol,
  same normalized focal dwell index (window-mean focal energy
  in the standard focal disk / pre_true), same trip
  definition and fixed windows (trip k centred at
  t0 + (k−1)·2N; window 40 steps at grid 200, 60 at grid 300;
  10 trips). Same capture strip and window as Run 11:
  capture window of D = T − 2τ + 1 steps (D = 77 at grid 200,
  113 at grid 300) centred on the expected direct strip
  crossing at c_k + τ; a centred component, time-reversed
  and injected at capture end, returns at c_{k+1} + 1,
  inside the next fixed window.
- **Widths 40 and 80; grids 200 and 300.** Grid 300 is
  included by the same mechanical rule as Runs 10–11: it
  runs only if the projected total runtime stays under
  600 s.
- **THREE ARMS per configuration** (grid × map × width):
  1. **Fresh re-conjugation.** At each trip boundary
     k = 1..9: capture the strip signal over the capture
     window, time-reverse it (phase conjugation), scale it
     to the drive budget with one scalar, and inject it at
     the strip, additively, starting immediately at capture
     end.
  2. **Phase-scrambled control.** Identical procedure,
     except the captured segment's phases are randomized
     before time-reversal, scaling and replay: per strip
     channel, the temporal rFFT phase at every bin is
     replaced by an independent uniform random phase (DC
     and Nyquist bins keep their magnitude with a random
     sign), so each channel's **amplitude spectrum is
     preserved exactly** while the waveform is changed. Same
     capture, same timing, same drive budget — the
     scrambled waveform is scaled to the same budget with
     its own single scalar. RNG: `default_rng` seeded
     (20261206, k) at boundary k — deterministic, fixed in
     advance (same seeds as Run 11).
  3. **Circulation alone.** No intervention — Run 10 Form A,
     **recomputed in this rig** (not copied), and checked
     against Run 10's published Form A table (check V3).
- **DRIVE BUDGET (Linear's term — a budget on the applied
  drive waveform, never called injected energy).** Per
  configuration, the reference is the **trip-1 applied
  drive**: the initial replay injection (the recorded strip
  waveform injected time-reversed over `steps` steps),
  quantified as the sum of squared drive samples across the
  replay strip and window, S_ref = Σ_{t,ch} rec[t,ch]² over
  the full initial injection. The budget for every boundary
  replay is **Budget = 1.0 × S_ref** (budget fraction 1.0,
  pre-committed, exact). At each boundary, the fresh and
  scrambled replay waveforms are each scaled to that same
  budget with **one scalar per waveform**:
  scalar = √(Budget / S_wave).
- **Zero-capture rule (pre-committed).** If a waveform's
  sum of squares S_wave falls below **1e-12 × S_ref**, the
  replay at that boundary is **skipped and logged** — a
  near-zero capture is never amplified toward the budget.
- **FIELD-ENERGY CEILING (pre-committed).** Per
  configuration, the ceiling is **2.0 × E_1**, where E_1 is
  the configuration's trip-1 window-mean total field energy
  (the same window-mean measure as Runs 10–11; identical
  across arms by construction — the first capture begins
  after trip 1's window closes). The ceiling is checked at
  every trip window (trips 1–10) in every arm. A breach in
  the fresh arm is scored as a **failure of bounded
  persistence** for that configuration: the run is **not**
  excluded and its dwell values are still reported.
  Breaches in the other arms are reported alongside.
- **Scoring.** The same fixed focal-dwell windows as Runs
  10–11. **Primary endpoint: trip 2**, thresholds unchanged
  from Run 11 — fresh trip-2 recovery ≥ **25%** of trip 1
  AND fresh trip-2 margin ≥ **2×** the scrambled control's
  trip-2 index; both required. **Persistence:** an
  *every-trip refocusing* claim for a configuration
  requires **all** of trips 3–10 to clear **both**
  thresholds in the fresh arm (per-trip recovery ≥ 25% of
  trip 1; per-trip margin ≥ 2× the scrambled control's
  same-trip index) **and** to stay within the field-energy
  ceiling at every one of those trip windows. Per-trip
  pass/fail is scored and reported, so partial persistence
  is visible without overstating it. Field energy is
  reported alongside dwell for all arms, every trip. The
  Run 10 floor flag is carried over (a trip below 1% of
  trip 1 is flagged "below floor").
- **Language (Linear's discipline, stated in advance).**
  Equal drive budget does not guarantee equal net energy
  added to the field; net energy differences against
  circulation alone are reported as **net energy
  differences**, not independent measurements of source
  work. The boundary-1 paired comparison varies replay
  phase at fixed spectrum and applied drive budget;
  realized field energy was not matched.
- **Naming (Linear's rule).** A positive outcome is
  **active refocusing**, never passive persistence.
  "Bounded / sustained active refocusing" may be claimed
  for a configuration only if the every-trip rule passes
  in full; otherwise the report states exactly which
  weaker claim the scores support.
- Trip 1 is identical across the three arms by construction
  (the first capture begins after trip 1's window closes);
  check V5 verifies this numerically.
- Supplementary only (as in Runs 10–11): focal energy
  sampled every 10 steps across each replay (the "trace").

## Verification and sanity checks (reported, pass or fail)

- **V1 — regression.** The Run 8 code path replicates Run 4's
  width-80 primary matched numbers at zero loss on the 200
  grid (the standing check, as in Runs 8–11).
- **V2 — the wrap.** Translation invariance of the wrapped
  solver on the empty map (delta vs delta shifted by N/2):
  max deviation must be at machine precision.
- **V3 — circulation-alone reproduction.** The circulation-
  alone arm, recomputed here, must reproduce Run 10's
  published Form A normalized dwell indices (trips 1, 2, 10
  checked for all eight configurations, tolerance 6×10⁻⁴ —
  the published table is rounded to 4 decimals).
- **V4 — the scramble.** For every scrambled replay actually
  injected: the per-channel amplitude spectrum of the
  scrambled waveform must equal the captured waveform's to
  numerical precision (max relative deviation reported), the
  waveform must actually change (correlation with the
  original < 0.99, max abs difference > 0), **and** the
  spectrum must still be preserved under scaling: the
  amplitude spectrum of the scaled scrambled waveform must
  equal the scaled captured waveform's spectrum (max
  relative deviation reported).
- **V5 — arm identity before intervention.** Trip-1 dwell
  indices of the three arms must agree to numerical
  precision in every configuration.
- **V6 — the drive budget.** For every boundary replay
  actually injected (both intervention arms), the sum of
  squared drive samples of the scaled waveform must equal
  the budget (1.0 × S_ref) to near machine precision; the
  worst relative deviation across all replays is reported.
  Skipped replays (zero-capture rule) are logged and
  counted, not checked.

## Verification results

- **V1 — regression.** The Run 8 code path replicated Run 4's
  width-80 primary numbers exactly (inward 0.7565 / 0.5116;
  matched focal sums 33.0352 / 32.3705). Pass.
- **V2 — the wrap.** Max deviation between the shifted and
  base fields after 160 steps: **0.0** — machine-exact, as in
  Runs 10–11. Pass.
- **V3 — circulation-alone reproduction.** The circulation-
  alone arm, recomputed in this rig, reproduces Run 10's
  published Form A normalized dwell indices at trips 1, 2,
  and 10 in all eight configurations (max abs deviation
  4.8×10⁻⁵, against the 6×10⁻⁴ tolerance set by the
  published table's rounding). Pass — the baseline arm of
  Run 12 *is* Run 10 Form A.
- **V4 — the scramble.** 72 scrambled replays injected (8
  configurations × 9 boundaries). Worst per-channel
  amplitude-spectrum relative deviation: **4.1×10⁻¹⁶**
  unscaled and **6.5×10⁻¹⁶ under scaling** (machine
  precision — the spectrum is preserved exactly, before and
  after the budget scalar is applied, as designed). The
  waveform genuinely changed: maximum correlation with the
  original capture 0.134, minimum max-abs-difference
  0.0131. Pass.
- **V5 — arm identity at trip 1.** Trip-1 dwell indices are
  identical across the three arms in every configuration
  (spread 0.0). Pass, as constructed.
- **V6 — the drive budget.** 144 boundary replays injected
  (both intervention arms, all configurations), **0
  skipped** — the zero-capture rule never triggered (no
  capture came anywhere near the 1e-12 × S_ref floor).
  Worst relative deviation of a scaled replay's sum of
  squared drive samples from the budget: **3.7×10⁻¹⁶** —
  every injected replay hit the drive budget to machine
  precision. The applied scalars ranged from **0.160 to
  6.564** across all replays: at boundary 1 they sit near
  unity (0.782–1.242 — the boundary-1 capture's sum of
  squares is already close to the trip-1 drive's); at
  boundary 2 they spike (up to 6.564 — that capture is
  taken from the weak post-refocus field at the strip);
  at later boundaries they fall well below 1 (down to
  0.160), because the captures are read from an
  increasingly pumped field and the fixed budget attenuates
  them. Pass.

Grid 300 was included by the mechanical rule (projected
total 68 s vs the 600 s budget). Total compute time:
**64.6 s**, single execution; all checks passed on that
execution.

## Primary endpoint — trip 2 (pre-committed thresholds)

Scored exactly as pre-committed: recovery = fresh trip-2
index / trip-1 index (must be ≥ 0.25); margin = fresh
trip-2 index / scrambled trip-2 index (must be ≥ 2×).
Both required.

| Grid | Map | Width | Trip 1 | Fresh 2 | Recovery | Scram 2 | Margin | Alone 2 | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0215 | 0.0214 | 0.997 ✓ | 0.0007 | 31.0× ✓ | 0.0004 | **PASS** |
| 200 | aperiodic | 80 | 0.1684 | 0.1276 | 0.758 ✓ | 0.0029 | 43.5× ✓ | 0.0016 | **PASS** |
| 200 | periodic | 40 | 0.0886 | 0.0583 | 0.658 ✓ | 0.0157 | 3.7× ✓ | 0.0119 | **PASS** |
| 200 | periodic | 80 | 0.1221 | 0.0862 | 0.706 ✓ | 0.0133 | 6.5× ✓ | 0.0119 | **PASS** |
| 300 | aperiodic | 40 | 0.0192 | 0.0228 | 1.192 ✓ | 0.0014 | 16.3× ✓ | 0.0011 | **PASS** |
| 300 | aperiodic | 80 | 0.1464 | 0.1316 | 0.899 ✓ | 0.0027 | 48.4× ✓ | 0.0028 | **PASS** |
| 300 | periodic | 40 | 0.0821 | 0.0825 | 1.005 ✓ | 0.0034 | 24.0× ✓ | 0.0020 | **PASS** |
| 300 | periodic | 80 | 0.1101 | 0.1159 | 1.053 ✓ | 0.0031 | 37.6× ✓ | 0.0023 | **PASS** |

**All eight configurations pass both thresholds.** Under a
fixed drive budget (fraction 1.0 of the trip-1 applied
drive, hit to machine precision at every boundary — V6),
one fresh phase conjugation at the trip-1 boundary again
restores the focal dwell at trip 2, to 66%–119% of its
trip-1 value, while the phase-scrambled control — the
*same* captured waveform, the same amplitude spectrum, the
same timing, scaled to the *same* drive budget — stays at
background level in every configuration, as does
circulation alone. By Linear's naming rule this is
**active refocusing**, now demonstrated under gain control
on the drive. (The boundary-1 scalars are 0.782–1.242, so
at this boundary the budgeted replay is close to Run 11's
unit-gain replay; the budget's restraining work shows up
at the later boundaries, where Run 11's scalars were
effectively unbounded and Run 12's fall to 0.160–0.4.)

The qualification from Run 11 stands unchanged, in
Linear's wording: the paired comparison varies replay
phase at fixed spectrum and applied drive budget; realized
field energy was not matched. The fresh arm's net energy
difference against circulation alone at the trip-2 window
(+2.2 to +8.3) again exceeds the scrambled arm's (+0.35 to
+2.65) in every configuration — see the net-energy section.

## Field-energy ceiling — check at every trip window

Ceiling per configuration: 2.0 × the trip-1 window-mean
total field energy (E_1 below). Checked at every trip
window in every arm. Circulation alone never breaches
(its energy is flat, as established in Run 10). The
scrambled arm breaches from trip 4–5 onward in every
configuration. **The fresh arm breaches at every trip
3–10 in every configuration** — and at trip 2 as well in
one configuration (grid 300, aperiodic, width 40, ratio
2.13). Fresh-arm window-mean energy ratios vs trip 1:

| Grid | Map | Width | E_1 | Trip 2 | Trip 3 | Trip 5 | Trip 10 | Fresh breach trips |
|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 2.289 | 1.96 | 2.98 | 7.37 | 29.18 | 3–10 |
| 200 | aperiodic | 80 | 8.801 | 1.94 | 3.34 | 7.86 | 24.81 | 3–10 |
| 200 | periodic | 40 | 5.162 | 1.77 | 2.88 | 11.47 | 38.47 | 3–10 |
| 200 | periodic | 80 | 6.762 | 1.78 | 3.24 | 10.30 | 40.58 | 3–10 |
| 300 | aperiodic | 40 | 2.013 | **2.13** | 3.07 | 7.94 | 46.48 | **2–10** |
| 300 | aperiodic | 80 | 7.617 | 1.91 | 3.07 | 7.24 | 30.15 | 3–10 |
| 300 | periodic | 40 | 4.610 | 1.97 | 3.12 | 8.94 | 36.60 | 3–10 |
| 300 | periodic | 80 | 6.197 | 1.96 | 3.51 | 9.28 | 37.20 | 3–10 |

By the pre-committed scoring, each of these is a **failure
of bounded persistence** for its configuration (the runs
are not excluded; all dwell values are reported below).
This is the second lock doing exactly the job Linear
designed it for: the drive *is* bounded — every replay hit
the fixed budget to machine precision — and the field
energy is nevertheless **not** bounded. In this lossless
closed rig, a fixed nonzero drive budget re-applied every
trip accumulated: there is no dissipation anywhere in the
system for the repeated input to balance against, so the
total grows trip after trip (×25–×46 by trip 10 in the
fresh arm; the scrambled arm grows too, ×9–×13). The
growth is far slower than Run 11's unit-gain runaway
(×162–×361,119 by trip 10) — the budget restrains it by
orders of magnitude — but restraining is not bounding.
(That reading — accumulation without dissipation — is an
interpretation of the measured energies, offered as such;
the measurement itself is the table above.)

## Persistence check — trips 3–10 (per-trip scoring)

Scored exactly as pre-committed: a trip passes only if the
fresh arm clears recovery (≥ 25% of trip 1) **and** margin
(≥ 2× the scrambled control's same-trip index) **and**
stays within the ceiling at that trip's window. An
every-trip refocusing claim requires all eight trips to
pass.

**Result: 0 of 8 trips pass in every configuration.
Every-trip refocusing FAILS in all eight configurations.**
The ceiling fails at every scored trip in every
configuration, so no trip can pass in full. The dwell
criteria alone would have passed at a minority of trips —
notably grid 300, aperiodic, width 40, where trips 3, 4,
8, 9 and 10 clear both dwell thresholds and are stopped
only by the ceiling; and grid 200, periodic, width 40,
trips 8–10. Everywhere else the dwell itself also falls
short at most trips (fresh trips 3–10 sit at 4%–44% of
trip 1). Partial persistence, stated exactly: **isolated
trips clear the two dwell thresholds at bounded-drive
conditions, but no trip in any configuration clears all
three criteria, and no configuration sustains the dwell
thresholds trip after trip.**

Per-trip scoring (Rec = recovery vs trip 1, must be
≥ 0.25; Mar = margin vs scrambled, must be ≥ 2×; E = fresh
window-mean energy / trip-1 energy, ceiling 2.0):

**Grid 200, aperiodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0083 | 0.0011 | 0.385 ✓ | 7.70 ✓ | 2.98 | ✗ | FAIL |
| 4 | 0.0028 | 0.0016 | 0.132 ✗ | 1.75 ✗ | 4.66 | ✗ | FAIL |
| 5 | 0.0033 | 0.0013 | 0.155 ✗ | 2.54 ✓ | 7.37 | ✗ | FAIL |
| 6 | 0.0031 | 0.0016 | 0.143 ✗ | 1.98 ✗ | 11.62 | ✗ | FAIL |
| 7 | 0.0034 | 0.0015 | 0.157 ✗ | 2.33 ✓ | 15.37 | ✗ | FAIL |
| 8 | 0.0038 | 0.0019 | 0.179 ✗ | 2.05 ✓ | 19.60 | ✗ | FAIL |
| 9 | 0.0041 | 0.0020 | 0.190 ✗ | 2.08 ✓ | 25.20 | ✗ | FAIL |
| 10 | 0.0053 | 0.0017 | 0.248 ✗ | 3.17 ✓ | 29.18 | ✗ | FAIL |

**Grid 200, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0123 | 0.0030 | 0.073 ✗ | 4.04 ✓ | 3.34 | ✗ | FAIL |
| 4 | 0.0101 | 0.0064 | 0.060 ✗ | 1.58 ✗ | 5.11 | ✗ | FAIL |
| 5 | 0.0165 | 0.0066 | 0.098 ✗ | 2.48 ✓ | 7.86 | ✗ | FAIL |
| 6 | 0.0167 | 0.0101 | 0.099 ✗ | 1.65 ✗ | 11.05 | ✗ | FAIL |
| 7 | 0.0183 | 0.0081 | 0.109 ✗ | 2.27 ✓ | 14.34 | ✗ | FAIL |
| 8 | 0.0220 | 0.0090 | 0.131 ✗ | 2.46 ✓ | 17.68 | ✗ | FAIL |
| 9 | 0.0345 | 0.0100 | 0.205 ✗ | 3.45 ✓ | 21.21 | ✗ | FAIL |
| 10 | 0.0375 | 0.0140 | 0.223 ✗ | 2.68 ✓ | 24.81 | ✗ | FAIL |

**Grid 200, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0036 | 0.0040 | 0.041 ✗ | 0.89 ✗ | 2.88 | ✗ | FAIL |
| 4 | 0.0047 | 0.0041 | 0.054 ✗ | 1.16 ✗ | 6.39 | ✗ | FAIL |
| 5 | 0.0070 | 0.0048 | 0.079 ✗ | 1.46 ✗ | 11.47 | ✗ | FAIL |
| 6 | 0.0106 | 0.0082 | 0.119 ✗ | 1.28 ✗ | 15.69 | ✗ | FAIL |
| 7 | 0.0201 | 0.0152 | 0.226 ✗ | 1.32 ✗ | 20.43 | ✗ | FAIL |
| 8 | 0.0244 | 0.0090 | 0.276 ✓ | 2.72 ✓ | 25.80 | ✗ | FAIL |
| 9 | 0.0237 | 0.0109 | 0.268 ✓ | 2.18 ✓ | 31.86 | ✗ | FAIL |
| 10 | 0.0257 | 0.0127 | 0.290 ✓ | 2.03 ✓ | 38.47 | ✗ | FAIL |

**Grid 200, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0070 | 0.0035 | 0.057 ✗ | 2.01 ✓ | 3.24 | ✗ | FAIL |
| 4 | 0.0134 | 0.0036 | 0.110 ✗ | 3.73 ✓ | 5.75 | ✗ | FAIL |
| 5 | 0.0087 | 0.0047 | 0.071 ✗ | 1.85 ✗ | 10.30 | ✗ | FAIL |
| 6 | 0.0141 | 0.0108 | 0.115 ✗ | 1.31 ✗ | 14.70 | ✗ | FAIL |
| 7 | 0.0204 | 0.0143 | 0.167 ✗ | 1.42 ✗ | 20.22 | ✗ | FAIL |
| 8 | 0.0241 | 0.0105 | 0.197 ✗ | 2.30 ✓ | 26.09 | ✗ | FAIL |
| 9 | 0.0294 | 0.0094 | 0.241 ✗ | 3.12 ✓ | 33.30 | ✗ | FAIL |
| 10 | 0.0237 | 0.0120 | 0.194 ✗ | 1.97 ✗ | 40.58 | ✗ | FAIL |

**Grid 300, aperiodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0083 | 0.0008 | 0.432 ✓ | 10.19 ✓ | 3.07 | ✗ | FAIL |
| 4 | 0.0062 | 0.0009 | 0.326 ✓ | 6.84 ✓ | 4.83 | ✗ | FAIL |
| 5 | 0.0024 | 0.0006 | 0.123 ✗ | 3.81 ✓ | 7.94 | ✗ | FAIL |
| 6 | 0.0024 | 0.0009 | 0.125 ✗ | 2.61 ✓ | 12.79 | ✗ | FAIL |
| 7 | 0.0034 | 0.0013 | 0.178 ✗ | 2.64 ✓ | 20.11 | ✗ | FAIL |
| 8 | 0.0049 | 0.0021 | 0.256 ✓ | 2.33 ✓ | 28.15 | ✗ | FAIL |
| 9 | 0.0061 | 0.0019 | 0.319 ✓ | 3.24 ✓ | 37.16 | ✗ | FAIL |
| 10 | 0.0051 | 0.0013 | 0.265 ✓ | 3.98 ✓ | 46.48 | ✗ | FAIL |

**Grid 300, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0163 | 0.0044 | 0.111 ✗ | 3.68 ✓ | 3.07 | ✗ | FAIL |
| 4 | 0.0187 | 0.0043 | 0.128 ✗ | 4.35 ✓ | 4.87 | ✗ | FAIL |
| 5 | 0.0079 | 0.0033 | 0.054 ✗ | 2.38 ✓ | 7.24 | ✗ | FAIL |
| 6 | 0.0167 | 0.0045 | 0.114 ✗ | 3.73 ✓ | 10.95 | ✗ | FAIL |
| 7 | 0.0196 | 0.0071 | 0.134 ✗ | 2.77 ✓ | 15.29 | ✗ | FAIL |
| 8 | 0.0227 | 0.0080 | 0.155 ✗ | 2.82 ✓ | 19.81 | ✗ | FAIL |
| 9 | 0.0325 | 0.0097 | 0.222 ✗ | 3.35 ✓ | 25.02 | ✗ | FAIL |
| 10 | 0.0316 | 0.0106 | 0.216 ✗ | 2.98 ✓ | 30.15 | ✗ | FAIL |

**Grid 300, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0188 | 0.0111 | 0.229 ✗ | 1.68 ✗ | 3.12 | ✗ | FAIL |
| 4 | 0.0127 | 0.0033 | 0.154 ✗ | 3.78 ✓ | 4.75 | ✗ | FAIL |
| 5 | 0.0041 | 0.0033 | 0.050 ✗ | 1.26 ✗ | 8.94 | ✗ | FAIL |
| 6 | 0.0131 | 0.0053 | 0.160 ✗ | 2.47 ✓ | 13.63 | ✗ | FAIL |
| 7 | 0.0112 | 0.0070 | 0.137 ✗ | 1.59 ✗ | 19.72 | ✗ | FAIL |
| 8 | 0.0160 | 0.0096 | 0.195 ✗ | 1.66 ✗ | 24.68 | ✗ | FAIL |
| 9 | 0.0363 | 0.0169 | 0.443 ✓ | 2.16 ✓ | 31.54 | ✗ | FAIL |
| 10 | 0.0237 | 0.0122 | 0.289 ✓ | 1.94 ✗ | 36.60 | ✗ | FAIL |

**Grid 300, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0178 | 0.0134 | 0.162 ✗ | 1.32 ✗ | 3.51 | ✗ | FAIL |
| 4 | 0.0147 | 0.0052 | 0.134 ✗ | 2.86 ✓ | 5.31 | ✗ | FAIL |
| 5 | 0.0060 | 0.0037 | 0.054 ✗ | 1.62 ✗ | 9.28 | ✗ | FAIL |
| 6 | 0.0193 | 0.0052 | 0.175 ✗ | 3.68 ✓ | 13.92 | ✗ | FAIL |
| 7 | 0.0145 | 0.0063 | 0.132 ✗ | 2.28 ✓ | 19.10 | ✗ | FAIL |
| 8 | 0.0206 | 0.0103 | 0.187 ✗ | 2.01 ✓ | 24.78 | ✗ | FAIL |
| 9 | 0.0489 | 0.0187 | 0.444 ✓ | 2.61 ✓ | 30.69 | ✗ | FAIL |
| 10 | 0.0270 | 0.0098 | 0.245 ✗ | 2.76 ✓ | 37.20 | ✗ | FAIL |

## Tables — dwell and field energy per trip

Normalized focal dwell index per trip.
F = fresh re-conjugation (budgeted), S = phase-scrambled
(budgeted), A = circulation alone.

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0215 | 0.0886 | 0.0215 | 0.0886 | 0.0215 | 0.0886 |
| 2 | 0.0214 | 0.0583 | 0.0007 | 0.0157 | 0.0004 | 0.0119 |
| 3 | 0.0083 | 0.0036 | 0.0011 | 0.0040 | 0.0006 | 0.0037 |
| 4 | 0.0028 | 0.0047 | 0.0016 | 0.0041 | 0.0004 | 0.0017 |
| 5 | 0.0033 | 0.0070 | 0.0013 | 0.0048 | 0.0007 | 0.0027 |
| 6 | 0.0031 | 0.0106 | 0.0016 | 0.0082 | 0.0012 | 0.0054 |
| 7 | 0.0034 | 0.0201 | 0.0015 | 0.0152 | 0.0006 | 0.0104 |
| 8 | 0.0038 | 0.0244 | 0.0019 | 0.0090 | 0.0007 | 0.0043 |
| 9 | 0.0041 | 0.0237 | 0.0020 | 0.0109 | 0.0008 | 0.0045 |
| 10 | 0.0053 | 0.0257 | 0.0017 | 0.0127 | 0.0008 | 0.0061 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1684 | 0.1221 | 0.1684 | 0.1221 | 0.1684 | 0.1221 |
| 2 | 0.1276 | 0.0862 | 0.0029 | 0.0133 | 0.0016 | 0.0119 |
| 3 | 0.0123 | 0.0070 | 0.0030 | 0.0035 | 0.0017 | 0.0036 |
| 4 | 0.0101 | 0.0134 | 0.0064 | 0.0036 | 0.0029 | 0.0023 |
| 5 | 0.0165 | 0.0087 | 0.0066 | 0.0047 | 0.0025 | 0.0028 |
| 6 | 0.0167 | 0.0141 | 0.0101 | 0.0108 | 0.0040 | 0.0066 |
| 7 | 0.0183 | 0.0204 | 0.0081 | 0.0143 | 0.0017 | 0.0106 |
| 8 | 0.0220 | 0.0241 | 0.0090 | 0.0105 | 0.0028 | 0.0047 |
| 9 | 0.0345 | 0.0294 | 0.0100 | 0.0094 | 0.0023 | 0.0055 |
| 10 | 0.0375 | 0.0237 | 0.0140 | 0.0120 | 0.0044 | 0.0058 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0192 | 0.0821 | 0.0192 | 0.0821 | 0.0192 | 0.0821 |
| 2 | 0.0228 | 0.0825 | 0.0014 | 0.0034 | 0.0011 | 0.0020 |
| 3 | 0.0083 | 0.0188 | 0.0008 | 0.0111 | 0.0004 | 0.0129 |
| 4 | 0.0062 | 0.0127 | 0.0009 | 0.0033 | 0.0004 | 0.0021 |
| 5 | 0.0024 | 0.0041 | 0.0006 | 0.0033 | 0.0003 | 0.0022 |
| 6 | 0.0024 | 0.0131 | 0.0009 | 0.0053 | 0.0005 | 0.0022 |
| 7 | 0.0034 | 0.0112 | 0.0013 | 0.0070 | 0.0006 | 0.0027 |
| 8 | 0.0049 | 0.0160 | 0.0021 | 0.0096 | 0.0011 | 0.0063 |
| 9 | 0.0061 | 0.0363 | 0.0019 | 0.0169 | 0.0012 | 0.0115 |
| 10 | 0.0051 | 0.0237 | 0.0013 | 0.0122 | 0.0005 | 0.0035 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1464 | 0.1101 | 0.1464 | 0.1101 | 0.1464 | 0.1101 |
| 2 | 0.1316 | 0.1159 | 0.0027 | 0.0031 | 0.0028 | 0.0023 |
| 3 | 0.0163 | 0.0178 | 0.0044 | 0.0134 | 0.0014 | 0.0135 |
| 4 | 0.0187 | 0.0147 | 0.0043 | 0.0052 | 0.0023 | 0.0028 |
| 5 | 0.0079 | 0.0060 | 0.0033 | 0.0037 | 0.0015 | 0.0022 |
| 6 | 0.0167 | 0.0193 | 0.0045 | 0.0052 | 0.0014 | 0.0020 |
| 7 | 0.0196 | 0.0145 | 0.0071 | 0.0063 | 0.0030 | 0.0030 |
| 8 | 0.0227 | 0.0206 | 0.0080 | 0.0103 | 0.0032 | 0.0069 |
| 9 | 0.0325 | 0.0489 | 0.0097 | 0.0187 | 0.0047 | 0.0116 |
| 10 | 0.0316 | 0.0270 | 0.0106 | 0.0098 | 0.0022 | 0.0040 |

Window-mean total field energy per trip (same tables'
configurations; the ceiling is 2.0 × the trip-1 value).

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 2.289 | 5.162 | 2.289 | 5.162 | 2.289 | 5.162 |
| 2 | 4.482 | 9.112 | 3.012 | 7.243 | 2.288 | 5.159 |
| 3 | 6.826 | 14.849 | 4.416 | 9.507 | 2.288 | 5.157 |
| 4 | 10.657 | 32.984 | 8.103 | 17.097 | 2.288 | 5.164 |
| 5 | 16.855 | 59.200 | 11.481 | 25.409 | 2.289 | 5.167 |
| 6 | 26.598 | 80.971 | 14.421 | 33.347 | 2.289 | 5.161 |
| 7 | 35.171 | 105.428 | 18.105 | 42.208 | 2.289 | 5.157 |
| 8 | 44.845 | 133.171 | 21.011 | 51.326 | 2.289 | 5.163 |
| 9 | 57.680 | 164.428 | 25.245 | 60.316 | 2.288 | 5.159 |
| 10 | 66.773 | 198.573 | 27.545 | 68.792 | 2.289 | 5.160 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 8.801 | 6.762 | 8.801 | 6.762 | 8.801 | 6.762 |
| 2 | 17.090 | 12.051 | 11.449 | 8.205 | 8.803 | 6.759 |
| 3 | 29.433 | 21.910 | 15.714 | 11.800 | 8.799 | 6.758 |
| 4 | 44.991 | 38.883 | 23.573 | 18.831 | 8.799 | 6.766 |
| 5 | 69.211 | 69.676 | 33.490 | 28.105 | 8.802 | 6.768 |
| 6 | 97.261 | 99.417 | 43.519 | 37.151 | 8.802 | 6.762 |
| 7 | 126.193 | 136.721 | 55.799 | 47.574 | 8.804 | 6.758 |
| 8 | 155.564 | 176.459 | 65.556 | 56.988 | 8.799 | 6.764 |
| 9 | 186.675 | 225.180 | 77.254 | 68.091 | 8.801 | 6.761 |
| 10 | 218.355 | 274.421 | 88.210 | 78.940 | 8.804 | 6.761 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 2.013 | 4.610 | 2.013 | 4.610 | 2.013 | 4.610 |
| 2 | 4.294 | 9.077 | 2.364 | 5.909 | 2.013 | 4.611 |
| 3 | 6.170 | 14.369 | 2.859 | 7.352 | 2.013 | 4.610 |
| 4 | 9.717 | 21.891 | 4.621 | 11.611 | 2.013 | 4.610 |
| 5 | 15.990 | 41.224 | 7.461 | 18.506 | 2.013 | 4.609 |
| 6 | 25.745 | 62.811 | 10.075 | 26.202 | 2.014 | 4.609 |
| 7 | 40.476 | 90.919 | 13.442 | 34.052 | 2.013 | 4.610 |
| 8 | 56.661 | 113.762 | 16.190 | 41.773 | 2.013 | 4.611 |
| 9 | 74.805 | 145.380 | 19.411 | 49.771 | 2.013 | 4.608 |
| 10 | 93.578 | 168.737 | 23.389 | 58.510 | 2.012 | 4.610 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 7.617 | 6.197 | 7.617 | 6.197 | 7.617 | 6.197 |
| 2 | 14.515 | 12.144 | 9.142 | 7.664 | 7.618 | 6.198 |
| 3 | 23.357 | 21.749 | 11.374 | 9.880 | 7.617 | 6.196 |
| 4 | 37.056 | 32.917 | 15.152 | 14.651 | 7.617 | 6.197 |
| 5 | 55.124 | 57.480 | 22.723 | 24.006 | 7.619 | 6.196 |
| 6 | 83.369 | 86.252 | 30.509 | 34.633 | 7.619 | 6.196 |
| 7 | 116.488 | 118.352 | 40.223 | 44.609 | 7.617 | 6.197 |
| 8 | 150.880 | 153.564 | 49.820 | 54.938 | 7.618 | 6.197 |
| 9 | 190.595 | 190.162 | 59.820 | 66.509 | 7.616 | 6.194 |
| 10 | 229.676 | 230.538 | 69.705 | 78.120 | 7.615 | 6.196 |

Below-floor trips (index < 1% of trip 1): none in the fresh
or scrambled arms; circulation alone at grid 200 width 80
aperiodic trip 2 and grid 300 width 80 aperiodic trips 3
and 6 — the same flags as Runs 10–11.

## Net energy differences (arm − circulation alone)

Reported as **net energy differences** (Linear's language):
window-mean total energy of the arm minus that of
circulation alone in the same configuration. These are not
independent measurements of source work.

Net difference at the trip-2 window / at the trip-10
window:

| Grid | Map | Width | Fresh @2 | Fresh @10 | Scram @2 | Scram @10 |
|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | +2.2 | +64.5 | +0.7 | +25.3 |
| 200 | aperiodic | 80 | +8.3 | +209.6 | +2.7 | +79.4 |
| 200 | periodic | 40 | +4.0 | +193.4 | +2.1 | +63.6 |
| 200 | periodic | 80 | +5.3 | +267.7 | +1.5 | +72.2 |
| 300 | aperiodic | 40 | +2.3 | +91.6 | +0.4 | +21.4 |
| 300 | aperiodic | 80 | +6.9 | +222.1 | +1.5 | +62.1 |
| 300 | periodic | 40 | +4.5 | +164.1 | +1.3 | +53.9 |
| 300 | periodic | 80 | +6.0 | +224.3 | +1.5 | +71.9 |

Compare Run 11 (unit gain): fresh @10 net differences were
+368 to +2,442,010. The fixed drive budget cuts the trip-10
accumulation by one to four orders of magnitude — and the
accumulation is still there, in both intervention arms,
because the rig has no loss and the budget is re-applied
every trip. The scrambled arm's growth (+21 to +79 by trip
10) makes the same point from the control side: even
incoherent re-driving at the same fixed budget pumps a
lossless closed loop upward. It never refocuses.

## Honest conclusion — Run 12

- **The primary endpoint passes, 8 of 8 — under gain
  control.** With every boundary replay scaled to the
  fixed drive budget (1.0 × the trip-1 applied drive, hit
  to machine precision at all 144 replays), a single fresh
  phase conjugation at the trip-1 boundary restores the
  focal dwell at trip 2 to 66%–119% of trip 1, in both
  maps, both widths, both grids — an effect the
  phase-scrambled control, at the *same* drive budget,
  does not produce at all. By Linear's naming rule this is
  **active refocusing**, and Run 12 strengthens Run 11's
  verdict in one specific way: the trip-2 effect
  **survived replay normalization** — the replay gain was
  explicitly fixed and verified (Linear's narrowing,
  Dec 6: this does not establish that gain is irrelevant).
  Beside the headline, the exception (Linear, Dec 6): at
  trip 2, seven configurations were within the ceiling;
  grid 300 / aperiodic / width 40 reached **2.13×** — it
  passes the primary endpoint, because the ceiling was not
  part of that score, but it is **not a bounded trip-2
  success**.
- **Bounded persistence fails, 8 of 8 — on the ceiling
  first.** The fresh arm's total field energy breaches
  the pre-committed 2.0× ceiling at every trip from trip
  3 onward in every configuration (trip-10 ratios
  ×25–×46), and at trip 2 in one configuration. Per the
  pre-committed scoring these are failures of bounded
  persistence, reported, not excluded. The dwell criteria
  alone would have passed at only a minority of trips
  3–10 anyway (fresh dwell mostly 4%–44% of trip 1); the
  two locks fail together, the ceiling without exception.
  The claim the scores support, stated exactly: **active
  refocusing at trip 2 under a fixed drive budget;
  bounded, sustained, every-trip refocusing is not
  shown — in this rig, a fixed drive budget did not
  prevent accumulation** (Linear's narrowing, Dec 6: it
  does not follow that fixed-budget driving always
  accumulates energy in a lossless loop).
- **The two locks answered their separate questions, as
  Linear designed them to.** The budget lock held
  perfectly (V6: worst deviation 3.7×10⁻¹⁶; scalars
  0.160–6.564, attenuating the later captures as the field
  grew). The ceiling lock failed everywhere. A bounded
  drive is not bounded field energy — in this rig the
  difference between the two is precisely the absence of
  loss: nothing leaves, so a fixed input per trip can only
  accumulate. Any future bounded-persistence test on this
  rig would need either a budget that shrinks against the
  measured field energy (feedback on the ceiling, not just
  on the capture) or a rig with loss in it; neither was
  pre-committed here and neither was run.
- Nothing here touches Runs 1–9 (single-pass rig, standing
  as measured), Run 10's result for circulation alone
  (re-verified here, V3), or Run 11's trip-2 result
  (reproduced here under the budgeted rule, with the
  boundary-1 scalars near unity). Run 12 adds: the trip-2
  active refocusing is robust to fixing the drive budget,
  and bounded persistence on the lossless toroidal rig
  fails by its energy ceiling even when the drive is
  budgeted — a negative result about the rig's energy
  bookkeeping, delivered with the positive trip-2 result
  intact beside it.

## Caveats

- 2D scalar (TMz) simulation, small grids (200/300),
  single configuration family: primary case only, right
  strip, centre source, one drive. No generality beyond
  the tested family is claimed.
- Trip-1 values use identical drive and per-map
  normalization; they are **not** matched-inward-energy
  ratios and are not comparable to the Runs 4–8 headline
  numbers.
- The budget fraction is 1.0 — the full trip-1 drive,
  re-applied at every boundary. That is a large per-trip
  input by construction (the whole initial injection's sum
  of squares, compressed into the D-step replay window).
  A smaller pre-committed fraction is a different test;
  nothing here measures how the results move with the
  fraction.
- The ceiling is on window-mean total field energy at the
  pre-committed trip windows. Between windows the field
  energy oscillates (the staggered scheme's energy measure
  swings within a trip, as noted in Run 10's V2/V3); the
  ceiling verdicts use the pre-committed window-mean
  measure only.
- The capture window holds the direct-arrival segment
  (D = T − 2τ + 1 steps centred on the expected direct
  strip crossing), as in Run 11. Later multipath arrivals
  fall outside it. The trip-3 dwell collapse under the
  budgeted rule is a result about *this* window, timing
  and budget, not about every possible re-conjugation
  schedule.
- The scrambled control randomizes each channel's temporal
  phases independently, so it destroys inter-channel phase
  relations as well as temporal ones; it is a control for
  "the same drive budget without the phase relationships,"
  not for any narrower notion of scrambling.
- The zero-capture rule never triggered (0 skips in 144
  replays); it is verified as implemented (V6 counts it)
  but not exercised by this run's fields.
- **This run is not the off-centreline symmetry-break
  candidate from the Run 9 brief.** That test remains
  unrun.

Total compute time: 64.6 s (single execution; V1–V6 all
passed on it, and the circulation-alone arm reproduces
Run 10 Form A, so no re-execution was needed).

---

## Linear review — received and applied (Dec 6, 2026)

Linear accepted Run 12 as scored: trip-2 active refocusing
under the fixed drive budget in all eight configurations,
with the grid 300 / aperiodic / width 40 case (2.13× at
trip 2) passing the endpoint but **not** counting as a
bounded trip-2 success; bounded persistence failed in all
eight. His three narrowings are applied above (near-case
ceiling scoping — the per-trip section names trips 3, 4, 8,
9, 10, not the full window; accumulation claimed for this
rig only; "survived replay normalization," not "gain is
irrelevant"; the 2.13× exception now sits beside the
headline). His Run 13 design — uniform loss as a new rig
condition, levels calibrated on the circulation-alone arm
only, all levels reported, a separate pre-committed bounded
trip-2 score — is recorded in
`linear-review-run12-2026-12-06.md`. Status unchanged:
executed, NOT pushed, NOT published.
