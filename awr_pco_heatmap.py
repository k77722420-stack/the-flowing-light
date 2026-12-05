"""
AWR-PCO heatmap animation.
Runs the SAME simulation as awr_pco_sim.py (identical physics, grid, source,
reversal step, damping) and renders an animated heatmap of the Ez field:
pulse injection -> spread through the aperiodic lattice -> H-field reversal
at step 210 -> reconvergence at the source point.
Output: awr-pco-heatmap.mp4
"""
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# --- Identical simulation parameters to awr_pco_sim.py ---
NX, NY = 200, 200
STEPS = 420
REVERSAL_STEP = 210
CFL = 0.5

SAMPLE_EVERY = 4          # one frame every 4 steps -> 105 frames
FPS = 10                  # 105 frames / 10 fps = 10.5 s
SCALE = 4                 # 200x200 field -> 800x800 image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "awr-pco-heatmap.mp4")
FRAMES_DIR = "/tmp/awr_frames"
os.makedirs(FRAMES_DIR, exist_ok=True)

Ez = np.zeros((NX, NY), dtype=np.float64)
Hx = np.zeros((NX, NY), dtype=np.float64)
Hy = np.zeros((NX, NY), dtype=np.float64)

x = np.linspace(-4 * np.pi, 4 * np.pi, NX)
y = np.linspace(-4 * np.pi, 4 * np.pi, NY)
X, Y = np.meshgrid(x, y, indexing='ij')

aperiodic_pattern = sum(
    np.cos(np.cos(theta) * X + np.sin(theta) * Y)
    for theta in [k * 2 * np.pi / 5 for k in range(5)]
)
eps_r = 1.0 + 0.35 * (aperiodic_pattern > 1.2).astype(np.float64)

damping = np.ones((NX, NY), dtype=np.float64)
border = 18
for i in range(border):
    factor = (i / border) ** 2
    damping[i, :] *= factor
    damping[NX - 1 - i, :] *= factor
    damping[:, i] *= factor
    damping[:, NY - 1 - i] *= factor

source_pos = (45, NY // 2)

# --- Run the simulation, storing sampled frames ---
frames = []          # (step, Ez copy)
peak_focus_energy = 0.0
for t in range(STEPS):
    if t < 60:
        pulse = np.exp(-0.5 * ((t - 25) / 8.0) ** 2) * np.sin(0.35 * t)
        Ez[source_pos] += pulse

    Hx[:, :-1] -= CFL * (Ez[:, 1:] - Ez[:, :-1])
    Hy[:-1, :] += CFL * (Ez[1:, :] - Ez[:-1, :])

    curl_H = (Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])
    Ez[1:, 1:] += (CFL / eps_r[1:, 1:]) * curl_H

    if t == REVERSAL_STEP:
        Hx *= -1.0
        Hy *= -1.0

    Ez *= damping
    Hx *= damping
    Hy *= damping

    if t > REVERSAL_STEP:
        local_energy = Ez[source_pos] ** 2
        if local_energy > peak_focus_energy:
            peak_focus_energy = local_energy

    if t % SAMPLE_EVERY == 0:
        frames.append((t, Ez.copy()))

print(f"Simulation done. Peak reconverged energy at origin: {peak_focus_energy:.6f}")
print(f"Frames captured: {len(frames)}")

# --- Colormap: black center, cyan positive, magenta negative (diverging) ---
def build_lut():
    lut = np.zeros((256, 3), dtype=np.uint8)
    for i in range(256):
        v = (i - 128) / 128.0  # -1 .. ~1
        if v >= 0:
            lut[i] = [0, int(229 * v), int(255 * v)]          # black -> cyan
        else:
            lut[i] = [int(255 * -v), 0, int(166 * -v)]        # black -> magenta
    return lut

LUT = build_lut()
VMAX = max(float(np.max(np.abs(f))) for _, f in frames)
print(f"Global |Ez| max across frames: {VMAX:.4f}")

try:
    font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
except Exception:
    font_big = ImageFont.load_default()
    font_small = ImageFont.load_default()

def phase_label(t):
    if t < 60:
        return "PHASE 1 - PULSE INJECTION"
    if t < REVERSAL_STEP:
        return "PHASE 2 - DISPERSION THROUGH APERIODIC LATTICE"
    if t == REVERSAL_STEP:
        return "STEP 210 - PHASE CONJUGATION: H -> -H (POYNTING VECTOR REVERSED)"
    return "PHASE 3 - COHERENT REFOCUSING AT SOURCE"

for idx, (t, field) in enumerate(frames):
    norm = np.clip(field / VMAX, -1.0, 1.0)
    idxmap = ((norm + 1.0) * 127.5).astype(np.uint8)
    rgb = LUT[idxmap]                                   # (NX, NY, 3)
    img = Image.fromarray(np.transpose(rgb, (1, 0, 2)), mode="RGB")
    img = img.resize((NX * SCALE, NY * SCALE), Image.BILINEAR)
    draw = ImageDraw.Draw(img)
    # source marker (x = row index 45, y = col index 100 -> image coords)
    sx, sy = source_pos[0] * SCALE, source_pos[1] * SCALE
    r = 9
    draw.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 255, 255), width=3)
    draw.line([sx - r - 5, sy, sx + r + 5, sy], fill=(255, 255, 255), width=2)
    draw.line([sx, sy - r - 5, sx, sy + r + 5], fill=(255, 255, 255), width=2)
    title_color = (255, 60, 60) if t == REVERSAL_STEP else (255, 255, 255)
    if REVERSAL_STEP <= t < REVERSAL_STEP + 40 and t != REVERSAL_STEP:
        title_color = (255, 160, 60)
    draw.rectangle([0, 0, NX * SCALE, 74], fill=(0, 0, 0))
    draw.text((14, 8), f"AWR-PCO  |  Ez field  |  step {t} / {STEPS}", fill=(255, 255, 255), font=font_big)
    draw.text((14, 42), phase_label(t), fill=title_color, font=font_small)
    draw.text((14, NY * SCALE - 30), "white ring = source / reconvergence point   cyan = +Ez   magenta = -Ez",
              fill=(200, 200, 200), font=font_small)
    img.save(os.path.join(FRAMES_DIR, f"frame_{idx:03d}.png"))

print(f"Rendered {len(frames)} PNG frames to {FRAMES_DIR}")

subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-framerate", str(FPS),
    "-i", os.path.join(FRAMES_DIR, "frame_%03d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
    OUT,
], check=True)
print(f"Wrote {OUT}")
