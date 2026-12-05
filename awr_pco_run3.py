"""
AWR-PCO Run 3 - Linear's second test round.

Numerics are IDENTICAL to awr_pco_run2.py (the map, damping, focal-mask,
energy and update-loop code below is copied verbatim from Run 2; Run 2's
module cannot be imported because it executes its full matrix on import).
A verification step first replicates one published Run 2 aperture number
(primary config, aperiodic, right strip, raw replay): returned focal
energy 23.1954 (peak-anchored window), peak Ez^2 0.0457.

What Run 3 changes (Linear's Run 3 spec):
  * TWO aperture locations, same width (80 cells): the right-edge strip
    (column 181, as Run 2) and a centered strip on the LEFT edge
    (column 18, the mirror-image first undamped column).
  * THREE cases: primary source (100,100) shift (0,0); source (140,80)
    with shift (17,11) (the Run 2 aperture loss); source (70,130) with
    shift (0,0) (where Run 2's winner flipped with the denominator).
  * MEASUREMENTS per map / edge / case:
      (a) recorded strip signal energy = sum over the forward pass of
          Ez^2 on the strip (what the strip actually captured);
      (b) inward replay energy = sum of the squared Ez increments
          actually injected during the replay pass;
      (c) focal dwell over a FIXED full 40-step window centered on the
          expected arrival step. Expected arrival = (steps-1) - pulse
          center: time reversal refocuses at the mirror image of the
          emission time. The window is fixed a priori, never fitted to
          the observed peak, and always contains all 40 samples.
          Reported: raw focal sum over the window, and the normalized
          focal dwell index = (window sum / 40) / pre-reversal total
          true energy (a dimensionless mean), plus the same mean
          normalized by inward replay energy instead.
  * TWO replay conditions: RAW (recording replayed as-is) and
    EQUAL-ENERGY (each map's recording rescaled so both maps inject the
    same inward replay energy; the common target is the smaller of the
    two maps' raw inward energies for that case and edge). Raw replay
    mixes aperture coupling with refocusing; equal-energy replay
    isolates refocusing per unit of replay energy.
  * WIDTH SWEEP: primary case only, both maps, both edges, raw replay,
    strip widths 40 and 120 alongside the 80 of the main matrix.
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


# ---------------------------------------------------------------- maps
# (copied verbatim from awr_pco_run2.py)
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
def strip_for(edge, width, N=BASE_N, border=BASE_BORDER):
    """Centered strip of `width` rows on one edge's first undamped column.
    Right: column N-1-border (181) - Run 2's strip. Left: column border
    (18), its mirror image."""
    col = (N - 1 - border) if edge == "right" else border
    c = N // 2
    return (col, c - width // 2, c - width // 2 + width)


# ---------------------------------------------------------------- core
def forward_pass(eps, damping, source, steps, rev_step, pulse, strip):
    """Run 2's one_pass(record=True): pulse at source, record strip Ez.
    Returns (pre_true, rec, incident) where incident = sum of Ez^2 over
    the strip over all steps (recorded strip signal energy)."""
    N = eps.shape[0]
    dur, center, width, freq = pulse
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    rec = np.zeros((steps, strip[2] - strip[1]))
    pre_true = None
    for t in range(steps):
        if t < dur:
            Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                * np.sin(freq * t)
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        if t == rev_step - 1:
            pre_true = true_energy(Ez, Hx, Hy, eps)
        Ez *= damping; Hx *= damping; Hy *= damping
        rec[t] = Ez[strip[0], strip[1]:strip[2]]
    incident = float(np.sum(rec ** 2))
    return pre_true, rec, incident


def replay_pass(eps, damping, source, mask, steps, pulse, strip, rec,
                scale=1.0):
    """Run 2's one_pass(inject=rec), with an amplitude scale on the
    injected recording. Returns (focal series, peak Ez^2 at source in
    the second half, inward) where inward = sum of the squared Ez
    increments actually injected."""
    N = eps.shape[0]
    Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
    focal = np.zeros(steps)
    peak_ez2 = 0.0
    inward = 0.0
    for t in range(steps):
        inj = scale * rec[steps - 1 - t]
        Ez[strip[0], strip[1]:strip[2]] += inj
        inward += float(np.sum(inj ** 2))
        Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
        Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
        curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
        Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
        Ez *= damping; Hx *= damping; Hy *= damping
        focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
        if t >= steps // 2:
            e = Ez[source] ** 2
            if e > peak_ez2:
                peak_ez2 = e
    return focal, peak_ez2, inward


def dwell_metrics(focal, pre_true, inward, steps, pulse):
    """Fixed full 40-step window centered on the expected arrival step
    (steps-1) - pulse_center. Returns dict with the raw focal sum, the
    dimensionless window mean, and both normalizations."""
    center = int(pulse[1])
    expected = (steps - 1) - center
    w0 = expected - WINDOW // 2
    seg = focal[w0:w0 + WINDOW]
    assert len(seg) == WINDOW, f"window clipped: {len(seg)} samples"
    raw_sum = float(np.sum(seg))
    mean = raw_sum / WINDOW
    return {
        "expected_step": expected,
        "window_start": w0,
        "raw_focal_sum": raw_sum,
        "dwell_mean": mean,
        "index_pre": mean / pre_true,
        "index_replay": mean / inward if inward > 0 else float("nan"),
    }


def run2_style_returned(focal, steps):
    """Run 2's original metric (peak-anchored window), for the
    verification check only."""
    second = focal[steps // 2:]
    pk = int(np.argmax(second)) + steps // 2
    return float(np.sum(focal[pk:pk + WINDOW])), pk


# ---------------------------------------------------------------- setup
t_start = time.time()
N, STEPS, BORDER = BASE_N, BASE_STEPS, BASE_BORDER
REV = STEPS // 2
damp = make_damping(N, BORDER)

CASES = [
    ("primary", (100, 100), (0, 0)),
    ("shifted-loss", (140, 80), (17, 11)),
    ("denominator-flip", (70, 130), (0, 0)),
]
EDGES = ["right", "left"]
WIDTHS_MAIN = 80

out = {"verification": None, "cases": [], "sweep": []}

# ------------------------------------------------------- verification
print("=" * 78)
print("VERIFICATION: replicate Run 2 aperture, primary config, aperiodic, "
      "right strip, raw replay")
ea, ep, _, fa, fp = make_maps(N, (0, 0))
mask = focal_mask(N, (100, 100))
strip = strip_for("right", WIDTHS_MAIN)
pre, rec, inc = forward_pass(ea, damp, (100, 100), STEPS, REV, BASE_PULSE,
                             strip)
focal, peak_ez2, inward = replay_pass(ea, damp, (100, 100), mask, STEPS,
                                      BASE_PULSE, strip, rec, scale=1.0)
ret2, pk2 = run2_style_returned(focal, STEPS)
print(f"  pre-reversal true energy = {pre:.3f}   (Run 2: 9.189)")
print(f"  Run-2-style returned     = {ret2:.4f}   (Run 2: 23.1954)")
print(f"  peak Ez^2 at source      = {peak_ez2:.4f}   (Run 2: 0.0457)")
assert abs(pre - 9.189) < 0.01, "pre-reversal mismatch"
assert abs(ret2 - 23.1954) < 0.01, "returned mismatch"
assert abs(peak_ez2 - 0.0457) < 0.001, "peak mismatch"
out["verification"] = {"pre_true": pre, "run2_style_returned": ret2,
                      "peak_ez2": peak_ez2, "peak_step": pk2}
print("  -> Run 3 numerics replicate Run 2 exactly.")

# ------------------------------------------------------- main matrix
print("=" * 78)
print("MAIN MATRIX: 3 cases x 2 edges x 2 maps x {raw, equal-energy}")
for case_name, src, shift in CASES:
    ea, ep, _, fa, fp = make_maps(N, shift)
    mask = focal_mask(N, src)
    maps = (("aperiodic", ea), ("periodic", ep))
    for edge in EDGES:
        strip = strip_for(edge, WIDTHS_MAIN)
        fwd = {}
        for name, eps in maps:
            pre, rec, inc = forward_pass(eps, damp, src, STEPS, REV,
                                         BASE_PULSE, strip)
            fwd[name] = (eps, pre, rec, inc)
        target = min(fwd["aperiodic"][3], fwd["periodic"][3])
        for name, eps in maps:
            _, pre, rec, inc = fwd[name]
            for cond, scale in (("raw", 1.0),
                                ("equal-energy", float(np.sqrt(target / inc)))):
                focal, peak_ez2, inward = replay_pass(
                    eps, damp, src, mask, STEPS, BASE_PULSE, strip, rec,
                    scale=scale)
                dm = dwell_metrics(focal, pre, inward, STEPS, BASE_PULSE)
                row = {"case": case_name, "source": src, "shift": shift,
                       "edge": edge, "map": name, "condition": cond,
                       "pre_true": pre, "incident": inc, "inward": inward,
                       "scale": scale, "peak_ez2": peak_ez2, **dm}
                out["cases"].append(row)
                print(f"  {case_name:16s} {edge:5s} {name:9s} {cond:12s} "
                      f"inc={inc:9.4f} inw={inward:9.4f} "
                      f"sum={dm['raw_focal_sum']:9.4f} "
                      f"idxPre={dm['index_pre']:.4f} "
                      f"idxRep={dm['index_replay']:.6f}")

# ------------------------------------------------------- width sweep
print("=" * 78)
print("WIDTH SWEEP: primary case, raw replay, widths 40 / 120 (80 above)")
src, shift = (100, 100), (0, 0)
ea, ep, _, _, _ = make_maps(N, shift)
mask = focal_mask(N, src)
for width in (40, 120):
    for edge in EDGES:
        strip = strip_for(edge, width)
        for name, eps in (("aperiodic", ea), ("periodic", ep)):
            pre, rec, inc = forward_pass(eps, damp, src, STEPS, REV,
                                         BASE_PULSE, strip)
            focal, peak_ez2, inward = replay_pass(
                eps, damp, src, mask, STEPS, BASE_PULSE, strip, rec,
                scale=1.0)
            dm = dwell_metrics(focal, pre, inward, STEPS, BASE_PULSE)
            row = {"width": width, "edge": edge, "map": name,
                   "pre_true": pre, "incident": inc, "inward": inward,
                   "peak_ez2": peak_ez2, **dm}
            out["sweep"].append(row)
            print(f"  w={width:3d} {edge:5s} {name:9s} inc={inc:9.4f} "
                  f"sum={dm['raw_focal_sum']:9.4f} "
                  f"idxPre={dm['index_pre']:.4f} idxRep={dm['index_replay']:.6f}")

elapsed = time.time() - t_start
out["elapsed_s"] = elapsed
with open("/tmp/run3-numbers.json", "w") as f:
    json.dump(out, f, indent=1, default=str)
print(f"\nTotal runtime: {elapsed:.1f} s  (numbers in /tmp/run3-numbers.json)")
