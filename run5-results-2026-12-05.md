# AWR-PCO Run 5 — Delivery Isolation, Sensitivity, Loss (Dec 5, 2026)

Code: `awr_pco_run5.py`. Numerics identical to Run 4 (the solver
code is copied from `awr_pco_run4.py`; the only solver change is an
optional uniform-loss multiplier on Ez, which is exactly 1.0 at
loss = 0). Before any new test ran, a verification run replicated
Run 4's width-80 primary matched-energy numbers exactly: right edge
— aperiodic raw inward energy 0.7565, matched focal sum 33.0352;
periodic 0.5116 / 32.3705; left edge matched sums 31.9588 /
31.2148. Fill fractions: aperiodic 0.2441, periodic 0.2441
(matched).

## Why this run exists

Linear's Run 4 review kept Run 4's conclusion with narrowed claims
and set three follow-ups, which are this run's three threads:

- **(A) Delivery isolation.** Run 4's largest unexplained number
  was a delivery effect: at width 80 in the primary case the
  aperiodic replay delivers 1.43–1.48× more inward Poynting energy
  through the same strip than the periodic replay, on only a
  ~1.10× incident-flux advantage. Linear: that ratio is a result
  for the *lattice plus replay source* at the chosen measurement
  face — it does not by itself separate better coupling, less
  reflected energy crossing back out, or different work done by
  the soft source. Thread A separates what can be separated.
- **(B) Sensitivity.** Before the primary wide-width aperiodic
  lead at matched energy (0.6–2.4%, ratios 1.006–1.024) is treated
  as resolved, check it against moving the flux face by one cell
  and against grid refinement. Thread B does both.
- **(C) Loss.** With the crossover now checked under a physical
  normalization, Linear's ordering reaches loss: start with
  uniform absorption, identical in both maps and both passes, in
  a small discriminating sweep. Thread C runs it.

## Thread A — delivery isolation (primary, width 80, centered)

Method additions, in plain words:

- **Sign-separated flux.** At the measurement face (one cell
  inside the strip, as in Run 4), the per-row Poynting flux is
  split by sign at every step into an inward-directed part and an
  outward-directed part, then summed. This is sign separation of
  the net flux the grid supports — it is *not* a decomposition
  into incident and reflected waves, which this grid does not
  provide. The two parts sum (inward part − outward part) to Run
  4's net inward energy, which they reproduce exactly.
- **Source work per step** is logged on the same time basis as
  the fluxes (Run 4 logged only the total).
- **Energy balance over a control volume.** The control volume
  is the slab between the strip face and a second face 20 cells
  deeper into the domain, spanning the strip rows. Over the
  replay it reports: source work done inside the slab, the change
  in stored energy in the slab (final − initial; the replay starts
  from zero fields), the net flux leaving the slab (through the
  deep face toward the domain, back out through the strip's outer
  face, and sideways out of the slab segment through its two row
  boundaries), and the residual (work − stored − net out).
  Stored energy uses the same same-index cell-sum convention as
  the run's true-energy measure, restricted to the slab. Discrete
  bookkeeping on a staggered grid is not expected to close
  exactly, and it does not; the residual is reported, not hidden.
- **Prescribed-incident control (hard drive).** The replay is
  rerun with the strip cells' Ez *overwritten* with the
  prescribed time-reversed recorded values at the start of every
  step, instead of soft-added. The field updates then evolve
  those cells within the step, so the drive is prescribed at the
  step boundary, not held constant throughout the step; and
  unlike the soft source it cannot be pushed around by the
  returning field. Its limit: an overwrite drive is an ideal
  Dirichlet-style source, no more physical than the soft source —
  it is a control on replay-dependence, not a model of a device.
  Source work is not reported for the hard drive: the discrete
  work of an overwrite is not defined the way the soft source's
  is, so only fluxes and focal sums are compared.

| Edge | Map | Incident flux (fwd) | Soft inward, net | — inward part | — outward part | Outer-face outward | Source work | Focal sum, soft | Hard inward, net | Focal sum, hard |
|---|---|---|---|---|---|---|---|---|---|---|
| right | aperiodic | 0.7360 | 0.7565 | 0.7761 | 0.0196 | 0.7552 | 2.1276 | 48.8443 | 0.4460 | 29.5435 |
| right | periodic | 0.6721 | 0.5116 | 0.5173 | 0.0057 | 0.4957 | 1.8015 | 32.3705 | 0.3703 | 24.3136 |
| left | aperiodic | 0.7640 | 0.7295 | 0.7482 | 0.0187 | 0.6538 | 2.1111 | 45.8046 | 0.4460 | 28.6033 |
| left | periodic | 0.6999 | 0.5090 | 0.5140 | 0.0050 | 0.4442 | 1.8206 | 31.2148 | 0.3797 | 23.8989 |

Ratios (aperiodic / periodic): incident flux 1.095 (right) / 1.092
(left); soft inward energy 1.479 / 1.433; source work 1.181 /
1.160; **hard-drive inward energy 1.205 / 1.175**.

Energy balance over the control-volume slab (soft replay):

| Edge | Map | Source work | Stored (final) | Out, deep face | Out, outer face | Out, sides | Residual | Residual, % of work |
|---|---|---|---|---|---|---|---|---|
| right | aperiodic | 2.1276 | 0.0003 | 1.2759 | 0.7552 | 0.0145 | 0.0817 | +3.84% |
| right | periodic | 1.8015 | 0.0082 | 0.9138 | 0.4957 | 0.0197 | 0.3640 | +20.21% |
| left | aperiodic | 2.1111 | 0.0002 | 1.2141 | 0.6538 | 0.0128 | 0.2302 | +10.91% |
| left | periodic | 1.8206 | 0.0083 | 0.8901 | 0.4442 | 0.0192 | 0.4587 | +25.19% |

The source-work and inward-flux series peak at essentially the
same steps (work peaks at steps 201–209 across the four runs, the
inward-part flux within a step or two of the same), as expected:
the drive is the time-reversed recording, so the source works
hardest exactly when the replayed wavefront is strongest at the
strip.

### Thread A — honest reading

- **Back-crossing does not explain the delivery advantage.** The
  outward-directed part at the inner face is small for both maps,
  and in absolute terms it is *larger* for the aperiodic map
  (0.0196 vs 0.0057 right; 0.0187 vs 0.0050 left). The aperiodic
  replay sends more energy back across the inner face, not less —
  and still nets 1.43–1.48× more inward. Of Linear's three
  candidate explanations, 'less reflected energy crossing back
  out' is the one the data argues against — precisely: the
  result rules out less outward flux *at that face* as the
  explanation; it says nothing about reflection elsewhere in
  the domain.
- **The soft source does more work in the aperiodic case**
  (ratio 1.16–1.18), and per unit of source work the aperiodic
  replay still delivers more inward flux (inward ratio
  1.43–1.48 against a work ratio of 1.16–1.18). Work and
  delivery are both larger; neither reduces to the other.
- **Under the prescribed (hard) drive, the delivery advantage
  shrinks but does not vanish.** The inward ratio falls from
  1.479 / 1.433 (soft) to 1.205 / 1.175 (hard): as a
  description of the measurements, the hard drive retains about
  40% of the measured excess above parity — and prescribing the
  drive also lowers absolute delivery for both maps (hard-drive
  inward energies, 0.4460 / 0.3703 right, are well below the
  soft-drive values). That retention is a description, not an
  attribution: changing the drive changes the excitation. In
  Linear's words: "The inward-energy advantage shrank under
  prescribed drive but did not disappear, consistent with a
  coupling contribution. The energy balance did not close, so
  we do not assign fractions to lattice coupling and replay."
  Neither clean verdict is available, and this run does not
  manufacture one.
- **The energy balance does not close, and closes worse for the
  periodic map.** Residuals (unaccounted sink, as a percentage of
  source work): aperiodic +3.84% (right) / +10.91% (left);
  periodic +20.21% / +25.19%. The residual is positive in all
  four runs — this bookkeeping convention (same-index stored
  energy, face fluxes sampled once per step) systematically
  under-accounts outflows or over-accounts work on a staggered
  grid, by an amount that depends on the field structure. Two
  consequences, stated plainly: the balance check cannot certify
  the delivery numbers to better than ~10–25%, and because the
  residual is map-dependent, it also cannot be used to argue the
  delivery difference away — the imbalance is *larger* for the
  map that delivers *less*.

## Thread B — sensitivity of the wide-width lead

### B(i). Flux face moved one cell (primary, widths 70 and 80)

The matched-energy comparison is rerun with the measurement face
one cell shallower (at the strip column's outer face position)
and one cell deeper, all else identical. Matched focal-sum ratios
(aperiodic / periodic):

| Width | Edge | Shallower face | Standard face (Run 4) | Deeper face |
|---|---|---|---|---|
| 70 | right | 0.9828 | 1.006 | 1.0977 |
| 70 | left | 0.9888 | 1.018 | 1.0975 |
| 80 | right | 0.9905 | 1.021 | 1.0961 |
| 80 | left | 0.9971 | 1.024 | 1.0905 |

### B(ii). Grid refinement to 300×300 (primary, widths 70 and 80)

Same physical setup at 300×300: 630 steps, pulse duration, center
and width scaled ×1.5 (frequency scaled to the same physical
pulse), border 27 cells, strip widths 105 / 120 cells (the same
physical widths), focal window 60 steps centered on the expected
arrival (focal peaks observed at steps 593–594, expected 592 —
inside the window). Matched focal-sum ratios (aperiodic /
periodic), with the 200×200 values alongside:

| Width | Edge | 200×200 (Run 4) | 300×300 (Run 5) |
|---|---|---|---|
| 70 | right | 1.006 | 0.9822 |
| 70 | left | 1.018 | 0.9982 |
| 80 | right | 1.021 | 1.0037 |
| 80 | left | 1.024 | 1.0142 |

### Thread B — honest reading

**The 0.6–2.4% lead does not survive the sensitivity checks.**
Moving the measurement face one cell shallower *reverses* the
winner at both widths on both edges (ratios 0.983–0.999, periodic
narrowly ahead); one cell deeper it *grows* the aperiodic lead
to 1.090–1.098. The lead exists at the standard face and is a
property of that measurement choice as much as of the fields.
Under grid refinement the picture also moves: at width 70 the
winner flips to the periodic map (0.982 / 0.998), at width 80
the aperiodic lead roughly halves (1.004 / 1.014), and the
crossover that sat between widths 60 and 70 at 200×200 sits
between 70 and 80 at 300×300. Width 80 retains its sign under
grid refinement — both edges, both resolutions — but *not*
under the shallower-face check, which flips both widths on
both edges. The wide-width lead and the crossover location are
therefore unresolved observations tied to this grid and this
measurement face — not resolved claims, and not a regime
boundary. A ~1–2% effect whose size, and at width 70 whose
sign, are not stable under the perturbations Linear named
should not be quoted as a resolved 0.6–2.4% advantage.

## Thread C — uniform-absorption loss sweep

**Loss model.** Each step, right after the Ez update, Ez is
multiplied by (1 − g) uniformly over the whole grid — a
conductivity-style loss acting on the electric field. The sponge
border damping is unchanged and additional. The same g is used
in both maps and in both passes (forward and replay).

**Calibration.** In an empty grid (ε = 1 everywhere), the Run 1
pulse is emitted at (100,100) and the time-integrated true energy
in a radius-5 probe disk 81 cells away — the primary case's
strip-to-focus distance — is measured over steps 50–200, with
and without loss. Attenuation = 1 − (integral with loss) /
(integral without loss); the no-loss integral is 0.9015. Scanning g:

| g | Attenuation |
|---|---|
| 0.0005 | 8.07% |
| 0.0010 | 15.50% |
| 0.0015 | 22.33% |
| 0.0020 | 28.61% |
| 0.0025 | 34.39% |
| 0.0030 | 39.70% |

Interpolating: **g = 0.000630 gives 10.06%** attenuation (target 10%) and **g = 0.002120 gives 30.04%** (target 30%). These two coefficients, plus g = 0, are the sweep's
three levels. Level 0 is an anchor: it reproduces Run 4's matched
ratios exactly (primary 0.669 / 0.674 at width 40 through 1.021 /
1.024 at width 80; flip case at width 60, 0.849 right / 1.209
left). At every level the inward replay energy is re-matched
independently before focal dwell is compared (rescale checks
again matched their targets to within ±0.001% — a check on the
target matching, not an uncertainty bound).

### Raw delivery under loss (kept separate from matched focusing)

Incident flux (forward), raw inward replay energy, and raw focal
sum, by level. Level attenuations: L0 = 0%, L1 = 10.1%, L2 = 30.0%.

| Level | Case | Edge | Width | Map | Incident flux | Inward (raw) | Source work (raw) | Focal sum (raw) |
|---|---|---|---|---|---|---|---|---|
| L0 | primary | right | 40 | aperiodic | 0.2782 | 0.1981 | 0.7222 | 7.4992 |
| L0 | primary | right | 40 | periodic | 0.4957 | 0.3647 | 1.3038 | 20.6482 |
| L0 | primary | left | 40 | aperiodic | 0.2902 | 0.1966 | 0.7328 | 7.1567 |
| L0 | primary | left | 40 | periodic | 0.5142 | 0.3668 | 1.3205 | 19.8017 |
| L0 | primary | right | 60 | aperiodic | 0.5728 | 0.5966 | 1.6758 | 34.0668 |
| L0 | primary | right | 60 | periodic | 0.5432 | 0.4023 | 1.4336 | 23.5033 |
| L0 | primary | left | 60 | aperiodic | 0.5979 | 0.5767 | 1.6730 | 32.1096 |
| L0 | primary | left | 60 | periodic | 0.5640 | 0.4040 | 1.4527 | 22.6188 |
| L0 | primary | right | 70 | aperiodic | 0.6664 | 0.7100 | 1.9526 | 43.1787 |
| L0 | primary | right | 70 | periodic | 0.5945 | 0.4423 | 1.5716 | 26.7550 |
| L0 | primary | left | 70 | aperiodic | 0.6916 | 0.6833 | 1.9365 | 40.5123 |
| L0 | primary | left | 70 | periodic | 0.6182 | 0.4432 | 1.5929 | 25.8191 |
| L0 | primary | right | 80 | aperiodic | 0.7360 | 0.7565 | 2.1276 | 48.8443 |
| L0 | primary | right | 80 | periodic | 0.6721 | 0.5116 | 1.8015 | 32.3705 |
| L0 | primary | left | 80 | aperiodic | 0.7640 | 0.7295 | 2.1111 | 45.8046 |
| L0 | primary | left | 80 | periodic | 0.6999 | 0.5090 | 1.8206 | 31.2148 |
| L0 | denominator-flip | right | 60 | aperiodic | 0.1500 | 0.1469 | 0.4515 | 2.9311 |
| L0 | denominator-flip | right | 60 | periodic | 0.1512 | 0.1506 | 0.4882 | 3.5380 |
| L0 | denominator-flip | left | 60 | aperiodic | 0.3692 | 0.3695 | 1.1722 | 17.0449 |
| L0 | denominator-flip | left | 60 | periodic | 0.2940 | 0.2711 | 0.9185 | 10.3489 |
| L1 | primary | right | 40 | aperiodic | 0.2478 | 0.1761 | 0.6420 | 5.9452 |
| L1 | primary | right | 40 | periodic | 0.4405 | 0.3233 | 1.1565 | 16.2608 |
| L1 | primary | left | 40 | aperiodic | 0.2581 | 0.1745 | 0.6505 | 5.6533 |
| L1 | primary | left | 40 | periodic | 0.4563 | 0.3247 | 1.1697 | 15.5397 |
| L1 | primary | right | 60 | aperiodic | 0.5090 | 0.5289 | 1.4859 | 26.8512 |
| L1 | primary | right | 60 | periodic | 0.4827 | 0.3564 | 1.2711 | 18.5145 |
| L1 | primary | left | 60 | aperiodic | 0.5305 | 0.5106 | 1.4814 | 25.2191 |
| L1 | primary | left | 60 | periodic | 0.5005 | 0.3575 | 1.2862 | 17.7573 |
| L1 | primary | right | 70 | aperiodic | 0.5919 | 0.6294 | 1.7305 | 34.0125 |
| L1 | primary | right | 70 | periodic | 0.5282 | 0.3918 | 1.3932 | 21.0762 |
| L1 | primary | left | 70 | aperiodic | 0.6134 | 0.6052 | 1.7141 | 31.8019 |
| L1 | primary | left | 70 | periodic | 0.5485 | 0.3921 | 1.4102 | 20.2704 |
| L1 | primary | right | 80 | aperiodic | 0.6533 | 0.6704 | 1.8849 | 38.4543 |
| L1 | primary | right | 80 | periodic | 0.5968 | 0.4529 | 1.5963 | 25.4877 |
| L1 | primary | left | 80 | aperiodic | 0.6773 | 0.6458 | 1.8679 | 35.9376 |
| L1 | primary | left | 80 | periodic | 0.6207 | 0.4501 | 1.6111 | 24.4954 |
| L1 | denominator-flip | right | 60 | aperiodic | 0.1278 | 0.1244 | 0.3829 | 2.1335 |
| L1 | denominator-flip | right | 60 | periodic | 0.1289 | 0.1277 | 0.4144 | 2.5711 |
| L1 | denominator-flip | left | 60 | aperiodic | 0.3405 | 0.3393 | 1.0775 | 14.4609 |
| L1 | denominator-flip | left | 60 | periodic | 0.2714 | 0.2488 | 0.8440 | 8.8077 |
| L2 | primary | right | 40 | aperiodic | 0.1885 | 0.1333 | 0.4862 | 3.4295 |
| L2 | primary | right | 40 | periodic | 0.3331 | 0.2431 | 0.8708 | 9.2341 |
| L2 | primary | left | 40 | aperiodic | 0.1957 | 0.1317 | 0.4908 | 3.2336 |
| L2 | primary | left | 40 | periodic | 0.3438 | 0.2434 | 0.8777 | 8.7519 |
| L2 | primary | right | 60 | aperiodic | 0.3848 | 0.3975 | 1.1179 | 15.2789 |
| L2 | primary | right | 60 | periodic | 0.3650 | 0.2676 | 0.9562 | 10.5214 |
| L2 | primary | left | 60 | aperiodic | 0.3998 | 0.3827 | 1.1110 | 14.2305 |
| L2 | primary | left | 60 | periodic | 0.3772 | 0.2677 | 0.9645 | 10.0103 |
| L2 | primary | right | 70 | aperiodic | 0.4469 | 0.4732 | 1.3006 | 19.3260 |
| L2 | primary | right | 70 | periodic | 0.3992 | 0.2940 | 1.0476 | 11.9777 |
| L2 | primary | left | 70 | aperiodic | 0.4618 | 0.4538 | 1.2844 | 17.9225 |
| L2 | primary | left | 70 | periodic | 0.4132 | 0.2935 | 1.0571 | 11.4281 |
| L2 | primary | right | 80 | aperiodic | 0.4928 | 0.5037 | 1.4154 | 21.8217 |
| L2 | primary | right | 80 | periodic | 0.4507 | 0.3396 | 1.1993 | 14.4687 |
| L2 | primary | left | 80 | aperiodic | 0.5093 | 0.4839 | 1.3983 | 20.2284 |
| L2 | primary | left | 80 | periodic | 0.4671 | 0.3366 | 1.2066 | 13.7952 |
| L2 | denominator-flip | right | 60 | aperiodic | 0.0876 | 0.0839 | 0.2596 | 1.0064 |
| L2 | denominator-flip | right | 60 | periodic | 0.0883 | 0.0863 | 0.2812 | 1.2075 |
| L2 | denominator-flip | left | 60 | aperiodic | 0.2812 | 0.2774 | 0.8832 | 9.8000 |
| L2 | denominator-flip | left | 60 | periodic | 0.2247 | 0.2031 | 0.6916 | 6.0211 |

### Matched-energy focal dwell under loss

| Level | Case | Edge | Width | Map | Focal sum (matched) | Dwell index (matched) | Ratio A/P |
|---|---|---|---|---|---|---|---|
| L0 | primary | right | 40 | aperiodic | 7.4992 | 0.0204 | 0.6688 |
| L0 | primary | right | 40 | periodic | 11.2135 | 0.0299 |  |
| L0 | primary | left | 40 | aperiodic | 7.1567 | 0.0195 | 0.6744 |
| L0 | primary | left | 40 | periodic | 10.6122 | 0.0283 |  |
| L0 | primary | right | 60 | aperiodic | 22.9721 | 0.0625 | 0.9774 |
| L0 | primary | right | 60 | periodic | 23.5033 | 0.0627 |  |
| L0 | primary | left | 60 | aperiodic | 22.4926 | 0.0612 | 0.9944 |
| L0 | primary | left | 60 | periodic | 22.6188 | 0.0603 |  |
| L0 | primary | right | 70 | aperiodic | 26.9025 | 0.0732 | 1.0055 |
| L0 | primary | right | 70 | periodic | 26.7550 | 0.0714 |  |
| L0 | primary | left | 70 | aperiodic | 26.2792 | 0.0715 | 1.0178 |
| L0 | primary | left | 70 | periodic | 25.8191 | 0.0689 |  |
| L0 | primary | right | 80 | aperiodic | 33.0352 | 0.0899 | 1.0205 |
| L0 | primary | right | 80 | periodic | 32.3705 | 0.0863 |  |
| L0 | primary | left | 80 | aperiodic | 31.9588 | 0.0869 | 1.0238 |
| L0 | primary | left | 80 | periodic | 31.2148 | 0.0832 |  |
| L0 | denominator-flip | right | 60 | aperiodic | 2.9311 | 0.0285 | 0.8494 |
| L0 | denominator-flip | right | 60 | periodic | 3.4509 | 0.0302 |  |
| L0 | denominator-flip | left | 60 | aperiodic | 12.5092 | 0.1216 | 1.2087 |
| L0 | denominator-flip | left | 60 | periodic | 10.3489 | 0.0905 |  |
| L1 | primary | right | 40 | aperiodic | 5.9452 | 0.0181 | 0.6713 |
| L1 | primary | right | 40 | periodic | 8.8557 | 0.0265 |  |
| L1 | primary | left | 40 | aperiodic | 5.6533 | 0.0172 | 0.6769 |
| L1 | primary | left | 40 | periodic | 8.3514 | 0.0250 |  |
| L1 | primary | right | 60 | aperiodic | 18.0964 | 0.0552 | 0.9774 |
| L1 | primary | right | 60 | periodic | 18.5145 | 0.0554 |  |
| L1 | primary | left | 60 | aperiodic | 17.6577 | 0.0539 | 0.9944 |
| L1 | primary | left | 60 | periodic | 17.7573 | 0.0531 |  |
| L1 | primary | right | 70 | aperiodic | 21.1702 | 0.0646 | 1.0045 |
| L1 | primary | right | 70 | periodic | 21.0762 | 0.0630 |  |
| L1 | primary | left | 70 | aperiodic | 20.6074 | 0.0629 | 1.0166 |
| L1 | primary | left | 70 | periodic | 20.2704 | 0.0606 |  |
| L1 | primary | right | 80 | aperiodic | 25.9788 | 0.0793 | 1.0193 |
| L1 | primary | right | 80 | periodic | 25.4877 | 0.0762 |  |
| L1 | primary | left | 80 | aperiodic | 25.0475 | 0.0764 | 1.0225 |
| L1 | primary | left | 80 | periodic | 24.4954 | 0.0733 |  |
| L1 | denominator-flip | right | 60 | aperiodic | 2.1335 | 0.0233 | 0.8519 |
| L1 | denominator-flip | right | 60 | periodic | 2.5044 | 0.0246 |  |
| L1 | denominator-flip | left | 60 | aperiodic | 10.6034 | 0.1157 | 1.2039 |
| L1 | denominator-flip | left | 60 | periodic | 8.8077 | 0.0864 |  |
| L2 | primary | right | 40 | aperiodic | 3.4295 | 0.0137 | 0.6773 |
| L2 | primary | right | 40 | periodic | 5.0635 | 0.0199 |  |
| L2 | primary | left | 40 | aperiodic | 3.2336 | 0.0129 | 0.6827 |
| L2 | primary | left | 40 | periodic | 4.7361 | 0.0186 |  |
| L2 | primary | right | 60 | aperiodic | 10.2871 | 0.0412 | 0.9777 |
| L2 | primary | right | 60 | periodic | 10.5214 | 0.0413 |  |
| L2 | primary | left | 60 | aperiodic | 9.9558 | 0.0398 | 0.9946 |
| L2 | primary | left | 60 | periodic | 10.0103 | 0.0393 |  |
| L2 | primary | right | 70 | aperiodic | 12.0072 | 0.0480 | 1.0025 |
| L2 | primary | right | 70 | periodic | 11.9777 | 0.0470 |  |
| L2 | primary | left | 70 | aperiodic | 11.5916 | 0.0464 | 1.0143 |
| L2 | primary | left | 70 | periodic | 11.4281 | 0.0449 |  |
| L2 | primary | right | 80 | aperiodic | 14.7118 | 0.0589 | 1.0168 |
| L2 | primary | right | 80 | periodic | 14.4687 | 0.0568 |  |
| L2 | primary | left | 80 | aperiodic | 14.0713 | 0.0563 | 1.0200 |
| L2 | primary | left | 80 | periodic | 13.7952 | 0.0541 |  |
| L2 | denominator-flip | right | 60 | aperiodic | 1.0064 | 0.0144 | 0.8577 |
| L2 | denominator-flip | right | 60 | periodic | 1.1733 | 0.0151 |  |
| L2 | denominator-flip | left | 60 | aperiodic | 7.1760 | 0.1029 | 1.1918 |
| L2 | denominator-flip | left | 60 | periodic | 6.0211 | 0.0776 |  |

### Thread C — honest reading

**Uniform absorption at these levels changes how much energy
arrives, not which map wins.** Raw delivery falls steeply and
nearly proportionally in both maps — e.g. primary, right edge,
width 80, aperiodic raw inward energy 0.7565 → 0.6704 → 0.5037
across L0 → L1 → L2, periodic 0.5116 → 0.4529 → 0.3396 — so the
raw delivery ratio there barely moves (1.479 → 1.480 → 1.483).
At matched inward energy, **no ranking changes at any
configuration**: the periodic map keeps widths 40–60 in the
primary case and the flip case's right edge; the aperiodic map
keeps primary widths 70–80 and the flip case's left edge. Every
matched ratio drifts slightly toward parity as loss rises (the
largest move is the flip case's left edge, 1.209 → 1.192; the
primary width-80 ratios move 1.021 → 1.017 and 1.024 → 1.020),
but no drift exceeds 0.017 and none crosses 1. Within this
sandbox, uniform absorption did not change the rankings at the
tested levels and configurations — and unchanged rankings do
not by themselves make the near-parity rankings reliable. That
is a statement about *uniform* loss only: loss tied to the lattice pattern (e.g.
preferential absorption in the high-ε regions) is a different
test and remains unrun, as does any loss in the whole-grid mode.

## Honest conclusion — Run 5

- **Delivery (Thread A):** the aperiodic replay's delivery
  advantage at width 80 is real as measured, but it is a property
  of lattice *plus* replay source. Sign separation rules out the
  'less energy crossing back out' explanation (the aperiodic
  map's back-crossing is larger, not smaller); the soft source
  also does 16–18% more work in the aperiodic case. Under a
  prescribed drive the inward-energy ratio falls from 1.43–1.48
  to 1.17–1.20 — as a description of the measurements, the hard
  drive retains about 40% of the measured excess above parity.
  The inward-energy advantage shrank under prescribed drive but
  did not disappear, consistent with a coupling contribution.
  The energy balance did not close, so we do not assign
  fractions to lattice coupling and replay. The control-volume
  residuals (+4% to +25% of source work, worse for the periodic
  map) are why no stronger statement is supported.
- **Sensitivity (Thread B):** the primary wide-width
  matched-energy lead (0.6–2.4% at the standard face, 200×200)
  is **not resolved**. One cell of face movement flips or
  quadruples it; grid refinement flips the width-70 sign and
  halves the width-80 lead, moving the observed crossover from
  between widths 60–70 to between 70–80. The wide-width lead
  and the crossover location are unresolved observations tied
  to the grid and the measurement face — not resolved claims,
  and not a regime boundary. (Width 80 retains its sign under
  grid refinement, but not under the shallower-face check.)
- **Loss (Thread C):** uniform absorption calibrated to 10% and
  30% attenuation over the strip-to-focus distance attenuates
  both maps nearly proportionally: uniform absorption did not
  change the rankings at the tested levels and configurations,
  and matched ratios drift ≤0.017, always toward parity.
  Unchanged rankings do not by themselves make the near-parity
  rankings reliable.
- **Still unproven / unchanged caveats:** the strip remains an
  idealized Ez-only source (soft, or in Thread A an ideal
  overwrite drive) with an implicit power supply, no one-way
  emission and no calibrated reflectivity; the medium is still
  2D; the loss tested is uniform only; and the flux decomposition
  is sign separation at a face, not a true incident/reflected
  wave decomposition. Nothing in Run 5 revives a large
  refocusing-per-unit-energy claim — Run 4's correction of that
  claim stands, and Thread B weakens even its small residue.

Total compute time: 60 s.
