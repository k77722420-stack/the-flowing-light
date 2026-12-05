# AWR-PCO Run 4 — Physical Replay Energy, Width Bracket (Dec 5, 2026)

Code: `awr_pco_run4.py`. Plot: `run4-focal-trace.png`. Numerics
identical to Run 3 (the solver code is copied verbatim from
`awr_pco_run3.py`; before any new test ran, a verification run
replicated Run 3's width-80 primary aperture number exactly:
aperiodic, right strip, raw replay — recorded strip energy 1.7526,
fixed-window focal sum 48.8443, peak Ez² 0.0457, all matching Run 3).
Fill fractions: aperiodic 0.2441, periodic 0.2441 (matched).

## Why this run exists

Linear's Run 3 review struck Run 3's central measurement: the
quantity Run 3 called "inward replay energy" is a **squared drive
norm** (the sum of squared Ez increments injected at the strip), not
source work and not directional energy flux — and in raw replay it
equals the recorded signal norm by construction, so Run 3's raw and
equal-drive comparisons were not independent measurements. Run 4
fixes the measurement first, then re-asks Run 3's width question:
does the width-40 reversal, and the width-80 aperiodic lead, survive
at **matched inward replay energy**, now physically measured?

## Method, in plain words

- **Poynting flux (the measurement fix).** In TMz, S = E × H gives
  S_x = −Ez·Hy and S_y = Ez·Hx. For each strip, the measurement face
  is the Hy face one cell inside the strip column (between the strip
  column and its interior neighbour); Ez is averaged across the face.
  Flux is sampled every step after the Ez update and before the
  sponge damping is applied (the faces sit in undamped columns, so
  the sampling point does not move the numbers), integrated over the
  strip rows and all steps with dt = CFL. All energies are in
  **grid-normalized units** (dx = 1, c = 1, dt = 0.5):
  - *Incident flux energy* (forward pass): the flux directed from the
    domain interior toward the strip — the physical energy that
    actually arrives at the strip, replacing Run 3's recorded-Ez²
    proxy.
  - *Inward replay energy* (replay pass): the flux directed from the
    strip into the domain — the physical energy the replay actually
    delivers. The flux from the strip toward the outer border
    (*outward flux*) is logged separately; the strip radiates roughly
    symmetrically (e.g. primary, width 80, right edge: aperiodic
    inward 0.7565 / outward 0.7552; periodic 0.5116 / 0.4957).
  - *Source work* (cross-check): the sum over steps and strip cells
    of (injected Ez increment) × (Ez at that cell after the
    increment) — the exact discrete work done by the soft source. It
    tracks the fluxes (same ordering in nearly every configuration)
    but is larger (roughly 3× the inward flux), as expected: it is
    the total input at the driven cells, while the face fluxes count
    only what crosses the strip faces. The strip is an **active**
    source powered by this work, not a passive reflector: inward
    replay energy can and does exceed the incident flux energy,
    because the replay is not returning the same energy it caught.
- **Matched inward replay energy.** Each map first runs raw replay
  and its inward replay energy is measured. The drive is then
  rescaled by sqrt(target / measured), with target = the smaller of
  the two maps' inward energies, and the replay rerun. One rescale is
  exact in this linear solver: **every rescaled run's measured inward
  energy matched its target to within ±0.001%** (reported as a check,
  per Linear: the matched comparison is a normalization, and its
  value is that it is now a *physical* one). The ±0.001% figure is a
  check on how closely the energy targets were matched; it is not an
  uncertainty bound on the focal ratios.
- **Focal dwell** is unchanged from Run 3: true energy
  (eps_r·Ez² + Hx² + Hy²) in the radius-5 focal disk, summed over the
  fixed full 40-step window at steps 374–413 (expected arrival 394),
  reported raw and as the normalized focal dwell index
  (window sum / 40) / pre-reversal total true energy.
- **Width bracket.** Widths 40, 50, 60, 70, 80 (40 and 80 anchor to
  Run 3), both edges, both maps: primary case, then the same set for
  the shifted-loss and denominator-flip cases (transfer test).
- **Strip-position shift.** Primary case, width 60: strip centered
  vs shifted 20 cells toward either end of the edge, both edges,
  both maps — separating *how much* of the wavefront is sampled from
  *which part*.
- **No loss** was added (Linear: loss waits until the crossover is
  checked with a physical replay normalization — this run).

## Results — primary case width bracket (source (100,100), shift (0,0))

| Edge | Width | Map | Incident flux (fwd) | Inward replay energy (raw) | Source work (raw) | Focal sum, raw | Dwell index, raw | Focal sum, matched | Dwell index, matched |
|---|---|---|---|---|---|---|---|---|---|---|
| right | 40 | aperiodic | 0.2782 | 0.1981 | 0.7222 | 7.4992 | 0.0204 | 7.4992 | 0.0204 |
| right | 40 | periodic | 0.4957 | 0.3647 | 1.3038 | 20.6482 | 0.0551 | 11.2135 | 0.0299 |
| right | 50 | aperiodic | 0.4041 | 0.3460 | 1.1210 | 16.7168 | 0.0455 | 16.7168 | 0.0455 |
| right | 50 | periodic | 0.5163 | 0.3813 | 1.3613 | 21.8498 | 0.0583 | 19.8258 | 0.0529 |
| right | 60 | aperiodic | 0.5728 | 0.5966 | 1.6758 | 34.0668 | 0.0927 | 22.9721 | 0.0625 |
| right | 60 | periodic | 0.5432 | 0.4023 | 1.4336 | 23.5033 | 0.0627 | 23.5033 | 0.0627 |
| right | 70 | aperiodic | 0.6664 | 0.7100 | 1.9526 | 43.1787 | 0.1175 | 26.9025 | 0.0732 |
| right | 70 | periodic | 0.5945 | 0.4423 | 1.5716 | 26.7550 | 0.0714 | 26.7550 | 0.0714 |
| right | 80 | aperiodic | 0.7360 | 0.7565 | 2.1276 | 48.8443 | 0.1329 | 33.0352 | 0.0899 |
| right | 80 | periodic | 0.6721 | 0.5116 | 1.8015 | 32.3705 | 0.0863 | 32.3705 | 0.0863 |
| left | 40 | aperiodic | 0.2902 | 0.1966 | 0.7328 | 7.1567 | 0.0195 | 7.1567 | 0.0195 |
| left | 40 | periodic | 0.5142 | 0.3668 | 1.3205 | 19.8017 | 0.0528 | 10.6122 | 0.0283 |
| left | 50 | aperiodic | 0.4235 | 0.3369 | 1.1302 | 15.9041 | 0.0433 | 15.9041 | 0.0433 |
| left | 50 | periodic | 0.5357 | 0.3833 | 1.3788 | 20.9867 | 0.0560 | 18.4467 | 0.0492 |
| left | 60 | aperiodic | 0.5979 | 0.5767 | 1.6730 | 32.1096 | 0.0874 | 22.4926 | 0.0612 |
| left | 60 | periodic | 0.5640 | 0.4040 | 1.4527 | 22.6188 | 0.0603 | 22.6188 | 0.0603 |
| left | 70 | aperiodic | 0.6916 | 0.6833 | 1.9365 | 40.5123 | 0.1102 | 26.2792 | 0.0715 |
| left | 70 | periodic | 0.6182 | 0.4432 | 1.5929 | 25.8191 | 0.0689 | 25.8191 | 0.0689 |
| left | 80 | aperiodic | 0.7640 | 0.7295 | 2.1111 | 45.8046 | 0.1246 | 31.9588 | 0.0869 |
| left | 80 | periodic | 0.6999 | 0.5090 | 1.8206 | 31.2148 | 0.0832 | 31.2148 | 0.0832 |

Matched-energy winner (aperiodic/periodic focal-sum ratio), primary:
right edge — w40 0.669 (P), w50 0.843 (P), w60 0.977 (P), w70 1.006
(A), w80 1.021 (A); left edge — w40 0.674 (P), w50 0.862 (P), w60
0.994 (P), w70 1.018 (A), w80 1.024 (A).

## Results — transfer test

### Shifted-loss case (source (140,80), shift (17,11))

| Edge | Width | Map | Incident flux (fwd) | Inward replay energy (raw) | Source work (raw) | Focal sum, raw | Dwell index, raw | Focal sum, matched | Dwell index, matched |
|---|---|---|---|---|---|---|---|---|---|---|
| right | 40 | aperiodic | 0.3052 | 0.2731 | 0.9346 | 13.1902 | 0.1261 | 13.1902 | 0.1261 |
| right | 40 | periodic | 0.2836 | 0.3110 | 0.9553 | 14.6155 | 0.1350 | 12.8361 | 0.1185 |
| right | 50 | aperiodic | 0.3470 | 0.3149 | 1.0699 | 16.1372 | 0.1542 | 16.1372 | 0.1542 |
| right | 50 | periodic | 0.3378 | 0.4017 | 1.2154 | 20.0902 | 0.1855 | 15.7477 | 0.1454 |
| right | 60 | aperiodic | 0.3907 | 0.3544 | 1.2126 | 19.4460 | 0.1859 | 19.4460 | 0.1859 |
| right | 60 | periodic | 0.3745 | 0.4598 | 1.3830 | 23.9023 | 0.2207 | 18.4230 | 0.1701 |
| right | 70 | aperiodic | 0.4399 | 0.4041 | 1.3822 | 23.5493 | 0.2251 | 23.5493 | 0.2251 |
| right | 70 | periodic | 0.4426 | 0.5446 | 1.6384 | 29.6400 | 0.2737 | 21.9931 | 0.2031 |
| right | 80 | aperiodic | 0.4943 | 0.4747 | 1.6009 | 28.3998 | 0.2714 | 28.3998 | 0.2714 |
| right | 80 | periodic | 0.5438 | 0.6884 | 2.0561 | 39.8144 | 0.3676 | 27.4511 | 0.2535 |
| left | 40 | aperiodic | 0.1492 | 0.1432 | 0.4124 | 3.0474 | 0.0291 | 1.4970 | 0.0143 |
| left | 40 | periodic | 0.0740 | 0.0703 | 0.2018 | 0.7319 | 0.0068 | 0.7319 | 0.0068 |
| left | 50 | aperiodic | 0.1615 | 0.1555 | 0.4470 | 3.4961 | 0.0334 | 2.1636 | 0.0207 |
| left | 50 | periodic | 0.0973 | 0.0963 | 0.2688 | 1.2931 | 0.0119 | 1.2931 | 0.0119 |
| left | 60 | aperiodic | 0.1724 | 0.1688 | 0.4806 | 3.9490 | 0.0377 | 2.6151 | 0.0250 |
| left | 60 | periodic | 0.1186 | 0.1118 | 0.3202 | 1.8004 | 0.0166 | 1.8004 | 0.0166 |
| left | 70 | aperiodic | 0.1822 | 0.1817 | 0.5111 | 4.3599 | 0.0417 | 3.4022 | 0.0325 |
| left | 70 | periodic | 0.1532 | 0.1418 | 0.4191 | 3.0837 | 0.0285 | 3.0837 | 0.0285 |
| left | 80 | aperiodic | 0.1920 | 0.1939 | 0.5414 | 4.6906 | 0.0448 | 4.2930 | 0.0410 |
| left | 80 | periodic | 0.1818 | 0.1775 | 0.5246 | 4.5341 | 0.0419 | 4.5341 | 0.0419 |

Matched-energy winner: right edge — aperiodic at **every** width
(1.028 / 1.025 / 1.056 / 1.071 / 1.035), reversing the raw ranking
(periodic at every width). Left edge — aperiodic at widths 40–70
(2.045 / 1.673 / 1.453 / 1.103), periodic at width 80 (0.947).

### Denominator-flip case (source (70,130), shift (0,0))

| Edge | Width | Map | Incident flux (fwd) | Inward replay energy (raw) | Source work (raw) | Focal sum, raw | Dwell index, raw | Focal sum, matched | Dwell index, matched |
|---|---|---|---|---|---|---|---|---|---|---|
| right | 40 | aperiodic | 0.1119 | 0.0970 | 0.3317 | 1.6339 | 0.0159 | 1.6339 | 0.0159 |
| right | 40 | periodic | 0.1081 | 0.1088 | 0.3540 | 1.9901 | 0.0174 | 1.7737 | 0.0155 |
| right | 50 | aperiodic | 0.1357 | 0.1257 | 0.4059 | 2.4353 | 0.0237 | 2.4353 | 0.0237 |
| right | 50 | periodic | 0.1338 | 0.1341 | 0.4354 | 2.8836 | 0.0252 | 2.7031 | 0.0236 |
| right | 60 | aperiodic | 0.1500 | 0.1469 | 0.4515 | 2.9311 | 0.0285 | 2.9311 | 0.0285 |
| right | 60 | periodic | 0.1512 | 0.1506 | 0.4882 | 3.5380 | 0.0309 | 3.4509 | 0.0302 |
| right | 70 | aperiodic | 0.1633 | 0.1675 | 0.4950 | 3.4447 | 0.0335 | 3.3485 | 0.0326 |
| right | 70 | periodic | 0.1632 | 0.1628 | 0.5263 | 3.9293 | 0.0344 | 3.9293 | 0.0344 |
| right | 80 | aperiodic | 0.1819 | 0.1823 | 0.5458 | 4.1027 | 0.0399 | 3.8280 | 0.0372 |
| right | 80 | periodic | 0.1705 | 0.1701 | 0.5500 | 4.1592 | 0.0364 | 4.1592 | 0.0364 |
| left | 40 | aperiodic | 0.3115 | 0.2843 | 0.9624 | 12.6116 | 0.1226 | 6.4026 | 0.0623 |
| left | 40 | periodic | 0.1736 | 0.1443 | 0.5092 | 3.8468 | 0.0336 | 3.8468 | 0.0336 |
| left | 50 | aperiodic | 0.3419 | 0.3254 | 1.0730 | 14.8876 | 0.1448 | 9.3450 | 0.0909 |
| left | 50 | periodic | 0.2380 | 0.2043 | 0.7080 | 6.8293 | 0.0597 | 6.8293 | 0.0597 |
| left | 60 | aperiodic | 0.3692 | 0.3695 | 1.1722 | 17.0449 | 0.1657 | 12.5092 | 0.1216 |
| left | 60 | periodic | 0.2940 | 0.2711 | 0.9185 | 10.3489 | 0.0905 | 10.3489 | 0.0905 |
| left | 70 | aperiodic | 0.3975 | 0.4138 | 1.2681 | 19.1834 | 0.1865 | 15.6407 | 0.1521 |
| left | 70 | periodic | 0.3382 | 0.3374 | 1.1177 | 14.1895 | 0.1241 | 14.1895 | 0.1241 |
| left | 80 | aperiodic | 0.4294 | 0.4407 | 1.3570 | 21.1245 | 0.2054 | 18.9027 | 0.1838 |
| left | 80 | periodic | 0.3775 | 0.3944 | 1.2950 | 17.9569 | 0.1570 | 17.9569 | 0.1570 |

Matched-energy winner: right edge — periodic at **every** width
(0.921 / 0.901 / 0.849 / 0.852 / 0.920); left edge — aperiodic at
**every** width (1.664 / 1.368 / 1.209 / 1.102 / 1.053). No width
crossover on either edge: the winner is set by case and edge, not
by width.

## Results — strip-position shift (primary case, width 60)

| Edge | Offset | Map | Incident flux | Inward replay energy (raw) | Focal sum, raw | Focal sum, matched |
|---|---|---|---|---|---|---|
| right | −20 | aperiodic | 0.4828 | 0.4759 | 25.2660 | 25.2660 |
| right | −20 | periodic | 0.6070 | 0.4788 | 29.4911 | 29.3113 |
| right | +0 | aperiodic | 0.5728 | 0.5966 | 34.0668 | 22.9721 |
| right | +0 | periodic | 0.5432 | 0.4023 | 23.5033 | 23.5033 |
| right | +20 | aperiodic | 0.4844 | 0.4744 | 24.9501 | 24.9501 |
| right | +20 | periodic | 0.6071 | 0.4783 | 29.4984 | 29.2582 |
| left | −20 | aperiodic | 0.5008 | 0.4595 | 23.5602 | 23.5602 |
| left | −20 | periodic | 0.6312 | 0.4738 | 28.1931 | 27.3414 |
| left | +0 | aperiodic | 0.5979 | 0.5767 | 32.1096 | 22.4926 |
| left | +0 | periodic | 0.5640 | 0.4040 | 22.6188 | 22.6188 |
| left | +20 | aperiodic | 0.5025 | 0.4577 | 23.2974 | 23.2974 |
| left | +20 | periodic | 0.6310 | 0.4733 | 28.1452 | 27.2175 |

Centered, the raw winner is the aperiodic map on both edges; shifted
±20 cells, the raw winner is the periodic map on both edges — and at
matched inward energy the periodic map wins at **all three**
positions on both edges (centered only narrowly, 0.977 / 0.994;
shifted by 1.16–1.17). The incident flux flips with position too:
centered slightly favors the aperiodic map (ratio 1.05), shifted
favors the periodic map (0.80). One caveat: the source sits at the
grid center, so the centered strip is the symmetric placement; the
position sensitivity may partly be source symmetry rather than a
general property of off-center strips.

## Focal trace (primary case, right edge, raw replay)

`run4-focal-trace.png` plots the full focal-disk energy series for
widths 40 / 60 / 80, both maps. All six traces peak at **step 395**
(expected arrival 394), with 23–24 steps above half maximum, lying
entirely inside the fixed window (steps 374–413); the largest
out-of-window value anywhere in the second half is under 10% of the
corresponding peak. In other words, the window
contains the main arrival and its full above-half-max interval in
all six traces — though that does not by itself establish that the
window captures all late energy.

## Honest conclusion

- **The measurement fix changes the Run 3 story, again.** Run 3's
  headline ratio — refocusing per unit of "replay energy", 1.42 at
  width 80 in the primary case — was per unit of *squared drive
  norm*. Per unit of inward Poynting energy actually delivered into
  the domain, the primary-case width-80 ratio is **1.02**, not 1.42.
  The three candidate denominators give three different answers at
  that configuration (per incident flux 1.38, per source work 1.28,
  per inward flux 1.02); Linear's chosen normalization — matched
  inward replay energy — is the one used for the verdicts below.
- **Primary case: the width reversal survives at matched inward
  energy, but the crossover moves and the margins collapse — and the
  crossover is observed, not robust.** Raw
  replay crosses between widths 50 and 60 on both edges, as Run 3
  implied. At matched inward energy the periodic map still wins at
  widths 40 and 50 (ratios 0.67–0.86 — a solid lead) and now also
  edges width 60 (0.977 / 0.994); the aperiodic map leads only at
  widths 70 and 80, and only by 1.006–1.024. Most of the raw
  wide-width aperiodic lead was an energy-delivery effect: at width
  80 its replay delivers 1.43–1.48× more inward energy than the
  periodic replay through the same strip, while its incident-flux
  advantage in the forward pass is only ~1.10×. Per unit of
  delivered inward energy, the two lattices refocus within ~2% of
  each other at widths 60–80 in this case.
- **The primary bracket does not transfer.** In the shifted-loss
  case, the near edge's raw periodic win at every width reverses at
  matched energy (aperiodic 1.03–1.07 at all widths): that raw win
  was entirely an inward-energy delivery effect. The far edge is
  aperiodic at matched energy for widths 40–70 but periodic at 80
  (0.947). In the denominator-flip case there is no width crossover
  at all at matched energy — periodic wins every width on the right
  edge, aperiodic wins every width on the left edge. Outside the
  primary case, the winner is set by case and edge, not by width.
- **At fixed width, strip position can matter more than width.**
  Shifting the width-60 strip 20 cells along the edge flips the raw
  winner on both edges and flips the incident-flux ranking with it.
  *How much* of the wavefront is sampled and *which part* are not
  separable variables in this sandbox at this width.
- **What survives Runs 3–4:** the raw-replay rankings themselves;
  the periodic map's narrow-aperture win in the primary case (now
  shown to hold at matched physical energy, widths 40–50, and
  narrowly at 60); and the fact that at wide apertures the aperiodic
  strip delivers substantially more inward energy for a similar
  incident flux. **What does not survive:** a large
  refocusing-per-unit-energy advantage for the aperiodic lattice.
  At matched inward replay energy the primary-case difference at
  widths 70–80 is ~2%, the shifted case mildly favors the aperiodic
  map per unit energy on the near edge (reversing its raw ranking
  there), and the flip case splits by edge at every width.
  Some per-unit-energy differences are substantial — the primary
  width-40 matched ratio is 0.67 and the flip-case left-edge ratio
  reaches 1.66; it is specifically the primary wide-width aperiodic
  advantage that shrinks to 0.6–2.4% (matched ratios 1.006–1.024)
  after matching inward energy. What Run 4 supports, in Linear's
  exact wording from his Run 4 review: "In the primary case,
  periodic replay has the clearest advantage per unit inward energy
  at widths 40–50. The measured ordering reverses between widths 60
  and 70 on both edges, but the wide-width aperiodic lead is small
  and the crossover does not transfer across cases. The large Run 3
  advantage does not survive inward-energy normalization."
- **Still unproven / unchanged caveats:** the strip remains an
  idealized Ez-only soft source with an implicit power supply (the
  source work), no one-way emission and no calibrated reflectivity;
  the medium is still lossless and 2D; loss has not yet been added
  (per Linear's ordering, uniform absorption is next, now that the
  crossover has been checked with a physical normalization).

Total compute time: 36 s.
