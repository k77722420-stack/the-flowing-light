# AWR-PCO Run 11 — Per-Trip Re-Conjugation (Dec 6, 2026)

Code: `awr_pco_run11_reconjugation.py`. Loss is zero throughout.
**Status: executed, NOT pushed, NOT published — queued behind
Runs 9 and 10 for Linear's review.**

Design: Linear's spec, from his Run 10 review
(`linear-review-run10-2026-12-06.md`, item 3). The design below
was fixed in the script header and in this document **before
execution**; nothing was tuned after seeing results.

---

## Pre-committed design (fixed before execution)

- **Rig:** the Run 10 toroidal rig, unchanged — wrapped
  boundaries on all four edges, same maps (aperiodic primary +
  periodic fill-matched control, fill 0.2441 at grid 200,
  0.2444 at grid 300, both maps), same primary geometry
  (source at the domain centre, aperture strip on the right
  at the Runs 4–8 column), same record-and-replay protocol,
  same normalized focal dwell index (window-mean focal energy
  in the standard focal disk / pre_true), same trip
  definition and fixed windows (trip k centred at
  t0 + (k−1)·2N; window 40 steps at grid 200, 60 at grid 300;
  10 trips).
- **Widths 40 and 80; grids 200 and 300.** Grid 300 is
  included by the same mechanical rule as Run 10: it runs
  only if the projected total runtime (grid-200 actual +
  grid-300 projected from the measured per-step cost) stays
  under 600 s.
- **THREE ARMS per configuration** (grid × map × width):
  1. **Fresh re-conjugation.** At each trip boundary
     k = 1..9: capture the strip signal over the capture
     window (below), time-reverse it (phase conjugation, per
     the established protocol), and inject it at the strip,
     additively, at unit gain, starting immediately at
     capture end.
  2. **Phase-scrambled control.** Identical procedure,
     except the captured segment's phases are randomized
     before time-reversal and replay: per strip channel,
     the temporal FFT's phase at every bin is replaced by an
     independent uniform random phase (DC and Nyquist bins
     keep their magnitude with a random sign), so each
     channel's **amplitude spectrum is preserved exactly**
     while the waveform is changed. Same capture, same
     timing, same drive budget. RNG: `default_rng` seeded
     (20261206, k) at boundary k — deterministic, fixed in
     advance.
  3. **Circulation alone.** No intervention — Run 10 Form A,
     **recomputed in this rig** (not copied), and checked
     against Run 10's published Form A table (check V3).
- **Capture strip and window (pre-committed timing).** The
  capture strip is the configuration's own replay strip
  (same column, same rows). One-way source↔strip travel
  time τ = 2·(strip column − source column) steps
  (τ = 162 at grid 200, 244 at grid 300). The diverging wave
  from trip k's refocus is expected to cross the strip
  directly at c_k + τ. The capture window is the **D** steps
  centred on that crossing, with **D = T − 2τ + 1**
  (D = 77 at grid 200, 113 at grid 300; T = 2N the trip
  length). With this D, a signal component at the capture
  centre, time-reversed and injected at capture end,
  returns to the source at c_k + 2τ + D = c_{k+1} + 1 —
  inside trip k+1's fixed window. The recording is passive
  and continuous; the capture for boundary k is read from
  the strip recording buffer. At boundary 1 the field is
  still identical in all three arms (no intervention has
  happened yet), so the trip-2 comparison between the fresh
  and scrambled arms is a paired comparison on the **same**
  captured waveform. At later boundaries each arm captures
  its own (by then diverged) field — the procedure is
  identical, the fields are not.
- **Drive budget (pre-committed).** The established replay
  drive rule: the recorded waveform itself, injected
  additively at the strip at unit gain, for the recording's
  duration (here D steps). Identical rule in the fresh and
  scrambled arms. **Equal drive budget does not guarantee
  equal net energy added to the field** (Linear's caution,
  stated in advance): the net energy difference of each arm
  against circulation alone is reported per trip, as a **net
  energy difference** — not an independent measurement of
  source work; any agreement between traces is an internal
  consistency check, not validation (Linear's corrected
  language from the Run 10 review).
- **Scoring.** The same fixed focal-dwell windows as Run 10.
  **Primary endpoint: trip 2.** Trips 3–10 are the
  persistence check. The Run 10 floor flag is carried over
  (a trip below 1% of its configuration's trip-1 index is
  flagged "below floor").
- **PRE-COMMITTED SUCCESS THRESHOLDS (exact values, fixed
  here before running).** For each configuration:
  - minimum meaningful recovery: fresh-conjugation trip-2
    dwell index ≥ **25%** of that configuration's trip-1
    index;
  - required margin: fresh-conjugation trip-2 index ≥
    **2×** the scrambled control's trip-2 index in the same
    configuration.
  A configuration **passes** only if BOTH hold.
- **Naming (Linear's rule).** If the fresh-conjugation arm
  recovers the focus, a positive outcome is called **active
  refocusing**, never passive persistence.
- Trip 1 is identical across the three arms by construction
  (the first capture begins after trip 1's window closes);
  check V5 verifies this numerically.
- Supplementary only (as in Run 10): focal energy sampled
  every 10 steps across each replay (the "trace"), to show
  where the largest returns actually land relative to the
  pre-committed windows.

## Verification and sanity checks (reported, pass or fail)

- **V1 — regression.** The Run 8 code path replicates Run 4's
  width-80 primary matched numbers at zero loss on the 200
  grid (the standing check, as in Runs 8–10).
- **V2 — the wrap.** Translation invariance of the wrapped
  solver on the empty map (delta vs delta shifted by N/2):
  max deviation must be at machine precision.
- **V3 — circulation-alone reproduction.** The circulation-
  alone arm, recomputed here, must reproduce Run 10's
  published Form A normalized dwell indices (trips 1, 2, 10
  checked for all eight configurations, tolerance 6×10⁻⁴ —
  the published table is rounded to 4 decimals).
- **V4 — the scramble.** For every scrambled replay: the
  per-channel amplitude spectrum of the scrambled waveform
  must equal the captured waveform's to numerical precision
  (max relative deviation reported), and the waveform must
  actually change (correlation with the original reported;
  must be < 0.99, with max abs difference > 0).
- **V5 — arm identity before intervention.** Trip-1 dwell
  indices of the three arms must agree to numerical
  precision in every configuration.

## Verification results

- **V1 — regression.** The Run 8 code path replicated Run 4's
  width-80 primary numbers exactly (inward 0.7565 / 0.5116;
  matched focal sums 33.0352 / 32.3705). Pass.
- **V2 — the wrap.** Max deviation between the shifted and
  base fields after 160 steps: **0.0** — machine-exact, as in
  Run 10. Pass.
- **V3 — circulation-alone reproduction.** The circulation-
  alone arm, recomputed in this rig, reproduces Run 10's
  published Form A normalized dwell indices at trips 1, 2,
  and 10 in all eight configurations (max abs deviation
  4.8×10⁻⁵, against the 6×10⁻⁴ tolerance set by the
  published table's rounding). Pass — the baseline arm of
  Run 11 *is* Run 10 Form A.
- **V4 — the scramble.** 72 scrambled replays (8
  configurations × 9 boundaries). Worst per-channel
  amplitude-spectrum relative deviation: **5.1×10⁻¹⁶**
  (machine precision — the spectrum is preserved exactly, as
  designed). The waveform genuinely changed: maximum
  correlation with the original capture 0.136, minimum
  max-abs-difference 0.0119. Pass.
- **V5 — arm identity at trip 1.** Trip-1 dwell indices are
  identical across the three arms in every configuration
  (spread 0.0). Pass, as constructed.

Grid 300 was included by the mechanical rule (projected
total 67 s vs the 600 s budget). Total compute time:
**63.9 s**, single execution; all checks passed on that
execution.

## Primary endpoint — trip 2 (pre-committed thresholds)

Scored exactly as pre-committed: recovery = fresh trip-2
index / trip-1 index (must be ≥ 0.25); margin = fresh
trip-2 index / scrambled trip-2 index (must be ≥ 2×).
Both required.

| Grid | Map | Width | Trip 1 | Fresh 2 | Recovery | Scram 2 | Margin | Alone 2 | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | 0.0215 | 0.0141 | 0.656 ✓ | 0.0006 | 23.6× ✓ | 0.0004 | **PASS** |
| 200 | aperiodic | 80 | 0.1684 | 0.1240 | 0.737 ✓ | 0.0029 | 43.0× ✓ | 0.0016 | **PASS** |
| 200 | periodic | 40 | 0.0886 | 0.0947 | 1.069 ✓ | 0.0172 | 5.5× ✓ | 0.0119 | **PASS** |
| 200 | periodic | 80 | 0.1221 | 0.1195 | 0.978 ✓ | 0.0136 | 8.8× ✓ | 0.0119 | **PASS** |
| 300 | aperiodic | 40 | 0.0192 | 0.0166 | 0.866 ✓ | 0.0013 | 12.6× ✓ | 0.0011 | **PASS** |
| 300 | aperiodic | 80 | 0.1464 | 0.1265 | 0.864 ✓ | 0.0027 | 46.7× ✓ | 0.0028 | **PASS** |
| 300 | periodic | 40 | 0.0821 | 0.1331 | 1.622 ✓ | 0.0043 | 30.9× ✓ | 0.0020 | **PASS** |
| 300 | periodic | 80 | 0.1101 | 0.1602 | 1.454 ✓ | 0.0036 | 44.8× ✓ | 0.0023 | **PASS** |

**All eight configurations pass both thresholds.** Per
Linear's naming rule, this is **active refocusing**: one
fresh phase conjugation at the trip-1 boundary restores the
focal dwell at trip 2 to 66%–162% of its trip-1 value,
while the phase-scrambled control — the *same* captured
waveform, the same amplitude spectrum, the same timing and
drive budget — stays at background level in every
configuration, as does circulation alone.

Two qualifications that belong beside the verdict, both
measured, neither hidden:

1. **The boundary-1 comparison is paired.** At boundary 1
   the field is identical in the fresh and scrambled arms,
   so both arms inject the same captured waveform;
   identical per-channel amplitude spectra (V4) mean the
   two injected waveforms carry identical waveform energy.
   What differs is only the phase relationships. In
   Linear's wording (Dec 6 review): **the paired comparison
   varies replay phase at fixed spectrum and applied drive
   budget; realized field energy was not matched.** The
   trip-2 contrast (fresh 0.014–0.160 vs scrambled
   0.0006–0.017) is an effect of the replay's phase
   treatment under that qualification — see (2).
2. **The net field energy added still differs by arm.**
   The conjugated waveform also interferes constructively
   with the resident field, so by the trip-2 window the
   fresh arm's net energy difference against circulation
   alone (+1.4 to +8.3) exceeds the scrambled arm's
   (+0.2 to +3.2) in every configuration. Equal drive
   budget did not produce equal net energy added — exactly
   the asymmetry Linear flagged in advance. It does not
   explain the refocus away (the scrambled arm adds net
   energy too, and does not refocus; the dwell margins,
   5.5×–47×, are far larger than the trip-2 net-energy
   ratios, 2.1×–7.1×), but it is part of the mechanism and
   it dominates what happens next.

## Persistence check — trips 3–10

The refocus does **not** chain. At trip 3 the fresh arm's
focal dwell collapses in **every** configuration (0.0012–
0.0139 — background level, the same range Run 10 reported
for circulation alone), even though a fresh conjugation is
applied at the trip-2 boundary too. Trips 4–7 stay at or
near background in most configurations. From about trip 7
onward, the fresh arm's dwell climbs steeply in the wider
and periodic configurations (trip 10: 0.20–1.39 at width
80; 0.12–0.28 for the periodic map at width 40; 0.0033–
0.0035 for the aperiodic map at width 40) — but that climb is
inseparable from the energy growth documented below: the
dwell index is normalized by the fixed trip-1-era
pre_true, so a field whose total energy has grown by
orders of magnitude inflates it. The supplementary trace
agrees: in five of the eight configurations, the largest
focal event of the entire fresh replay is a late event
(steps 3890–6020, trips 9–10 region), not a per-trip
return; in the remaining three it is still the trip-1
refocus. No fresh-arm trip in any configuration fell below
the 1% floor flag — trips 3–5 sit at roughly 2–17% of
trip 1 — but "above the floor flag" here is not
persistence: **there is no sustained, trip-by-trip refocus
in the fresh arm. There is one clean active refocusing at
trip 2, a collapse at trip 3, and a pumped field
afterwards.**

### Tables — normalized focal dwell index per trip

**Grid 200, width 40**

| Trip | Fresh: aper | Fresh: per | Scram: aper | Scram: per | Alone: aper | Alone: per |
|---|---|---|---|---|---|---|
| 1 | 0.0215 | 0.0886 | 0.0215 | 0.0886 | 0.0215 | 0.0886 |
| 2 | 0.0141 | 0.0947 | 0.0006 | 0.0172 | 0.0004 | 0.0119 |
| 3 | 0.0012 | 0.0043 | 0.0008 | 0.0039 | 0.0006 | 0.0037 |
| 4 | 0.0007 | 0.0039 | 0.0006 | 0.0029 | 0.0004 | 0.0017 |
| 5 | 0.0014 | 0.0085 | 0.0009 | 0.0034 | 0.0007 | 0.0027 |
| 6 | 0.0025 | 0.0102 | 0.0012 | 0.0060 | 0.0012 | 0.0054 |
| 7 | 0.0030 | 0.0368 | 0.0009 | 0.0151 | 0.0006 | 0.0104 |
| 8 | 0.0021 | 0.0285 | 0.0013 | 0.0075 | 0.0007 | 0.0043 |
| 9 | 0.0018 | 0.1003 | 0.0013 | 0.0066 | 0.0008 | 0.0045 |
| 10 | 0.0033 | 0.2810 | 0.0012 | 0.0076 | 0.0008 | 0.0061 |

**Grid 200, width 80**

| Trip | Fresh: aper | Fresh: per | Scram: aper | Scram: per | Alone: aper | Alone: per |
|---|---|---|---|---|---|---|
| 1 | 0.1684 | 0.1221 | 0.1684 | 0.1221 | 0.1684 | 0.1221 |
| 2 | 0.1240 | 0.1195 | 0.0029 | 0.0136 | 0.0016 | 0.0119 |
| 3 | 0.0044 | 0.0044 | 0.0027 | 0.0036 | 0.0017 | 0.0036 |
| 4 | 0.0040 | 0.0064 | 0.0041 | 0.0028 | 0.0029 | 0.0023 |
| 5 | 0.0068 | 0.0097 | 0.0045 | 0.0035 | 0.0025 | 0.0028 |
| 6 | 0.0154 | 0.0142 | 0.0069 | 0.0091 | 0.0040 | 0.0066 |
| 7 | 0.0102 | 0.0461 | 0.0050 | 0.0123 | 0.0017 | 0.0106 |
| 8 | 0.0317 | 0.0468 | 0.0047 | 0.0066 | 0.0028 | 0.0047 |
| 9 | 0.0519 | 0.1516 | 0.0067 | 0.0062 | 0.0023 | 0.0055 |
| 10 | 0.2878 | 0.9781 | 0.0096 | 0.0089 | 0.0044 | 0.0058 |

**Grid 300, width 40**

| Trip | Fresh: aper | Fresh: per | Scram: aper | Scram: per | Alone: aper | Alone: per |
|---|---|---|---|---|---|---|
| 1 | 0.0192 | 0.0821 | 0.0192 | 0.0821 | 0.0192 | 0.0821 |
| 2 | 0.0166 | 0.1331 | 0.0013 | 0.0043 | 0.0011 | 0.0020 |
| 3 | 0.0017 | 0.0136 | 0.0006 | 0.0132 | 0.0004 | 0.0129 |
| 4 | 0.0009 | 0.0033 | 0.0005 | 0.0026 | 0.0004 | 0.0021 |
| 5 | 0.0006 | 0.0041 | 0.0003 | 0.0028 | 0.0003 | 0.0022 |
| 6 | 0.0011 | 0.0165 | 0.0007 | 0.0039 | 0.0005 | 0.0022 |
| 7 | 0.0028 | 0.0161 | 0.0008 | 0.0049 | 0.0006 | 0.0027 |
| 8 | 0.0037 | 0.0321 | 0.0015 | 0.0079 | 0.0011 | 0.0063 |
| 9 | 0.0048 | 0.0602 | 0.0014 | 0.0144 | 0.0012 | 0.0115 |
| 10 | 0.0035 | 0.1157 | 0.0007 | 0.0076 | 0.0005 | 0.0035 |

**Grid 300, width 80**

| Trip | Fresh: aper | Fresh: per | Scram: aper | Scram: per | Alone: aper | Alone: per |
|---|---|---|---|---|---|---|
| 1 | 0.1464 | 0.1101 | 0.1464 | 0.1101 | 0.1464 | 0.1101 |
| 2 | 0.1265 | 0.1602 | 0.0027 | 0.0036 | 0.0028 | 0.0023 |
| 3 | 0.0055 | 0.0139 | 0.0026 | 0.0133 | 0.0014 | 0.0135 |
| 4 | 0.0064 | 0.0043 | 0.0027 | 0.0039 | 0.0023 | 0.0028 |
| 5 | 0.0031 | 0.0036 | 0.0021 | 0.0033 | 0.0015 | 0.0022 |
| 6 | 0.0072 | 0.0220 | 0.0026 | 0.0040 | 0.0014 | 0.0020 |
| 7 | 0.0146 | 0.0186 | 0.0047 | 0.0041 | 0.0030 | 0.0030 |
| 8 | 0.0163 | 0.0392 | 0.0056 | 0.0078 | 0.0032 | 0.0069 |
| 9 | 0.0396 | 0.1346 | 0.0063 | 0.0144 | 0.0047 | 0.0116 |
| 10 | 0.1988 | 1.3927 | 0.0059 | 0.0054 | 0.0022 | 0.0040 |

## Net energy differences (arm − circulation alone)

Reported as **net energy differences** (Linear's language):
window-mean total energy of the arm minus that of
circulation alone in the same configuration. These are not
independent measurements of source work.

Net difference at the trip-2 window / at the trip-10
window:

| Grid | Map | Width | Fresh @2 | Fresh @10 | Scram @2 | Scram @10 |
|---|---|---|---|---|---|---|
| 200 | aperiodic | 40 | +1.4 | +368 | +0.5 | +3.3 |
| 200 | aperiodic | 80 | +8.1 | +93,801 | +2.6 | +32.0 |
| 200 | periodic | 40 | +6.6 | +18,829 | +3.2 | +13.1 |
| 200 | periodic | 80 | +7.4 | +2,442,010 | +2.0 | +28.0 |
| 300 | aperiodic | 40 | +1.6 | +3,125 | +0.2 | +1.8 |
| 300 | aperiodic | 80 | +6.6 | +50,147 | +1.5 | +13.4 |
| 300 | periodic | 40 | +7.3 | +12,720 | +2.1 | +5.9 |
| 300 | periodic | 80 | +8.3 | +1,071,828 | +2.1 | +20.7 |

The fresh arm is an **amplifying feedback loop** in this
lossless closed rig, and the table must be read that way.
Each capture is taken from a field that all previous
injections have already added to; the conjugated
re-injection adds coherently where the field is heading,
and the returning wave is captured again at larger
amplitude. Window-mean total energy in the fresh arm grows
slowly through about trip 5 (e.g. grid 200, width 80,
aperiodic: 8.8 → 16.9 → 17.7 → 20.0 → 25.6) and then
compounds (… → 41 → 125 → 896 → 8,703 → 93,809 by trip
10). Trip-10 / trip-1 total-energy factors run from ×162
(aperiodic, width 40, grid 200) to ×361,119 (periodic,
width 80, grid 200). The scrambled arm also adds energy —
incoherently, roughly linearly (+1.8 to +32 net by trip
10) — and never refocuses; the circulation-alone arm is
flat (V3). The growth is specific to the conjugated
waveform's coherence with the field: same code, same
schedule, same captured segment at boundary 1, same
amplitude spectrum — only the phases differ. (This is an
observation about the measured energies, offered as the
reading the controls support; the run was not designed to
localize the gain mechanism further.)

## Honest conclusion — Run 11

- **The primary endpoint passes, 8 of 8.** A single fresh
  phase conjugation at a trip boundary restores the focal
  dwell at the next trip to 66%–162% of trip 1, in both
  maps, both widths, both grids — an effect the
  phase-scrambled control, carrying identical waveform
  energy, does not produce at all. By Linear's naming rule
  this is **active refocusing**, and it is the first
  positive result on the toroidal rig: the thing Run 10
  said would have to be restored per trip — the phase
  relationship — is, when restored, sufficient for one
  more circuit's focus. (Interpretation, labelled as such:
  the trip-2 result is consistent with the re-conjugation
  restoring phase alignment at the focus for one circuit.)
- **Persistence is not shown.** In Linear's wording
  (Dec 6 review): **trip 3 returned to background in every
  configuration; later rises coincided with runaway energy
  growth and do not establish persistence.** The second
  conjugation does not produce a third-trip refocus.
  Whatever the fresh arm does at trips 7–10 happens in a
  field pumped to ×10²–×10⁵ its initial energy and cannot
  be read as the original focus persisting. Sustaining the
  focus trip after trip — the
  behaviour the theses hope for — would need the loop to
  work at bounded energy, which this implementation does
  not do: unit-gain re-injection of the full capture,
  background included, amplifies. A gain-controlled variant
  (each capture rescaled to a fixed energy budget before
  replay) is the obvious untested follow-up; it was not
  pre-committed and was not run here.
- Nothing here touches Runs 1–9 (single-pass rig, standing
  as measured) or Run 10's result for circulation alone
  and for the energy-push form — both re-verified here
  (V3) and both still negative. Run 11 adds a new,
  positive, well-controlled fact about a different,
  active mechanism, with an equally clear negative fact
  about its persistence and its energy behaviour attached.

## Caveats

- 2D scalar (TMz) simulation, small grids (200/300),
  single configuration family: primary case only, right
  strip, centre source, one drive. No generality beyond
  the tested family is claimed.
- Trip-1 values use identical drive and per-map
  normalization; they are **not** matched-inward-energy
  ratios and are not comparable to the Runs 4–8 headline
  numbers.
- The pre-committed thresholds scored the dwell index
  only; they contained **no energy bound**. The trip-2
  PASS is a verdict under those rules, delivered with the
  energy accounting beside it — not a claim that the
  mechanism is energy-neutral. It is not.
- The capture window holds the direct-arrival segment
  (D = T − 2τ + 1 steps centred on the expected direct
  strip crossing). Later multipath arrivals fall outside
  it. A different pre-committed window is a different
  test; the trip-3 collapse is a result about *this*
  window and timing, not about every possible
  re-conjugation schedule.
- The scrambled control randomizes each channel's temporal
  phases independently, so it destroys inter-channel phase
  relations as well as temporal ones; it is a control for
  "the same energy without the phase relationships," not
  for any narrower notion of scrambling.
- The trip definition is the pre-committed one (returns at
  t0 + k·2N in the established window). Off-phase structure
  appears only in the supplementary trace; no large return
  was missed by the windows in the scrambled or alone arms
  (their trace peaks are the trip-1 refocus in all 16
  arm-configurations), while the fresh arm's late trace
  peaks are reported above for what they are.
- **This run is not the off-centreline symmetry-break
  candidate from the Run 9 brief.** That test remains
  unrun.

Total compute time: 63.9 s (single execution; V1–V5 all
passed on it, and the circulation-alone arm reproduces
Run 10 Form A, so no re-execution was needed).

---

## Linear review — received and applied (Dec 6, 2026)

Linear accepted Run 11 as demonstrating **active refocusing at
trip 2** under the pre-committed criteria (not sustained
refocusing), with the caveat that the advantage was not shown
at equal realized field energy — the caveat limits the
interpretation without changing the score. His two phrase
tightenings are applied above (paired-comparison wording;
trip-3 / later-rises wording). His Run 12 design — gain
control with a pre-committed **drive budget** and a
**field-energy ceiling**, a breach counting as a failure of
bounded persistence — is recorded in
`linear-review-run11-2026-12-06.md`. Status unchanged:
executed, NOT pushed, NOT published.
