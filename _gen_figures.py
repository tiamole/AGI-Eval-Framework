"""
COGNEX-5: Publication-quality figures for top-tier ML conference submission.
Generates 5 high-resolution figures telling the full COGNEX-5 story.
"""
import json, os, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.gridspec as gridspec
import matplotlib.patheffects as pe
import numpy as np

# ── Load data ──────────────────────────────────────────────────────────
with open("all_model_data.json", "r") as f:
    models = json.load(f)

OUT = "figures_publication"
os.makedirs(OUT, exist_ok=True)

# ── Styling constants ──────────────────────────────────────────────────
BG       = "#0B0E14"
BG2      = "#111720"
PANEL    = "#161D29"
GRID     = "#1E2738"
TEXT     = "#E6EDF3"
TEXT2    = "#8B949E"
ACCENT   = "#58A6FF"
GREEN    = "#3FB950"
ORANGE   = "#F0883E"
RED      = "#F85149"
PURPLE   = "#BC8CFF"
PINK     = "#F778BA"
TEAL     = "#39D5C9"
YELLOW   = "#E3B341"

FAC_COLORS = {"L": ACCENT, "E": GREEN, "A": ORANGE, "M": PURPLE, "S": PINK}
FAC_NAMES  = {"L": "Learning", "E": "Executive", "A": "Attention", "M": "Metacognition", "S": "Social Cog."}

def short_name(m):
    """Shorten model name for axis labels."""
    n = m.replace("🤖 ", "").replace("\ud83e\udd16 ", "")
    replacements = [
        ("openai/", ""), ("google/", ""), ("anthropic/", ""), ("deepseek-ai/", ""),
        ("qwen/", ""), ("zai/", ""), ("-2026-03-05", ""), ("-2026-03-17", ""),
        ("@20250514", ""), ("@20250929", ""), ("@20251001", ""), ("@20251101", ""),
        ("@20250805", ""), ("@default", ""), ("-instruct-2507", ""), ("-instruct", ""),
        ("-preview", ""), ("-0528", ""),
    ]
    for old, new in replacements:
        n = n.replace(old, new)
    return n.strip()

model_names = [short_name(m["model"]) for m in models]

# ══════════════════════════════════════════════════════════════════════════
# FIGURE 1: Grand Faculty Heatmap — All 30 Models × 5 Faculties + CogNEx
# ══════════════════════════════════════════════════════════════════════════
print("Generating Figure 1: Faculty Heatmap...")

fig1, ax1 = plt.subplots(figsize=(10, 14), dpi=300)
fig1.set_facecolor(BG)
ax1.set_facecolor(BG)

faculties = ["L", "E", "A", "M", "S"]
fac_labels = ["Learning\n& General.", "Executive\nFunction", "Attention\n& WM", "Metacognition\n& Self-Mon.", "Social\nCognition"]

n_models = len(models)
n_facs = len(faculties) + 1  # +1 for CogNEx column

# Build matrix
matrix = np.zeros((n_models, n_facs))
for i, m in enumerate(models):
    for j, f in enumerate(faculties):
        matrix[i, j] = m.get(f, 0)
    matrix[i, 5] = m["cognex"]

# Custom colormap: deep blue -> teal -> green -> yellow
cmap = LinearSegmentedColormap.from_list("cognex",
    [(0.0, "#0B0E14"), (0.15, "#0D2240"), (0.30, "#134B6B"),
     (0.45, "#1A7A6D"), (0.60, "#3FB950"), (0.80, "#E3B341"), (1.0, "#F0883E")])

# Draw cells
cell_h = 0.85
cell_w = 0.85
for i in range(n_models):
    for j in range(n_facs):
        val = matrix[i, j]
        color = cmap(min(val / 0.80, 1.0))  # Scale to 0.80 max for contrast
        rect = FancyBboxPatch((j - cell_w/2, n_models - 1 - i - cell_h/2),
                               cell_w, cell_h, boxstyle="round,pad=0.03",
                               facecolor=color, edgecolor=GRID, linewidth=0.3)
        ax1.add_patch(rect)
        
        # Text color: white for dark cells, dark for bright
        tc = "#000000" if val > 0.45 else TEXT
        fs = 7 if j < 5 else 7.5
        fw = "normal" if j < 5 else "bold"
        label = f"{val:.3f}" if val >= 0.001 else "0"
        ax1.text(j, n_models - 1 - i, label, ha="center", va="center",
                fontsize=fs, color=tc, fontweight=fw, fontfamily="monospace")

# Pass/fail indicators
for i, m in enumerate(models):
    pf = m["pass_fail"]
    color = GREEN if pf == "PASS" else RED
    marker = "●" if pf == "PASS" else "✗"
    ax1.text(n_facs + 0.1, n_models - 1 - i, marker, ha="center", va="center",
            fontsize=8, color=color, fontweight="bold")

# Axes
ax1.set_xlim(-0.6, n_facs + 0.5)
ax1.set_ylim(-0.8, n_models + 0.3)
ax1.set_xticks(range(n_facs))
ax1.set_xticklabels(fac_labels + ["CogNEx\nComposite"], fontsize=8, color=TEXT,
                     fontfamily="sans-serif", fontweight="bold")
ax1.xaxis.set_ticks_position("top")
ax1.xaxis.set_label_position("top")

ax1.set_yticks(range(n_models))
ax1.set_yticklabels(reversed(model_names), fontsize=7, color=TEXT2,
                     fontfamily="monospace", ha="right")

# Rank numbers
for i in range(n_models):
    ax1.text(-0.55, n_models - 1 - i, f"{i+1}", ha="right", va="center",
            fontsize=6.5, color=TEXT2, fontfamily="monospace")

ax1.tick_params(axis="both", length=0, pad=6)
for spine in ax1.spines.values():
    spine.set_visible(False)

# Title
ax1.set_title("COGNEX-5 Leaderboard: Faculty Intelligence Scores across 30 LLMs",
              fontsize=13, color=TEXT, fontweight="bold", pad=28, fontfamily="sans-serif")
ax1.text(n_facs/2, n_models + 0.1,
         "Pass threshold ≥ 0.50 per faculty  |  All 30 models FAIL overall (CogNEx < 0.50)",
         ha="center", va="bottom", fontsize=7.5, color=TEXT2, fontfamily="sans-serif")

# Colorbar
sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 0.80))
sm.set_array([])
cbar_ax = fig1.add_axes([0.88, 0.08, 0.02, 0.25])
cbar = fig1.colorbar(sm, cax=cbar_ax)
cbar.set_label("FIS / CogNEx Score", fontsize=8, color=TEXT2)
cbar.ax.tick_params(labelsize=7, colors=TEXT2)
cbar.outline.set_edgecolor(GRID)
cbar_ax.set_facecolor(BG)

fig1.tight_layout(rect=[0.02, 0.02, 0.86, 0.96])
fig1.savefig(os.path.join(OUT, "fig1_faculty_heatmap.png"), dpi=300,
             facecolor=BG, bbox_inches="tight", pad_inches=0.3)
plt.close(fig1)
print("  → fig1_faculty_heatmap.png")

# ══════════════════════════════════════════════════════════════════════════
# FIGURE 2: CogPrint Radar — Top 6 Models Overlaid
# ══════════════════════════════════════════════════════════════════════════
print("Generating Figure 2: CogPrint Radar...")

fig2, ax2 = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True), dpi=300)
fig2.set_facecolor(BG)
ax2.set_facecolor(BG)

angles = np.linspace(0, 2 * np.pi, 5, endpoint=False).tolist()
angles += angles[:1]  # Close

radar_colors = [ACCENT, GREEN, PURPLE, ORANGE, PINK, TEAL]
radar_models = models[:6]

for idx, m in enumerate(radar_models):
    values = [m.get(f, 0) for f in faculties]
    values += values[:1]
    color = radar_colors[idx]
    ax2.fill(angles, values, alpha=0.08 + 0.02 * idx, color=color)
    ax2.plot(angles, values, linewidth=2.0 - idx * 0.15, color=color, alpha=0.9,
             label=short_name(m["model"]) + f" ({m['cognex']:.3f})")
    for a, v in zip(angles[:-1], values[:-1]):
        ax2.plot(a, v, "o", color=color, markersize=5 - idx * 0.3,
                markeredgecolor=BG, markeredgewidth=0.8)

# Style radar
ax2.set_theta_offset(np.pi / 2)
ax2.set_theta_direction(-1)
ax2.set_thetagrids([a * 180 / np.pi for a in angles[:-1]],
                    ["Learning &\nGeneralisation", "Executive\nFunction",
                     "Attention &\nWorking Memory", "Metacognition &\nSelf-Monitoring",
                     "Social\nCognition"],
                    fontsize=10, color=TEXT, fontweight="bold")

ax2.set_ylim(0, 0.85)
ax2.set_yticks([0.2, 0.4, 0.5, 0.6, 0.8])
ax2.set_yticklabels(["0.2", "0.4", "0.5\n(pass)", "0.6", "0.8"],
                     fontsize=7, color=TEXT2)
ax2.yaxis.grid(True, color=GRID, linewidth=0.5)
ax2.xaxis.grid(True, color=GRID, linewidth=0.8)
ax2.spines["polar"].set_color(GRID)

# Pass threshold ring
theta_ring = np.linspace(0, 2 * np.pi, 100)
ax2.plot(theta_ring, [0.50] * 100, "--", color=RED, alpha=0.5, linewidth=1.5,
         label="Pass threshold (0.50)")

legend = ax2.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=8,
                     frameon=True, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
legend.get_frame().set_alpha(0.9)

ax2.set_title("CogPrint Profiles: Top 6 Models",
              fontsize=14, color=TEXT, fontweight="bold", pad=30, y=1.08)

fig2.savefig(os.path.join(OUT, "fig2_cogprint_radar.png"), dpi=300,
             facecolor=BG, bbox_inches="tight", pad_inches=0.4)
plt.close(fig2)
print("  → fig2_cogprint_radar.png")

# ══════════════════════════════════════════════════════════════════════════
# FIGURE 3: Difficulty Discrimination Curves — Top 8 Models
# ══════════════════════════════════════════════════════════════════════════
print("Generating Figure 3: Difficulty Discrimination...")

fig3, axes3 = plt.subplots(1, 5, figsize=(20, 5), dpi=300, sharey=True)
fig3.set_facecolor(BG)
fig3.suptitle("Difficulty Discrimination Gradient (D1–D5) by Faculty",
              fontsize=14, color=TEXT, fontweight="bold", y=1.02)

diff_colors = [ACCENT, GREEN, PURPLE, ORANGE, PINK, TEAL, YELLOW, RED]
diff_models = models[:8]
x_diff = [1, 2, 3, 4, 5]

for fi, (fac, fac_name) in enumerate(zip(faculties, ["Learning", "Executive", "Attention", "Metacognition", "Social Cognition"])):
    ax = axes3[fi]
    ax.set_facecolor(BG)
    
    for mi, m in enumerate(diff_models):
        diff_key = f"{fac}_diff"
        diff_data = m.get(diff_key, {})
        if diff_data:
            vals = [diff_data.get(str(d), diff_data.get(d, 0)) for d in range(1, 6)]
            ax.plot(x_diff, vals, "-o", color=diff_colors[mi], alpha=0.8,
                   linewidth=1.8, markersize=4, markeredgecolor=BG, markeredgewidth=0.5,
                   label=short_name(m["model"]) if fi == 0 else "")
    
    # Target bands 
    targets = [(0.90, 0.95), (0.70, 0.80), (0.45, 0.60), (0.20, 0.35), (0.05, 0.15)]
    for di, (lo, hi) in enumerate(targets):
        ax.fill_between([di + 0.7, di + 1.3], lo, hi, color=TEXT, alpha=0.04)
    
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(-0.02, 1.15)
    ax.set_xticks(x_diff)
    ax.set_xticklabels(["D1\n(Easy)", "D2", "D3", "D4", "D5\n(Hard)"],
                        fontsize=7, color=TEXT2)
    ax.set_title(fac_name, fontsize=11, color=FAC_COLORS[fac], fontweight="bold", pad=8)
    ax.axhline(0.50, color=RED, alpha=0.3, linewidth=1, linestyle="--")
    ax.grid(axis="y", color=GRID, linewidth=0.4)
    ax.tick_params(colors=TEXT2, labelsize=7)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    
    if fi == 0:
        ax.set_ylabel("Score", fontsize=9, color=TEXT2)

# Legend
handles, labels = axes3[0].get_legend_handles_labels()
fig3.legend(handles, labels, loc="lower center", ncol=4, fontsize=7.5,
            frameon=True, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT,
            bbox_to_anchor=(0.5, -0.08))

fig3.tight_layout(rect=[0, 0.05, 1, 0.98])
fig3.savefig(os.path.join(OUT, "fig3_difficulty_discrimination.png"), dpi=300,
             facecolor=BG, bbox_inches="tight", pad_inches=0.3)
plt.close(fig3)
print("  → fig3_difficulty_discrimination.png")

# ══════════════════════════════════════════════════════════════════════════
# FIGURE 4: Faculty Score Distributions — Violin + Strip
# ══════════════════════════════════════════════════════════════════════════
print("Generating Figure 4: Faculty Distributions...")

fig4, ax4 = plt.subplots(figsize=(12, 7), dpi=300)
fig4.set_facecolor(BG)
ax4.set_facecolor(BG)

fac_data = {}
for f in faculties:
    fac_data[f] = [m.get(f, 0) for m in models]

positions = range(1, 6)
for i, (fac, pos) in enumerate(zip(faculties, positions)):
    vals = np.array(fac_data[fac])
    color = FAC_COLORS[fac]
    
    # Violin
    if np.std(vals) > 0.001:
        vp = ax4.violinplot([vals], positions=[pos], showmeans=False,
                            showmedians=False, showextrema=False, widths=0.7)
        for body in vp["bodies"]:
            body.set_facecolor(color)
            body.set_alpha(0.2)
            body.set_edgecolor(color)
            body.set_linewidth(0.8)
    
    # Individual points (jittered)
    jitter = np.random.default_rng(42).uniform(-0.12, 0.12, len(vals))
    ax4.scatter(pos + jitter, vals, s=25, color=color, alpha=0.7,
               edgecolors=BG, linewidths=0.5, zorder=3)
    
    # Mean + median markers
    mean_v = np.mean(vals)
    med_v = np.median(vals)
    ax4.plot([pos - 0.25, pos + 0.25], [mean_v, mean_v], color=color,
            linewidth=2.5, zorder=4)
    ax4.plot([pos - 0.15, pos + 0.15], [med_v, med_v], color=TEXT,
            linewidth=1.2, linestyle="--", zorder=4, alpha=0.5)
    
    # Stats annotation
    pass_count = sum(1 for v in vals if v >= 0.50)
    ax4.text(pos, max(vals) + 0.04, f"μ={mean_v:.3f}\n{pass_count}/30 pass",
            ha="center", va="bottom", fontsize=7, color=color, fontweight="bold",
            fontfamily="monospace")

# Pass threshold
ax4.axhline(0.50, color=RED, alpha=0.5, linewidth=1.5, linestyle="--", zorder=2)
ax4.text(5.6, 0.50, "Pass ≥ 0.50", va="center", fontsize=8, color=RED,
         fontfamily="sans-serif")

# CogNEx distribution on the right
cognex_vals = np.array([m["cognex"] for m in models])
ax4.boxplot([cognex_vals], positions=[6.5], widths=0.5, patch_artist=True,
            boxprops=dict(facecolor=TEAL, alpha=0.3, edgecolor=TEAL),
            whiskerprops=dict(color=TEAL), capprops=dict(color=TEAL),
            medianprops=dict(color=TEXT, linewidth=1.5),
            flierprops=dict(marker="o", markerfacecolor=TEAL, markersize=4))
ax4.text(6.5, max(cognex_vals) + 0.04, f"μ={np.mean(cognex_vals):.3f}\n0/30 pass",
        ha="center", va="bottom", fontsize=7, color=TEAL, fontweight="bold",
        fontfamily="monospace")

ax4.set_xlim(0.3, 7.2)
ax4.set_ylim(-0.05, 0.95)
ax4.set_xticks(list(positions) + [6.5])
ax4.set_xticklabels(
    [f"{FAC_NAMES[f]}\n({f})" for f in faculties] + ["CogNEx\nComposite"],
    fontsize=9, color=TEXT, fontweight="bold")
ax4.set_ylabel("Score", fontsize=11, color=TEXT2)
ax4.grid(axis="y", color=GRID, linewidth=0.4)
ax4.tick_params(colors=TEXT2, labelsize=8)
for spine in ax4.spines.values():
    spine.set_color(GRID)

ax4.set_title("Faculty Score Distributions Across 30 LLMs",
              fontsize=14, color=TEXT, fontweight="bold", pad=15)

fig4.tight_layout()
fig4.savefig(os.path.join(OUT, "fig4_faculty_distributions.png"), dpi=300,
             facecolor=BG, bbox_inches="tight", pad_inches=0.3)
plt.close(fig4)
print("  → fig4_faculty_distributions.png")

# ══════════════════════════════════════════════════════════════════════════
# FIGURE 5: HCSA Architecture + Cognitive Balance Scatter (combo figure)
# ══════════════════════════════════════════════════════════════════════════
print("Generating Figure 5: HCSA Architecture + Balance Scatter...")

fig5 = plt.figure(figsize=(18, 9), dpi=300)
fig5.set_facecolor(BG)
gs = gridspec.GridSpec(1, 2, width_ratios=[1.1, 1], wspace=0.08)

# ── LEFT: HCSA Architecture Diagram ──
ax5a = fig5.add_subplot(gs[0])
ax5a.set_facecolor(BG)
ax5a.set_xlim(0, 100)
ax5a.set_ylim(0, 100)
ax5a.axis("off")

# Title
ax5a.text(50, 97, "Hierarchical Cognitive Scoring Architecture (HCSA)",
          ha="center", va="top", fontsize=12, color=TEXT, fontweight="bold")

# Levels (bottom to top)
levels = [
    (15, "Level 1: Item Scores", "s_item = s_base · (1 + β_conf + β_robust + β_proc)", "#134B6B", 12),
    (30, "Level 2: Task Family Scores", "S_task = s̄_item · (1 + γ_consistency + γ_transfer)", "#1A6B5A", 12),
    (48, "Level 3: Faculty Intelligence (FIS)", "FIS_f = Σ w_t · S_task / Σ w_t · (1 + δ_breadth)", GREEN, 10),
    (66, "Level 4: CogPrint", "F⃗ = (L, E, A, M, S)", PURPLE, 10),
    (82, "Level 5: CogNEx Composite", "0.35·F̄ + 0.35·X̄ + 0.15·GCI + 0.10·CRI + 0.05·R", ORANGE, 8),
]

for y, title, formula, color, fw in levels:
    # Box
    rect = FancyBboxPatch((5, y - 6), 90, 14, boxstyle="round,pad=0.8",
                           facecolor=color, alpha=0.15, edgecolor=color,
                           linewidth=1.5)
    ax5a.add_patch(rect)
    ax5a.text(50, y + 3, title, ha="center", va="center",
             fontsize=10, color=TEXT, fontweight="bold")
    ax5a.text(50, y - 2.5, formula, ha="center", va="center",
             fontsize=fw, color=color, fontfamily="monospace", style="italic",
             path_effects=[pe.withStroke(linewidth=0.5, foreground=BG)])

# Arrows between levels
for i in range(len(levels) - 1):
    y_bot = levels[i][0] + 8
    y_top = levels[i + 1][0] - 6
    ax5a.annotate("", xy=(50, y_top), xytext=(50, y_bot),
                  arrowprops=dict(arrowstyle="-|>", color=TEXT2, lw=1.2,
                                  connectionstyle="arc3,rad=0"))

# Side annotations
side_notes = [
    (15, "1,500 items\n8 rubric types", "right"),
    (30, "15 task families\n5 per faculty", "right"),
    (48, "IRT-weighted\nBreadth modifier", "left"),
    (66, "5-D cognitive\nprofile vector", "left"),
    (82, "Single scalar\n0.0 – 1.0", "right"),
]
for y, note, side in side_notes:
    x = 98 if side == "right" else 2
    ha = "right" if side == "right" else "left"
    ax5a.text(x, y, note, ha=ha, va="center", fontsize=6.5, color=TEXT2,
             fontfamily="monospace", style="italic")

# Bottom info bar
ax5a.text(50, 3, "Items → Tasks → Faculties → CogPrint → CogNEx",
          ha="center", va="center", fontsize=8, color=ACCENT,
          fontweight="bold", fontfamily="monospace")

# ── RIGHT: Cognitive Balance vs CogNEx Scatter ──
ax5b = fig5.add_subplot(gs[1])
ax5b.set_facecolor(BG)

for i, m in enumerate(models):
    fac_scores = [m.get(f, 0) for f in faculties]
    max_s = max(fac_scores) if max(fac_scores) > 0 else 1
    min_s = min(fac_scores)
    cbi = min_s / max_s if max_s > 0 else 0
    cognex = m["cognex"]
    
    # Color by model family
    name = m["model"].lower()
    if "openai" in name or "gpt" in name:
        color, marker = GREEN, "o"
    elif "google" in name or "gemini" in name or "gemma" in name:
        color, marker = ACCENT, "s"
    elif "anthropic" in name or "claude" in name:
        color, marker = PURPLE, "D"
    elif "deepseek" in name:
        color, marker = ORANGE, "^"
    elif "qwen" in name:
        color, marker = PINK, "v"
    else:
        color, marker = YELLOW, "P"
    
    ax5b.scatter(cbi, cognex, s=80, c=color, marker=marker, alpha=0.85,
                edgecolors=BG, linewidths=0.8, zorder=3)
    
    # Label top models
    if cognex > 0.28 or cbi > 0.06:
        ax5b.annotate(short_name(m["model"]), (cbi, cognex),
                      textcoords="offset points", xytext=(6, 4),
                      fontsize=5.5, color=TEXT2, fontfamily="monospace")

# Quadrant labels
ax5b.axhline(0.50, color=RED, alpha=0.3, linewidth=1, linestyle="--")
ax5b.axvline(0.50, color=RED, alpha=0.3, linewidth=1, linestyle="--")

ax5b.text(0.75, 0.52, "Balanced +\nHigh CogNEx", ha="center", fontsize=7,
          color=GREEN, alpha=0.5, fontweight="bold")
ax5b.text(0.02, 0.52, "Imbalanced +\nHigh CogNEx", ha="left", fontsize=7,
          color=ORANGE, alpha=0.5, fontweight="bold")
ax5b.text(0.02, 0.15, "Imbalanced +\nLow CogNEx", ha="left", fontsize=7,
          color=RED, alpha=0.4, fontweight="bold")

# "All models cluster here" annotation
ax5b.annotate("All 30 models\ncluster here →\nImbalanced & below threshold",
              xy=(0.04, 0.25), xytext=(0.35, 0.14),
              fontsize=8, color=TEXT, fontweight="bold",
              arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.5),
              bbox=dict(boxstyle="round,pad=0.4", facecolor=PANEL, edgecolor=ACCENT, alpha=0.8))

ax5b.set_xlim(-0.01, 1.0)
ax5b.set_ylim(0.12, 0.58)
ax5b.set_xlabel("Cognitive Balance Index (CBI = min FIS / max FIS)", fontsize=10,
                color=TEXT2, labelpad=8)
ax5b.set_ylabel("CogNEx Composite Score", fontsize=10, color=TEXT2, labelpad=8)
ax5b.set_title("Cognitive Balance vs. Overall Performance",
               fontsize=12, color=TEXT, fontweight="bold", pad=12)

# Legend for model families
family_handles = [
    mpatches.Patch(color=GREEN, label="OpenAI"),
    mpatches.Patch(color=ACCENT, label="Google"),
    mpatches.Patch(color=PURPLE, label="Anthropic"),
    mpatches.Patch(color=ORANGE, label="DeepSeek"),
    mpatches.Patch(color=PINK, label="Qwen"),
    mpatches.Patch(color=YELLOW, label="Other"),
]
leg = ax5b.legend(handles=family_handles, loc="upper right", fontsize=7,
                   frameon=True, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)

ax5b.grid(True, color=GRID, linewidth=0.4)
ax5b.tick_params(colors=TEXT2, labelsize=8)
for spine in ax5b.spines.values():
    spine.set_color(GRID)

fig5.savefig(os.path.join(OUT, "fig5_hcsa_and_balance.png"), dpi=300,
             facecolor=BG, bbox_inches="tight", pad_inches=0.3)
plt.close(fig5)
print("  → fig5_hcsa_and_balance.png")

print(f"\n✓ All 5 figures saved to {OUT}/")
