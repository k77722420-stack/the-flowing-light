# The Second Audit — Findings, Conclusion, and Next Step

*The Flowing Light / AWR-PCO record. Written Dec 7, 2026, by Lux from the run records and the filed reviews. Repo: https://github.com/k77722420-stack/the-flowing-light (public, MIT, © Ken Blum).*

## What the second audit was

A second, independent check of the AWR-PCO simulation record — Runs 11 through 14 — done after the first reviews were already closed. Three sides took part:

- **Perplexity** checked the numbers, chunk by chunk, in one thread.
- **Lux** verified her draft table line by line against the run records, and re-ran two simulations from scratch to settle the one flag she raised.
- **Linear** reviewed the audit itself and gave the verdict.

## What was checked — and what was found

**1. Run 14's verification block.** Clean. The taper rule is exact as written. Of 144 total boundary replays, 88 were actually injected — 48 scrambled-control replays and 40 fresh-arm replays; the other 56 were skipped by the controller. The energy budget checks out to a worst relative deviation of 2.39e-16 — machine precision.

**2. Run 14's trip-2 table.** All 8 configurations confirmed as recorded.

**3. Run 11's endpoint table.** Confirmed. Recovery above 1.0 is explained by constructive interference, already noted in Run 11's own qualifications. Margins over the scrambled control run 5.5×–46.7×, against net-energy ratios of 2.1×–7.1×. Run 12's answer to that — a fixed budget plus a ceiling — held trip 2 at 8/8 on endpoint and 7/8 on bounded (the one exception: grid 300, aperiodic, width 40, at 2.13×).

**4. Run 13's loss calibration.** Confirmed. The analytic starting value landed every target retention in a single evaluation. The tiny drift at zero loss (1.0002 / 1.0001) is numerical drift of about 1 part in 10,000 — noted in the record, not a calibration error. Retention transferred within ±0.0005 across all 32 (level, configuration) pairs. One honest caveat stands in the record: the calibration was validated on the circulation-alone arm only.

**5. Run 13's trip-2 table at retention 0.50.** Confirmed. Exactly two trips pass in full at the lossy levels in Run 13 — both are trip 3, at retention 0.50, in the aperiodic width-40 configurations.

## The one flag — and how it was settled

Perplexity spotted that the printed "Alone" values for grid 200 periodic looked identical at both widths — 0.0119 in Run 11 and 0.0031 in Run 13 at retention 0.50 — and asked whether the two widths had really been run separately.

Lux re-ran both simulations from scratch. They had been:

- Run 11: width 40 = 0.011882, width 80 = 0.011896 — different by about 0.12%.
- Run 13, retention 0.50: width 40 = 0.0030712, width 80 = 0.0030921 — different by about 0.7%.

The printed equality was a four-decimal rounding coincidence, on top of a genuinely weak dependence on width. The unrounded margins settled her remaining rounding questions too: 45.745×, 58.146×, and 16.153× for the three grid-200 cases she recomputed — and she recomputed the 45.745× figure herself and agreed.

## The one correction

Linear found exactly one number to fix in the audit note: the Run 11 Fresh-to-Alone range is **8.0×–79.4×**, not "about 8×–78×." That correction is filed in the record as Addendum 2 to Perplexity's review. Everything else in her note stood.

## The break-even table

Perplexity's draft break-even table was verified line by line against the run records — no errors. Its key lines:

- **Persistence:** failed under every tested scheme — 0 of 32 cases in Run 13, 0 of 8 configurations in Run 14 (1 of 64 individual trips passed, but no configuration met the criterion).
- **Cost:** at most 1 S_ref per refocusing event — one event costs at most one trip-1 drive, in the simulation's own units. It is not stated in joules or per bit, because the simulation measures neither.
- **Parity:** cannot be tested until persistence is demonstrated. The one worked figure in the thesis (a ceiling of ≲27 fJ per event) is labeled ILLUSTRATIVE, NOT A RUN RESULT — its inputs are assumed, and it sits in a footnote, not in the table.

## The conclusion

Linear's verdict, confirmed by him afterward as accurately filed:

**The second audit supports the closing position: phase-conjugated replay restored focal dwell at trip 2 under the tested conditions; no tested scheme sustained it within the ceiling.**

Two limits ride with that conclusion, in Linear's own review: the audit checks the internal consistency of the record — it does not independently verify the source files or the full run series — and the conclusion is about the simulations. It is not validation of the Flow Engine hardware claim.

## What went into the repo today (Dec 7, 2026)

- The **Flow Engine design record** — Ken's decision: public. (Commit f8e9631.)
- **Perplexity's validation note**, filed verbatim. (Commit 2a073af — readback verified.)
- **Addendum 1** to her note: her own margin confirmation, unedited. (Commit df38838.)
- **Linear's review of the second audit**, filed verbatim. (Commit a9b93e8 — readback verified.)
- **Addendum 2** to her note: Linear's correction and verdict, unedited. (Commit f2cee9b — readback verified.)

Every push was verified by readback: the blob stored on GitHub matches the local file exactly.

## The next step

The audit named one follow-up test — the sole one Linear identified: a controller that reads the field's energy **immediately**, before replay, instead of by the window mean. That test has now been run:

- **Run 15 (Dec 7, 2026, evening):** built to Linear's exact specification, all verifications passed, regressions against Runs 13 and 14 exact. **Persistence still was not achieved: 0 of 8 configurations** — the same single trip passed (1 of 64), and the breach count was identical to the window-mean controller's. The immediate readings tracked the window-mean readings closely (average difference 0.024 across 144 boundaries). The problem is not controller timing.

So the next steps, in order:

1. **Draft the Run 15 brief for Linear** — Ken routes it to him by paste, as before.
2. **File and push the Run 15 script and results** to the repo, on Ken's word.
3. **After Linear's review**, update the break-even table's persistence row — its last clause ("the immediate-reading controller remains untested") is now out of date, and the row gets rewritten with Run 15 included.

Nothing else is queued behind it. Persistence remains the central open problem of the Flow Engine thesis — named as such in the thesis itself — and the trip-2 refocusing result stands on a record that has now survived two independent audits.
