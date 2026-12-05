# Linear's Review of Run 2 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~9:05 AM CST, after sending Linear the Run 2 paste. Linear reviewed the committed code and tables; he did NOT independently rerun the solver.

## Linear's framing

"Run 2 changes my view: the whole-grid advantage didn't generalize, but the finite-aperture result is worth following up. The next question is whether the aperiodic map sends more usable signal to that particular strip, refocuses better for the same replay energy, or both. The current experiment combines those effects."

## 1. Is record-and-reinject a fair local PCM stand-in?

Yes — as an **active, finite-aperture time-reversal model**; a better test of limited access than the whole-grid flip. Caveats: the code records only Ez, starts the replay from zero fields, and adds the reversed samples directly to Ez. That imposes neither one-way emission nor a calibrated reflectivity or power budget. The soft source can therefore flatter the apparent recovery, though the code doesn't tell us whether that bias favors either lattice. **Keep raw replay as an end-to-end test, and add a second comparison at equal measured inward replay energy** — that separates aperture coupling from refocusing per unit of replay energy.

## 2. Is "efficiency" honest as an index?

The caveat is honest; rename it **normalized focal dwell index**. It sums the energy present in the disk at each step, so the same energy can be counted repeatedly. Also, the nominal 40-step aperture window contains only 24–26 samples in the main matrix and 37 at 300×300. Use a full, fixed-duration window referenced to an expected arrival time and include Δt, or divide the time integral by the window duration to report a dimensionless mean. For aperture replay, report the index against injected replay energy separately from the existing normalization against the forward-pass midpoint snapshot.

## 3. Four wording corrections to the Run 2 write-up

1. Replace **"statistical tie"** with **"near parity across the six tested configurations."** No statistical test was run. Say the Run 1 lead *didn't generalize to these configurations*, not that source position alone caused it.
2. Say **"5 of 6 on the normalized index."** The aperiodic map wins **4 of 6** on the unnormalized focal sum; at (70,130) unshifted, the denominator changes which map wins.
3. Replace **"most of the wave never reaches the strip"** with **"the aperture replay produced a lower focal index."** Incident aperture flux was not measured. Likewise, the no-reversal baseline supports the result at the primary source, not at untested positions.
4. Say the **primary-case ranking persisted** at 300×300 and under the two damping changes — a sensitivity check, not a convergence result or validation across the full matrix.

## 4. Run 3 spec (Linear)

**Add a second aperture location before adding material loss.** Keep the physical width fixed; compare the current right-edge strip with a centered strip on the opposite edge. Include the primary case, the (140,80) shifted loss, and the (70,130) unshifted case where normalization changes the winner. At each location, measure incident aperture energy, inward replay energy, and focal dwell under both raw and equal-energy replay. Then sweep narrower and wider apertures. Add loss after we know whether the ranking follows aperture placement, captured energy, or refocusing itself.

## Lux note

All four corrections are fair and should be applied to run2-results-2026-12-05.md and the README (which also says "wins 5 of 6"). Run 3 build awaits Ken's word.
