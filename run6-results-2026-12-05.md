# AWR-PCO Run 6 — Accounting Audit, Then Inclusion-Only Loss (Dec 5, 2026)

Code: `awr_pco_run6.py`. Numerics identical to Runs 5/4 (the
solver code is copied from `awr_pco_run5.py`; the only solver
change is that the loss multiplier can be restricted to the
high-ε inclusion cells, and it is exactly 1.0 at g = 0). Before
any new test ran, a verification run replicated Run 4's width-80
primary matched-energy numbers exactly: right edge — aperiodic
raw inward energy 0.7565, matched focal sum 33.0352; periodic
0.5116 / 32.3705; left edge matched sums 31.9588 / 31.2148.
Fill fractions: aperiodic 0.2441, periodic 0.2441 (matched).

## Why this run exists

Linear's Run 5 review kept the hard-drive comparison but dropped
the 40/60 causal split, withdrew the wide-width lead and the
crossover location as resolved claims, and ordered the work:
**run the accounting check before interpreting any small
differences from inclusion-only loss.** Run 5's control-volume
balance did not close (residuals +4% to +25% of source work,
map-dependent), and until that is fixed, no small difference
measured downstream of the same bookkeeping can be trusted.
This run therefore has two threads, in Linear's order:

- **(A) Accounting audit.** Rebuild the control-volume balance
  directly from the solver's discrete update equations, prove
  closure on a simple reference case, then re-audit the two
  maps. Addendum: face sensitivity at *physically matched*
  locations across the 200×200 and 300×300 grids.
- **(C) Inclusion-only loss.** Background loss zero; loss only
  inside the high-ε inclusions, one shared coefficient for both
  maps and both passes, calibrated in a homogeneous sample of
  the high-ε material. Report absorbed energy in the inclusions
  alongside raw delivery and matched focal ratios.

## Thread A — the accounting audit

### What was wrong with Run 5's balance

Run 5's balance mixed three conventions that do not belong to
the same identity: stored energy summed at a single time index
(ε·Ez² + H² on the same-index state), face fluxes sampled once
per step using only the post-update Ez, and a source-work
definition (Σ inj·Ez after the add) that is not the energy the
injection actually adds. On a staggered leapfrog grid those
choices leave an O(1)-per-step mismatch that accumulates into
exactly the kind of positive, map-dependent residual Run 5 saw.

### The rebuilt balance

The audit uses the discrete energy functional that the solver's
own update pair (H updated from Ezⁿ, then Ez updated from the
new H) conserves exactly. Over a control volume V of Ez cells:

```
U = Σ_V ε·Ez²  +  Σ_{Hx cells of V} Hx²  +  Σ_{Hy cells of V} Hy²
    + CFL · ( Σ_{Hy cells} Hy·(Ez[i+1,j] − Ez[i,j])
              − Σ_{Hx cells} Hx·(Ez[i,j+1] − Ez[i,j]) )
```

The last term is the staggering cross-term: without it, no
choice of face flux closes the balance. Summation by parts on
the update pair then gives, exactly,

```
U^{n+1} − U^n = −(flux out through all faces of V during the step)
```

where each face flux uses the **time-centered** Ez,
(Ezⁿ + Ezⁿ⁺¹), times the half-step H at that face — the flux the
discrete identity itself produces. The remaining sub-steps are
bookkept by their exact effect on U:

- **Source work** = the exact change in U caused by the
  injection sub-step, at fixed H.
- **Damping** = the exact change in U under the border-damping
  sub-step (zero inside this volume — the slab sits outside the
  sponge — but computed, not assumed).
- All terms are accumulated over the **same** time interval
  (the full 420-step replay).

The volume is Run 5's slab: Ez columns from the strip column to
20 cells deeper (right edge: cols 161–181; left edge: cols
18–38), rows of the width-80 strip (60–139). Per-step identity
error is tracked as well as the total residual.

### Reference case first

Empty grid (ε = 1), the Run 1 pulse at (100,100), control volume
at Ez cols 130–160, rows 85–115. The pulse crosses the volume;
there is no source and no lattice inside it, and no border
damping inside it.

| Quantity | Value |
|---|---|
| Peak U inside volume | 0.6622 |
| Final U | 0.001041 |
| Net flux out (all faces) | −0.0010 |
| Gross flux (Σ\|per-step net\|) | 1.3314 |
| Flux parts: +x face | +0.3892 |
| Flux parts: −x face | −0.7727 (net inflow — the pulse enters here) |
| Flux parts: +y / −y faces | +0.1895 / +0.1930 |
| Damping ΔU inside volume | 0.000000 |
| **Closure residual** | **−3.0×10⁻¹⁶ (−2.3×10⁻¹⁴ % of gross flux)** |
| Max per-step identity error | 2.3×10⁻¹⁶ |

The identity closes to machine precision on the reference case:
the audit machinery is exact for this solver, not approximately
calibrated.

### Re-audit of the two maps (primary, width 80, replay pass)

| Edge | Map | Source work (discrete ΔU) | Flux out, total | — deep face | — strip-side face | — side faces | Stored ΔU (final) | Damping ΔU | **Residual** | Residual, % of work | Max step error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| right | aperiodic | 4.0486 | 4.0482 | 2.5589 | 1.4548 | 0.0346 | 0.0003 | 0.0000 | −1.2×10⁻¹⁵ | −3.0×10⁻¹⁴ % | 6.1×10⁻¹⁶ |
| right | periodic | 2.8357 | 2.8279 | 1.8308 | 0.9507 | 0.0463 | 0.0078 | 0.0000 | −9.5×10⁻¹⁷ | −3.3×10⁻¹⁵ % | 4.9×10⁻¹⁶ |
| left | aperiodic | 3.9610 | 3.9608 | 2.4340 | 1.4961 | 0.0308 | 0.0002 | 0.0000 | −2.0×10⁻¹⁵ | −5.0×10⁻¹⁴ % | 7.6×10⁻¹⁶ |
| left | periodic | 2.8398 | 2.8319 | 1.7829 | 1.0040 | 0.0451 | 0.0078 | 0.0000 | +1.7×10⁻¹⁵ | +5.9×10⁻¹⁴ % | 3.7×10⁻¹⁶ |

Run 5's balance, recomputed inside these same runs (same
fields, step for step — the audit runs' raw focal sums reproduce
Run 5's exactly: 48.8443 / 32.3705 right, 45.8046 / 31.2148
left):

| Edge | Map | Run 5 work (Σ inj·Ez) | Run 5 residual | Run 5 residual, % of work |
|---|---|---|---|---|
| right | aperiodic | 2.1276 | +0.0817 | +3.84% |
| right | periodic | 1.8015 | +0.3640 | +20.21% |
| left | aperiodic | 2.1111 | +0.2302 | +10.91% |
| left | periodic | 1.8206 | +0.4587 | +25.19% |

### Thread A — verdict

**The balance closes now.** With the balance rebuilt from the
discrete update — time-centered face fluxes through all faces,
stored energy as the leapfrog functional U (cross-term
included), source work as the exact ΔU of the injection — the
residual is at the 10⁻¹⁵ level, i.e. machine precision, in the
reference case and in all four map audits. The discrete
balance closes to roundoff over the measured interval; there
is no unidentified term left to find. Run 5's +4% to +25%
residuals were bookkeeping error, in full: the old source-work
definition alone understates the energy the injection adds to
the discrete functional by roughly a factor of 1.6–1.9 (discrete
work 4.0486 vs 2.1276 for the right-edge aperiodic replay), and
the same-index stored energy and once-per-step fluxes account
for the rest.

Two consequences, stated carefully:

- The delivery numbers of Runs 4–5 are **verified measurements
  for the tested setups** — not converged estimates — and are
  no longer provisional on accounting grounds. The fluxes they
  rest on are the solver's own; the bookkeeping can now certify
  a balance to machine precision. The closed balance verifies
  the accounting, not the mechanism: the interpretation stays
  capped at "consistent with a coupling contribution," and per
  Linear's Run 5 ruling no fractions are assigned to lattice
  coupling and replay.
- A side observation the audit makes visible: of the energy
  the strip injects into the slab, a substantial part leaves
  through the strip-side face toward the border (1.45 of 4.05
  for the right-edge aperiodic map) — the soft strip radiates
  in both directions, as the standing caveat about the
  idealized source says.

### What the audit does and does not buy Thread C

The audit removes bookkeeping as a source of error: differences
at the percent level in Thread C are **not** accounting
artifacts, and no future residual needs to be argued about.
What still limits the interpretation of small differences is
Run 5's Thread B: moving the measurement face by one cell, or
refining the grid, moved matched-energy ratios by 0.02–0.09 —
the same size as the largest moves Thread C produces. Thread C
numbers below are therefore reported as measurements at this
face and this grid, not as resolved effects.

## Thread A addendum — face sensitivity at physically matched locations

Linear's correction to Run 5's Thread B: compare matched
*physical* locations across grids, not the same cell offset,
and account for the energy between the faces. At 300×300 the
candidate faces around the standard one were measured (primary
case, widths 70 and 80, both edges; matched ratios computed per
face). Physical positions: the 200×200 standard face sits at
x = ±10.2299; the 300×300 standard face (271 right / 27 left)
sits at x = ±10.2548 — 0.025 length units away, about 0.3 of a
300-grid cell — and it is the closest 300-grid face to the
200-grid location on both edges. **The physically matched face
is the standard face.**

| Width | Edge | Face (300) | Face x | Inward A | Inward P | Matched ratio A/P |
|---|---|---|---|---|---|---|
| 70 | right | 270 (1 deeper) | +10.1708 | 0.9041 | 0.6399 | 1.0672 |
| 70 | right | **271 (matched = standard)** | +10.2548 | 0.5035 | 0.3279 | **0.9822** |
| 70 | right | 272 (outer face — diagnostic) | +10.3389 | −0.5304 | −0.3392 | — |
| 70 | left | 26 (outer face — diagnostic) | −10.3389 | −0.5222 | −0.3393 | — |
| 70 | left | **27 (matched = standard)** | −10.2548 | 0.5445 | 0.3660 | **0.9982** |
| 70 | left | 28 (1 deeper) | −10.1708 | 0.9552 | 0.6890 | 1.0714 |
| 80 | right | 270 (1 deeper) | +10.1708 | 0.9818 | 0.7214 | 1.0765 |
| 80 | right | **271 (matched = standard)** | +10.2548 | 0.5427 | 0.3718 | **1.0037** |
| 80 | right | 272 (outer face — diagnostic) | +10.3389 | −0.5684 | −0.3821 | — |
| 80 | left | 26 (outer face — diagnostic) | −10.3389 | −0.5592 | −0.3824 | — |
| 80 | left | **27 (matched = standard)** | −10.2548 | 0.5871 | 0.4126 | **1.0142** |
| 80 | left | 28 (1 deeper) | −10.1708 | 1.0368 | 0.7742 | 1.0776 |

Notes on the table:

- At the physically matched face the ratios reproduce Run 5's
  refinement numbers exactly (0.9822 / 0.9982 at width 70;
  1.0037 / 1.0142 at width 80). **Matching the face did not
  change the reported refinement shift**: Run 5's refinement
  result was not a face-placement artifact. The shift between
  200×200 and 300×300 at the matched location is a resolution
  effect.
- The stored energy between the extreme faces at the end of
  the replay is negligible (≤ 0.0002 in all eight runs, vs
  inward energies of 0.33–1.04): the face-to-face differences
  in integrated inward flux are transit effects — the faces
  sample the same wave at different depths — not end-state
  storage hiding between the faces.
- The outer-face rows are diagnostics only: their signed
  fluxes are kept in the table, but no matched ratio is
  computed at them. At the face just outside the strip the net
  flux is *outward* (negative "inward" values — the replay
  radiates toward the border sponge), so an inward-energy
  match there is not a meaningful normalization.
- Face placement remains as sensitive at 300×300 as at 200×200:
  one face deeper raises the ratio to 1.067–1.078 at both
  widths. Nothing in this addendum rescues the wide-width lead
  as a resolved claim; it stays an unresolved observation tied
  to grid and face, per Linear's Run 5 ruling.


## Thread C — inclusion-only loss

**Loss model.** Background loss is zero. Each step, right after
the Ez update (the same position in the update sequence as Run
5's uniform loss), Ez is multiplied by (1 − g) **only in cells
where the map has ε_r = 1.35** — the high-permittivity
inclusions. The same g is used in both maps and in both passes.
The sponge border damping is unchanged and additional. Absorbed
energy is the dissipation of that sub-step integrated over the
inclusion cells: Σ ε·Ez²·(1 − (1−g)²), Ez taken post-update,
pre-loss, summed over both passes (reported split by pass).

**Calibration — homogeneous high-ε sample.** A grid filled
entirely with ε_r = 1.35 (loss active in every cell), the same
Run 1 pulse, the same radius-5 probe disk at the same 81-cell
reference distance as Run 5's calibration. One method change,
stated openly: the probe integral window is steps 40–260
instead of Run 5's 50–200, because the pulse travels at
c/√1.35 in the dense medium and arrives later; the wider window
captures the same event. Attenuation = 1 − (integral with
loss)/(integral without loss); the no-loss integral is 2.5735.
Run 5's empty-grid coefficients were **not** reused.

| g | Attenuation |
|---|---|
| 0.00025 | 4.92% |
| 0.00050 | 9.61% |
| 0.00075 | 14.06% |
| 0.00100 | 18.29% |
| 0.00150 | 26.15% |
| 0.00200 | 33.26% |
| 0.00300 | 45.49% |

Interpolating: **g = 0.000522 gives 10.01%** attenuation
(target 10%) and **g = 0.001771 gives 30.09%** (target 30%).
Both differ from Run 5's empty-grid coefficients (0.000630 /
0.002120), as expected — the calibration belongs to the
material, not to the vacuum. These two coefficients, plus
g = 0, are the sweep's three levels. Level 0 is an anchor: it
reproduces Run 5's matched ratios exactly (primary 0.6688 /
0.6744 at width 40, 1.0205 / 1.0238 at width 80; flip case at
width 60, 0.8494 right / 1.2087 left). The maps were **not**
tuned to equal total absorption: each map absorbs whatever its
own field overlap with its own inclusions produces, and that
difference is part of the measurement.

### Raw delivery and absorbed energy (kept separate from matched focusing)

| Level | Case | Edge | Width | Map | Incident flux | Inward (raw) | Focal sum (raw) | Absorbed, forward | Absorbed, replay | Absorbed, total |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | primary | right | 40 | aperiodic | 0.2782 | 0.1981 | 7.4992 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | right | 40 | periodic | 0.4957 | 0.3647 | 20.6482 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | left | 40 | aperiodic | 0.2902 | 0.1966 | 7.1567 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | left | 40 | periodic | 0.5142 | 0.3668 | 19.8017 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | right | 80 | aperiodic | 0.7360 | 0.7565 | 48.8443 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | right | 80 | periodic | 0.6721 | 0.5116 | 32.3705 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | left | 80 | aperiodic | 0.7640 | 0.7295 | 45.8046 | 0.0000 | 0.0000 | 0.0000 |
| L0 | primary | left | 80 | periodic | 0.6999 | 0.5090 | 31.2148 | 0.0000 | 0.0000 | 0.0000 |
| L0 | denominator-flip | right | 60 | aperiodic | 0.1500 | 0.1469 | 2.9311 | 0.0000 | 0.0000 | 0.0000 |
| L0 | denominator-flip | right | 60 | periodic | 0.1512 | 0.1506 | 3.5380 | 0.0000 | 0.0000 | 0.0000 |
| L0 | denominator-flip | left | 60 | aperiodic | 0.3692 | 0.3695 | 17.0449 | 0.0000 | 0.0000 | 0.0000 |
| L0 | denominator-flip | left | 60 | periodic | 0.2940 | 0.2711 | 10.3489 | 0.0000 | 0.0000 | 0.0000 |
| L1 | primary | right | 40 | aperiodic | 0.2697 | 0.1919 | 7.0512 | 0.4182 | 0.0292 | 0.4475 |
| L1 | primary | right | 40 | periodic | 0.4738 | 0.3486 | 18.7997 | 0.3855 | 0.0736 | 0.4592 |
| L1 | primary | left | 40 | aperiodic | 0.2809 | 0.1902 | 6.7072 | 0.4182 | 0.0290 | 0.4473 |
| L1 | primary | left | 40 | periodic | 0.4909 | 0.3502 | 17.9805 | 0.3855 | 0.0731 | 0.4586 |
| L1 | primary | right | 80 | aperiodic | 0.7100 | 0.7282 | 45.4109 | 0.4182 | 0.1286 | 0.5469 |
| L1 | primary | right | 80 | periodic | 0.6473 | 0.4928 | 29.8674 | 0.3855 | 0.0901 | 0.4756 |
| L1 | primary | left | 80 | aperiodic | 0.7362 | 0.7015 | 42.4617 | 0.4182 | 0.1231 | 0.5413 |
| L1 | primary | left | 80 | periodic | 0.6733 | 0.4897 | 28.7297 | 0.3855 | 0.0892 | 0.4747 |
| L1 | denominator-flip | right | 60 | aperiodic | 0.1470 | 0.1436 | 2.8236 | 0.1489 | 0.0158 | 0.1647 |
| L1 | denominator-flip | right | 60 | periodic | 0.1487 | 0.1478 | 3.4297 | 0.1330 | 0.0119 | 0.1449 |
| L1 | denominator-flip | left | 60 | aperiodic | 0.3619 | 0.3621 | 16.3710 | 0.1489 | 0.0275 | 0.1764 |
| L1 | denominator-flip | left | 60 | periodic | 0.2920 | 0.2685 | 10.2137 | 0.1330 | 0.0086 | 0.1416 |
| L2 | primary | right | 40 | aperiodic | 0.2504 | 0.1781 | 6.0852 | 1.3470 | 0.0874 | 1.4344 |
| L2 | primary | right | 40 | periodic | 0.4254 | 0.3130 | 15.0328 | 1.2432 | 0.2079 | 1.4511 |
| L2 | primary | left | 40 | aperiodic | 0.2600 | 0.1759 | 5.7435 | 1.3470 | 0.0864 | 1.4334 |
| L2 | primary | left | 40 | periodic | 0.4395 | 0.3136 | 14.2858 | 1.2432 | 0.2055 | 1.4488 |
| L2 | primary | right | 80 | aperiodic | 0.6517 | 0.6651 | 38.1536 | 1.3470 | 0.3759 | 1.7229 |
| L2 | primary | right | 80 | periodic | 0.5922 | 0.4511 | 24.6878 | 1.2432 | 0.2587 | 1.5019 |
| L2 | primary | left | 80 | aperiodic | 0.6739 | 0.6390 | 35.4290 | 1.3470 | 0.3583 | 1.7053 |
| L2 | primary | left | 80 | periodic | 0.6145 | 0.4470 | 23.6074 | 1.2432 | 0.2551 | 1.4983 |
| L2 | denominator-flip | right | 60 | aperiodic | 0.1402 | 0.1362 | 2.5834 | 0.4816 | 0.0481 | 0.5297 |
| L2 | denominator-flip | right | 60 | periodic | 0.1431 | 0.1413 | 3.1901 | 0.4304 | 0.0362 | 0.4667 |
| L2 | denominator-flip | left | 60 | aperiodic | 0.3451 | 0.3450 | 14.8674 | 0.4816 | 0.0861 | 0.5677 |
| L2 | denominator-flip | left | 60 | periodic | 0.2875 | 0.2625 | 9.9121 | 0.4304 | 0.0264 | 0.4568 |

Absorbed energy, in words: most absorption happens in the
forward pass (the fields there are the full-strength emitted
pulse); the replay absorbs less. The totals are *not* equal
between maps, and were not made equal: at width 80 in the
primary case the aperiodic map absorbs more in its inclusions
(L2 totals 1.7229 / 1.7053 vs the periodic map's 1.5019 /
1.4983, about 15% more), while at width 40 the periodic map
absorbs marginally more (1.4511 / 1.4488 vs 1.4344 / 1.4334).
In the flip case the aperiodic map absorbs more on both edges.
Same coefficient everywhere — the difference is the field's
overlap with each map's own inclusions, which is precisely
what was not tuned away.

### Matched-energy focal dwell under inclusion-only loss

Inward replay energy re-matched independently at each level
(rescale checks matched their targets to within ±0.001% — a
check on the target matching, not an uncertainty bound).

| Level | Case | Edge | Width | Focal sum A (matched) | Focal sum P (matched) | Ratio A/P | Move vs L0 |
|---|---|---|---|---|---|---|---|
| L0 | primary | right | 40 | 7.4992 | 11.2135 | 0.6688 | — |
| L0 | primary | left | 40 | 7.1567 | 10.6122 | 0.6744 | — |
| L0 | primary | right | 80 | 33.0352 | 32.3705 | 1.0205 | — |
| L0 | primary | left | 80 | 31.9588 | 31.2148 | 1.0238 | — |
| L0 | denominator-flip | right | 60 | 2.9311 | 3.4509 | 0.8494 | — |
| L0 | denominator-flip | left | 60 | 12.5092 | 10.3489 | 1.2087 | — |
| L1 | primary | right | 40 | 7.0512 | 10.3504 | 0.6812 | +0.012 |
| L1 | primary | left | 40 | 6.7072 | 9.7676 | 0.6867 | +0.012 |
| L1 | primary | right | 80 | 30.7314 | 29.8674 | 1.0289 | +0.008 |
| L1 | primary | left | 80 | 29.6405 | 28.7297 | 1.0317 | +0.008 |
| L1 | denominator-flip | right | 60 | 2.8236 | 3.3339 | 0.8469 | −0.003 |
| L1 | denominator-flip | left | 60 | 12.1401 | 10.2137 | 1.1886 | −0.020 |
| L2 | primary | right | 40 | 6.0852 | 8.5509 | 0.7116 | +0.043 |
| L2 | primary | left | 40 | 5.7435 | 8.0149 | 0.7166 | +0.042 |
| L2 | primary | right | 80 | 25.8794 | 24.6878 | 1.0483 | +0.028 |
| L2 | primary | left | 80 | 24.7812 | 23.6074 | 1.0497 | +0.026 |
| L2 | denominator-flip | right | 60 | 2.5834 | 3.0755 | 0.8400 | −0.009 |
| L2 | denominator-flip | left | 60 | 11.3101 | 9.9121 | 1.1410 | −0.068 |

### Thread C — honest reading

**Inclusion-only loss changes the ratios more than uniform
loss did, in mixed directions, and changes no ranking.** Raw
delivery is nearly untouched by which map the loss sits in:
the primary width-80 delivery ratio moves 1.4786 → 1.4777 →
1.4743 (right) across the levels. At matched inward energy, no
configuration changes winner: the periodic map keeps primary
width 40 and the flip case's right edge; the aperiodic map
keeps primary width 80 and the flip case's left edge. But
unlike uniform absorption — where every ratio drifted at most
0.017, always toward parity — pattern-tied loss moves ratios
by up to 0.068 and not always toward parity: the periodic
map's width-40 lead *shrinks* (0.6688 → 0.7116), the aperiodic
map's width-80 lead *grows* (1.0205 → 1.0483), the flip case's
left-edge aperiodic lead shrinks (1.2087 → 1.1410). That is
the signature expected when the loss samples the two patterns
differently: the aperiodic map both absorbs more at width 80
and keeps more of its matched focal dwell, while at width 40
it absorbs (marginally) less and its deficit narrows.

Per the discipline set before the run, these moves are
reported as measurements, not resolved effects: Thread A's
audit certifies they are not bookkeeping artifacts, but Run
5's Thread B showed face movement and grid refinement move the
same ratios by 0.02–0.09, so moves of 0.01–0.07 at one face
and one grid do not yet separate a pattern-loss effect from
measurement placement. What can be said plainly: at a shared
material coefficient calibrated to 10% and 30% attenuation in
the material itself, inclusion-only loss does not overturn any
ranking the lossless runs produced, and its differential
effect is larger than uniform loss's.

## Honest conclusion — Run 6

- **Accounting (Thread A):** the discrete balance closes to
  roundoff over the measured interval — residuals at the
  10⁻¹⁵ level in the reference case and in all four map
  audits, against Run 5's +3.84% to +25.19% under the old
  conventions, recomputed in the same runs. The error was the
  bookkeeping: a source-work definition that is not the
  injection's ΔU, a same-index stored energy missing the
  staggering cross-term, and face fluxes without
  time-centering. All three are fixed by deriving every term
  from the discrete update. The delivery measurements of
  Runs 4–5 stand as verified measurements for the tested
  setups, not converged estimates; the narrowed wording
  around them (Linear's Run 5 rulings, interpretation capped
  at "consistent with a coupling contribution") is unchanged
  and is now the only qualification on them.
- **Face addendum:** the physically matched 300×300 face is
  the standard face (within 0.3 of a cell), and the comparison
  at that face reproduces Run 5's refinement numbers exactly.
  Matching the face did not change the reported refinement
  shift; the wide-width lead and the crossover location
  remain unresolved observations tied to grid and face.
- **Inclusion-only loss (Thread C):** with one shared
  coefficient calibrated in the high-ε material (g = 0.000522
  → 10.01%, g = 0.001771 → 30.09% attenuation), the maps
  absorb measurably different amounts in their inclusions
  (aperiodic ~15% more at primary width 80; periodic
  marginally more at width 40), delivery ratios barely move,
  and matched-energy rankings change nowhere — while the
  ratios themselves move more, and in mixed directions, than
  under uniform loss (largest move 0.068, flip-case left edge).
- **Still unproven / unchanged caveats:** the strip remains an
  idealized Ez-only source with an implicit power supply and
  bidirectional radiation (the audit now quantifies the
  backward share through the slab: roughly a third of the
  injected discrete work leaves strip-side); the medium is
  still 2D; the loss tested is a per-step Ez multiplier in the
  inclusions only — a model of material absorption, not a
  measured material property; and nothing in Run 6 revives any
  withdrawn claim. The narrow-width periodic advantage remains
  the stronger per-unit-energy result in the primary case, and
  it has still not been convergence-tested.

Total compute time: 46 s.
