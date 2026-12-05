"""
AWR-PCO Run 6 - Linear's fifth test round: fix the accounting, then
inclusion-only loss.

Numerics are IDENTICAL to awr_pco_run5.py / awr_pco_run4.py (map,
damping, focal-mask, energy and update-loop code copied; the only
solver change is that the loss multiplier can be restricted to the
high-eps inclusion cells, and it is exactly 1.0 at g = 0). A
verification step first replicates Run 4's width-80 primary
matched-energy numbers (right edge: aperiodic matched focal sum
33.0352, periodic 32.3705; raw inward energies 0.7565 / 0.5116).

Threads (Linear's Run 6 spec, from his Run 5 review), IN ORDER:
  A. ACCOUNTING AUDIT. Run 5's control-volume balance did not close
     (residuals +4% to +25% of source work) because it mixed
     conventions: same-index stored energy, face fluxes sampled
     once per step with post-update Ez only, and a source-work
     definition (inj * Ez_after) that is not the energy the
     injection actually adds. Thread A rebuilds the balance
     directly from the solver's discrete update equations:
       - stored energy = the discrete energy functional of the
         leapfrog update, U = sum eps*Ez^2 + sum H^2 + CFL * K,
         where K is the staggering cross-term (Hy*dEz/dx - Hx*dEz/dy
         summed over the volume's H cells). U is exactly conserved
         by the H-then-E update pair except for fluxes through the
         volume faces (summation by parts).
       - face fluxes use the time-centered Ez, (Ez^n + Ez^{n+1}),
         times the half-step H - the flux the discrete identity
         itself produces, through ALL faces of the volume.
       - source work = the exact change in U caused by the
         injection sub-step, at fixed H.
       - damping change = exact change in U under the damping
         sub-step.
     Reference case first (empty grid, pulse crossing the volume,
     no source inside), then the two maps (primary, width 80, both
     edges, replay pass), with Run 5's balance recomputed alongside
     for comparison.
     Addendum: face sensitivity with PHYSICALLY matched faces
     across the 200x200 and 300x300 grids (same physical depth,
     not the same cell offset), accounting for the energy stored
     between the faces.
  C. INCLUSION-ONLY LOSS (after Thread A). Background loss = 0;
     the (1-g) multiplier acts only in cells where eps_r = 1.35.
     Same g in both maps and both passes. Calibration in a
     HOMOGENEOUS high-eps sample (eps_r = 1.35 everywhere), same
     pulse, same 81-cell reference distance - NOT Run 5's
     empty-grid coefficients. Configs: primary widths 40 and 80,
     flip case width 60, both edges; levels 0 / ~10% / ~30%.
     Report raw delivery, absorbed energy in the inclusions
     (forward + raw replay), and matched-energy focal dwell,
     side by side. Maps are NOT tuned to equal total absorption.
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
# (copied verbatim from awr_pco_run5.py / awr_pco_run4.py)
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


def flux_y_face(Ez, Hx, jface, c0, c1):
    """S_y = Ez*Hx summed over columns c0..c1 at the Hx face between
    rows jface and jface+1 (a power; positive = +y direction)."""
    ezf = 0.5 * (Ez[c0:c1 + 1, jface] + Ez[c0:c1 + 1, jface + 1])
    return float(np.sum(ezf * Hx[c0:c1 + 1, jface]))


def slab_cols(faces, depth=20):
    """Ez column range of the Run 5 control-volume slab."""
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
# Run 6 passes: Run 5's forward/replay with the loss multiplier
# restricted to a boolean mask (incl). g = 0 or incl = None reproduces
# Run 5 / Run 4 exactly. Dissipation of the loss sub-step is tracked
# as sum over masked cells of eps*Ez^2*(1 - (1-g)^2), Ez taken
# post-E-update, pre-loss (the energy the multiplier removes from
# the electric field that step).
def forward6(eps, damping, source, steps, rev_step, pulse, strip,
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


def replay6(eps, damping, source, mask, steps, strip, faces, rec,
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


# ---------------------------------------------------------------- audit
# Discrete energy functional of the solver's leapfrog update over a
# control volume of Ez cells [i0..i1] x [j0..j1]:
#   U = sum_V eps*Ez^2
#     + sum_{Hx cells [i0..i1]x[j0..j1-1]} Hx^2
#     + sum_{Hy cells [i0..i1-1]x[j0..j1]} Hy^2
#     + CFL * ( sum_{Hy cells} Hy*(Ez[i+1,j]-Ez[i,j])
#               - sum_{Hx cells} Hx*(Ez[i,j+1]-Ez[i,j]) )
# Summation by parts on the update pair (H from Ez^n, then Ez from
# the new H) gives, exactly:
#   U^{n+1} - U^n = -(F_px + F_mx + F_py + F_my)
# with the time-centered face fluxes in step_fluxes(). Injection and
# damping sub-steps change U by their exact evaluated differences.
def vol_U(Ez, Hx, Hy, eps, v):
    i0, i1, j0, j1 = v["i0"], v["i1"], v["j0"], v["j1"]
    u = float(np.sum(eps[i0:i1 + 1, j0:j1 + 1]
                     * Ez[i0:i1 + 1, j0:j1 + 1] ** 2))
    Hxv = Hx[i0:i1 + 1, j0:j1]
    Hyv = Hy[i0:i1, j0:j1 + 1]
    u += float(np.sum(Hxv ** 2) + np.sum(Hyv ** 2))
    dEx = Ez[i0 + 1:i1 + 1, j0:j1 + 1] - Ez[i0:i1, j0:j1 + 1]
    dEy = Ez[i0:i1 + 1, j0 + 1:j1 + 1] - Ez[i0:i1 + 1, j0:j1]
    u += CFL * (float(np.sum(Hyv * dEx)) - float(np.sum(Hxv * dEy)))
    return u


def step_fluxes(Ez_old, Ez_new, Hx_new, Hy_new, v):
    """Signed fluxes OUT of the volume over one H+E update pair,
    from the discrete identity: time-centered Ez (Ez_old + Ez_new)
    times the half-step H at each face. Ez_old is the post-injection
    state entering the H update."""
    i0, i1, j0, j1 = v["i0"], v["i1"], v["j0"], v["j1"]
    f = Ez_old + Ez_new
    F_px = -CFL * float(np.sum(f[i1, j0:j1 + 1] * Hy_new[i1, j0:j1 + 1]))
    F_mx = +CFL * float(np.sum(f[i0, j0:j1 + 1] * Hy_new[i0 - 1, j0:j1 + 1]))
    F_py = +CFL * float(np.sum(f[i0:i1 + 1, j1] * Hx_new[i0:i1 + 1, j1]))
    F_my = -CFL * float(np.sum(f[i0:i1 + 1, j0] * Hx_new[i0:i1 + 1, j0 - 1]))
    return {"px": F_px, "mx": F_mx, "py": F_py, "my": F_my,
            "total": F_px + F_mx + F_py + F_my}


def audit_replay(eps, damping, source, mask, steps, strip, faces, rec,
                 vol):
    """Run 6 audit of the replay pass (loss = 0): Run 5's replay
    with the discrete balance tracked exactly, plus Run 5's own
    balance recomputed in the same loop for comparison."""
    N = eps.shape[0]
    col, r0, r1 = strip
    s = faces["s"]
    lo, hi, f_deep = slab_cols(faces)
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.zeros(steps)
    tot_inj = 0.0
    tot_flux = 0.0
    parts = {"px": 0.0, "mx": 0.0, "py": 0.0, "my": 0.0}
    tot_damp = 0.0
    max_step_resid = 0.0
    # Run 5 conventions, same loop
    old_work = 0.0
    old_deep = 0.0
    old_outer = 0.0
    old_side = 0.0
    old_inward = 0.0
    U_init = vol_U(Ez, Hx, Hy, eps, vol)
    for t in range(steps):
        U0 = vol_U(Ez, Hx, Hy, eps, vol)
        inj = rec[steps - 1 - t]
        Ez[col, r0:r1] += inj
        old_work += float(np.sum(inj * Ez[col, r0:r1]))
        U1 = vol_U(Ez, Hx, Hy, eps, vol)
        tot_inj += U1 - U0
        Ez_old = Ez.copy()
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        U2 = vol_U(Ez, Hx, Hy, eps, vol)
        fp = step_fluxes(Ez_old, Ez, Hx, Hy, vol)
        tot_flux += fp["total"]
        for k in parts:
            parts[k] += fp[k]
        resid = (U2 - U1) + fp["total"]
        if abs(resid) > max_step_resid:
            max_step_resid = abs(resid)
        # Run 5 balance terms (post-E-update, pre-damping sampling)
        old_inward += -s * flux_x(Ez, Hy, faces["f_in"], r0, r1) * DT
        old_deep += -s * flux_x(Ez, Hy, f_deep, r0, r1) * DT
        old_outer += s * flux_x(Ez, Hy, faces["f_out"], r0, r1) * DT
        old_side += (-flux_y_face(Ez, Hx, r0 - 1, lo, hi)
                     + flux_y_face(Ez, Hx, r1 - 1, lo, hi)) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        U3 = vol_U(Ez, Hx, Hy, eps, vol)
        tot_damp += U3 - U2
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
    U_final = vol_U(Ez, Hx, Hy, eps, vol)
    residual = tot_inj - tot_flux + tot_damp - (U_final - U_init)
    old_stored = slab_energy(Ez, Hx, Hy, eps, lo, hi, r0, r1)
    old_net_out = old_deep + old_outer + old_side
    old_resid = old_work - old_stored - old_net_out
    return {"focal": focal, "inward_run5conv": old_inward,
            "audit": {"U_init": U_init, "U_final": U_final,
                      "source_work_discrete": tot_inj,
                      "flux_out_total": tot_flux, "flux_parts": parts,
                      "damping_dU": tot_damp, "residual": residual,
                      "residual_pct_of_work": 100.0 * residual / tot_inj
                      if tot_inj else float("nan"),
                      "max_step_resid": max_step_resid},
            "run5_style": {"work": old_work, "stored_final": old_stored,
                           "deep_out": old_deep, "outer_out": old_outer,
                           "side_out": old_side, "net_out": old_net_out,
                           "residual": old_resid,
                           "residual_pct_of_work": 100.0 * old_resid
                           / old_work if old_work else float("nan")}}


def reference_audit(damping, steps=BASE_STEPS, pulse=BASE_PULSE):
    """Empty grid, Run 1 pulse at (100,100), control volume at Ez
    cols 130..160, rows 85..115 - the pulse crosses the volume, no
    source and no lattice inside it, no border damping inside it.
    Closure test for the audit identity itself."""
    N = BASE_N
    eps = np.ones((N, N))
    vol = {"i0": 130, "i1": 160, "j0": 85, "j1": 115}
    dur, center, width, freq = pulse
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    tot_flux = 0.0
    gross_flux = 0.0
    parts = {"px": 0.0, "mx": 0.0, "py": 0.0, "my": 0.0}
    tot_damp = 0.0
    max_step_resid = 0.0
    U_init = vol_U(Ez, Hx, Hy, eps, vol)
    U_peak = 0.0
    for t in range(steps):
        if t < dur:
            Ez[100, 100] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Ez_old = Ez.copy(); Hx_old = Hx.copy(); Hy_old = Hy.copy()
        U_pre = vol_U(Ez_old, Hx_old, Hy_old, eps, vol)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += CFL * curl_H
        U1 = vol_U(Ez, Hx, Hy, eps, vol)
        fp = step_fluxes(Ez_old, Ez, Hx, Hy, vol)
        tot_flux += fp["total"]
        gross_flux += abs(fp["total"])
        for k in parts:
            parts[k] += fp[k]
        resid = (U1 - U_pre) + fp["total"]
        if abs(resid) > max_step_resid:
            max_step_resid = abs(resid)
        Ez *= damping; Hx *= damping; Hy *= damping
        U2 = vol_U(Ez, Hx, Hy, eps, vol)
        tot_damp += U2 - U1
        if U2 > U_peak:
            U_peak = U2
    U_final = vol_U(Ez, Hx, Hy, eps, vol)
    residual = -tot_flux + tot_damp - (U_final - U_init)
    return {"vol": vol, "U_init": U_init, "U_final": U_final,
            "U_peak": U_peak, "flux_out_total": tot_flux,
            "gross_flux": gross_flux, "flux_parts": parts,
            "damping_dU": tot_damp, "residual": residual,
            "residual_pct_of_gross": 100.0 * residual / gross_flux
            if gross_flux else float("nan"),
            "max_step_resid": max_step_resid}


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


out = {"verification": None, "threadA_reference": None, "threadA": [],
       "addendum": [], "calibration_hom": None, "threadC_raw": [],
       "threadC_matched": []}

# ------------------------------------------------------- verification
print("=" * 78)
print("VERIFICATION: replicate Run 4 width-80 primary matched-energy "
      "numbers (loss = 0)")
ea, ep, _, fa, fp_ = make_maps(N, (0, 0))
mask_p = focal_mask(N, (100, 100))
ver = {}
for edge in EDGES:
    strip = strip_for(edge, 80)
    faces = strip_faces(edge)
    per = {}
    for name, eps in (("aperiodic", ea), ("periodic", ep)):
        pre, rec, inc, _, _ = forward6(eps, damp, (100, 100), STEPS,
                                       REV, BASE_PULSE, strip, faces)
        raw = replay6(eps, damp, (100, 100), mask_p, STEPS, strip,
                      faces, rec)
        per[name] = (eps, pre, rec, raw)
    target = min(per["aperiodic"][3]["inward"], per["periodic"][3]["inward"])
    for name, (eps, pre, rec, raw) in per.items():
        scale = float(np.sqrt(target / raw["inward"]))
        m = raw if abs(scale - 1.0) < 1e-12 else replay6(
            eps, damp, (100, 100), mask_p, STEPS, strip, faces, rec,
            scale=scale)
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
print("  -> Run 6 numerics replicate Run 4 exactly (loss = 0).")

# ------------------------------------------------------- A: reference
print("=" * 78)
print("A. ACCOUNTING AUDIT - reference case (empty grid, pulse crossing "
      "the volume)")
ref = reference_audit(damp)
out["threadA_reference"] = ref
print(f"  volume Ez cols {ref['vol']['i0']}..{ref['vol']['i1']}, rows "
      f"{ref['vol']['j0']}..{ref['vol']['j1']}; U peak in volume "
      f"{ref['U_peak']:.4f}, U final {ref['U_final']:.6f}")
print(f"  net flux out {ref['flux_out_total']:.4f} (gross "
      f"{ref['gross_flux']:.4f}); parts px {ref['flux_parts']['px']:.4f} "
      f"mx {ref['flux_parts']['mx']:.4f} py {ref['flux_parts']['py']:.4f} "
      f"my {ref['flux_parts']['my']:.4f}")
print(f"  damping dU {ref['damping_dU']:.6f}; RESIDUAL "
      f"{ref['residual']:.3e} ({ref['residual_pct_of_gross']:+.2e}% of "
      f"gross flux); max per-step identity error "
      f"{ref['max_step_resid']:.3e}")

# ------------------------------------------------------- A: the maps
print("=" * 78)
print("A. ACCOUNTING AUDIT - the two maps (primary, width 80, replay)")
for edge in EDGES:
    strip = strip_for(edge, 80)
    faces = strip_faces(edge)
    col, r0, r1 = strip
    lo, hi, f_deep = slab_cols(faces)
    vol = {"i0": lo, "i1": hi, "j0": r0, "j1": r1 - 1}
    row = {"edge": edge, "vol": vol, "maps": {}}
    for name, eps in maps_for((0, 0)):
        pre, rec, inc, _, _ = forward6(eps, damp, (100, 100), STEPS,
                                       REV, BASE_PULSE, strip, faces)
        aud = audit_replay(eps, damp, (100, 100), mask_p, STEPS, strip,
                           faces, rec, vol)
        dw = dwell(aud["focal"], pre, STEPS, BASE_PULSE)
        a = aud["audit"]; o = aud["run5_style"]
        row["maps"][name] = {"audit": a, "run5_style": o,
                             "raw_focal_sum": dw["raw_focal_sum"],
                             "inward_run5conv": aud["inward_run5conv"]}
        print(f"  {edge:5s} {name:9s} AUDIT: work(discrete) "
              f"{a['source_work_discrete']:.4f} = flux out "
              f"{a['flux_out_total']:.4f} + stored "
              f"{a['U_final'] - a['U_init']:.4f} - damping "
              f"{a['damping_dU']:.4f} + residual {a['residual']:.3e} "
              f"({a['residual_pct_of_work']:+.2e}% of work); max step "
              f"err {a['max_step_resid']:.3e}")
        print(f"         flux parts: px {a['flux_parts']['px']:.4f}  mx "
              f"{a['flux_parts']['mx']:.4f}  py {a['flux_parts']['py']:.4f}"
              f"  my {a['flux_parts']['my']:.4f}")
        print(f"         Run 5 style, same run: work {o['work']:.4f}, "
              f"residual {o['residual']:.4f} "
              f"({o['residual_pct_of_work']:+.2f}% of work); audit-run "
              f"raw focal sum {dw['raw_focal_sum']:.4f}")
    out["threadA"].append(row)

# ------------------------------------------------------- A: addendum
print("=" * 78)
print("A-ADDENDUM. FACE SENSITIVITY AT PHYSICALLY MATCHED LOCATIONS "
      "(300x300)")


def face_x(face, n):
    """Physical x of Hy face `face` on an n-grid (Hy sits half a cell
    in +x from Ez cell `face`)."""
    dx = 8 * np.pi / (n - 1)
    return -4 * np.pi + (face + 0.5) * dx


def replay_multiface(eps, damping, source, mask, steps, strip,
                     face_list, rec, scale=1.0):
    """Replay measuring inward flux at several faces at once; also
    returns the same-index stored energy, at the end of the replay,
    in the Ez columns strictly between the extreme faces (rows of
    the strip)."""
    Nloc = eps.shape[0]
    col, r0, r1 = strip
    Ez = np.zeros((Nloc, Nloc)); Hx = np.zeros((Nloc, Nloc))
    Hy = np.zeros((Nloc, Nloc))
    focal = np.zeros(steps)
    inward = {f: 0.0 for f in face_list}
    # inward direction sign per face is the edge's s; caller passes
    # faces for one edge only. s is recovered from the face list's
    # relation to the strip column below via global _add_s.
    s = _add_s[0]
    for t in range(steps):
        inj = scale * rec[steps - 1 - t]
        Ez[col, r0:r1] += inj
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        for f in face_list:
            inward[f] += -s * flux_x(Ez, Hy, f, r0, r1) * DT
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
    flo = min(face_list); fhi = max(face_list)
    c0, c1 = flo + 1, fhi          # Ez cols strictly between the faces
    stored_between = 0.0
    if c1 >= c0:
        stored_between = slab_energy(Ez, Hx, Hy, eps, c0, c1, r0, r1)
    return {"focal": focal, "inward": inward,
            "stored_between_final": stored_between,
            "between_cols": [c0, c1]}


N3, STEPS3, BORDER3 = 300, 630, 27
PULSE3 = (90, 37.5, 12.0, 0.35 * 200.0 / 300.0)
REV3 = STEPS3 // 2
damp3 = make_damping(N3, BORDER3)
SRC3 = (150, 150)
mask3 = focal_mask(N3, SRC3)
_add_s = [1.0]
std_face_200 = {e: strip_faces(e)["f_in"] for e in EDGES}
for width in (70, 80):
    w3 = int(round(width * 1.5))
    for edge in EDGES:
        strip = strip_for(edge, w3, N=N3, border=BORDER3)
        faces = strip_faces(edge, N=N3, border=BORDER3)
        _add_s[0] = faces["s"]
        f_std = faces["f_in"]
        cand = [f_std - 1, f_std, f_std + 1]
        x200 = face_x(std_face_200[edge], 200)
        f_phys = min(cand, key=lambda f: abs(face_x(f, N3) - x200))
        per = {}
        for name, eps in maps_for((0, 0), n=N3):
            pre, rec, inc, _, _ = forward6(eps, damp3, SRC3, STEPS3,
                                           REV3, PULSE3, strip, faces)
            raw = replay_multiface(eps, damp3, SRC3, mask3, STEPS3,
                                   strip, cand, rec)
            per[name] = (eps, pre, rec, raw)
        entry = {"width": width, "width_cells_300": w3, "edge": edge,
                 "face_std_200": std_face_200[edge],
                 "x_face_200": x200,
                 "candidates": {str(f): face_x(f, N3) for f in cand},
                 "face_standard_300": f_std, "face_phys_matched": f_phys,
                 "faces": {}}
        for f in cand:
            target = min(per["aperiodic"][3]["inward"][f],
                         per["periodic"][3]["inward"][f])
            sums = {}
            for name, (eps, pre, rec, raw) in per.items():
                scale = float(np.sqrt(target / raw["inward"][f]))
                res = raw if abs(scale - 1.0) < 1e-12 else \
                    replay_multiface(eps, damp3, SRC3, mask3, STEPS3,
                                     strip, [f], rec, scale=scale)
                dw = dwell_win(res["focal"], pre, STEPS3, PULSE3[1], 60)
                sums[name] = dw["raw_focal_sum"]
            entry["faces"][str(f)] = {
                "x": face_x(f, N3),
                "inward": {nm: per[nm][3]["inward"][f] for nm in per},
                "ratio_AP": sums["aperiodic"] / sums["periodic"],
                "matched_sums": sums}
            print(f"  w={width} {edge:5s} face {f} (x={face_x(f, N3):+.4f}"
                  f"{'  <- physical match' if f == f_phys else ''}"
                  f"{'  (Run 5 standard)' if f == f_std else ''}): "
                  f"matched A/P = {entry['faces'][str(f)]['ratio_AP']:.4f}")
        sb = {nm: per[nm][3]["stored_between_final"] for nm in per}
        entry["stored_between_final"] = sb
        entry["between_cols"] = per["aperiodic"][3]["between_cols"]
        print(f"         stored energy between extreme faces at replay "
              f"end: A {sb['aperiodic']:.4f} / P {sb['periodic']:.4f} "
              f"(Ez cols {entry['between_cols']})")
        out["addendum"].append(entry)


# ------------------------------------------------------- C: calibration
print("=" * 78)
print("C. INCLUSION-ONLY LOSS - calibration in a homogeneous high-eps "
      "sample (eps_r = 1.35 everywhere)")
EPS_HI = 1.35
eps_hom = np.full((N, N), EPS_HI)
incl_hom = eps_hom > 1.0
probe_mask = focal_mask(N, (181, 100))
CAL_STEPS_H = 280
CAL_WIN = (40, 260)     # wider than Run 5's: the pulse is slower in
                        # the dense medium (c/sqrt(1.35))


def probe_integral_hom(g):
    """Time-integrated true energy in a radius-5 probe disk 81 cells
    from the source, in the homogeneous high-eps sample, with the
    inclusion loss (active in every cell here) at coefficient g.
    Same pulse and reference distance as Run 5's calibration."""
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    dur, center, width, freq = BASE_PULSE
    keep = 1.0 - g
    total = 0.0
    for t in range(CAL_STEPS_H):
        if t < dur:
            Ez[100, 100] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / EPS_HI) * curl_H
        if g:
            Ez *= keep
        Ez *= damp; Hx *= damp; Hy *= damp
        if CAL_WIN[0] <= t < CAL_WIN[1]:
            total += focal_energy(Ez, Hx, Hy, eps_hom, probe_mask)
    return total


I0h = probe_integral_hom(0.0)
print(f"  no-loss probe integral I0 = {I0h:.4f} (window steps "
      f"{CAL_WIN[0]}-{CAL_WIN[1]})")
scan_h = {}
for g in (0.00025, 0.0005, 0.00075, 0.001, 0.0015, 0.002, 0.003):
    att = 1.0 - probe_integral_hom(g) / I0h
    scan_h[g] = att
    print(f"  g = {g:.5f}: attenuation {100 * att:.2f}%")


def calibrate_hom(target_att):
    gs = sorted(scan_h)
    atts = [scan_h[g] for g in gs]
    for i in range(len(gs) - 1):
        if atts[i] <= target_att <= atts[i + 1]:
            frac = (target_att - atts[i]) / (atts[i + 1] - atts[i])
            return gs[i] + frac * (gs[i + 1] - gs[i])
    return gs[-1]


levels = [(0.0, 0.0)]
for tgt in (0.10, 0.30):
    g = calibrate_hom(tgt)
    att = 1.0 - probe_integral_hom(g) / I0h
    if abs(att - tgt) > 0.015:
        g2 = g * (tgt / att) if att > 0 else g
        att2 = 1.0 - probe_integral_hom(g2) / I0h
        if abs(att2 - tgt) < abs(att - tgt):
            g, att = g2, att2
    levels.append((g, att))
    print(f"  target {100 * tgt:.0f}%: g = {g:.6f}, achieved "
          f"attenuation {100 * att:.2f}%")
out["calibration_hom"] = {"I0": I0h,
                          "scan": {str(k): v for k, v in scan_h.items()},
                          "levels": [{"g": g, "attenuation": a}
                                     for g, a in levels]}

# ------------------------------------------------------- C: sweep
print("=" * 78)
print("C. INCLUSION-ONLY LOSS SWEEP: primary widths 40/80 + flip "
      "width 60, both edges")
CASES_C = [("primary", (100, 100), (0, 0), [40, 80]),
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
                    incl = eps > 1.0
                    pre, rec, inc, _, diss_f = forward6(
                        eps, damp, src, STEPS, REV, BASE_PULSE, strip,
                        faces, incl=incl, g=g)
                    raw = replay6(eps, damp, src, mask_c, STEPS, strip,
                                  faces, rec, incl=incl, g=g)
                    per[name] = (eps, pre, rec, raw, inc, diss_f, incl)
                target = min(per["aperiodic"][3]["inward"],
                             per["periodic"][3]["inward"])
                for name, (eps, pre, rec, raw, inc, diss_f,
                           incl) in per.items():
                    dw_raw = dwell(raw["focal"], pre, STEPS, BASE_PULSE)
                    out["threadC_raw"].append({
                        "level": li, "g": g, "attenuation": att,
                        "case": case_name, "edge": edge, "width": width,
                        "map": name, "incident_flux": inc,
                        "inward_raw": raw["inward"],
                        "work_raw": raw["work"],
                        "focal_sum_raw": dw_raw["raw_focal_sum"],
                        "absorbed_forward": diss_f,
                        "absorbed_replay_raw": raw["diss"],
                        "absorbed_total_raw": diss_f + raw["diss"]})
                    scale = float(np.sqrt(target / raw["inward"]))
                    m = raw if abs(scale - 1.0) < 1e-12 else replay6(
                        eps, damp, src, mask_c, STEPS, strip, faces,
                        rec, scale=scale, incl=incl, g=g)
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
                ra = [r for r in out["threadC_raw"]
                      if r["level"] == li and r["case"] == case_name
                      and r["edge"] == edge and r["width"] == width
                      and r["map"] == "aperiodic"][-1]
                rp = [r for r in out["threadC_raw"]
                      if r["level"] == li and r["case"] == case_name
                      and r["edge"] == edge and r["width"] == width
                      and r["map"] == "periodic"][-1]
                print(f"  L{li} (g={g:.5f}) {case_name:16s} {edge:5s} "
                      f"w={width:3d}: delivery A/P "
                      f"{ra['inward_raw'] / rp['inward_raw']:.4f}; "
                      f"absorbed A {ra['absorbed_total_raw']:.4f} / P "
                      f"{rp['absorbed_total_raw']:.4f}; matched A/P = "
                      f"{a['focal_sum_matched'] / p['focal_sum_matched']:.4f}")

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run6-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run6-numbers.json)")
