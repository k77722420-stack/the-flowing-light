"""
AWR-PCO Run 8 - Linear's seventh test round: bracket the
wide-width crossover under refinement.

Numerics and physical-setup machinery are copied from
awr_pco_run7.py (identical solver, maps, damping, focal mask,
flux and dwell code; loss is zero throughout this run, g = 0).
A verification step first replicates Run 4's width-80 primary
matched-energy numbers at zero loss on the 200 grid.

Grid protocol (Runs 5-7 refinement convention): the physical
domain is [-4pi, 4pi]^2 at every N; steps, pulse duration /
center / width, strip widths in cells and the dwell window
scale with N/200; the pulse frequency scales with 200/N; the
time step scales at fixed CFL = 0.5; measurement faces are
tracked at the same PHYSICAL positions (the face whose physical
x is closest to the 200-grid face's x, plus the faces one coarse
cell shallower and deeper).

THE BRACKET (Linear's Run 7 review, item 3): primary case only,
both edges, both maps. FIXED PHYSICAL strip widths 60, 70, 80,
90 (in 200-grid cell units; the strip width in cells scales
with N/200 so the physical width is held fixed) bracket the
apparent crossover observed at matched energy in Run 4
(between widths 60 and 70 at 200) and Run 5 (between 70 and 80
at 300). Grids 200 / 300 / 400. The drive-matching rule is
FIXED throughout: matched inward Poynting energy (the Run 4
rule), applied per width / grid / face. The DELIVERY ratio
(raw-replay inward flux, aperiodic / periodic) and the MATCHED
FOCAL ratio are reported SEPARATELY for every
width x grid x face x edge. Matched focal ratios at the
standard face come from actual rescaled re-runs (Runs 4-7
practice); at the neighbour faces they are computed from the
raw multi-face replay - exact under the solver's linearity in
drive amplitude - and the standard-face re-runs double as the
check of that identity.

VERDICT STANDARD (Linear): if the near-unity ratios remain
within grid and face variation, report a CROSSOVER INTERVAL
(the width range over which the ordering is not resolved) or
an unresolved ordering - NOT a threshold. A threshold is
claimed only if the ordering is consistent and outside the
variation on all grids and faces.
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
def forward8(eps, damping, source, steps, rev_step, pulse, strip,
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


def replay8(eps, damping, source, mask, steps, strip, faces, rec,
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


def replay8_faces(eps, damping, source, mask, steps, strip, sgn,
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
out = {"verification": None, "bracket": []}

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
        pre, rec, inc, _, _ = forward8(eps, damp, (100, 100), STEPS,
                                       REV, BASE_PULSE, strip, faces)
        raw = replay8(eps, damp, (100, 100), mask_p, STEPS, strip,
                      faces, rec)
        per[name] = (eps, pre, rec, raw)
    target = min(per["aperiodic"][3]["inward"], per["periodic"][3]["inward"])
    for name, (eps, pre, rec, raw) in per.items():
        scale = float(np.sqrt(target / raw["inward"]))
        m = raw if abs(scale - 1.0) < 1e-12 else replay8(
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
print("  -> Run 8 numerics replicate Run 4 exactly (loss = 0).")

# ------------------------------------------------------- the bracket
print("=" * 78)
print("BRACKET: primary case, widths 60/70/80/90 (physical), "
      "grids 200/300/400")
WIDTHS = [60, 70, 80, 90]
for N in (200, 300, 400):
    gp = grid_proto(N)
    steps, border, pulse, win = gp["steps"], gp["border"], gp["pulse"], \
        gp["window"]
    rev = steps // 2
    dmp = make_damping(N, border)
    src = gp["src_primary"]
    mask_c = focal_mask(N, src)
    maps_for((0, 0), N)  # populate the cache (incl. fills) for this grid
    fills = _maps_cache[((0, 0), N, "fills")]
    for width_base in WIDTHS:
        width = int(round(width_base * gp["s"]))
        for edge in EDGES:
            strip = strip_for(edge, width, N=N, border=border)
            faces_std = strip_faces(edge, N=N, border=border)
            fnames, fx, fx200 = faces_for(edge, N, border)
            flist = [fnames["deeper"], fnames["std"], fnames["shallower"]]
            per = {}
            for name, eps in maps_for((0, 0), N):
                pre, rec, inc, _, _ = forward8(eps, dmp, src, steps, rev,
                                               pulse, strip, faces_std)
                raw = replay8_faces(eps, dmp, src, mask_c, steps, strip,
                                    faces_std["s"], flist, rec)
                dw_raw = dwell_win(raw["focal"], pre, steps, pulse[1], win)
                per[name] = {"eps": eps, "pre": pre, "rec": rec,
                             "raw": raw,
                             "focal_raw_sum": dw_raw["raw_focal_sum"]}
            # matched re-run at the standard face (Run 4 rule: equal
            # measured inward Poynting energy at that face)
            f_std = fnames["std"]
            tgt = min(per["aperiodic"]["raw"]["inward"][f_std],
                      per["periodic"]["raw"]["inward"][f_std])
            matched_std = {}
            for name, d in per.items():
                iw = d["raw"]["inward"][f_std]
                scale = float(np.sqrt(tgt / iw))
                if abs(scale - 1.0) < 1e-12:
                    msum, minw = d["focal_raw_sum"], iw
                else:
                    m = replay8(d["eps"], dmp, src, mask_c, steps, strip,
                                faces_std, d["rec"], scale=scale)
                    dwm = dwell_win(m["focal"], d["pre"], steps, pulse[1],
                                    win)
                    msum, minw = dwm["raw_focal_sum"], m["inward"]
                matched_std[name] = {"focal_sum": msum, "inward": minw,
                                     "scale": scale}
            entry = {"grid": N, "width_base": width_base,
                     "width_cells": width, "edge": edge,
                     "fill_aperiodic": fills[0], "fill_periodic": fills[1],
                     "faces": {k: {"idx": fnames[k], "x": fx[k],
                                   "x200_target": fx200[k]}
                               for k in fnames},
                     "maps": {}, "matched_std_rerun": matched_std}
            for name, d in per.items():
                entry["maps"][name] = {
                    "inward": {str(f): d["raw"]["inward"][f] for f in flist},
                    "focal_raw_sum": d["focal_raw_sum"]}
            ratios = {}
            for f in flist:
                ia = per["aperiodic"]["raw"]["inward"][f]
                ip = per["periodic"]["raw"]["inward"][f]
                ratios[str(f)] = {
                    "delivery_ratio": ia / ip,
                    "matched_focal_ratio_analytic": matched_ratio_analytic(
                        per["aperiodic"]["focal_raw_sum"], ia,
                        per["periodic"]["focal_raw_sum"], ip)}
            ratios[str(f_std)]["matched_focal_ratio_rerun"] = \
                matched_std["aperiodic"]["focal_sum"] / \
                matched_std["periodic"]["focal_sum"]
            entry["ratios"] = ratios
            out["bracket"].append(entry)
            rs = ratios[str(f_std)]
            print(f"  N={N} w={width_base} {edge:5s}: std-face delivery "
                  f"{rs['delivery_ratio']:.4f}, matched focal analytic "
                  f"{rs['matched_focal_ratio_analytic']:.4f} (re-run "
                  f"{rs['matched_focal_ratio_rerun']:.4f})")

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run8-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run8-numbers.json)")
