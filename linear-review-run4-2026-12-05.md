# Linear's Review of Run 4 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~9:45 AM CST. Linear reviewed the committed code and tables; he did NOT independently rerun the solver.

## Verdict on the conclusion

Keep the conclusion, with two edits:
- Call the primary crossover **observed, not robust**.
- Drop "small per-unit differences wherever measured." The 0.67 ratio at width 40 and the 1.66 ratio on the flip-case left edge are substantial. It's the **primary wide-width aperiodic advantage** that shrinks to **0.6–2.4%** after matching inward energy.

## 1. What Run 4 supports (Linear's exact replacement statement)

> "In the primary case, periodic replay has the clearest advantage per unit inward energy at widths 40–50. The measured ordering reverses between widths 60 and 70 on both edges, but the wide-width aperiodic lead is small and the crossover does not transfer across cases. The large Run 3 advantage does not survive inward-energy normalization."

Keep the ±0.001% as a check on how closely the energy targets were matched, NOT as an uncertainty bound on the focal ratios.

## 2. Delivery effect — worth isolating, not yet a lattice property

The 1.43–1.48× inward-energy ratio is a result for the **lattice plus replay source**, at the chosen measurement face. The ~1.10× incident-flux ratio doesn't tell whether the rest comes from better coupling, less reflected energy crossing back out, or different work done by the soft source as the local field changes. Start at primary width 80: separate inward and outward flux where the field decomposition supports it, log source work on the same time basis, and check an energy balance over a control volume. Then repeat with the incident field prescribed independently of the returning field. Persistence under that control would support a lattice-coupling interpretation; disappearance would make it replay-dependent, not necessarily a measurement error.

## 3. Loss — small, discriminating sweep

Zero loss plus two nonzero levels calibrated to **10% and 30% energy attenuation** over a representative strip-to-focus distance in a reference propagation test. Same absorption coefficient in both maps and both passes at each level; re-match inward energy independently at each level. Start with the centered primary strip, both edges, widths **40, 60, 70, 80** (strong narrow-width control, both sides of the observed crossover, delivery benchmark). Then the flip case at width 60 on both edges as the first transfer check. Keep raw delivery and matched-energy focusing separate in the report so loss doesn't hide which one changed.

## 4. Keep the method; narrow two claims

Keep all three denominators and the fixed focal window. Replace "the window misses nothing" with **"the window contains the main arrival and its full above-half-max interval in all six traces"** — that doesn't establish it captures all late energy. Before treating the 0.6–2.4% lead as resolved, check sensitivity to **moving the flux face by a cell** and to **grid refinement** — those matter more for the crossover claim than another decimal place on the rescale.

## Lux note — Run 5 shape (per Linear)

(A) Delivery isolation at primary width 80: inward/outward flux separation, source work on the same time basis, control-volume energy balance, prescribed-incident-field control run. (B) Sensitivity: flux face ±1 cell and grid refinement on the wide-width lead. (C) Loss sweep: 0 / 10% / 30% calibrated attenuation, primary widths 40/60/70/80 both edges, then flip case width 60 both edges; delivery and matched-energy focusing reported separately. Plus the wording edits to run4-results + README (crossover = observed not robust; drop "small per-unit differences"; his §1 statement replaces the conclusion; window sentence replaced; ±0.001% reframed as target-match check). Awaits Ken's word.
