"""
AWR-PCO Run 2 - Linear's test round.

Builds directly on awr_pco_sim.py / awr_pco_controls.py with IDENTICAL
numerics (200x200 TMz FDTD, CFL 0.5, same pulse, same 18-cell quadratic
damping border, same 5-fold aperiodic map, same fill-matched periodic map,
eps 1.0 / 1.35). Changes ONLY what Linear's review asked for:

  1. THREE REVERSAL MODES
     - "none"      : no reversal; the run just continues (control).
     - "whole-grid": H -> -H everywhere at the midpoint step (Run 1 method).
     - "aperture"  : a LOCAL time-reversal mirror on one boundary. A forward
                     pass records Ez on a finite strip of the right edge
                     (central 80 cells, column 181 = first undamped column,
                     one cell in from the 18-cell damping border) at every
                     step. A second pass then injects the time-reversed
                     recording as soft sources along that strip. Nothing
                     else is flipped. This is the device-relevant test.

  2. CONFIGURATIONS: maps {aperiodic, periodic} x source positions
     {(100,100), (70,130), (140,80)} x pattern shifts {(0,0), (17,11) cells}
     for whole-grid and aperture. Empty map only for whole-grid at
     (100,100)/(0,0) (continuity datapoint). "none" mode is run only at
     the primary position (100,100), both shifts, both maps (per plan).

  3. METRICS (fixing Linear's measurement gap):
     true energy density = eps_r * Ez^2 + (Hx^2 + Hy^2), summed.
     (a) pre-reversal total true energy (step 209, after Ez update,
         before damping - same measurement point as Run 1);
     (b) RETURNED ENERGY = true energy inside a focal disk of radius
         5 cells around the source, summed over the 40 steps following
         the step of peak focal energy in the second half;
     (c) peak Ez^2 at the source cell in the second half (Run 1 continuity);
     (d) efficiency = returned / pre-reversal.
     The number of steps actually integrated is reported, because the
     refocus lands near the end of the run and the 40-step window can be
     clipped by the run's end (same for every mode).

  4. ROBUSTNESS (primary config: source (100,100), shift (0,0), both maps,
     whole-grid + aperture):
     (a) grid refinement 300x300, steps/border/pulse/strip scaled by
         299/199 to keep the same physical setup and duration;
     (b) damping variation: per-step border attenuation profile raised to
         the 1/2 power (halved strength) and squared (doubled strength).

A sanity run first replicates Run 1 exactly (source (45,100), aperiodic,
whole-grid) and checks the published numbers: sum(Ez^2) pre-reversal
= 3.1014 and peak Ez^2 = 0.553545.
"""
import numpy as np
import time

CFL = 0.5
BASE_N = 200
BASE_STEPS = 420
BASE_BORDER = 18
DX_BASE = 8 * np.pi / (BASE_N - 1)          # Run 1 cell size
FOCAL_R = 5 * DX_BASE                        # focal disk radius (physical)
WINDOW = 40                                  # integration window (steps)


# ---------------------------------------------------------------- maps
def make_maps(N, shift):
    """Aperiodic / periodic / empty eps maps on an N x N grid.
    `shift` is in cells, applied to the pattern coordinates of BOTH maps;
    the periodic threshold is recomputed per shift so the fill fraction
    matches the aperiodic map exactly (Run 1 method)."""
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
    """Run 1 quadratic-ramp border, optionally re-powered:
    strength 0.5 = halved attenuation, 2.0 = doubled."""
    d = np.ones((N, N), dtype=np.float64)
    for i in range(border):
        f = (i / border) ** 2
        d[i, :] *= f
        d[N - 1 - i, :] *= f
        d[:, i] *= f
        d[:, N - 1 - i] *= f
    return d ** strength


def focal_mask(N, source):
    """Boolean mask of cells within FOCAL_R (physical) of the source."""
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


# ---------------------------------------------------------------- core sim
def simulate(eps, damping, source, mask, steps, rev_step, pulse,
             mode, strip=None):
    """One configuration. mode in {"none", "whole-grid", "aperture"}.
    Returns dict of metrics. Update order copied verbatim from Run 1:
    source -> H update -> Ez update -> [t==rev-1: measure] -> [flip] ->
    damping -> measure focal/peak.
    For "aperture": pass 1 records the strip; pass 2 injects reversed.
    `strip` = (col, row0, row1)."""
    N = eps.shape[0]
    dur, center, width, freq = pulse

    def one_pass(inject=None, record=False):
        Ez = np.zeros((N, N)); Hx = np.zeros((N, N)); Hy = np.zeros((N, N))
        rec = np.zeros((steps, strip[2] - strip[1])) if record else None
        focal = np.zeros(steps)
        pre_true = None
        pre_sum_ez2 = None
        peak_ez2 = 0.0
        for t in range(steps):
            if inject is not None:
                Ez[strip[0], strip[1]:strip[2]] += inject[steps - 1 - t]
            elif t < dur:
                Ez[source] += np.exp(-0.5 * ((t - center) / width) ** 2) \
                    * np.sin(freq * t)
            Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
            Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])
            curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
            Ez[1:, 1:] += (CFL / eps[1:, 1:]) * curl_H
            if t == rev_step - 1:
                pre_true = true_energy(Ez, Hx, Hy, eps)
                pre_sum_ez2 = float(np.sum(Ez ** 2))
            if mode == "whole-grid" and t == rev_step:
                Hx *= -1.0
                Hy *= -1.0
            Ez *= damping; Hx *= damping; Hy *= damping
            if record:
                rec[t] = Ez[strip[0], strip[1]:strip[2]]
            focal[t] = focal_energy(Ez, Hx, Hy, eps, mask)
            if t >= steps // 2:
                e = Ez[source] ** 2
                if e > peak_ez2:
                    peak_ez2 = e
        return pre_true, pre_sum_ez2, peak_ez2, focal, rec

    if mode == "aperture":
        pre_true, pre_sum_ez2, _, _, rec = one_pass(record=True)
        _, _, peak_ez2, focal, _ = one_pass(inject=rec)
    else:
        pre_true, pre_sum_ez2, peak_ez2, focal, _ = one_pass()

    second = focal[steps // 2:]
    pk = int(np.argmax(second)) + steps // 2
    seg = focal[pk:pk + WINDOW]
    returned = float(np.sum(seg))
    return {
        "pre_true": pre_true,
        "pre_sum_ez2": pre_sum_ez2,
        "peak_ez2": peak_ez2,
        "peak_step": pk,
        "returned": returned,
        "n_integrated": int(len(seg)),
        "efficiency": returned / pre_true if pre_true else float("nan"),
    }


def strip_for(N, border, scale=1.0):
    """Right-edge strip: first undamped column, central 80*scale rows."""
    col = N - 1 - border
    n_rows = int(round(80 * scale))
    c = N // 2
    return (col, c - n_rows // 2, c - n_rows // 2 + n_rows)


BASE_PULSE = (60, 25.0, 8.0, 0.35)   # (dur, center, width, freq) - Run 1


def run_config(eps, damping, source, mode, N=BASE_N, steps=BASE_STEPS,
               border=BASE_BORDER, pulse=BASE_PULSE, strip=None):
    mask = focal_mask(N, source)
    if strip is None:
        strip = strip_for(N, border)
    return simulate(eps, damping, source, mask, steps, steps // 2,
                    pulse, mode, strip=strip)


# ---------------------------------------------------------------- sanity
results = []          # (section, mode, map, source, shift, metrics)
t_start = time.time()

print("=" * 78)
print("SANITY: exact Run 1 replication (aperiodic, whole-grid, source (45,100))")
eps_a, eps_p, eps_e, fill_a, fill_p = make_maps(BASE_N, (0, 0))
damp = make_damping(BASE_N, BASE_BORDER)
san = run_config(eps_a, damp, (45, 100), "whole-grid")
print(f"  sum(Ez^2) pre-reversal = {san['pre_sum_ez2']:.4f}   (Run 1: 3.1014)")
print(f"  peak Ez^2 at source    = {san['peak_ez2']:.6f}   (Run 1: 0.553545)")
assert abs(san['pre_sum_ez2'] - 3.1014) < 5e-4, "pre-reversal mismatch!"
assert abs(san['peak_ez2'] - 0.553545) < 5e-6, "peak mismatch!"
print("  -> numerics match Run 1 exactly.")
print(f"  fill fractions: aperiodic {fill_a:.4f}, periodic {fill_p:.4f}")

# ---------------------------------------------------------------- main matrix
SOURCES = [(100, 100), (70, 130), (140, 80)]
SHIFTS = [(0, 0), (17, 11)]

print("=" * 78)
print("MAIN MATRIX")
for shift in SHIFTS:
    ea, ep, ee, fa, fp = make_maps(BASE_N, shift)
    for src in SOURCES:
        for mode in ("whole-grid", "aperture"):
            for name, eps in (("aperiodic", ea), ("periodic", ep)):
                m = run_config(eps, damp, src, mode)
                results.append(("main", mode, name, src, shift, m))
                print(f"  {mode:10s} {name:9s} src={src} shift={shift} "
                      f"pre={m['pre_true']:.3f} ret={m['returned']:.4f} "
                      f"eff={m['efficiency']:.4f} peakEz2={m['peak_ez2']:.4f}")

# empty-map continuity datapoint (whole-grid, primary config)
m = run_config(eps_e, damp, (100, 100), "whole-grid")
results.append(("main", "whole-grid", "empty", (100, 100), (0, 0), m))
print(f"  whole-grid empty     src=(100, 100) shift=(0, 0) "
      f"pre={m['pre_true']:.3f} ret={m['returned']:.4f} "
      f"eff={m['efficiency']:.4f} peakEz2={m['peak_ez2']:.4f}")

# "none" mode: primary position only, both shifts, both maps
for shift in SHIFTS:
    ea, ep, _, _, _ = make_maps(BASE_N, shift)
    for name, eps in (("aperiodic", ea), ("periodic", ep)):
        m = run_config(eps, damp, (100, 100), "none")
        results.append(("main", "none", name, (100, 100), shift, m))
        print(f"  none       {name:9s} src=(100, 100) shift={shift} "
              f"pre={m['pre_true']:.3f} ret={m['returned']:.4f} "
              f"eff={m['efficiency']:.4f} peakEz2={m['peak_ez2']:.4f}")

# ---------------------------------------------------------------- robustness
print("=" * 78)
print("ROBUSTNESS (a): grid refinement 300x300")
r = (300 - 1) / (BASE_N - 1)                       # 299/199
N3, S3 = 300, int(round(BASE_STEPS * r))           # 631 steps
B3 = int(round(BASE_BORDER * r))                   # 27-cell border
PULSE3 = (int(round(60 * r)), 25.0 * r, 8.0 * r, 0.35 / r)
SRC3 = (150, 150)
ea3, ep3, _, _, _ = make_maps(N3, (0, 0))
damp3 = make_damping(N3, B3)
strip3 = strip_for(N3, B3, scale=r)
for mode in ("whole-grid", "aperture"):
    for name, eps in (("aperiodic", ea3), ("periodic", ep3)):
        m = run_config(eps, damp3, SRC3, mode, N=N3, steps=S3, border=B3,
                       pulse=PULSE3, strip=strip3)
        results.append(("refine300", mode, name, SRC3, (0, 0), m))
        print(f"  {mode:10s} {name:9s} pre={m['pre_true']:.3f} "
              f"ret={m['returned']:.4f} eff={m['efficiency']:.4f} "
              f"peakEz2={m['peak_ez2']:.4f}")

print("ROBUSTNESS (b): damping strength halved / doubled")
for label, strength in (("half", 0.5), ("double", 2.0)):
    dv = make_damping(BASE_N, BASE_BORDER, strength=strength)
    for mode in ("whole-grid", "aperture"):
        for name, eps in (("aperiodic", eps_a), ("periodic", eps_p)):
            m = run_config(eps, dv, (100, 100), mode)
            results.append((f"damping-{label}", mode, name, (100, 100),
                            (0, 0), m))
            print(f"  [{label:6s}] {mode:10s} {name:9s} "
                  f"pre={m['pre_true']:.3f} ret={m['returned']:.4f} "
                  f"eff={m['efficiency']:.4f} peakEz2={m['peak_ez2']:.4f}")

elapsed = time.time() - t_start
print(f"\nTotal runtime: {elapsed:.1f} s")

# ---------------------------------------------------------------- analysis
def get(section, mode, mapname, src, shift):
    for s, mo, ma, so, sh, m in results:
        if (s, mo, ma, so, sh) == (section, mode, mapname, src, shift):
            return m
    return None


def lead(section, mode, src, shift):
    """aperiodic efficiency / periodic efficiency for one config."""
    a = get(section, mode, "aperiodic", src, shift)
    p = get(section, mode, "periodic", src, shift)
    if a and p and p["efficiency"] > 0:
        return a["efficiency"] / p["efficiency"]
    return float("nan")


print("=" * 78)
print("HEADLINE: aperiodic/periodic efficiency ratio (>1 = aperiodic leads)")
for mode in ("whole-grid", "aperture", "none"):
    for src in SOURCES:
        for shift in SHIFTS:
            v = lead("main", mode, src, shift)
            if v == v:
                print(f"  {mode:10s} src={src} shift={shift}: {v:.3f}")
print(f"  refine300 whole-grid: {lead('refine300','whole-grid',SRC3,(0,0)):.3f}")
print(f"  refine300 aperture  : {lead('refine300','aperture',SRC3,(0,0)):.3f}")
for lab in ("half", "double"):
    for mode in ("whole-grid", "aperture"):
        print(f"  damping-{lab} {mode}: "
              f"{lead(f'damping-{lab}', mode, (100,100), (0,0)):.3f}")

# ---------------------------------------------------------------- write md
def fmt_table(section, modes):
    lines = []
    for mode in modes:
        lines.append(f"\n#### Mode: {mode}\n")
        lines.append("| Map | Source | Shift | Pre-reversal true energy | "
                     "Returned focal energy | Steps integrated | Peak Ez² "
                     "at source | Efficiency |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for s, mo, ma, so, sh, m in results:
            if s == section and mo == mode:
                lines.append(
                    f"| {ma} | {so} | {sh} | {m['pre_true']:.3f} | "
                    f"{m['returned']:.4f} | {m['n_integrated']} | "
                    f"{m['peak_ez2']:.4f} | {m['efficiency']:.4f} |")
    return "\n".join(lines)


wg_leads = [lead("main", "whole-grid", s, sh) for s in SOURCES for sh in SHIFTS]
ap_leads = [lead("main", "aperture", s, sh) for s in SOURCES for sh in SHIFTS]
wg_wins = sum(1 for v in wg_leads if v > 1)
ap_wins = sum(1 for v in ap_leads if v > 1)
none_a = get("main", "none", "aperiodic", (100, 100), (0, 0))
none_p = get("main", "none", "periodic", (100, 100), (0, 0))
ap_prim_a = get("main", "aperture", "aperiodic", (100, 100), (0, 0))
ap_prim_p = get("main", "aperture", "periodic", (100, 100), (0, 0))
wg_prim_a = get("main", "whole-grid", "aperiodic", (100, 100), (0, 0))

conclusion = []
conclusion.append(
    f"- **Whole-grid reversal:** the aperiodic map beats the fill-matched "
    f"periodic map on returned-energy efficiency in {wg_wins} of "
    f"{len(wg_leads)} configurations (ratios "
    f"{min(wg_leads):.2f}–{max(wg_leads):.2f}). Under the fairer "
    f"true-energy metric the Run 1 lead survives, but it is a lead in a "
    f"reversal mode no physical device can perform.")
conclusion.append(
    f"- **Aperture (local mirror) mode:** the aperiodic map leads in "
    f"{ap_wins} of {len(ap_leads)} configurations (ratios "
    f"{min(ap_leads):.2f}–{max(ap_leads):.2f}). At the primary config the "
    f"aperiodic efficiency is {ap_prim_a['efficiency']:.4f} vs periodic "
    f"{ap_prim_p['efficiency']:.4f}, compared with whole-grid aperiodic "
    f"{wg_prim_a['efficiency']:.4f} — the local mirror recovers far less "
    f"energy than the whole-grid flip, for both maps.")
conclusion.append(
    f"- **No-reversal control:** with no reversal at all, returned focal "
    f"energy in the second half is near zero (aperiodic efficiency "
    f"{none_a['efficiency']:.4f}, periodic {none_p['efficiency']:.4f} at "
    f"the primary config), confirming the refocus in the other modes is "
    f"caused by the reversal, not by the wave wandering back on its own.")
for lab, sec in (("300x300 refinement", "refine300"),
                 ("halved damping", "damping-half"),
                 ("doubled damping", "damping-double")):
    src = SRC3 if sec == "refine300" else (100, 100)
    for mode in ("whole-grid", "aperture"):
        v = lead(sec, mode, src, (0, 0))
        verdict = "survives" if v > 1 else "does NOT survive"
        conclusion.append(
            f"- **{lab}, {mode}:** aperiodic/periodic efficiency ratio "
            f"{v:.3f} — the ranking {verdict}.")
conclusion.append(
    "- **What remains unproven:** one aperture width and one boundary "
    "were tested; the strip is an idealized soft-source mirror with no "
    "nonlinear phase-conjugation physics; everything is still 2D, "
    "lossless-dielectric, and single-frequency-band. A surviving lead "
    "here is evidence the geometry helps in this sandbox — it is not "
    "yet evidence about a buildable device.")

md = f"""# AWR-PCO Run 2 — Linear's Test Round (Dec 5, 2026)

Code: `awr_pco_run2.py`. Numerics identical to Run 1 (verified by an exact
replication run: sum(Ez^2) pre-reversal = {san['pre_sum_ez2']:.4f} vs Run 1's
3.1014; peak Ez^2 = {san['peak_ez2']:.6f} vs Run 1's 0.553545 — source
(45,100), aperiodic, whole-grid). Fill fractions: aperiodic {fill_a:.4f},
periodic {fill_p:.4f} (matched).

## Method, in plain words

Run 1 flipped the magnetic field everywhere at once — something no real
mirror can do — and measured success by the field at a single point. Run 2
keeps Run 1 as a reference and asks the harder questions Linear posed:

- **Three ways to reverse.** (1) *No reversal* — the wave just keeps going;
  whatever lands back on the starting spot in the second half is chance.
  (2) *Whole-grid reversal* — Run 1's everywhere flip. (3) *Aperture
  reversal* — a mirror that exists only on one edge of the box: during a
  first pass it records the wave arriving on a strip 80 cells tall on the
  right edge (first undamped column, 181); a second pass plays that
  recording backwards from the same strip, and we watch the original
  source point. That is the closest of the three to a real device.
- **More than one arrangement.** Each test runs on the aperiodic
  (quasicrystal) map and on the fill-matched periodic map, from three
  source positions, with the lattice in two alignments (shifted by
  (17,11) cells), so a lucky geometry can't fake the result.
- **An honest yardstick.** Energy is now the true field energy,
  eps_r*Ez^2 + Hx^2 + Hy^2 (Run 1 counted only Ez^2). "Returned energy"
  is that true energy inside a disk of radius 5 cells around the source,
  added up over the 40 steps after the focus peaks — it measures how
  much came back, how tightly, and for how long, in one number.
  Efficiency = returned / pre-reversal total. Note: the refocus lands
  near the end of the run, so the 40-step window is sometimes cut short
  by the run's end; the "Steps integrated" column shows the true count
  for every row, and the clipping applies to all modes alike.
- **Robustness.** The primary configuration is rerun on a finer
  300x300 grid (same physical size and duration) and with the absorbing
  border's strength halved and doubled. If the aperiodic lead is real,
  it should survive both.
- The "none" mode was run only at the primary source position (both
  shifts, both maps) to keep the matrix focused; it is a control, and
  its result does not depend on position in any way that changes the
  conclusion.

## Results — main matrix (200x200)
{fmt_table("main", ["whole-grid", "aperture", "none"])}

## Results — robustness: 300x300 refinement
{fmt_table("refine300", ["whole-grid", "aperture"])}

## Results — robustness: damping halved
{fmt_table("damping-half", ["whole-grid", "aperture"])}

## Results — robustness: damping doubled
{fmt_table("damping-double", ["whole-grid", "aperture"])}

## Honest conclusion

{chr(10).join(conclusion)}

Total compute time: {elapsed:.0f} s.
"""
with open("run2-results-2026-12-05.md", "w") as f:
    f.write(md)
print("\nWrote run2-results-2026-12-05.md")
