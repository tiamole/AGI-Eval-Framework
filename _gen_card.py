"""Generate COGNEX-5 card/thumbnail image (560x280) for ML conference publication."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

fig, ax = plt.subplots(figsize=(5.6, 2.8), dpi=100)
fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
fig.set_facecolor("#0D1117")
ax.set_xlim(0, 560)
ax.set_ylim(0, 280)
ax.set_aspect("equal")
ax.axis("off")

# --- Background gradient via filled rectangles ---
for i in range(280):
    t = i / 280
    r = 0.051 * (1 - t) + 0.027 * t
    g = 0.067 * (1 - t) + 0.043 * t
    b = 0.090 * (1 - t) + 0.067 * t
    ax.axhspan(i, i + 1, color=(r, g, b), zorder=0)

# --- Subtle grid lines ---
for x in range(0, 561, 40):
    ax.axvline(x, color="#ffffff", alpha=0.03, linewidth=0.5, zorder=1)
for y in range(0, 281, 40):
    ax.axhline(y, color="#ffffff", alpha=0.03, linewidth=0.5, zorder=1)

# --- Radar chart (CogPrint) in the left area ---
center_x, center_y = 115, 145
radius = 68
n_faculties = 5
angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n_faculties, endpoint=False)
faculty_labels = ["L", "E", "A", "M", "S"]
faculty_colors = ["#58A6FF", "#3FB950", "#F0883E", "#BC8CFF", "#F778BA"]

# Draw radar background rings
for r_frac in [0.25, 0.5, 0.75, 1.0]:
    ring_pts = []
    for a in np.linspace(0, 2 * np.pi, 60):
        rx = center_x + radius * r_frac * np.cos(a)
        ry = center_y + radius * r_frac * np.sin(a)
        ring_pts.append((rx, ry))
    ring_pts.append(ring_pts[0])
    xs, ys = zip(*ring_pts)
    ax.plot(xs, ys, color="#30363D", linewidth=0.6, zorder=2)

# Draw radar axes
for i, a in enumerate(angles):
    ex = center_x + radius * 1.12 * np.cos(a)
    ey = center_y + radius * 1.12 * np.sin(a)
    ax.plot([center_x, center_x + radius * np.cos(a)],
            [center_y, center_y + radius * np.sin(a)],
            color="#30363D", linewidth=0.8, zorder=2)
    ax.text(ex, ey, faculty_labels[i], fontsize=7.5, fontweight="bold",
            color=faculty_colors[i], ha="center", va="center", zorder=5,
            fontfamily="monospace")

# Plot a representative CogPrint (top model: GPT-5.4 Mini)
scores_top = [0.010, 0.563, 0.646, 0.525, 0.385]
pts = []
for i, (a, s) in enumerate(zip(angles, scores_top)):
    px = center_x + radius * s * np.cos(a)
    py = center_y + radius * s * np.sin(a)
    pts.append((px, py))
pts.append(pts[0])
xs, ys = zip(*pts)
ax.fill(xs, ys, color="#58A6FF", alpha=0.15, zorder=3)
ax.plot(xs, ys, color="#58A6FF", linewidth=1.5, alpha=0.8, zorder=3)
for i, (px, py) in enumerate(pts[:-1]):
    ax.plot(px, py, "o", color=faculty_colors[i], markersize=4, zorder=4,
            markeredgecolor="#0D1117", markeredgewidth=0.5)

# Second CogPrint overlay (Gemini 2.5 Flash)
scores_2 = [0.004, 0.546, 0.424, 0.739, 0.291]
pts2 = []
for i, (a, s) in enumerate(zip(angles, scores_2)):
    px = center_x + radius * s * np.cos(a)
    py = center_y + radius * s * np.sin(a)
    pts2.append((px, py))
pts2.append(pts2[0])
xs2, ys2 = zip(*pts2)
ax.fill(xs2, ys2, color="#BC8CFF", alpha=0.10, zorder=3)
ax.plot(xs2, ys2, color="#BC8CFF", linewidth=1.2, alpha=0.6, zorder=3,
        linestyle="--")

# --- Title block (right side) ---
import matplotlib.patheffects as pe
ax.text(280, 222, "COGNEX-5", fontsize=26, fontweight="bold",
        color="#F0F6FC", ha="left", va="bottom", zorder=5,
        fontfamily="sans-serif",
        path_effects=[pe.withStroke(linewidth=1, foreground="#58A6FF")])

ax.text(280, 198, "Cognitive Orchestra for Nexus Evaluation",
        fontsize=9.5, color="#8B949E", ha="left", va="bottom", zorder=5,
        fontfamily="sans-serif")

ax.text(280, 182, "across Five Faculties",
        fontsize=9.5, color="#8B949E", ha="left", va="bottom", zorder=5,
        fontfamily="sans-serif")

# --- Separator line ---
ax.plot([280, 540], [168, 168], color="#21262D", linewidth=1.5, zorder=4)

# --- Stats badges ---
badge_y = 145
badges = [
    ("1,500", "Items"),
    ("15", "Task Families"),
    ("5", "Faculties"),
]
badge_x_start = 280
badge_spacing = 90

for i, (val, label) in enumerate(badges):
    bx = badge_x_start + i * badge_spacing
    # Badge background
    rect = FancyBboxPatch((bx - 2, badge_y - 12), 78, 28,
                           boxstyle="round,pad=3", facecolor="#161B22",
                           edgecolor="#30363D", linewidth=0.8, zorder=4)
    ax.add_patch(rect)
    ax.text(bx + 37, badge_y + 7, val, fontsize=11, fontweight="bold",
            color="#58A6FF", ha="center", va="center", zorder=5,
            fontfamily="monospace")
    ax.text(bx + 37, badge_y - 5, label, fontsize=6, color="#8B949E",
            ha="center", va="center", zorder=5, fontfamily="sans-serif")

# --- Score bar visualization ---
bar_y = 98
ax.text(280, bar_y + 18, "Top CogNEx Scores (29 models, 0/29 pass)", fontsize=6.5,
        color="#8B949E", ha="left", va="bottom", zorder=5, fontfamily="sans-serif")

models = [
    ("GPT-5.4 Mini", 0.299, "#3FB950"),
    ("Gemini 2.5 Flash", 0.290, "#58A6FF"),
    ("GPT-OSS-20B", 0.289, "#3FB950"),
    ("GPT-OSS-120B", 0.283, "#3FB950"),
    ("Gemini 3.1 FL", 0.264, "#58A6FF"),
]

for i, (name, score, color) in enumerate(models):
    by = bar_y - i * 16
    bar_width = score * 260 / 0.5  # scale to 0.5 max
    rect = FancyBboxPatch((280, by - 5), bar_width, 10,
                           boxstyle="round,pad=1.5", facecolor=color,
                           alpha=0.35, edgecolor="none", zorder=4)
    ax.add_patch(rect)
    ax.text(283, by, f"{name}", fontsize=5.5, color="#F0F6FC",
            ha="left", va="center", zorder=5, fontfamily="sans-serif")
    ax.text(280 + bar_width - 3, by, f"{score:.3f}", fontsize=5.5,
            color="#F0F6FC", ha="right", va="center", zorder=5,
            fontfamily="monospace", fontweight="bold")

# Pass threshold line
threshold_x = 280 + 0.5 * 260 / 0.5
ax.axvline(threshold_x, ymin=(bar_y - 70) / 280, ymax=(bar_y + 8) / 280,
           color="#F85149", linewidth=1, linestyle="--", alpha=0.6, zorder=4)
ax.text(threshold_x, bar_y - 72, "Pass ≥ 0.50", fontsize=5, color="#F85149",
        ha="center", va="top", zorder=5, fontfamily="sans-serif")

# --- Bottom banner ---
banner = FancyBboxPatch((0, 0), 560, 32, boxstyle="square,pad=0",
                         facecolor="#161B22", edgecolor="none", zorder=6)
ax.add_patch(banner)
ax.plot([0, 560], [32, 32], color="#21262D", linewidth=1, zorder=7)

ax.text(15, 16, "Kaggle × Google DeepMind  |  AGI Cognitive Abilities Benchmark",
        fontsize=7, color="#8B949E", ha="left", va="center", zorder=8,
        fontfamily="sans-serif")

ax.text(545, 16, "2026", fontsize=7, color="#58A6FF", fontweight="bold",
        ha="right", va="center", zorder=8, fontfamily="monospace")

# --- Top accent line ---
ax.plot([0, 560], [279, 279], color="#58A6FF", linewidth=2, zorder=7)

# --- Save ---
outpath = r"c:\Users\17067\OneDrive - University of Georgia\Documents\AAA Projects Folder\AGI Eval Framework\COGNEX-5_Card.png"
fig.savefig(outpath, dpi=100, pad_inches=0,
            facecolor=fig.get_facecolor())
plt.close()
print(f"Saved: {outpath}")

# Verify dimensions
from PIL import Image
img = Image.open(outpath)
print(f"Dimensions: {img.size}")
if img.size != (560, 280):
    img_resized = img.resize((560, 280), Image.LANCZOS)
    img_resized.save(outpath)
    print(f"Resized to 560x280")
