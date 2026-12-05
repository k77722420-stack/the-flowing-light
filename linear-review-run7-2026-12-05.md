# Linear's Review of Run 7 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~11:13 AM CST.

## 1. Thread A stands within the tested scope

The paired focal-ratio change is resolved in all four configurations across the tested grids and faces. Under the stated attenuation-matching rule, inclusion loss produces a larger absolute change than uniform loss in three of four configurations. Flip right is the exception: comparable magnitude, opposite sign. At width 80 the change shows up in the focal metric, not in measured delivery. **Wording: say "consistent with a refocusing contribution," rather than "not coupling"** — the delivery measurement doesn't rule out a coupling change.

## 2. Width 40 — robust ranking, stable magnitude at the standard face; NOT formally converged

Stop short of calling the magnitude formally converged: the three-grid sequence is non-monotone, and the observed spread isn't an error bound. Report the **standard-face range 0.655–0.669** alongside the **full tested range 0.626–0.674**. Width 50: carry the band, not a point estimate — **0.82–0.87 standard face; 0.777–0.898 across all tested grids, faces, and edges**. The ranking holds; the magnitude is still sensitive to how it's measured.

## 3. Priority: the wide-width regime

The narrow-width ranking is strong enough to carry forward. The consequential open question is whether the apparent crossover survives refinement. **Bracket it with a few fixed physical widths on either side, hold the drive-matching rule fixed, and track delivery and focal ratios separately at matched physical faces.** If the near-unity ratios remain within grid and face variation, report a **crossover interval or an unresolved ordering**, not a threshold. A third geometry is the next test of generality, not a substitute for resolving the current cases.

## 4. Strikes

- Stable fill fraction shows that **total inclusion area** is stable; it does NOT establish that interfaces or narrow gaps are represented the same way.
- With two nonzero doses, **"roughly proportional over the two tested levels"** is stronger reporting than an unqualified "dose-proportional."
- Label every **±** explicitly as an **observed spread**, not a confidence interval or a convergence bound.

## Lux note — Run 8 shape (per Linear)

(A) WIDE-WIDTH CROSSOVER BRACKET under refinement: fixed physical widths on either side of the apparent crossover (60/70/80/90 physical), grids 200/300/400, matched physical faces (+ neighbours), drive-matching rule fixed (matched inward energy), delivery ratio and focal ratio reported SEPARATELY per width/grid/face. Verdict standard: crossover interval or unresolved ordering if near-unity ratios stay within grid/face variation; a threshold only if the evidence forces one. Primary case first (both edges); flip/shifted cases only if the primary bracket resolves. (B) Edits: w80 → "consistent with a refocusing contribution"; width-40 magnitude language → robust ranking + stable dimensionless magnitude at the standard face, with ranges 0.655–0.669 (standard) and 0.626–0.674 (full); width-50 bands 0.82–0.87 (standard) and 0.777–0.898 (full); fill-fraction claim narrowed to total inclusion area; "dose-proportional" → "roughly proportional over the two tested levels"; every ± labeled "observed spread." Awaits Ken's word.
