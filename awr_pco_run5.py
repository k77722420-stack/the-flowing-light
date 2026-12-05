"""
AWR-PCO Run 5 - Linear's fourth test round: isolate the delivery
effect, test the sensitivity of the wide-width lead, and start the
loss sweep.

Numerics are IDENTICAL to awr_pco_run4.py (map, damping, focal-mask,
energy and update-loop code copied verbatim; the only solver change
is an optional uniform-loss multiplier on Ez, which is exactly 1.0
at loss = 0). A verification step first replicates Run 4's width-80
primary matched-energy numbers (right edge: aperiodic matched focal
sum 33.0352, periodic 32.3705; raw inward energies 0.7565 / 0.5116).

Threads (Linear's Run 5 spec, from his Run 4 review):
  A. DELIVERY ISOLATION (primary, width 80, centered, both edges):
     sign-separated inward/outward flux at the measurement face,
     source work logged per step, an energy balance over a control
     volume (the slab from the strip face to a face 20 cells deeper),
     and a prescribed-incident (hard-drive) control replay.
  B. SENSITIVITY of the 0.6-2.4% wide-width matched-energy lead
     (primary, widths 70/80): flux face moved one cell deeper /
     shallower, and grid refinement to 300x300.
  C. LOSS SWEEP: uniform absorption (Ez multiplied by (1-g) after
     each Ez update, same g in both maps and both passes), calibrated
     in an empty-grid reference run to ~10% and ~30% energy
     attenuation over a representative strip-to-focus distance.
     Primary widths 40/60/70/80 + flip case width 60, both edges;
     inward energy re-matched independently at each level; raw
     delivery and matched-energy focusing reported separately.
"""
import numpy as np
import time
import json

CFL = 0.5
BASE_N = 200
BASE_STEPS = 420
BASE_BORDER = 18
DX_BASE = 8 * np.pi / (BASE_N - 1)          # Run 1 cell size
FOCAL_R = 5 * DX_BASE                        # focal disk radius (physical)
WINDOW = 40                                  # integration window (steps)
BASE_PULSE = (60, 25.0, 8.0, 0.35)   # (dur, center, width, freq) - Run 1
DT = CFL                                     # dx = 1, c = 1 (grid units)


# ---------------------------------------------------------------- maps
# (copied verbatim from awr_pco_run4.py)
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


def make_damping(N, border, strength=1.0):
    d = np.ones((N, N), dtype=np.float64)
    for i in range(border):
        f = (i / border) ** 2
        d[i, :] *= f
        d[N - 1 - i, :] *= f
        d[:, i] *= f
        d[:, N - 1 - i] *= f
    return d ** strength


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


# ---------------------------------------------------------------- strips
def strip_for(edge, width, offset=0, N=BASE_N, border=BASE_BORDER):
    col = (N - 1 - border) if edge == "right" else border
    c = N // 2 + offset
    return (col, c - width // 2, c - width // 2 + width)


def strip_faces(edge, N=BASE_N, border=BASE_BORDER):
    if edge == "right":
        col = N - 1 - border
        return {"col": col, "f_in": col - 1, "f_out": col, "s": 1.0}
    col = border
    return {"col": col, "f_in": col, "f_out": col - 1, "s": -1.0}


def flux_x(Ez, Hy, face, r0, r1):
    """Run 4: S_x = -Ez*Hy summed over the strip rows at one Hy face
    (a power; callers multiply by DT)."""
    ezf = 0.5 * (Ez[face, r0:r1] + Ez[face + 1, r0:r1])
    return float(np.sum(-ezf * Hy[face, r0:r1]))


def flux_x_rows(Ez, Hy, face, r0, r1):
    """Per-row S_x at one Hy face (Run 5, for sign separation)."""
    ezf = 0.5 * (Ez[face, r0:r1] + Ez[face + 1, r0:r1])
    return -ezf * Hy[face, r0:r1]


def flux_y_face(Ez, Hx, jface, c0, c1):
    """S_y = Ez*Hx summed over columns c0..c1 at the Hx face between
    rows jface and jface+1 (a power; positive = +y direction)."""
    ezf = 0.5 * (Ez[c0:c1 + 1, jface] + Ez[c0:c1 + 1, jface + 1])
    return float(np.sum(ezf * Hx[c0:c1 + 1, jface]))


def slab_cols(faces, depth=20):
    """Ez column range of the control-volume slab: from the strip
    column to `depth` cells deeper into the domain, plus the deep
    measurement face index."""
    s = faces["s"]
    col = faces["col"]
    f_deep = faces["f_in"] - depth * int(s)
    if s > 0:
        lo, hi = f_deep + 1, col
    else:
        lo, hi = col, f_deep
    return lo, hi, f_deep


def slab_energy(Ez, Hx, Hy, eps, lo, hi, r0, r1):
    sl = (slice(lo, hi + 1), slice(r0, r1))
    return float(np.sum(eps[sl] * Ez[sl] ** 2) + np.sum(Hx[sl] ** 2)
                 + np.sum(Hy[sl] ** 2))


# ---------------------------------------------------------------- passes
def forward_pass5(eps, damping, source, steps, rev_step, pulse, strip,
                  faces, loss=0.0):
    """Run 4's forward pass plus an optional uniform loss: Ez is
    multiplied by (1 - loss) right after each Ez update (loss = 0
    reproduces Run 4 exactly). Returns (pre_true, rec, incident_flux,
    recorded_e2)."""
    N = eps.shape[0]
    dur, center, width, freq = pulse
    col, r0, r1 = strip
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, r1 - r0))
    pre_true = None
    incident = 0.0
    keep = 1.0 - loss
    for t in range(steps):
        if t < dur:
            Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        if loss:
            Ez *= keep
        incident += faces["s"] * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        if t == rev_step - 1:
            pre_true = true_energy(Ez, Hx, Hy, eps)
        Ez *= damping; Hx *= damping; Hy *= damping
        rec[t] = Ez[col, r0:r1]
    recorded_e2 = float(np.sum(rec ** 2))
    return pre_true, rec, incident, recorded_e2


def replay_pass5(eps, damping, source, mask, steps, strip, faces, rec,
                 scale=1.0, loss=0.0, hard=False, series=False,
                 balance=False):
    """Run 4's replay pass plus: optional uniform loss, optional
    HARD drive (strip Ez overwritten with the prescribed value at the
    start of each step instead of soft-added), optional per-step
    series (source work, sign-separated inward/outward flux parts at
    the inner face), and an optional control-volume energy balance
    over the slab between the strip face and a face 20 cells deeper.
    Returns a dict."""
    N = eps.shape[0]
    col, r0, r1 = strip
    s = faces["s"]
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.zeros(steps)
    peak_ez2 = 0.0
    inward = 0.0
    outward = 0.0
    work = 0.0
    keep = 1.0 - loss
    if series:
        work_t = np.zeros(steps)
        in_part_t = np.zeros(steps)
        out_part_t = np.zeros(steps)
    if balance:
        lo, hi, f_deep = slab_cols(faces)
        deep_out = 0.0
        outer_out = 0.0
        side_out = 0.0
    for t in range(steps):
        inj = scale * rec[steps - 1 - t]
        if hard:
            Ez[col, r0:r1] = inj
        else:
            Ez[col, r0:r1] += inj
            w = float(np.sum(inj * Ez[col, r0:r1]))
            work += w
            if series:
                work_t[t] = w
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        if loss:
            Ez *= keep
        inward += -s * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        outward += s * flux_x(Ez, Hy, faces["f_out"], r0, r1) * DT
        if series:
            rows = flux_x_rows(Ez, Hy, faces["f_in"], r0, r1)
            inw_row = -s * rows            # per-row inward power
            in_part_t[t] = float(np.sum(np.maximum(inw_row, 0.0))) * DT
            out_part_t[t] = float(np.sum(np.maximum(-inw_row, 0.0))) * DT
        if balance:
            deep_out += -s * flux_x(Ez, Hy, f_deep, r0, r1) * DT
            outer_out += s * flux_x(Ez, Hy, faces["f_out"], r0, r1) * DT
            side_out += (-flux_y_face(Ez, Hx, r0 - 1, lo, hi)
                         + flux_y_face(Ez, Hx, r1 - 1, lo, hi)) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
        if t >= steps // 2:
            e = Ez[source] ** 2
            if e > peak_ez2:
                peak_ez2 = e
    out = {"focal": focal, "peak_ez2": peak_ez2, "inward": inward,
           "outward": outward, "work": work}
    if series:
        out["work_series"] = work_t
        out["in_part_series"] = in_part_t
        out["out_part_series"] = out_part_t
        out["in_part"] = float(np.sum(in_part_t))
        out["out_part"] = float(np.sum(out_part_t))
    if balance:
        stored = slab_energy(Ez, Hx, Hy, eps, lo, hi, r0, r1)
        net_out = deep_out + outer_out + side_out
        resid = work - stored - net_out
        out["balance"] = {"work": work, "stored_final": stored,
                          "deep_out": deep_out, "outer_out": outer_out,
                          "side_out": side_out, "net_out": net_out,
                          "residual": resid,
                          "residual_pct_of_work": 100.0 * resid / work
                          if work else float("nan"),
                          "slab_cols": [lo, hi], "f_deep": f_deep}
    return out


def dwell(focal, pre_true, steps, pulse):
    """Run 4's fixed full 40-step window (expected arrival
    (steps-1) - pulse_center; window steps 374-413 at base size)."""
    center = int(pulse[1])
    expected = (steps - 1) - center
    w0 = expected - WINDOW // 2
    seg = focal[w0:w0 + WINDOW]
    assert len(seg) == WINDOW, f"window clipped: {len(seg)} samples"
    raw_sum = float(np.sum(seg))
    return {"expected_step": expected, "window_start": w0,
            "raw_focal_sum": raw_sum, "index_pre": (raw_sum / WINDOW) / pre_true}


def dwell_win(focal, pre_true, steps, center_step, win):
    """Windowed dwell with explicit center/window (refinement runs)."""
    expected = (steps - 1) - int(center_step)
    w0 = expected - win // 2
    seg = focal[w0:w0 + win]
    assert len(seg) == win, f"window clipped: {len(seg)} samples"
    raw_sum = float(np.sum(seg))
    return {"expected_step": expected, "window_start": w0,
            "raw_focal_sum": raw_sum, "index_pre": (raw_sum / win) / pre_true}


# ---------------------------------------------------------------- setup
t_start = time.time()
N, STEPS, BORDER = BASE_N, BASE_STEPS, BASE_BORDER
REV = STEPS // 2
damp = make_damping(N, BORDER)

PRIMARY = ("primary", (100, 100), (0, 0))
FLIP = ("denominator-flip", (70, 130), (0, 0))
EDGES = ["right", "left"]

_maps_cache = {}


def maps_for(shift, n=N):
    key = (shift, n)
    if key not in _maps_cache:
        ea, ep, _, _, _ = make_maps(n, shift)
        _maps_cache[key] = (("aperiodic", ea), ("periodic", ep))
    return _maps_cache[key]


def matched_replay(eps, damping_, src, mask, steps, strip, faces, rec,
                   raw_inward, target, loss=0.0, pulse=BASE_PULSE):
    """Rescale-and-rerun matched-energy replay (Run 4 procedure).
    Returns (matched_result_dict, dwell_dict)."""
    scale = float(np.sqrt(target / raw_inward))
    if abs(scale - 1.0) < 1e-12:
        return None, scale
    res = replay_pass5(eps, damping_, src, mask, steps, strip, faces,
                       rec, scale=scale, loss=loss)
    return res, scale


out = {"verification": None, "threadA": [], "threadB_face": [],
       "threadB_refine": [], "calibration": None, "threadC_raw": [],
       "threadC_matched": []}

# ------------------------------------------------------- verification
print("=" * 78)
print("VERIFICATION: replicate Run 4 width-80 primary matched-energy "
      "numbers (loss = 0)")
ea, ep, _, fa, fp = make_maps(N, (0, 0))
mask_p = focal_mask(N, (100, 100))
ver = {}
for edge in EDGES:
    strip = strip_for(edge, 80)
    faces = strip_faces(edge)
    per = {}
    for name, eps in (("aperiodic", ea), ("periodic", ep)):
        pre, rec, inc, _ = forward_pass5(eps, damp, (100, 100), STEPS,
                                         REV, BASE_PULSE, strip, faces)
        raw = replay_pass5(eps, damp, (100, 100), mask_p, STEPS, strip,
                           faces, rec)
        per[name] = (eps, pre, rec, raw)
    target = min(per["aperiodic"][3]["inward"], per["periodic"][3]["inward"])
    for name, (eps, pre, rec, raw) in per.items():
        res, scale = matched_replay(eps, damp, (100, 100), mask_p, STEPS,
                                    strip, faces, rec, raw["inward"], target)
        m = res if res is not None else raw
        dw = dwell(m["focal"], pre, STEPS, BASE_PULSE)
        ver[f"{edge}_{name}"] = {"inward_raw": raw["inward"],
                                 "matched_focal_sum": dw["raw_focal_sum"]}
        print(f"  {edge:5s} {name:9s} inward(raw)={raw['inward']:.4f}  "
              f"matched focal sum={dw['raw_focal_sum']:.4f}")
print("  Run 4 reference: right aperiodic inward 0.7565, matched sum "
      "33.0352; right periodic inward 0.5116, matched sum 32.3705; "
      "left aperiodic matched sum 31.9588; left periodic 31.2148")
assert abs(ver["right_aperiodic"]["inward_raw"] - 0.7565) < 0.001
assert abs(ver["right_periodic"]["inward_raw"] - 0.5116) < 0.001
assert abs(ver["right_aperiodic"]["matched_focal_sum"] - 33.0352) < 0.01
assert abs(ver["right_periodic"]["matched_focal_sum"] - 32.3705) < 0.01
assert abs(ver["left_aperiodic"]["matched_focal_sum"] - 31.9588) < 0.01
assert abs(ver["left_periodic"]["matched_focal_sum"] - 31.2148) < 0.01
out["verification"] = ver
print("  -> Run 5 numerics replicate Run 4 exactly (loss = 0).")

# ------------------------------------------------------- A: delivery
print("=" * 78)
print("A. DELIVERY ISOLATION: primary, width 80, centered, both edges")
for edge in EDGES:
    strip = strip_for(edge, 80)
    faces = strip_faces(edge)
    row = {"edge": edge, "maps": {}}
    for name, eps in maps_for((0, 0)):
        pre, rec, inc, _ = forward_pass5(eps, damp, (100, 100), STEPS,
                                         REV, BASE_PULSE, strip, faces)
        soft = replay_pass5(eps, damp, (100, 100), mask_p, STEPS, strip,
                            faces, rec, series=True, balance=True)
        hard = replay_pass5(eps, damp, (100, 100), mask_p, STEPS, strip,
                            faces, rec, hard=True)
        dw_soft = dwell(soft["focal"], pre, STEPS, BASE_PULSE)
        dw_hard = dwell(hard["focal"], pre, STEPS, BASE_PULSE)
        b = soft["balance"]
        entry = {
            "incident_flux": inc,
            "soft": {"inward_net": soft["inward"],
                     "in_part": soft["in_part"],
                     "out_part": soft["out_part"],
                     "outer_face_outward": soft["outward"],
                     "work": soft["work"],
                     "focal_sum": dw_soft["raw_focal_sum"],
                     "work_peak_step": int(np.argmax(soft["work_series"])),
                     "in_part_peak_step": int(np.argmax(soft["in_part_series"]))},
            "hard": {"inward_net": hard["inward"],
                     "outer_face_outward": hard["outward"],
                     "focal_sum": dw_hard["raw_focal_sum"]},
            "balance": b}
        row["maps"][name] = entry
        print(f"  {edge:5s} {name:9s} inc={inc:.4f} | SOFT inward net "
              f"{soft['inward']:.4f} (in-part {soft['in_part']:.4f}, "
              f"out-part {soft['out_part']:.4f}) work {soft['work']:.4f} "
              f"focal {dw_soft['raw_focal_sum']:.4f} | HARD inward "
              f"{hard['inward']:.4f} focal {dw_hard['raw_focal_sum']:.4f}")
        print(f"         balance: work {b['work']:.4f} = stored "
              f"{b['stored_final']:.4f} + deep {b['deep_out']:.4f} + "
              f"outer {b['outer_out']:.4f} + side {b['side_out']:.4f} + "
              f"residual {b['residual']:.4f} "
              f"({b['residual_pct_of_work']:+.2f}% of work)")
        np.savez(f"/tmp/run5-series-{edge}-{name}.npz",
                 work=soft["work_series"], in_part=soft["in_part_series"],
                 out_part=soft["out_part_series"])
    a = row["maps"]["aperiodic"]; p = row["maps"]["periodic"]
    row["ratios"] = {
        "soft_inward_AP": a["soft"]["inward_net"] / p["soft"]["inward_net"],
        "hard_inward_AP": a["hard"]["inward_net"] / p["hard"]["inward_net"],
        "incident_AP": a["incident_flux"] / p["incident_flux"],
        "work_AP": a["soft"]["work"] / p["soft"]["work"]}
    print(f"  {edge:5s} ratios A/P: incident "
          f"{row['ratios']['incident_AP']:.4f}, soft inward "
          f"{row['ratios']['soft_inward_AP']:.4f}, hard inward "
          f"{row['ratios']['hard_inward_AP']:.4f}, work "
          f"{row['ratios']['work_AP']:.4f}")
    out["threadA"].append(row)

# ------------------------------------------------------- B(i): face shift
print("=" * 78)
print("B(i). FACE SENSITIVITY: primary, widths 70/80, faces -1/0/+1 cell")
for width in (70, 80):
    for edge in EDGES:
        strip = strip_for(edge, width)
        base_faces = strip_faces(edge)
        s = base_faces["s"]
        # forward pass is face-independent for the recording; the
        # incident flux is not needed here, only the replay matching.
        recs = {}
        for name, eps in maps_for((0, 0)):
            pre, rec, inc, _ = forward_pass5(eps, damp, (100, 100),
                                             STEPS, REV, BASE_PULSE,
                                             strip, base_faces)
            recs[name] = (eps, pre, rec)
        for label, doff in (("shallower", +1), ("standard", 0),
                            ("deeper", -1)):
            faces = dict(base_faces)
            faces["f_in"] = base_faces["f_in"] + doff * int(s)
            raws = {}
            for name, (eps, pre, rec) in recs.items():
                raws[name] = replay_pass5(eps, damp, (100, 100), mask_p,
                                          STEPS, strip, faces, rec)
            target = min(raws["aperiodic"]["inward"],
                         raws["periodic"]["inward"])
            entry = {"width": width, "edge": edge, "face": label,
                     "face_index": faces["f_in"], "maps": {}}
            sums = {}
            for name, (eps, pre, rec) in recs.items():
                res, scale = matched_replay(eps, damp, (100, 100),
                                            mask_p, STEPS, strip, faces,
                                            rec, raws[name]["inward"],
                                            target)
                m = res if res is not None else raws[name]
                dw = dwell(m["focal"], pre, STEPS, BASE_PULSE)
                sums[name] = dw["raw_focal_sum"]
                entry["maps"][name] = {
                    "inward_raw": raws[name]["inward"],
                    "matched_focal_sum": dw["raw_focal_sum"],
                    "matched_inward": m["inward"]}
            entry["ratio_AP"] = sums["aperiodic"] / sums["periodic"]
            out["threadB_face"].append(entry)
            print(f"  w={width} {edge:5s} face {label:9s} (idx "
                  f"{faces['f_in']}): matched A/P = "
                  f"{entry['ratio_AP']:.4f}  (A {sums['aperiodic']:.4f} "
                  f"/ P {sums['periodic']:.4f})")

# ------------------------------------------------------- B(ii): refinement
print("=" * 78)
print("B(ii). GRID REFINEMENT: primary, widths 70/80 at 300x300")
N3, STEPS3, BORDER3 = 300, 630, 27
PULSE3 = (90, 37.5, 12.0, 0.35 * 200.0 / 300.0)
REV3 = STEPS3 // 2
damp3 = make_damping(N3, BORDER3)
SRC3 = (150, 150)
mask3 = focal_mask(N3, SRC3)
for width in (70, 80):
    w3 = int(round(width * 1.5))
    for edge in EDGES:
        strip = strip_for(edge, w3, N=N3, border=BORDER3)
        faces = strip_faces(edge, N=N3, border=BORDER3)
        per = {}
        for name, eps in maps_for((0, 0), n=N3):
            pre, rec, inc, _ = forward_pass5(eps, damp3, SRC3, STEPS3,
                                             REV3, PULSE3, strip, faces)
            raw = replay_pass5(eps, damp3, SRC3, mask3, STEPS3, strip,
                               faces, rec)
            per[name] = (eps, pre, rec, raw)
        target = min(per["aperiodic"][3]["inward"],
                     per["periodic"][3]["inward"])
        entry = {"width": width, "width_cells_300": w3, "edge": edge,
                 "maps": {}}
        sums = {}
        for name, (eps, pre, rec, raw) in per.items():
            scale = float(np.sqrt(target / raw["inward"]))
            res = raw if abs(scale - 1.0) < 1e-12 else replay_pass5(
                eps, damp3, SRC3, mask3, STEPS3, strip, faces, rec,
                scale=scale)
            dw = dwell_win(res["focal"], pre, STEPS3, PULSE3[1], 60)
            sums[name] = dw["raw_focal_sum"]
            pk = int(np.argmax(res["focal"]))
            entry["maps"][name] = {
                "inward_raw": raw["inward"],
                "matched_focal_sum": dw["raw_focal_sum"],
                "focal_peak_step": pk,
                "window_start": dw["window_start"]}
        entry["ratio_AP"] = sums["aperiodic"] / sums["periodic"]
        out["threadB_refine"].append(entry)
        print(f"  w={width} ({w3} cells) {edge:5s}: matched A/P = "
              f"{entry['ratio_AP']:.4f}  (A {sums['aperiodic']:.4f} / "
              f"P {sums['periodic']:.4f}); peak steps A "
              f"{entry['maps']['aperiodic']['focal_peak_step']} / P "
              f"{entry['maps']['periodic']['focal_peak_step']}")

# ------------------------------------------------------- C: calibration
print("=" * 78)
print("C. LOSS CALIBRATION: empty grid, probe disk 81 cells from source")
eps_e = np.ones((N, N))
probe_mask = focal_mask(N, (181, 100))
CAL_STEPS = 210


def probe_integral(loss):
    """Time-integrated true energy in the probe disk (steps 50-200)
    for a pulse emitted at (100,100) in an empty grid with uniform
    loss `loss`. Same update loop as forward_pass5."""
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    dur, center, width, freq = BASE_PULSE
    keep = 1.0 - loss
    total = 0.0
    for t in range(CAL_STEPS):
        if t < dur:
            Ez[100, 100] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += CFL * curl_H
        if loss:
            Ez *= keep
        Ez *= damp; Hx *= damp; Hy *= damp
        if 50 <= t < 200:
            total += focal_energy(Ez, Hx, Hy, eps_e, probe_mask)
    return total


I0 = probe_integral(0.0)
print(f"  no-loss probe integral I0 = {I0:.4f}")
scan = {}
for g in (0.0005, 0.001, 0.0015, 0.002, 0.0025, 0.003):
    att = 1.0 - probe_integral(g) / I0
    scan[g] = att
    print(f"  g = {g:.4f}: attenuation {100 * att:.2f}%")


def calibrate(target_att):
    gs = sorted(scan)
    atts = [scan[g] for g in gs]
    for i in range(len(gs) - 1):
        if atts[i] <= target_att <= atts[i + 1]:
            frac = (target_att - atts[i]) / (atts[i + 1] - atts[i])
            return gs[i] + frac * (gs[i + 1] - gs[i])
    return gs[-1]


levels = [(0.0, 0.0)]
for tgt in (0.10, 0.30):
    g = calibrate(tgt)
    att = 1.0 - probe_integral(g) / I0
    # one correction iteration if off by more than 1.5 points
    if abs(att - tgt) > 0.015:
        g2 = g * (tgt / att) if att > 0 else g
        att2 = 1.0 - probe_integral(g2) / I0
        if abs(att2 - tgt) < abs(att - tgt):
            g, att = g2, att2
    levels.append((g, att))
    print(f"  target {100 * tgt:.0f}%: g = {g:.6f}, achieved "
          f"attenuation {100 * att:.2f}%")
out["calibration"] = {"I0": I0, "scan": {str(k): v for k, v in scan.items()},
                      "levels": [{"g": g, "attenuation": a}
                                 for g, a in levels]}

# ------------------------------------------------------- C: loss sweep
print("=" * 78)
print("C. LOSS SWEEP: primary widths 40/60/70/80 + flip width 60")
CASES_C = [("primary", (100, 100), (0, 0), [40, 60, 70, 80]),
           ("denominator-flip", (70, 130), (0, 0), [60])]
for li, (g, att) in enumerate(levels):
    for case_name, src, shift, widths in CASES_C:
        mask_c = focal_mask(N, src)
        for width in widths:
            for edge in EDGES:
                strip = strip_for(edge, width)
                faces = strip_faces(edge)
                per = {}
                for name, eps in maps_for(shift):
                    pre, rec, inc, _ = forward_pass5(
                        eps, damp, src, STEPS, REV, BASE_PULSE, strip,
                        faces, loss=g)
                    raw = replay_pass5(eps, damp, src, mask_c, STEPS,
                                       strip, faces, rec, loss=g)
                    per[name] = (eps, pre, rec, raw, inc)
                target = min(per["aperiodic"][3]["inward"],
                             per["periodic"][3]["inward"])
                for name, (eps, pre, rec, raw, inc) in per.items():
                    dw_raw = dwell(raw["focal"], pre, STEPS, BASE_PULSE)
                    out["threadC_raw"].append({
                        "level": li, "g": g, "attenuation": att,
                        "case": case_name, "edge": edge, "width": width,
                        "map": name, "incident_flux": inc,
                        "inward_raw": raw["inward"],
                        "work_raw": raw["work"],
                        "focal_sum_raw": dw_raw["raw_focal_sum"]})
                    res, scale = matched_replay(
                        eps, damp, src, mask_c, STEPS, strip, faces, rec,
                        raw["inward"], target, loss=g)
                    m = res if res is not None else raw
                    dw_m = dwell(m["focal"], pre, STEPS, BASE_PULSE)
                    out["threadC_matched"].append({
                        "level": li, "g": g, "attenuation": att,
                        "case": case_name, "edge": edge, "width": width,
                        "map": name, "target": target, "scale": scale,
                        "inward_matched": m["inward"],
                        "inward_err_pct": 100.0 * (m["inward"] - target)
                        / target,
                        "focal_sum_matched": dw_m["raw_focal_sum"],
                        "index_matched": dw_m["index_pre"]})
                a = [r for r in out["threadC_matched"]
                     if r["level"] == li and r["case"] == case_name
                     and r["edge"] == edge and r["width"] == width
                     and r["map"] == "aperiodic"][-1]
                p = [r for r in out["threadC_matched"]
                     if r["level"] == li and r["case"] == case_name
                     and r["edge"] == edge and r["width"] == width
                     and r["map"] == "periodic"][-1]
                print(f"  L{li} (g={g:.5f}) {case_name:16s} {edge:5s} "
                      f"w={width:3d}: matched A/P = "
                      f"{a['focal_sum_matched'] / p['focal_sum_matched']:.4f}")

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run5-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run5-numbers.json)")
