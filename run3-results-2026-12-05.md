# AWR-PCO Run 3 — Two Edges, Equal Drive, Width Sweep (Dec 5, 2026)

Code: `awr_pco_run3.py`. Numerics identical to Run 2 (the solver code is
copied verbatim from `awr_pco_run2.py`; before any new test ran, a
verification run replicated Run 2's published aperture number exactly:
primary config, aperiodic, right strip, raw replay — pre-reversal true
energy 9.189, Run-2-style returned focal energy 23.1954, peak Ez²
0.0457, all matching Run 2). Fill fractions: aperiodic 0.2441, periodic
0.2441 (matched).

## Why this run exists

Linear's Run 2 review asked the question Run 2 could not answer: in
aperture mode, does the aperiodic map (a) send more usable signal to
the strip, (b) refocus better for the same replay energy, or (c) both?
Run 2's raw replay mixes (a) and (b) together. Run 3 separates them,
adds a second aperture location, and sweeps the aperture width.

## Method, in plain words

- **Two aperture locations, same width (80 cells).** The right-edge
  strip from Run 2 (column 181, the first undamped column) and a
  centered strip on the opposite, left edge (column 18, its mirror
  image). Each strip records Ez during a forward pass and replays the
  recording backwards, exactly as in Run 2.
- **Three cases.** *Primary:* source (100,100), shift (0,0).
  *Shifted-loss:* source (140,80), shift (17,11) — the one configuration
  the periodic map won in Run 2's aperture matrix. *Denominator-flip:*
  source (70,130), shift (0,0) — where Run 2's winner changed with the
  normalization denominator.
- **Three measurements per run.**
  - *Recorded strip signal energy* ("incident"): the sum of Ez² over
    the strip over the whole forward pass — what the strip actually
    captured. (An honest proxy: it is the recorded signal energy on the
    strip, not a Poynting-flux integral through it.)
  - *Squared replay drive norm* (called “inward replay energy” in the original Run 3 run): the sum of the squared Ez increments
    actually injected during the replay pass. Per Linear's Run 3 review this quantity is a squared drive norm — not source work and not directional energy flux — so Run 3's replay comparison is described as focal dwell per squared replay drive. (Terminology follows Linear's Run 3 review.)
  - *Focal dwell*: the true field energy (eps_r*Ez² + Hx² + Hy²) inside
    the radius-5 focal disk, summed over a **fixed, full 40-step
    window** centered on the expected arrival step. Time reversal
    refocuses at the mirror image of the emission time, so the expected
    arrival step is (420−1) − 25 = 394 and the window is steps
    374–413 — fixed before looking at any results, never fitted to the
    observed peak, and never clipped (all 40 samples are always
    present; this fixes the Run 2 window problem Linear flagged, where
    the nominal 40-step window held only 24–26 samples). Reported as
    the raw focal sum, and as the **normalized focal dwell index** =
    (window sum / 40) / pre-reversal total true energy — a
    dimensionless mean. The same window mean divided by the squared replay drive norm
    energy instead is reported as the per-squared-drive index.
- **Two replay conditions.** *Raw:* the recording is replayed as
  recorded (Run 2's end-to-end test; mixes coupling and refocusing).
  *Equal-drive:* each map's recording is rescaled so both maps inject
  the **same** squared replay drive norm — the smaller of the two maps' raw
  drive norms for that case and edge. Whatever difference remains
  under equal-drive replay is refocusing per squared replay drive,
  with coupling removed. (In this linear solver the rescaling is a consistency check, not independent evidence — see the note at the end. A physical, flux-based matched-energy comparison is Run 4's job.)
- **Width sweep.** Primary case only, both maps, both edges, raw
  replay: strip widths 40 and 120 alongside the width-80 main matrix.

## Results — main matrix (width 80)

### Case: primary — source (100,100), shift (0,0)

| Edge | Map | Condition | Recorded strip energy | Inward replay energy | Focal sum (fixed window) | Dwell index (vs pre-reversal) | Dwell index (vs replay energy) | Peak Ez² |
|---|---|---|---|---|---|---|---|---|
| right | aperiodic | raw | 1.7526 | 1.7526 | 48.8443 | 0.1329 | 0.6967 | 0.0457 |
| right | aperiodic | equal-energy | 1.7526 | 1.6470 | 45.9009 | 0.1249 | 0.6967 | 0.0429 |
| right | periodic | raw | 1.6470 | 1.6470 | 32.3705 | 0.0863 | 0.4914 | 0.0303 |
| right | periodic | equal-energy | 1.6470 | 1.6470 | 32.3705 | 0.0863 | 0.4914 | 0.0303 |
| left | aperiodic | raw | 1.7141 | 1.7141 | 45.8046 | 0.1246 | 0.6681 | 0.0433 |
| left | aperiodic | equal-energy | 1.7141 | 1.6296 | 43.5483 | 0.1185 | 0.6681 | 0.0412 |
| left | periodic | raw | 1.6296 | 1.6296 | 31.2148 | 0.0832 | 0.4789 | 0.0295 |
| left | periodic | equal-energy | 1.6296 | 1.6296 | 31.2148 | 0.0832 | 0.4789 | 0.0295 |

### Case: shifted-loss — source (140,80), shift (17,11)

| Edge | Map | Condition | Recorded strip energy | Inward replay energy | Focal sum (fixed window) | Dwell index (vs pre-reversal) | Dwell index (vs replay energy) | Peak Ez² |
|---|---|---|---|---|---|---|---|---|
| right | aperiodic | raw | 1.3981 | 1.3981 | 28.3998 | 0.2714 | 0.5078 | 0.0397 |
| right | aperiodic | equal-energy | 1.3981 | 1.3981 | 28.3998 | 0.2714 | 0.5078 | 0.0397 |
| right | periodic | raw | 1.7118 | 1.7118 | 39.8144 | 0.3676 | 0.5815 | 0.0602 |
| right | periodic | equal-energy | 1.7118 | 1.3981 | 32.5184 | 0.3003 | 0.5815 | 0.0491 |
| left | aperiodic | raw | 0.4342 | 0.4342 | 4.6906 | 0.0448 | 0.2701 | 0.0051 |
| left | aperiodic | equal-energy | 0.4342 | 0.4267 | 4.6096 | 0.0441 | 0.2701 | 0.0050 |
| left | periodic | raw | 0.4267 | 0.4267 | 4.5341 | 0.0419 | 0.2656 | 0.0045 |
| left | periodic | equal-energy | 0.4267 | 0.4267 | 4.5341 | 0.0419 | 0.2656 | 0.0045 |

### Case: denominator-flip — source (70,130), shift (0,0)

| Edge | Map | Condition | Recorded strip energy | Inward replay energy | Focal sum (fixed window) | Dwell index (vs pre-reversal) | Dwell index (vs replay energy) | Peak Ez² |
|---|---|---|---|---|---|---|---|---|
| right | aperiodic | raw | 0.4608 | 0.4608 | 4.1027 | 0.0399 | 0.2226 | 0.0048 |
| right | aperiodic | equal-energy | 0.4608 | 0.4608 | 4.1027 | 0.0399 | 0.2226 | 0.0048 |
| right | periodic | raw | 0.4687 | 0.4687 | 4.1592 | 0.0364 | 0.2219 | 0.0043 |
| right | periodic | equal-energy | 0.4687 | 0.4608 | 4.0890 | 0.0358 | 0.2219 | 0.0042 |
| left | aperiodic | raw | 1.0847 | 1.0847 | 21.1245 | 0.2054 | 0.4869 | 0.0255 |
| left | aperiodic | equal-energy | 1.0847 | 1.0310 | 20.0792 | 0.1952 | 0.4869 | 0.0243 |
| left | periodic | raw | 1.0310 | 1.0310 | 17.9569 | 0.1570 | 0.4354 | 0.0229 |
| left | periodic | equal-energy | 1.0310 | 1.0310 | 17.9569 | 0.1570 | 0.4354 | 0.0229 |

## Results — width sweep (primary case, raw replay)

| Width | Edge | Map | Recorded strip energy | Focal sum (fixed window) | Dwell index (vs pre-reversal) | Dwell index (vs replay energy) | Peak Ez² |
|---|---|---|---|---|---|---|---|
| 40 | right | aperiodic | 0.6750 | 7.4992 | 0.0204 | 0.2777 | 0.0049 |
| 40 | right | periodic | 1.2005 | 20.6482 | 0.0551 | 0.4300 | 0.0155 |
| 40 | left | aperiodic | 0.6680 | 7.1567 | 0.0195 | 0.2678 | 0.0048 |
| 40 | left | periodic | 1.1897 | 19.8017 | 0.0528 | 0.4161 | 0.0152 |
| 120 | right | aperiodic | 2.3188 | 66.1043 | 0.1798 | 0.7127 | 0.0747 |
| 120 | right | periodic | 2.1225 | 47.1942 | 0.1259 | 0.5559 | 0.0508 |
| 120 | left | aperiodic | 2.2632 | 62.0895 | 0.1689 | 0.6859 | 0.0707 |
| 120 | left | periodic | 2.0843 | 44.8562 | 0.1196 | 0.5380 | 0.0485 |

## Honest conclusion

Linear's question was whether the aperture ranking follows aperture
placement, captured energy, or refocusing itself. Run 3's answer is:
**it depends on the case, and it depends on the aperture width — and in
the primary case it is mostly refocusing.**

- **Primary case: both channels favor the aperiodic map, refocusing
  more than coupling — on both edges.** At width 80 the aperiodic
  strip captures slightly more signal (recorded energy ratios 1.06
  right, 1.05 left), but its refocusing per squared replay drive is
  much stronger (per-squared-drive index ratios 1.42 right, 1.40 left; the
  equal-drive focal sums give the same 1.42). The lead appears at
  near-identical size on the opposite edge, so in this case the
  ranking does **not** follow aperture placement.
- **Shifted-loss case: the periodic win is real on both channels.**
  At the right (near) edge the periodic map captures 22% more strip
  energy *and* refocuses better per squared replay drive (0.5815 vs 0.5078);
  equal-drive replay narrows but does not remove its lead (focal sums
  32.52 vs 28.40). Run 2's one contrary configuration was not a
  normalization artifact. At the far (left) edge both maps capture
  little (the source sits close to the right edge) and the two are at
  near parity on both channels (ratios 1.02 and 1.02).
- **Denominator-flip case, right edge: neither channel separates the
  maps.** Coupling is a dead heat (0.4608 vs 0.4687) and refocusing
  per squared replay drive is a dead heat (0.2226 vs 0.2219). The periodic map
  wins the raw focal sum (4.1592 vs 4.1027); the aperiodic map wins
  the pre-reversal-normalized index (0.0399 vs 0.0364) only because
  its forward pass stored less total energy (2.571 vs 2.859). Run 2's
  flip at this configuration was purely a choice of denominator, as
  Linear suspected. On the left edge — which this source sits much
  closer to, so both strips capture ~2.3× more signal — the aperiodic
  map leads modestly on both channels (coupling 1.05, refocusing
  1.12).
- **The ranking follows aperture width.** At width 40 the result
  reverses completely: the periodic map captures ~1.8× more strip
  energy than the aperiodic map *and* refocuses better per squared replay
  drive (0.4300 vs 0.2777), on both edges. At width 120 the aperiodic
  lead persists (refocusing ratios 1.28 right, 1.27 left). So the
  Run 2 aperture lead is a property of apertures 80 cells and wider
  in this sandbox; a narrow aperture favors the periodic lattice on
  every measure taken here.
- **A note on the equal-drive test itself:** this solver is linear,
  so the per-squared-drive index is necessarily unchanged by rescaling
  the replay — raw and equal-drive conditions agree on it exactly,
  as they must. The equal-drive runs earn their keep differently:
  they confirm that the raw focal-sum rankings at matched drive norm
  match the per-squared-drive rankings, i.e. no scale effect is hiding
  inside the raw comparison.
- **What remains unproven:** the strip is still an idealized Ez-only
  soft source replayed from zero fields, with no one-way emission and
  no power budget; "incident" energy is the recorded Ez² on the strip,
  not a measured Poynting flux; three cases and three widths in a 2D,
  lossless, single-band sandbox.

**Summary (Linear's exact wording, from his Run 3 review):**

In the primary configuration, the aperiodic map produced more focal dwell per squared replay drive at widths 80 and 120 on both tested edges; the periodic map led at width 40 on both. At width 80, the aperiodic map also led modestly on the left edge of the denominator-flip case, while the right edge was near parity. In the shifted case, the periodic map led on the near edge and the far edge was near parity.

Total compute time: 10 s.
