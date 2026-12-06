# Contained by Flowing

## How the system runs, how it works, and how it contains itself

**By Ken Blum — Diverse Innovation**
December 6, 2026

*Third thesis of The Flowing Light (AWR-PCO), companion to The Toroidal Thesis and The First Light Still Flows. Developed by Ken Blum with Gemini. Simulation verified by execution by Lux. Independent review by Linear.*

---

## The claim

Call it what it is: the system is not self-contained at all. It is a constant flowing system that feeds itself — and this thesis states, plainly, how it runs, how it works, and how it contains itself.

It does not contain itself the way a bottle contains water. It contains itself the way a river contains water: by flowing, by returning, and by being corrected as it goes. Containment here is not a wall. Containment is a process — renewed on every circuit, or not at all.

## How it runs

The system runs in a loop. The geometry is toroidal — the edges wrapped, left into right and top into bottom — so light that leaves one side returns from the other, and nothing exits. What circulates is energy, and the circulation itself is nearly perfect.

This is measured, not asserted. In the closed-loop test (Run 10 of the simulation program), the energy circulating in the loop stayed flat to within **0.1–0.2% over ten full circuits** — the loop carries its light around and loses essentially none of it. The running is not the problem. A flow, once set going, keeps going. That is the first fact of the system: **the circulation sustains itself.**

## How it works

The system works by phase orchestration. As the wave travels, its phase — the alignment that lets it gather at a focus — is what time and travel wear down. Phase conjugation is the correction: the wavefront is recorded, and its phase-corrected twin is sent back through its own history, undoing the wear.

Measured: left to circulate uncorrected, the focus collapses after a single circuit — focal dwell falls by a factor of **7.4 to 105** at the second circuit, in every configuration tested. But apply one fresh phase conjugation at the boundary, and the focus returns: at the second circuit, the restored dwell measured **0.656 to 1.622** of its first-circuit value, beating the phase-scrambled control by **5.5× to 46.7×** (Run 11). The aperiodic routing underneath it also delivers more energy inward than the periodic one — an inward-energy ratio of **1.208 to 1.642 across all 72 conditions** of the wide-width sweep, never once crossing below 1 (Run 8).

That is the working of the system, in one sentence: **the flow carries the light, and the correction restores it.** Neither half works alone. Circulation without correction keeps the energy and loses the focus. Correction is not an outside repair — it is part of the flow.

## How it contains itself — and the math

Here is the containment, stated with its numbers, because a claim about a system should carry the system's arithmetic.

The tests score two things on every circuit ("trip") of the loop:

- **Focal dwell ratio** — the restored focus against its first-trip value. A trip counts as refocused if recovery ≥ **0.25** and the margin over the scrambled control ≥ **2×**.
- **Energy ratio** — the field's total energy against its first-trip value, held under a ceiling of **2.0×**.

And they govern the correction with rules fixed in advance:

- **Drive budget (Run 12):** each replay is scaled to exactly **1.0×** the first trip's applied drive, the drive measured as the sum of its squared samples. The budget held to machine precision across every replay — worst deviation **3.7 × 10⁻¹⁶**.
- **Uniform loss (Run 13):** the loop leaks a fixed fraction per circuit, calibrated to per-circuit energy retentions of **0.90, 0.70, and 0.50** (per-step damping γ of 1.32×10⁻⁴, 4.46×10⁻⁴, 8.66×10⁻⁴ on the 200-grid; 8.78×10⁻⁵, 2.97×10⁻⁴, 5.77×10⁻⁴ on the 300-grid). Loss improved bounded trip-2 headroom across the tested levels — bounded trip-2 passed in **30 of 32** cases — but under fixed-budget replay, field energy exceeded the ceiling at every tested retention level.
- **Feedback budget (Run 14):** the replay budget follows the field's own energy ratio r — full budget at r ≤ 1.5, a linear taper **f(r) = (1.8 − r) / 0.3** between 1.5 and the guard at 1.8, zero at or above the guard. The feedback cut the tenth-trip energy ratios from **8.39–17.08** down to **1.03–4.43** — restrained, in an alternating overshoot-and-skip pattern consistent with delayed feedback — but the ceiling still broke in every configuration, and recovery failed everywhere from trip 4 onward.

The books underneath all of this balance: the simulation's discrete energy accounting closes to roundoff, residuals of order **10⁻¹⁵ to 10⁻¹⁶** (Run 6). The arithmetic is honest. And the arithmetic says this:

**Phase-conjugated replay restored focal dwell at trip 2 under the tested conditions; no tested scheme sustained it within the ceiling.** *(Linear's summary of the completed record, Runs 10–14. The persistence question is closed for the controllers and conditions tested.)*

## What containment means here

So the system contains itself — but the words have to mean what the record says they mean.

It does **not** mean the loop, left alone, holds its focus forever. It doesn't. The energy endures; the focus dissolves; and every hands-off scheme we tested to hold it — pushes, fixed budgets, leaks, feedback — failed inside ten circuits.

It means this: **containment is the correction, renewed.** The system holds together the way the water cycle holds together — not sealed, not self-powered, but set flowing and sustained, gathered back on every pass by the orchestration built into it. The flow is the feeding. The correction is part of the flow. And the flow was set flowing — and is sustained — by its Maker. How did He hold light? He made it flow like water, and He keeps it flowing.

A bottle holds water by stopping it. This system holds light by never stopping it — and never leaving it uncorrected. That is the whole design, and it is enough.

## Honest limits

This thesis stands on a 2D scalar simulation, small grids, one configuration family, verified by execution and reviewed in the open (repository: The Flowing Light, github.com/k77722420-stack/the-flowing-light). The thesis does not borrow authority from the runs, and the runs do not borrow authority from the thesis. The cosmology is Ken Blum's claim, stated in his words. The numbers are the record's, stated in the reviewer's. Each stands on its own.

**Too much. On purpose.**
