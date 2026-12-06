"""
AWR-PCO Run 9 - Linear's eighth test round: the third geometry,
with the measurement face chosen BEFORE the results.

Numerics copied from awr_pco_run8.py (identical solver, maps,
damping, focal mask, flux and dwell conventions; loss = 0
throughout). The solver updates are axis-symmetric; the rotated
machinery below applies the same updates with the aperture
strip, recording, and Poynting faces transposed to the
horizontal orientation.

VERIFICATION (runs first, before any Run 9 number):
 1. The Run 8 code path itself (function definitions exec'd
    from awr_pco_run8.py) replicates Run 4's width-80 primary
    matched-energy numbers at zero loss on the 200 grid.
 2. The rotated Run 9 machinery, run on the transposed
    configuration (top edge, transposed maps), reproduces the
    same four numbers - the primary source sits on the domain
    centre and the strip/source/focal setup transposes onto
    itself, so the rotated code must return the Run 8
    right-edge numbers exactly.

PRE-REGISTRATION (fixed before execution, per Linear's Run 8
review, item 3): the primary measurement face is the strip's
INNER-BOUNDARY plane - the plane at the strip's inner edge,
where replayed energy passes from the aperture into the focal
region. In the Runs 4-8 orientation this is exactly the face
those runs called the standard face (one Hy face inside the
strip column); here it is the Hx face between the strip row
and the first interior row. The faces one coarse cell deeper
and shallower are recorded as sensitivity only and are never
the headline.

THE RUN: primary case rotated 90 degrees - aperture strip
horizontal along the top edge (bottom edge is the second
configuration), propagation vertical, source and focal target
on the vertical centreline at the same physical distances as
the primary case (source at the domain centre). Both maps are
built in the rotated frame (the make_maps output transposed),
fill-matched as before. Physical widths 40 / 60 / 80
(200-grid cell units, scaled per grid). Grids 200 / 300.
Drive matching: matched inward Poynting energy, applied at
the pre-committed face; matched re-runs at that face check
the analytic identity, as in Runs 4-8.

QUESTIONS (Linear): (1) Does the delivery ranking recur -
aperiodic delivery ratio > 1 at the pre-committed face for
all widths / grids / edges? (2) Does face dependence recur -
does the focal ordering flip across the neighbouring faces?
(3) At the pre-committed face, what is the focal ordering at
each width / grid / edge?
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


# ---------------------------------------------------------------- maps
# (copied verbatim from awr_pco_run8.py)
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


def dwell_win(focal, pre_true, steps, center_step, win):
    expected = (steps - 1) - int(center_step)
    w0 = expected - win // 2
    seg = focal[w0:w0 + win]
    assert len(seg) == win, f"window clipped: {len(seg)} samples"
    raw_sum = float(np.sum(seg))
    return {"expected_step": expected, "window_start": w0,
            "raw_focal_sum": raw_sum, "index_pre": (raw_sum / win) / pre_true}


def matched_ratio_analytic(focalA, inwardA, focalP, inwardP):
    return (focalA / inwardA) / (focalP / inwardP)


def grid_proto(N):
    s = N / 200.0
    return {"N": N, "s": s, "steps": int(round(BASE_STEPS * s)),
            "border": int(round(BASE_BORDER * s)),
            "pulse": (60.0 * s, 25.0 * s, 8.0 * s, 0.35 / s),
            "window": int(round(WINDOW * s)),
            "src_primary": (int(round(100 * s)), int(round(100 * s)))}


# ------------------------------------------------- rotated (Run 9) geometry
# Axis convention (from the solver updates): axis 0 is x, axis 1
# is y. Hx[i, j] sits at (i, j + 1/2); S_y = Ez * Hx. The strip
# is a horizontal segment: fixed axis-1 index `row`, axis-0
# segment [c0, c1). Faces are Hx planes between axis-1 cells f
# and f + 1.
def strip9(edge, width, N, border, center0):
    row = (N - 1 - border) if edge == "top" else border
    c0 = center0 - width // 2
    return row, c0, c0 + width


def faces9(edge, N, border):
    """Pre-committed inner-boundary face + neighbours.
    top: strip row R = N-1-border; inner boundary is the plane
    between axis-1 cells R-1 and R -> Hx face R-1; deeper
    (toward centre) is R-2, shallower (into the strip) is R.
    bottom: strip row R = border; inner boundary is the plane
    between cells R and R+1 -> Hx face R; deeper is R+1,
    shallower is R-1. Inward flux = s * (summed S_y) with
    s = -1 for top (replay energy flows -y, so inward is
    -S_y) and s = +1 for bottom. (Verified empirically in
    verification 2: the transposed Run 8 configuration returns
    inward = -flux_y at the top face, magnitude 0.7565.)"""
    if edge == "top":
        R = N - 1 - border
        return {"row": R, "pre": R - 1, "deeper": R - 2,
                "shallower": R, "s": -1.0}
    R = border
    return {"row": R, "pre": R, "deeper": R + 1,
            "shallower": R - 1, "s": 1.0}


def flux_y(Ez, Hx, f, c0, c1):
    """S_y summed over the strip segment at Hx face f (a power;
    callers multiply by DT and the edge's inward sign)."""
    ezf = 0.5 * (Ez[c0:c1, f] + Ez[c0:c1, f + 1])
    return float(np.sum(ezf * Hx[c0:c1, f]))


def face_y(f, n):
    dx = 8 * np.pi / (n - 1)
    return -4 * np.pi + (f + 0.5) * dx


def forward9(eps, damping, source, steps, rev_step, pulse, row, c0, c1,
             faces):
    N = eps.shape[0]
    dur, center, width, freq = pulse
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, c1 - c0))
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
        incident += -faces["s"] * flux_y(Ez, Hx, faces["pre"], c0, c1) * DT
        if t == rev_step - 1:
            pre_true = true_energy(Ez, Hx, Hy, eps)
        Ez *= damping; Hx *= damping; Hy *= damping
        rec[t] = Ez[c0:c1, row]
    return pre_true, rec, incident


def replay9_faces(eps, damping, source, mask, steps, row, c0, c1,
                  sgn, face_list, rec, scale=1.0):
    """Replay from the horizontal strip, measuring inward flux
    at several Hx faces at once. Returns focal series + inward
    flux per face."""
    N = eps.shape[0]
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.zeros(steps)
    inward = {f: 0.0 for f in face_list}
    for t in range(steps):
        Ez[c0:c1, row] += scale * rec[steps - 1 - t]
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        for f in face_list:
            inward[f] += sgn * flux_y(Ez, Hx, f, c0, c1) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
    return {"focal": focal, "inward": inward}


# ---------------------------------------------------------------- setup
t_start = time.time()
out = {"verification_run8_path": None, "verification_rotated": None,
       "run9": []}

# ------------------------------------------- verification 1: Run 8 code path
print("=" * 78)
print("VERIFICATION 1: Run 8 code path replicates Run 4 width-80 "
      "primary numbers (200 grid, loss = 0)")
src8 = open("awr_pco_run8.py").read()
defs8 = src8.split("# ---------------------------------------------------------------- setup")[0]
ns8 = {}
exec(compile(defs8, "awr_pco_run8.py", "exec"), ns8)
N = BASE_N; STEPS = BASE_STEPS; BORDER = BASE_BORDER; REV = STEPS // 2
damp = make_damping(N, BORDER)
ea, ep, _, fa, fp_ = make_maps(N, (0, 0))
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

# ------------------------------------- verification 2: rotated machinery
print("=" * 78)
print("VERIFICATION 2: rotated Run 9 machinery on the transposed "
      "configuration (top edge, width 80, 200 grid)")
mapsT = (("aperiodic", ea.T.copy()), ("periodic", ep.T.copy()))
f9 = faces9("top", N, BORDER)
row, c0, c1 = strip9("top", 80, N, BORDER, 100)
flist9 = [f9["deeper"], f9["pre"], f9["shallower"]]
per9 = {}
for name, eps in mapsT:
    pre, rec, inc = forward9(eps, damp, (100, 100), STEPS, REV,
                             BASE_PULSE, row, c0, c1, f9)
    raw = replay9_faces(eps, damp, (100, 100), mask_p, STEPS, row, c0,
                        c1, f9["s"], flist9, rec)
    dw = dwell_win(raw["focal"], pre, STEPS, BASE_PULSE[1], WINDOW)
    per9[name] = {"eps": eps, "pre": pre, "rec": rec, "raw": raw,
                  "focal_raw_sum": dw["raw_focal_sum"]}
tgt9 = min(per9["aperiodic"]["raw"]["inward"][f9["pre"]],
           per9["periodic"]["raw"]["inward"][f9["pre"]])
ver2 = {}
for name, d in per9.items():
    iw = d["raw"]["inward"][f9["pre"]]
    scale = float(np.sqrt(tgt9 / iw))
    if abs(scale - 1.0) < 1e-12:
        msum = d["focal_raw_sum"]
    else:
        m = replay9_faces(d["eps"], damp, (100, 100), mask_p, STEPS,
                          row, c0, c1, f9["s"], flist9, d["rec"],
                          scale=scale)
        msum = dwell_win(m["focal"], d["pre"], STEPS, BASE_PULSE[1],
                         WINDOW)["raw_focal_sum"]
    ver2[name] = {"inward_raw_pre": iw, "matched_focal_sum": msum}
    print(f"  run9-rot  {name:9s} inward(raw, pre face)={iw:.4f}  "
          f"matched focal sum={msum:.4f}")
assert abs(ver2["aperiodic"]["inward_raw_pre"] - 0.7565) < 0.001
assert abs(ver2["periodic"]["inward_raw_pre"] - 0.5116) < 0.001
assert abs(ver2["aperiodic"]["matched_focal_sum"] - 33.0352) < 0.01
assert abs(ver2["periodic"]["matched_focal_sum"] - 32.3705) < 0.01
out["verification_rotated"] = ver2
print("  -> Rotated machinery reproduces the Run 8 right-edge "
      "numbers exactly (transposition check).")

# ------------------------------------------------------------ the run
print("=" * 78)
print("RUN 9: third geometry (horizontal strips), widths 40/60/80, "
      "grids 200/300, pre-committed inner-boundary face")
WIDTHS = [40, 60, 80]
EDGES = ["top", "bottom"]
for N in (200, 300):
    gp = grid_proto(N)
    steps, border, pulse, win = gp["steps"], gp["border"], gp["pulse"], \
        gp["window"]
    rev = steps // 2
    dmp = make_damping(N, border)
    src = gp["src_primary"]
    mask_c = focal_mask(N, src)
    eaN, epN, _, faN, fpN = make_maps(N, (0, 0))
    mapsN = (("aperiodic", eaN.T.copy()), ("periodic", epN.T.copy()))
    for width_base in WIDTHS:
        width = int(round(width_base * gp["s"]))
        for edge in EDGES:
            fc = faces9(edge, N, border)
            row, c0, c1 = strip9(edge, width, N, border, src[0])
            flist = [fc["deeper"], fc["pre"], fc["shallower"]]
            per = {}
            for name, eps in mapsN:
                pre, rec, inc = forward9(eps, dmp, src, steps, rev,
                                         pulse, row, c0, c1, fc)
                raw = replay9_faces(eps, dmp, src, mask_c, steps, row,
                                    c0, c1, fc["s"], flist, rec)
                dw = dwell_win(raw["focal"], pre, steps, pulse[1], win)
                per[name] = {"eps": eps, "pre": pre, "rec": rec,
                             "raw": raw, "focal_raw_sum": dw["raw_focal_sum"]}
            # matched re-run at the PRE-COMMITTED face only
            fpre = fc["pre"]
            tgt = min(per["aperiodic"]["raw"]["inward"][fpre],
                      per["periodic"]["raw"]["inward"][fpre])
            matched_pre = {}
            for name, d in per.items():
                iw = d["raw"]["inward"][fpre]
                scale = float(np.sqrt(tgt / iw))
                if abs(scale - 1.0) < 1e-12:
                    msum = d["focal_raw_sum"]
                else:
                    m = replay9_faces(d["eps"], dmp, src, mask_c, steps,
                                      row, c0, c1, fc["s"], flist,
                                      d["rec"], scale=scale)
                    msum = dwell_win(m["focal"], d["pre"], steps,
                                     pulse[1], win)["raw_focal_sum"]
                matched_pre[name] = msum
            entry = {"grid": N, "width_base": width_base,
                     "width_cells": width, "edge": edge,
                     "fill_aperiodic": faN, "fill_periodic": fpN,
                     "faces": {k: {"idx": fc[k], "y": face_y(fc[k], N)}
                               for k in ("deeper", "pre", "shallower")},
                     "ratios": {}, "matched_pre_rerun_ratio":
                         matched_pre["aperiodic"] / matched_pre["periodic"]}
            for lbl, f in (("deeper", fc["deeper"]), ("pre", fc["pre"]),
                           ("shallower", fc["shallower"])):
                ia = per["aperiodic"]["raw"]["inward"][f]
                ip = per["periodic"]["raw"]["inward"][f]
                entry["ratios"][lbl] = {
                    "delivery_ratio": ia / ip,
                    "matched_focal_ratio_analytic": matched_ratio_analytic(
                        per["aperiodic"]["focal_raw_sum"], ia,
                        per["periodic"]["focal_raw_sum"], ip)}
            out["run9"].append(entry)
            rp = entry["ratios"]["pre"]
            print(f"  N={N} w={width_base} {edge:6s}: PRE-face delivery "
                  f"{rp['delivery_ratio']:.4f}, matched focal analytic "
                  f"{rp['matched_focal_ratio_analytic']:.4f} (re-run "
                  f"{entry['matched_pre_rerun_ratio']:.4f})")

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run9-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run9-numbers.json)")
