"""
AWR-PCO Run 14 - Field-Feedback Budgeting (directed by Ken
Blum, Dec 6, 2026; design is Linear's spec from his Run 13
review, linear-review-run13-2026-12-06.md item 3).

QUESTION: Runs 10-13 mapped the toroidal rig's energy
problem. Circulation alone conserves energy and loses the
refocus in one circuit (Run 10); per-trip re-conjugation
restores the focus at trip 2 (active refocusing, Runs
11-13) but, under a FIXED per-trip drive budget, field
energy exceeded the ceiling at every tested retention
level (Runs 12-13): the budget restrained accumulation
without bounding it, because nothing in the rule looked
at the field it was adding to. Linear's next test, chosen
over heavier loss: keep the leaky rig at retention 0.50
and make the replay budget FEED BACK on the field - taper
the budget as the field energy approaches a guard below
the ceiling, to zero at the guard - and see whether a
self-metering loop can hold BOTH the focus and the bound.

RIG: the Run 13 rig at retention 0.50 ONLY - uniform loss
with Run 13's calibrated gammas (grid 200:
gamma = 0.0008660587301657641; grid 300:
gamma = 0.0005774558586192358 - the exact doubles from
Run 13's calibration record, /tmp/run13-numbers.json,
which hit the 0.50 circulation-alone retention target in
one evaluation at both grids). Wrapped boundaries on all
four edges, same maps (make_maps, shift (0,0)), same
primary geometry (source at the domain centre, aperture
strip on the right at the Runs 4-8 column), same
record-and-replay protocol, same normalized focal dwell
index (window-mean focal energy in the standard focal
disk / pre_true), same trip definition and fixed windows:
trip k centred at t_k = t0 + (k-1) * T_trip, T_trip = 2N,
window WINDOW scaled per grid, 10 trips. Same capture
strip and window as Runs 11-13 (capture window of
D = T_trip - 2*tau + 1 steps centred on the expected
direct strip crossing at c_k + tau, tau = 2 * (strip
column - source column); a centred component,
time-reversed and injected at capture end, returns at
c_{k+1} + 1, inside the next fixed window). Machinery
copied from awr_pco_run13_uniform_loss.py.

PRE-COMMITTED CONTROLLER (fixed here BEFORE execution and
before any Run 14 focal dwell was inspected; nothing
below was tuned after seeing results):

- RETENTION: 0.50 only (Run 13's calibrated gammas
  above). All EIGHT configurations (2 maps x widths
  40/80 x grids 200/300), all THREE arms:
  1. FRESH RE-CONJUGATION: at each trip boundary
     k = 1..9, capture the strip signal over the capture
     window, time-reverse it (phase conjugation), scale
     it to the ALLOWED budget (controller below) with
     ONE scalar, and inject it at the strip, additively,
     starting immediately at capture end.
  2. PHASE-SCRAMBLED CONTROL: identical procedure, except
     the captured segment's phases are randomized before
     time-reversal, scaling and replay (per strip
     channel, the temporal rFFT phase at every bin is
     replaced by an independent uniform random phase; the
     DC bin (and the Nyquist bin when present) keeps its
     magnitude with a random sign; each channel's
     amplitude spectrum is therefore preserved exactly).
     SAME capture, SAME timing, SAME controller rule and
     parameters - but fed by the SCRAMBLED arm's OWN
     pre-replay field energy. RNG:
     np.random.default_rng((20261206, k)) at boundary k -
     deterministic, fixed in advance (same seeds as
     Runs 11-13).
  3. CIRCULATION ALONE: no intervention - no replays, so
     the controller never acts; it is the reference arm,
     recomputed in this rig.
- CONTROLLER INPUT (measurement instant, pre-committed):
  at boundary k, BEFORE the boundary-k replay is scaled,
  the input is the arm's own PRE-REPLAY field energy:
  the WINDOW-MEAN total field energy of the trip-k
  window that just closed (the same window-mean measure
  as Runs 10-13), expressed as the ratio
      r_k = E_k / E_1,
  where E_1 is that configuration's trip-1 window-mean
  total field energy in this rig (retention 0.50;
  identical across arms by construction - the first
  capture begins after trip 1's window closes). The
  trip-k window closes at step c_k + win//2 - 1, strictly
  before the boundary-k injection begins (step c_k + 201
  at grid 200, c_k + 301 at grid 300), so the input is
  fully measured before it is used.
- BUDGET RULE (taper and guard, pre-committed, exact):
  the CAP is the Run 13 drive budget at retention 0.50:
      Cap = BUDGET_FRACTION * S_ref, BUDGET_FRACTION = 1.0,
  S_ref = sum of squared drive samples of the initial
  injection waveform (the lossy trip-1 recording) across
  the replay strip and window, per configuration. The
  ALLOWED budget at boundary k is
      Allowed_k = fraction(r_k) * Cap,
  with the taper
      fraction(r) = 1.0                  for r <= 1.5
                    (1.8 - r) / 0.3      for 1.5 < r < 1.8
                    0.0                  for r >= 1.8
  TAPER_START = 1.5, GUARD = 1.8 (both pre-committed,
  exact; the guard sits below the 2.0 ceiling). The
  replay waveform is scaled to Allowed_k with ONE scalar
  per waveform: scalar = sqrt(Allowed_k / S_wave).
  SKIP RULES (pre-committed): if fraction(r_k) = 0 the
  replay is SKIPPED and logged with reason
  "controller_zero". Independently, the inherited
  zero-capture rule applies: if S_wave < SKIP_FRACTION *
  S_ref, SKIP_FRACTION = 1e-12 (pre-committed, exact),
  the replay is SKIPPED and logged with reason
  "zero_capture" - a near-zero capture is never amplified
  toward the budget. (If both apply, the controller rule
  is evaluated first and is the logged reason.) Every
  boundary's realized budget - r_k, fraction, allowed
  budget, scalar, achieved sum of squares, skip status
  and reason - is LOGGED in both intervention arms.
- DRIVE BUDGET (Linear's term; a budget on the applied
  drive waveform, NEVER called injected energy). Equal
  allowed budget does not guarantee equal net energy
  added to the field, and once the two arms' energy
  histories diverge their realized budgets differ too:
  from boundary 2 onward the fresh/scrambled comparison
  tests the two CLOSED-LOOP POLICIES, not phase alone at
  equal applied drive. Only the boundary-1 comparison is
  paired in the Run 11-13 sense (see REGRESSION below).
- FIELD-ENERGY CEILING (pre-committed, unchanged from
  Runs 12-13): per configuration,
      Ceiling = CEILING_FACTOR * E_1, CEILING_FACTOR = 2.0,
  E_1 as above. Checked at every trip window (trips
  1-10) in every arm. A breach in the fresh arm is a
  FAILURE OF BOUNDED PERSISTENCE for that configuration:
  the run is NOT excluded and its dwell values are still
  reported. Breaches in the other arms are reported
  alongside. A controller that stays under the ceiling
  but loses the focus still fails the dwell scoring.
- SCORING (unchanged from Run 13, at retention 0.50):
  (a) TRIP-2 ENDPOINT: the fresh arm PASSES only if BOTH
      hold: recovery - fresh trip-2 dwell index >= 25% of
      the configuration's trip-1 index; margin - fresh
      trip-2 index >= 2x the scrambled control's trip-2
      index.
  (b) BOUNDED TRIP-2 (separate): both dwell thresholds
      of (a) AND the fresh arm within the ceiling at the
      trip-2 window.
  (c) PERSISTENCE: a SUSTAINED ACTIVE REFOCUSING claim
      for a configuration requires ALL of trips 3-10 to
      clear BOTH thresholds in the fresh arm (recovery at
      trip k = fresh trip-k index >= 25% of trip-1;
      margin at trip k = fresh trip-k index >= 2x the
      scrambled control's trip-k index) AND to stay
      within the ceiling at every one of those windows.
      Per-trip pass/fail is scored and reported for every
      trip 3-10. Field energy is reported alongside dwell
      for all arms, every trip; absolute dwell indices
      and absolute window-mean field energies are recorded
      with the trip-1 references, so ratios never stand
      without the absolute values behind them.
  The Run 10 floor flag is carried over (a trip whose
  index falls below 1% of the configuration's trip-1
  index is flagged "below floor").
- LANGUAGE (Linear's discipline, stated in advance): the
  net energy difference of each intervention arm against
  circulation alone is reported per trip, as a NET
  ENERGY DIFFERENCE - not an independent measurement of
  source work; any agreement between traces is an
  internal consistency check, not validation. If the
  fresh arm recovers and sustains the focus it is
  SUSTAINED ACTIVE REFOCUSING under the tested
  conditions, never passive persistence.
- Trip 1 is identical across the three arms by
  construction; check V5 verifies this numerically.
- Supplementary only (as in Runs 10-13): focal energy
  sampled every 10 steps across each replay (the
  "trace").
- RUNTIME: the full 8-configuration x 3-arm matrix at
  one retention level always runs; no reduction rule is
  pre-committed (Run 13's measured cost projects ~90 s).

SANITY CHECKS (reported, pass or fail):
 V0. Controller unit check: fraction(0.5) = 1.0,
     fraction(1.5) = 1.0, fraction(1.65) = 0.5,
     fraction(1.8) = 0.0, fraction(2.5) = 0.0
     (tolerance 1e-9).
 V1. The Run 8 code path replicates Run 4's width-80
     primary matched-energy numbers at zero loss on the
     200 grid (the standing regression check, as in
     Runs 8-13).
 V2. Wrap correctness at gamma(200, 0.50): translation
     invariance of the wrapped lossy solver on the empty
     map (delta vs delta shifted by N/2 in axis 1) at
     gamma = 0 and at gamma(200); max deviation at
     machine precision in both cases.
 REGRESSION (Run 13 continuity at retention 0.50): at
     boundary 1 every arm has r = 1.0 by construction
     (the trip-1 window is its own reference), so the
     boundary-1 replay is scaled to the full Run 13 cap
     and trips 1-2 must reproduce Run 13's retention-0.50
     normalized dwell indices in ALL arms and
     configurations. Reference values are Run 13's
     executed record (/tmp/run13-numbers.json, full
     precision); tolerance 1e-6 absolute; worst deviation
     reported. (The alone arm, which never replays, must
     reproduce Run 13's alone arm at every trip; trips
     1-2 are the pre-committed check, the full alone
     trajectory is reported alongside.)
 V8. Calibration check at retention 0.50: for every
     configuration, the circulation-alone arm's measured
     per-circuit retention (trip-2 / trip-1 window-mean
     total energy) must match the target 0.50 within
     +/-0.01 (absolute); measured vs target reported.
 V5. Arm identity before intervention: trip-1 dwell
     indices of the three arms agree to numerical
     precision in every configuration.
 V4. The scramble: for every scrambled replay actually
     injected, the per-channel amplitude spectrum of the
     scrambled waveform must equal the captured waveform's
     (max relative deviation reported), the waveform must
     actually change (correlation with the original
     < 0.99 and max abs difference > 0), AND the spectrum
     must still be preserved UNDER SCALING to the allowed
     budget (max relative deviation reported).
 V6. The allowed budget: for every boundary replay
     actually injected (both intervention arms), the sum
     of squared drive samples of the SCALED waveform must
     equal the ALLOWED budget (fraction(r_k) x Cap) to
     near machine precision; the worst relative deviation
     across all injected replays is reported. Skipped
     replays are logged and counted by reason, not
     checked.

STATUS: executed Dec 6, 2026. NOT pushed, NOT published -
for Linear's review.
"""
import numpy as np
import time
import json

CFL = 0.5
BASE_N = 200
BASE_STEPS = 420
BASE_BORDER = 18
DX_BASE = 8 * np.pi / (BASE_N - 1)
FOCAL_R = 5 * DX_BASE
WINDOW = 40
BASE_PULSE = (60, 25.0, 8.0, 0.35)
DT = CFL

TRIPS = 10
FLOOR_FRAC = 0.01             # of trip-1 index, pre-committed
SCRAMBLE_SEED = 20261206      # pre-committed (same as Runs 11-13)
RECOVERY_MIN = 0.25           # pre-committed threshold (a)
MARGIN_MIN = 2.0              # pre-committed threshold (a)
BUDGET_FRACTION = 1.0         # pre-committed, exact (the cap)
SKIP_FRACTION = 1e-12         # pre-committed, exact (zero-capture)
CEILING_FACTOR = 2.0          # pre-committed, exact
RETENTION = 0.50              # the level, pre-committed (Linear)
RET_TOL = 0.01                # V8 tolerance, absolute (pre-committed)
TAPER_START = 1.5             # pre-committed, exact
GUARD = 1.8                   # pre-committed, exact
# Run 13's calibrated gammas at retention 0.50 - the exact
# doubles from Run 13's calibration record.
GAMMA_BY_GRID = {200: 0.0008660587301657641,
                 300: 0.0005774558586192358}
ARMS = ("fresh", "scrambled", "alone")


def controller_fraction(r):
    """The pre-committed taper: full cap at or below
    TAPER_START, linear taper to zero at GUARD, zero at or
    above GUARD."""
    if r <= TAPER_START:
        return 1.0
    if r >= GUARD:
        return 0.0
    return (GUARD - r) / (GUARD - TAPER_START)


# ---------------------------------------------------------------- maps
# (make_maps / focal_mask / true_energy / focal_energy copied
# verbatim from awr_pco_run8.py via awr_pco_run13_uniform_loss.py)
def make_maps(N, shift):
    x = np.linspace(-4 * np.pi, 4 * np.pi, N)
    y = np.linspace(-4 * np.pi, 4 * np.pi, N)
    dx = x[1] - x[0]
    X, Y = np.meshgrid(x, y, indexing='ij')
    Xs = X - shift[0] * dx
    Ys = Y - shift[1] * dx
    pattern = sum(
        np.cos(np.cos(th) * Xs + np.sin(th) * Ys)
        for th in [k * 2 * np.pi / 5 for k in range(5)]
    )
    eps_a = 1.0 + 0.35 * (pattern > 1.2).astype(np.float64)
    fill_a = float(np.mean(eps_a > 1.0))
    pf = np.cos(Xs) + np.cos(Ys)
    flat = np.sort(pf.ravel())[::-1]
    k = int(round(fill_a * flat.size))
    tau = flat[k - 1] if k > 0 else np.inf
    eps_p = 1.0 + 0.35 * (pf >= tau).astype(np.float64)
    fill_p = float(np.mean(eps_p > 1.0))
    eps_e = np.ones((N, N), dtype=np.float64)
    return eps_a, eps_p, eps_e, fill_a, fill_p


def focal_mask(N, source):
    dx = 8 * np.pi / (N - 1)
    ii = np.arange(N)[:, None]
    jj = np.arange(N)[None, :]
    dist2 = ((ii - source[0]) * dx) ** 2 + ((jj - source[1]) * dx) ** 2
    return dist2 <= FOCAL_R ** 2 + 1e-12


def true_energy(Ez, Hx, Hy, eps):
    return float(np.sum(eps * Ez ** 2) + np.sum(Hx ** 2) + np.sum(Hy ** 2))


def focal_energy(Ez, Hx, Hy, eps, mask):
    return float(np.sum(eps[mask] * Ez[mask] ** 2)
                 + np.sum(Hx[mask] ** 2) + np.sum(Hy[mask] ** 2))


def grid_proto(N):
    s = N / 200.0
    return {"N": N, "s": s, "steps": int(round(BASE_STEPS * s)),
            "border": int(round(BASE_BORDER * s)),
            "pulse": (60.0 * s, 25.0 * s, 8.0 * s, 0.35 / s),
            "window": int(round(WINDOW * s)),
            "src_primary": (int(round(100 * s)), int(round(100 * s)))}


# ------------------------------------------------------- wrapped solver
# step_wrapped / step_wrapped_lossy copied verbatim from
# awr_pco_run13_uniform_loss.py (identical to
# awr_pco_run10_toroidal.py plus Run 13's damping rule).
def step_wrapped(Ez, Hx, Hy, eps):
    Hx -= CFL * (np.roll(Ez, -1, axis=1) - Ez)
    Hy += CFL * (np.roll(Ez, -1, axis=0) - Ez)
    curl_H = (Hy - np.roll(Hy, 1, axis=0)) - (Hx - np.roll(Hx, 1, axis=1))
    Ez += (CFL / eps) * curl_H
    return Ez, Hx, Hy


def step_wrapped_lossy(Ez, Hx, Hy, eps, gamma):
    Ez, Hx, Hy = step_wrapped(Ez, Hx, Hy, eps)
    if gamma > 0.0:
        f = 1.0 - gamma
        Ez *= f
        Hx *= f
        Hy *= f
    return Ez, Hx, Hy


def forward13(eps, source, steps, rev_step, pulse, col, r0, r1, gamma):
    """Standard drive under uniform loss gamma; record Ez on
    the strip; pre_true at rev_step - 1. Copied verbatim
    from awr_pco_run13_uniform_loss.py."""
    N = eps.shape[0]
    dur, center, width, freq = pulse
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, r1 - r0))
    pre_true = None
    for t in range(steps):
        if t < dur:
            Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Ez, Hx, Hy = step_wrapped_lossy(Ez, Hx, Hy, eps, gamma)
        if t == rev_step - 1:
            pre_true = true_energy(Ez, Hx, Hy, eps)
        rec[t] = Ez[col, r0:r1]
    return pre_true, rec


# ------------------------------------------------------------- scramble
def scramble_waveform(cap, boundary_k):
    """Phase-scrambled copy of the captured segment `cap`
    (shape (D, w)): per channel, rFFT phases replaced by
    independent uniform random phases; DC (and Nyquist, if
    present) keeps its magnitude with a random sign. The
    per-channel amplitude spectrum is preserved exactly.
    Returns (scrambled, stats) with the V4 verification
    numbers for this replay. Identical to Runs 11-13."""
    D, w = cap.shape
    rng = np.random.default_rng((SCRAMBLE_SEED, int(boundary_k)))
    X = np.fft.rfft(cap, axis=0)
    mag = np.abs(X)
    new_ph = rng.uniform(0.0, 2.0 * np.pi, size=X.shape)
    Y = mag * np.exp(1j * new_ph)
    Y[0, :] = mag[0, :] * rng.choice([-1.0, 1.0], size=w)
    if D % 2 == 0:  # Nyquist bin present: keep it real
        Y[-1, :] = mag[-1, :] * rng.choice([-1.0, 1.0], size=w)
    out = np.fft.irfft(Y, n=D, axis=0)
    Xo = np.fft.rfft(out, axis=0)
    scale = float(np.max(mag)) if np.max(mag) > 0 else 1.0
    spec_err = float(np.max(np.abs(np.abs(Xo) - mag))) / scale
    a = cap.ravel() - cap.mean()
    b = out.ravel() - out.mean()
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    corr = float(a @ b / denom) if denom > 0 else 1.0
    stats = {"boundary": int(boundary_k),
             "spectrum_max_rel_dev": spec_err,
             "correlation_with_original": corr,
             "max_abs_difference": float(np.max(np.abs(out - cap)))}
    return out, stats


# ------------------------------------------------------------- replay14
def replay14(eps, source, mask, steps, rec_init, col, r0, r1,
             t0, trip_steps, win, arm, tau, cap_dur, gamma):
    """The Run 13 replay at retention 0.50 (initial
    time-reversed injection for `steps` steps, then free
    circulation on the torus, with a per-trip-boundary
    capture / (scrambled) conjugate / budget-scaled replay
    cycle) with Run 14's ONE change: the boundary replay
    is scaled to the controller's ALLOWED budget, not the
    full cap. The controller reads this arm's own
    pre-replay field energy - the window-mean total energy
    of the trip window that just closed, as the ratio
    r = E_k / E_1 - and applies the pre-committed taper.
    Returns the per-trip table, the stride-10 focal trace
    (supplementary), the per-boundary controller/budget
    log, and (scrambled arm) the per-boundary scramble
    stats for injected replays."""
    N = eps.shape[0]
    total = t0 + (TRIPS - 1) * trip_steps + win // 2 + 2
    centers = [t0 + k * trip_steps for k in range(TRIPS)]
    need = np.zeros(total, dtype=bool)
    for c in centers:
        need[c - win // 2:c - win // 2 + win] = True
    need[steps] = True            # end of initial injection
    need[total - 1] = True        # final step
    w = r1 - r0
    s_ref = float(np.sum(rec_init ** 2))
    cap_budget = BUDGET_FRACTION * s_ref
    skip_threshold = SKIP_FRACTION * s_ref
    sched = {}
    if arm in ("fresh", "scrambled"):
        for k in range(1, TRIPS):
            s = centers[k - 1] + tau - (cap_dur - 1) // 2
            sched[k] = (s, s + cap_dur)
    inj_step = {}                 # step -> (boundary, offset)
    for k, (s, e) in sched.items():
        for u in range(cap_dur):
            inj_step[e + u] = (k, u)
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.full(total, np.nan)
    tener = np.full(total, np.nan)
    trace_steps, trace_focal = [], []
    strip_buf = np.zeros((total, w))
    processed = {}                # boundary -> scaled waveform or None
    scramble_stats = []
    budget_stats = []
    e1_ref = [None]               # trip-1 window-mean energy, cached

    def winmean_energy(trip_idx):
        c = centers[trip_idx]
        seg = tener[c - win // 2:c - win // 2 + win]
        assert not np.isnan(seg).any()
        return float(np.mean(seg))

    for t in range(total):
        if t < steps:
            Ez[col, r0:r1] += rec_init[steps - 1 - t]
        if t in inj_step:
            k, u = inj_step[t]
            if k not in processed:
                s, e = sched[k]
                cap = strip_buf[s:e].copy()
                assert cap.shape == (cap_dur, w)
                # --- the controller: this arm's own pre-replay
                # field energy, from the trip-k window that
                # just closed (fully stepped before step e).
                if e1_ref[0] is None:
                    e1_ref[0] = winmean_energy(0)
                e_k = winmean_energy(k - 1)
                r_k = e_k / e1_ref[0]
                frac = controller_fraction(r_k)
                allowed = frac * cap_budget
                if arm == "fresh":
                    wave = cap
                    st = None
                else:
                    wave, st = scramble_waveform(cap, k)
                s_wave = float(np.sum(wave ** 2))
                entry = {"boundary": int(k), "r": r_k,
                         "fraction": frac,
                         "allowed_budget": allowed,
                         "cap_budget": cap_budget,
                         "pre_replay_energy_winmean": e_k,
                         "s_wave": s_wave, "scalar": None,
                         "achieved_sumsq": None,
                         "budget_rel_dev": None,
                         "skipped": False, "skip_reason": "none"}
                if frac <= 0.0:
                    processed[k] = None
                    entry["skipped"] = True
                    entry["skip_reason"] = "controller_zero"
                elif s_wave < skip_threshold:
                    processed[k] = None
                    entry["skipped"] = True
                    entry["skip_reason"] = "zero_capture"
                else:
                    scalar = float(np.sqrt(allowed / s_wave))
                    scaled = scalar * wave
                    achieved = float(np.sum(scaled ** 2))
                    processed[k] = scaled
                    entry["scalar"] = scalar
                    entry["achieved_sumsq"] = achieved
                    entry["budget_rel_dev"] = \
                        abs(achieved - allowed) / allowed
                    if st is not None:
                        Xs = np.fft.rfft(scaled, axis=0)
                        Xc = np.fft.rfft(scalar * cap, axis=0)
                        magc = np.abs(Xc)
                        sc = float(np.max(magc)) if np.max(magc) > 0 \
                            else 1.0
                        st["spectrum_max_rel_dev_scaled"] = float(
                            np.max(np.abs(np.abs(Xs) - magc))) / sc
                        scramble_stats.append(st)
                budget_stats.append(entry)
            if processed[k] is not None:
                Ez[col, r0:r1] += processed[k][cap_dur - 1 - u]
        Ez, Hx, Hy = step_wrapped_lossy(Ez, Hx, Hy, eps, gamma)
        strip_buf[t] = Ez[col, r0:r1]
        if need[t]:
            focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
            tener[t] = true_energy(Ez, Hx, Hy, eps)
        if t % 10 == 0:
            trace_steps.append(t)
            trace_focal.append(focal_energy(Ez, Hx, Hy, eps, mask))
    trips = []
    for k, c in enumerate(centers):
        w0 = c - win // 2
        seg = focal[w0:w0 + win]
        eseg = tener[w0:w0 + win]
        assert not np.isnan(seg).any()
        pk = int(np.argmax(seg))
        trips.append({
            "trip": k + 1, "center_step": c,
            "dwell_index": float(np.mean(seg)),
            "peak_focal": float(seg[pk]), "peak_step": int(w0 + pk),
            "energy_center": float(tener[c]),
            "energy_winmean": float(np.mean(eseg))})
    return {"trips": trips, "centers": centers, "total_steps": total,
            "energy_end_injection": float(tener[steps]),
            "energy_final": float(tener[total - 1]),
            "s_ref": s_ref, "budget": cap_budget,
            "budget_stats": budget_stats,
            "scramble_stats": scramble_stats,
            "trace": {"steps": trace_steps, "focal": trace_focal}}


# ---------------------------------------------------------------- setup
t_start = time.time()
out = {"verification_controller_unit": None,
       "verification_run8_path": None, "verification_wrap": None,
       "verification_regression_run13": None,
       "run14": [], "gamma_by_grid": {str(N): g for N, g
                                      in GAMMA_BY_GRID.items()},
       "retention": RETENTION}

# ------------------------------------------- V0: controller unit check
print("=" * 78)
print("VERIFICATION 0: controller unit check - synthetic r values "
      "produce the pre-committed budget fractions")
unit_cases = [(0.5, 1.0), (1.5, 1.0), (1.65, 0.5), (1.8, 0.0),
              (2.5, 0.0)]
unit_rows = []
unit_ok = True
for r_in, expected in unit_cases:
    got = controller_fraction(r_in)
    ok = abs(got - expected) <= 1e-9
    unit_ok = unit_ok and ok
    unit_rows.append({"r": r_in, "expected_fraction": expected,
                      "fraction": got, "pass": ok})
    print(f"  fraction({r_in}) = {got:.12f} (expected {expected}) "
          f"-> {'PASS' if ok else 'FAIL'}")
assert unit_ok, "controller unit check FAILED"
out["verification_controller_unit"] = {"cases": unit_rows,
                                       "pass": unit_ok}
print("  -> Controller taper is exactly as pre-committed.")

# ------------------------------------------- V1: Run 8 code path
print("=" * 78)
print("VERIFICATION 1: Run 8 code path replicates Run 4 width-80 "
      "primary numbers (200 grid, loss = 0)")
src8 = open("awr_pco_run8.py").read()
defs8 = src8.split("# ---------------------------------------------------------------- setup")[0]
ns8 = {}
exec(compile(defs8, "awr_pco_run8.py", "exec"), ns8)
N = BASE_N; STEPS = BASE_STEPS; BORDER = BASE_BORDER; REV = STEPS // 2
damp = ns8["make_damping"](N, BORDER)
ea, ep, ee, fa, fp_ = make_maps(N, (0, 0))
mask_p = focal_mask(N, (100, 100))
strip8 = ns8["strip_for"]("right", 80)
faces8 = ns8["strip_faces"]("right")
ver1 = {}
per8 = {}
for name, eps in (("aperiodic", ea), ("periodic", ep)):
    pre, rec, inc, _, _ = ns8["forward8"](eps, damp, (100, 100), STEPS,
                                          REV, BASE_PULSE, strip8, faces8)
    raw = ns8["replay8"](eps, damp, (100, 100), mask_p, STEPS, strip8,
                         faces8, rec)
    per8[name] = (eps, pre, rec, raw)
tgt = min(per8["aperiodic"][3]["inward"], per8["periodic"][3]["inward"])
for name, (eps, pre, rec, raw) in per8.items():
    scale = float(np.sqrt(tgt / raw["inward"]))
    m = raw if abs(scale - 1.0) < 1e-12 else ns8["replay8"](
        eps, damp, (100, 100), mask_p, STEPS, strip8, faces8, rec,
        scale=scale)
    dw = ns8["dwell"](m["focal"], pre, STEPS, BASE_PULSE)
    ver1[name] = {"inward_raw": raw["inward"],
                  "matched_focal_sum": dw["raw_focal_sum"]}
    print(f"  run8-path {name:9s} inward(raw)={raw['inward']:.4f}  "
          f"matched focal sum={dw['raw_focal_sum']:.4f}")
assert abs(ver1["aperiodic"]["inward_raw"] - 0.7565) < 0.001
assert abs(ver1["periodic"]["inward_raw"] - 0.5116) < 0.001
assert abs(ver1["aperiodic"]["matched_focal_sum"] - 33.0352) < 0.01
assert abs(ver1["periodic"]["matched_focal_sum"] - 32.3705) < 0.01
out["verification_run8_path"] = ver1
print("  -> Run 8 code path replicates Run 4 exactly.")

# ------------------------------------------- V2: the wrap at gamma(200)
print("=" * 78)
print("VERIFICATION 2: wrapped lossy solver - translation "
      "invariance on the empty map, at gamma = 0 and at "
      "gamma(200, retention 0.50)")
Nv = 200
eps_v = np.ones((Nv, Nv))
shift = Nv // 2
gamma200 = GAMMA_BY_GRID[200]
wrap_checks = {}
for glabel, gval in (("gamma0", 0.0), ("gamma200_ret050", gamma200)):
    fields = {}
    for lbl, cell in (("base", (70, 160)), ("shifted", (70, 160 - shift))):
        Ez = np.zeros((Nv, Nv)); Hx = np.zeros((Nv, Nv)); Hy = np.zeros((Nv, Nv))
        Ez[cell] = 1.0
        for t in range(160):
            Ez, Hx, Hy = step_wrapped_lossy(Ez, Hx, Hy, eps_v, gval)
        fields[lbl] = (Ez, Hx, Hy)
    EzA, HxA, HyA = fields["base"]
    EzB, HxB, HyB = fields["shifted"]
    dev = max(float(np.max(np.abs(EzB - np.roll(EzA, -shift, axis=1)))),
              float(np.max(np.abs(HxB - np.roll(HxA, -shift, axis=1)))),
              float(np.max(np.abs(HyB - np.roll(HyA, -shift, axis=1)))))
    wrap_checks[glabel] = {"gamma": gval, "max_deviation": dev}
    print(f"  {glabel} (gamma={gval:.6e}): max deviation after 160 "
          f"steps: {dev:.3e}")
    assert dev < 1e-10, f"wrap check FAILED at {glabel}: {dev}"
out["verification_wrap"] = wrap_checks
print("  -> Wrap is exact at gamma(200, 0.50): the shifted run "
      "is the roll of the base run to machine precision.")

# ------------------------------------------------------------ the run
print("=" * 78)
print("RUN 14: field-feedback budgeting at retention 0.50 - "
      "widths 40/80, three arms, 10 trips")
# Run 13's executed retention-0.50 normalized dwell indices
# (trips 1, 2) for the REGRESSION check - full precision,
# from Run 13's execution record (/tmp/run13-numbers.json).
RUN13_L050_T12 = {
    (200, 'aperiodic', 40, 'fresh'): (0.014774616455974046, 0.01455326052985665),
    (200, 'aperiodic', 40, 'scrambled'): (0.014774616455974046, 0.000318135481435108),
    (200, 'aperiodic', 40, 'alone'): (0.014774616455974046, 0.00011966750593232862),
    (200, 'aperiodic', 80, 'fresh'): (0.10703809352202996, 0.08500043689266133),
    (200, 'aperiodic', 80, 'scrambled'): (0.10703809352202996, 0.0014618443491038742),
    (200, 'aperiodic', 80, 'alone'): (0.10703809352202996, 0.0004334259427885318),
    (200, 'periodic', 40, 'fresh'): (0.05424504028318806, 0.04103085411447952),
    (200, 'periodic', 40, 'scrambled'): (0.05424504028318806, 0.005123034024185259),
    (200, 'periodic', 40, 'alone'): (0.05424504028318806, 0.003071180127627585),
    (200, 'periodic', 80, 'fresh'): (0.07665615382532978, 0.060431931462095856),
    (200, 'periodic', 80, 'scrambled'): (0.07665615382532978, 0.003741264014013585),
    (200, 'periodic', 80, 'alone'): (0.07665615382532978, 0.003092106639170916),
    (300, 'aperiodic', 40, 'fresh'): (0.01353450317674166, 0.01520364703580786),
    (300, 'aperiodic', 40, 'scrambled'): (0.01353450317674166, 0.0005627394813474057),
    (300, 'aperiodic', 40, 'alone'): (0.01353450317674166, 0.00035472602410889433),
    (300, 'aperiodic', 80, 'fresh'): (0.09558640213300619, 0.0870187220530614),
    (300, 'aperiodic', 80, 'scrambled'): (0.09558640213300619, 0.0009007793557944145),
    (300, 'aperiodic', 80, 'alone'): (0.09558640213300619, 0.0008363970904940727),
    (300, 'periodic', 40, 'fresh'): (0.05205213706710424, 0.05489027897711521),
    (300, 'periodic', 40, 'scrambled'): (0.05205213706710424, 0.0014797852198992986),
    (300, 'periodic', 40, 'alone'): (0.05205213706710424, 0.0005853274648202418),
    (300, 'periodic', 80, 'fresh'): (0.07086151014676496, 0.07687028668766197),
    (300, 'periodic', 80, 'scrambled'): (0.07086151014676496, 0.0013124887848843172),
    (300, 'periodic', 80, 'alone'): (0.07086151014676496, 0.0006537161646425956)}
for N in (200, 300):
    gamma = GAMMA_BY_GRID[N]
    gp = grid_proto(N)
    steps, pulse, win = gp["steps"], gp["pulse"], gp["window"]
    rev = steps // 2
    src = gp["src_primary"]
    mask_c = focal_mask(N, src)
    eaN, epN, _, faN, fpN = make_maps(N, (0, 0))
    col = N - 1 - gp["border"]    # Runs 4-8 primary strip column
    tau = 2 * (col - src[0])      # one-way source<->strip travel
    t_trip = 2 * N
    cap_dur = t_trip - 2 * tau + 1
    t0 = (steps - 1) - int(pulse[1])
    w_wide = int(round(80 * gp["s"]))
    r0w, r1w = src[0] - w_wide // 2, src[0] - w_wide // 2 + w_wide
    for name, eps in (("aperiodic", eaN), ("periodic", epN)):
        pre, rec_wide = forward13(eps, src, steps, rev, pulse,
                                  col, r0w, r1w, gamma)
        for width_base in (40, 80):
            w = int(round(width_base * gp["s"]))
            off = (w_wide - w) // 2
            rec = rec_wide[:, off:off + w]
            r0 = r0w + off
            for arm in ARMS:
                t_r = time.time()
                res = replay14(eps, src, mask_c, steps, rec, col,
                               r0, r0 + w, t0, t_trip, win, arm,
                               tau, cap_dur, gamma)
                idx1 = res["trips"][0]["dwell_index"]
                for tr in res["trips"]:
                    tr["dwell_index_norm"] = tr["dwell_index"] / pre
                    tr["below_floor"] = bool(
                        tr["dwell_index_norm"] < FLOOR_FRAC * idx1 / pre)
                trc = res["trace"]
                pk = int(np.argmax(trc["focal"]))
                entry = {"grid": N, "map": name,
                         "width_base": width_base, "width_cells": w,
                         "arm": arm, "gamma": gamma,
                         "fill": faN if name == "aperiodic" else fpN,
                         "pre_true": pre, "t0": t0,
                         "trip_steps": t_trip, "tau": tau,
                         "cap_dur": cap_dur, "trips": res["trips"],
                         "energy_end_injection":
                             res["energy_end_injection"],
                         "energy_final": res["energy_final"],
                         "s_ref": res["s_ref"],
                         "budget": res["budget"],
                         "budget_stats": res["budget_stats"],
                         "scramble_stats": res["scramble_stats"],
                         "trace_peak_step": trc["steps"][pk],
                         "trace_peak_focal": trc["focal"][pk]}
                out["run14"].append(entry)
                i1 = res["trips"][0]["dwell_index_norm"]
                i2 = res["trips"][1]["dwell_index_norm"]
                i10 = res["trips"][-1]["dwell_index_norm"]
                print(f"  N={N} {name:9s} w={width_base} {arm:9s}: "
                      f"trip1 {i1:.4f} trip2 {i2:.4f} trip10 "
                      f"{i10:.4f} [{time.time() - t_r:.1f} s]")

by_key = {(e["grid"], e["map"], e["width_base"], e["arm"]): e
          for e in out["run14"]}
CONFIGS = sorted({(k[0], k[1], k[2]) for k in by_key})


# ------------------------------ REGRESSION: trips 1-2 vs Run 13 (0.50)
print("=" * 78)
print("REGRESSION: Run 14 trips 1-2 reproduce Run 13's "
      "retention-0.50 normalized dwell indices in all arms "
      "(tolerance 1e-6); boundary-1 controller log must show "
      "r = 1.0 and fraction = 1.0 in both intervention arms")
reg = []
reg_ok = True
for (N, name, wb, arm), ref in sorted(RUN13_L050_T12.items()):
    e = by_key[(N, name, wb, arm)]
    got = (e["trips"][0]["dwell_index_norm"],
           e["trips"][1]["dwell_index_norm"])
    devs = tuple(abs(g - r) for g, r in zip(got, ref))
    ok = all(d < 1e-6 for d in devs)
    b1 = None
    if arm in ("fresh", "scrambled"):
        b1 = [b for b in e["budget_stats"] if b["boundary"] == 1]
        b1 = b1[0] if b1 else None
        ok = ok and b1 is not None and abs(b1["r"] - 1.0) < 1e-12 \
            and b1["fraction"] == 1.0 and not b1["skipped"]
    reg_ok = reg_ok and ok
    reg.append({"grid": N, "map": name, "width_base": wb, "arm": arm,
                "run13_L050_trips_1_2": ref, "run14_trips_1_2": got,
                "abs_deviations": devs,
                "boundary1_r": (b1["r"] if b1 else None),
                "boundary1_fraction": (b1["fraction"] if b1 else None),
                "pass": ok})
worst_reg = max(max(c["abs_deviations"]) for c in reg)
print(f"  {len(reg)} (configuration, arm) pairs checked, worst "
      f"deviation {worst_reg:.3e} -> {'PASS' if reg_ok else 'FAIL'}")
# the alone arm never replays: its full trajectory must also
# reproduce Run 13's alone arm - reported as deviations of
# trips 1-2 above (identical code path); no separate table.
out["verification_regression_run13"] = {"checks": reg,
                                        "worst_deviation": worst_reg,
                                        "pass": reg_ok}

# ------------------------------ V8: calibration check at 0.50
print("=" * 78)
print("VERIFICATION 8: circulation-alone per-circuit retention "
      f"vs target {RETENTION} at every configuration "
      f"(tolerance +/-{RET_TOL})")
v8 = []
v8_ok = True
for (N, name, wb) in CONFIGS:
    e = by_key[(N, name, wb, "alone")]
    meas = (e["trips"][1]["energy_winmean"]
            / e["trips"][0]["energy_winmean"])
    dev = abs(meas - RETENTION)
    ok = dev <= RET_TOL
    v8_ok = v8_ok and ok
    v8.append({"grid": N, "map": name, "width_base": wb,
               "target": RETENTION, "measured_retention": meas,
               "abs_deviation": dev, "pass": ok})
    print(f"  N={N} {name:9s} w={wb}: target {RETENTION:.2f} "
          f"measured {meas:.4f} dev {dev:.4f} -> "
          f"{'PASS' if ok else 'FAIL'}")
out["verification_retention"] = {"checks": v8, "pass": v8_ok}

# ------------------------------ V5: arm identity at trip 1
print("=" * 78)
print("VERIFICATION 5: trip-1 dwell indices identical across arms")
v5 = []
v5_ok = True
for (N, name, wb) in CONFIGS:
    vals = {arm: by_key[(N, name, wb, arm)]["trips"][0]
            ["dwell_index_norm"] for arm in ARMS}
    spread = max(vals.values()) - min(vals.values())
    ok = spread < 1e-12
    v5_ok = v5_ok and ok
    v5.append({"grid": N, "map": name, "width_base": wb,
               "trip1_by_arm": vals, "spread": spread, "pass": ok})
print(f"  {len(v5)} configurations checked, worst spread "
      f"{max(c['spread'] for c in v5):.2e} -> "
      f"{'PASS' if v5_ok else 'FAIL'}")
out["verification_arm_identity"] = {"checks": v5, "pass": v5_ok}

# ------------------------------ V4: the scramble (incl. scaling)
print("=" * 78)
print("VERIFICATION 4: scramble spectrum preservation / change, "
      "and spectrum preservation under scaling to the ALLOWED "
      "budget")
all_stats = []
for e in out["run14"]:
    for st in e["scramble_stats"]:
        st2 = dict(st)
        st2.update({"grid": e["grid"], "map": e["map"],
                    "width_base": e["width_base"]})
        all_stats.append(st2)
if all_stats:
    worst_spec = max(s["spectrum_max_rel_dev"] for s in all_stats)
    worst_spec_scaled = max(s["spectrum_max_rel_dev_scaled"]
                            for s in all_stats)
    max_corr = max(s["correlation_with_original"] for s in all_stats)
    min_diff = min(s["max_abs_difference"] for s in all_stats)
    v4_ok = bool(worst_spec < 1e-9 and worst_spec_scaled < 1e-9
                 and max_corr < 0.99 and min_diff > 0)
    print(f"  {len(all_stats)} scrambled replays injected: worst "
          f"spectrum rel dev {worst_spec:.2e}; worst SCALED "
          f"spectrum rel dev {worst_spec_scaled:.2e}; max "
          f"correlation with original {max_corr:.4f}; min "
          f"max-abs-difference {min_diff:.4f} -> "
          f"{'PASS' if v4_ok else 'FAIL'}")
else:
    worst_spec = worst_spec_scaled = max_corr = min_diff = None
    v4_ok = False
    print("  no scrambled replays recorded -> FAIL")
out["verification_scramble"] = {
    "n_replays": len(all_stats), "worst_spectrum_rel_dev": worst_spec,
    "worst_spectrum_rel_dev_scaled": worst_spec_scaled,
    "max_correlation": max_corr, "min_max_abs_difference": min_diff,
    "pass": v4_ok, "per_replay": all_stats}

# ------------------------------ V6: the allowed budget
print("=" * 78)
print("VERIFICATION 6: scaled replays hit the ALLOWED budget "
      "(worst relative deviation across all injected replays); "
      "skips counted by reason")
all_budget = []
skip_reasons = {"controller_zero": 0, "zero_capture": 0}
for e in out["run14"]:
    for bs in e["budget_stats"]:
        bs2 = dict(bs)
        bs2.update({"grid": e["grid"], "map": e["map"],
                    "width_base": e["width_base"], "arm": e["arm"]})
        all_budget.append(bs2)
        if bs["skipped"]:
            skip_reasons[bs["skip_reason"]] = \
                skip_reasons.get(bs["skip_reason"], 0) + 1
injected = [b for b in all_budget if not b["skipped"]]
if injected:
    worst_bdev = max(b["budget_rel_dev"] for b in injected)
    v6_ok = bool(worst_bdev < 1e-9)
    scalars = [b["scalar"] for b in injected]
    fracs = [b["fraction"] for b in injected]
    print(f"  {len(injected)} replays injected, skips by reason "
          f"{skip_reasons}: worst allowed-budget rel dev "
          f"{worst_bdev:.2e}; scalars range "
          f"{min(scalars):.4g}..{max(scalars):.4g}; realized "
          f"fractions range {min(fracs):.4f}..{max(fracs):.4f} -> "
          f"{'PASS' if v6_ok else 'FAIL'}")
else:
    worst_bdev = None
    v6_ok = False
    print("  no replays injected -> FAIL")
out["verification_budget"] = {
    "n_injected": len(injected), "n_skipped_by_reason": skip_reasons,
    "worst_budget_rel_dev": worst_bdev,
    "scalar_min": min(scalars) if injected else None,
    "scalar_max": max(scalars) if injected else None,
    "pass": v6_ok, "per_replay": all_budget}

# ------------------------------ ceiling check + scoring
print("=" * 78)
print("CEILING CHECK + SCORING (retention 0.50, controller on): "
      "trip-2 endpoint, bounded trip-2, persistence")
ceilings = []
endpoint = []
bounded = []
persistence = []
net = []
for (N, name, wb) in CONFIGS:
    e1 = by_key[(N, name, wb, "alone")]["trips"][0]["energy_winmean"]
    ceiling = CEILING_FACTOR * e1
    crow = {"grid": N, "map": name, "width_base": wb,
            "trip1_energy_winmean": e1, "ceiling": ceiling,
            "arms": {}}
    for arm in ARMS:
        e = by_key[(N, name, wb, arm)]
        ratios = [t["energy_winmean"] / e1 for t in e["trips"]]
        breaches = [t["trip"] for t, r in zip(e["trips"], ratios)
                    if r > CEILING_FACTOR]
        crow["arms"][arm] = {"energy_ratios_vs_trip1": ratios,
                             "breach_trips": breaches}
    ceilings.append(crow)
    f = by_key[(N, name, wb, "fresh")]
    s_ = by_key[(N, name, wb, "scrambled")]
    a = by_key[(N, name, wb, "alone")]
    i1 = f["trips"][0]["dwell_index_norm"]
    f2 = f["trips"][1]["dwell_index_norm"]
    s2 = s_["trips"][1]["dwell_index_norm"]
    a2 = a["trips"][1]["dwell_index_norm"]
    recovery = f2 / i1 if i1 > 0 else float("nan")
    margin = f2 / s2 if s2 > 0 else float("inf")
    rec_ok = bool(recovery >= RECOVERY_MIN)
    mar_ok = bool(margin >= MARGIN_MIN)
    ep_pass = rec_ok and mar_ok
    endpoint.append({"grid": N, "map": name, "width_base": wb,
                     "trip1": i1, "fresh_trip2": f2,
                     "scrambled_trip2": s2, "alone_trip2": a2,
                     "recovery_frac": recovery, "margin": margin,
                     "recovery_pass": rec_ok,
                     "margin_pass": mar_ok, "pass": ep_pass})
    f2_ratio = f["trips"][1]["energy_winmean"] / e1
    ceil2_ok = bool(f["trips"][1]["energy_winmean"] <= ceiling)
    bounded.append({"grid": N, "map": name, "width_base": wb,
                    "endpoint_pass": ep_pass,
                    "fresh_trip2_energy_ratio": f2_ratio,
                    "ceiling_pass_trip2": ceil2_ok,
                    "bounded_pass": bool(ep_pass and ceil2_ok)})
    rows = []
    for k in range(3, TRIPS + 1):
        fk = f["trips"][k - 1]
        sk = s_["trips"][k - 1]
        rec_k = (fk["dwell_index_norm"] / i1 if i1 > 0
                 else float("nan"))
        mar_k = (fk["dwell_index_norm"] / sk["dwell_index_norm"]
                 if sk["dwell_index_norm"] > 0 else float("inf"))
        ceil_ok = bool(fk["energy_winmean"] <= ceiling)
        rows.append({"trip": k,
                     "fresh_index": fk["dwell_index_norm"],
                     "scrambled_index": sk["dwell_index_norm"],
                     "recovery_frac": rec_k, "margin": mar_k,
                     "recovery_pass": bool(rec_k >= RECOVERY_MIN),
                     "margin_pass": bool(mar_k >= MARGIN_MIN),
                     "fresh_energy_winmean": fk["energy_winmean"],
                     "fresh_energy_ratio_vs_trip1":
                         fk["energy_winmean"] / e1,
                     "ceiling_pass": ceil_ok,
                     "pass": bool(rec_k >= RECOVERY_MIN
                                  and mar_k >= MARGIN_MIN
                                  and ceil_ok)})
    every = all(r["pass"] for r in rows)
    npass = sum(r["pass"] for r in rows)
    persistence.append({"grid": N, "map": name, "width_base": wb,
                        "per_trip": rows, "trips_passed": npass,
                        "every_trip_pass": every})
    wmA = [t["energy_winmean"] for t in a["trips"]]
    nrow = {"grid": N, "map": name, "width_base": wb}
    for arm in ("fresh", "scrambled"):
        e = by_key[(N, name, wb, arm)]
        wm = [t["energy_winmean"] for t in e["trips"]]
        nrow[f"net_winmean_{arm}"] = [b - a_ for b, a_ in zip(wm, wmA)]
        nrow[f"net_final_{arm}"] = (e["energy_final"]
                                    - a["energy_final"])
    net.append(nrow)
    print(f"  N={N} {name:9s} w={wb}: endpoint "
          f"{'PASS' if ep_pass else 'FAIL'} (rec {recovery:.3f}, "
          f"mar {margin:.2f}x); bounded "
          f"{'PASS' if (ep_pass and ceil2_ok) else 'FAIL'} "
          f"(trip-2 E ratio {f2_ratio:.2f}); persistence "
          f"{npass}/8 trips, every-trip "
          f"{'PASS' if every else 'FAIL'}; fresh breach trips "
          f"{crow['arms']['fresh']['breach_trips'] if crow['arms']['fresh']['breach_trips'] else 'none'}")
out["ceiling_check"] = ceilings
out["scoring"] = {"endpoint_trip2": endpoint,
                  "bounded_trip2": bounded,
                  "persistence": persistence}
out["net_energy_differences"] = net

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run14-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in "
      f"/tmp/run14-numbers.json)")
