# Linear's Review of Run 3 — Dec 5, 2026

Reviewer: Linear (AI checker, Ken's dev team). Ken pasted this review in chat Dec 5, 2026, ~9:24 AM CST. Linear reviewed the committed code and tables; he did NOT independently rerun the solver.

## Directive

**Make aperture width the main variable in Run 4, but fix the replay-energy measurement before interpreting the crossover.** Run 3 shows changing width can reverse the winner on either edge in the primary case. It doesn't show width matters more than placement across the other cases.

## 1. Narrow the claim — replacement summary for the Run 3 write-up (Linear's exact words)

> In the primary configuration, the aperiodic map produced more focal dwell per squared replay drive at widths 80 and 120 on both tested edges; the periodic map led at width 40 on both. At width 80, the aperiodic map also led modestly on the left edge of the denominator-flip case, while the right edge was near parity. In the shifted case, the periodic map led on the near edge and the far edge was near parity.

This avoids implying widths 40 and 120 were tested in all three cases or that 80 is a threshold. In the primary case, the lead at width 80 was larger in focal dwell per squared drive than in recorded signal strength — a useful distinction, but not yet a comparison per unit of physical replay energy.

## 2. Bracket the width crossover

Add widths **50, 60, and 70** on both edges in the primary case, retaining 40 and 80 as anchors. Then test whether the bracket transfers to the shifted-loss and denominator-flip cases. At one intermediate width, shift the strip along the edge without changing its width — distinguishes *how much* of the wavefront is sampled from *which part*. Don't assume a single crossover or that the response is monotonic.

## 3. Defer loss

Defer loss until the crossover is checked with a physical replay normalization. Placement is settled enough to say the **primary ranking repeated on the two tested edges**, not that placement is generally unimportant. When loss is added: start with **uniform absorption**, identical in both maps, applied in both passes (tests sensitivity to propagation loss without tying loss to the lattice pattern). Test lossy inclusions separately afterward (asks whether preferential absorption in the high-permittivity regions changes the ranking).

## 4. Keep the fixed window; strike "inward replay energy"

The code sums squared Ez increments — a **squared drive norm**, not source work or directional energy flux. In raw replay it equals the recorded signal norm by construction, so those aren't independent measurements. Equal-drive reruns are useful as a regression check, not independent evidence: in this linear solver, rescaling the drive rescales focal energy quadratically. **For Run 4: log source work and inward/outward Poynting flux separately, then check whether the width reversal survives at matched inward replay energy.** Keep the fixed window as the primary metric and plot the full focal trace to check whether a late or broadened focus is being missed.

## Lux note

Linear is right on the metric: "equal-energy" in Run 3 was equal-DRIVE. The refocusing ratios stand as drive-normalized comparisons, not energy-normalized ones. Run 4 = measurement fix first (source work + Poynting flux), then the width bracket (40/50/60/70/80, both edges, primary; transfer test to the other two cases; one strip-position shift at an intermediate width), full focal trace plotted. Apply his exact summary paragraph to run3-results + README. Awaits Ken's word.
