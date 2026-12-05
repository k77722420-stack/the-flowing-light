"""
AWR-PCO Run 4 - Linear's third test round: fix the replay-energy
measurement, then bracket the aperture-width crossover.

Numerics are IDENTICAL to awr_pco_run3.py (map, damping, focal-mask,
energy and update-loop code copied verbatim). A verification step first
replicates Run 3's width-80 primary aperture number (aperiodic, right
strip, raw replay): focal sum over the fixed window 48.8443, peak Ez^2
0.0457, recorded strip energy 1.7526.

What Run 4 changes (Linear's Run 4 spec):
  * MEASUREMENT FIX. Run 3's "inward replay energy" was a squared drive
    norm (sum of squared Ez increments), not energy. Run 4 measures
    physical, directional energy with the Poynting vector. In TMz,
    S = E x H gives S_x = -Ez*Hy, S_y = Ez*Hx. For each strip, a
    measurement face one cell inside the strip column (the Hy face
    between the strip column and its interior neighbour) is integrated
    over the strip rows and all steps, with dt = CFL (dx = 1, c = 1:
    grid-normalized units):
      - FORWARD pass: flux directed from the domain interior toward
        the strip = INCIDENT FLUX ENERGY at the strip.
      - REPLAY pass: flux directed from the strip into the domain =
        INWARD REPLAY ENERGY; flux directed from the strip toward the
        outer border = OUTWARD FLUX (logged separately).
    Flux is sampled each step after the Ez update, before the sponge
    damping is applied (the measurement faces sit in undamped columns,
    so this choice does not move the numbers).
  * SOURCE WORK cross-check: sum over steps and strip cells of
    (injected Ez increment) * (Ez at that cell after the increment).
  * MATCHED-ENERGY comparison: raw replay first; then the drive is
    rescaled by sqrt(target / measured inward energy), target = the
    smaller of the two maps' inward energies, and the replay is rerun.
    In a linear solver one rescale is exact; the rerun's measured
    inward energy is checked against the target and the check reported.
  * WIDTH BRACKET: widths 40, 50, 60, 70, 80 (40 and 80 anchor to
    Run 3), both edges, both maps, for the primary case; the same set
    for the shifted-loss and denominator-flip cases (transfer test).
  * STRIP-POSITION SHIFT: primary case, width 60, strip centered vs
    shifted 20 cells toward either end of the edge, both edges/maps.
  * FOCAL TRACE: full focal-disk energy series saved for the primary
    case, right edge, widths 40/60/80, both maps (plotted separately).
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
# (copied verbatim from awr_pco_run3.py / awr_pco_run2.py)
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
    """Strip of `width` rows on one edge's first undamped column, its
    center shifted by `offset` rows along the edge. Right: column
    N-1-border (181). Left: column border (18)."""
    col = (N - 1 - border) if edge == "right" else border
    c = N // 2 + offset
    return (col, c - width // 2, c - width // 2 + width)


def strip_faces(edge, N=BASE_N, border=BASE_BORDER):
    """Poynting measurement faces for a strip. Hy[f, j] sits between
    Ez[f, j] and Ez[f+1, j]. f_in is the face one cell inside the strip
    column on the domain side; f_out is the face on the border side.
    s = +1 (right) / -1 (left) converts S_x into the toward-strip
    direction: incident = s*Sx(f_in); replay inward = -s*Sx(f_in);
    replay outward = s*Sx(f_out)."""
    if edge == "right":
        col = N - 1 - border
        return {"col": col, "f_in": col - 1, "f_out": col, "s": 1.0}
    col = border
    return {"col": col, "f_in": col, "f_out": col - 1, "s": -1.0}


def flux_x(Ez, Hy, face, r0, r1):
    """S_x = -Ez*Hy summed over the strip rows at one Hy face, with Ez
    averaged across the face. This is a power (energy per step / DT);
    callers multiply by DT."""
    ezf = 0.5 * (Ez[face, r0:r1] + Ez[face + 1, r0:r1])
    return float(np.sum(-ezf * Hy[face, r0:r1]))


# ---------------------------------------------------------------- core
def forward_pass4(eps, damping, source, steps, rev_step, pulse, strip,
                  faces):
    """Run 3's forward pass (records strip Ez after damping, exactly as
    Run 3) plus the incident Poynting flux at the strip, sampled after
    each Ez update, before damping. Returns (pre_true, rec,
    incident_flux, recorded_e2) where recorded_e2 is Run 3's recorded
    strip signal energy (kept only for the verification check)."""
    N = eps.shape[0]
    dur, center, width, freq = pulse
    col, r0, r1 = strip
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, r1 - r0))
    pre_true = None
    incident = 0.0
    for t in range(steps):
        if t < dur:
            Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        incident += faces["s"] * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        if t == rev_step - 1:
            pre_true = true_energy(Ez, Hx, Hy, eps)
        Ez *= damping; Hx *= damping; Hy *= damping
        rec[t] = Ez[col, r0:r1]
    recorded_e2 = float(np.sum(rec ** 2))
    return pre_true, rec, incident, recorded_e2


def replay_pass4(eps, damping, source, mask, steps, strip, faces, rec,
                 scale=1.0):
    """Run 3's replay pass (soft-source injection of the time-reversed
    recording, focal series sampled after damping, exactly as Run 3)
    plus physical energy bookkeeping: inward / outward Poynting flux
    at the strip faces and the discrete source work. Returns (focal,
    peak_ez2, inward, outward, work)."""
    N = eps.shape[0]
    col, r0, r1 = strip
    s = faces["s"]
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.zeros(steps)
    peak_ez2 = 0.0
    inward = 0.0
    outward = 0.0
    work = 0.0
    for t in range(steps):
        inj = scale * rec[steps - 1 - t]
        Ez[col, r0:r1] += inj
        work += float(np.sum(inj * Ez[col, r0:r1]))
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        inward += -s * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        outward += s * flux_x(Ez, Hy, faces["f_out"], r0, r1) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
        if t >= steps // 2:
            e = Ez[source] ** 2
            if e > peak_ez2:
                peak_ez2 = e
    return focal, peak_ez2, inward, outward, work


def dwell(focal, pre_true, steps, pulse):
    """Run 3's fixed full 40-step window (expected arrival
    (steps-1) - pulse_center = step 394; window steps 374-413)."""
    center = int(pulse[1])
    expected = (steps - 1) - center
    w0 = expected - WINDOW // 2
    seg = focal[w0:w0 + WINDOW]
    assert len(seg) == WINDOW, f"window clipped: {len(seg)} samples"
    raw_sum = float(np.sum(seg))
    return {"expected_step": expected, "window_start": w0,
            "raw_focal_sum": raw_sum, "index_pre": (raw_sum / WINDOW) / pre_true}


# ---------------------------------------------------------------- setup
t_start = time.time()
N, STEPS, BORDER = BASE_N, BASE_STEPS, BASE_BORDER
REV = STEPS // 2
damp = make_damping(N, BORDER)

PRIMARY = ("primary", (100, 100), (0, 0))
SHIFTED = ("shifted-loss", (140, 80), (17, 11))
FLIP = ("denominator-flip", (70, 130), (0, 0))
EDGES = ["right", "left"]
WIDTHS = [40, 50, 60, 70, 80]

_maps_cache = {}


def maps_for(shift):
    if shift not in _maps_cache:
        ea, ep, _, _, _ = make_maps(N, shift)
        _maps_cache[shift] = (("aperiodic", ea), ("periodic", ep))
    return _maps_cache[shift]


def run_config(section, case_name, src, shift, edge, width, offset=0,
               keep_trace=False):
    """Forward + raw replay + matched-energy replay for both maps.
    Returns (rows, traces) where traces maps map-name -> focal series
    (raw replay) when keep_trace is set."""
    mask = focal_mask(N, src)
    strip = strip_for(edge, width, offset)
    faces = strip_faces(edge)
    per_map = {}
    for name, eps in maps_for(shift):
        pre, rec, inc_flux, rec_e2 = forward_pass4(
            eps, damp, src, STEPS, REV, BASE_PULSE, strip, faces)
        focal, peak, inw, outw, work = replay_pass4(
            eps, damp, src, mask, STEPS, strip, faces, rec, scale=1.0)
        per_map[name] = {"eps": eps, "pre": pre, "rec": rec,
                         "incident_flux": inc_flux, "recorded_e2": rec_e2,
                         "focal": focal, "peak_ez2": peak, "inward": inw,
                         "outward": outw, "work": work}
    inw_a = per_map["aperiodic"]["inward"]
    inw_p = per_map["periodic"]["inward"]
    target = min(inw_a, inw_p)
    rows = []
    traces = {}
    for name, _eps in maps_for(shift):
        d = per_map[name]
        raw_dw = dwell(d["focal"], d["pre"], STEPS, BASE_PULSE)
        row = {"section": section, "case": case_name, "source": src,
               "shift": shift, "edge": edge, "width": width,
               "offset": offset, "map": name, "pre_true": d["pre"],
               "incident_flux": d["incident_flux"],
               "recorded_e2": d["recorded_e2"],
               "raw": {"inward": d["inward"], "outward": d["outward"],
                       "work": d["work"], "peak_ez2": d["peak_ez2"],
                       "focal_sum": raw_dw["raw_focal_sum"],
                       "index_pre": raw_dw["index_pre"]}}
        if target > 0 and d["inward"] > 0:
            scale = float(np.sqrt(target / d["inward"]))
            if abs(scale - 1.0) < 1e-12:
                m_focal, m_inw, m_work = d["focal"], d["inward"], d["work"]
            else:
                m_focal, _pk, m_inw, _ow, m_work = replay_pass4(
                    d["eps"], damp, src, mask, STEPS, strip, faces,
                    d["rec"], scale=scale)
            m_dw = dwell(m_focal, d["pre"], STEPS, BASE_PULSE)
            row["matched"] = {
                "target": target, "scale": scale, "inward": m_inw,
                "inward_err_pct": 100.0 * (m_inw - target) / target,
                "work": m_work, "focal_sum": m_dw["raw_focal_sum"],
                "index_pre": m_dw["index_pre"]}
        else:
            row["matched"] = None
        rows.append(row)
        if keep_trace:
            traces[name] = d["focal"]
        print(f"  [{section}] {case_name:16s} {edge:5s} w={width:3d} "
              f"off={offset:+3d} {name:9s} incFlux={d['incident_flux']:9.4f} "
              f"inw={d['inward']:9.4f} out={d['outward']:9.4f} "
              f"work={d['work']:9.4f} sum={raw_dw['raw_focal_sum']:9.4f} "
              f"idxPre={raw_dw['index_pre']:.4f}"
              + (f" | matched: inw={row['matched']['inward']:.4f} "
                 f"(err {row['matched']['inward_err_pct']:+.3f}%) "
                 f"sum={row['matched']['focal_sum']:9.4f}"
                 if row["matched"] else " | matched: n/a"))
    return rows, traces


out = {"verification": None, "bracket": [], "transfer": [], "shift": [],
       "traces": {}}

# ------------------------------------------------------- verification
print("=" * 78)
print("VERIFICATION: replicate Run 3 width-80 primary, aperiodic, right "
      "strip, raw replay")
ea, ep, _, fa, fp = make_maps(N, (0, 0))
mask = focal_mask(N, (100, 100))
strip = strip_for("right", 80)
faces = strip_faces("right")
pre, rec, inc_flux, rec_e2 = forward_pass4(ea, damp, (100, 100), STEPS,
                                           REV, BASE_PULSE, strip, faces)
focal, peak_ez2, inw, outw, work = replay_pass4(ea, damp, (100, 100), mask,
                                                STEPS, strip, faces, rec,
                                                scale=1.0)
dw = dwell(focal, pre, STEPS, BASE_PULSE)
print(f"  recorded strip energy = {rec_e2:.4f}   (Run 3: 1.7526)")
print(f"  focal sum (fixed win) = {dw['raw_focal_sum']:.4f}   "
      f"(Run 3: 48.8443)")
print(f"  peak Ez^2 at source   = {peak_ez2:.4f}   (Run 3: 0.0457)")
print(f"  [new] incident flux   = {inc_flux:.4f}; inward replay energy "
      f"= {inw:.4f}; outward flux = {outw:.4f}; source work = {work:.4f}")
assert abs(rec_e2 - 1.7526) < 0.001, "recorded energy mismatch"
assert abs(dw["raw_focal_sum"] - 48.8443) < 0.01, "focal sum mismatch"
assert abs(peak_ez2 - 0.0457) < 0.001, "peak mismatch"
out["verification"] = {"recorded_e2": rec_e2, "focal_sum": dw["raw_focal_sum"],
                       "peak_ez2": peak_ez2, "incident_flux": inc_flux,
                       "inward": inw, "outward": outw, "work": work}
print("  -> Run 4 numerics replicate Run 3 exactly.")

# ------------------------------------------------------- B: width bracket
print("=" * 78)
print("B. WIDTH BRACKET: primary case, widths 40-80, both edges")
for width in WIDTHS:
    for edge in EDGES:
        rows, traces = run_config(
            "bracket", *PRIMARY, edge, width,
            keep_trace=(edge == "right" and width in (40, 60, 80)))
        out["bracket"].extend(rows)
        for name, series in traces.items():
            key = f"w{width}_{name}"
            out["traces"][key] = series.tolist()
            second = series[STEPS // 2:]
            pk = int(np.argmax(second)) + STEPS // 2
            print(f"    trace {key}: peak focal energy {second.max():.4f} "
                  f"at step {pk} (window 374-413)")

# ------------------------------------------------------- C: transfer test
print("=" * 78)
print("C. TRANSFER TEST: shifted-loss and denominator-flip cases")
for case in (SHIFTED, FLIP):
    for width in WIDTHS:
        for edge in EDGES:
            rows, _ = run_config("transfer", *case, edge, width)
            out["transfer"].extend(rows)

# ------------------------------------------------------- D: strip shift
print("=" * 78)
print("D. STRIP-POSITION SHIFT: primary case, width 60, offsets -20/0/+20")
for offset in (-20, 0, 20):
    for edge in EDGES:
        rows, _ = run_config("shift", *PRIMARY, edge, 60, offset=offset)
        out["shift"].extend(rows)

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run4-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
np.savez("/tmp/run4-traces.npz",
         **{k: np.array(v) for k, v in out["traces"].items()})
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run4-numbers.json)")
