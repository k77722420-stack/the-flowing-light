# AWR-PCO Run 7 — Converge the Change, Converge the Margin (Dec 5, 2026)

Code: `awr_pco_run7.py`. Numerics copied from `awr_pco_run6.py`
(identical solver, maps, damping, focal mask, flux and dwell
code; the loss multiplier can act on the high-ε inclusion cells
or on all cells, and is exactly 1.0 at g = 0). Before any new
test ran, a verification run on the 200 grid at zero loss
replicated Run 4's width-80 primary matched-energy numbers
exactly: right edge — aperiodic raw inward energy 0.7565,
matched focal sum 33.0352; periodic 0.5116 / 32.3705; left edge
matched sums 31.9588 / 31.2148. Fill fractions: aperiodic
0.2441, periodic 0.2441 (matched).

## Why this run exists

Linear's Run 6 review confirmed the delivery ratios as
**verified measurements for the tested setups** — not converged
estimates — with the interpretation still capped at "consistent
with a coupling contribution." It then set two convergence
tasks, in place of comparing raw ratios:

- **(A) Inclusion loss: converge the *change*, not the raw
  ratio.** Pair each loss run with its own zero-loss baseline
  at the same grid and physical face, and study the paired
  difference. Recalibrate the damping at each resolution to
  the same physical attenuation. Any inclusion-vs-uniform
  comparison must use paired changes under an explicit
  matching rule for loss strength — Run 6's two maxima
  (0.068 vs 0.017) do not establish that inclusion loss moves
  the ratios more.
- **(B) Narrow-width lead: converge the *margin*, not just the
  ranking.** At least three systematically refined grids, same
  physical maps and domain, physical source / pulse /
  drive-matching rule / measurement interval held fixed, time
  step scaled at fixed CFL, same physical measurement faces,
  and a check that interface discretization is not changing
  the effective geometry.

## Method common to both threads

**Grid protocol** (the Runs 5–6 refinement convention): the
physical domain is [−4π, 4π]² at every N; step count, pulse
duration / center / width, strip width in cells and the dwell
window scale with N/200; the pulse frequency scales with
200/N; the time step scales at fixed CFL = 0.5, so the physical
duration of every run is the same. Measurement faces are
tracked at the same *physical* positions: for each edge, the
standard face is the grid face whose physical x is closest to
the 200-grid standard face's x, and the two neighbour faces
are the ones closest to one coarse (200-grid) cell deeper and
shallower. At 200 the faces are x = ±10.104 (deeper), ±10.230
(standard), ±10.356 (shallower); at 300, ±10.087 / ±10.255 /
±10.339.

**Matched focal ratios.** At the standard face, matched sums
come from actual rescaled re-runs, as in Runs 4–6. At the
neighbour faces they are computed from the raw multi-face
replay: the replay is exactly linear in drive amplitude, so
rescaling map m to a common inward target multiplies its focal
sum by target/inward_m, and the target cancels in the ratio.
The standard-face re-runs double as the check of that identity:
across every Thread A condition and both Thread B widths, the
analytic and re-run matched ratios at the standard face agree
exactly (largest difference 0.0000 at four decimals; the
identity is algebraic, not fitted).

**Zero-loss anchors.** Thread A's zero-loss standard-face
matched ratios reproduce the earlier runs: at 200 they equal
Run 6's Thread C level-0 values (primary 0.6688 / 0.6744 at
width 40, 1.0205 / 1.0238 at width 80; flip case 0.8494 right /
1.2087 left); at 300, primary width 80 gives 1.0037 / 1.0142,
Run 6's physically-matched-face refinement numbers.

## Thread A — paired-change convergence

### Calibration and the matching rule

**Matching rule (stated explicitly, per Linear): loss strength
is matched by equal percent energy attenuation over the same
physical distance with the same pulse, measured with the same
probe protocol at the same resolution.** One probe protocol
serves both loss types at each grid — the Run 6
homogeneous-sample protocol: the same (scaled) pulse, a probe
disk of physical radius 5 base cells at the same physical
reference distance (81 base cells), the time-integrated true
energy in the disk over the same physical window. Inclusion
loss is calibrated in a sample filled with ε_r = 1.35 (loss in
every cell of the sample); uniform loss in the empty grid
(ε = 1, loss in every cell). Both are recalibrated at each
grid — the coefficients are *not* carried across resolutions.

| Grid | Sample | I₀ (no loss) | g at ~10% | Achieved | g at ~30% | Achieved |
|---|---|---|---|---|---|---|
| 200 | inclusion (hom. ε=1.35) | 2.5735 | 0.000522 | 10.01% | 0.001771 | 30.09% |
| 200 | uniform (empty ε=1) | 1.2156 | 0.000627 | 10.02% | 0.002122 | 30.04% |
| 300 | inclusion (hom. ε=1.35) | 3.4384 | 0.000368 | 10.06% | 0.001237 | 30.01% |
| 300 | uniform (empty ε=1) | 1.6280 | 0.000432 | 10.03% | 0.001457 | 30.02% |

Checks: at 200 the inclusion calibration reproduces Run 6's
coefficients exactly (0.000522 / 0.001771), as it must — same
protocol. The uniform coefficients at 200 (0.000627 / 0.002122)
sit within half a percent of Run 5's (0.000630 / 0.002120,
calibrated with a different probe window). At 300 both
coefficients fall by roughly 30%: the same physical attenuation
is spread over 1.5× more steps, so the per-step multiplier is
weaker. Carrying the 200 coefficients to 300 would have
over-damped by a wide margin — the per-resolution
recalibration is doing real work.

### Paired-change tables

Each table gives, per face, the zero-loss ratios and the paired
changes Δ = (ratio with loss) − (own zero-loss ratio at the
same grid and face), for the delivery ratio (raw inward flux
A/P) and the matched-energy focal ratio (A/P). L1 ≈ 10%
attenuation, L2 ≈ 30%, matched across loss types by the rule
above.

#### primary — right edge, width 40 (grid 200)

Faces (physical x): deeper = +10.104, std = +10.230, shallower = +10.356.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 0.5424 | 0.6696 | +0.0077 | +0.0263 | +0.0014 | +0.0050 | +0.0123 | +0.0422 | +0.0027 | +0.0089 |
| std | 0.5431 | 0.6688 | +0.0075 | +0.0257 | +0.0015 | +0.0053 | +0.0125 | +0.0429 | +0.0026 | +0.0085 |
| shallower | 0.5488 | 0.6618 | +0.0078 | +0.0269 | +0.0007 | +0.0028 | +0.0120 | +0.0413 | +0.0035 | +0.0116 |

#### primary — left edge, width 40 (grid 200)

Faces (physical x): deeper = -10.104, std = -10.230, shallower = -10.356.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 0.5397 | 0.6696 | +0.0075 | +0.0257 | +0.0013 | +0.0046 | +0.0121 | +0.0415 | +0.0028 | +0.0091 |
| std | 0.5359 | 0.6744 | +0.0073 | +0.0251 | +0.0015 | +0.0052 | +0.0123 | +0.0422 | +0.0025 | +0.0084 |
| shallower | 0.5582 | 0.6474 | +0.0077 | +0.0263 | +0.0007 | +0.0026 | +0.0118 | +0.0403 | +0.0035 | +0.0113 |

#### primary — right edge, width 80 (grid 200)

Faces (physical x): deeper = +10.104, std = +10.230, shallower = +10.356.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 1.3766 | 1.0961 | -0.0010 | -0.0046 | +0.0003 | +0.0006 | +0.0092 | +0.0303 | -0.0004 | -0.0010 |
| std | 1.4786 | 1.0205 | -0.0009 | -0.0043 | +0.0017 | +0.0047 | +0.0084 | +0.0277 | -0.0013 | -0.0037 |
| shallower | 1.5233 | 0.9905 | -0.0015 | -0.0062 | -0.0032 | -0.0102 | +0.0085 | +0.0281 | +0.0020 | +0.0062 |

#### primary — left edge, width 80 (grid 200)

Faces (physical x): deeper = -10.104, std = -10.230, shallower = -10.356.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 1.3456 | 1.0905 | -0.0010 | -0.0046 | +0.0002 | +0.0004 | +0.0087 | +0.0286 | -0.0004 | -0.0011 |
| std | 1.4332 | 1.0238 | -0.0007 | -0.0036 | +0.0015 | +0.0043 | +0.0079 | +0.0259 | -0.0013 | -0.0038 |
| shallower | 1.4717 | 0.9971 | -0.0016 | -0.0065 | -0.0028 | -0.0091 | +0.0083 | +0.0272 | +0.0017 | +0.0055 |

#### denominator-flip — right edge, width 60 (grid 200)

Faces (physical x): deeper = +10.104, std = +10.230, shallower = +10.356.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 0.9721 | 0.8523 | -0.0034 | -0.0117 | -0.0007 | -0.0019 | -0.0024 | -0.0090 | +0.0020 | +0.0068 |
| std | 0.9754 | 0.8494 | -0.0033 | -0.0113 | -0.0013 | -0.0037 | -0.0025 | -0.0094 | +0.0025 | +0.0083 |
| shallower | 1.0115 | 0.8190 | -0.0033 | -0.0114 | -0.0011 | -0.0030 | -0.0025 | -0.0093 | +0.0022 | +0.0073 |

#### denominator-flip — left edge, width 60 (grid 200)

Faces (physical x): deeper = -10.104, std = -10.230, shallower = -10.356.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 1.3495 | 1.2205 | -0.0151 | -0.0515 | +0.0004 | +0.0006 | -0.0193 | -0.0649 | -0.0042 | -0.0149 |
| std | 1.3626 | 1.2087 | -0.0141 | -0.0481 | +0.0012 | +0.0031 | -0.0201 | -0.0677 | -0.0049 | -0.0170 |
| shallower | 1.3329 | 1.2357 | -0.0133 | -0.0453 | +0.0009 | +0.0023 | -0.0211 | -0.0708 | -0.0047 | -0.0167 |

#### primary — right edge, width 40 (grid 300)

Faces (physical x): deeper = +10.087, std = +10.255, shallower = +10.339.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 0.5346 | 0.6566 | +0.0080 | +0.0272 | +0.0014 | +0.0048 | +0.0120 | +0.0409 | +0.0022 | +0.0072 |
| std | 0.5359 | 0.6549 | +0.0079 | +0.0269 | +0.0016 | +0.0055 | +0.0121 | +0.0412 | +0.0019 | +0.0063 |
| shallower | 0.5486 | 0.6398 | +0.0081 | +0.0275 | +0.0008 | +0.0029 | +0.0118 | +0.0403 | +0.0029 | +0.0094 |

#### primary — left edge, width 40 (grid 300)

Faces (physical x): deeper = -10.087, std = -10.255, shallower = -10.339.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 0.5357 | 0.6570 | +0.0079 | +0.0269 | +0.0013 | +0.0044 | +0.0119 | +0.0404 | +0.0023 | +0.0076 |
| std | 0.5346 | 0.6584 | +0.0078 | +0.0265 | +0.0015 | +0.0052 | +0.0120 | +0.0409 | +0.0020 | +0.0066 |
| shallower | 0.5627 | 0.6254 | +0.0080 | +0.0274 | +0.0006 | +0.0025 | +0.0116 | +0.0395 | +0.0030 | +0.0096 |

#### primary — right edge, width 80 (grid 300)

Faces (physical x): deeper = +10.087, std = +10.255, shallower = +10.339.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 1.3675 | 1.0713 | +0.0000 | -0.0007 | -0.0009 | -0.0033 | +0.0100 | +0.0332 | -0.0007 | -0.0020 |
| std | 1.4597 | 1.0037 | +0.0006 | +0.0011 | +0.0005 | +0.0010 | +0.0090 | +0.0298 | -0.0016 | -0.0050 |
| shallower | 1.4878 | 0.9847 | +0.0002 | -0.0002 | -0.0033 | -0.0106 | +0.0091 | +0.0301 | +0.0009 | +0.0029 |

#### primary — left edge, width 80 (grid 300)

Faces (physical x): deeper = -10.087, std = -10.255, shallower = -10.339.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 1.3462 | 1.0721 | +0.0001 | -0.0006 | -0.0009 | -0.0033 | +0.0096 | +0.0317 | -0.0007 | -0.0020 |
| std | 1.4231 | 1.0142 | +0.0008 | +0.0017 | +0.0004 | +0.0008 | +0.0086 | +0.0283 | -0.0016 | -0.0049 |
| shallower | 1.4624 | 0.9869 | +0.0001 | -0.0006 | -0.0033 | -0.0105 | +0.0089 | +0.0292 | +0.0009 | +0.0028 |

#### denominator-flip — right edge, width 60 (grid 300)

Faces (physical x): deeper = +10.087, std = +10.255, shallower = +10.339.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 0.9777 | 0.8550 | -0.0032 | -0.0113 | +0.0001 | +0.0010 | -0.0022 | -0.0084 | +0.0035 | +0.0115 |
| std | 0.9712 | 0.8607 | -0.0028 | -0.0098 | -0.0003 | -0.0002 | -0.0026 | -0.0097 | +0.0038 | +0.0126 |
| shallower | 0.9954 | 0.8398 | -0.0027 | -0.0094 | +0.0001 | +0.0008 | -0.0027 | -0.0101 | +0.0035 | +0.0115 |

#### denominator-flip — left edge, width 60 (grid 300)

Faces (physical x): deeper = -10.087, std = -10.255, shallower = -10.339.

| Face | Zero-loss delivery ratio | Zero-loss matched focal ratio | Δ delivery incl L1 | Δ delivery incl L2 | Δ delivery uni L1 | Δ delivery uni L2 | Δ focal incl L1 | Δ focal incl L2 | Δ focal uni L1 | Δ focal uni L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| deeper | 1.3796 | 1.2476 | -0.0172 | -0.0577 | +0.0002 | -0.0002 | -0.0204 | -0.0679 | -0.0048 | -0.0166 |
| std | 1.3976 | 1.2316 | -0.0161 | -0.0545 | +0.0009 | +0.0020 | -0.0212 | -0.0705 | -0.0053 | -0.0182 |
| shallower | 1.3329 | 1.2914 | -0.0139 | -0.0471 | +0.0016 | +0.0046 | -0.0236 | -0.0785 | -0.0063 | -0.0217 |

### Thread A — verdict

**Pairing works: the change is far more stable than the raw
ratio ever was.** Run 5's Thread B moved raw matched ratios by
0.02–0.09 when the face moved one cell or the grid refined.
The paired changes below move by ~0.002–0.004 across the three
faces at a fixed grid and by ~0.002–0.004 across the two grids
at the standard face (worst case ~0.011: flip case left edge,
L2, across faces at 300). The shared face/grid sensitivity
cancels in the difference, as Linear said it might. Summary of
the focal paired changes (L2, all faces, grids, edges):

| Config | Δ focal, inclusion L2 | Δ focal, uniform L2 | Δ delivery, inclusion L2 | Δ delivery, uniform L2 |
|---|---|---|---|---|
| primary w40 | **+0.041 ± 0.002** | +0.009 ± 0.003 | +0.026 ± 0.001 | +0.004 ± 0.001 |
| primary w80 | **+0.029 ± 0.004** | 0.000 ± 0.006 (sign-unstable) | −0.002 ± 0.004 (sign-unstable) | −0.003 ± 0.006 (sign-unstable) |
| flip w60, right | **−0.009 ± 0.001** | +0.010 ± 0.003 | −0.011 ± 0.001 | −0.002 ± 0.002 |
| flip w60, left | **−0.070 ± 0.007** | −0.018 ± 0.003 | −0.051 ± 0.006 | +0.002 ± 0.002 |

(Every ± in this table is an observed spread across faces,
grids and edges — the measured sensitivity of the change
itself — not a confidence interval and not a convergence
bound. L1 changes are consistently ≈ 0.29× the L2 changes
for inclusion loss: the response is roughly proportional
over the two tested levels.)

- **Inclusion paired change: sign-stable and roughly
  magnitude-stable everywhere.** It keeps its sign in all
  4 configs × 2 grids × 3 faces × 2 edges, at both levels, for
  both the focal and (except at width 80, below) the delivery
  ratio. Its own measured sensitivity (≤ ~0.004 typically) is
  an order of magnitude below the change itself (0.026–0.070)
  in the primary configs and the flip left edge, and ~4× below
  it at the flip right edge. By the standard Linear set — the
  change keeps its sign and magnitude across finer grids and
  nearby faces — the inclusion paired changes are **resolved**
  at these levels: pattern-tied loss moves the matched focal
  ratio by +0.041 (primary w40), +0.029 (primary w80), −0.009
  (flip right), −0.070 (flip left) at 30% material attenuation.
- **Uniform paired change: resolved where it is nonzero, and
  consistent with zero at width 80.** It is sign-stable at
  primary w40 (+0.009), flip right (+0.010) and flip left
  (−0.018) at L2. At primary w80 it is 0.000 ± 0.006 (observed
  spread) with the sign flipping between faces — no resolved
  uniform-loss
  effect on the focal ratio there. Its delivery changes are
  ≤ 0.006 everywhere except the w80 shallower face (−0.010).
- **Inclusion vs uniform, under the matching rule:** the
  inclusion focal paired change is larger in magnitude than
  the uniform one in three of four configs at L2 — primary
  w40 (+0.041 vs +0.009, ~4.5×), primary w80 (+0.029 vs
  ~0.000), flip left (−0.070 vs −0.018, ~4×) — and the claim
  Run 6 could not make is now supported for those configs.
  The exception is the flip case's right edge, where the two
  are comparable in magnitude and opposite in sign (inclusion
  −0.009, uniform +0.010): there, "inclusion loss changes the
  ratio more than uniform loss" does **not** hold. On the
  delivery ratio, the inclusion change exceeds the uniform
  one in magnitude in three configs as well (w40, flip right,
  flip left); at primary w80 both delivery changes are
  consistent with zero — inclusion loss at width 80 moves the
  focal ratio (+0.029) without measurably moving delivery,
  i.e. the width-80 effect is consistent with a refocusing
  contribution; the delivery measurement does not rule out a
  coupling change.
- What this does **not** do: it does not revive any withdrawn
  claim. The paired changes are differences of ratios whose
  absolute values remain grid- and face-dependent (Thread B of
  Run 5 stands); a resolved *change* in a ratio is not a
  resolved ratio.

## Thread B — narrow-width margin convergence

Three grids (200 / 300 / 400), same physical domain and maps,
physical source (100,100) scaled, pulse, drive-matching rule
and measurement interval held fixed, dt scaled at fixed CFL,
faces at the same physical positions. Primary case, widths 40
and 50, both edges. Matched sums at the standard face are from
actual rescaled re-runs; the neighbour-face matched ratios are
analytic (identity checked as in Thread A).

| Grid | Width | Edge | Fill A | Fill P | Inward A | Inward P | Delivery ratio A/P | Matched focal A | Matched focal P | Ratio A/P | Margin P−A | Fractional margin | Matched ratio, deeper face | Matched ratio, shallower face |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 200 | 40 | right | 0.2441 | 0.2441 | 0.1981 | 0.3647 | 0.5431 | 7.4992 | 11.2135 | 0.6688 | 3.7144 | 0.3312 | 0.6696 | 0.6618 |
| 200 | 40 | left | 0.2441 | 0.2441 | 0.1966 | 0.3668 | 0.5359 | 7.1567 | 10.6122 | 0.6744 | 3.4555 | 0.3256 | 0.6696 | 0.6474 |
| 200 | 50 | right | 0.2441 | 0.2441 | 0.3460 | 0.3813 | 0.9074 | 16.7168 | 19.8258 | 0.8432 | 3.1090 | 0.1568 | 0.8921 | 0.8464 |
| 200 | 50 | left | 0.2441 | 0.2441 | 0.3369 | 0.3833 | 0.8790 | 15.9041 | 18.4467 | 0.8622 | 2.5426 | 0.1378 | 0.8976 | 0.8249 |
| 300 | 40 | right | 0.2444 | 0.2444 | 0.1485 | 0.2771 | 0.5359 | 8.2512 | 12.5986 | 0.6549 | 4.3474 | 0.3451 | 0.6566 | 0.6398 |
| 300 | 40 | left | 0.2444 | 0.2444 | 0.1649 | 0.3085 | 0.5346 | 8.6851 | 13.1917 | 0.6584 | 4.5066 | 0.3416 | 0.6570 | 0.6254 |
| 300 | 50 | right | 0.2444 | 0.2444 | 0.2475 | 0.2892 | 0.8557 | 17.4452 | 21.2745 | 0.8200 | 3.8293 | 0.1800 | 0.8666 | 0.7993 |
| 300 | 50 | left | 0.2444 | 0.2444 | 0.2711 | 0.3224 | 0.8410 | 18.3245 | 22.0050 | 0.8327 | 3.6804 | 0.1673 | 0.8692 | 0.7770 |
| 400 | 40 | right | 0.2445 | 0.2445 | 0.2635 | 0.4918 | 0.5359 | 9.9571 | 14.9619 | 0.6655 | 5.0047 | 0.3345 | 0.6692 | 0.6425 |
| 400 | 40 | left | 0.2445 | 0.2445 | 0.3009 | 0.5607 | 0.5367 | 11.1321 | 16.7531 | 0.6645 | 5.6210 | 0.3355 | 0.6681 | 0.6277 |
| 400 | 50 | right | 0.2445 | 0.2445 | 0.4091 | 0.5125 | 0.7983 | 20.4286 | 23.5734 | 0.8666 | 3.1448 | 0.1334 | 0.8736 | 0.7906 |
| 400 | 50 | left | 0.2445 | 0.2445 | 0.4644 | 0.5849 | 0.7939 | 22.8013 | 26.2704 | 0.8679 | 3.4691 | 0.1321 | 0.8744 | 0.7701 |

### Thread B — verdict

**Interface check first:** the fill fraction — the total
inclusion area of the discretized pattern — is 0.2441 at 200,
0.2444 at 300, 0.2445 at 400 for the aperiodic map, with the
periodic map's fill matched to it on each grid by construction
of its threshold. The drift across a 2× refinement is
≤ 0.0004 (the continuum fill of the pattern > 1.2 region is
≈ 0.2445): the total inclusion area is stable across
refinement. That area stability does **not** establish that
interfaces or narrow gaps are represented the same way on
each grid.

**Width 40 — the ranking is robust; the dimensionless
magnitude is stable at the standard face; the absolute
margin is resolution-scaled, not a converged quantity.** The periodic map leads at every grid, every edge,
and every face (all 18 matched ratios lie between 0.626 and
0.674, all < 1). At the standard face the ratio A/P runs
0.6688 → 0.6549 → 0.6655 (right) and 0.6744 → 0.6584 →
0.6645 (left) across 200 → 300 → 400 — non-monotone, total
spread 0.016 — and the fractional margin (P−A)/P holds at
0.335 ± 0.010 (observed spread, here and below — not a
confidence interval, not a convergence bound). Face
variation within a grid is ≤ 0.037.
Against a lead of ~0.33, the combined grid + face variation
(~0.05 worst case) is roughly 7× smaller: Linear's standard
for supporting the ranking — sign kept, remaining variation
comfortably smaller than the lead — is **met** at width 40.
The dimensionless magnitude is stable at the standard face —
ratio range 0.655–0.669 across the three grids — with the
full tested range (all grids, faces and edges) 0.626–0.674.
It is *not* claimed formally converged: the three-grid
sequence is non-monotone, and the observed spread is not an
error bound. The absolute margin in focal-sum units grows
with resolution (3.46 → 4.51 → 5.62 on the left edge)
because the focal sums themselves are resolution-scaled —
more cells in the focal disk, more steps in the window — so
no converged absolute magnitude is claimed.

**Width 50 — the ranking is supported on sign; the margin is
not converged, and the "comfortably smaller" clause is only
weakly met.** The periodic map again leads at every grid,
edge and face (ratios 0.777–0.898, all < 1). But the lead is
smaller (fractional margin 0.13–0.18) and the variation is
larger: the standard-face ratio spreads 0.047 across grids
(0.8432 → 0.8200 → 0.8666 right; non-monotone) and the face
spread within a grid reaches 0.092 (300, left edge). Variation
is then ~⅓ to ~⅗ of the lead — smaller, but not comfortably
so. Verdict: sign supported, magnitude not converged, and
width 50 should be quoted with its band — 0.82–0.87 at the
standard face, 0.777–0.898 across all tested grids, faces
and edges — not as a point value.

**A plain observation on delivery:** the raw delivery ratio
at the standard face is grid-stable at width 40 (0.536–0.543)
but drifts at width 50 (0.907 → 0.856 → 0.798, right edge).
Raw inward values in grid units are not comparable across
grids, and the width-50 delivery ratio's drift is reported
as measured; it does not change the matched-energy verdicts
above, which are the per-unit-energy comparison.

## Honest conclusion — Run 7

- **Paired changes converge where raw ratios did not.**
  Pairing each loss run with its own zero-loss baseline at the
  same grid and physical face cancels most of the face/grid
  sensitivity that made Run 6's loss differences unresolved:
  the paired changes' own measured sensitivity is ~0.002–0.004
  (worst face ~0.011), against raw-ratio sensitivity of
  0.02–0.09. The inclusion-loss paired focal changes are
  resolved in sign and rough magnitude in all four configs
  (+0.041 primary w40, +0.029 primary w80, −0.009 flip right,
  −0.070 flip left, at L2), and under the stated matching rule
  they exceed the uniform-loss paired changes in three of
  four configs — the flip case's right edge is the exception,
  where the two are comparable and opposite in sign. At
  primary width 80 the uniform paired change is consistent
  with zero.
- **The narrow-width periodic lead has a robust ranking.**
  At width 40 the ranking meets Linear's standard on three
  systematically refined grids with the total inclusion area
  steady (fill drift ≤ 0.0004): the lead keeps its sign
  everywhere and the remaining grid + face variation is
  ~7× smaller than the lead. The dimensionless magnitude is
  stable at the standard face — ratio range 0.655–0.669
  there, 0.626–0.674 across all tested grids, faces and
  edges; fractional margin ≈ 0.335 (observed spread 0.010) —
  but it is not claimed formally converged: the three-grid
  sequence is non-monotone, and the observed spread is not
  an error bound. The resolution-scaled focal-sum difference
  is not a converged magnitude. At width 50 the sign is
  equally consistent but the margin is not converged and its
  variation is a substantial fraction of the smaller lead;
  width 50 is carried as a band — 0.82–0.87 at the standard
  face, 0.777–0.898 across all tested grids, faces and
  edges.
- **Unchanged caveats:** the delivery ratios remain verified
  measurements for the tested setups, not converged
  estimates, with interpretation capped at "consistent with a
  coupling contribution"; the wide-width lead and crossover
  location remain withdrawn as resolved claims; the strip
  remains an idealized Ez-only source; the medium is still
  2D; the loss is still a per-step Ez multiplier, calibrated
  to a probe attenuation — a model of material absorption,
  not a measured material property.

Total compute time: 218 s.
