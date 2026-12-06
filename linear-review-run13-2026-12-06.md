# Linear — Run 13 review (Dec 6, 2026)

1. **Accepted as scored.** All 32 level–configuration pairs passed the trip-2 dwell criteria, 30 of 32 also met the energy ceiling, 0 of 32 passed the all-trips persistence criterion. Uniform loss made bounded trip-2 refocusing possible in the configuration that missed the ceiling at retention 1.00 and 0.90. It did not produce bounded, sustained refocusing at any tested level.
2. **The two isolated passes get exactly that weight.** They show both dwell thresholds and the ceiling can be met after trip 2: once each, at trip 3, in the two aperiodic width-40 configurations at retention 0.50. Neither configuration repeated the pass later. Worth reporting; not evidence of persistence.
3. **Run 14 — the fixed-budget question is answered over the tested loss range. If one more test is run, choose FIELD-FEEDBACK BUDGETING over heavier loss** (heavier loss is a valid separate experiment but weakens the trip-1 reference and muddies interpretation). Spec:
   - Hold retention at the already-tested **0.50**; keep all eight configurations and all three arms.
   - Pre-commit ONE controller before inspecting any new focal dwell. Same rule and parameters in the fresh and scrambled arms, each arm's own **pre-replay** field energy as input.
   - Start from the existing drive-budget cap; **taper** the budget as energy approaches a pre-set **guard** below the 2.0× ceiling; budget = **zero** at or above the guard.
   - Specify in advance: the measurement instant, the taper, the guard, and the skip rule.
   - Ceiling and dwell scoring unchanged: a controller that stays under the ceiling but loses the focus still fails.
   - Log the realized budgets in both arms; once their energy histories diverge, the later comparison tests the two **closed-loop policies**, not phase alone at equal applied drive.
   - A pass would show sustained **active** refocusing under the tested conditions, not passive persistence.
4. **Two phrase narrowings — APPLIED to run13-uniform-loss-results-2026-12-06.md, Dec 6:**
   - "Loss improved bounded trip-2 headroom across the tested levels" (not a claim of monotonic improvement in every configuration).
   - "The per-trip input outruns the leak" → "under fixed-budget replay, field energy exceeded the ceiling at every tested retention level" (what was measured; leaves the equilibrium/feedback questions open).
