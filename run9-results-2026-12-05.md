# AWR-PCO Run 9 — Delivery-Spread Decomposition and the Third Geometry (Dec 5, 2026)

Code: `awr_pco_run9.py` (Part C); Part B is arithmetic on Run 8's
published tables, no new simulation. Loss is zero throughout.

---

## Section 0 — Part B: Run 8 delivery-ratio spread decomposition (re-analysis of Run 8 data)

Linear's Run 8 review (item 2) asked that the delivery ratio's
remaining sensitivity be quantified with **within-width,
within-edge grid and face spreads reported separately** — the
pooled 1.208–1.642 range mixes those effects with genuine
differences across widths and edges. Computed from the
delivery tables in `run8-results-2026-12-05.md` (Run 8's
existing data; nothing re-simulated):

**Grid spread** = max − min of the delivery ratio across the
three grids (200 / 300 / 400) at the standard face.
**Face spread** = max − min across the three faces within one
grid. All spreads below are observed spreads (max − min), not
confidence intervals and not convergence bounds.

| Width | Edge | Grid spread (std face) | Face spread @200 | Face spread @300 | Face spread @400 |
|---|---|---|---|---|---|
| 60 | right | 0.2557 | 0.1298 | 0.1045 | 0.1375 |
| 60 | left | 0.2192 | 0.1360 | 0.1234 | 0.1555 |
| 70 | right | 0.2213 | 0.1720 | 0.1447 | 0.1702 |
| 70 | left | 0.1860 | 0.1572 | 0.1462 | 0.1707 |
| 80 | right | 0.1463 | 0.1467 | 0.1203 | 0.1418 |
| 80 | left | 0.1243 | 0.1261 | 0.1162 | 0.1376 |
| 90 | right | 0.1100 | 0.1302 | 0.1083 | 0.1272 |
| 90 | left | 0.1002 | 0.1093 | 0.1019 | 0.1205 |

(Standard-face delivery ratios behind the grid spreads —
width 60, right edge: 1.4830 (200) → 1.3579 (300) → 1.2273
(400); width 90, left edge: 1.3507 → 1.3696 → 1.2694.)

Reading, stated plainly:

- **Grid spread at the standard face: 0.100–0.256** across
  width/edge pairs — as large as or larger than the face
  spread. It is largest at width 60 and shrinks with width.
  At most widths it is mostly a one-directional drift with
  refinement (the standard-face delivery ratio falls as the
  grid refines at 6 of the 8 width/edge pairs), not symmetric
  scatter.
- **Face spread: 0.102–0.172**, present at every width, edge
  and grid, with no clean width trend.
- The pooled 1.208–1.642 range (total width 0.434) therefore
  overstates neither effect alone: it is the sum of genuine
  width/edge differences plus a grid sensitivity of
  0.100–0.256 and a face sensitivity of 0.102–0.172. The
  delivery **ranking** (all 72 ratios > 1, smallest 1.208) is
  untouched by this decomposition — every individual ratio
  sits above 1 by more than either spread — but no single
  delivery **magnitude** should be quoted without its width,
  edge, grid and face attached.

---

## Run 9 — the third geometry

### Pre-registration (fixed before any Run 9 numbers were computed)

Per Linear's Run 8 review, item 3, the primary measurement
face for this run was chosen **before** the results were
looked at, on a physical justification:

> **The primary face is the strip's inner-boundary plane** —
> the plane at the strip's inner edge, where replayed energy
> passes from the aperture into the focal region. In the
> Runs 4–8 orientation this is exactly the face those runs
> called the standard face (the flux face one cell inside the
> strip column); in this run's rotated orientation it is the
> Hx face between the strip row and the first interior row.

The faces one coarse cell deeper and shallower are recorded
below as **sensitivity only**. They are never the headline,
whatever they show. Drive matching (matched inward Poynting
energy) is applied at the pre-committed face.

### Method

- **Geometry:** the primary configuration rotated 90°. The
  aperture strip runs horizontally along the top edge; the
  bottom edge is the second configuration (analogous to
  left/right). Propagation is vertical. The source and focal
  target sit on the vertical centreline at the same physical
  distances as the primary case (source at the domain
  centre). Both maps are built in the rotated frame — the
  `make_maps` output transposed, so the aperiodic pattern and
  the periodic lattice rotate consistently with the
  configuration — fill-matched as before (fill 0.2441 at
  200, 0.2444 at 300, both maps).
- **Widths 40 / 60 / 80** (physical, 200-grid cell units,
  scaled per grid). **Grids 200 / 300**, Runs 5–7 refinement
  convention (same physical domain, dt at fixed CFL = 0.5).
  Zero loss.
- **Verification, before anything new ran.** (1) The Run 8
  code path (definitions exec'd from `awr_pco_run8.py`)
  replicated Run 4's width-80 primary matched numbers
  exactly (inward 0.7565 / 0.5116; matched focal sums
  33.0352 / 32.3705). (2) The rotated Run 9 machinery, run on
  the transposed configuration (top edge, width 80, 200
  grid), reproduced the same four numbers exactly. During
  development this check caught a real sign error in the
  rotated inward-flux convention (S_y enters with the
  opposite sign to S_x); the fix is documented in the code.
- **Matching and identity check:** matched re-runs at the
  pre-committed face agree with the analytic matched ratios
  to all four printed decimals in all 12 configurations.
  (As Linear noted for Run 8: that agreement validates the
  normalization calculation in the cases checked, not the
  choice of face.)

### Tables

Ratios are aperiodic / periodic. **Pre** = the pre-committed
inner-boundary face (the headline). Deeper/shallower are
sensitivity rows. Face positions (physical y): grid 200 —
deeper ±10.104, pre ±10.230, shallower ±10.356; grid 300 —
deeper ±10.171, pre ±10.255, shallower ±10.339.

Delivery ratio (raw-replay inward flux A/P):

| Grid | Width | Edge | Deeper | **Pre** | Shallower |
|---|---|---|---|---|---|
| 200 | 40 | top | 0.5424 | **0.5431** | 0.5488 |
| 200 | 40 | bottom | 0.5397 | **0.5359** | 0.5582 |
| 200 | 60 | top | 1.3532 | **1.4830** | 1.4760 |
| 200 | 60 | bottom | 1.3214 | **1.4276** | 1.4574 |
| 200 | 80 | top | 1.3766 | **1.4786** | 1.5233 |
| 200 | 80 | bottom | 1.3456 | **1.4332** | 1.4717 |
| 300 | 40 | top | 0.5365 | **0.5359** | 0.5486 |
| 300 | 40 | bottom | 0.5375 | **0.5346** | 0.5627 |
| 300 | 60 | top | 1.2512 | **1.3579** | 1.3548 |
| 300 | 60 | bottom | 1.2328 | **1.3200** | 1.3586 |
| 300 | 80 | top | 1.3610 | **1.4597** | 1.4878 |
| 300 | 80 | bottom | 1.3393 | **1.4231** | 1.4624 |

Matched focal ratio (matched inward Poynting energy at each
face, A/P):

| Grid | Width | Edge | Deeper | **Pre** | Shallower |
|---|---|---|---|---|---|
| 200 | 40 | top | 0.6696 | **0.6688** | 0.6618 |
| 200 | 40 | bottom | 0.6696 | **0.6744** | 0.6474 |
| 200 | 60 | top | 1.0711 | **0.9774** | 0.9820 |
| 200 | 60 | bottom | 1.0743 | **0.9944** | 0.9740 |
| 200 | 80 | top | 1.0961 | **1.0205** | 0.9905 |
| 200 | 80 | bottom | 1.0905 | **1.0238** | 0.9971 |
| 300 | 40 | top | 0.6542 | **0.6549** | 0.6398 |
| 300 | 40 | bottom | 0.6548 | **0.6584** | 0.6254 |
| 300 | 60 | top | 1.0185 | **0.9385** | 0.9406 |
| 300 | 60 | bottom | 1.0243 | **0.9565** | 0.9294 |
| 300 | 80 | top | 1.0765 | **1.0037** | 0.9847 |
| 300 | 80 | bottom | 1.0776 | **1.0142** | 0.9869 |

### The symmetry fact, stated before the answers

Rotating the configuration **and both maps together** produces
the exact transpose of the original problem, and the solver's
Ez observables are invariant under that transposition. This
was verified, not assumed: at the pre-committed face and the
shallower face, every Run 9 ratio reproduces the corresponding
Run 8 standard/shallower-face ratio to within 5×10⁻⁵ (Run 8's
tables are printed to four decimals). The one systematic
exception is the 300-grid **deeper** sensitivity face: Run 8
chose it as the face closest in physical position to the
200-grid deeper face (two cells in from the standard face at
300), while Run 9 takes it one cell from the pre-committed
face by construction — a slightly different physical plane,
where the values differ by up to 0.007. No conclusion below
depends on that difference.

The consequence must be stated plainly: **Run 9's headline
numbers are not independent evidence.** They are Run 8's
measurement in the rotated frame, and they could not have
come out otherwise. What Run 9 establishes is (a) the rotated
machinery is verified end-to-end, and (b) Linear's three
questions, asked in the rotated frame, receive the same
answers as in the original frame — by symmetry, not by new
physics. A genuinely independent third geometry would need a
configuration that is **not** a symmetry of the original
(e.g. a source off the centreline, or an aperture placement
unrelated by rotation/reflection to the tested ones). That
test remains unrun.

### Answers to Linear's three questions

**(1) Does the delivery ranking recur at the pre-committed
face?** At widths 60 and 80, yes: the aperiodic delivery
ratio is above 1 in all 8 configurations (1.3200–1.4830).
At width 40, **no**: the ratio is 0.5346–0.5431 — the
periodic map delivers more inward energy, at both grids and
both edges. The delivery ranking recurs exactly where it
held in the original geometry and fails exactly where it
failed there (Run 7 reported the same width-40 raw delivery
ratios, 0.535–0.543, in the original frame).

**(2) Does face dependence recur?** Yes. At widths 60 and 80
the focal ordering flips across the neighbouring faces in
every configuration: the deeper face gives aperiodic ordering
(all 8 ratios 1.0185–1.0961), while the shallower face gives
periodic ordering in all 8 (0.9294–0.9971) and the
pre-committed face flips between the two widths (periodic at
width 60, aperiodic at width 80 — see question 3). At
width 40 there is no flip — the periodic ordering holds at
all three faces on both grids and edges (0.6254–0.6744).
Face dependence is a property of the wide widths in this
geometry, exactly as in the original frame, and it is now
documented at a face chosen before the results existed.

**(3) Focal ordering at the pre-committed face:**

- **Width 40: periodic, everywhere** — 0.6549 / 0.6584 (300),
  0.6688 / 0.6744 (200). The robust narrow-width ranking,
  unchanged.
- **Width 60: periodic, everywhere** — 0.9385–0.9944, all
  four ratios below 1, margins 0.006–0.062.
- **Width 80: aperiodic, everywhere** — 1.0037–1.0238, all
  four ratios above 1, margins 0.004–0.024 — inside the face
  sensitivity documented in question (2), so this ordering
  is reported at the pre-committed face only, not as a
  face-independent result.

### Honest conclusion — Run 9

- The pre-committed-face protocol works as intended: the
  headline face was fixed by a physical argument before the
  run, and the answers above are quoted at that face, with
  the face dependence carried alongside as a finding rather
  than shopped away.
- By the transposition symmetry, those answers are the
  original geometry's answers restated in the rotated frame
  — a verification of the machinery and of the protocol, not
  a generality test. The generality question Linear posed
  remains open and now has a sharper form: the next geometry
  must break the symmetry (off-centreline source or a
  non-symmetry-related aperture), or it will only re-measure
  what Runs 4–8 already measured.
- Nothing in this run changes any standing claim: the
  width-40 periodic ranking stands; no face-independent
  crossover was resolved over widths 60–90 (Run 8, as
  corrected); the delivery ranking is strengthened across
  the tested setups at widths 60–80 and does not hold at
  width 40; delivery magnitudes are not converged estimates;
  the coupling interpretation is not strengthened.

Total compute time: 28.0 s (including both verifications).
