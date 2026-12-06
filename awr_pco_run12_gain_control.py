"""
AWR-PCO Run 12 - Gain Control: Drive Budget + Field-Energy
Ceiling (directed by Ken Blum, Dec 6, 2026; design is
Linear's spec from his Run 11 review,
linear-review-run11-2026-12-06.md item 2).

QUESTION: Run 11 showed that one fresh phase conjugation at
a trip boundary restores the focal dwell at the next trip
(active refocusing at trip 2, all eight configurations),
but the unit-gain re-injection is an amplifying feedback
loop in the lossless toroidal rig: trip 3 returned to
background in every configuration, and the later rises
coincided with runaway energy growth (trip-10 / trip-1
total-energy factors x162 to x361,119 in the fresh arm).
Run 12 tests Linear's gain-control design: the same
three arms as Run 11, but every boundary replay is scaled
to a pre-committed DRIVE BUDGET, and a pre-committed
FIELD-ENERGY CEILING bounds the total field energy. The
two locks answer different questions (Linear): the budget
keeps the captured waveform from commanding ever larger
replays; the ceiling prevents a bounded drive from being
mistaken for bounded field energy.

RIG: the Run 10/11 toroidal rig, unchanged. Wrapped
boundaries on all four edges, loss g = 0, same maps
(make_maps, shift (0,0)), same primary geometry (source at
the domain centre, aperture strip on the right at the
Runs 4-8 column), same record-and-replay protocol, same
normalized focal dwell index (window-mean focal energy in
the standard focal disk / pre_true), same trip definition
and fixed windows: trip k centred at t_k = t0 + (k-1) *
T_trip, T_trip = 2N, window WINDOW scaled per grid, 10
trips. Same capture strip and window as Run 11 (capture
window of D = T_trip - 2*tau + 1 steps centred on the
expected direct strip crossing at c_k + tau, tau = 2 *
(strip column - source column); a centred component,
time-reversed and injected at capture end, returns at
c_{k+1} + 1, inside the next fixed window). Machinery
copied from awr_pco_run11_reconjugation.py /
awr_pco_run10_toroidal.py / awr_pco_run8.py.

PRE-COMMITTED DESIGN (fixed here BEFORE execution; nothing
below was tuned after seeing results):

- Maps: aperiodic primary + periodic fill-matched control.
- Widths: 40 and 80 (physical, 200-grid cell units, scaled
  per grid). Grids: 200 primary; grid 300 included by the
  mechanical rule fixed in advance - it runs only if the
  projected total runtime (grid-200 actual + grid-300
  projected from the measured per-step cost) stays under
  600 s.
- THREE ARMS per (grid, map, width) configuration:
  1. FRESH RE-CONJUGATION: at each trip boundary k = 1..9,
     capture the strip signal over the capture window,
     time-reverse it (phase conjugation), scale it to the
     drive budget (below) with ONE scalar, and inject it
     at the strip, additively, starting immediately at
     capture end.
  2. PHASE-SCRAMBLED CONTROL: identical procedure, except
     the captured segment's phases are randomized before
     time-reversal, scaling and replay: per strip channel,
     the temporal rFFT phase at every bin is replaced by an
     independent uniform random phase; the DC bin (and the
     Nyquist bin when present) keeps its magnitude with a
     random sign. Each channel's amplitude spectrum is
     therefore preserved exactly while the waveform
     changes. SAME capture, SAME timing, SAME drive budget
     (the scrambled waveform is scaled to the same budget
     with its own single scalar). RNG:
     np.random.default_rng((20261206, k)) at boundary k -
     deterministic, fixed in advance (same seeds as
     Run 11).
  3. CIRCULATION ALONE: no intervention - Run 10 Form A,
     RECOMPUTED in this rig (not copied) and checked
     against Run 10's published Form A table (check V3).
- DRIVE BUDGET (Linear's term; it is a budget on the
  applied drive waveform, NEVER called injected energy):
  per configuration, the reference is the TRIP-1 APPLIED
  DRIVE - the initial replay injection, i.e. the recorded
  strip waveform injected time-reversed over `steps`
  steps - quantified as the sum of squared drive samples
  across the replay strip and window:
      S_ref = sum_{t,ch} rec[t, ch]^2
  over the full initial injection (all `steps` steps x
  all strip channels of that configuration). The budget
  for every boundary replay is
      Budget = BUDGET_FRACTION * S_ref,
      BUDGET_FRACTION = 1.0 (pre-committed, exact).
  At each boundary, the fresh and the scrambled replay
  waveforms are each scaled to that same budget with ONE
  scalar per waveform: scalar = sqrt(Budget / S_wave),
  where S_wave is the sum of squared samples of the
  waveform to be injected (the capture itself for the
  fresh arm; the phase-scrambled capture for the scrambled
  arm - scrambling preserves the sum of squares to
  numerical precision, so at a shared capture the two
  scalars agree to numerical precision).
  ZERO-CAPTURE RULE (pre-committed): if a waveform's sum
  of squares S_wave falls below SKIP_FRACTION * S_ref,
  with SKIP_FRACTION = 1e-12 (pre-committed, exact), the
  replay at that boundary is SKIPPED and logged - a
  near-zero capture is never amplified toward the budget.
- FIELD-ENERGY CEILING (pre-committed): per configuration,
  the ceiling is
      Ceiling = CEILING_FACTOR * E_1,
      CEILING_FACTOR = 2.0 (pre-committed, exact),
  where E_1 is the configuration's trip-1 WINDOW-MEAN
  total field energy (the same window-mean measure as
  Runs 10-11; identical across arms by construction - the
  first capture begins after trip 1's window closes).
  The ceiling is CHECKED at every trip window (trips
  1-10) in every arm. A breach in the fresh arm is scored
  as a FAILURE OF BOUNDED PERSISTENCE for that
  configuration: the run is NOT excluded and its dwell
  values are still reported. Breaches in the other arms
  are reported alongside.
- SCORING: the same fixed focal-dwell windows as Runs
  10-11.
  PRIMARY ENDPOINT: TRIP 2, thresholds unchanged from
  Run 11 - per configuration the fresh arm PASSES only if
  BOTH hold: (a) recovery - fresh trip-2 dwell index >=
  25% of that configuration's trip-1 index; (b) margin -
  fresh trip-2 index >= 2x the scrambled control's trip-2
  index in the same configuration.
  PERSISTENCE: an EVERY-TRIP REFOCUSING claim for a
  configuration requires ALL of trips 3-10 to clear BOTH
  thresholds in the fresh arm (recovery at trip k = fresh
  trip-k index >= 25% of trip-1 index; margin at trip k =
  fresh trip-k index >= 2x the scrambled control's trip-k
  index) AND to stay within the field-energy ceiling at
  every one of those trip windows. Per-trip pass/fail is
  scored and reported for every trip 3-10, so partial
  persistence is visible without overstating it. Field
  energy is reported alongside dwell for all arms, every
  trip.
  The Run 10 floor flag is carried over (a trip whose
  index falls below 1% of its configuration's trip-1 index
  is flagged "below floor").
- LANGUAGE (Linear's discipline, stated in advance):
  equal drive budget does not guarantee equal net energy
  added to the field. The net energy difference of each
  intervention arm against circulation alone is reported
  per trip, as a NET ENERGY DIFFERENCE - not an
  independent measurement of source work; any agreement
  between traces is an internal consistency check, not
  validation. The boundary-1 paired comparison is
  described as varying replay phase at fixed spectrum and
  applied drive budget; realized field energy was not
  matched.
- NAMING (Linear's rule): if the fresh arm recovers the
  focus it is ACTIVE REFOCUSING, never passive
  persistence. "Bounded / sustained active refocusing"
  may be claimed for a configuration ONLY if the
  every-trip rule above passes in full; otherwise the
  report states exactly which weaker claim the scores
  support.
- Trip 1 is identical across the three arms by
  construction (the first capture begins after trip 1's
  window closes); check V5 verifies this numerically.
- Supplementary only (as in Runs 10-11): focal energy
  sampled every 10 steps across each replay (the "trace").

SANITY CHECKS (reported, pass or fail):
 V1. The Run 8 code path replicates Run 4's width-80
     primary matched-energy numbers at zero loss on the
     200 grid (the standing regression check, as in
     Runs 8-11).
 V2. Wrap correctness: translation invariance of the
     wrapped solver on the empty map (delta vs delta
     shifted by N/2 in axis 1); max deviation at machine
     precision.
 V3. Circulation-alone reproduction: the circulation-alone
     arm recomputed here must reproduce Run 10's published
     Form A normalized dwell indices (trips 1, 2, 10 for
     all eight configurations; tolerance 6e-4 - the
     published table is rounded to 4 decimals).
 V4. The scramble: for every scrambled replay actually
     injected, the per-channel amplitude spectrum of the
     scrambled waveform must equal the captured waveform's
     (max relative deviation reported), the waveform must
     actually change (correlation with the original < 0.99
     and max abs difference > 0), AND the spectrum must
     still be preserved UNDER SCALING: the amplitude
     spectrum of the scaled scrambled waveform must equal
     the scaled captured waveform's spectrum (max relative
     deviation reported).
 V5. Arm identity before intervention: trip-1 dwell
     indices of the three arms agree to numerical
     precision in every configuration.
 V6. The drive budget: for every boundary replay actually
     injected (both intervention arms), the sum of squared
     drive samples of the SCALED waveform must equal the
     budget (BUDGET_FRACTION * S_ref) to near machine
     precision; the worst relative deviation across all
     replays is reported. Skipped replays (zero-capture
     rule) are logged and counted, not checked.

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
RUNTIME_BUDGET_S = 600.0      # grid-300 inclusion rule
SCRAMBLE_SEED = 20261206      # pre-committed (same as Run 11)
RECOVERY_MIN = 0.25           # pre-committed threshold (a)
MARGIN_MIN = 2.0              # pre-committed threshold (b)
BUDGET_FRACTION = 1.0         # pre-committed, exact (Run 12)
SKIP_FRACTION = 1e-12         # pre-committed, exact (Run 12)
CEILING_FACTOR = 2.0          # pre-committed, exact (Run 12)
ARMS = ("fresh", "scrambled", "alone")


# ---------------------------------------------------------------- maps
# (make_maps / focal_mask / true_energy / focal_energy copied
# verbatim from awr_pco_run8.py via awr_pco_run10_toroidal.py)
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
# Copied verbatim from awr_pco_run10_toroidal.py.
def step_wrapped(Ez, Hx, Hy, eps):
    Hx -= CFL * (np.roll(Ez, -1, axis=1) - Ez)
    Hy += CFL * (np.roll(Ez, -1, axis=0) - Ez)
    curl_H = (Hy - np.roll(Hy, 1, axis=0)) - (Hx - np.roll(Hx, 1, axis=1))
    Ez += (CFL / eps) * curl_H
    return Ez, Hx, Hy


def forward10(eps, source, steps, rev_step, pulse, col, r0, r1):
    """Standard drive; record Ez on the strip; pre_true at
    rev_step - 1 (the established normalization point).
    Copied verbatim from awr_pco_run10_toroidal.py."""
    N = eps.shape[0]
    dur, center, width, freq = pulse
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, r1 - r0))
    pre_true = None
    for t in range(steps):
        if t < dur:
            Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Ez, Hx, Hy = step_wrapped(Ez, Hx, Hy, eps)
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
    numbers for this replay. Identical to Run 11."""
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


# ------------------------------------------------------------- replay12
def replay12(eps, source, mask, steps, rec_init, col, r0, r1,
             t0, trip_steps, win, arm, tau, cap_dur):
    """The Run 11 replay (initial time-reversed injection for
    `steps` steps, then free circulation on the torus, with a
    per-trip-boundary capture / (scrambled) conjugate /
    replay cycle) with Run 12's GAIN CONTROL added: every
    boundary replay waveform is scaled by ONE scalar to the
    pre-committed drive budget (BUDGET_FRACTION * S_ref,
    S_ref = sum of squared samples of the initial injection
    waveform - the trip-1 applied drive), unless the
    zero-capture rule skips it. The strip signal is recorded
    passively at every step. Returns the per-trip table, the
    stride-10 focal trace (supplementary), the per-boundary
    budget log, and (scrambled arm) the per-boundary
    scramble verification stats (including the under-scaling
    spectrum check)."""
    N = eps.shape[0]
    total = t0 + (TRIPS - 1) * trip_steps + win // 2 + 2
    centers = [t0 + k * trip_steps for k in range(TRIPS)]
    need = np.zeros(total, dtype=bool)
    for c in centers:
        need[c - win // 2:c - win // 2 + win] = True
    need[steps] = True            # end of initial injection
    need[total - 1] = True        # final step
    w = r1 - r0
    # drive budget reference: the trip-1 applied drive = the
    # initial injection waveform itself (time reversal does
    # not change the sum of squares).
    s_ref = float(np.sum(rec_init ** 2))
    budget = BUDGET_FRACTION * s_ref
    skip_threshold = SKIP_FRACTION * s_ref
    # intervention schedule: boundary k -> (capture start,
    # injection start); injection runs cap_dur steps from the
    # capture end.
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
    processed = {}                # boundary -> scaled waveform or None (skip)
    scramble_stats = []
    budget_stats = []
    for t in range(total):
        if t < steps:
            Ez[col, r0:r1] += rec_init[steps - 1 - t]
        if t in inj_step:
            k, u = inj_step[t]
            if k not in processed:
                s, e = sched[k]
                cap = strip_buf[s:e].copy()
                assert cap.shape == (cap_dur, w)
                if arm == "fresh":
                    wave = cap
                    st = None
                else:
                    wave, st = scramble_waveform(cap, k)
                s_wave = float(np.sum(wave ** 2))
                if s_wave < skip_threshold:
                    processed[k] = None
                    budget_stats.append({
                        "boundary": int(k), "s_wave": s_wave,
                        "scalar": None, "achieved_sumsq": None,
                        "budget_rel_dev": None, "skipped": True})
                else:
                    scalar = float(np.sqrt(budget / s_wave))
                    scaled = scalar * wave
                    achieved = float(np.sum(scaled ** 2))
                    processed[k] = scaled
                    budget_stats.append({
                        "boundary": int(k), "s_wave": s_wave,
                        "scalar": scalar, "achieved_sumsq": achieved,
                        "budget_rel_dev":
                            abs(achieved - budget) / budget,
                        "skipped": False})
                    if st is not None:
                        # V4 under scaling: spectrum of the
                        # scaled scrambled waveform vs the
                        # scaled capture's spectrum.
                        Xs = np.fft.rfft(scaled, axis=0)
                        Xc = np.fft.rfft(scalar * cap, axis=0)
                        magc = np.abs(Xc)
                        sc = float(np.max(magc)) if np.max(magc) > 0 \
                            else 1.0
                        st["spectrum_max_rel_dev_scaled"] = float(
                            np.max(np.abs(np.abs(Xs) - magc))) / sc
                        scramble_stats.append(st)
            if processed[k] is not None:
                Ez[col, r0:r1] += processed[k][cap_dur - 1 - u]
        Ez, Hx, Hy = step_wrapped(Ez, Hx, Hy, eps)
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
            "s_ref": s_ref, "budget": budget,
            "budget_stats": budget_stats,
            "scramble_stats": scramble_stats,
            "trace": {"steps": trace_steps, "focal": trace_focal}}


# ---------------------------------------------------------------- setup
t_start = time.time()
out = {"verification_run8_path": None, "verification_wrap": None,
       "verification_alone_reproduction": None,
       "run12": [], "grid300_decision": None}

# ------------------------------------------- verification 1: Run 8 path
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

# ------------------------------------------- verification 2: the wrap
print("=" * 78)
print("VERIFICATION 2: wrapped solver - translation invariance on "
      "the empty map (delta vs delta shifted by N/2 in axis 1)")
Nv = 200
eps_v = np.ones((Nv, Nv))
shift = Nv // 2
fields = {}
for lbl, cell in (("base", (70, 160)), ("shifted", (70, 160 - shift))):
    Ez = np.zeros((Nv, Nv)); Hx = np.zeros((Nv, Nv)); Hy = np.zeros((Nv, Nv))
    Ez[cell] = 1.0
    e_start = true_energy(Ez, Hx, Hy, eps_v)
    for t in range(160):
        Ez, Hx, Hy = step_wrapped(Ez, Hx, Hy, eps_v)
    fields[lbl] = (Ez, Hx, Hy, e_start,
                   true_energy(Ez, Hx, Hy, eps_v))
EzA, HxA, HyA, eA0, eA1 = fields["base"]
EzB, HxB, HyB, eB0, eB1 = fields["shifted"]
dev = max(float(np.max(np.abs(EzB - np.roll(EzA, -shift, axis=1)))),
          float(np.max(np.abs(HxB - np.roll(HxA, -shift, axis=1)))),
          float(np.max(np.abs(HyB - np.roll(HyA, -shift, axis=1)))))
print(f"  max |field_shifted - roll(field_base)| after 160 steps: "
      f"{dev:.3e}")
assert dev < 1e-10, f"wrap check FAILED: deviation {dev}"
out["verification_wrap"] = {"max_deviation": dev,
                             "energy_start": eA0, "energy_end": eA1}
print("  -> Wrap is exact: the shifted run is the roll of the "
      "base run to machine precision.")

# ------------------------------------------------------------ the run
print("=" * 78)
print("RUN 12: gain control (drive budget x1.0 of trip-1 drive, "
      "field-energy ceiling x2.0) - widths 40/80, three arms, "
      "10 trips")
# Run 10 Form A published normalized dwell indices (trips 1, 2,
# 10) for check V3 - from run10-toroidal-results-2026-12-06.md.
RUN10_FORMA = {
    (200, "aperiodic", 40): (0.0215, 0.0004, 0.0008),
    (200, "periodic", 40): (0.0886, 0.0119, 0.0061),
    (200, "aperiodic", 80): (0.1684, 0.0016, 0.0044),
    (200, "periodic", 80): (0.1221, 0.0119, 0.0058),
    (300, "aperiodic", 40): (0.0192, 0.0011, 0.0005),
    (300, "periodic", 40): (0.0821, 0.0020, 0.0035),
    (300, "aperiodic", 80): (0.1464, 0.0028, 0.0022),
    (300, "periodic", 80): (0.1101, 0.0023, 0.0040)}
cost_per_step = {}
for N in (200, 300):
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
    replay_total = t0 + (TRIPS - 1) * t_trip + win // 2 + 2
    if N == 300:
        # mechanical inclusion rule, fixed in the header: 2 maps x
        # (1 forward + 2 widths x 3 arms replays), per-step cost
        # scaled by area
        proj_steps = 2 * (steps + 6 * replay_total)
        proj_total = (time.time() - t_start) \
            + proj_steps * cost_per_step[200] * (300 / 200) ** 2
        out["grid300_decision"] = {
            "projected_total_s": proj_total, "budget_s": RUNTIME_BUDGET_S,
            "included": bool(proj_total < RUNTIME_BUDGET_S)}
        print(f"  grid-300 rule: projected total {proj_total:.0f} s "
              f"vs budget {RUNTIME_BUDGET_S:.0f} s -> "
              f"{'INCLUDED' if proj_total < RUNTIME_BUDGET_S else 'SKIPPED'}")
        if proj_total >= RUNTIME_BUDGET_S:
            break
    print(f"  grid {N}: tau={tau}, capture duration D={cap_dur}, "
          f"t0={t0}, trip={t_trip}")
    t_grid = time.time()
    counted = 0
    for name, eps in (("aperiodic", eaN), ("periodic", epN)):
        pre, rec_wide = forward10(eps, src, steps, rev, pulse,
                                  col, r0w, r1w)
        counted += steps
        for width_base in (40, 80):
            w = int(round(width_base * gp["s"]))
            off = (w_wide - w) // 2
            rec = rec_wide[:, off:off + w]
            r0 = r0w + off
            for arm in ARMS:
                t_r = time.time()
                res = replay12(eps, src, mask_c, steps, rec, col, r0,
                               r0 + w, t0, t_trip, win, arm, tau,
                               cap_dur)
                counted += res["total_steps"]
                idx1 = res["trips"][0]["dwell_index"]
                for tr in res["trips"]:
                    tr["dwell_index_norm"] = tr["dwell_index"] / pre
                    tr["below_floor"] = bool(
                        tr["dwell_index_norm"] < FLOOR_FRAC * idx1 / pre)
                trc = res["trace"]
                pk = int(np.argmax(trc["focal"]))
                entry = {"grid": N, "map": name,
                         "width_base": width_base, "width_cells": w,
                         "arm": arm,
                         "fill": faN if name == "aperiodic" else fpN,
                         "pre_true": pre, "t0": t0,
                         "trip_steps": t_trip, "tau": tau,
                         "cap_dur": cap_dur, "trips": res["trips"],
                         "energy_end_injection":
                             res["energy_end_injection"],
                         "energy_final": res["energy_final"],
                         "s_ref": res["s_ref"], "budget": res["budget"],
                         "budget_stats": res["budget_stats"],
                         "scramble_stats": res["scramble_stats"],
                         "trace_peak_step": trc["steps"][pk],
                         "trace_peak_focal": trc["focal"][pk]}
                out["run12"].append(entry)
                i1 = res["trips"][0]["dwell_index_norm"]
                i2 = res["trips"][1]["dwell_index_norm"]
                i10 = res["trips"][-1]["dwell_index_norm"]
                print(f"  N={N} {name:9s} w={width_base} {arm:9s}: "
                      f"trip1 {i1:.4f} trip2 {i2:.4f} trip10 {i10:.4f} "
                      f"[{time.time() - t_r:.1f} s]")
    cost_per_step[N] = (time.time() - t_grid) / counted

by_key = {(e["grid"], e["map"], e["width_base"], e["arm"]): e
          for e in out["run12"]}
CONFIGS = sorted({(k[0], k[1], k[2]) for k in by_key})

# ------------------------------ V3: alone arm vs Run 10 Form A
print("=" * 78)
print("VERIFICATION 3: circulation-alone arm reproduces Run 10 "
      "Form A (trips 1/2/10, tolerance 6e-4)")
v3 = []
v3_ok = True
for (N, name, wb), ref in sorted(RUN10_FORMA.items()):
    if (N, name, wb, "alone") not in by_key:
        continue
    e = by_key[(N, name, wb, "alone")]
    got = (e["trips"][0]["dwell_index_norm"],
           e["trips"][1]["dwell_index_norm"],
           e["trips"][9]["dwell_index_norm"])
    devs = tuple(abs(g - r) for g, r in zip(got, ref))
    ok = all(d < 6e-4 for d in devs)
    v3_ok = v3_ok and ok
    v3.append({"grid": N, "map": name, "width_base": wb,
               "run10_formA_trips_1_2_10": ref,
               "run12_alone_trips_1_2_10": got,
               "abs_deviations": devs, "pass": ok})
    print(f"  N={N} {name:9s} w={wb}: run10 {ref} vs alone "
          f"({got[0]:.4f}, {got[1]:.4f}, {got[2]:.4f}) "
          f"max dev {max(devs):.2e} -> {'PASS' if ok else 'FAIL'}")
out["verification_alone_reproduction"] = {"checks": v3, "pass": v3_ok}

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
    print(f"  N={N} {name:9s} w={wb}: trip1 spread across arms "
          f"{spread:.2e} -> {'PASS' if ok else 'FAIL'}")
out["verification_arm_identity"] = {"checks": v5, "pass": v5_ok}

# ------------------------------ V4: the scramble (incl. scaling)
print("=" * 78)
print("VERIFICATION 4: scramble spectrum preservation / change, "
      "and spectrum preservation under scaling")
all_stats = []
for e in out["run12"]:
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

# ------------------------------ V6: the drive budget
print("=" * 78)
print("VERIFICATION 6: scaled replays hit the drive budget "
      "(worst relative deviation across all injected replays)")
all_budget = []
n_skipped = 0
for e in out["run12"]:
    for bs in e["budget_stats"]:
        bs2 = dict(bs)
        bs2.update({"grid": e["grid"], "map": e["map"],
                    "width_base": e["width_base"], "arm": e["arm"]})
        all_budget.append(bs2)
        if bs["skipped"]:
            n_skipped += 1
injected = [b for b in all_budget if not b["skipped"]]
if injected:
    worst_bdev = max(b["budget_rel_dev"] for b in injected)
    v6_ok = bool(worst_bdev < 1e-9)
    scalars = [b["scalar"] for b in injected]
    print(f"  {len(injected)} replays injected, {n_skipped} "
          f"skipped (zero-capture rule): worst budget rel dev "
          f"{worst_bdev:.2e}; scalars range "
          f"{min(scalars):.4g}..{max(scalars):.4g} -> "
          f"{'PASS' if v6_ok else 'FAIL'}")
else:
    worst_bdev = None
    v6_ok = False
    print("  no replays injected -> FAIL")
out["verification_budget"] = {
    "n_injected": len(injected), "n_skipped": n_skipped,
    "worst_budget_rel_dev": worst_bdev,
    "scalar_min": min(scalars) if injected else None,
    "scalar_max": max(scalars) if injected else None,
    "pass": v6_ok, "per_replay": all_budget}

# ------------------------------ ceiling check (all arms, all trips)
print("=" * 78)
print("FIELD-ENERGY CEILING: window-mean total energy vs "
      f"{CEILING_FACTOR}x trip-1, every arm, every trip")
ceilings = []
for (N, name, wb) in CONFIGS:
    e1 = by_key[(N, name, wb, "alone")]["trips"][0]["energy_winmean"]
    ceiling = CEILING_FACTOR * e1
    row = {"grid": N, "map": name, "width_base": wb,
           "trip1_energy_winmean": e1, "ceiling": ceiling,
           "arms": {}}
    for arm in ARMS:
        e = by_key[(N, name, wb, arm)]
        ratios = [t["energy_winmean"] / e1 for t in e["trips"]]
        breaches = [t["trip"] for t, r in zip(e["trips"], ratios)
                    if r > CEILING_FACTOR]
        row["arms"][arm] = {"energy_ratios_vs_trip1": ratios,
                            "breach_trips": breaches}
    ceilings.append(row)
    fb = row["arms"]["fresh"]["breach_trips"]
    print(f"  N={N} {name:9s} w={wb}: E1 {e1:.3f}, ceiling "
          f"{ceiling:.3f}; fresh-arm breach trips: "
          f"{fb if fb else 'none'}")
out["ceiling_check"] = ceilings

# ------------------------------ primary endpoint scoring
print("=" * 78)
print("PRIMARY ENDPOINT (trip 2): recovery >= 25% of trip 1 AND "
      "margin >= 2x scrambled - both required")
endpoint = []
for (N, name, wb) in CONFIGS:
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
    endpoint.append({"grid": N, "map": name, "width_base": wb,
                     "trip1": i1, "fresh_trip2": f2,
                     "scrambled_trip2": s2, "alone_trip2": a2,
                     "recovery_frac": recovery, "margin": margin,
                     "recovery_pass": rec_ok, "margin_pass": mar_ok,
                     "pass": rec_ok and mar_ok})
    print(f"  N={N} {name:9s} w={wb}: trip1 {i1:.4f}  fresh2 "
          f"{f2:.4f} (recovery {recovery:.3f} "
          f"{'PASS' if rec_ok else 'FAIL'})  scrambled2 {s2:.4f}  "
          f"margin {margin:.2f}x {'PASS' if mar_ok else 'FAIL'}  "
          f"alone2 {a2:.4f}  => "
          f"{'PASS' if (rec_ok and mar_ok) else 'FAIL'}")
out["endpoint_trip2"] = endpoint

# ------------------------------ persistence scoring (trips 3-10)
print("=" * 78)
print("PERSISTENCE (trips 3-10): per-trip recovery >= 25% AND "
      "margin >= 2x AND fresh arm within ceiling - every-trip "
      "refocusing requires ALL trips to pass")
ceil_by_cfg = {(c["grid"], c["map"], c["width_base"]): c
               for c in ceilings}
persistence = []
for (N, name, wb) in CONFIGS:
    f = by_key[(N, name, wb, "fresh")]
    s_ = by_key[(N, name, wb, "scrambled")]
    crow = ceil_by_cfg[(N, name, wb)]
    e1 = crow["trip1_energy_winmean"]
    ceiling = crow["ceiling"]
    i1 = f["trips"][0]["dwell_index_norm"]
    rows = []
    for k in range(3, TRIPS + 1):
        fk = f["trips"][k - 1]
        sk = s_["trips"][k - 1]
        rec_k = fk["dwell_index_norm"] / i1 if i1 > 0 else float("nan")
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
                                  and mar_k >= MARGIN_MIN and ceil_ok)})
    every = all(r["pass"] for r in rows)
    npass = sum(r["pass"] for r in rows)
    persistence.append({"grid": N, "map": name, "width_base": wb,
                        "per_trip": rows,
                        "trips_passed": npass,
                        "every_trip_pass": every})
    print(f"  N={N} {name:9s} w={wb}: trips 3-10 passed "
          f"{npass}/8 -> every-trip refocusing: "
          f"{'PASS' if every else 'FAIL'}")
out["persistence"] = persistence

# ------------------------------ net energy differences
print("=" * 78)
print("NET ENERGY DIFFERENCES (arm minus circulation alone, "
      "window-mean total energy per trip)")
net = []
for (N, name, wb) in CONFIGS:
    a = by_key[(N, name, wb, "alone")]
    wmA = [t["energy_winmean"] for t in a["trips"]]
    row = {"grid": N, "map": name, "width_base": wb}
    for arm in ("fresh", "scrambled"):
        e = by_key[(N, name, wb, arm)]
        wm = [t["energy_winmean"] for t in e["trips"]]
        row[f"net_winmean_{arm}"] = [b - a_ for b, a_ in zip(wm, wmA)]
        row[f"net_final_{arm}"] = (e["energy_final"]
                                   - a["energy_final"])
    net.append(row)
    print(f"  N={N} {name:9s} w={wb}: net final fresh "
          f"{row['net_final_fresh']:+.2f}, scrambled "
          f"{row['net_final_scrambled']:+.2f}")
out["net_energy_differences"] = net

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run12-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run12-numbers.json)")
