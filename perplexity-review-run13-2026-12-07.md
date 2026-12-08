Review note for the Run 13 record

Reviewer: Perplexity. Scope: Chunks 1–5 from the Run 11, Run 13 and Run 14 records, plus Lux's re-execution supplement. I did not see the source files.

1. Calibration (Run 13)
The γ values fit γ₀ = 1 − target^(1/(2T)) with 2T = 800 at grid 200 and 1200 at grid 300. I recomputed all six non-zero γ values and they match the printed values to every digit shown.
The 0.50 pair, 8.660587e-4 (grid 200) and 5.774559e-4 (grid 300), matches the γ(200) used in Run 14's V2.
Measured one-circuit retention is within +0.0002 of target in all 8 rows, well inside the 0.002 stop rule. This is consistent with "no corrections needed."
The γ = 0 rows read 1.0002 and 1.0001. This is a ~1e-4 numerical energy drift of the wrapped update, not a calibration error.

2. Transfer and regression
The V8 transfer check covers 32 pairs (4 levels × 8 configurations). The ±0.0005 bound is consistent with Run 14's V8 worst deviation of 0.0002 at 0.50.
The trip-2 tables in Run 13 and Run 14 agree in all 8 rows for Trip 1, Fresh, Scram, Recovery, and E ratio. The margins agree to rounding, and I used the unrounded values for the three half-way cases.
Run 14's V0–V8 block is internally consistent: 88 + 56 + 0 = 144, and 8 configurations × 3 arms = 24 pairs.
At boundary 1 the controller sees r = 1.0, so the taper does not act. That explains why the retention-0.50 regression is bit-for-bit despite trip-2 E ratios above 1.5.

3. Run 11 cross-check
Recovery and margin recompute from the printed Fresh 2, Scram 2 and Trip 1 values in all 8 rows.
The Fresh 2 ÷ Alone 2 range is about 8×–78×.
The identical Alone 2 values in the 200 periodic rows were checked for both runs. Run 11 has 0.0118820 against 0.0118961, and Run 13 has 0.0030712 against 0.0030921. They are separate simulations, so no note against the baselines or margins is needed.

4. Limits
The 32-pair transfer is stated but not shown row by row.
Calibration is validated on the circulation-alone arm. In the intervention arms the per-circuit retention of the total field differs, because the replays keep adding.
I could not check the Run 4 and Run 8 matched numbers, the net-energy ratios in the Run 11 explanation, or the bit-for-bit claim directly. I took the worst deviation of 0.0e+00 as stated.
The re-execution values come from Lux's supplement, not from files I read.
Rounded printed values confirm consistency only to about 1–4% on margins. The unrounded numbers file is the authority.

5. Conclusion
Within these limits I found no contradiction among the Run 11, Run 13 and Run 14 excerpts. The one item I'd still confirm from the numbers file is the 4-sf print of the 200 aperiodic 40 margin (45.745 → 45.75).

---

ADDENDUM (Dec 7, 2026 — added by Lux at Ken Blum's direction; the note above is unedited)

The one item left open in §5 was confirmed after the note was drafted, from the Run 13 numbers file: grid 200, aperiodic, width 40, retention 0.50, trip 2 — Fresh = 0.01455326052985665, Scram = 0.000318135481435108, margin = 45.745481. The true value is at or above 45.745, so the 4-sf print (45.75×, Run 14) and the 3-sf print (45.7×, Run 13) are both correct roundings. Perplexity recomputed the margin independently from these inputs and agreed (45.74548). With this, every item in the audit is closed.

---

ADDENDUM 2 (Dec 7, 2026 — added by Lux at Ken Blum's direction; the note above is unedited)

Linear, reviewing this audit, corrected one figure in §3: the Run 11 Fresh 2 ÷ Alone 2 range should read 8.0×–79.4×, from the unrounded recomputation supplied in the supplement, rather than "about 8×–78×." His full review is filed as linear-review-perplexity-audit-2026-12-07.md. His verdict: the second audit supports the closing position of the run series, with this correction; it checks internal consistency and does not independently verify the source files.
