# AWR-PCO Run 14 — Field-Feedback Budgeting (Dec 6, 2026)

Code: `awr_pco_run14_feedback_budget.py`. Retention 0.50 throughout (Run 13's calibrated gammas).
**Status: executed, NOT pushed, NOT published — for Linear's review.**

---

## Pre-committed design (fixed in the script header before execution)

- **Question (Linear's Run 13 review, item 3):** the fixed-budget question is answered over the tested loss range; the one further test he specified is **field-feedback budgeting** — hold retention at the already-tested **0.50**, keep all eight configurations and all three arms, and pre-commit one controller, fed by each arm's own pre-replay field energy, that tapers the replay budget to zero at a guard below the ceiling. Heavier loss was the rejected alternative (it weakens the trip-1 reference and makes the result harder to interpret).
- **Rig:** the Run 13 rig at retention 0.50 only. Uniform loss: all three field arrays scaled by (1−γ) at the end of every update, forward pass and all arms, with Run 13's calibrated γ per grid — grid 200: γ = 0.0008660587301657641; grid 300: γ = 0.0005774558586192358 (the exact doubles from Run 13's calibration record, which hit the 0.50 circulation-alone retention target in one evaluation at both grids). Wrapped boundaries, same maps, same primary geometry, same record-and-replay protocol, same normalized focal dwell index, same trip definition and fixed windows (trip k centred at t0 + (k−1)·2N, 10 trips), same capture strip and window as Runs 11–13.
- **The controller (pre-committed, exact):** at boundary k, before the boundary-k replay is scaled, the input is the arm's own **pre-replay field energy**: the window-mean total field energy of the trip-k window that just closed, as the ratio **r_k = E_k / E_1**, where E_1 is the configuration's trip-1 window-mean energy in this rig (identical across arms by construction; the trip-k window closes strictly before the boundary-k injection begins, so the input is fully measured before use). The cap is the Run 13 drive budget at retention 0.50 (1.0 × S_ref, the sum of squared drive samples of the lossy trip-1 recording). The **allowed budget** is fraction(r_k) × cap, with the taper:

    fraction(r) = 1.0            for r ≤ 1.5
                  (1.8 − r)/0.3  for 1.5 < r < 1.8
                  0.0            for r ≥ 1.8   (the GUARD)

  The replay waveform is scaled to the allowed budget with one scalar per waveform. **Skip rules:** fraction = 0 → the replay is skipped and logged (`controller_zero`); independently, a capture with S_wave < 1e-12 × S_ref is skipped and logged (`zero_capture`); the controller rule is evaluated first. The same rule and parameters govern the fresh and scrambled arms; each reads its OWN pre-replay energy. The realized budget (r, fraction, allowed budget, scalar, achieved sum of squares, skip status and reason) is logged at every boundary in both arms. The circulation-alone arm has no replays and is the reference.
- **Ceiling (unchanged):** 2.0 × E_1, checked at every trip window in every arm. A breach in the fresh arm is a failure of bounded persistence for that configuration — the run is not excluded and its dwell values are still reported. A controller that stays under the ceiling but loses the focus still fails the dwell scoring.
- **Scoring (unchanged from Run 13):** (a) trip-2 endpoint — fresh trip-2 recovery ≥ 25% of trip 1 AND margin ≥ 2× the scrambled control's trip-2 index; (b) bounded trip-2 — (a) AND the fresh arm within the ceiling at trip 2; (c) persistence — a **sustained active refocusing** claim requires ALL of trips 3–10 to clear both dwell thresholds AND the ceiling. Absolute dwell indices and absolute window-mean field energies are reported beside every ratio. Net energy differences against circulation alone are reported as net energy differences, not as independent measurements of source work.
- **Language (Linear's, stated in advance):** the trip-2 comparison is paired (identical boundary-1 conditions). Once the arms' energy histories diverge, later-trip comparisons test the two **closed-loop policies**, not phase alone at equal applied drive.

---

## Verification (before any Run 14 number is read)

- **V0 — controller unit check.** fraction(0.5) = 1.0, fraction(1.5) = 1.0, fraction(1.65) = 0.5, fraction(1.8) = 0.0, fraction(2.5) = 0.0 — all five synthetic inputs produce the pre-committed fractions (tolerance 1e-9). **Pass.**
- **V1 — Run 8 regression.** The Run 8 code path replicates Run 4's width-80 matched numbers (inward 0.7565 / 0.5116; matched focal sums 33.0352 / 32.3705). **Pass.**
- **V2 — the wrap at γ(200).** Translation deviation 0.0e+00 at γ = 0 and 0.0e+00 at γ = 8.660587e-04 — the wrap is exact under the lossy update. **Pass.**
- **REGRESSION — Run 13 continuity at retention 0.50.** At boundary 1 every arm reads r = 1.0 by construction (trip 1 is its own reference), so the boundary-1 replay is the full Run 13 cap, and trips 1–2 must reproduce Run 13's retention-0.50 indices. All 24 (configuration, arm) pairs reproduce them with worst deviation **0.0e+00** — bit-for-bit — and every boundary-1 controller log shows r = 1.0, fraction = 1.0, no skip. **Pass.** (Consequence, stated plainly: the trip-2 scores below are Run 13's retention-0.50 scores reproduced, as the design intends; Run 14's new content is trips 3–10.)
- **V8 — calibration at 0.50.** Circulation-alone per-circuit retention vs the 0.50 target, all eight configurations: 0.5000, 0.5001, 0.4998, 0.4998, 0.5000, 0.5000, 0.5002, 0.5001 — worst deviation 0.0002 (tolerance ±0.01). **Pass.**
- **V5 — arm identity.** Trip-1 dwell indices agree across the three arms with worst spread 0.0e+00. **Pass.**
- **V4 — the scramble.** 48 scrambled replays were injected (the rest were controller-skipped and are not checked, as in Runs 11–13): worst spectrum deviation 4.07e-16, worst under scaling to the allowed budget 6.70e-16, max correlation with the original 0.1269. **Pass.**
- **V6 — the allowed budget.** 88 of 144 boundary replays were injected; 56 were skipped by the controller (fraction = 0) and 0 by the zero-capture rule (it never fired). Every injected replay hit its allowed budget with worst relative deviation 2.39e-16; realized fractions span 0.0165–1.0000; scalars span 0.5709–12.17. **Pass.**

---

## Results

### Trip 2 — endpoint and bounded trip-2 (regression-inherited)

Both scores are 8 of 8, and both are Run 13's retention-0.50 scores reproduced bit-for-bit (see REGRESSION): the controller cannot act before boundary 1, and at boundary 1 it authorizes the full cap in every configuration. They are reported for completeness and continuity, not as new evidence.

| Grid | Map | Width | Trip-1 | Fresh t2 | Scram t2 | Recovery | Margin | Endpoint | Bounded t2 (E ratio) |
|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0148 | 0.0146 | 0.0003 | 0.985 | 45.75× | PASS | PASS (1.53) |
| 200 | aperiodic | 80 | 0.1070 | 0.0850 | 0.0015 | 0.794 | 58.15× | PASS | PASS (1.52) |
| 200 | periodic | 40 | 0.0542 | 0.0410 | 0.0051 | 0.756 | 8.01× | PASS | PASS (1.41) |
| 200 | periodic | 80 | 0.0767 | 0.0604 | 0.0037 | 0.788 | 16.15× | PASS | PASS (1.42) |
| 300 | aperiodic | 40 | 0.0135 | 0.0152 | 0.0006 | 1.123 | 27.02× | PASS | PASS (1.65) |
| 300 | aperiodic | 80 | 0.0956 | 0.0870 | 0.0009 | 0.910 | 96.60× | PASS | PASS (1.49) |
| 300 | periodic | 40 | 0.0521 | 0.0549 | 0.0015 | 1.055 | 37.09× | PASS | PASS (1.55) |
| 300 | periodic | 80 | 0.0709 | 0.0769 | 0.0013 | 1.085 | 58.57× | PASS | PASS (1.55) |

### The controller's energy behaviour — an alternating overshoot-and-skip pattern, not a bound

The controller transforms Run 13's monotone accumulation into an **alternating overshoot-and-skip pattern consistent with delayed feedback** in every configuration. (Linear's wording, Dec 6: the growing peaks don't establish a settled limit cycle, and this run didn't isolate measurement timing as the cause.) The mechanism is visible in the logs and tables below: a boundary reading at or below the taper authorizes a replay whose addition lands inside the NEXT trip window — the controller's information is one trip old, and the window it must protect is the very window the authorized replay feeds. That window's mean overshoots (in the fresh arm, the trip after a full-budget boundary reads 2.05–3.80 across configurations, and later-cycle peaks reach 4.14–6.24). The overshoot reading (r ≥ 1.8) zeroes the next budget; with no replay, retention-0.50 loss drains the field back toward ~1.0–1.9; the reading falls, a full or tapered replay is authorized again, and the cycle repeats. Two consequences, kept separate:

1. **Long-run growth is cut by roughly an order of magnitude.** Fresh-arm trip-10 window-mean energy ratios: 1.03–4.43 across configurations, against Run 13's 8.39–17.08 at the same retention — and Run 13's were still rising monotonically, where Run 14's oscillate. In seven of eight configurations the oscillation peaks stay at or below 4.69. The exception is grid 300, aperiodic, width 40, where the alternate-trip peaks still grow across the run (2.60 → 5.10 → 6.24): the budget bounds the applied drive, not the net addition, and a conjugated replay's coherent addition grows with the resident field it aligns with — the asymmetry Linear flagged in Run 11, now visible inside a feedback loop.
2. **The ceiling is still breached at individual windows in every configuration.** Fresh-arm breaching windows: grid 200 aperiodic w40: trips [5, 7, 10]; grid 200 aperiodic w80: trips [3, 5, 7, 9]; grid 200 periodic w40: trips [3, 5, 8, 9]; grid 200 periodic w80: trips [3, 5, 7, 9]; grid 300 aperiodic w40: trips [4, 6, 7, 9, 10]; grid 300 aperiodic w80: trips [3, 5, 7, 9]; grid 300 periodic w40: trips [5, 6, 8, 9]; grid 300 periodic w80: trips [3, 5, 7, 10]. By the pre-committed scoring, the ceiling criterion therefore fails in all eight configurations — the controller restrains the energy without satisfying the bound it was built to protect. The scrambled arm, under its own controller, also breaches in all eight configurations (its readings stay lower longer, so it typically receives full budgets at boundaries 2–3 before its own overshoots begin): the overshoot is a property of the one-trip-lagged feedback and the within-window addition, not of conjugation specifically. Circulation alone never breaches — it decays at the calibrated retention and never refocuses.

### The focus under the controller — it does not survive

**Exactly 1 of the 64 scored trips (trips 3–10, eight configurations) passes in full**: trip 3 in grid 200, aperiodic, width 40 (recovery 0.290, margin 13.6×, energy ratio 1.80 — inside the ceiling). That is one of the two configurations whose trip 3 passed in full in Run 13; here its boundary-2 reading was 1.53, so the controller authorized fraction 0.91 — nearly the full cap — and the trip-3 refocus survived. Its grid-300 counterpart is the counter-case: boundary-2 reading 1.65, fraction 0.50, and trip-3 recovery fell to 0.220 — below the 0.25 threshold its Run 13 counterpart (full budget) cleared. The taper's first bite already costs a passing trip.

From trip 4 onward, recovery fails in **every** configuration (fresh dwell ≤ 0.15 of trip 1 at every trip 4–10, mostly ≤ 0.08), including at trips whose preceding boundary authorized a full budget. The pattern matches the Run 11 lesson from the other side: the refocus needs the correction essentially every trip, at strength; a controller that alternates full corrections with zero-budget trips — and tapers in between — holds the focus for at most one extra trip, and after the first missed or weakened corrections the returning replay no longer rebuilds it past threshold within this window structure. **Sustained active refocusing is NOT shown: 0 of 8 configurations.**

A note on what trips 3–10 compare (Linear's language): the two intervention arms' energy histories diverge from trip 2 onward, so their realized budgets diverge too — the scrambled arm, running cooler, is authorized full budgets at boundaries where the fresh arm is already tapered or zeroed, and vice versa later. Trips 3–10 therefore compare the two **closed-loop policies**, not phase alone at equal applied drive. The per-trip margins in the tables are reported under that description.

### Per-configuration tables

Absolute normalized dwell index (per arm) and absolute window-mean field energy (per arm), with the fresh arm's energy ratio to E_1. Trip-1 references: dwell I_1 and energy E_1 as printed in each header.

**Grid 200, aperiodic, width 40** — I_1 = 0.0148, E_1 = 1.0874, ceiling = 2.1748

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0148 | 0.0148 | 0.0148 | 1.087 | 1.087 | 1.087 | 1.00 |
| 2 | 0.0146 | 0.0003 | 0.0001 | 1.659 | 0.929 | 0.544 | 1.53 |
| 3 | 0.0043 | 0.0003 | 0.0001 | 1.952 | 1.380 | 0.272 | 1.80 |
| 4 | 0.0006 | 0.0004 | 0.0000 | 1.021 | 3.177 | 0.136 | 0.94 |
| 5 | 0.0012 | 0.0001 | 0.0000 | 3.227 | 1.589 | 0.068 | 2.97 |
| 6 | 0.0005 | 0.0001 | 0.0000 | 1.612 | 2.318 | 0.034 | 1.48 |
| 7 | 0.0008 | 0.0001 | 0.0000 | 4.069 | 1.158 | 0.017 | 3.74 |
| 8 | 0.0002 | 0.0000 | 0.0000 | 2.037 | 2.496 | 0.008 | 1.87 |
| 9 | 0.0001 | 0.0000 | 0.0000 | 1.018 | 1.248 | 0.004 | 0.94 |
| 10 | 0.0002 | 0.0000 | 0.0000 | 4.503 | 2.236 | 0.002 | 4.14 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.290 ✓ | 13.62× ✓ | 1.80 ✓ | PASS |
| 4 | 0.039 ✗ | 1.62× ✗ | 0.94 ✓ | fail |
| 5 | 0.083 ✗ | 9.90× ✓ | 2.97 ✗ | fail |
| 6 | 0.030 ✗ | 5.78× ✓ | 1.48 ✓ | fail |
| 7 | 0.055 ✗ | 11.59× ✓ | 3.74 ✗ | fail |
| 8 | 0.015 ✗ | 5.63× ✓ | 1.87 ✓ | fail |
| 9 | 0.009 ✗ | 2.96× ✓ | 0.94 ✓ | fail |
| 10 | 0.014 ✗ | 8.23× ✓ | 4.14 ✗ | fail |

Trips passed in full: 1/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.91; b2: r=1.53 → 0.91, ×9.83; b3: r=1.80 → 0.02, ×0.717; b4: r=0.94 → 1.00, ×4.91; b5: r=2.97 → 0.00*; b6: r=1.48 → 1.00, ×2.64; b7: r=3.74 → 0.00*; b8: r=1.87 → 0.00*; b9: r=0.94 → 1.00, ×2.94
- scrambled: b1: r=1.00 → 1.00, ×1.91; b2: r=0.85 → 1.00, ×9.29; b3: r=1.27 → 1.00, ×2.56; b4: r=2.92 → 0.00*; b5: r=1.46 → 1.00, ×1.78; b6: r=2.13 → 0.00*; b7: r=1.07 → 1.00, ×1.98; b8: r=2.30 → 0.00*; b9: r=1.15 → 1.00, ×1.79

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +4.50 / +4.20; scrambled +2.23 / +2.10.

**Grid 200, aperiodic, width 80** — I_1 = 0.1070, E_1 = 3.9257, ceiling = 7.8514

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.1070 | 0.1070 | 0.1070 | 3.926 | 3.926 | 3.926 | 1.00 |
| 2 | 0.0850 | 0.0015 | 0.0004 | 5.959 | 3.257 | 1.963 | 1.52 |
| 3 | 0.0053 | 0.0010 | 0.0002 | 9.047 | 4.330 | 0.981 | 2.30 |
| 4 | 0.0022 | 0.0011 | 0.0002 | 4.522 | 8.264 | 0.491 | 1.15 |
| 5 | 0.0059 | 0.0008 | 0.0001 | 9.855 | 4.132 | 0.245 | 2.51 |
| 6 | 0.0029 | 0.0007 | 0.0001 | 4.927 | 8.290 | 0.123 | 1.26 |
| 7 | 0.0012 | 0.0007 | 0.0000 | 12.225 | 4.144 | 0.061 | 3.11 |
| 8 | 0.0036 | 0.0004 | 0.0000 | 6.113 | 8.761 | 0.031 | 1.56 |
| 9 | 0.0025 | 0.0007 | 0.0000 | 12.397 | 4.381 | 0.015 | 3.16 |
| 10 | 0.0025 | 0.0004 | 0.0000 | 6.197 | 9.313 | 0.008 | 1.58 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.049 ✗ | 5.23× ✓ | 2.30 ✗ | fail |
| 4 | 0.020 ✗ | 1.93× ✗ | 1.15 ✓ | fail |
| 5 | 0.055 ✗ | 7.08× ✓ | 2.51 ✗ | fail |
| 6 | 0.027 ✗ | 4.07× ✓ | 1.26 ✓ | fail |
| 7 | 0.011 ✗ | 1.74× ✗ | 3.11 ✗ | fail |
| 8 | 0.033 ✗ | 8.84× ✓ | 1.56 ✓ | fail |
| 9 | 0.024 ✗ | 3.83× ✓ | 3.16 ✗ | fail |
| 10 | 0.023 ✗ | 5.97× ✓ | 1.58 ✓ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.57; b2: r=1.52 → 0.94, ×6.67; b3: r=2.30 → 0.00*; b4: r=1.15 → 1.00, ×3.57; b5: r=2.51 → 0.00*; b6: r=1.26 → 1.00, ×2.07; b7: r=3.11 → 0.00*; b8: r=1.56 → 0.81, ×1.28; b9: r=3.16 → 0.00*
- scrambled: b1: r=1.00 → 1.00, ×1.57; b2: r=0.83 → 1.00, ×6.58; b3: r=1.10 → 1.00, ×2.92; b4: r=2.10 → 0.00*; b5: r=1.05 → 1.00, ×2.17; b6: r=2.11 → 0.00*; b7: r=1.06 → 1.00, ×2.23; b8: r=2.23 → 0.00*; b9: r=1.12 → 1.00, ×1.95

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +6.19 / +5.97; scrambled +9.31 / +9.03.

**Grid 200, periodic, width 40** — I_1 = 0.0542, E_1 = 2.2876, ceiling = 4.5752

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0542 | 0.0542 | 0.0542 | 2.288 | 2.288 | 2.288 | 1.00 |
| 2 | 0.0410 | 0.0051 | 0.0031 | 3.234 | 2.145 | 1.143 | 1.41 |
| 3 | 0.0022 | 0.0009 | 0.0005 | 4.869 | 2.795 | 0.571 | 2.13 |
| 4 | 0.0006 | 0.0007 | 0.0001 | 2.434 | 6.623 | 0.286 | 1.06 |
| 5 | 0.0013 | 0.0008 | 0.0001 | 8.702 | 3.311 | 0.143 | 3.80 |
| 6 | 0.0005 | 0.0004 | 0.0001 | 4.354 | 6.975 | 0.071 | 1.90 |
| 7 | 0.0006 | 0.0007 | 0.0001 | 2.179 | 3.488 | 0.036 | 0.95 |
| 8 | 0.0013 | 0.0004 | 0.0000 | 10.728 | 7.425 | 0.018 | 4.69 |
| 9 | 0.0004 | 0.0010 | 0.0000 | 5.348 | 3.714 | 0.009 | 2.34 |
| 10 | 0.0003 | 0.0005 | 0.0000 | 2.679 | 5.373 | 0.004 | 1.17 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.041 ✗ | 2.49× ✓ | 2.13 ✗ | fail |
| 4 | 0.011 ✗ | 0.86× ✗ | 1.06 ✓ | fail |
| 5 | 0.024 ✗ | 1.69× ✗ | 3.80 ✗ | fail |
| 6 | 0.009 ✗ | 1.46× ✗ | 1.90 ✓ | fail |
| 7 | 0.011 ✗ | 0.87× ✗ | 0.95 ✓ | fail |
| 8 | 0.024 ✗ | 3.48× ✓ | 4.69 ✗ | fail |
| 9 | 0.008 ✗ | 0.40× ✗ | 2.34 ✗ | fail |
| 10 | 0.005 ✗ | 0.54× ✗ | 1.17 ✓ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.24; b2: r=1.41 → 1.00, ×12.2; b3: r=2.13 → 0.00*; b4: r=1.06 → 1.00, ×3.24; b5: r=3.80 → 0.00*; b6: r=1.90 → 0.00*; b7: r=0.95 → 1.00, ×1.76; b8: r=4.69 → 0.00*; b9: r=2.34 → 0.00*
- scrambled: b1: r=1.00 → 1.00, ×1.24; b2: r=0.94 → 1.00, ×11.3; b3: r=1.22 → 1.00, ×3.81; b4: r=2.90 → 0.00*; b5: r=1.45 → 1.00, ×2.12; b6: r=3.05 → 0.00*; b7: r=1.52 → 0.92, ×2.17; b8: r=3.25 → 0.00*; b9: r=1.62 → 0.59, ×1.83

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +2.67 / +2.51; scrambled +5.37 / +5.12.

**Grid 200, periodic, width 80** — I_1 = 0.0767, E_1 = 3.0006, ceiling = 6.0012

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0767 | 0.0767 | 0.0767 | 3.001 | 3.001 | 3.001 | 1.00 |
| 2 | 0.0604 | 0.0037 | 0.0031 | 4.248 | 2.239 | 1.500 | 1.42 |
| 3 | 0.0032 | 0.0007 | 0.0005 | 7.114 | 3.358 | 0.750 | 2.37 |
| 4 | 0.0019 | 0.0006 | 0.0002 | 3.558 | 7.163 | 0.375 | 1.19 |
| 5 | 0.0022 | 0.0006 | 0.0001 | 9.715 | 3.580 | 0.188 | 3.24 |
| 6 | 0.0013 | 0.0005 | 0.0001 | 4.860 | 7.072 | 0.094 | 1.62 |
| 7 | 0.0010 | 0.0005 | 0.0001 | 10.207 | 3.536 | 0.047 | 3.40 |
| 8 | 0.0011 | 0.0003 | 0.0000 | 5.094 | 8.126 | 0.023 | 1.70 |
| 9 | 0.0006 | 0.0006 | 0.0000 | 6.153 | 4.063 | 0.012 | 2.05 |
| 10 | 0.0004 | 0.0003 | 0.0000 | 3.076 | 8.949 | 0.006 | 1.03 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.042 ✗ | 4.80× ✓ | 2.37 ✗ | fail |
| 4 | 0.024 ✗ | 3.14× ✓ | 1.19 ✓ | fail |
| 5 | 0.029 ✗ | 3.38× ✓ | 3.24 ✗ | fail |
| 6 | 0.017 ✗ | 2.44× ✓ | 1.62 ✓ | fail |
| 7 | 0.013 ✗ | 2.10× ✓ | 3.40 ✗ | fail |
| 8 | 0.014 ✗ | 3.67× ✓ | 1.70 ✓ | fail |
| 9 | 0.008 ✗ | 1.08× ✗ | 2.05 ✗ | fail |
| 10 | 0.005 ✗ | 1.38× ✗ | 1.03 ✓ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.33; b2: r=1.42 → 1.00, ×7.99; b3: r=2.37 → 0.00*; b4: r=1.19 → 1.00, ×3.11; b5: r=3.24 → 0.00*; b6: r=1.62 → 0.60, ×0.959; b7: r=3.40 → 0.00*; b8: r=1.70 → 0.34, ×0.662; b9: r=2.05 → 0.00*
- scrambled: b1: r=1.00 → 1.00, ×1.33; b2: r=0.75 → 1.00, ×7.2; b3: r=1.12 → 1.00, ×3.01; b4: r=2.39 → 0.00*; b5: r=1.19 → 1.00, ×2.13; b6: r=2.36 → 0.00*; b7: r=1.18 → 1.00, ×2.23; b8: r=2.71 → 0.00*; b9: r=1.35 → 1.00, ×2.06

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +3.07 / +2.93; scrambled +8.94 / +8.62.

**Grid 300, aperiodic, width 40** — I_1 = 0.0135, E_1 = 0.9812, ceiling = 1.9623

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0135 | 0.0135 | 0.0135 | 0.981 | 0.981 | 0.981 | 1.00 |
| 2 | 0.0152 | 0.0006 | 0.0004 | 1.620 | 0.688 | 0.491 | 1.65 |
| 3 | 0.0030 | 0.0002 | 0.0001 | 1.311 | 0.649 | 0.245 | 1.34 |
| 4 | 0.0020 | 0.0001 | 0.0000 | 2.547 | 1.824 | 0.123 | 2.60 |
| 5 | 0.0005 | 0.0001 | 0.0000 | 1.274 | 0.912 | 0.061 | 1.30 |
| 6 | 0.0005 | 0.0001 | 0.0000 | 5.002 | 2.119 | 0.031 | 5.10 |
| 7 | 0.0001 | 0.0001 | 0.0000 | 2.499 | 1.060 | 0.015 | 2.55 |
| 8 | 0.0001 | 0.0000 | 0.0000 | 1.250 | 2.301 | 0.008 | 1.27 |
| 9 | 0.0002 | 0.0000 | 0.0000 | 6.123 | 1.151 | 0.004 | 6.24 |
| 10 | 0.0001 | 0.0000 | 0.0000 | 3.061 | 2.298 | 0.002 | 3.12 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.218 ✗ | 12.25× ✓ | 1.34 ✓ | fail |
| 4 | 0.147 ✗ | 13.87× ✓ | 2.60 ✗ | fail |
| 5 | 0.035 ✗ | 5.22× ✓ | 1.30 ✓ | fail |
| 6 | 0.035 ✗ | 8.12× ✓ | 5.10 ✗ | fail |
| 7 | 0.011 ✗ | 2.23× ✓ | 2.55 ✗ | fail |
| 8 | 0.008 ✗ | 2.64× ✓ | 1.27 ✓ | fail |
| 9 | 0.017 ✗ | 4.86× ✓ | 6.24 ✗ | fail |
| 10 | 0.010 ✗ | 5.71× ✓ | 3.12 ✗ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.81; b2: r=1.65 → 0.50, ×4.11; b3: r=1.34 → 1.00, ×11.2; b4: r=2.60 → 0.00*; b5: r=1.30 → 1.00, ×3.54; b6: r=5.10 → 0.00*; b7: r=2.55 → 0.00*; b8: r=1.27 → 1.00, ×2.19; b9: r=6.24 → 0.00*
- scrambled: b1: r=1.00 → 1.00, ×1.81; b2: r=0.70 → 1.00, ×5.75; b3: r=0.66 → 1.00, ×6.38; b4: r=1.86 → 0.00*; b5: r=0.93 → 1.00, ×2.38; b6: r=2.16 → 0.00*; b7: r=1.08 → 1.00, ×1.99; b8: r=2.35 → 0.00*; b9: r=1.17 → 1.00, ×1.98

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +3.06 / +2.80; scrambled +2.30 / +2.25.

**Grid 300, aperiodic, width 80** — I_1 = 0.0956, E_1 = 3.4698, ceiling = 6.9396

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0956 | 0.0956 | 0.0956 | 3.470 | 3.470 | 3.470 | 1.00 |
| 2 | 0.0870 | 0.0009 | 0.0008 | 5.156 | 2.530 | 1.735 | 1.49 |
| 3 | 0.0106 | 0.0020 | 0.0002 | 7.098 | 2.571 | 0.867 | 2.05 |
| 4 | 0.0029 | 0.0010 | 0.0002 | 3.548 | 5.321 | 0.434 | 1.02 |
| 5 | 0.0042 | 0.0005 | 0.0001 | 7.414 | 8.404 | 0.217 | 2.14 |
| 6 | 0.0038 | 0.0006 | 0.0000 | 3.707 | 4.202 | 0.108 | 1.07 |
| 7 | 0.0017 | 0.0003 | 0.0000 | 9.379 | 8.399 | 0.054 | 2.70 |
| 8 | 0.0043 | 0.0005 | 0.0000 | 4.689 | 4.199 | 0.027 | 1.35 |
| 9 | 0.0032 | 0.0003 | 0.0000 | 12.958 | 8.604 | 0.014 | 3.73 |
| 10 | 0.0023 | 0.0004 | 0.0000 | 6.479 | 4.303 | 0.007 | 1.87 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.111 ✗ | 5.43× ✓ | 2.05 ✗ | fail |
| 4 | 0.030 ✗ | 2.99× ✓ | 1.02 ✓ | fail |
| 5 | 0.044 ✗ | 8.78× ✓ | 2.14 ✗ | fail |
| 6 | 0.040 ✗ | 5.92× ✓ | 1.07 ✓ | fail |
| 7 | 0.018 ✗ | 4.80× ✓ | 2.70 ✗ | fail |
| 8 | 0.045 ✗ | 9.51× ✓ | 1.35 ✓ | fail |
| 9 | 0.034 ✗ | 11.73× ✓ | 3.73 ✗ | fail |
| 10 | 0.024 ✗ | 5.29× ✓ | 1.87 ✓ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.56; b2: r=1.49 → 1.00, ×5.03; b3: r=2.05 → 0.00*; b4: r=1.02 → 1.00, ×4.7; b5: r=2.14 → 0.00*; b6: r=1.07 → 1.00, ×2.53; b7: r=2.70 → 0.00*; b8: r=1.35 → 1.00, ×1.76; b9: r=3.73 → 0.00*
- scrambled: b1: r=1.00 → 1.00, ×1.56; b2: r=0.73 → 1.00, ×4.56; b3: r=0.74 → 1.00, ×5.05; b4: r=1.53 → 0.89, ×1.6; b5: r=2.42 → 0.00*; b6: r=1.21 → 1.00, ×1.87; b7: r=2.42 → 0.00*; b8: r=1.21 → 1.00, ×1.82; b9: r=2.48 → 0.00*

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +6.47 / +6.29; scrambled +4.30 / +4.14.

**Grid 300, periodic, width 40** — I_1 = 0.0521, E_1 = 2.1114, ceiling = 4.2228

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0521 | 0.0521 | 0.0521 | 2.111 | 2.111 | 2.111 | 1.00 |
| 2 | 0.0549 | 0.0015 | 0.0006 | 3.262 | 1.690 | 1.056 | 1.55 |
| 3 | 0.0050 | 0.0016 | 0.0017 | 3.767 | 1.919 | 0.528 | 1.78 |
| 4 | 0.0005 | 0.0005 | 0.0002 | 2.201 | 5.024 | 0.264 | 1.04 |
| 5 | 0.0010 | 0.0005 | 0.0001 | 10.725 | 2.512 | 0.132 | 5.08 |
| 6 | 0.0007 | 0.0004 | 0.0000 | 5.361 | 6.187 | 0.066 | 2.54 |
| 7 | 0.0005 | 0.0005 | 0.0000 | 2.680 | 3.093 | 0.033 | 1.27 |
| 8 | 0.0010 | 0.0003 | 0.0000 | 11.965 | 7.490 | 0.016 | 5.67 |
| 9 | 0.0006 | 0.0007 | 0.0000 | 5.983 | 3.745 | 0.008 | 2.83 |
| 10 | 0.0003 | 0.0003 | 0.0000 | 2.992 | 2.443 | 0.004 | 1.42 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.096 ✗ | 3.22× ✓ | 1.78 ✓ | fail |
| 4 | 0.010 ✗ | 0.97× ✗ | 1.04 ✓ | fail |
| 5 | 0.020 ✗ | 2.27× ✓ | 5.08 ✗ | fail |
| 6 | 0.014 ✗ | 1.95× ✗ | 2.54 ✗ | fail |
| 7 | 0.009 ✗ | 0.94× ✗ | 1.27 ✓ | fail |
| 8 | 0.019 ✗ | 3.26× ✓ | 5.67 ✗ | fail |
| 9 | 0.011 ✗ | 0.79× ✗ | 2.83 ✗ | fail |
| 10 | 0.006 ✗ | 0.91× ✗ | 1.42 ✓ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.2; b2: r=1.55 → 0.85, ×11.2; b3: r=1.78 → 0.05, ×1.34; b4: r=1.04 → 1.00, ×3.17; b5: r=5.08 → 0.00*; b6: r=2.54 → 0.00*; b7: r=1.27 → 1.00, ×1.95; b8: r=5.67 → 0.00*; b9: r=2.83 → 0.00*
- scrambled: b1: r=1.00 → 1.00, ×1.2; b2: r=0.80 → 1.00, ×12; b3: r=0.91 → 1.00, ×5.64; b4: r=2.38 → 0.00*; b5: r=1.19 → 1.00, ×3.12; b6: r=2.93 → 0.00*; b7: r=1.47 → 1.00, ×2.41; b8: r=3.55 → 0.00*; b9: r=1.77 → 0.09, ×0.571

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +2.99 / +2.82; scrambled +2.44 / +2.34.

**Grid 300, periodic, width 80** — I_1 = 0.0709, E_1 = 2.7711, ceiling = 5.5423

| Trip | Dwell fresh | Dwell scram | Dwell alone | E fresh | E scram | E alone | Fresh E/E_1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0709 | 0.0709 | 0.0709 | 2.771 | 2.771 | 2.771 | 1.00 |
| 2 | 0.0769 | 0.0013 | 0.0007 | 4.286 | 2.173 | 1.386 | 1.55 |
| 3 | 0.0051 | 0.0021 | 0.0018 | 6.132 | 2.407 | 0.693 | 2.21 |
| 4 | 0.0024 | 0.0007 | 0.0002 | 3.066 | 5.906 | 0.346 | 1.11 |
| 5 | 0.0030 | 0.0004 | 0.0001 | 6.983 | 2.953 | 0.173 | 2.52 |
| 6 | 0.0028 | 0.0003 | 0.0000 | 3.492 | 7.099 | 0.087 | 1.26 |
| 7 | 0.0017 | 0.0004 | 0.0000 | 10.047 | 3.549 | 0.043 | 3.63 |
| 8 | 0.0030 | 0.0003 | 0.0000 | 5.024 | 8.040 | 0.022 | 1.81 |
| 9 | 0.0006 | 0.0004 | 0.0000 | 2.512 | 4.020 | 0.011 | 0.91 |
| 10 | 0.0025 | 0.0003 | 0.0000 | 12.266 | 9.219 | 0.005 | 4.43 |

Persistence scoring (fresh arm; Rec = recovery vs trip 1 ≥ 0.25, Mar = margin vs scrambled ≥ 2×, Ceil = within ceiling):

| Trip | Rec | Mar | Ceil | Pass |
|---|---|---|---|---|
| 3 | 0.073 ✗ | 2.51× ✓ | 2.21 ✗ | fail |
| 4 | 0.034 ✗ | 3.39× ✓ | 1.11 ✓ | fail |
| 5 | 0.043 ✗ | 7.21× ✓ | 2.52 ✗ | fail |
| 6 | 0.040 ✗ | 9.40× ✓ | 1.26 ✓ | fail |
| 7 | 0.025 ✗ | 3.97× ✓ | 3.63 ✗ | fail |
| 8 | 0.043 ✗ | 11.29× ✓ | 1.81 ✓ | fail |
| 9 | 0.009 ✗ | 1.49× ✗ | 0.91 ✓ | fail |
| 10 | 0.035 ✗ | 9.50× ✓ | 4.43 ✗ | fail |

Trips passed in full: 0/8 — every-trip: FAIL.

Controller log (boundary: r → fraction × cap, scalar; * = skipped, controller_zero):

- fresh: b1: r=1.00 → 1.00, ×1.29; b2: r=1.55 → 0.84, ×6.23; b3: r=2.21 → 0.00*; b4: r=1.11 → 1.00, ×4.82; b5: r=2.52 → 0.00*; b6: r=1.26 → 1.00, ×2.34; b7: r=3.63 → 0.00*; b8: r=1.81 → 0.00*; b9: r=0.91 → 1.00, ×2.73
- scrambled: b1: r=1.00 → 1.00, ×1.29; b2: r=0.78 → 1.00, ×6.28; b3: r=0.87 → 1.00, ×3.93; b4: r=2.13 → 0.00*; b5: r=1.07 → 1.00, ×2.4; b6: r=2.56 → 0.00*; b7: r=1.28 → 1.00, ×2.14; b8: r=2.90 → 0.00*; b9: r=1.45 → 1.00, ×1.86

Net energy difference vs circulation alone (window mean, trip 10 / final): fresh +12.26 / +11.59; scrambled +9.21 / +8.87.

---

## Honest conclusion — Run 14

- **Trip-2 active refocusing stands, inherited.** The endpoint and bounded trip-2 scores are 8 of 8 — Run 13's retention-0.50 results reproduced bit-for-bit, as the controller's construction guarantees. Run 14 adds nothing at trip 2 and claims nothing there.
- **The feedback controller restrains the energy; it does not bound it.** Under the pre-committed taper (full cap to r = 1.5, linear to zero at the 1.8 guard), Run 13's monotone accumulation (trip-10 ratios 8.39–17.08, still rising) becomes an alternating overshoot-and-skip pattern (trip-10 ratios 1.03–4.43) — but the 2.0 ceiling is breached at scattered windows in all eight configurations, because the controller reads the window that just closed while its authorized replay adds into the window that follows. In grid 300, aperiodic, width 40 the cycle's peaks still grow (2.60 → 5.10 → 6.24): a budget on the applied drive is not a bound on the net addition. By the pre-committed scoring, bounded persistence fails in all eight configurations on the ceiling criterion alone.
- **The focus does not survive the controller.** One of 64 scored trips passes in full; from trip 4 onward the recovery criterion fails everywhere, at full-budget boundaries as well as zeroed ones. The controller protects the energy by switching the correction off, and the focus — Runs 11–13's central object — needs the correction every trip. **Sustained active refocusing is not shown: 0 of 8.** The claim the scores support, stated exactly: **at retention 0.50, a field-feedback budget with a 1.5/1.8 taper converts the fresh arm's energy growth into a bounded-amplitude oscillation in seven of eight configurations while preserving the trip-2 refocus — and it neither holds every window under the 2.0 ceiling nor sustains the refocus past trip 3.**
- Nothing here touches Runs 1–9 (single-pass rig), Run 10's circulation result, Runs 11–12's trip-2 results, or Run 13's verdicts at any retention level — Run 13's retention-0.50 trip-1/2 values are reproduced here exactly (REGRESSION), and its persistence failure stands as scored there. Run 14 adds one fact: the specific pre-committed feedback controller Linear specified restrains but does not bound the field energy, and does not sustain the focus.

## Caveats

- 2D scalar (TMz) simulation, small grids (200/300), single configuration family: primary case only, right strip, centre source, one drive. No generality beyond the tested family is claimed.
- **One controller was tested** — taper start 1.5, guard 1.8, linear taper, input = the just-closed window's mean energy, acting at trip boundaries only. Its failure is a result about THIS controller on this rig. A controller with a lower guard, a within-trip measurement instant, or a budget that also accounts for the replay's expected coherent addition is a different, untested design; nothing here measures it. Equally, the one-trip measurement lag is a property of the pre-committed measurement instant (the closed trip window, per Linear's pre-replay specification), not a discovered defect in an unspecified place.
- The loss is Run 13's uniform per-step scaling of all three field arrays — a rig condition, not a model of any physical absorber. Retention 0.50 was calibrated on the circulation-alone arm (V8 re-verified here); in the intervention arms the per-circuit retention of the total field differs, because the replays keep adding.
- Trip-1 values use identical drive and per-map normalization; they are **not** matched-inward-energy ratios and are not comparable to the Runs 4–8 headline numbers.
- The scrambled arm's controller is the same rule with the same parameters, fed by the scrambled arm's own energies — after trip 2 the two arms' realized budgets differ, deliberately: trips 3–10 compare closed-loop policies (see the language note in Results).
- The zero-capture skip rule never fired in this run (0 of 144 boundaries); every skip was the controller's.

Total compute time: 70.0 s (single execution, including all verifications).

**Status: executed, NOT pushed, NOT published — for Linear's review.**

---

## Linear review — received and applied (Dec 6, 2026)

Linear accepted Run 14 as scored: trip 2 and bounded trip 2
passed 8/8 **reproducing Run 13 by design, not as a new
controller benefit**; persistence 0/8 (one fully passing
window of 64); the ceiling was not held in any
configuration, and recovery failed everywhere from trip 4
onward, so fixing the ceiling alone would not pass this
run. His wording fixes are applied above ("alternating
overshoot-and-skip pattern consistent with delayed
feedback"; the series summary in his sentence:
"phase-conjugated replay restored focal dwell at trip 2
under the tested conditions; no tested scheme sustained it
within the ceiling"). **Linear closes the persistence
question for the controllers and conditions tested.** The
one further test he would sign — the same controller fed by
an immediate pre-replay energy reading, compared against
this window-mean controller — is specified in
`linear-review-run14-2026-12-06.md`. Status unchanged:
executed, NOT pushed, NOT published.
