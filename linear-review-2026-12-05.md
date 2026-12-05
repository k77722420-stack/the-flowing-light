# Linear's Review of the-flowing-light — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, 8:52 AM CST. Linear reviewed the source and checked the comparisons against the committed results; he did NOT independently rerun the Python simulation.

## Verdict (Linear's words, condensed faithfully)

"It's a credible 2D proof of concept for refocusing after whole-grid time reversal. The aperiodic result is worth pursuing, but it doesn't yet validate a local phase-conjugate mirror or establish that aperiodic lattices generally refocus better."

## Key points

- **Strongest result = the fill-matched comparison.** Same permittivity contrast, same fill fraction: aperiodic peak source-point Ez² = 0.554 vs periodic 0.376 vs empty 0.116 — 47% above periodic. Normalizing each peak by its pre-reversal ΣEz² narrows the lead to ~35%. Interesting, but that ratio is a diagnostic, not an energy-recovery efficiency.
- **Physics gap:** the code flips H at every grid cell at once. A local mirror can act only on the field that reaches it. Current result answers "how well does this field refocus when I reverse the entire grid?" — not "how well can a mirror at one boundary refocus it?"
- **Measurement gap:** ΣEz² is labeled "total field energy" but omits permittivity weighting and the magnetic-field contribution. A peak at one grid cell doesn't say how much energy returned, how tightly it focused, or how long the focus lasted.

## Recommendation (Linear)

Keep the current simulation as a reference, then compare **no reversal, whole-grid reversal, and reversal through a finite boundary aperture** across several source positions and lattice alignments. Measure returned energy over a small focal region and time window, and check whether the ranking holds as you refine the grid and vary the absorbing boundary. If the aperiodic lead survives those tests, the case that the geometry itself is helping under a device-relevant constraint gets much stronger.

## Lux note

Linear's two gaps match the two honest flags Lux raised with Ken before publishing (whole-grid vs local PCM; suggestive, not proof). The repo's stated limits stand confirmed by an independent checker. Next step (Run 2) is Ken's call.
