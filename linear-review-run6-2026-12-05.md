# Linear's Review of Run 6 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~10:53 AM CST.

## 1. Delivery ratios — YES on both counts

The delivery ratios (1.479/1.433 soft drive; 1.205/1.175 hard drive) are **verified measurements for the tested setups**, NOT converged estimates. The closed balance verifies the accounting, not the mechanism. **"Consistent with a coupling contribution" is still the right ceiling**: the audit doesn't isolate coupling from other contributors to delivery.

## 2. Inclusion loss — converge the CHANGE, not the raw ratio

At each grid and physical face position, pair the inclusion-loss run with its own zero-loss baseline and compute the **difference in delivery ratio**. Recalibrate the damping at each resolution to the same physical attenuation over the same physical distance. If the claim is that inclusion loss changes delivery *more than uniform loss*, compare those paired changes under an **explicit matching rule** for loss strength; the two maxima alone (0.068 vs 0.017) don't establish that. Check whether the paired change keeps its sign and magnitude across finer grids and nearby physical faces. The 0.02–0.09 band on the raw ratios isn't necessarily the floor for a paired change, because shared sensitivity may cancel. **Until the sensitivity of the change itself is measured, report it as unresolved.**

## 3. Narrow-width lead — converge the MARGIN, not just the ranking

Use **at least three systematically refined grids** representing the same physical maps and domain. Hold fixed: physical source width and location, pulse, drive-matching rule, measurement interval. Scale the time step at a **fixed CFL number**; track the same physical measurement faces. Report each map's delivery and the periodic lead at both edges. Check that interface discretization isn't changing the effective geometry as the grid refines. The ranking is supported if the lead keeps its sign **and** the remaining grid and face variation is comfortably smaller than the lead; claiming a converged *magnitude* requires the margin itself to stabilize.

## 4. Strikes (wording/method)

- **Remove the outer-face "matched ratios" from the comparison table**; keep the signed fluxes as diagnostics.
- Replace "nothing leaks" with **"the discrete balance closes to roundoff over the measured interval"** — that doesn't imply zero flux through the boundary.
- Change "physical matching changes nothing" to **"matching the face did not change the reported refinement shift"** — rules out the tested face offset as the explanation without implying face position is irrelevant elsewhere.

## Lux note — Run 7 shape (per Linear)

(A) PAIRED-CHANGE CONVERGENCE for inclusion loss: at each grid (200/300, finer if feasible) and nearby physical faces, pair each inclusion-loss run with its own zero-loss baseline at the same grid/face; report Δ(delivery ratio) and Δ(matched focal ratio); recalibrate damping per resolution to the same physical attenuation over the same physical distance (in the homogeneous high-ε sample at that resolution). Same paired-change treatment for uniform loss under an explicit matching rule (same % attenuation over the same physical distance), so the inclusion-vs-uniform comparison is paired-change vs paired-change. Verdict on sign/magnitude stability of the change. (B) NARROW-WIDTH MARGIN CONVERGENCE: three refined grids (200/300/400), same physical maps/domain/source/pulse/matching rule/interval, fixed CFL, same physical faces; report per-map delivery + periodic margin at both edges (primary, width 40 — and 50 if cheap); check effective geometry (fill/contrast pattern) vs grid. (C) Edits: his three strikes applied to run6-results + README (outer-face matched ratios out of the table → diagnostics; "nothing leaks" → his sentence; "physical matching changes nothing" → his sentence). Awaits Ken's word.
