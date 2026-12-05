"""
AWR-PCO Run 7 - Linear's sixth test round: converge the CHANGE
(paired differences), and converge the narrow-width MARGIN.

Numerics are copied from awr_pco_run6.py (identical solver, maps,
damping, focal mask, flux and dwell code; the loss multiplier can
act on the high-eps inclusion cells or on all cells, and is
exactly 1.0 at g = 0). A verification step first replicates
Run 4's width-80 primary matched-energy numbers at zero loss on
the 200 grid.

Grid protocol (Runs 5-6 refinement convention): the physical
domain is [-4pi, 4pi]^2 at every N; steps, pulse duration /
center / width, strip widths in cells and the dwell window scale
with N/200; the pulse frequency scales with 200/N; the time step
scales at fixed CFL = 0.5; measurement faces are tracked at the
same PHYSICAL positions (the face whose physical x is closest to
the 200-grid face's x, plus the faces one coarse cell shallower
and deeper).

Threads (Linear's Run 6 review):
  A. PAIRED-CHANGE CONVERGENCE. Grids 200 and 300. Configs:
     primary widths 40 and 80, flip width 60, both edges. At
     each grid BOTH loss types are calibrated to the same
     physical targets with the same pulse: inclusion loss in the
     homogeneous high-eps sample at that resolution, uniform loss
     in the empty grid at that resolution, each to ~10% and ~30%
     energy attenuation over the same physical reference distance
     (81 base cells). MATCHING RULE: loss strength is matched by
     equal percent energy attenuation over the same physical
     distance with the same pulse, measured with the same probe
     protocol at the same resolution. For every config x grid x
     face: zero-loss baseline, inclusion L1/L2, uniform L1/L2;
     PAIRED CHANGES (loss minus own zero-loss baseline, same grid
     and face) of the delivery ratio and of the matched-energy
     focal ratio. Matched focal ratios at the standard face come
     from actual rescaled re-runs (Runs 4-6 practice); at the
     neighbour faces they are computed from the raw multi-face
     replay - exact under the solver's linearity in drive
     amplitude - and the standard-face re-runs double as the
     check of that identity.
  B. NARROW-WIDTH MARGIN CONVERGENCE. THREE grids 200/300/400,
     same physical maps and domain; physical source, pulse,
     drive-matching rule and measurement interval held fixed.
     Primary case, widths 40 and 50, both edges, both maps: raw
     delivery at the physical face, matched focal sums (actual
     re-runs), the periodic lead as ratio and absolute margin,
     matched ratios at the neighbour faces (analytic, as in A),
     and each map's fill fraction per grid (interface check).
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
# (copied verbatim from awr_pco_run6.py)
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


def dwell(focal, pre_true, steps, pulse):
    """Run 4's fixed full 40-step window."""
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


# ---------------------------------------------------------------- passes
# Copied from awr_pco_run6.py (forward6 / replay6): the loss
# multiplier acts on the boolean mask `incl` (inclusion cells, or
# all cells for uniform loss); g = 0 reproduces Runs 4-6 exactly.
def forward7(eps, damping, source, steps, rev_step, pulse, strip,
             faces, incl=None, g=0.0):
    N = eps.shape[0]
    dur, center, width, freq = pulse
    col, r0, r1 = strip
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, r1 - r0))
    pre_true = None
    incident = 0.0
    diss = 0.0
    keep = 1.0 - g
    lossfac = 1.0 - keep ** 2
    for t in range(steps):
        if t < dur:
            Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        if g and incl is not None:
            diss += lossfac * float(np.sum(eps[incl] * Ez[incl] ** 2))
            Ez[incl] *= keep
        incident += faces["s"] * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        if t == rev_step - 1:
            pre_true = true_energy(Ez, Hx, Hy, eps)
        Ez *= damping; Hx *= damping; Hy *= damping
        rec[t] = Ez[col, r0:r1]
    recorded_e2 = float(np.sum(rec ** 2))
    return pre_true, rec, incident, recorded_e2, diss


def replay7(eps, damping, source, mask, steps, strip, faces, rec,
            scale=1.0, incl=None, g=0.0):
    N = eps.shape[0]
    col, r0, r1 = strip
    s = faces["s"]
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.zeros(steps)
    peak_ez2 = 0.0
    inward = 0.0
    outward = 0.0
    work = 0.0
    diss = 0.0
    keep = 1.0 - g
    lossfac = 1.0 - keep ** 2
    for t in range(steps):
        inj = scale * rec[steps - 1 - t]
        Ez[col, r0:r1] += inj
        work += float(np.sum(inj * Ez[col, r0:r1]))
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        if g and incl is not None:
            diss += lossfac * float(np.sum(eps[incl] * Ez[incl] ** 2))
            Ez[incl] *= keep
        inward += -s * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        outward += s * flux_x(Ez, Hy, faces["f_out"], r0, r1) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
        if t >= steps // 2:
            e = Ez[source] ** 2
            if e > peak_ez2:
                peak_ez2 = e
    return {"focal": focal, "peak_ez2": peak_ez2, "inward": inward,
            "outward": outward, "work": work, "diss": diss}


def replay7_faces(eps, damping, source, mask, steps, strip, sgn,
                  face_list, rec, incl=None, g=0.0):
    """Raw replay measuring inward flux at several faces at once
    (after Run 6's replay_multiface, with the edge sign passed in).
    Returns the focal series and the inward flux per face."""
    Nloc = eps.shape[0]
    col, r0, r1 = strip
    Ez = np.zeros((Nloc, Nloc)); Hx = np.zeros((Nloc, Nloc))
    Hy = np.zeros((Nloc, Nloc))
    focal = np.zeros(steps)
    inward = {f: 0.0 for f in face_list}
    keep = 1.0 - g
    for t in range(steps):
        inj = rec[steps - 1 - t]
        Ez[col, r0:r1] += inj
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        if g and incl is not None:
            Ez[incl] *= keep
        for f in face_list:
            inward[f] += -sgn * flux_x(Ez, Hy, f, r0, r1) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
    return {"focal": focal, "inward": inward}


# ---------------------------------------------------------------- grids
def grid_proto(N):
    """Physical protocol at grid N (Runs 5-6 refinement convention)."""
    s = N / 200.0
    return {"N": N, "s": s, "steps": int(round(BASE_STEPS * s)),
            "border": int(round(BASE_BORDER * s)),
            "pulse": (60.0 * s, 25.0 * s, 8.0 * s, 0.35 / s),
            "window": int(round(WINDOW * s)),
            "src_primary": (int(round(100 * s)), int(round(100 * s))),
            "src_flip": (int(round(70 * s)), int(round(130 * s)))}


def face_x(face, n):
    """Physical x of Hy face `face` on an n-grid."""
    dx = 8 * np.pi / (n - 1)
    return -4 * np.pi + (face + 0.5) * dx


def faces_for(edge, N, border):
    """(deeper, standard, shallower) faces at grid N whose physical
    x is closest to the 200-grid faces of the same names."""
    f200 = strip_faces(edge, BASE_N, BASE_BORDER)
    s = f200["s"]
    named200 = {"deeper": f200["f_in"] - int(s), "std": f200["f_in"],
                "shallower": f200["f_in"] + int(s)}
    fstd_N = strip_faces(edge, N, border)["f_in"]
    out = {}
    for name, f2 in named200.items():
        xt = face_x(f2, BASE_N)
        cand = range(fstd_N - 3, fstd_N + 4)
        out[name] = min(cand, key=lambda f: abs(face_x(f, N) - xt))
    return out, {k: face_x(v, N) for k, v in out.items()}, \
        {k: face_x(v, BASE_N) for k, v in named200.items()}


_maps_cache = {}


def maps_for(shift, n):
    key = (shift, n)
    if key not in _maps_cache:
        ea, ep, _, fa, fp_ = make_maps(n, shift)
        _maps_cache[key] = (("aperiodic", ea), ("periodic", ep))
        _maps_cache[key + ("fills",)] = (fa, fp_)
    return _maps_cache[key]


def matched_ratio_analytic(focalA, inwardA, focalP, inwardP):
    """Matched-energy focal ratio at one face from raw runs: the
    replay is linear in drive amplitude, so rescaling map m to a
    common inward target T multiplies its focal sum by T/inward_m;
    T cancels in the ratio."""
    return (focalA / inwardA) / (focalP / inwardP)


# ---------------------------------------------------------------- setup
t_start = time.time()
EDGES = ["right", "left"]
out = {"verification": None, "calibrations": {}, "threadA": [],
       "threadB": []}

# ------------------------------------------------------- verification
print("=" * 78)
print("VERIFICATION: replicate Run 4 width-80 primary matched-energy "
      "numbers (200 grid, loss = 0)")
N, STEPS, BORDER = BASE_N, BASE_STEPS, BASE_BORDER
REV = STEPS // 2
damp = make_damping(N, BORDER)
ea, ep, _, fa, fp_ = make_maps(N, (0, 0))
mask_p = focal_mask(N, (100, 100))
ver = {}
for edge in EDGES:
    strip = strip_for(edge, 80)
    faces = strip_faces(edge)
    per = {}
    for name, eps in (("aperiodic", ea), ("periodic", ep)):
        pre, rec, inc, _, _ = forward7(eps, damp, (100, 100), STEPS,
                                       REV, BASE_PULSE, strip, faces)
        raw = replay7(eps, damp, (100, 100), mask_p, STEPS, strip,
                      faces, rec)
        per[name] = (eps, pre, rec, raw)
    target = min(per["aperiodic"][3]["inward"], per["periodic"][3]["inward"])
    for name, (eps, pre, rec, raw) in per.items():
        scale = float(np.sqrt(target / raw["inward"]))
        m = raw if abs(scale - 1.0) < 1e-12 else replay7(
            eps, damp, (100, 100), mask_p, STEPS, strip, faces, rec,
            scale=scale)
        dw = dwell(m["focal"], pre, STEPS, BASE_PULSE)
        ver[f"{edge}_{name}"] = {"inward_raw": raw["inward"],
                                 "matched_focal_sum": dw["raw_focal_sum"]}
        print(f"  {edge:5s} {name:9s} inward(raw)={raw['inward']:.4f}  "
              f"matched focal sum={dw['raw_focal_sum']:.4f}")
assert abs(ver["right_aperiodic"]["inward_raw"] - 0.7565) < 0.001
assert abs(ver["right_periodic"]["inward_raw"] - 0.5116) < 0.001
assert abs(ver["right_aperiodic"]["matched_focal_sum"] - 33.0352) < 0.01
assert abs(ver["right_periodic"]["matched_focal_sum"] - 32.3705) < 0.01
assert abs(ver["left_aperiodic"]["matched_focal_sum"] - 31.9588) < 0.01
assert abs(ver["left_periodic"]["matched_focal_sum"] - 31.2148) < 0.01
out["verification"] = ver
print("  -> Run 7 numerics replicate Run 4 exactly (loss = 0).")


# ------------------------------------------------------- calibrations
# One probe protocol for BOTH loss types at each grid (the Run 6
# homogeneous-sample protocol): same pulse (scaled), same physical
# reference distance (81 base cells), same probe window; the probe
# integral is the time-integrated true energy in a physical
# radius-5 disk. Inclusion loss: sample filled with eps_r = 1.35,
# loss in every cell of the sample. Uniform loss: empty grid
# (eps = 1), loss in every cell. MATCHING RULE: a level's g for
# each loss type is chosen so both give the same percent energy
# attenuation (10% / 30%) over the same physical distance with the
# same pulse, measured by this protocol at this resolution.
def probe_integral(eps_const, g, N):
    gp = grid_proto(N)
    s = gp["s"]
    steps = int(round(280 * s))
    w0, w1 = int(round(40 * s)), int(round(260 * s))
    src = (int(round(100 * s)), int(round(100 * s)))
    probe = (int(round(100 * s)) + int(round(81 * s)), int(round(100 * s)))
    eps = np.full((N, N), eps_const)
    pmask = focal_mask(N, probe)
    dmp = make_damping(N, gp["border"])
    dur, center, width, freq = gp["pulse"]
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    keep = 1.0 - g
    total = 0.0
    for t in range(steps):
        if t < dur:
            Ez[src] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps_const) * curl_H
        if g:
            Ez *= keep
        Ez *= dmp; Hx *= dmp; Hy *= dmp
        if w0 <= t < w1:
            total += focal_energy(Ez, Hx, Hy, eps, pmask)
    return total


def calibrate(eps_const, N, targets=(0.10, 0.30)):
    I0 = probe_integral(eps_const, 0.0, N)
    scan = {}
    for g in (0.0002, 0.00025, 0.0005, 0.00075, 0.001, 0.00125,
              0.0015, 0.002, 0.0025, 0.003):
        scan[g] = 1.0 - probe_integral(eps_const, g, N) / I0
    levels = [(0.0, 0.0)]
    for tgt in targets:
        gs = sorted(scan)
        atts = [scan[g] for g in gs]
        g = gs[-1]
        for i in range(len(gs) - 1):
            if atts[i] <= tgt <= atts[i + 1]:
                frac = (tgt - atts[i]) / (atts[i + 1] - atts[i])
                g = gs[i] + frac * (gs[i + 1] - gs[i])
                break
        att = 1.0 - probe_integral(eps_const, g, N) / I0
        if abs(att - tgt) > 0.015:
            g2 = g * (tgt / att) if att > 0 else g
            att2 = 1.0 - probe_integral(eps_const, g2, N) / I0
            if abs(att2 - tgt) < abs(att - tgt):
                g, att = g2, att2
        levels.append((g, att))
    return {"I0": I0, "scan": {str(k): v for k, v in scan.items()},
            "levels": [{"g": g, "attenuation": a} for g, a in levels]}


print("=" * 78)
print("CALIBRATIONS (per grid, per loss type; matching rule in the "
      "docstring)")
for N in (200, 300):
    cal_inc = calibrate(1.35, N)
    cal_uni = calibrate(1.0, N)
    out["calibrations"][str(N)] = {"inclusion_hom": cal_inc,
                                   "uniform_empty": cal_uni}
    for nm, cal in (("inclusion (hom eps=1.35)", cal_inc),
                    ("uniform   (empty eps=1) ", cal_uni)):
        lv = cal["levels"]
        print(f"  N={N} {nm}: I0={cal['I0']:.4f}  L1 g={lv[1]['g']:.6f} "
              f"att={100 * lv[1]['attenuation']:.2f}%  L2 "
              f"g={lv[2]['g']:.6f} att={100 * lv[2]['attenuation']:.2f}%")

# ------------------------------------------------------- Thread A
print("=" * 78)
print("THREAD A: paired-change convergence (inclusion vs uniform)")
CASES_A = [("primary", "src_primary", (0, 0), [40, 80]),
           ("denominator-flip", "src_flip", (0, 0), [60])]
for N in (200, 300):
    gp = grid_proto(N)
    steps, border, pulse, win = gp["steps"], gp["border"], gp["pulse"], \
        gp["window"]
    rev = steps // 2
    dmp = make_damping(N, border)
    cal = out["calibrations"][str(N)]
    g_inc = [lv["g"] for lv in cal["inclusion_hom"]["levels"]]
    g_uni = [lv["g"] for lv in cal["uniform_empty"]["levels"]]
    conds = [("zero", None, 0.0),
             ("incl_L1", "incl", g_inc[1]), ("incl_L2", "incl", g_inc[2]),
             ("uni_L1", "uni", g_uni[1]), ("uni_L2", "uni", g_uni[2])]
    for case_name, src_key, shift, widths in CASES_A:
        src = gp[src_key]
        mask_c = focal_mask(N, src)
        for width_base in widths:
            width = int(round(width_base * gp["s"]))
            for edge in EDGES:
                strip = strip_for(edge, width, N=N, border=border)
                faces_std = strip_faces(edge, N=N, border=border)
                fnames, fx, fx200 = faces_for(edge, N, border)
                flist = [fnames["deeper"], fnames["std"],
                         fnames["shallower"]]
                entry = {"grid": N, "case": case_name, "edge": edge,
                         "width_base": width_base, "width_cells": width,
                         "faces": {k: {"idx": fnames[k], "x": fx[k],
                                       "x200_target": fx200[k]}
                                   for k in fnames},
                         "conds": {}}
                for cname, kind, g in conds:
                    per = {}
                    for name, eps in maps_for(shift, N):
                        if kind == "incl":
                            incl = eps > 1.0
                        elif kind == "uni":
                            incl = np.ones_like(eps, dtype=bool)
                        else:
                            incl = None
                        pre, rec, inc, _, _ = forward7(
                            eps, dmp, src, steps, rev, pulse, strip,
                            faces_std, incl=incl, g=g)
                        raw = replay7_faces(eps, dmp, src, mask_c, steps,
                                            strip, faces_std["s"], flist,
                                            rec, incl=incl, g=g)
                        dw_raw = dwell_win(raw["focal"], pre, steps,
                                           pulse[1], win)
                        # matched re-run at the standard face
                        per[name] = {"eps": eps, "pre": pre, "rec": rec,
                                     "incl": incl, "raw": raw,
                                     "focal_raw_sum": dw_raw["raw_focal_sum"]}
                    tgt_std = min(per["aperiodic"]["raw"]["inward"]
                                  [fnames["std"]],
                                  per["periodic"]["raw"]["inward"]
                                  [fnames["std"]])
                    matched_std = {}
                    for name, d in per.items():
                        iw = d["raw"]["inward"][fnames["std"]]
                        scale = float(np.sqrt(tgt_std / iw))
                        if abs(scale - 1.0) < 1e-12:
                            msum = d["focal_raw_sum"]
                            minw = iw
                        else:
                            m = replay7(d["eps"], dmp, src, mask_c, steps,
                                        strip, faces_std, d["rec"],
                                        scale=scale, incl=d["incl"], g=g)
                            dwm = dwell_win(m["focal"], d["pre"], steps,
                                            pulse[1], win)
                            msum = dwm["raw_focal_sum"]
                            minw = m["inward"]
                        matched_std[name] = {"focal_sum": msum,
                                             "inward": minw,
                                             "scale": scale}
                    cdat = {"kind": kind, "g": g, "maps": {},
                            "matched_std_rerun": matched_std}
                    for name, d in per.items():
                        cdat["maps"][name] = {
                            "inward": {str(f): d["raw"]["inward"][f]
                                       for f in flist},
                            "focal_raw_sum": d["focal_raw_sum"]}
                    # ratios per face: delivery (raw) + matched focal
                    ratios = {}
                    for f in flist:
                        ia = per["aperiodic"]["raw"]["inward"][f]
                        ip = per["periodic"]["raw"]["inward"][f]
                        fa_ = per["aperiodic"]["focal_raw_sum"]
                        fp2 = per["periodic"]["focal_raw_sum"]
                        ratios[str(f)] = {
                            "delivery_ratio": ia / ip,
                            "matched_focal_ratio_analytic":
                                matched_ratio_analytic(fa_, ia, fp2, ip)}
                    ratios[str(fnames["std"])]["matched_focal_ratio_rerun"] = \
                        matched_std["aperiodic"]["focal_sum"] / \
                        matched_std["periodic"]["focal_sum"]
                    cdat["ratios"] = ratios
                    entry["conds"][cname] = cdat
                # paired changes vs the zero-loss baseline, same face
                base = entry["conds"]["zero"]["ratios"]
                for cname, _, _ in conds[1:]:
                    ch = {}
                    for f in flist:
                        r = entry["conds"][cname]["ratios"][str(f)]
                        b = base[str(f)]
                        ch[str(f)] = {
                            "d_delivery": r["delivery_ratio"]
                            - b["delivery_ratio"],
                            "d_focal": r["matched_focal_ratio_analytic"]
                            - b["matched_focal_ratio_analytic"]}
                    entry["conds"][cname]["paired_change"] = ch
                out["threadA"].append(entry)
                z = entry["conds"]["zero"]["ratios"][str(fnames["std"])]
                print(f"  A N={N} {case_name:16s} {edge:5s} w={width_base}: "
                      f"zero-loss std-face delivery "
                      f"{z['delivery_ratio']:.4f}, matched focal "
                      f"{z['matched_focal_ratio_analytic']:.4f} "
                      f"(re-run {z['matched_focal_ratio_rerun']:.4f})")


# ------------------------------------------------------- Thread B
print("=" * 78)
print("THREAD B: narrow-width margin convergence (grids 200/300/400)")
for N in (200, 300, 400):
    gp = grid_proto(N)
    steps, border, pulse, win = gp["steps"], gp["border"], gp["pulse"], \
        gp["window"]
    rev = steps // 2
    dmp = make_damping(N, border)
    src = gp["src_primary"]
    mask_c = focal_mask(N, src)
    fills = _maps_cache[((0, 0), N, "fills")] if ((0, 0), N, "fills") \
        in _maps_cache else None
    for width_base in (40, 50):
        width = int(round(width_base * gp["s"]))
        for edge in EDGES:
            strip = strip_for(edge, width, N=N, border=border)
            faces_std = strip_faces(edge, N=N, border=border)
            fnames, fx, fx200 = faces_for(edge, N, border)
            flist = [fnames["deeper"], fnames["std"], fnames["shallower"]]
            f_phys = fnames["std"]
            per = {}
            for name, eps in maps_for((0, 0), N):
                pre, rec, inc, _, _ = forward7(eps, dmp, src, steps, rev,
                                               pulse, strip, faces_std)
                raw = replay7_faces(eps, dmp, src, mask_c, steps, strip,
                                    faces_std["s"], flist, rec)
                dw_raw = dwell_win(raw["focal"], pre, steps, pulse[1], win)
                per[name] = {"eps": eps, "pre": pre, "rec": rec,
                             "raw": raw, "focal_raw_sum": dw_raw["raw_focal_sum"],
                             "index_pre": dw_raw["index_pre"]}
            tgt = min(per["aperiodic"]["raw"]["inward"][f_phys],
                      per["periodic"]["raw"]["inward"][f_phys])
            matched = {}
            for name, d in per.items():
                iw = d["raw"]["inward"][f_phys]
                scale = float(np.sqrt(tgt / iw))
                if abs(scale - 1.0) < 1e-12:
                    msum, minw = d["focal_raw_sum"], iw
                else:
                    m = replay7(d["eps"], dmp, src, mask_c, steps, strip,
                                faces_std, d["rec"], scale=scale)
                    dwm = dwell_win(m["focal"], d["pre"], steps, pulse[1],
                                    win)
                    msum, minw = dwm["raw_focal_sum"], m["inward"]
                matched[name] = {"focal_sum": msum, "inward": minw,
                                 "scale": scale}
            fa_, fp2 = _maps_cache[((0, 0), N, "fills")]
            entry = {"grid": N, "width_base": width_base,
                     "width_cells": width, "edge": edge,
                     "fill_aperiodic": fa_, "fill_periodic": fp2,
                     "faces": {k: {"idx": fnames[k], "x": fx[k],
                                   "x200_target": fx200[k]}
                               for k in fnames},
                     "maps": {}, "matched": matched}
            for name, d in per.items():
                entry["maps"][name] = {
                    "inward": {str(f): d["raw"]["inward"][f]
                               for f in flist},
                    "focal_raw_sum": d["focal_raw_sum"],
                    "index_pre": d["index_pre"]}
            ratios_faces = {}
            for f in flist:
                ratios_faces[str(f)] = matched_ratio_analytic(
                    per["aperiodic"]["focal_raw_sum"],
                    per["aperiodic"]["raw"]["inward"][f],
                    per["periodic"]["focal_raw_sum"],
                    per["periodic"]["raw"]["inward"][f])
            entry["matched_ratio_faces_analytic"] = ratios_faces
            entry["matched_ratio_rerun_std"] = \
                matched["aperiodic"]["focal_sum"] / \
                matched["periodic"]["focal_sum"]
            out["threadB"].append(entry)
            print(f"  B N={N} w={width_base} {edge:5s}: delivery A "
                  f"{per['aperiodic']['raw']['inward'][f_phys]:.4f} / P "
                  f"{per['periodic']['raw']['inward'][f_phys]:.4f}; "
                  f"matched A {matched['aperiodic']['focal_sum']:.4f} / "
                  f"P {matched['periodic']['focal_sum']:.4f}; ratio A/P "
                  f"{entry['matched_ratio_rerun_std']:.4f}; fills "
                  f"{fa_:.4f}/{fp2:.4f}")

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run7-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run7-numbers.json)")
