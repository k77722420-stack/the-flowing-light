# AWR-PCO Run 13 — Uniform Loss: the Leaky Rig (Dec 6, 2026)

Code: `awr_pco_run13_uniform_loss.py`.
**Status: executed, NOT pushed, NOT published — for Linear's review.**

Design: Linear's spec, from his Run 12 review
(`linear-review-run12-2026-12-06.md`, item 2). The design
below was fixed in the script header and in this document
**before execution**; nothing was tuned after seeing
results, and no focal dwell was examined before the loss
levels were calibrated.

**Framing (Linear's): uniform loss is a NEW RIG CONDITION,
not a rescue of Run 12.** Run 12's verdict on the lossless
rig stands as scored there. Run 13 asks what the same
three arms do on a rig that leaks.

---

## Pre-committed design (fixed before execution)

- **Rig:** the Run 10–12 toroidal rig — wrapped boundaries
  on all four edges, same maps (aperiodic primary + periodic
  fill-matched control, fill 0.2441 at grid 200, 0.2444 at
  grid 300, both maps), same primary geometry (source at the
  domain centre, aperture strip on the right at the Runs 4–8
  column), same record-and-replay protocol, same normalized
  focal dwell index (window-mean focal energy in the standard
  focal disk / pre_true), same trip definition and fixed
  windows (trip k centred at t0 + (k−1)·2N; window 40 steps
  at grid 200, 60 at grid 300; 10 trips). Same capture strip
  and window as Runs 11–12: capture window of
  D = T − 2τ + 1 steps (D = 77 at grid 200, 113 at grid 300)
  centred on the expected direct strip crossing at c_k + τ;
  a centred component, time-reversed and injected at capture
  end, returns at c_{k+1} + 1, inside the next fixed window.
- **Widths 40 and 80; grids 200 and 300** — all eight
  configurations, at **every** loss level. No level is
  selected on the strength of any single case; every level
  is reported for every configuration.
- **DAMPING RULE (pre-committed, exact).** Uniform loss is
  applied identically in the forward pass and in all three
  replay arms: **at the end of every field update — after
  Hx, Hy and Ez have all been updated — all three field
  arrays (Ez, Hx, Hy) are multiplied by (1 − γ), once per
  step, at every cell of the domain.** Nothing else in the
  update changes. At γ = 0 the scaling is skipped entirely,
  so the level-1.00 condition is the Run 12 rig bit-for-bit.
- **LOSS LEVELS, calibrated on the circulation-alone arm
  ONLY.** The levels are defined by per-circuit energy
  RETENTION targets measured on the circulation-alone arm:
  **1.00 (no loss — the Run 12 control condition), 0.90,
  0.70, 0.50.** Retention over one circuit is defined, in
  advance, as the ratio of window-mean total field energies
  in the circulation-alone arm: (trip-2 window mean) /
  (trip-1 window mean), the same window-mean measure as
  Runs 10–12. For each nonzero target and each grid, γ is
  found by calibration runs of the circulation-alone arm of
  the reference configuration (aperiodic map, width 80) at
  that grid: start from the analytic value
  γ₀ = 1 − target^(1/(2T)), T = 2N, then apply up to three
  multiplicative corrections
  (1 − γ) ← (1 − γ) · (target / measured)^(1/(2T)),
  stopping when |measured − target| ≤ 0.002. The calibrated
  γ for a grid is then used for **all** configurations at
  that grid. Calibration touches circulation-alone total
  energies only — no focal dwell is read during calibration.
  The γ values and the reference configuration's measured
  retentions are reported in the calibration table; the
  per-configuration measured retentions are reported as
  check V8.
- **THREE ARMS per configuration** (grid × map × width), as
  in Runs 11–12:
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
     advance (same seeds as Runs 11–12).
  3. **Circulation alone.** No intervention — recomputed in
     this rig at every level (not copied).
- **DRIVE BUDGET (Linear's term — a budget on the applied
  drive waveform, never called injected energy).** Per
  configuration **and per loss level**, the reference is
  the **trip-1 applied drive measured in the LOSSY rig at
  that level**: the initial replay injection (the recorded
  strip waveform, recorded under loss, injected
  time-reversed over `steps` steps), quantified as the sum
  of squared drive samples across the replay strip and
  window, S_ref = Σ_{t,ch} rec[t,ch]² over the full initial
  injection. The budget for every boundary replay is
  **Budget = 1.0 × S_ref** (budget fraction 1.0,
  pre-committed, exact). At each boundary, the fresh and
  scrambled replay waveforms are each scaled to that same
  budget with **one scalar per waveform**:
  scalar = √(Budget / S_wave).
- **Zero-capture rule (pre-committed).** If a waveform's
  sum of squares S_wave falls below **1e-12 × S_ref**, the
  replay at that boundary is **skipped and logged** — a
  near-zero capture is never amplified toward the budget.
- **FIELD-ENERGY CEILING (pre-committed).** Per
  configuration **and per loss level**, the ceiling is
  **2.0 × E_1**, where E_1 is the configuration's trip-1
  window-mean total field energy **in the lossy rig at
  that level** (identical across arms by construction —
  the first capture begins after trip 1's window closes).
  The ceiling is checked at every trip window (trips
  1–10) in every arm. A breach in the fresh arm is scored
  as a **failure of bounded persistence** for that
  configuration at that level: the run is **not** excluded
  and its dwell values are still reported. Breaches in the
  other arms are reported alongside.
- **Scoring (pre-committed).** The same fixed focal-dwell
  windows as Runs 10–12.
  (a) **Trip-2 endpoint** (as in Runs 11–12): per
  configuration and level, the fresh arm passes only if
  BOTH hold — recovery: fresh trip-2 dwell index ≥ **25%**
  of that configuration's trip-1 index **at that level**;
  margin: fresh trip-2 index ≥ **2×** the scrambled
  control's trip-2 index at that level.
  (b) **BOUNDED TRIP-2** (new, separate, pre-committed):
  both dwell thresholds of (a) **AND** the fresh arm
  within the field-energy ceiling at the trip-2 window.
  Reported separately from (a) for every configuration and
  level.
  (c) **Persistence:** a **sustained active refocusing**
  claim for a configuration at a level requires **ALL** of
  trips 3–10 to clear **both** dwell thresholds in the
  fresh arm (per-trip recovery ≥ 25% of the level's trip-1
  index; per-trip margin ≥ 2× the scrambled control's
  same-trip index at that level) **AND** to stay within
  the field-energy ceiling at every one of those trip
  windows. Per-trip pass/fail is scored and reported, so
  partial persistence is visible without overstating it.
- **Absolute values alongside ratios.** For every level and
  configuration, the tables report the **absolute**
  normalized dwell indices and the **absolute** window-mean
  field energies per trip for all three arms, and the
  level's trip-1 references (trip-1 index and E_1) are
  printed with them — so a weaker lossy trip-1 baseline
  cannot make a recovery ratio look better than the
  absolute dwell behind it.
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
  **Sustained active refocusing** may be claimed for a
  configuration at a level only if the every-trip rule (c)
  passes in full; otherwise the report states exactly which
  weaker claim the scores support.
- Trip 1 is identical across the three arms by construction
  (the first capture begins after trip 1's window closes);
  check V5 verifies this numerically at every level.
- Supplementary only (as in Runs 10–12): focal energy
  sampled every 10 steps across each replay (the "trace").
- **Runtime / reduction rule (pre-committed).** Levels run
  in the order 1.00, 0.90, 0.70, 0.50; grids in the order
  200, 300 within each level. After the level-1.00 pass
  completes on both grids, the measured per-step cost
  projects the full remaining matrix; **if the projected
  total runtime exceeds 900 s, grid 300 runs at levels
  1.00 and 0.70 only** (levels 0.90 and 0.50 dropped for
  grid 300), and the projection and the drop are reported.
  No other reduction is permitted, and no drop is silent.

## Verification and sanity checks (reported, pass or fail)

- **V1 — regression.** The Run 8 code path replicates Run 4's
  width-80 primary matched numbers at zero loss on the 200
  grid (the standing check, as in Runs 8–12).
- **V2 — the wrap, with and without loss.** Translation
  invariance of the wrapped solver on the empty map (delta
  vs delta shifted by N/2): at γ = 0 and at the largest
  calibrated γ (grid 200, retention 0.50); max deviation
  must be at machine precision in both cases.
- **V3 — circulation-alone reproduction at level 1.00.**
  The circulation-alone arm at γ = 0 must reproduce Run
  10's published Form A normalized dwell indices (trips 1,
  2, 10 checked for all eight configurations, tolerance
  6×10⁻⁴ — the published table is rounded to 4 decimals).
- **V7 — level-1.00 continuity with Run 12.** At γ = 0 the
  full matrix is Run 12 rerun with the same seeds: trip-1
  and trip-2 normalized dwell indices of all three arms
  must match Run 12's published tables for all eight
  configurations (tolerance 6×10⁻⁴).
- **V8 — calibration check.** For every nonzero level and
  every configuration, the circulation-alone arm's measured
  per-circuit retention (trip-2 / trip-1 window-mean total
  energy) must match the level's target within **±0.01**
  (absolute). Measured vs target is reported for all
  configurations. (At level 1.00 the same ratio is reported
  against the target 1.00 with the same tolerance — the
  lossless rig's window-mean flatness check.)
- **V4 — the scramble.** For every scrambled replay actually
  injected, at every level: the per-channel amplitude
  spectrum of the scrambled waveform must equal the captured
  waveform's to numerical precision (max relative deviation
  reported), the waveform must actually change (correlation
  with the original < 0.99, max abs difference > 0), **and**
  the spectrum must still be preserved under scaling (max
  relative deviation reported).
- **V5 — arm identity before intervention.** Trip-1 dwell
  indices of the three arms must agree to numerical
  precision in every configuration at every level.
- **V6 — the drive budget.** For every boundary replay
  actually injected (both intervention arms, every level),
  the sum of squared drive samples of the scaled waveform
  must equal the budget (1.0 × S_ref at that level) to near
  machine precision; the worst relative deviation across all
  replays is reported. Skipped replays (zero-capture rule)
  are logged and counted, not checked.

---
## Calibration — γ per (grid, retention target)

Calibration runs of the circulation-alone arm of the reference configuration (aperiodic map, width 80), total energies only, by the pre-committed protocol (analytic start γ₀ = 1 − target^(1/(2T)), T = 2N; up to three multiplicative corrections; stop at |measured − target| ≤ 0.002). **The analytic start landed every target in a single evaluation at both grids** — no correction was needed anywhere (measured retentions within 0.0002 of target at the reference configuration). The γ for a grid was then used for all configurations at that grid.

| Grid | Target retention | γ (per step) | Measured retention (reference config) | Evaluations |
|---|---|---|---|---|
| 200 | 1.00 | 0.000000e+00 | 1.0002 | 1 |
| 200 | 0.90 | 1.316920e-04 | 0.9002 | 1 |
| 200 | 0.70 | 4.457443e-04 | 0.7001 | 1 |
| 200 | 0.50 | 8.660587e-04 | 0.5001 | 1 |
| 300 | 1.00 | 0.000000e+00 | 1.0001 | 1 |
| 300 | 0.90 | 8.779658e-05 | 0.9000 | 1 |
| 300 | 0.70 | 2.971850e-04 | 0.7000 | 1 |
| 300 | 0.50 | 5.774559e-04 | 0.5000 | 1 |

Check V8 (below) confirms the calibration transfers: the measured per-circuit retention of the circulation-alone arm matches the target within ±0.0005 in **all 32** (level, configuration) pairs — the loss in the leaky rig is what it was calibrated to be, at every width and on both maps.

## Verification results

- **V1 — regression.** The Run 8 code path replicated Run 4's width-80 primary numbers exactly (inward 0.7565 / 0.5116; matched focal sums 33.0352 / 32.3705). Pass.
- **V2 — the wrap, with and without loss.** Max deviation between the shifted and base fields after 160 steps: **0.0e+00** at γ = 0 and **0.0e+00** at the largest calibrated γ (grid 200, retention 0.50, γ = 8.660587e-04) — machine-exact in both cases. Pass.
- **V3 — circulation-alone reproduction at level 1.00.** Reproduces Run 10's published Form A normalized dwell indices at trips 1, 2, and 10 in all eight configurations (max abs deviation 4.84e-05, against the 6×10⁻⁴ tolerance). Pass — the level-1.00 baseline arm *is* Run 10 Form A.
- **V7 — level-1.00 continuity with Run 12.** Trip-1 and trip-2 normalized dwell indices of all three arms match Run 12's published tables in all 24 (configuration, arm) pairs (worst deviation 4.84e-05). Pass — level 1.00 is Run 12 rerun, as constructed.
- **V8 — calibration check.** Measured per-circuit retention of the circulation-alone arm vs target, all 32 (level, configuration) pairs: worst absolute deviation **0.0005** against the ±0.01 tolerance. Pass. (Full table: the retention column is trips 2/1 of the circulation-alone energy in the per-level tables below.)
- **V5 — arm identity at trip 1.** Trip-1 dwell indices identical across the three arms in all 32 (level, configuration) pairs (worst spread 0.0e+00). Pass, as constructed.
- **V4 — the scramble.** 288 scrambled replays injected across all levels. Worst per-channel amplitude-spectrum relative deviation: **4.91e-16** unscaled and **7.66e-16 under scaling** (machine precision). The waveform genuinely changed: maximum correlation with the original 0.155, minimum max-abs-difference 0.0072. Pass.
- **V6 — the drive budget.** 576 boundary replays injected across all levels, **0 skipped** — the zero-capture rule never triggered at any level. Worst relative deviation of a scaled replay's sum of squared drive samples from the budget: **5.25e-16** — every injected replay hit the drive budget to machine precision. The applied scalars ranged from **0.160 to 12.168**: at the deepest loss the late captures are read from a decayed field, so the fixed budget amplifies them (scalars > 1 at late boundaries of the lossy levels) — the budget restrains the drive to the trip-1 reference in both directions, as designed.

**Reduction rule.** After the level-1.00 pass, the measured per-step cost projected a total runtime of **282 s** against the 900 s limit — **no drop**: the full matrix (4 levels × 8 configurations × 3 arms) ran. Total compute time: **295.2 s**, single execution; all checks passed on that execution.

## Level 1.00 — retention target 1.00 (γ: grid 200 = 0.000000e+00, grid 300 = 0.000000e+00)

### Trip-2 endpoint (a) and bounded trip-2 (b)

Scored exactly as pre-committed: recovery = fresh trip-2 index / trip-1 index **at this level** (must be ≥ 0.25); margin = fresh trip-2 index / scrambled trip-2 index (must be ≥ 2×). Bounded trip-2 additionally requires the fresh arm within the field-energy ceiling (2.0 × E_1 at this level) at the trip-2 window. Absolute indices are printed, not just ratios.

| Grid | Map | Width | Trip 1 | Fresh 2 | Recovery | Scram 2 | Margin | Alone 2 | Endpoint | Fresh E ratio @2 | Bounded |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0215 | 0.0214 | 0.997 ✓ | 0.0007 | 31.0× ✓ | 0.0004 | **PASS** | 1.96 ✓ | **PASS** |
| 200 | aperiodic | 80 | 0.1684 | 0.1276 | 0.758 ✓ | 0.0029 | 43.5× ✓ | 0.0016 | **PASS** | 1.94 ✓ | **PASS** |
| 200 | periodic | 40 | 0.0886 | 0.0583 | 0.658 ✓ | 0.0157 | 3.7× ✓ | 0.0119 | **PASS** | 1.77 ✓ | **PASS** |
| 200 | periodic | 80 | 0.1221 | 0.0862 | 0.706 ✓ | 0.0133 | 6.5× ✓ | 0.0119 | **PASS** | 1.78 ✓ | **PASS** |
| 300 | aperiodic | 40 | 0.0192 | 0.0228 | 1.192 ✓ | 0.0014 | 16.3× ✓ | 0.0011 | **PASS** | 2.13 ✗ | **FAIL** |
| 300 | aperiodic | 80 | 0.1464 | 0.1316 | 0.899 ✓ | 0.0027 | 48.4× ✓ | 0.0028 | **PASS** | 1.91 ✓ | **PASS** |
| 300 | periodic | 40 | 0.0821 | 0.0825 | 1.005 ✓ | 0.0034 | 24.0× ✓ | 0.0020 | **PASS** | 1.97 ✓ | **PASS** |
| 300 | periodic | 80 | 0.1101 | 0.1159 | 1.053 ✓ | 0.0031 | 37.6× ✓ | 0.0023 | **PASS** | 1.96 ✓ | **PASS** |

**Endpoint: 8 of 8 pass. Bounded trip-2: 7 of 8 pass.**

### Field-energy ceiling — check at every trip window

Ceiling per configuration: 2.0 × E_1 (E_1 = trip-1 window-mean total field energy at this level, printed absolutely). Circulation alone never breaches at any level (at the lossy levels its energy decays by construction). Breach trips by arm:

| Grid | Map | Width | E_1 | Fresh breach trips | Scrambled breach trips | Alone breach trips | Fresh E ratio @ trip 10 |
|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 2.289 | 3–10 | 4–10 | none | 29.18 |
| 200 | aperiodic | 80 | 8.801 | 3–10 | 4–10 | none | 24.81 |
| 200 | periodic | 40 | 5.162 | 3–10 | 4–10 | none | 38.47 |
| 200 | periodic | 80 | 6.762 | 3–10 | 4–10 | none | 40.58 |
| 300 | aperiodic | 40 | 2.013 | 2–10 | 4–10 | none | 46.48 |
| 300 | aperiodic | 80 | 7.617 | 3–10 | 5–10 | none | 30.15 |
| 300 | periodic | 40 | 4.610 | 3–10 | 4–10 | none | 36.60 |
| 300 | periodic | 80 | 6.197 | 3–10 | 4–10 | none | 37.20 |

### Persistence check — trips 3–10 (per-trip scoring)

**Result: every-trip refocusing FAILS in all of the configurations at this level** (0/8 configurations sustain all eight trips). Per-trip scoring (Rec = recovery vs this level's trip 1, must be ≥ 0.25; Mar = margin vs scrambled, must be ≥ 2×; E = fresh window-mean energy / E_1, ceiling 2.0):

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
| 8 | 0.0220 | 0.0090 | 0.131 ✗ | 2.46 ✓ | 17.67 | ✗ | FAIL |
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
| 4 | 0.0187 | 0.0043 | 0.128 ✗ | 4.35 ✓ | 4.86 | ✗ | FAIL |
| 5 | 0.0079 | 0.0033 | 0.054 ✗ | 2.38 ✓ | 7.24 | ✗ | FAIL |
| 6 | 0.0167 | 0.0045 | 0.114 ✗ | 3.73 ✓ | 10.94 | ✗ | FAIL |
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

### Tables — dwell and field energy per trip

Normalized focal dwell index per trip. F = fresh re-conjugation (budgeted), S = phase-scrambled (budgeted), A = circulation alone. Absolute indices — compare the trip-1 column across levels to see the lossy baselines fall.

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

Window-mean total field energy per trip (absolute; the ceiling is 2.0 × the trip-1 value at this level).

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

### Net energy differences (arm − circulation alone)

Reported as **net energy differences** (Linear's language): window-mean total energy of the arm minus that of circulation alone in the same configuration at this level. These are not independent measurements of source work. Net difference at the trip-2 window / at the trip-10 window:

| Grid | Map | Width | Fresh @2 | Fresh @10 | Scram @2 | Scram @10 |
|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | +2.2 | +64.5 | +0.7 | +25.3 |
| 200 | aperiodic | 80 | +8.3 | +209.6 | +2.6 | +79.4 |
| 200 | periodic | 40 | +4.0 | +193.4 | +2.1 | +63.6 |
| 200 | periodic | 80 | +5.3 | +267.7 | +1.4 | +72.2 |
| 300 | aperiodic | 40 | +2.3 | +91.6 | +0.4 | +21.4 |
| 300 | aperiodic | 80 | +6.9 | +222.1 | +1.5 | +62.1 |
| 300 | periodic | 40 | +4.5 | +164.1 | +1.3 | +53.9 |
| 300 | periodic | 80 | +5.9 | +224.3 | +1.5 | +71.9 |

## Level 0.90 — retention target 0.90 (γ: grid 200 = 1.316920e-04, grid 300 = 8.779658e-05)

### Trip-2 endpoint (a) and bounded trip-2 (b)

Scored exactly as pre-committed: recovery = fresh trip-2 index / trip-1 index **at this level** (must be ≥ 0.25); margin = fresh trip-2 index / scrambled trip-2 index (must be ≥ 2×). Bounded trip-2 additionally requires the fresh arm within the field-energy ceiling (2.0 × E_1 at this level) at the trip-2 window. Absolute indices are printed, not just ratios.

| Grid | Map | Width | Trip 1 | Fresh 2 | Recovery | Scram 2 | Margin | Alone 2 | Endpoint | Fresh E ratio @2 | Bounded |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0203 | 0.0202 | 0.995 ✓ | 0.0006 | 33.2× ✓ | 0.0003 | **PASS** | 1.87 ✓ | **PASS** |
| 200 | aperiodic | 80 | 0.1569 | 0.1199 | 0.764 ✓ | 0.0026 | 46.1× ✓ | 0.0013 | **PASS** | 1.85 ✓ | **PASS** |
| 200 | periodic | 40 | 0.0821 | 0.0551 | 0.672 ✓ | 0.0131 | 4.2× ✓ | 0.0097 | **PASS** | 1.69 ✓ | **PASS** |
| 200 | periodic | 80 | 0.1136 | 0.0816 | 0.718 ✓ | 0.0109 | 7.5× ✓ | 0.0097 | **PASS** | 1.70 ✓ | **PASS** |
| 300 | aperiodic | 40 | 0.0182 | 0.0214 | 1.179 ✓ | 0.0012 | 17.7× ✓ | 0.0009 | **PASS** | 2.04 ✗ | **FAIL** |
| 300 | aperiodic | 80 | 0.1370 | 0.1234 | 0.901 ✓ | 0.0023 | 54.2× ✓ | 0.0023 | **PASS** | 1.82 ✓ | **PASS** |
| 300 | periodic | 40 | 0.0765 | 0.0774 | 1.013 ✓ | 0.0030 | 25.9× ✓ | 0.0017 | **PASS** | 1.88 ✓ | **PASS** |
| 300 | periodic | 80 | 0.1028 | 0.1088 | 1.058 ✓ | 0.0027 | 40.8× ✓ | 0.0019 | **PASS** | 1.87 ✓ | **PASS** |

**Endpoint: 8 of 8 pass. Bounded trip-2: 7 of 8 pass.**

### Field-energy ceiling — check at every trip window

Ceiling per configuration: 2.0 × E_1 (E_1 = trip-1 window-mean total field energy at this level, printed absolutely). Circulation alone never breaches at any level (at the lossy levels its energy decays by construction). Breach trips by arm:

| Grid | Map | Width | E_1 | Fresh breach trips | Scrambled breach trips | Alone breach trips | Fresh E ratio @ trip 10 |
|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 2.040 | 3–10 | 4–10 | none | 22.68 |
| 200 | aperiodic | 80 | 7.767 | 3–10 | 4–10 | none | 18.92 |
| 200 | periodic | 40 | 4.552 | 3–10 | 4–10 | none | 29.04 |
| 200 | periodic | 80 | 5.962 | 3–10 | 4–10 | none | 31.71 |
| 300 | aperiodic | 40 | 1.801 | 2–10 | 4–10 | none | 37.17 |
| 300 | aperiodic | 80 | 6.744 | 3–10 | 5–10 | none | 23.86 |
| 300 | periodic | 40 | 4.087 | 3–10 | 4–10 | none | 28.29 |
| 300 | periodic | 80 | 5.468 | 3–10 | 4–10 | none | 29.21 |

### Persistence check — trips 3–10 (per-trip scoring)

**Result: every-trip refocusing FAILS in all of the configurations at this level** (0/8 configurations sustain all eight trips). Per-trip scoring (Rec = recovery vs this level's trip 1, must be ≥ 0.25; Mar = margin vs scrambled, must be ≥ 2×; E = fresh window-mean energy / E_1, ceiling 2.0):

**Grid 200, aperiodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0075 | 0.0009 | 0.371 ✓ | 8.58 ✓ | 2.72 | ✗ | FAIL |
| 4 | 0.0023 | 0.0013 | 0.114 ✗ | 1.83 ✗ | 4.28 | ✗ | FAIL |
| 5 | 0.0023 | 0.0009 | 0.115 ✗ | 2.62 ✓ | 6.68 | ✗ | FAIL |
| 6 | 0.0020 | 0.0009 | 0.098 ✗ | 2.09 ✓ | 10.36 | ✗ | FAIL |
| 7 | 0.0020 | 0.0009 | 0.101 ✗ | 2.39 ✓ | 13.29 | ✗ | FAIL |
| 8 | 0.0023 | 0.0010 | 0.113 ✗ | 2.26 ✓ | 16.31 | ✗ | FAIL |
| 9 | 0.0024 | 0.0010 | 0.116 ✗ | 2.47 ✓ | 20.46 | ✗ | FAIL |
| 10 | 0.0028 | 0.0008 | 0.138 ✗ | 3.55 ✓ | 22.68 | ✗ | FAIL |

**Grid 200, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0107 | 0.0025 | 0.068 ✗ | 4.29 ✓ | 3.11 | ✗ | FAIL |
| 4 | 0.0080 | 0.0048 | 0.051 ✗ | 1.67 ✗ | 4.66 | ✗ | FAIL |
| 5 | 0.0121 | 0.0047 | 0.077 ✗ | 2.59 ✓ | 7.16 | ✗ | FAIL |
| 6 | 0.0111 | 0.0067 | 0.071 ✗ | 1.66 ✗ | 9.80 | ✗ | FAIL |
| 7 | 0.0122 | 0.0053 | 0.078 ✗ | 2.31 ✓ | 12.28 | ✗ | FAIL |
| 8 | 0.0134 | 0.0056 | 0.085 ✗ | 2.40 ✓ | 14.56 | ✗ | FAIL |
| 9 | 0.0215 | 0.0058 | 0.137 ✗ | 3.72 ✓ | 16.82 | ✗ | FAIL |
| 10 | 0.0203 | 0.0074 | 0.129 ✗ | 2.75 ✓ | 18.92 | ✗ | FAIL |

**Grid 200, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0031 | 0.0031 | 0.038 ✗ | 1.00 ✗ | 2.68 | ✗ | FAIL |
| 4 | 0.0036 | 0.0031 | 0.044 ✗ | 1.19 ✗ | 6.09 | ✗ | FAIL |
| 5 | 0.0049 | 0.0035 | 0.059 ✗ | 1.41 ✗ | 10.68 | ✗ | FAIL |
| 6 | 0.0067 | 0.0053 | 0.082 ✗ | 1.26 ✗ | 13.94 | ✗ | FAIL |
| 7 | 0.0119 | 0.0086 | 0.145 ✗ | 1.39 ✗ | 17.46 | ✗ | FAIL |
| 8 | 0.0143 | 0.0053 | 0.174 ✗ | 2.70 ✓ | 21.08 | ✗ | FAIL |
| 9 | 0.0134 | 0.0060 | 0.163 ✗ | 2.23 ✓ | 25.11 | ✗ | FAIL |
| 10 | 0.0133 | 0.0071 | 0.162 ✗ | 1.88 ✗ | 29.04 | ✗ | FAIL |

**Grid 200, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0060 | 0.0026 | 0.052 ✗ | 2.27 ✓ | 3.02 | ✗ | FAIL |
| 4 | 0.0108 | 0.0027 | 0.095 ✗ | 4.06 ✓ | 5.44 | ✗ | FAIL |
| 5 | 0.0060 | 0.0033 | 0.052 ✗ | 1.82 ✗ | 9.64 | ✗ | FAIL |
| 6 | 0.0090 | 0.0066 | 0.079 ✗ | 1.36 ✗ | 13.22 | ✗ | FAIL |
| 7 | 0.0120 | 0.0079 | 0.106 ✗ | 1.51 ✗ | 17.58 | ✗ | FAIL |
| 8 | 0.0131 | 0.0061 | 0.115 ✗ | 2.16 ✓ | 21.87 | ✗ | FAIL |
| 9 | 0.0152 | 0.0051 | 0.134 ✗ | 2.99 ✓ | 27.05 | ✗ | FAIL |
| 10 | 0.0114 | 0.0062 | 0.100 ✗ | 1.84 ✗ | 31.71 | ✗ | FAIL |

**Grid 300, aperiodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0078 | 0.0007 | 0.430 ✓ | 11.85 ✓ | 2.78 | ✗ | FAIL |
| 4 | 0.0055 | 0.0007 | 0.301 ✓ | 7.92 ✓ | 4.31 | ✗ | FAIL |
| 5 | 0.0018 | 0.0004 | 0.099 ✗ | 4.10 ✓ | 7.43 | ✗ | FAIL |
| 6 | 0.0016 | 0.0006 | 0.086 ✗ | 2.69 ✓ | 11.73 | ✗ | FAIL |
| 7 | 0.0020 | 0.0008 | 0.112 ✗ | 2.69 ✓ | 18.05 | ✗ | FAIL |
| 8 | 0.0028 | 0.0011 | 0.153 ✗ | 2.52 ✓ | 24.43 | ✗ | FAIL |
| 9 | 0.0033 | 0.0009 | 0.180 ✗ | 3.64 ✓ | 30.96 | ✗ | FAIL |
| 10 | 0.0025 | 0.0006 | 0.139 ✗ | 4.10 ✓ | 37.17 | ✗ | FAIL |

**Grid 300, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0152 | 0.0038 | 0.111 ✗ | 3.99 ✓ | 2.82 | ✗ | FAIL |
| 4 | 0.0154 | 0.0033 | 0.113 ✗ | 4.65 ✓ | 4.37 | ✗ | FAIL |
| 5 | 0.0059 | 0.0023 | 0.043 ✗ | 2.54 ✓ | 6.58 | ✗ | FAIL |
| 6 | 0.0121 | 0.0031 | 0.088 ✗ | 3.88 ✓ | 9.90 | ✗ | FAIL |
| 7 | 0.0129 | 0.0043 | 0.094 ✗ | 2.96 ✓ | 13.50 | ✗ | FAIL |
| 8 | 0.0148 | 0.0046 | 0.108 ✗ | 3.18 ✓ | 16.86 | ✗ | FAIL |
| 9 | 0.0202 | 0.0053 | 0.148 ✗ | 3.79 ✓ | 20.60 | ✗ | FAIL |
| 10 | 0.0189 | 0.0058 | 0.138 ✗ | 3.23 ✓ | 23.86 | ✗ | FAIL |

**Grid 300, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0148 | 0.0081 | 0.193 ✗ | 1.81 ✗ | 2.84 | ✗ | FAIL |
| 4 | 0.0111 | 0.0025 | 0.145 ✗ | 4.50 ✓ | 4.36 | ✗ | FAIL |
| 5 | 0.0031 | 0.0023 | 0.040 ✗ | 1.35 ✗ | 8.41 | ✗ | FAIL |
| 6 | 0.0087 | 0.0034 | 0.114 ✗ | 2.53 ✓ | 12.33 | ✗ | FAIL |
| 7 | 0.0068 | 0.0045 | 0.089 ✗ | 1.52 ✗ | 17.29 | ✗ | FAIL |
| 8 | 0.0091 | 0.0053 | 0.119 ✗ | 1.71 ✗ | 20.62 | ✗ | FAIL |
| 9 | 0.0172 | 0.0085 | 0.225 ✗ | 2.03 ✓ | 25.53 | ✗ | FAIL |
| 10 | 0.0125 | 0.0066 | 0.164 ✗ | 1.88 ✗ | 28.29 | ✗ | FAIL |

**Grid 300, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0142 | 0.0100 | 0.138 ✗ | 1.42 ✗ | 3.26 | ✗ | FAIL |
| 4 | 0.0124 | 0.0038 | 0.120 ✗ | 3.27 ✓ | 4.88 | ✗ | FAIL |
| 5 | 0.0045 | 0.0025 | 0.043 ✗ | 1.79 ✗ | 8.63 | ✗ | FAIL |
| 6 | 0.0128 | 0.0035 | 0.125 ✗ | 3.69 ✓ | 12.59 | ✗ | FAIL |
| 7 | 0.0092 | 0.0039 | 0.090 ✗ | 2.37 ✓ | 16.69 | ✗ | FAIL |
| 8 | 0.0120 | 0.0058 | 0.116 ✗ | 2.07 ✓ | 20.88 | ✗ | FAIL |
| 9 | 0.0234 | 0.0090 | 0.228 ✗ | 2.59 ✓ | 24.93 | ✗ | FAIL |
| 10 | 0.0147 | 0.0057 | 0.143 ✗ | 2.59 ✓ | 29.21 | ✗ | FAIL |

### Tables — dwell and field energy per trip

Normalized focal dwell index per trip. F = fresh re-conjugation (budgeted), S = phase-scrambled (budgeted), A = circulation alone. Absolute indices — compare the trip-1 column across levels to see the lossy baselines fall.

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0203 | 0.0821 | 0.0203 | 0.0821 | 0.0203 | 0.0821 |
| 2 | 0.0202 | 0.0551 | 0.0006 | 0.0131 | 0.0003 | 0.0097 |
| 3 | 0.0075 | 0.0031 | 0.0009 | 0.0031 | 0.0004 | 0.0027 |
| 4 | 0.0023 | 0.0036 | 0.0013 | 0.0031 | 0.0003 | 0.0012 |
| 5 | 0.0023 | 0.0049 | 0.0009 | 0.0035 | 0.0004 | 0.0016 |
| 6 | 0.0020 | 0.0067 | 0.0009 | 0.0053 | 0.0007 | 0.0030 |
| 7 | 0.0020 | 0.0119 | 0.0009 | 0.0086 | 0.0003 | 0.0051 |
| 8 | 0.0023 | 0.0143 | 0.0010 | 0.0053 | 0.0003 | 0.0019 |
| 9 | 0.0024 | 0.0134 | 0.0010 | 0.0060 | 0.0003 | 0.0018 |
| 10 | 0.0028 | 0.0133 | 0.0008 | 0.0071 | 0.0003 | 0.0022 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1569 | 0.1136 | 0.1569 | 0.1136 | 0.1569 | 0.1136 |
| 2 | 0.1199 | 0.0816 | 0.0026 | 0.0109 | 0.0013 | 0.0097 |
| 3 | 0.0107 | 0.0060 | 0.0025 | 0.0026 | 0.0013 | 0.0026 |
| 4 | 0.0080 | 0.0108 | 0.0048 | 0.0027 | 0.0020 | 0.0016 |
| 5 | 0.0121 | 0.0060 | 0.0047 | 0.0033 | 0.0015 | 0.0017 |
| 6 | 0.0111 | 0.0090 | 0.0067 | 0.0066 | 0.0022 | 0.0036 |
| 7 | 0.0122 | 0.0120 | 0.0053 | 0.0079 | 0.0008 | 0.0053 |
| 8 | 0.0134 | 0.0131 | 0.0056 | 0.0061 | 0.0013 | 0.0021 |
| 9 | 0.0215 | 0.0152 | 0.0058 | 0.0051 | 0.0009 | 0.0022 |
| 10 | 0.0203 | 0.0114 | 0.0074 | 0.0062 | 0.0016 | 0.0021 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0182 | 0.0765 | 0.0182 | 0.0765 | 0.0182 | 0.0765 |
| 2 | 0.0214 | 0.0774 | 0.0012 | 0.0030 | 0.0009 | 0.0017 |
| 3 | 0.0078 | 0.0148 | 0.0007 | 0.0081 | 0.0003 | 0.0095 |
| 4 | 0.0055 | 0.0111 | 0.0007 | 0.0025 | 0.0002 | 0.0014 |
| 5 | 0.0018 | 0.0031 | 0.0004 | 0.0023 | 0.0002 | 0.0014 |
| 6 | 0.0016 | 0.0087 | 0.0006 | 0.0034 | 0.0003 | 0.0012 |
| 7 | 0.0020 | 0.0068 | 0.0008 | 0.0045 | 0.0003 | 0.0013 |
| 8 | 0.0028 | 0.0091 | 0.0011 | 0.0053 | 0.0005 | 0.0028 |
| 9 | 0.0033 | 0.0172 | 0.0009 | 0.0085 | 0.0005 | 0.0046 |
| 10 | 0.0025 | 0.0125 | 0.0006 | 0.0066 | 0.0002 | 0.0013 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1370 | 0.1028 | 0.1370 | 0.1028 | 0.1370 | 0.1028 |
| 2 | 0.1234 | 0.1088 | 0.0023 | 0.0027 | 0.0023 | 0.0019 |
| 3 | 0.0152 | 0.0142 | 0.0038 | 0.0100 | 0.0010 | 0.0100 |
| 4 | 0.0154 | 0.0124 | 0.0033 | 0.0038 | 0.0016 | 0.0019 |
| 5 | 0.0059 | 0.0045 | 0.0023 | 0.0025 | 0.0009 | 0.0014 |
| 6 | 0.0121 | 0.0128 | 0.0031 | 0.0035 | 0.0008 | 0.0011 |
| 7 | 0.0129 | 0.0092 | 0.0043 | 0.0039 | 0.0015 | 0.0015 |
| 8 | 0.0148 | 0.0120 | 0.0046 | 0.0058 | 0.0014 | 0.0031 |
| 9 | 0.0202 | 0.0234 | 0.0053 | 0.0090 | 0.0019 | 0.0046 |
| 10 | 0.0189 | 0.0147 | 0.0058 | 0.0057 | 0.0008 | 0.0014 |

Window-mean total field energy per trip (absolute; the ceiling is 2.0 × the trip-1 value at this level).

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 2.040 | 4.552 | 2.040 | 4.552 | 2.040 | 4.552 |
| 2 | 3.815 | 7.695 | 2.493 | 5.957 | 1.836 | 4.095 |
| 3 | 5.550 | 12.189 | 3.548 | 7.550 | 1.652 | 3.684 |
| 4 | 8.729 | 27.724 | 6.772 | 14.144 | 1.487 | 3.320 |
| 5 | 13.627 | 48.635 | 9.191 | 20.713 | 1.338 | 2.990 |
| 6 | 21.132 | 63.437 | 11.002 | 26.440 | 1.205 | 2.688 |
| 7 | 27.103 | 79.479 | 13.327 | 32.409 | 1.084 | 2.417 |
| 8 | 33.260 | 95.945 | 14.632 | 38.233 | 0.976 | 2.178 |
| 9 | 41.738 | 114.284 | 16.868 | 43.221 | 0.878 | 1.958 |
| 10 | 46.255 | 132.175 | 17.332 | 46.819 | 0.791 | 1.763 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 7.767 | 5.962 | 7.767 | 5.962 | 7.767 | 5.962 |
| 2 | 14.404 | 10.165 | 9.362 | 6.668 | 6.992 | 5.363 |
| 3 | 24.126 | 18.007 | 12.386 | 9.329 | 6.290 | 4.826 |
| 4 | 36.205 | 32.433 | 18.861 | 15.361 | 5.661 | 4.349 |
| 5 | 55.625 | 57.451 | 26.684 | 22.933 | 5.096 | 3.915 |
| 6 | 76.081 | 78.794 | 33.875 | 29.551 | 4.587 | 3.521 |
| 7 | 95.373 | 104.793 | 42.382 | 36.884 | 4.129 | 3.166 |
| 8 | 113.112 | 130.369 | 47.441 | 42.410 | 3.714 | 2.852 |
| 9 | 130.639 | 161.299 | 53.880 | 49.006 | 3.343 | 2.566 |
| 10 | 146.943 | 189.064 | 58.714 | 54.097 | 3.010 | 2.309 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 1.801 | 4.087 | 1.801 | 4.087 | 1.801 | 4.087 |
| 2 | 3.668 | 7.689 | 1.943 | 4.841 | 1.621 | 3.679 |
| 3 | 5.016 | 11.625 | 2.205 | 5.742 | 1.459 | 3.310 |
| 4 | 7.763 | 17.819 | 3.755 | 9.482 | 1.313 | 2.979 |
| 5 | 13.382 | 34.359 | 6.105 | 15.472 | 1.182 | 2.681 |
| 6 | 21.126 | 50.410 | 7.951 | 21.244 | 1.064 | 2.413 |
| 7 | 32.509 | 70.650 | 10.289 | 26.758 | 0.957 | 2.172 |
| 8 | 44.005 | 84.253 | 11.833 | 31.853 | 0.862 | 1.955 |
| 9 | 55.773 | 104.341 | 13.671 | 36.867 | 0.775 | 1.759 |
| 10 | 66.946 | 115.634 | 16.005 | 42.140 | 0.697 | 1.583 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 6.744 | 5.468 | 6.744 | 5.468 | 6.744 | 5.468 |
| 2 | 12.266 | 10.249 | 7.450 | 6.257 | 6.070 | 4.922 |
| 3 | 19.030 | 17.827 | 8.749 | 7.659 | 5.462 | 4.429 |
| 4 | 29.500 | 26.679 | 11.690 | 11.810 | 4.916 | 3.986 |
| 5 | 44.360 | 47.172 | 18.550 | 20.043 | 4.425 | 3.587 |
| 6 | 66.764 | 68.826 | 24.551 | 28.284 | 3.983 | 3.228 |
| 7 | 91.072 | 91.269 | 31.721 | 34.944 | 3.584 | 2.906 |
| 8 | 113.674 | 114.137 | 37.659 | 41.570 | 3.226 | 2.615 |
| 9 | 138.939 | 136.326 | 43.424 | 48.673 | 2.902 | 2.353 |
| 10 | 160.918 | 159.714 | 48.475 | 55.106 | 2.612 | 2.118 |

### Net energy differences (arm − circulation alone)

Reported as **net energy differences** (Linear's language): window-mean total energy of the arm minus that of circulation alone in the same configuration at this level. These are not independent measurements of source work. Net difference at the trip-2 window / at the trip-10 window:

| Grid | Map | Width | Fresh @2 | Fresh @10 | Scram @2 | Scram @10 |
|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | +2.0 | +45.5 | +0.7 | +16.5 |
| 200 | aperiodic | 80 | +7.4 | +143.9 | +2.4 | +55.7 |
| 200 | periodic | 40 | +3.6 | +130.4 | +1.9 | +45.1 |
| 200 | periodic | 80 | +4.8 | +186.8 | +1.3 | +51.8 |
| 300 | aperiodic | 40 | +2.0 | +66.2 | +0.3 | +15.3 |
| 300 | aperiodic | 80 | +6.2 | +158.3 | +1.4 | +45.9 |
| 300 | periodic | 40 | +4.0 | +114.1 | +1.2 | +40.6 |
| 300 | periodic | 80 | +5.3 | +157.6 | +1.3 | +53.0 |

## Level 0.70 — retention target 0.70 (γ: grid 200 = 4.457443e-04, grid 300 = 2.971850e-04)

### Trip-2 endpoint (a) and bounded trip-2 (b)

Scored exactly as pre-committed: recovery = fresh trip-2 index / trip-1 index **at this level** (must be ≥ 0.25); margin = fresh trip-2 index / scrambled trip-2 index (must be ≥ 2×). Bounded trip-2 additionally requires the fresh arm within the field-energy ceiling (2.0 × E_1 at this level) at the trip-2 window. Absolute indices are printed, not just ratios.

| Grid | Map | Width | Trip 1 | Fresh 2 | Recovery | Scram 2 | Margin | Alone 2 | Endpoint | Fresh E ratio @2 | Bounded |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0177 | 0.0175 | 0.991 ✓ | 0.0005 | 38.6× ✓ | 0.0002 | **PASS** | 1.70 ✓ | **PASS** |
| 200 | aperiodic | 80 | 0.1329 | 0.1035 | 0.778 ✓ | 0.0020 | 51.8× ✓ | 0.0008 | **PASS** | 1.68 ✓ | **PASS** |
| 200 | periodic | 40 | 0.0686 | 0.0485 | 0.707 ✓ | 0.0087 | 5.6× ✓ | 0.0059 | **PASS** | 1.55 ✓ | **PASS** |
| 200 | periodic | 80 | 0.0958 | 0.0716 | 0.748 ✓ | 0.0069 | 10.4× ✓ | 0.0059 | **PASS** | 1.56 ✓ | **PASS** |
| 300 | aperiodic | 40 | 0.0160 | 0.0184 | 1.153 ✓ | 0.0009 | 21.4× ✓ | 0.0006 | **PASS** | 1.84 ✓ | **PASS** |
| 300 | aperiodic | 80 | 0.1172 | 0.1061 | 0.905 ✓ | 0.0015 | 70.1× ✓ | 0.0015 | **PASS** | 1.65 ✓ | **PASS** |
| 300 | periodic | 40 | 0.0647 | 0.0667 | 1.031 ✓ | 0.0022 | 30.7× ✓ | 0.0011 | **PASS** | 1.71 ✓ | **PASS** |
| 300 | periodic | 80 | 0.0875 | 0.0936 | 1.070 ✓ | 0.0019 | 48.6× ✓ | 0.0012 | **PASS** | 1.71 ✓ | **PASS** |

**Endpoint: 8 of 8 pass. Bounded trip-2: 8 of 8 pass.**

### Field-energy ceiling — check at every trip window

Ceiling per configuration: 2.0 × E_1 (E_1 = trip-1 window-mean total field energy at this level, printed absolutely). Circulation alone never breaches at any level (at the lossy levels its energy decays by construction). Breach trips by arm:

| Grid | Map | Width | E_1 | Fresh breach trips | Scrambled breach trips | Alone breach trips | Fresh E ratio @ trip 10 |
|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 1.555 | 3–10 | 4–10 | none | 14.71 |
| 200 | aperiodic | 80 | 5.784 | 3–10 | 4–10 | none | 11.93 |
| 200 | periodic | 40 | 3.383 | 3–10 | 4–10 | none | 17.30 |
| 200 | periodic | 80 | 4.431 | 3–10 | 4–10 | none | 20.54 |
| 300 | aperiodic | 40 | 1.386 | 3–10 | 5–10 | none | 24.56 |
| 300 | aperiodic | 80 | 5.060 | 3–10 | 5–10 | none | 15.82 |
| 300 | periodic | 40 | 3.074 | 3–10 | 4–10 | none | 17.98 |
| 300 | periodic | 80 | 4.074 | 3–10 | 4–10 | none | 19.23 |

### Persistence check — trips 3–10 (per-trip scoring)

**Result: every-trip refocusing FAILS in all of the configurations at this level** (0/8 configurations sustain all eight trips). Per-trip scoring (Rec = recovery vs this level's trip 1, must be ≥ 0.25; Mar = margin vs scrambled, must be ≥ 2×; E = fresh window-mean energy / E_1, ceiling 2.0):

**Grid 200, aperiodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0061 | 0.0006 | 0.343 ✓ | 10.97 ✓ | 2.26 | ✗ | FAIL |
| 4 | 0.0015 | 0.0007 | 0.082 ✗ | 2.02 ✓ | 3.84 | ✗ | FAIL |
| 5 | 0.0010 | 0.0004 | 0.057 ✗ | 2.73 ✓ | 5.75 | ✗ | FAIL |
| 6 | 0.0008 | 0.0003 | 0.045 ✗ | 2.48 ✓ | 8.47 | ✗ | FAIL |
| 7 | 0.0007 | 0.0003 | 0.039 ✗ | 2.57 ✓ | 10.26 | ✗ | FAIL |
| 8 | 0.0008 | 0.0003 | 0.044 ✗ | 2.93 ✓ | 11.74 | ✗ | FAIL |
| 9 | 0.0008 | 0.0002 | 0.044 ✗ | 3.67 ✓ | 14.24 | ✗ | FAIL |
| 10 | 0.0007 | 0.0002 | 0.040 ✗ | 4.20 ✓ | 14.71 | ✗ | FAIL |

**Grid 200, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0080 | 0.0016 | 0.060 ✗ | 4.86 ✓ | 2.70 | ✗ | FAIL |
| 4 | 0.0049 | 0.0025 | 0.037 ✗ | 1.96 ✗ | 4.01 | ✗ | FAIL |
| 5 | 0.0060 | 0.0022 | 0.045 ✗ | 2.72 ✓ | 6.18 | ✗ | FAIL |
| 6 | 0.0046 | 0.0027 | 0.035 ✗ | 1.74 ✗ | 7.96 | ✗ | FAIL |
| 7 | 0.0050 | 0.0021 | 0.038 ✗ | 2.38 ✓ | 9.34 | ✗ | FAIL |
| 8 | 0.0046 | 0.0021 | 0.035 ✗ | 2.20 ✓ | 10.35 | ✗ | FAIL |
| 9 | 0.0076 | 0.0019 | 0.057 ✗ | 4.04 ✓ | 11.25 | ✗ | FAIL |
| 10 | 0.0059 | 0.0021 | 0.044 ✗ | 2.78 ✓ | 11.93 | ✗ | FAIL |

**Grid 200, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0025 | 0.0017 | 0.036 ✗ | 1.43 ✗ | 2.35 | ✗ | FAIL |
| 4 | 0.0020 | 0.0016 | 0.029 ✗ | 1.29 ✗ | 5.66 | ✗ | FAIL |
| 5 | 0.0022 | 0.0017 | 0.032 ✗ | 1.25 ✗ | 9.40 | ✗ | FAIL |
| 6 | 0.0025 | 0.0022 | 0.037 ✗ | 1.17 ✗ | 11.06 | ✗ | FAIL |
| 7 | 0.0040 | 0.0027 | 0.059 ✗ | 1.50 ✗ | 12.98 | ✗ | FAIL |
| 8 | 0.0047 | 0.0019 | 0.069 ✗ | 2.44 ✓ | 14.31 | ✗ | FAIL |
| 9 | 0.0043 | 0.0019 | 0.063 ✗ | 2.24 ✓ | 16.20 | ✗ | FAIL |
| 10 | 0.0038 | 0.0027 | 0.055 ✗ | 1.41 ✗ | 17.30 | ✗ | FAIL |

**Grid 200, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0044 | 0.0014 | 0.045 ✗ | 3.13 ✓ | 2.65 | ✗ | FAIL |
| 4 | 0.0065 | 0.0014 | 0.068 ✗ | 4.82 ✓ | 5.05 | ✗ | FAIL |
| 5 | 0.0025 | 0.0015 | 0.026 ✗ | 1.66 ✗ | 8.61 | ✗ | FAIL |
| 6 | 0.0034 | 0.0023 | 0.035 ✗ | 1.49 ✗ | 10.81 | ✗ | FAIL |
| 7 | 0.0038 | 0.0023 | 0.040 ✗ | 1.68 ✗ | 13.55 | ✗ | FAIL |
| 8 | 0.0037 | 0.0021 | 0.039 ✗ | 1.75 ✗ | 15.81 | ✗ | FAIL |
| 9 | 0.0037 | 0.0016 | 0.039 ✗ | 2.27 ✓ | 18.65 | ✗ | FAIL |
| 10 | 0.0025 | 0.0020 | 0.026 ✗ | 1.28 ✗ | 20.54 | ✗ | FAIL |

**Grid 300, aperiodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0068 | 0.0004 | 0.426 ✓ | 16.47 ✓ | 2.28 | ✗ | FAIL |
| 4 | 0.0040 | 0.0004 | 0.250 ✗ | 11.34 ✓ | 3.54 | ✗ | FAIL |
| 5 | 0.0010 | 0.0002 | 0.061 ✗ | 4.66 ✓ | 6.86 | ✗ | FAIL |
| 6 | 0.0006 | 0.0002 | 0.037 ✗ | 2.66 ✓ | 10.24 | ✗ | FAIL |
| 7 | 0.0006 | 0.0002 | 0.040 ✗ | 2.73 ✓ | 14.91 | ✗ | FAIL |
| 8 | 0.0008 | 0.0003 | 0.051 ✗ | 2.93 ✓ | 18.77 | ✗ | FAIL |
| 9 | 0.0009 | 0.0002 | 0.053 ✗ | 4.42 ✓ | 21.98 | ✗ | FAIL |
| 10 | 0.0006 | 0.0001 | 0.035 ✗ | 4.05 ✓ | 24.56 | ✗ | FAIL |

**Grid 300, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0130 | 0.0028 | 0.111 ✗ | 4.69 ✓ | 2.39 | ✗ | FAIL |
| 4 | 0.0100 | 0.0019 | 0.085 ✗ | 5.28 ✓ | 3.62 | ✗ | FAIL |
| 5 | 0.0031 | 0.0011 | 0.027 ✗ | 2.85 ✓ | 5.80 | ✗ | FAIL |
| 6 | 0.0058 | 0.0015 | 0.049 ✗ | 3.84 ✓ | 8.47 | ✗ | FAIL |
| 7 | 0.0054 | 0.0016 | 0.046 ✗ | 3.36 ✓ | 10.89 | ✗ | FAIL |
| 8 | 0.0060 | 0.0015 | 0.051 ✗ | 3.91 ✓ | 12.62 | ✗ | FAIL |
| 9 | 0.0076 | 0.0017 | 0.065 ✗ | 4.54 ✓ | 14.58 | ✗ | FAIL |
| 10 | 0.0064 | 0.0018 | 0.054 ✗ | 3.53 ✓ | 15.82 | ✗ | FAIL |

**Grid 300, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0089 | 0.0039 | 0.137 ✗ | 2.28 ✓ | 2.36 | ✗ | FAIL |
| 4 | 0.0079 | 0.0012 | 0.123 ✗ | 6.42 ✓ | 3.93 | ✗ | FAIL |
| 5 | 0.0016 | 0.0010 | 0.025 ✗ | 1.54 ✗ | 7.72 | ✗ | FAIL |
| 6 | 0.0036 | 0.0014 | 0.055 ✗ | 2.55 ✓ | 10.36 | ✗ | FAIL |
| 7 | 0.0024 | 0.0018 | 0.036 ✗ | 1.29 ✗ | 13.56 | ✗ | FAIL |
| 8 | 0.0030 | 0.0017 | 0.046 ✗ | 1.77 ✗ | 14.78 | ✗ | FAIL |
| 9 | 0.0036 | 0.0022 | 0.055 ✗ | 1.62 ✗ | 17.43 | ✗ | FAIL |
| 10 | 0.0033 | 0.0022 | 0.051 ✗ | 1.52 ✗ | 17.98 | ✗ | FAIL |

**Grid 300, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0089 | 0.0050 | 0.102 ✗ | 1.79 ✗ | 2.83 | ✗ | FAIL |
| 4 | 0.0082 | 0.0018 | 0.094 ✗ | 4.49 ✓ | 4.30 | ✗ | FAIL |
| 5 | 0.0023 | 0.0011 | 0.026 ✗ | 2.11 ✓ | 7.72 | ✗ | FAIL |
| 6 | 0.0052 | 0.0015 | 0.060 ✗ | 3.43 ✓ | 10.58 | ✗ | FAIL |
| 7 | 0.0035 | 0.0014 | 0.040 ✗ | 2.42 ✓ | 13.09 | ✗ | FAIL |
| 8 | 0.0040 | 0.0019 | 0.046 ✗ | 2.10 ✓ | 15.32 | ✗ | FAIL |
| 9 | 0.0051 | 0.0022 | 0.058 ✗ | 2.29 ✓ | 17.25 | ✗ | FAIL |
| 10 | 0.0042 | 0.0022 | 0.048 ✗ | 1.92 ✗ | 19.23 | ✗ | FAIL |

### Tables — dwell and field energy per trip

Normalized focal dwell index per trip. F = fresh re-conjugation (budgeted), S = phase-scrambled (budgeted), A = circulation alone. Absolute indices — compare the trip-1 column across levels to see the lossy baselines fall.

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0177 | 0.0686 | 0.0177 | 0.0686 | 0.0177 | 0.0686 |
| 2 | 0.0175 | 0.0485 | 0.0005 | 0.0087 | 0.0002 | 0.0059 |
| 3 | 0.0061 | 0.0025 | 0.0006 | 0.0017 | 0.0002 | 0.0013 |
| 4 | 0.0015 | 0.0020 | 0.0007 | 0.0016 | 0.0001 | 0.0005 |
| 5 | 0.0010 | 0.0022 | 0.0004 | 0.0017 | 0.0001 | 0.0005 |
| 6 | 0.0008 | 0.0025 | 0.0003 | 0.0022 | 0.0002 | 0.0007 |
| 7 | 0.0007 | 0.0040 | 0.0003 | 0.0027 | 0.0001 | 0.0009 |
| 8 | 0.0008 | 0.0047 | 0.0003 | 0.0019 | 0.0000 | 0.0003 |
| 9 | 0.0008 | 0.0043 | 0.0002 | 0.0019 | 0.0000 | 0.0002 |
| 10 | 0.0007 | 0.0038 | 0.0002 | 0.0027 | 0.0000 | 0.0002 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1329 | 0.0958 | 0.1329 | 0.0958 | 0.1329 | 0.0958 |
| 2 | 0.1035 | 0.0716 | 0.0020 | 0.0069 | 0.0008 | 0.0059 |
| 3 | 0.0080 | 0.0044 | 0.0016 | 0.0014 | 0.0006 | 0.0013 |
| 4 | 0.0049 | 0.0065 | 0.0025 | 0.0014 | 0.0008 | 0.0006 |
| 5 | 0.0060 | 0.0025 | 0.0022 | 0.0015 | 0.0005 | 0.0005 |
| 6 | 0.0046 | 0.0034 | 0.0027 | 0.0023 | 0.0005 | 0.0009 |
| 7 | 0.0050 | 0.0038 | 0.0021 | 0.0023 | 0.0002 | 0.0010 |
| 8 | 0.0046 | 0.0037 | 0.0021 | 0.0021 | 0.0002 | 0.0003 |
| 9 | 0.0076 | 0.0037 | 0.0019 | 0.0016 | 0.0001 | 0.0002 |
| 10 | 0.0059 | 0.0025 | 0.0021 | 0.0020 | 0.0001 | 0.0002 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0160 | 0.0647 | 0.0160 | 0.0647 | 0.0160 | 0.0647 |
| 2 | 0.0184 | 0.0667 | 0.0009 | 0.0022 | 0.0006 | 0.0011 |
| 3 | 0.0068 | 0.0089 | 0.0004 | 0.0039 | 0.0002 | 0.0046 |
| 4 | 0.0040 | 0.0079 | 0.0004 | 0.0012 | 0.0001 | 0.0006 |
| 5 | 0.0010 | 0.0016 | 0.0002 | 0.0010 | 0.0001 | 0.0004 |
| 6 | 0.0006 | 0.0036 | 0.0002 | 0.0014 | 0.0001 | 0.0003 |
| 7 | 0.0006 | 0.0024 | 0.0002 | 0.0018 | 0.0001 | 0.0003 |
| 8 | 0.0008 | 0.0030 | 0.0003 | 0.0017 | 0.0001 | 0.0004 |
| 9 | 0.0009 | 0.0036 | 0.0002 | 0.0022 | 0.0001 | 0.0005 |
| 10 | 0.0006 | 0.0033 | 0.0001 | 0.0022 | 0.0000 | 0.0001 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1172 | 0.0875 | 0.1172 | 0.0875 | 0.1172 | 0.0875 |
| 2 | 0.1061 | 0.0936 | 0.0015 | 0.0019 | 0.0015 | 0.0012 |
| 3 | 0.0130 | 0.0089 | 0.0028 | 0.0050 | 0.0005 | 0.0048 |
| 4 | 0.0100 | 0.0082 | 0.0019 | 0.0018 | 0.0006 | 0.0008 |
| 5 | 0.0031 | 0.0023 | 0.0011 | 0.0011 | 0.0003 | 0.0004 |
| 6 | 0.0058 | 0.0052 | 0.0015 | 0.0015 | 0.0002 | 0.0003 |
| 7 | 0.0054 | 0.0035 | 0.0016 | 0.0014 | 0.0003 | 0.0003 |
| 8 | 0.0060 | 0.0040 | 0.0015 | 0.0019 | 0.0002 | 0.0005 |
| 9 | 0.0076 | 0.0051 | 0.0017 | 0.0022 | 0.0002 | 0.0005 |
| 10 | 0.0064 | 0.0042 | 0.0018 | 0.0022 | 0.0001 | 0.0001 |

Window-mean total field energy per trip (absolute; the ceiling is 2.0 × the trip-1 value at this level).

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 1.555 | 3.383 | 1.555 | 3.383 | 1.555 | 3.383 |
| 2 | 2.637 | 5.233 | 1.612 | 3.793 | 1.088 | 2.367 |
| 3 | 3.516 | 7.943 | 2.237 | 4.650 | 0.762 | 1.656 |
| 4 | 5.977 | 19.142 | 4.729 | 9.801 | 0.533 | 1.161 |
| 5 | 8.934 | 31.780 | 5.793 | 13.654 | 0.373 | 0.813 |
| 6 | 13.169 | 37.406 | 6.284 | 16.353 | 0.261 | 0.568 |
| 7 | 15.947 | 43.898 | 7.193 | 18.776 | 0.183 | 0.398 |
| 8 | 18.248 | 48.412 | 7.156 | 20.812 | 0.128 | 0.279 |
| 9 | 22.137 | 54.806 | 7.650 | 22.080 | 0.090 | 0.195 |
| 10 | 22.872 | 58.516 | 7.168 | 21.913 | 0.063 | 0.136 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 5.784 | 4.431 | 5.784 | 4.431 | 5.784 | 4.431 |
| 2 | 9.736 | 6.893 | 5.876 | 4.122 | 4.050 | 3.100 |
| 3 | 15.626 | 11.724 | 7.457 | 5.676 | 2.834 | 2.169 |
| 4 | 23.168 | 22.371 | 12.420 | 10.516 | 1.983 | 1.521 |
| 5 | 35.767 | 38.157 | 17.291 | 15.352 | 1.389 | 1.065 |
| 6 | 46.057 | 47.901 | 20.693 | 18.458 | 0.972 | 0.745 |
| 7 | 54.042 | 60.016 | 24.472 | 21.857 | 0.681 | 0.521 |
| 8 | 59.855 | 70.043 | 24.729 | 23.124 | 0.476 | 0.365 |
| 9 | 65.055 | 82.652 | 26.463 | 25.314 | 0.333 | 0.255 |
| 10 | 69.014 | 90.988 | 26.661 | 25.495 | 0.233 | 0.179 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 1.386 | 3.074 | 1.386 | 3.074 | 1.386 | 3.074 |
| 2 | 2.555 | 5.257 | 1.231 | 3.048 | 0.970 | 2.153 |
| 3 | 3.163 | 7.264 | 1.242 | 3.379 | 0.679 | 1.506 |
| 4 | 4.903 | 12.069 | 2.599 | 6.739 | 0.475 | 1.055 |
| 5 | 9.500 | 23.742 | 4.121 | 10.978 | 0.333 | 0.738 |
| 6 | 14.186 | 31.838 | 4.908 | 13.773 | 0.233 | 0.517 |
| 7 | 20.656 | 41.697 | 6.001 | 16.127 | 0.163 | 0.362 |
| 8 | 26.013 | 45.435 | 6.343 | 18.007 | 0.114 | 0.253 |
| 9 | 30.452 | 53.572 | 6.897 | 19.834 | 0.080 | 0.177 |
| 10 | 34.036 | 55.263 | 7.810 | 21.611 | 0.056 | 0.124 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 5.060 | 4.074 | 5.060 | 4.074 | 5.060 | 4.074 |
| 2 | 8.346 | 6.955 | 4.633 | 3.918 | 3.542 | 2.852 |
| 3 | 12.109 | 11.509 | 4.916 | 4.409 | 2.479 | 1.996 |
| 4 | 18.310 | 17.515 | 7.423 | 8.170 | 1.736 | 1.397 |
| 5 | 29.368 | 31.466 | 13.213 | 14.161 | 1.215 | 0.978 |
| 6 | 42.851 | 43.080 | 16.159 | 18.457 | 0.851 | 0.685 |
| 7 | 55.110 | 53.344 | 19.514 | 20.699 | 0.595 | 0.479 |
| 8 | 63.853 | 62.394 | 21.095 | 23.055 | 0.417 | 0.336 |
| 9 | 73.774 | 70.288 | 22.548 | 25.643 | 0.292 | 0.235 |
| 10 | 80.071 | 78.339 | 23.395 | 27.250 | 0.204 | 0.164 |

### Net energy differences (arm − circulation alone)

Reported as **net energy differences** (Linear's language): window-mean total energy of the arm minus that of circulation alone in the same configuration at this level. These are not independent measurements of source work. Net difference at the trip-2 window / at the trip-10 window:

| Grid | Map | Width | Fresh @2 | Fresh @10 | Scram @2 | Scram @10 |
|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | +1.5 | +22.8 | +0.5 | +7.1 |
| 200 | aperiodic | 80 | +5.7 | +68.8 | +1.8 | +26.4 |
| 200 | periodic | 40 | +2.9 | +58.4 | +1.4 | +21.8 |
| 200 | periodic | 80 | +3.8 | +90.8 | +1.0 | +25.3 |
| 300 | aperiodic | 40 | +1.6 | +34.0 | +0.3 | +7.8 |
| 300 | aperiodic | 80 | +4.8 | +79.9 | +1.1 | +23.2 |
| 300 | periodic | 40 | +3.1 | +55.1 | +0.9 | +21.5 |
| 300 | periodic | 80 | +4.1 | +78.2 | +1.1 | +27.1 |

## Level 0.50 — retention target 0.50 (γ: grid 200 = 8.660587e-04, grid 300 = 5.774559e-04)

### Trip-2 endpoint (a) and bounded trip-2 (b)

Scored exactly as pre-committed: recovery = fresh trip-2 index / trip-1 index **at this level** (must be ≥ 0.25); margin = fresh trip-2 index / scrambled trip-2 index (must be ≥ 2×). Bounded trip-2 additionally requires the fresh arm within the field-energy ceiling (2.0 × E_1 at this level) at the trip-2 window. Absolute indices are printed, not just ratios.

| Grid | Map | Width | Trip 1 | Fresh 2 | Recovery | Scram 2 | Margin | Alone 2 | Endpoint | Fresh E ratio @2 | Bounded |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0148 | 0.0146 | 0.985 ✓ | 0.0003 | 45.7× ✓ | 0.0001 | **PASS** | 1.53 ✓ | **PASS** |
| 200 | aperiodic | 80 | 0.1070 | 0.0850 | 0.794 ✓ | 0.0015 | 58.1× ✓ | 0.0004 | **PASS** | 1.52 ✓ | **PASS** |
| 200 | periodic | 40 | 0.0542 | 0.0410 | 0.756 ✓ | 0.0051 | 8.0× ✓ | 0.0031 | **PASS** | 1.41 ✓ | **PASS** |
| 200 | periodic | 80 | 0.0767 | 0.0604 | 0.788 ✓ | 0.0037 | 16.2× ✓ | 0.0031 | **PASS** | 1.42 ✓ | **PASS** |
| 300 | aperiodic | 40 | 0.0135 | 0.0152 | 1.123 ✓ | 0.0006 | 27.0× ✓ | 0.0004 | **PASS** | 1.65 ✓ | **PASS** |
| 300 | aperiodic | 80 | 0.0956 | 0.0870 | 0.910 ✓ | 0.0009 | 96.6× ✓ | 0.0008 | **PASS** | 1.49 ✓ | **PASS** |
| 300 | periodic | 40 | 0.0521 | 0.0549 | 1.055 ✓ | 0.0015 | 37.1× ✓ | 0.0006 | **PASS** | 1.55 ✓ | **PASS** |
| 300 | periodic | 80 | 0.0709 | 0.0769 | 1.085 ✓ | 0.0013 | 58.6× ✓ | 0.0007 | **PASS** | 1.55 ✓ | **PASS** |

**Endpoint: 8 of 8 pass. Bounded trip-2: 8 of 8 pass.**

### Field-energy ceiling — check at every trip window

Ceiling per configuration: 2.0 × E_1 (E_1 = trip-1 window-mean total field energy at this level, printed absolutely). Circulation alone never breaches at any level (at the lossy levels its energy decays by construction). Breach trips by arm:

| Grid | Map | Width | E_1 | Fresh breach trips | Scrambled breach trips | Alone breach trips | Fresh E ratio @ trip 10 |
|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 1.087 | 4–10 | 4–10 | none | 10.44 |
| 200 | aperiodic | 80 | 3.926 | 3–10 | 4–10 | none | 8.39 |
| 200 | periodic | 40 | 2.288 | 3–10 | 4–10 | none | 10.95 |
| 200 | periodic | 80 | 3.001 | 3–10 | 4–10 | none | 14.46 |
| 300 | aperiodic | 40 | 0.981 | 4–10 | 5–10 | none | 17.08 |
| 300 | aperiodic | 80 | 3.470 | 3–10 | 5–10 | none | 11.35 |
| 300 | periodic | 40 | 2.111 | 4–10 | 4–10 | none | 12.69 |
| 300 | periodic | 80 | 2.771 | 3–10 | 4–10 | none | 13.91 |

### Persistence check — trips 3–10 (per-trip scoring)

**Result: every-trip refocusing FAILS in all of the configurations at this level** (0/8 configurations sustain all eight trips). Per-trip scoring (Rec = recovery vs this level's trip 1, must be ≥ 0.25; Mar = margin vs scrambled, must be ≥ 2×; E = fresh window-mean energy / E_1, ceiling 2.0):

**Grid 200, aperiodic, width 40** — 1/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0047 | 0.0003 | 0.316 ✓ | 14.81 ✓ | 1.90 | ✓ | PASS |
| 4 | 0.0008 | 0.0004 | 0.054 ✗ | 2.23 ✓ | 3.84 | ✗ | FAIL |
| 5 | 0.0004 | 0.0001 | 0.024 ✗ | 2.78 ✓ | 5.25 | ✗ | FAIL |
| 6 | 0.0003 | 0.0001 | 0.020 ✗ | 3.21 ✓ | 7.16 | ✗ | FAIL |
| 7 | 0.0002 | 0.0001 | 0.014 ✗ | 2.86 ✓ | 8.20 | ✗ | FAIL |
| 8 | 0.0002 | 0.0001 | 0.016 ✗ | 3.58 ✓ | 8.86 | ✗ | FAIL |
| 9 | 0.0002 | 0.0001 | 0.016 ✗ | 4.59 ✓ | 10.55 | ✗ | FAIL |
| 10 | 0.0002 | 0.0000 | 0.011 ✗ | 3.84 ✓ | 10.44 | ✗ | FAIL |

**Grid 200, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0055 | 0.0010 | 0.052 ✗ | 5.50 ✓ | 2.41 | ✗ | FAIL |
| 4 | 0.0028 | 0.0011 | 0.026 ✗ | 2.47 ✓ | 3.66 | ✗ | FAIL |
| 5 | 0.0024 | 0.0009 | 0.022 ✗ | 2.60 ✓ | 5.60 | ✗ | FAIL |
| 6 | 0.0018 | 0.0009 | 0.017 ✗ | 1.90 ✗ | 6.72 | ✗ | FAIL |
| 7 | 0.0017 | 0.0007 | 0.016 ✗ | 2.37 ✓ | 7.43 | ✗ | FAIL |
| 8 | 0.0014 | 0.0007 | 0.013 ✗ | 1.92 ✗ | 7.81 | ✗ | FAIL |
| 9 | 0.0022 | 0.0006 | 0.021 ✗ | 3.87 ✓ | 8.17 | ✗ | FAIL |
| 10 | 0.0016 | 0.0006 | 0.015 ✗ | 2.63 ✓ | 8.39 | ✗ | FAIL |

**Grid 200, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0022 | 0.0009 | 0.041 ✗ | 2.49 ✓ | 2.13 | ✗ | FAIL |
| 4 | 0.0010 | 0.0007 | 0.018 ✗ | 1.46 ✗ | 5.43 | ✗ | FAIL |
| 5 | 0.0009 | 0.0008 | 0.016 ✗ | 1.05 ✗ | 8.37 | ✗ | FAIL |
| 6 | 0.0009 | 0.0009 | 0.016 ✗ | 1.02 ✗ | 8.80 | ✗ | FAIL |
| 7 | 0.0014 | 0.0009 | 0.025 ✗ | 1.50 ✗ | 9.93 | ✗ | FAIL |
| 8 | 0.0014 | 0.0007 | 0.026 ✗ | 1.94 ✗ | 9.98 | ✗ | FAIL |
| 9 | 0.0015 | 0.0007 | 0.028 ✗ | 2.19 ✓ | 11.13 | ✗ | FAIL |
| 10 | 0.0012 | 0.0011 | 0.022 ✗ | 1.05 ✗ | 10.95 | ✗ | FAIL |

**Grid 200, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0032 | 0.0007 | 0.042 ✗ | 4.80 ✓ | 2.37 | ✗ | FAIL |
| 4 | 0.0034 | 0.0006 | 0.044 ✗ | 5.71 ✓ | 4.91 | ✗ | FAIL |
| 5 | 0.0009 | 0.0007 | 0.012 ✗ | 1.38 ✗ | 7.84 | ✗ | FAIL |
| 6 | 0.0012 | 0.0007 | 0.015 ✗ | 1.62 ✗ | 8.91 | ✗ | FAIL |
| 7 | 0.0011 | 0.0007 | 0.014 ✗ | 1.69 ✗ | 10.72 | ✗ | FAIL |
| 8 | 0.0011 | 0.0008 | 0.014 ✗ | 1.31 ✗ | 11.95 | ✗ | FAIL |
| 9 | 0.0009 | 0.0006 | 0.011 ✗ | 1.42 ✗ | 13.70 | ✗ | FAIL |
| 10 | 0.0005 | 0.0008 | 0.007 ✗ | 0.72 ✗ | 14.46 | ✗ | FAIL |

**Grid 300, aperiodic, width 40** — 1/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0057 | 0.0002 | 0.423 ✓ | 23.73 ✓ | 1.86 | ✓ | PASS |
| 4 | 0.0026 | 0.0001 | 0.193 ✗ | 18.31 ✓ | 3.16 | ✗ | FAIL |
| 5 | 0.0004 | 0.0001 | 0.033 ✗ | 5.00 ✓ | 6.69 | ✗ | FAIL |
| 6 | 0.0002 | 0.0001 | 0.015 ✗ | 2.48 ✓ | 9.24 | ✗ | FAIL |
| 7 | 0.0002 | 0.0001 | 0.012 ✗ | 2.55 ✓ | 12.50 | ✗ | FAIL |
| 8 | 0.0002 | 0.0001 | 0.015 ✗ | 3.09 ✓ | 14.61 | ✗ | FAIL |
| 9 | 0.0002 | 0.0000 | 0.014 ✗ | 4.36 ✓ | 16.02 | ✗ | FAIL |
| 10 | 0.0001 | 0.0000 | 0.008 ✗ | 3.52 ✓ | 17.08 | ✗ | FAIL |

**Grid 300, aperiodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0106 | 0.0020 | 0.111 ✗ | 5.43 ✓ | 2.05 | ✗ | FAIL |
| 4 | 0.0058 | 0.0010 | 0.061 ✗ | 6.04 ✓ | 3.16 | ✗ | FAIL |
| 5 | 0.0014 | 0.0005 | 0.015 ✗ | 2.93 ✓ | 5.55 | ✗ | FAIL |
| 6 | 0.0023 | 0.0007 | 0.024 ✗ | 3.34 ✓ | 7.53 | ✗ | FAIL |
| 7 | 0.0022 | 0.0006 | 0.023 ✗ | 3.73 ✓ | 9.04 | ✗ | FAIL |
| 8 | 0.0022 | 0.0005 | 0.023 ✗ | 4.55 ✓ | 9.79 | ✗ | FAIL |
| 9 | 0.0026 | 0.0005 | 0.027 ✗ | 4.88 ✓ | 10.89 | ✗ | FAIL |
| 10 | 0.0020 | 0.0005 | 0.020 ✗ | 3.79 ✓ | 11.35 | ✗ | FAIL |

**Grid 300, periodic, width 40** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0056 | 0.0016 | 0.107 ✗ | 3.59 ✓ | 1.97 | ✓ | FAIL |
| 4 | 0.0046 | 0.0005 | 0.089 ✗ | 9.01 ✓ | 3.98 | ✗ | FAIL |
| 5 | 0.0008 | 0.0005 | 0.015 ✗ | 1.67 ✗ | 7.41 | ✗ | FAIL |
| 6 | 0.0014 | 0.0006 | 0.026 ✗ | 2.38 ✓ | 8.89 | ✗ | FAIL |
| 7 | 0.0008 | 0.0007 | 0.015 ✗ | 1.02 ✗ | 10.87 | ✗ | FAIL |
| 8 | 0.0011 | 0.0006 | 0.020 ✗ | 1.83 ✗ | 11.05 | ✗ | FAIL |
| 9 | 0.0008 | 0.0006 | 0.015 ✗ | 1.20 ✗ | 12.66 | ✗ | FAIL |
| 10 | 0.0009 | 0.0008 | 0.017 ✗ | 1.17 ✗ | 12.69 | ✗ | FAIL |

**Grid 300, periodic, width 80** — 0/8 trips pass

| Trip | Fresh | Scram | Rec | Mar | E | Ceiling | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 0.0058 | 0.0021 | 0.081 ✗ | 2.81 ✓ | 2.48 | ✗ | FAIL |
| 4 | 0.0047 | 0.0007 | 0.066 ✗ | 6.60 ✓ | 4.09 | ✗ | FAIL |
| 5 | 0.0010 | 0.0005 | 0.014 ✗ | 2.15 ✓ | 7.20 | ✗ | FAIL |
| 6 | 0.0018 | 0.0006 | 0.026 ✗ | 2.84 ✓ | 9.14 | ✗ | FAIL |
| 7 | 0.0012 | 0.0005 | 0.017 ✗ | 2.24 ✓ | 10.59 | ✗ | FAIL |
| 8 | 0.0014 | 0.0007 | 0.019 ✗ | 1.99 ✗ | 11.76 | ✗ | FAIL |
| 9 | 0.0012 | 0.0007 | 0.017 ✗ | 1.81 ✗ | 12.79 | ✗ | FAIL |
| 10 | 0.0011 | 0.0009 | 0.016 ✗ | 1.25 ✗ | 13.91 | ✗ | FAIL |

### Tables — dwell and field energy per trip

Normalized focal dwell index per trip. F = fresh re-conjugation (budgeted), S = phase-scrambled (budgeted), A = circulation alone. Absolute indices — compare the trip-1 column across levels to see the lossy baselines fall.

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0148 | 0.0542 | 0.0148 | 0.0542 | 0.0148 | 0.0542 |
| 2 | 0.0146 | 0.0410 | 0.0003 | 0.0051 | 0.0001 | 0.0031 |
| 3 | 0.0047 | 0.0022 | 0.0003 | 0.0009 | 0.0001 | 0.0005 |
| 4 | 0.0008 | 0.0010 | 0.0004 | 0.0007 | 0.0000 | 0.0001 |
| 5 | 0.0004 | 0.0009 | 0.0001 | 0.0008 | 0.0000 | 0.0001 |
| 6 | 0.0003 | 0.0009 | 0.0001 | 0.0009 | 0.0000 | 0.0001 |
| 7 | 0.0002 | 0.0014 | 0.0001 | 0.0009 | 0.0000 | 0.0001 |
| 8 | 0.0002 | 0.0014 | 0.0001 | 0.0007 | 0.0000 | 0.0000 |
| 9 | 0.0002 | 0.0015 | 0.0001 | 0.0007 | 0.0000 | 0.0000 |
| 10 | 0.0002 | 0.0012 | 0.0000 | 0.0011 | 0.0000 | 0.0000 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.1070 | 0.0767 | 0.1070 | 0.0767 | 0.1070 | 0.0767 |
| 2 | 0.0850 | 0.0604 | 0.0015 | 0.0037 | 0.0004 | 0.0031 |
| 3 | 0.0055 | 0.0032 | 0.0010 | 0.0007 | 0.0002 | 0.0005 |
| 4 | 0.0028 | 0.0034 | 0.0011 | 0.0006 | 0.0002 | 0.0002 |
| 5 | 0.0024 | 0.0009 | 0.0009 | 0.0007 | 0.0001 | 0.0001 |
| 6 | 0.0018 | 0.0012 | 0.0009 | 0.0007 | 0.0001 | 0.0001 |
| 7 | 0.0017 | 0.0011 | 0.0007 | 0.0007 | 0.0000 | 0.0001 |
| 8 | 0.0014 | 0.0011 | 0.0007 | 0.0008 | 0.0000 | 0.0000 |
| 9 | 0.0022 | 0.0009 | 0.0006 | 0.0006 | 0.0000 | 0.0000 |
| 10 | 0.0016 | 0.0005 | 0.0006 | 0.0008 | 0.0000 | 0.0000 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0135 | 0.0521 | 0.0135 | 0.0521 | 0.0135 | 0.0521 |
| 2 | 0.0152 | 0.0549 | 0.0006 | 0.0015 | 0.0004 | 0.0006 |
| 3 | 0.0057 | 0.0056 | 0.0002 | 0.0016 | 0.0001 | 0.0017 |
| 4 | 0.0026 | 0.0046 | 0.0001 | 0.0005 | 0.0000 | 0.0002 |
| 5 | 0.0004 | 0.0008 | 0.0001 | 0.0005 | 0.0000 | 0.0001 |
| 6 | 0.0002 | 0.0014 | 0.0001 | 0.0006 | 0.0000 | 0.0000 |
| 7 | 0.0002 | 0.0008 | 0.0001 | 0.0007 | 0.0000 | 0.0000 |
| 8 | 0.0002 | 0.0011 | 0.0001 | 0.0006 | 0.0000 | 0.0000 |
| 9 | 0.0002 | 0.0008 | 0.0000 | 0.0006 | 0.0000 | 0.0000 |
| 10 | 0.0001 | 0.0009 | 0.0000 | 0.0008 | 0.0000 | 0.0000 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.0956 | 0.0709 | 0.0956 | 0.0709 | 0.0956 | 0.0709 |
| 2 | 0.0870 | 0.0769 | 0.0009 | 0.0013 | 0.0008 | 0.0007 |
| 3 | 0.0106 | 0.0058 | 0.0020 | 0.0021 | 0.0002 | 0.0018 |
| 4 | 0.0058 | 0.0047 | 0.0010 | 0.0007 | 0.0002 | 0.0002 |
| 5 | 0.0014 | 0.0010 | 0.0005 | 0.0005 | 0.0001 | 0.0001 |
| 6 | 0.0023 | 0.0018 | 0.0007 | 0.0006 | 0.0000 | 0.0000 |
| 7 | 0.0022 | 0.0012 | 0.0006 | 0.0005 | 0.0000 | 0.0000 |
| 8 | 0.0022 | 0.0014 | 0.0005 | 0.0007 | 0.0000 | 0.0000 |
| 9 | 0.0026 | 0.0012 | 0.0005 | 0.0007 | 0.0000 | 0.0000 |
| 10 | 0.0020 | 0.0011 | 0.0005 | 0.0009 | 0.0000 | 0.0000 |

Window-mean total field energy per trip (absolute; the ceiling is 2.0 × the trip-1 value at this level).

**Grid 200, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 1.087 | 2.288 | 1.087 | 2.288 | 1.087 | 2.288 |
| 2 | 1.659 | 3.234 | 0.929 | 2.145 | 0.544 | 1.143 |
| 3 | 2.062 | 4.869 | 1.380 | 2.795 | 0.272 | 0.571 |
| 4 | 4.180 | 12.419 | 3.177 | 6.623 | 0.136 | 0.286 |
| 5 | 5.708 | 19.155 | 3.415 | 8.402 | 0.068 | 0.143 |
| 6 | 7.785 | 20.136 | 3.360 | 9.316 | 0.034 | 0.071 |
| 7 | 8.914 | 22.709 | 3.742 | 10.115 | 0.017 | 0.036 |
| 8 | 9.629 | 22.833 | 3.485 | 10.470 | 0.008 | 0.018 |
| 9 | 11.471 | 25.456 | 3.435 | 10.780 | 0.004 | 0.009 |
| 10 | 11.355 | 25.051 | 3.146 | 10.268 | 0.002 | 0.004 |

**Grid 200, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 3.926 | 3.001 | 3.926 | 3.001 | 3.926 | 3.001 |
| 2 | 5.959 | 4.248 | 3.257 | 2.239 | 1.963 | 1.500 |
| 3 | 9.442 | 7.114 | 4.330 | 3.358 | 0.981 | 0.750 |
| 4 | 14.368 | 14.720 | 8.264 | 7.163 | 0.491 | 0.375 |
| 5 | 21.978 | 23.529 | 10.752 | 9.653 | 0.245 | 0.188 |
| 6 | 26.367 | 26.734 | 11.874 | 10.603 | 0.123 | 0.094 |
| 7 | 29.170 | 32.178 | 13.216 | 11.988 | 0.061 | 0.047 |
| 8 | 30.652 | 35.847 | 12.035 | 11.773 | 0.031 | 0.023 |
| 9 | 32.081 | 41.097 | 12.545 | 12.573 | 0.015 | 0.012 |
| 10 | 32.932 | 43.399 | 12.108 | 11.745 | 0.008 | 0.006 |

**Grid 300, width 40**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 0.981 | 2.111 | 0.981 | 2.111 | 0.981 | 2.111 |
| 2 | 1.620 | 3.262 | 0.688 | 1.690 | 0.491 | 1.056 |
| 3 | 1.825 | 4.160 | 0.649 | 1.919 | 0.245 | 0.528 |
| 4 | 3.101 | 8.403 | 1.824 | 5.024 | 0.123 | 0.264 |
| 5 | 6.561 | 15.640 | 2.646 | 7.327 | 0.061 | 0.132 |
| 6 | 9.067 | 18.760 | 2.826 | 8.184 | 0.031 | 0.066 |
| 7 | 12.267 | 22.941 | 3.348 | 8.926 | 0.015 | 0.033 |
| 8 | 14.339 | 23.337 | 3.310 | 9.301 | 0.008 | 0.016 |
| 9 | 15.719 | 26.722 | 3.452 | 9.977 | 0.004 | 0.008 |
| 10 | 16.760 | 26.787 | 3.909 | 10.525 | 0.002 | 0.004 |

**Grid 300, width 80**

| Trip | F: aper | F: per | S: aper | S: per | A: aper | A: per |
|---|---|---|---|---|---|---|
| 1 | 3.470 | 2.771 | 3.470 | 2.771 | 3.470 | 2.771 |
| 2 | 5.156 | 4.286 | 2.530 | 2.173 | 1.735 | 1.386 |
| 3 | 7.098 | 6.868 | 2.571 | 2.407 | 0.867 | 0.693 |
| 4 | 10.975 | 11.333 | 5.321 | 5.906 | 0.434 | 0.346 |
| 5 | 19.267 | 19.956 | 9.127 | 9.381 | 0.217 | 0.173 |
| 6 | 26.138 | 25.316 | 9.775 | 10.948 | 0.108 | 0.087 |
| 7 | 31.363 | 29.350 | 10.915 | 11.130 | 0.054 | 0.043 |
| 8 | 33.969 | 32.575 | 10.907 | 11.905 | 0.027 | 0.022 |
| 9 | 37.780 | 35.436 | 11.126 | 12.930 | 0.014 | 0.011 |
| 10 | 39.374 | 38.554 | 11.066 | 13.128 | 0.007 | 0.005 |

### Net energy differences (arm − circulation alone)

Reported as **net energy differences** (Linear's language): window-mean total energy of the arm minus that of circulation alone in the same configuration at this level. These are not independent measurements of source work. Net difference at the trip-2 window / at the trip-10 window:

| Grid | Map | Width | Fresh @2 | Fresh @10 | Scram @2 | Scram @10 |
|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | +1.1 | +11.4 | +0.4 | +3.1 |
| 200 | aperiodic | 80 | +4.0 | +32.9 | +1.3 | +12.1 |
| 200 | periodic | 40 | +2.1 | +25.0 | +1.0 | +10.3 |
| 200 | periodic | 80 | +2.7 | +43.4 | +0.7 | +11.7 |
| 300 | aperiodic | 40 | +1.1 | +16.8 | +0.2 | +3.9 |
| 300 | aperiodic | 80 | +3.4 | +39.4 | +0.8 | +11.1 |
| 300 | periodic | 40 | +2.2 | +26.8 | +0.6 | +10.5 |
| 300 | periodic | 80 | +2.9 | +38.5 | +0.8 | +13.1 |

## Honest conclusion — Run 13

- **The leaky rig is what it was calibrated to be.** The
  analytic γ landed every retention target in a single
  evaluation at both grids, and check V8 confirms the
  transfer: the circulation-alone arm's measured
  per-circuit retention matches its level's target within
  ±0.0005 in all 32 (level, configuration) pairs. Whatever
  follows is a result about loss at 0.90 / 0.70 / 0.50
  retention per circuit, measured — not about an
  approximate damping knob.
- **The trip-2 endpoint passes at every loss level, 32 of
  32.** One fresh phase conjugation at the trip-1 boundary
  restores the focal dwell at trip 2 under uniform loss
  exactly as it did without loss: recoveries 0.66–1.19 at
  level 1.00, 0.67–1.18 at 0.90, 0.71–1.15 at 0.70,
  0.76–1.12 at 0.50, margins 3.7×–97×, the scrambled
  control at background everywhere. By Linear's naming
  rule this is **active refocusing**, now shown on the
  leaky rig as well. The absolute trip-1 baselines fall
  with loss, as they must — grid 200, aperiodic, width 80:
  0.1684 → 0.1569 → 0.1329 → 0.1070 across the four
  levels; grid 300, aperiodic, width 40: 0.0192 → 0.0182
  → 0.0160 → 0.0135 — and the recoveries above are scored
  against those weaker baselines; the absolute tables are
  printed beside every ratio so the reader can judge both.
- **Bounded trip-2 passes in 30 of 32 (level,
  configuration) cases.** The only two failures are the
  same configuration that excepted Run 12 — grid 300,
  aperiodic, width 40 — at level 1.00 (trip-2 energy ratio
  2.13, the Run 12 exception reproduced) and at level
  0.90 (2.04). At levels 0.70 (1.84) and 0.50 (1.65) that
  configuration passes bounded trip-2 as well, and every
  other configuration passes it at every level. **Loss
  improved bounded trip-2 headroom across the tested
  levels** (Linear's wording, Dec 6); it does not buy
  persistence.
- **Bounded persistence fails at every loss level, in
  every configuration — sustained active refocusing is
  NOT shown.** The loss does real work: it delays the
  fresh arm's first ceiling breach (at retention 0.50 the
  three width-40 configurations grid 200 aperiodic,
  grid 300 aperiodic and grid 300 periodic stay within
  the ceiling through trip 3, and trip 3 passes **in
  full** — dwell thresholds and ceiling together — in
  grid 200 aperiodic width 40 and grid 300 aperiodic
  width 40, the only two fully passing trips anywhere in
  the lossy levels) and it cuts the accumulation by
  roughly an order of magnitude (fresh trip-10 energy
  ratios ×25–×46 at level 1.00 fall to ×8–×17 at
  retention 0.50; trip-10 net energy differences fall
  from +65…+268 to +11…+43). But the ceiling still breaks
  everywhere: the fresh arm breaches at every trip 3–10
  at levels 1.00–0.70, and at retention 0.50 it breaches
  from trip 4 onward in the three width-40 configurations
  above and from trip 3 onward in the other five, with
  trip-10 ratios still at ×8–×17 and in most
  configurations still rising at trip 10. The scrambled
  arm breaches too, at every level (trip-10 ratios
  ×2.9–×13.3): even incoherent re-driving at the same
  fixed budget out-adds these loss levels. Circulation
  alone never breaches — it also never refocuses.
  (Interpretation, labelled as such: a fixed *drive*
  budget does not fix the *energy* a replay adds — the
  budgeted waveform is read from the field it then adds
  to, and the measured net additions stay positive and
  large at every level, while the loss removes only a
  fixed fraction per circuit; at the four tested levels
  the addition wins above the 2× line within a few trips.
  The measurement itself is the tables above.)
- **The claim the scores support, stated exactly: active
  refocusing at trip 2 under a fixed drive budget, on the
  toroidal rig with uniform loss calibrated to
  per-circuit retentions of 0.90, 0.70 and 0.50 as on the
  lossless rig; bounded trip-2 in 30 of 32 (level,
  configuration) cases; sustained, bounded, every-trip
  refocusing is not shown at any tested loss level.**
  Uniform loss, at these levels, delays and restrains the
  accumulation Run 12 found; it does not balance it. In
  Linear's measured form (Dec 6): **under fixed-budget
  replay, field energy exceeded the ceiling at every
  tested retention level** — which leaves open whether a
  higher-energy equilibrium exists, or a feedback budget
  can sustain focus below the ceiling.
- Nothing here touches Runs 1–9 (single-pass rig, standing
  as measured), Run 10's result for circulation alone
  (re-verified at level 1.00 here, V3), Run 11's trip-2
  result, or Run 12's verdict on the lossless rig
  (reproduced at level 1.00 here, V7 — including its one
  bounded-trip-2 exception, which recurs at level 0.90).
  Run 13 adds: the trip-2 active refocusing is robust to
  uniform loss, and bounded persistence on the toroidal
  rig fails by its energy ceiling with loss as without —
  more slowly, and closer at the narrow widths, but at
  every level tested.

## Caveats

- 2D scalar (TMz) simulation, small grids (200/300),
  single configuration family: primary case only, right
  strip, centre source, one drive. No generality beyond
  the tested family is claimed.
- The loss is a **uniform per-step scaling of all three
  field arrays** — a bulk damping with no frequency
  dependence and no spatial structure, applied to the
  drive, the recording and the circulating field alike.
  It is a rig condition, not a model of any physical
  absorber. A loss mechanism that acted differently on
  the drive and on the field, or only at the strip, is a
  different test and was not run.
- The four retention levels are coarse and stop at 0.50.
  Stronger loss would bound the energy sooner or later —
  and would also decay the trip-1 focus itself (the
  absolute trip-1 indices already fall by roughly
  30–45% between levels 1.00 and 0.50). No level below
  0.50 was pre-committed or run, and no equilibrium claim
  is made either way: the run shows the ceiling breaking
  within ten trips at the tested levels, not that it must
  break at every conceivable loss.
- Trip-1 values use identical drive and per-map
  normalization **within each level**; they are **not**
  matched-inward-energy ratios and are not comparable to
  the Runs 4–8 headline numbers. Cross-level recovery
  comparisons must be read with the falling absolute
  baselines (printed in the tables).
- The budget fraction is 1.0 — the full (lossy) trip-1
  drive, re-applied at every boundary. A smaller
  pre-committed fraction combined with loss is a
  different, untested combination; nothing here measures
  how the results move with the fraction.
- The ceiling is on window-mean total field energy at the
  pre-committed trip windows; between windows the field
  energy oscillates (the staggered scheme's energy
  measure swings within a trip, as noted in Run 10). The
  ceiling verdicts use the pre-committed window-mean
  measure only.
- The capture window holds the direct-arrival segment
  (D = T − 2τ + 1 steps centred on the expected direct
  strip crossing), as in Runs 11–12. Later multipath
  arrivals fall outside it. The persistence results are
  results about *this* window, timing, budget and loss
  rule, not about every possible re-conjugation schedule.
- The scrambled control randomizes each channel's
  temporal phases independently, so it destroys
  inter-channel phase relations as well as temporal ones;
  it is a control for "the same drive budget without the
  phase relationships," not for any narrower notion of
  scrambling.
- Below-floor flags (a trip below 1% of its level's
  trip-1 index): 182 arm-trips, almost all in the
  decaying arms at the lossy levels (circulation alone
  136, scrambled 44, fresh 2) — the expected signature of
  a rig whose unforced field decays by design.
- The zero-capture rule never triggered (0 skips in 576
  replays); it is verified as implemented (V6 counts it)
  but not exercised by this run's fields.
- **This run is not the off-centreline symmetry-break
  candidate from the Run 9 brief.** That test remains
  unrun.

Total compute time: 295.2 s (single execution; V1–V8 all
passed on it, level 1.00 reproduces Runs 10 and 12, and
the calibration check V8 passes at every configuration,
so no re-execution was needed).

---

## Linear review — received and applied (Dec 6, 2026)

Linear accepted Run 13 as scored (bounded trip-2 30 of 32
across levels; sustained persistence 0 of 32; the two
isolated trip-3 passes at retention 0.50 carry exactly that
weight — reportable, not persistence). His two phrase
narrowings are applied above. His Run 14 choice:
**field-feedback budgeting** over heavier loss — retention
held at 0.50, one pre-committed controller fed by each arm's
own pre-replay field energy, tapering the drive budget to
zero at a guard below the 2.0× ceiling; full spec in
`linear-review-run13-2026-12-06.md`. Status unchanged:
executed, NOT pushed, NOT published.
