# Linear's Review of Run 8 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~11:31 AM CST.

## 1. No resolved width threshold — strike the "interval" phrasing

Strike "the crossover interval is the entire bracket" — it implies a crossing is known to lie somewhere within 60–90. What was found is stronger in a different way: throughout the bracket, the shallower face favors the periodic map and the deeper face favors the aperiodic map, while the standard-face crossing doesn't hold its location under refinement. Write instead: **"No face-independent crossover was resolved over widths 60–90."**

## 2. The delivery ranking is more robust than the focal ranking

All 72 delivery ratios favor the aperiodic map; smallest observed ratio 1.208. That strengthens the **ranking** across the tested grids, faces, widths, and edges. It does NOT establish a converged magnitude or strengthen the coupling interpretation. To quantify remaining sensitivity, report **within-width, within-edge grid and face spreads separately** — the pooled 1.208–1.642 range mixes those effects with differences across widths and edges.

## 3. Move to the third geometry

Another width sweep at the same faces is unlikely to settle the ordering. The wide-width question still worth asking: **which face, if any, represents the physical quantity you want to compare** — if a physically justified plane exists, choose it BEFORE looking at the new results. Otherwise, carry the face dependence forward as a finding and use the third geometry to test whether it recurs.

## 4. Strike "purely per-unit-energy effects"

Matching removes the difference in total inward energy, not differences in its spatial or temporal distribution. Say instead: **"The focal ordering reverses after matching total inward Poynting energy, even though the delivery ordering does not."** The analytic-versus-rerun agreement validates the normalization calculation in the cases checked; it doesn't validate the choice of face.

## Lux note — Run 9 shape (per Linear)

(A) Edits to run8-results + README: "interval = entire bracket" → "No face-independent crossover was resolved over widths 60–90"; "purely per-unit-energy effects" → Linear's replacement sentence; delivery standing = ranking strengthened, magnitude and coupling interpretation NOT strengthened. (B) From Run 8's existing data (no new sims): within-width, within-edge grid spreads and face spreads for the delivery ratio, reported separately. (C) RUN 9 = THIRD GEOMETRY with a PRE-COMMITTED face: the primary configuration rotated 90° (horizontal aperture strip, vertical propagation). Pre-registered primary face = the strip's INNER-BOUNDARY plane (physical justification: the plane where replayed energy passes from the aperture into the focal region — the delivery surface), chosen before results; neighbouring faces recorded as sensitivity only. Widths 40 / 60 / 80, grids 200 / 300. Questions: does the delivery ranking recur? does face dependence recur? at the pre-committed face, what is the focal ordering per width? Awaits Ken's word.
