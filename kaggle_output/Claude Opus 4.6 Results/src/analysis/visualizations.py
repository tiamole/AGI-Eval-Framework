"""
COGNEX-5 Visualization Module
================================
Publication-quality matplotlib figures for discriminatory power analysis.

Generates:
  1. Difficulty curves (success rate by D-level per model tier)
  2. Discrimination scatter (a_i vs p_i, colored by faculty)
  3. Item Characteristic Curves (ICC) overlay
  4. CogPrint radar chart (faculty scores per model)
  5. Faculty reliability heatmap
  6. Difficulty distribution histogram
  7. Model separation bar chart
"""

from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

from src.analysis.model_simulator import _model_color, MODEL_FAMILY_MAP

# Consistent style
plt.rcParams.update({
    "figure.dpi": 150,
    "figure.figsize": (10, 6),
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
})

FACULTY_COLORS = {
    "learning": "#2196F3",
    "executive": "#4CAF50",
    "attention": "#FF9800",
    "metacognition": "#9C27B0",
    "social_cognition": "#F44336",
}

MODEL_MARKERS = ["o", "s", "^", "D", "P", "X", "v", "<", ">", "h"]
# Fallback palette for unnamed/tier models
_TIER_COLORS = ["#B0BEC5", "#78909C", "#546E7A", "#37474F", "#263238"]


def _resolve_color(model_name: str, idx: int) -> str:
    """Return family-based colour for named models, fallback palette for tiers."""
    if model_name in MODEL_FAMILY_MAP:
        return _model_color(model_name)
    return _TIER_COLORS[idx % len(_TIER_COLORS)]


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


# ── 1. Difficulty curves ─────────────────────────────────────────────────

def plot_difficulty_curves(
    curves: dict[str, dict[int, float]],
    output_dir: Path,
) -> Path:
    """Success rate per difficulty level, one line per model tier."""
    fig, ax = plt.subplots(figsize=(9, 6))

    # Target bands (spec §7.2)
    targets = {1: (0.90, 0.95), 2: (0.70, 0.80), 3: (0.45, 0.60),
               4: (0.20, 0.35), 5: (0.05, 0.15)}

    diff_levels = sorted(targets.keys())
    lo_band = [targets[d][0] for d in diff_levels]
    hi_band = [targets[d][1] for d in diff_levels]
    ax.fill_between(diff_levels, lo_band, hi_band, alpha=0.15, color="green",
                    label="Spec target (frontier)")

    for idx, (model_name, per_diff) in enumerate(curves.items()):
        ys = [per_diff.get(d, 0) for d in diff_levels]
        color = _resolve_color(model_name, idx)
        ax.plot(diff_levels, ys,
                marker=MODEL_MARKERS[idx % len(MODEL_MARKERS)],
                color=color,
                linewidth=2, markersize=8, label=model_name)

    ax.set_xlabel("Difficulty Level")
    ax.set_ylabel("Success Rate")
    ax.set_title("Difficulty Curves by Model Tier")
    ax.set_xticks(diff_levels)
    ax.set_xticklabels([f"D{d}" for d in diff_levels])
    ax.set_ylim(-0.02, 1.02)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(axis="y", alpha=0.3)

    out = _ensure_dir(output_dir) / "difficulty_curves.png"
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


# ── 2. Discrimination scatter ────────────────────────────────────────────

def plot_discrimination_scatter(
    irt_params: list,  # list of IRTParams
    faculties: list[str],
    output_dir: Path,
) -> Path:
    """Scatter of item discrimination (a) vs proportion correct (p)."""
    fig, ax = plt.subplots(figsize=(10, 6))

    # Build per-faculty groups
    faculty_of = {}
    for i, param in enumerate(irt_params):
        fac = faculties[i] if i < len(faculties) else "unknown"
        faculty_of.setdefault(fac, ([], []))
        faculty_of[fac][0].append(param.p)
        faculty_of[fac][1].append(param.a)

    for fac, (ps, ais) in faculty_of.items():
        color = FACULTY_COLORS.get(fac, "#888888")
        ax.scatter(ps, ais, c=color, label=fac, alpha=0.6, s=30, edgecolors="white",
                   linewidth=0.4)

    # Threshold lines
    ax.axhline(0.5, color="red", linestyle="--", linewidth=1, alpha=0.6,
               label="a=0.5 threshold")

    ax.set_xlabel("Proportion Correct (p)")
    ax.set_ylabel("Discrimination (a)")
    ax.set_title("Item Discrimination vs Difficulty")
    ax.legend(fontsize=9, loc="upper left")
    ax.grid(alpha=0.3)

    out = _ensure_dir(output_dir) / "discrimination_scatter.png"
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


# ── 3. Item Characteristic Curves (ICC) ──────────────────────────────────

def plot_icc(
    irt_params: list,  # list of IRTParams — sample
    faculties: list[str],
    output_dir: Path,
    n_sample: int = 30,
) -> Path:
    """Plot ICC curves for a sample of items."""
    fig, ax = plt.subplots(figsize=(10, 6))
    theta = np.linspace(-3, 3, 200)

    # Sample items evenly across faculties
    import random
    rng = random.Random(99)
    sampled = rng.sample(range(len(irt_params)), min(n_sample, len(irt_params)))

    for idx in sampled:
        param = irt_params[idx]
        fac = faculties[idx] if idx < len(faculties) else "unknown"
        color = FACULTY_COLORS.get(fac, "#888888")
        # 3PL: P(theta) = c + (1 - c) / (1 + exp(-a * (theta - b)))
        p_theta = param.c + (1 - param.c) / (1 + np.exp(-param.a * (theta - param.b)))
        ax.plot(theta, p_theta, color=color, alpha=0.4, linewidth=1)

    # Legend entries
    for fac, color in FACULTY_COLORS.items():
        ax.plot([], [], color=color, linewidth=2, label=fac)

    ax.set_xlabel("Model Ability (theta)")
    ax.set_ylabel("P(correct)")
    ax.set_title(f"Item Characteristic Curves (n={len(sampled)} sampled)")
    ax.set_ylim(-0.02, 1.02)
    ax.legend(fontsize=9, loc="lower right")
    ax.grid(alpha=0.3)

    out = _ensure_dir(output_dir) / "icc_curves.png"
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


# ── 4. CogPrint radar chart ─────────────────────────────────────────────

def plot_cogprint_radar(
    model_faculty_scores: dict[str, dict[str, float]],
    output_dir: Path,
) -> Path:
    """Radar / spider chart of faculty scores per model tier."""
    faculties = sorted(FACULTY_COLORS.keys())
    n_fac = len(faculties)
    angles = np.linspace(0, 2 * np.pi, n_fac, endpoint=False).tolist()
    angles += angles[:1]  # close the polygon

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

    for idx, (model_name, fscores) in enumerate(model_faculty_scores.items()):
        values = [fscores.get(f, 0) for f in faculties]
        values += values[:1]
        color = _resolve_color(model_name, idx)
        ax.plot(angles, values, color=color, linewidth=2, label=model_name,
                marker=MODEL_MARKERS[idx % len(MODEL_MARKERS)], markersize=5)
        ax.fill(angles, values, color=color, alpha=0.05)

    ax.set_xticks(angles[:-1])
    labels = [f.replace("_", "\n") for f in faculties]
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylim(0, 1)
    ax.set_title("CogPrint: Faculty Scores by Model", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=9)

    out = _ensure_dir(output_dir) / "cogprint_radar.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


# ── 5. Faculty reliability heatmap ───────────────────────────────────────

def plot_reliability_heatmap(
    task_family_metrics: dict[str, dict[str, Any]],
    output_dir: Path,
) -> Path:
    """Heatmap of Cronbach's alpha and point-biserial by task family."""
    families = sorted(task_family_metrics.keys())
    labels = [f.replace("TF-", "") for f in families]
    alphas = [task_family_metrics[f]["cronbach_alpha"] for f in families]
    rpbs = [task_family_metrics[f]["mean_rpb"] for f in families]
    discs = [task_family_metrics[f]["mean_discrimination"] for f in families]

    data = np.array([alphas, rpbs, discs])
    row_labels = ["Cronbach alpha", "Mean r_pb", "Mean a"]

    fig, ax = plt.subplots(figsize=(14, 4))
    im = ax.imshow(data, aspect="auto", cmap="RdYlGn", vmin=0, vmax=1)

    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels)

    # Annotate cells
    for i in range(len(row_labels)):
        for j in range(len(labels)):
            val = data[i, j]
            color = "white" if val < 0.4 else "black"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    fontsize=8, color=color)

    ax.set_title("Task Family Reliability & Discrimination Metrics")
    fig.colorbar(im, ax=ax, shrink=0.8)

    out = _ensure_dir(output_dir) / "reliability_heatmap.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


# ── 6. Difficulty distribution histogram ─────────────────────────────────

def plot_difficulty_distribution(
    irt_params: list,  # list of IRTParams
    faculties: list[str],
    output_dir: Path,
) -> Path:
    """Stacked histogram of item b (difficulty) parameters by faculty."""
    fig, ax = plt.subplots(figsize=(10, 5))

    faculty_bs: dict[str, list[float]] = {}
    for i, param in enumerate(irt_params):
        fac = faculties[i] if i < len(faculties) else "unknown"
        faculty_bs.setdefault(fac, []).append(param.b)

    fac_list = sorted(faculty_bs.keys())
    data = [faculty_bs[f] for f in fac_list]
    colors = [FACULTY_COLORS.get(f, "#888888") for f in fac_list]

    # Manual stacking via np.histogram + ax.bar (robust across matplotlib versions)
    all_b = [b for bs in data for b in bs]
    if all_b:
        bins = np.linspace(min(all_b), max(all_b), 21)
    else:
        bins = np.linspace(-2, 2, 21)
    bin_w = np.diff(bins)
    centres = (bins[:-1] + bins[1:]) / 2
    bottom = np.zeros(len(bins) - 1)
    for fac, bs, color in zip(fac_list, data, colors):
        if not bs:
            continue
        counts, _ = np.histogram(bs, bins=bins)
        ax.bar(centres, counts, width=bin_w * 0.92, bottom=bottom,
               color=color, label=fac, edgecolor="white",
               linewidth=0.5, alpha=0.85)
        bottom += counts

    ax.set_xlabel("Difficulty Parameter (b)")
    ax.set_ylabel("Number of Items")
    ax.set_title("Item Difficulty Distribution by Faculty")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3)

    out = _ensure_dir(output_dir) / "difficulty_distribution.png"
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


# ── 7. Model separation bar chart ────────────────────────────────────────

def plot_model_separation(
    curves: dict[str, dict[int, float]],
    output_dir: Path,
) -> Path:
    """Grouped bar chart showing overall success rate per model."""
    fig, ax = plt.subplots(figsize=(8, 5))

    model_names = list(curves.keys())
    overall_rates = []
    for mname in model_names:
        per_diff = curves[mname]
        avg = sum(per_diff.values()) / len(per_diff) if per_diff else 0
        overall_rates.append(avg)

    bar_colors = [_resolve_color(m, i) for i, m in enumerate(model_names)]
    bars = ax.bar(range(len(model_names)), overall_rates,
                  color=bar_colors, edgecolor="white", width=0.6)

    # Annotate bars
    for bar, rate in zip(bars, overall_rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                f"{rate:.1%}", ha="center", va="bottom", fontsize=10)

    ax.set_xticks(range(len(model_names)))
    ax.set_xticklabels([n.replace("_", " ") for n in model_names], fontsize=10)
    ax.set_ylabel("Overall Success Rate")
    ax.set_title("Model Separation")
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.grid(axis="y", alpha=0.3)

    out = _ensure_dir(output_dir) / "model_separation.png"
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out
