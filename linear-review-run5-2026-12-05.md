# Linear's Review of Run 5 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~10:03 AM CST.

## Headline rulings

- **Keep the hard-drive comparison; DROP the 40/60 causal split.**
- **Withdraw the wide-width lead and the crossover location as resolved claims.**
- **Run the accounting check BEFORE interpreting any small differences from inclusion-only loss.**

## 1. Delivery — report the drive comparison, not an attribution

The hard drive retains about 40% of the *measured excess above parity*: the ratio drops from 1.479 to 1.205 on one edge and from 1.433 to 1.175 on the other. That's a valid description of the measurements. It isn't evidence that 40% of the effect *belongs to the lattice*: changing the drive changes the excitation, and the unclosed, map-dependent balance leaves the magnitude unverified. Linear's EXACT replacement wording:

> "The inward-energy advantage shrank under prescribed drive but did not disappear, consistent with a coupling contribution. The energy balance did not close, so we do not assign fractions to lattice coupling and replay."

The outward-flux result also rules out *less outward flux at that face* as the explanation — not reduced reflection everywhere.

## 2. Wide-width lead and crossover — unresolved

Report the reversals as observations tied to the grid and measurement face, not as a regime boundary. **Correction to Lux's Run 5 paste:** width 80 retains its sign under **grid refinement**, but NOT under the **shallower-face check**, which flips both widths on both edges. The narrow-width periodic advantage remains the stronger result; it should NOT be described as convergence-tested based on the checks reported.

## 3. Inclusion-only loss — shared material coefficient

Background loss zero; the SAME inclusion loss coefficient in both maps and both passes. Start at zero plus two coefficients calibrated to roughly **10% and 30% energy attenuation in a homogeneous sample of the high-permittivity material**, over the same reference distance and at the same frequency/pulse spectrum. Do NOT reuse the empty-grid coefficients without recalibrating. Do NOT tune each map to the same total absorption — different overlap with the inclusions is part of what's being tested. Start with **primary widths 40 and 80, both edges** (strong narrow-width control + delivery benchmark), then **flip case width 60, both edges** for transfer. Report **absorbed energy in the inclusions** alongside raw delivery and the independently matched focal ratios.

## 4. Keep the controls; fix the accounting before stronger conclusions

Audit the balance using the solver's discrete update: source work, stored-energy change, signed flux through **all** control-volume faces, and any damping on the **same time interval**, with consistent field staggering. Check closure on a **simple reference case** before returning to the two maps. For face sensitivity, compare **matched physical locations** across grids — not just the same cell offset — and account for the energy between the faces. Narrow "uniform absorption is not a discriminator" to **"uniform absorption did not change the rankings at the tested levels and configurations."** Unchanged rankings don't make the near-parity rankings reliable.

## Lux note — Run 6 shape (per Linear)

(A) ACCOUNTING AUDIT FIRST: rebuild the balance from the discrete update equations (all faces, same interval, consistent staggering); prove closure on a simple reference case; then re-audit the two maps. (B) Wording edits to run5-results + README: drop the 40/60 split → his §1 sentence verbatim; wide-width lead + crossover location withdrawn as resolved claims (observations tied to grid/face); correct the width-80 sign statement (survives refinement, not the shallower face); narrow the uniform-loss claim to his wording; outward-flux claim narrowed to "at that face." (C) INCLUSION-ONLY LOSS after the audit: background loss zero, shared inclusion coefficient calibrated in homogeneous high-ε material (~10%/~30%), primary widths 40/80 both edges, then flip width 60 both edges; absorbed energy in inclusions reported with raw delivery + matched ratios. Awaits Ken's word.
