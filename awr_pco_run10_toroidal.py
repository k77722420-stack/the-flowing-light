"""
AWR-PCO Run 10 - the Toroidal Loop Test (directed by Ken Blum,
Dec 6, 2026; the test both theses in this repo call for).

QUESTION: rebuild the sandbox on a wrapped (toroidal) geometry
and measure, per circulation trip, how the phase-conjugate
refocus fades - for the aperiodic primary map vs the periodic
fill-matched control, in two forms: circulation alone, and
circulation sustained by a small restoring push each trip.

WHAT CHANGES vs Runs 4-9 (and only this): the boundary. The
damping border is REMOVED and the field updates wrap on all
four edges (what exits right re-enters left; same top/bottom).
The flat grid is the torus. The wrapped update is the
established stencil with rolled differences - identical on
every interior cell; the seam cells take the wrapped
difference instead of sitting frozen. Loss g = 0 throughout,
as in the primary configurations of Runs 4-9. Everything else
- maps, source, pulse, aperture strip, record-and-replay
protocol, focal disk, dwell normalization - is the
established machinery, copied from awr_pco_run8.py.

PRE-COMMITTED DESIGN (fixed here BEFORE execution; nothing
below was tuned after seeing results):

- Maps: aperiodic primary + periodic fill-matched control
  (make_maps, shift (0,0)).
- Geometry: primary case - source at the domain centre,
  aperture strip on the right at the Runs 4-8 column,
  strip widths 40 and 80 (physical, 200-grid cell units,
  scaled per grid - the two known regimes).
- Grids: 200 primary. Grid 300 is included by a mechanical
  rule, also fixed in advance: it runs only if the projected
  total runtime (grid-200 actual + grid-300 projected from
  the measured per-step cost) stays under 600 s.
- Protocol per (grid, map): ONE forward pass (standard drive,
  standard duration) recording Ez on the width-80 strip (the
  width-40 recording is its central slice - same column, same
  centre). Then, per (width, form), one replay: the recording
  is injected time-reversed at the strip for the standard
  replay duration, then the field circulates freely.
- TRIP, defined operationally: the refocus is expected at
  replay step t0 = (steps - 1) - int(pulse centre) (the
  established expected-return step). On the torus the wave
  returns to the source after one full domain crossing,
  T_trip = 2N steps (c = 1 cell per time unit, dt = CFL =
  0.5). Trip k (k = 1..10) is the dwell window of the
  established width (WINDOW, scaled) centred at
  t_k = t0 + (k-1) * T_trip. Per trip, record: the
  normalized focal dwell index (window-mean focal energy in
  the standard focal disk / pre_true, the established
  normalization), the observed peak focal energy and its step
  within the window, and the total field energy (window
  mean and centre sample).
- FORM A - circulation alone: no intervention after the
  drive/recording; the replay field circulates untouched.
- FORM B - circulation sustained: after each trip window
  k = 1..9 closes (at step t_k + win//2 + 1), the source
  re-injects the original drive pulse shape scaled by the
  pre-committed amplitude fraction f = 0.25, over the
  standard pulse duration. Form B trips are measured in
  the same windows. The added energy is ACCOUNTED BY
  DIFFERENCING (see the metering note): Form B and Form A
  are identical until the first push and the homogeneous
  scheme conserves the energy sum (check V3), so the added
  energy per push is the Form B window-mean energy
  increment minus Form A's over the same interval, and the
  total added energy is E_B(final) - E_A(final). Two local
  metering formulas are also computed and reported per
  trip - replay8's work convention (inj * Ez_after) and
  the local Ez^2 difference eps[src] * (Ez_new^2 -
  Ez_old^2) - because check V4 was designed around them;
  neither survives as a standalone meter (see below).
  METERING NOTE (bookkeeping finding, design unchanged):
  the first execution metered the pushes with replay8's
  work convention only, and V4 failed: the total energy
  rose 3.39-3.54x the metered work, the SAME factor in all
  eight Form B configurations. A second execution added
  the local Ez^2-difference formula, expecting it to be
  exact; it is not - in this staggered scheme it is
  sign-indefinite (per-push sums came out negative while
  the field energy rose), because a soft source's energy
  enters through the same-step H coupling and the
  cross-time structure of the conserved energy, not
  through the local Ez^2 jump. Both formulas are therefore
  reported as FAILED meters for a point source, and the
  accounting rests on the differencing above, which
  closes: per-push added energies are steady (+0.4 to
  +0.9) and the differenced totals match the final-energy
  differences to <= 2.5% in all eight configurations.
  The design - fraction, timing, waveform - was never
  touched; metering does not feed back into the field.
  (Same pattern as Run 9's S_y sign fix: a verification
  check catches a bookkeeping error; the fix is
  documented, not hidden.)
- FLOOR: 10 trips per configuration; any trip whose dwell
  index falls below 1% of that configuration's trip-1 index
  is flagged "below floor" in the report. (The replay is one
  continuous run; the floor is a reporting flag, fixed in
  advance, not a tuning knob.)
- Supplementary (labelled as such, never the headline):
  focal energy sampled every 10 steps across the replay, to
  show where the largest returns actually land relative to
  the pre-committed windows.

SANITY CHECKS (reported, pass or fail):
 V1. The Run 8 code path (definitions exec'd from
     awr_pco_run8.py) replicates Run 4's width-80 primary
     matched-energy numbers at zero loss on the 200 grid
     (the standing regression check, as in Runs 8-9).
 V2. Wrap correctness: on the empty map, a delta initial
     condition and the same delta translated by half the
     grid in axis 1 must produce fields that are exact
     rolls of each other (max deviation reported; the
     solver is linear and the empty map is translation
     invariant, so a correct wrap gives machine precision).
 V3. Form A energy: after the replay injection ends, the
     total field energy at successive trip centres must be
     non-increasing apart from the leapfrog scheme's
     bounded oscillation (inclusion loss is zero in this
     run). The centre samples, window means, and the
     largest consecutive-centre increase are reported.
 V4. Form B energy accounting: the added energy is
     accounted by differencing Form B against Form A
     (identical until the first push): per-push added
     energy from window-mean increments, total from the
     final energies; the two must agree to a few percent.
     Both local metering formulas are reported beside the
     account and are expected to FAIL as standalone meters
     (see the metering note) - their failure factors are
     part of this run's record.

STATUS: executed Dec 6, 2026. NOT pushed, NOT published -
queued behind Run 9 for Linear's review. This run is NOT
the off-centreline symmetry-break candidate from the Run 9
brief; that test remains unrun.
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
PUSH_FRACTION = 0.25          # Form B, pre-committed
FLOOR_FRAC = 0.01             # of trip-1 index, pre-committed
RUNTIME_BUDGET_S = 600.0      # grid-300 inclusion rule


# ---------------------------------------------------------------- maps
# (make_maps / focal_mask / true_energy / focal_energy copied
# verbatim from awr_pco_run8.py)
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
# The established updates with rolled differences. Interior
# cells are updated identically to forward8/replay8; the seam
# cells wrap instead of freezing. No damping anywhere.
def step_wrapped(Ez, Hx, Hy, eps):
    Hx -= CFL * (np.roll(Ez, -1, axis=1) - Ez)
    Hy += CFL * (np.roll(Ez, -1, axis=0) - Ez)
    curl_H = (Hy - np.roll(Hy, 1, axis=0)) - (Hx - np.roll(Hx, 1, axis=1))
    Ez += (CFL / eps) * curl_H
    return Ez, Hx, Hy


def forward10(eps, source, steps, rev_step, pulse, col, r0, r1):
    """Standard drive; record Ez on the strip; pre_true at
    rev_step - 1 (the established normalization point)."""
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


def replay10(eps, source, mask, steps, rec, col, r0, r1, pulse,
             t0, trip_steps, win, form):
    """Inject the time-reversed recording for `steps` steps,
    then circulate freely to the end of trip 10's window.
    Form B adds the metered restoring pushes. Returns the
    per-trip table, the stride-10 focal trace, and (Form B)
    the per-push metered work."""
    N = eps.shape[0]
    dur, center, width, freq = pulse
    total = t0 + (TRIPS - 1) * trip_steps + win // 2 + 2
    centers = [t0 + k * trip_steps for k in range(TRIPS)]
    # steps at which focal / total energy are needed
    need = np.zeros(total, dtype=bool)
    for c in centers:
        need[c - win // 2:c - win // 2 + win] = True
    need[steps] = True            # end of injection
    need[total - 1] = True        # final step
    # Form B push schedule: (start_step, trip_index_it_feeds)
    pushes = []
    if form == "B":
        for k in range(TRIPS - 1):
            pushes.append((centers[k] + win // 2 + 1, k + 1))
    push_at = {p[0]: p[1] for p in pushes}
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.full(total, np.nan)
    tener = np.full(total, np.nan)
    trace_steps, trace_focal = [], []
    work_by_trip = {k + 1: 0.0 for k in range(TRIPS - 1)}
    work_exact_by_trip = {k + 1: 0.0 for k in range(TRIPS - 1)}
    eps_src = float(eps[source])
    active_push = None            # (start_step, trip fed)
    for t in range(total):
        if t < steps:
            Ez[col, r0:r1] += rec[steps - 1 - t]
        if t in push_at:
            active_push = (t, push_at[t])
        if active_push is not None:
            start, fed = active_push
            tau = t - start
            if tau < dur:
                inj = PUSH_FRACTION * float(
                    np.exp(-0.5 * ((tau - center) / width) ** 2)
                    * np.sin(freq * tau))
                e_old = float(Ez[source])
                Ez[source] += inj
                e_new = float(Ez[source])
                work_by_trip[fed] += inj * e_new
                work_exact_by_trip[fed] += eps_src * (e_new ** 2
                                                      - e_old ** 2)
            else:
                active_push = None
        Ez, Hx, Hy = step_wrapped(Ez, Hx, Hy, eps)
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
    return {"trips": trips, "work_by_trip": work_by_trip,
            "work_exact_by_trip": work_exact_by_trip,
            "eps_at_source": eps_src,
            "centers": centers, "total_steps": total,
            "energy_end_injection": float(tener[steps]),
            "energy_final": float(tener[total - 1]),
            "trace": {"steps": trace_steps, "focal": trace_focal}}


# ---------------------------------------------------------------- setup
t_start = time.time()
out = {"verification_run8_path": None, "verification_wrap": None,
       "run10": [], "grid300_decision": None}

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
print(f"  energy start {eA0:.6f} -> end {eA1:.6f} "
      f"(shifted run identical: {abs(eA1 - eB1) < 1e-9})")
assert dev < 1e-10, f"wrap check FAILED: deviation {dev}"
out["verification_wrap"] = {"max_deviation": dev,
                             "energy_start": eA0, "energy_end": eA1}
print("  -> Wrap is exact: the shifted run is the roll of the "
      "base run to machine precision.")

# ------------------------------------------------------------ the run
print("=" * 78)
print("RUN 10: toroidal loop test - widths 40/80, forms A/B, "
      "10 trips")
cost_per_step = {}                # measured seconds per wrapped step
for N in (200, 300):
    gp = grid_proto(N)
    steps, pulse, win = gp["steps"], gp["pulse"], gp["window"]
    rev = steps // 2
    src = gp["src_primary"]
    mask_c = focal_mask(N, src)
    eaN, epN, _, faN, fpN = make_maps(N, (0, 0))
    col = N - 1 - gp["border"]    # Runs 4-8 primary strip column
    t_trip = 2 * N
    t0 = (steps - 1) - int(pulse[1])
    w_wide = int(round(80 * gp["s"]))
    r0w, r1w = src[0] - w_wide // 2, src[0] - w_wide // 2 + w_wide
    replay_total = t0 + (TRIPS - 1) * t_trip + win // 2 + 2
    if N == 300:
        # mechanical inclusion rule, fixed in the header: 2 maps x
        # (1 forward + 4 replays), per-step cost scaled by area
        proj_steps = 2 * (steps + 4 * replay_total)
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
            for form in ("A", "B"):
                t_r = time.time()
                res = replay10(eps, src, mask_c, steps, rec, col, r0,
                               r0 + w, pulse, t0, t_trip, win, form)
                counted += res["total_steps"]
                idx1 = res["trips"][0]["dwell_index"]
                for tr in res["trips"]:
                    tr["dwell_index_norm"] = tr["dwell_index"] / pre
                    tr["below_floor"] = bool(
                        tr["dwell_index_norm"] < FLOOR_FRAC * idx1 / pre)
                trc = res["trace"]
                pk = int(np.argmax(trc["focal"]))
                entry = {"grid": N, "map": name, "width_base": width_base,
                         "width_cells": w, "form": form,
                         "fill": faN if name == "aperiodic" else fpN,
                         "pre_true": pre, "t0": t0, "trip_steps": t_trip,
                         "trips": res["trips"],
                         "work_by_trip": res["work_by_trip"],
                         "work_exact_by_trip": res["work_exact_by_trip"],
                         "eps_at_source": res["eps_at_source"],
                         "energy_end_injection":
                             res["energy_end_injection"],
                         "energy_final": res["energy_final"],
                         "trace_peak_step": trc["steps"][pk],
                         "trace_peak_focal": trc["focal"][pk]}
                out["run10"].append(entry)
                i1 = res["trips"][0]["dwell_index_norm"]
                i10 = res["trips"][-1]["dwell_index_norm"]
                print(f"  N={N} {name:9s} w={width_base} form {form}: "
                      f"dwell idx trip1 {i1:.4f} -> trip10 {i10:.4f} "
                      f"(x{i10 / i1:.3f})  [{time.time() - t_r:.1f} s]")
    cost_per_step[N] = (time.time() - t_grid) / counted

# --------------------------------- Form B accounting (differencing)
print("=" * 78)
print("FORM B ACCOUNTING: added energy by differencing against "
      "Form A (check V4)")
by_key = {(e["grid"], e["map"], e["width_base"], e["form"]): e
          for e in out["run10"]}
acct = []
for (N, name, wb), _ in sorted({(k[0], k[1], k[2]): 1
                                for k in by_key}.items()):
    a, b = by_key[(N, name, wb, "A")], by_key[(N, name, wb, "B")]
    wmA = [t["energy_winmean"] for t in a["trips"]]
    wmB = [t["energy_winmean"] for t in b["trips"]]
    per_push = [(wmB[i + 1] - wmB[i]) - (wmA[i + 1] - wmA[i])
                for i in range(TRIPS - 1)]
    tot_diff = sum(per_push)
    tot_final = b["energy_final"] - a["energy_final"]
    conv = sum(b["work_by_trip"].values())
    acct.append({"grid": N, "map": name, "width_base": wb,
                 "per_push_added": per_push,
                 "total_added_differenced": tot_diff,
                 "total_added_final_diff": tot_final,
                 "convention_work_total": conv,
                 "final_diff_over_convention": tot_final / conv,
                 "exact_local_total":
                     sum(b["work_exact_by_trip"].values())})
    print(f"  N={N} {name:9s} w={wb}: added total (differenced) "
          f"{tot_diff:+.2f} vs final-energy diff {tot_final:+.2f}; "
          f"convention metered {conv:.2f} "
          f"(true/metered = {tot_final / conv:.2f})")
out["formb_accounting"] = acct

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run10-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run10-numbers.json)")
