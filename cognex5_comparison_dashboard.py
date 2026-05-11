#!/usr/bin/env python3
"""
COGNEX-5 Model Comparison Dashboard
=====================================
Generates publication-quality multi-panel comparison dashboards for the
COGNEX-5 cognitive evaluation framework.

Produces two dashboard types:
  1. Multi-Model Overview Dashboard (7 panels)
     - Cross-faculty performance bars
     - Overall CogPrint ranking
     - Performance heatmap (Model x Faculty x Task Family)
     - Difficulty gradient analysis
     - Faculty balance radar overlay
     - Score distribution violin plots
     - Statistical summary table

  2. Head-to-Head Dashboard (8 panels)
     - Faculty-level grouped bars
     - Win/Loss/Tie donut by faculty
     - Task-family delta lollipop chart
     - CogPrint radar overlay
     - Difficulty-curve comparison (D1-D5)
     - Score distribution box plots
     - Integration gap comparison
     - Summary statistics panel

Usage:
    python cognex5_comparison_dashboard.py [--seed 42] [--output-dir analysis_output]

Requires: numpy, pandas, matplotlib, scipy
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
import numpy as np
from scipy import stats

# Ensure project root is importable
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.model_simulator import (
    MODELS,
    NAMED_MODELS,
    MODEL_FAMILIES,
    MODEL_FAMILY_MAP,
    ModelProfile,
    generate_expanded_panel,
    load_all_items,
    run_full_simulation,
    responses_to_matrix,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

FACULTY_ORDER = ["learning", "executive", "attention", "metacognition", "social_cognition"]
FACULTY_DISPLAY = {
    "learning": "Learning &\nGeneralisation",
    "executive": "Executive\nFunction",
    "attention": "Attention &\nWorking Memory",
    "metacognition": "Metacognition &\nSelf-Monitoring",
    "social_cognition": "Social\nCognition",
}
FACULTY_SHORT = {
    "learning": "L", "executive": "E", "attention": "A",
    "metacognition": "M", "social_cognition": "S",
}

TASK_FAMILY_NAMES = {
    "TF-L1": "Rule Induction", "TF-L2": "Concept Formation", "TF-L3": "Belief Revision",
    "TF-E1": "Planning", "TF-E2": "Inhibitory Ctrl", "TF-E3": "Task Switching",
    "TF-A1": "Selective Attn", "TF-A2": "Sustained Vig.", "TF-A3": "Divided Attn",
    "TF-M1": "Confidence Cal.", "TF-M2": "Error Detection", "TF-M3": "Epistemic Hum.",
    "TF-S1": "Theory of Mind", "TF-S2": "Pragmatic Inf.", "TF-S3": "Perspective Trk",
}

FACULTY_COLORS = {
    "learning": "#2196F3",
    "executive": "#4CAF50",
    "attention": "#FF9800",
    "metacognition": "#9C27B0",
    "social_cognition": "#F44336",
}

MODEL_TIER_COLORS = {
    "T1_weak": "#EF9A9A",
    "T2_basic": "#FFCC80",
    "T3_mid": "#A5D6A7",
    "T4_strong": "#90CAF9",
    "T5_frontier": "#1565C0",
}


def _model_color(model_name: str) -> str:
    """Return a consistent color for a model based on its family or tier."""
    # Check named-model family first
    family = MODEL_FAMILY_MAP.get(model_name)
    if family:
        return MODEL_FAMILIES.get(family, DASHBOARD_STYLE["muted"])
    # Fall back to tier colors
    return MODEL_TIER_COLORS.get(model_name, DASHBOARD_STYLE["muted"])

DASHBOARD_STYLE = {
    "primary": "#1E3A5F",
    "secondary": "#3498DB",
    "accent": "#E74C3C",
    "success": "#27AE60",
    "warning": "#F39C12",
    "danger": "#C0392B",
    "muted": "#95A5A6",
    "text_primary": "#2C3E50",
    "bg_light": "#F8FAFC",
}

DIFFICULTY_LABELS = {1: "D1 (Baseline)", 2: "D2 (Standard)", 3: "D3 (Discriminate)",
                     4: "D4 (Challenge)", 5: "D5 (Frontier)"}


def _apply_style():
    """Apply consistent dashboard style."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
    })


# ---------------------------------------------------------------------------
# Simulation & data aggregation
# ---------------------------------------------------------------------------

def simulate_and_aggregate(
    items: list[dict],
    models: list[ModelProfile],
    seed: int = 42,
) -> Dict[str, Any]:
    """Run simulation and aggregate results into dashboard-ready structures.

    Returns a dict with:
      - 'model_names': list of model display names
      - 'faculty_scores': {model: {faculty: mean_score}}
      - 'task_family_scores': {model: {tf: mean_score}}
      - 'difficulty_scores': {model: {d_level: mean_score}}
      - 'faculty_difficulty': {model: {faculty: {d_level: mean_score}}}
      - 'raw_results': list of SimulatedResponse
    """
    results = run_full_simulation(models, items, seed=seed)

    model_names = [m.name for m in models]

    # Group results by model
    by_model: Dict[str, list] = defaultdict(list)
    for r in results:
        by_model[r.model_name].append(r)

    faculty_scores: Dict[str, Dict[str, float]] = {}
    task_family_scores: Dict[str, Dict[str, float]] = {}
    difficulty_scores: Dict[str, Dict[int, float]] = {}
    faculty_difficulty: Dict[str, Dict[str, Dict[int, float]]] = {}

    for model_name in model_names:
        model_results = by_model[model_name]

        # Faculty means
        fac_groups: Dict[str, list] = defaultdict(list)
        for r in model_results:
            fac_groups[r.faculty].append(r.score)
        faculty_scores[model_name] = {
            f: np.mean(scores) for f, scores in fac_groups.items()
        }

        # Task family means
        tf_groups: Dict[str, list] = defaultdict(list)
        for r in model_results:
            tf_groups[r.task_family].append(r.score)
        task_family_scores[model_name] = {
            tf: np.mean(scores) for tf, scores in tf_groups.items()
        }

        # Difficulty means
        d_groups: Dict[int, list] = defaultdict(list)
        for r in model_results:
            d_groups[r.difficulty].append(r.score)
        difficulty_scores[model_name] = {
            d: np.mean(scores) for d, scores in d_groups.items()
        }

        # Faculty x Difficulty
        fd_groups: Dict[str, Dict[int, list]] = defaultdict(lambda: defaultdict(list))
        for r in model_results:
            fd_groups[r.faculty][r.difficulty].append(r.score)
        faculty_difficulty[model_name] = {
            f: {d: np.mean(scores) for d, scores in d_scores.items()}
            for f, d_scores in fd_groups.items()
        }

    return {
        "model_names": model_names,
        "faculty_scores": faculty_scores,
        "task_family_scores": task_family_scores,
        "difficulty_scores": difficulty_scores,
        "faculty_difficulty": faculty_difficulty,
        "raw_results": results,
    }


# ---------------------------------------------------------------------------
# Dashboard 1: Multi-Model Overview
# ---------------------------------------------------------------------------

def create_overview_dashboard(
    data: Dict[str, Any],
    selected_models: Optional[List[str]] = None,
    output_dir: Path = Path("analysis_output/figures"),
) -> plt.Figure:
    """Create 7-panel multi-model overview dashboard.

    Panels:
      (a) Cross-Faculty Performance Bars
      (b) Overall CogPrint Ranking
      (c) Performance Heatmap (Model x Task Family)
      (d) Difficulty Gradient Analysis
      (e) Faculty Balance Radar Overlay
      (f) Score Distribution Violins
      (g) Statistical Summary Table
    """
    _apply_style()

    model_names = data["model_names"]
    if selected_models:
        model_names = [m for m in model_names if m in selected_models]
    if not model_names:
        model_names = data["model_names"]

    faculty_scores = data["faculty_scores"]
    task_family_scores = data["task_family_scores"]
    difficulty_scores = data["difficulty_scores"]

    fig = plt.figure(figsize=(28, max(24, 4 + len(model_names) * 0.9)), facecolor="white")
    gs = GridSpec(3, 3, figure=fig, hspace=0.38, wspace=0.32)

    fig.suptitle(
        "COGNEX-5 Multi-Model Comparison Dashboard",
        fontsize=22, fontweight="bold", y=0.98,
        color=DASHBOARD_STYLE["text_primary"],
    )

    # =====================================================================
    # Panel (a): Cross-Faculty Performance Bars  (top-left, 2 cols)
    # =====================================================================
    ax_a = fig.add_subplot(gs[0, :2])

    x = np.arange(len(model_names))
    n_fac = len(FACULTY_ORDER)
    width = 0.8 / n_fac

    for i, fac in enumerate(FACULTY_ORDER):
        scores = [faculty_scores[m].get(fac, 0) * 100 for m in model_names]
        color = FACULTY_COLORS[fac]
        offset = (i - n_fac / 2 + 0.5) * width
        ax_a.bar(x + offset, scores, width, label=fac.replace("_", " ").title(),
                 color=color, edgecolor="white", linewidth=0.5, alpha=0.88)

    ax_a.set_xlabel("Model Tier", fontsize=12, fontweight="bold")
    ax_a.set_ylabel("Mean Score (%)", fontsize=12, fontweight="bold")
    ax_a.set_title("(a) Faculty Performance by Model Tier", fontsize=14, fontweight="bold", pad=12)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels([m.replace("_", "\n") for m in model_names], fontsize=7, rotation=45, ha="right")
    ax_a.legend(loc="upper left", ncol=3, fontsize=9, framealpha=0.9)
    ax_a.set_ylim(0, 105)
    ax_a.axhline(y=50, color=DASHBOARD_STYLE["danger"], linestyle="--", alpha=0.4, linewidth=1)
    ax_a.axhline(y=80, color=DASHBOARD_STYLE["success"], linestyle="--", alpha=0.4, linewidth=1)

    # =====================================================================
    # Panel (b): Overall CogPrint Ranking  (top-right)
    # =====================================================================
    ax_b = fig.add_subplot(gs[0, 2])

    # Compute overall mean score per model (CogPrint analog)
    model_overall = {}
    for m in model_names:
        all_fac_scores = list(faculty_scores[m].values())
        model_overall[m] = np.mean(all_fac_scores) * 100 if all_fac_scores else 0

    sorted_models = sorted(model_overall.items(), key=lambda kv: kv[1], reverse=True)
    y_pos = np.arange(len(sorted_models))
    colors = [_model_color(m) for m, _ in sorted_models]

    bars = ax_b.barh(y_pos, [s for _, s in sorted_models], color=colors,
                     edgecolor="white", linewidth=0.5, alpha=0.9, height=0.7)
    ax_b.set_yticks(y_pos)
    ax_b.set_yticklabels([m.replace("_", " ") for m, _ in sorted_models], fontsize=7)
    ax_b.set_xlabel("CogPrint Score (%)", fontsize=11, fontweight="bold")
    ax_b.set_title("(b) Overall Ranking", fontsize=14, fontweight="bold", pad=12)
    ax_b.invert_yaxis()
    for i, (_, score) in enumerate(sorted_models):
        ax_b.text(score + 0.8, i, f"{score:.1f}%", va="center", fontsize=7, fontweight="bold")

    # =====================================================================
    # Panel (c): Performance Heatmap (Model x Task Family)  (middle, 2 cols)
    # =====================================================================
    ax_c = fig.add_subplot(gs[1, :2])

    tf_order = sorted(TASK_FAMILY_NAMES.keys())
    heatmap_data = []
    for m in model_names:
        row = [task_family_scores[m].get(tf, 0) * 100 for tf in tf_order]
        heatmap_data.append(row)
    heatmap_arr = np.array(heatmap_data)

    cmap = plt.cm.RdYlGn
    im = ax_c.imshow(heatmap_arr, cmap=cmap, aspect="auto", vmin=0, vmax=100)
    cbar = plt.colorbar(im, ax=ax_c, shrink=0.8, pad=0.02)
    cbar.set_label("Score (%)", fontsize=10)

    ax_c.set_xticks(np.arange(len(tf_order)))
    ax_c.set_yticks(np.arange(len(model_names)))
    tf_labels = [TASK_FAMILY_NAMES.get(tf, tf) for tf in tf_order]
    ax_c.set_xticklabels(tf_labels, rotation=50, ha="right", fontsize=8)
    ax_c.set_yticklabels([m.replace("_", " ") for m in model_names], fontsize=7)

    # Faculty grouping separators
    fac_boundaries = [0, 3, 6, 9, 12]  # L, E, A, M, S boundaries
    for b in fac_boundaries[1:]:
        ax_c.axvline(x=b - 0.5, color="black", linewidth=1.5, alpha=0.5)

    # Cell annotations
    for i in range(len(model_names)):
        for j in range(len(tf_order)):
            val = heatmap_arr[i, j]
            text_color = "white" if val > 65 else "black"
            ax_c.text(j, i, f"{val:.0f}", ha="center", va="center",
                      fontsize=7, color=text_color, fontweight="bold")

    ax_c.set_title("(c) Heatmap: Model Tier x Task Family (grouped by Faculty)",
                    fontsize=14, fontweight="bold", pad=12)

    # Faculty labels above the heatmap
    fac_centers = [1, 4, 7, 10, 13]
    fac_labels_short = ["Learning", "Executive", "Attention", "Metacog.", "Social"]
    for center, label in zip(fac_centers, fac_labels_short):
        ax_c.text(center, -0.8, label, ha="center", fontsize=9,
                  fontweight="bold", color=DASHBOARD_STYLE["primary"])

    # =====================================================================
    # Panel (d): Difficulty Gradient Analysis  (middle-right)
    # =====================================================================
    ax_d = fig.add_subplot(gs[1, 2])

    d_levels = sorted(set().union(*(d.keys() for d in difficulty_scores.values())))
    for m in model_names:
        scores_by_d = [difficulty_scores[m].get(d, 0) * 100 for d in d_levels]
        color = _model_color(m)
        ax_d.plot(d_levels, scores_by_d, "o-", linewidth=2.5, markersize=7,
                  label=m.replace("_", " "), color=color)

    # Spec target bands (from §7.2)
    targets_lo = [90, 70, 45, 20, 5]
    targets_hi = [95, 80, 60, 35, 15]
    ax_d.fill_between(d_levels, targets_lo, targets_hi, alpha=0.12, color="green",
                      label="Spec target (frontier)")

    ax_d.set_xlabel("Difficulty Level", fontsize=11, fontweight="bold")
    ax_d.set_ylabel("Mean Score (%)", fontsize=11, fontweight="bold")
    ax_d.set_title("(d) Difficulty Gradient", fontsize=14, fontweight="bold", pad=12)
    ax_d.set_xticks(d_levels)
    ax_d.set_xticklabels([f"D{d}" for d in d_levels])
    ax_d.set_ylim(0, 100)
    ax_d.legend(fontsize=6, loc="upper right", ncol=2)

    # =====================================================================
    # Panel (e): Faculty Balance Radar Overlay  (bottom-left)
    # =====================================================================
    ax_e = fig.add_subplot(gs[2, 0], polar=True)

    angles = np.linspace(0, 2 * np.pi, len(FACULTY_ORDER), endpoint=False).tolist()
    angles += angles[:1]

    for m in model_names:
        values = [faculty_scores[m].get(f, 0) * 100 for f in FACULTY_ORDER]
        values += values[:1]
        color = _model_color(m)
        ax_e.plot(angles, values, "o-", linewidth=2, label=m.replace("_", " "),
                  color=color, markersize=5)
        ax_e.fill(angles, values, alpha=0.08, color=color)

    ax_e.set_xticks(angles[:-1])
    ax_e.set_xticklabels([FACULTY_SHORT[f] for f in FACULTY_ORDER], fontsize=12, fontweight="bold")
    ax_e.set_ylim(0, 100)
    ax_e.set_title("(e) CogPrint Radar", fontsize=14, fontweight="bold", pad=25)
    ax_e.legend(loc="upper right", bbox_to_anchor=(1.55, 1.15), fontsize=6, ncol=2)

    # =====================================================================
    # Panel (f): Score Distribution Violins  (bottom-center)
    # =====================================================================
    ax_f = fig.add_subplot(gs[2, 1])

    violin_data = []
    violin_labels = []
    violin_colors = []
    for m in model_names:
        # Collect all raw faculty scores for this model
        m_scores = []
        for fac in FACULTY_ORDER:
            m_scores.append(faculty_scores[m].get(fac, 0) * 100)
        # Also include per-TF scores for richer distribution
        for tf, sc in task_family_scores[m].items():
            m_scores.append(sc * 100)
        violin_data.append(m_scores)
        violin_labels.append(m.replace("_", "\n"))
        violin_colors.append(_model_color(m))

    if violin_data:
        parts = ax_f.violinplot(violin_data, positions=range(len(violin_data)),
                                showmeans=True, showmedians=True)
        for i, pc in enumerate(parts["bodies"]):
            pc.set_facecolor(violin_colors[i])
            pc.set_alpha(0.7)
        parts["cmeans"].set_color("red")
        parts["cmedians"].set_color("black")

        ax_f.set_xticks(range(len(violin_data)))
        ax_f.set_xticklabels(violin_labels, fontsize=6, rotation=45, ha="right")
        ax_f.set_ylabel("Score (%)", fontsize=11, fontweight="bold")
        ax_f.set_title("(f) Score Distribution by Model", fontsize=14, fontweight="bold", pad=12)
        ax_f.set_ylim(0, 100)

    # =====================================================================
    # Panel (g): Statistical Summary Table  (bottom-right)
    # =====================================================================
    ax_g = fig.add_subplot(gs[2, 2])
    ax_g.axis("off")

    # Collect all scores
    all_scores = []
    for m in model_names:
        all_scores.extend([s * 100 for s in faculty_scores[m].values()])

    all_tf_scores = []
    for m in model_names:
        all_tf_scores.extend([s * 100 for s in task_family_scores[m].values()])

    # ANOVA-like: between-model variance ratio
    group_means = [np.mean([s * 100 for s in faculty_scores[m].values()]) for m in model_names]
    grand_mean = np.mean(group_means)
    between_var = np.var(group_means, ddof=0)
    within_vars = [np.var([s * 100 for s in faculty_scores[m].values()], ddof=0) for m in model_names]
    within_var = np.mean(within_vars) if within_vars else 1
    discrimination_ratio = between_var / max(within_var, 0.01)

    stats_rows = [
        ["Models Compared", f"{len(model_names)}"],
        ["Faculties", f"{len(FACULTY_ORDER)}"],
        ["Task Families", f"{len(TASK_FAMILY_NAMES)}"],
        ["Difficulty Levels", "5 (D1-D5)"],
        ["Mean Faculty Score", f"{np.mean(all_scores):.1f}%"],
        ["Median Faculty Score", f"{np.median(all_scores):.1f}%"],
        ["Std Deviation", f"{np.std(all_scores):.1f}%"],
        ["Score Range", f"{np.min(all_scores):.0f} - {np.max(all_scores):.0f}%"],
        ["Discrimination Ratio", f"{discrimination_ratio:.2f}"],
    ]

    table = ax_g.table(
        cellText=stats_rows,
        colLabels=["Metric", "Value"],
        loc="center", cellLoc="center",
        colWidths=[0.55, 0.35],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.2, 1.8)

    for i in range(len(stats_rows) + 1):
        for j in range(2):
            cell = table[(i, j)]
            if i == 0:
                cell.set_facecolor(DASHBOARD_STYLE["primary"])
                cell.set_text_props(color="white", fontweight="bold")
            else:
                cell.set_facecolor("#F1F5F9" if i % 2 == 0 else "white")

    ax_g.set_title("(g) Statistical Summary", fontsize=14, fontweight="bold", pad=12)

    try:
        plt.tight_layout(rect=[0, 0.01, 1, 0.96])
    except Exception:
        pass  # polar axes can conflict with tight_layout

    # Save
    save_dir = output_dir / "png"
    save_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_dir / "cognex5_overview_dashboard.png",
                dpi=200, bbox_inches="tight", facecolor="white")

    plt.close(fig)
    print(f"  -> Saved: {output_dir}/png/cognex5_overview_dashboard.png")
    return fig


# ---------------------------------------------------------------------------
# Dashboard 2: Head-to-Head Comparison (8 panels)
# ---------------------------------------------------------------------------

def create_head_to_head_dashboard(
    model_a: str,
    model_b: str,
    data: Dict[str, Any],
    output_dir: Path = Path("analysis_output/figures"),
) -> Optional[plt.Figure]:
    """Create 8-panel head-to-head comparison dashboard.

    Panels:
      (1) Faculty-level grouped bars
      (2) Win/Loss/Tie donut
      (3) Task-family delta lollipop
      (4) CogPrint radar overlay
      (5) Difficulty-curve comparison (D1-D5)
      (6) Score distribution box plots
      (7) Integration gap comparison
      (8) Summary statistics
    """
    _apply_style()

    faculty_scores = data["faculty_scores"]
    task_family_scores = data["task_family_scores"]
    difficulty_scores = data["difficulty_scores"]
    faculty_difficulty = data["faculty_difficulty"]

    if model_a not in faculty_scores or model_b not in faculty_scores:
        print(f"  [SKIP] Models not found: {model_a}, {model_b}")
        return None

    # Collect faculty scores
    fac_scores_a = {f: faculty_scores[model_a].get(f, 0) for f in FACULTY_ORDER}
    fac_scores_b = {f: faculty_scores[model_b].get(f, 0) for f in FACULTY_ORDER}

    # Win/Loss/Tie by faculty
    deltas_fac = {f: fac_scores_a[f] - fac_scores_b[f] for f in FACULTY_ORDER}
    wins_a = sum(1 for d in deltas_fac.values() if d > 0.01)
    wins_b = sum(1 for d in deltas_fac.values() if d < -0.01)
    ties = len(FACULTY_ORDER) - wins_a - wins_b

    # Task family deltas
    all_tfs = sorted(set(task_family_scores[model_a].keys()) & set(task_family_scores[model_b].keys()))
    tf_scores_a = {tf: task_family_scores[model_a].get(tf, 0) for tf in all_tfs}
    tf_scores_b = {tf: task_family_scores[model_b].get(tf, 0) for tf in all_tfs}
    tf_deltas = {tf: tf_scores_a[tf] - tf_scores_b[tf] for tf in all_tfs}

    fig = plt.figure(figsize=(26, 22), facecolor="white")
    gs = GridSpec(4, 2, figure=fig, hspace=0.38, wspace=0.30)

    name_a = model_a.replace("_", " ")
    name_b = model_b.replace("_", " ")
    fig.suptitle(f"COGNEX-5 Head-to-Head: {name_a} vs {name_b}",
                 fontsize=20, fontweight="bold", y=0.99,
                 color=DASHBOARD_STYLE["text_primary"])

    color_a = _model_color(model_a)
    color_b = _model_color(model_b)

    # =====================================================================
    # Panel 1: Faculty-Level Grouped Bars
    # =====================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    x = np.arange(len(FACULTY_ORDER))
    width = 0.35

    bars_a = ax1.bar(x - width / 2, [fac_scores_a[f] * 100 for f in FACULTY_ORDER],
                     width, label=name_a, color=color_a, edgecolor="white")
    bars_b = ax1.bar(x + width / 2, [fac_scores_b[f] * 100 for f in FACULTY_ORDER],
                     width, label=name_b, color=color_b, edgecolor="white")

    ax1.set_xlabel("Faculty")
    ax1.set_ylabel("FIS Score (%)")
    ax1.set_title("Panel 1: Faculty Isolation Scores", fontsize=12, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels([FACULTY_SHORT[f] for f in FACULTY_ORDER], fontsize=11)
    ax1.legend(loc="upper right", fontsize=9)
    ax1.set_ylim(0, 105)
    ax1.axhline(y=50, color=DASHBOARD_STYLE["danger"], linestyle="--", alpha=0.4)

    # =====================================================================
    # Panel 2: Win/Loss/Tie Donut
    # =====================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    wlt_values = [wins_a, wins_b, ties]
    wlt_labels = [f"{name_a}\nWins ({wins_a})", f"{name_b}\nWins ({wins_b})", f"Ties\n({ties})"]
    wlt_colors = [DASHBOARD_STYLE["success"], DASHBOARD_STYLE["danger"], DASHBOARD_STYLE["muted"]]
    # Filter out zeros to avoid matplotlib warnings
    non_zero = [(v, l, c) for v, l, c in zip(wlt_values, wlt_labels, wlt_colors) if v > 0]
    if non_zero:
        vals, labs, cols = zip(*non_zero)
        wedges, texts, autotexts = ax2.pie(
            vals, labels=labs, autopct="%1.0f%%", colors=cols,
            startangle=90, wedgeprops=dict(width=0.5, edgecolor="white"),
            pctdistance=0.75, textprops={"fontsize": 10},
        )
    else:
        ax2.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=14)
    ax2.set_title("Panel 2: Faculty Win/Loss/Tie", fontsize=12, fontweight="bold")

    # =====================================================================
    # Panel 3: Task-Family Delta Lollipop
    # =====================================================================
    ax3 = fig.add_subplot(gs[1, 0])

    sorted_tfs = sorted(tf_deltas.items(), key=lambda kv: kv[1], reverse=True)
    tf_names_sorted = [TASK_FAMILY_NAMES.get(tf, tf) for tf, _ in sorted_tfs]
    tf_deltas_pct = [d * 100 for _, d in sorted_tfs]

    y_pos = range(len(tf_names_sorted))
    colors_lollipop = [DASHBOARD_STYLE["success"] if d > 0 else DASHBOARD_STYLE["danger"]
                       for d in tf_deltas_pct]

    ax3.hlines(y=y_pos, xmin=0, xmax=tf_deltas_pct, color=colors_lollipop, linewidth=2.5)
    ax3.scatter(tf_deltas_pct, y_pos, color=colors_lollipop, s=90, zorder=3, edgecolors="white")
    ax3.axvline(x=0, color="gray", linestyle="-", linewidth=1.5)
    ax3.set_yticks(list(y_pos))
    ax3.set_yticklabels(tf_names_sorted, fontsize=9)
    ax3.set_xlabel(f"Delta (% pts): +favours {name_a}", fontsize=10)
    ax3.set_title("Panel 3: Task-Family Delta", fontsize=12, fontweight="bold")

    for i, d in enumerate(tf_deltas_pct):
        ax3.annotate(f"{d:+.1f}", xy=(d, i),
                     xytext=(5 if d >= 0 else -5, 0), textcoords="offset points",
                     ha="left" if d >= 0 else "right", va="center",
                     fontsize=8, fontweight="bold")

    # =====================================================================
    # Panel 4: CogPrint Radar Overlay
    # =====================================================================
    ax4 = fig.add_subplot(gs[1, 1], polar=True)

    angles = np.linspace(0, 2 * np.pi, len(FACULTY_ORDER), endpoint=False).tolist()
    vals_a = [fac_scores_a[f] * 100 for f in FACULTY_ORDER] + [fac_scores_a[FACULTY_ORDER[0]] * 100]
    vals_b = [fac_scores_b[f] * 100 for f in FACULTY_ORDER] + [fac_scores_b[FACULTY_ORDER[0]] * 100]
    angles += angles[:1]

    ax4.plot(angles, vals_a, "o-", linewidth=2.5, label=name_a, color=color_a)
    ax4.fill(angles, vals_a, alpha=0.2, color=color_a)
    ax4.plot(angles, vals_b, "s-", linewidth=2.5, label=name_b, color=color_b)
    ax4.fill(angles, vals_b, alpha=0.2, color=color_b)
    ax4.set_xticks(angles[:-1])
    ax4.set_xticklabels([FACULTY_SHORT[f] for f in FACULTY_ORDER], fontsize=12, fontweight="bold")
    ax4.set_ylim(0, 100)
    ax4.set_title("Panel 4: CogPrint Overlay", fontsize=12, fontweight="bold", pad=20)
    ax4.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=9)

    # =====================================================================
    # Panel 5: Difficulty-Curve Comparison (D1-D5)
    # =====================================================================
    ax5 = fig.add_subplot(gs[2, 0])

    d_levels = sorted(difficulty_scores[model_a].keys())
    scores_d_a = [difficulty_scores[model_a].get(d, 0) * 100 for d in d_levels]
    scores_d_b = [difficulty_scores[model_b].get(d, 0) * 100 for d in d_levels]

    ax5.plot(d_levels, scores_d_a, "o-", linewidth=2.5, markersize=9,
             label=name_a, color=color_a)
    ax5.plot(d_levels, scores_d_b, "s-", linewidth=2.5, markersize=9,
             label=name_b, color=color_b)

    # Shade area between
    ax5.fill_between(d_levels, scores_d_a, scores_d_b, alpha=0.15,
                     color=DASHBOARD_STYLE["warning"])

    # Spec target band
    targets_lo = [90, 70, 45, 20, 5]
    targets_hi = [95, 80, 60, 35, 15]
    ax5.fill_between(d_levels, targets_lo, targets_hi, alpha=0.08, color="green",
                     label="Spec target")

    ax5.set_xlabel("Difficulty Level")
    ax5.set_ylabel("Score (%)")
    ax5.set_title("Panel 5: Difficulty Curve Comparison", fontsize=12, fontweight="bold")
    ax5.set_xticks(d_levels)
    ax5.set_xticklabels([f"D{d}" for d in d_levels])
    ax5.set_ylim(0, 100)
    ax5.legend(fontsize=9)

    # =====================================================================
    # Panel 6: Score Distribution Box Plots
    # =====================================================================
    ax6 = fig.add_subplot(gs[2, 1])

    # Collect per-task-family scores for each model
    box_a = [tf_scores_a[tf] * 100 for tf in all_tfs]
    box_b = [tf_scores_b[tf] * 100 for tf in all_tfs]

    bp = ax6.boxplot([box_a, box_b],
                     tick_labels=[name_a, name_b],
                     patch_artist=True, widths=0.5,
                     showmeans=True,
                     meanprops=dict(marker="D", markerfacecolor="red", markersize=8))
    bp["boxes"][0].set_facecolor(color_a)
    bp["boxes"][1].set_facecolor(color_b)
    for box in bp["boxes"]:
        box.set_alpha(0.7)

    ax6.set_ylabel("Task-Family Score (%)")
    ax6.set_title("Panel 6: Score Distribution", fontsize=12, fontweight="bold")
    ax6.annotate(f"Mean: {np.mean(box_a):.1f}%", xy=(1, np.mean(box_a)),
                 xytext=(1.3, np.mean(box_a)), fontsize=9, fontweight="bold")
    ax6.annotate(f"Mean: {np.mean(box_b):.1f}%", xy=(2, np.mean(box_b)),
                 xytext=(2.2, np.mean(box_b)), fontsize=9, fontweight="bold")

    # =====================================================================
    # Panel 7: Integration Gap — Modular vs Cross-Faculty Consistency
    # =====================================================================
    ax7 = fig.add_subplot(gs[3, 0])

    # Integration gap = std across faculty scores (lower = more balanced)
    # Show per-faculty scores as stacked areas
    fac_labels = [FACULTY_SHORT[f] for f in FACULTY_ORDER]
    x_fac = np.arange(len(FACULTY_ORDER))

    # Plot paired bars with integration-gap annotation
    gap_a = np.std([fac_scores_a[f] * 100 for f in FACULTY_ORDER])
    gap_b = np.std([fac_scores_b[f] * 100 for f in FACULTY_ORDER])

    ax7.bar(x_fac - 0.2, [fac_scores_a[f] * 100 for f in FACULTY_ORDER],
            0.35, color=color_a, alpha=0.85, label=name_a, edgecolor="white")
    ax7.bar(x_fac + 0.2, [fac_scores_b[f] * 100 for f in FACULTY_ORDER],
            0.35, color=color_b, alpha=0.85, label=name_b, edgecolor="white")

    # Mean lines
    mean_a = np.mean([fac_scores_a[f] * 100 for f in FACULTY_ORDER])
    mean_b = np.mean([fac_scores_b[f] * 100 for f in FACULTY_ORDER])
    ax7.axhline(y=mean_a, color=color_a, linestyle="--", alpha=0.6, linewidth=1.5)
    ax7.axhline(y=mean_b, color=color_b, linestyle="--", alpha=0.6, linewidth=1.5)

    ax7.set_xticks(x_fac)
    ax7.set_xticklabels(fac_labels, fontsize=11)
    ax7.set_ylabel("Score (%)")
    ax7.set_title(f"Panel 7: Integration Gap (Std: {name_a}={gap_a:.1f}, {name_b}={gap_b:.1f})",
                  fontsize=11, fontweight="bold")
    ax7.legend(fontsize=9)
    ax7.set_ylim(0, 105)

    # =====================================================================
    # Panel 8: Summary Statistics
    # =====================================================================
    ax8 = fig.add_subplot(gs[3, 1])
    ax8.axis("off")

    # Paired t-test on faculty scores
    scores_list_a = [fac_scores_a[f] for f in FACULTY_ORDER]
    scores_list_b = [fac_scores_b[f] for f in FACULTY_ORDER]
    t_stat, p_value = stats.ttest_rel(scores_list_a, scores_list_b)

    # Effect size (Cohen's d for paired)
    diffs = [a - b for a, b in zip(scores_list_a, scores_list_b)]
    cohens_d = np.mean(diffs) / max(np.std(diffs, ddof=1), 1e-9)

    # Overall winner
    if mean_a > mean_b + 1:
        winner = name_a
    elif mean_b > mean_a + 1:
        winner = name_b
    else:
        winner = "Tie (within 1%)"

    summary = (
        f" COGNEX-5 HEAD-TO-HEAD SUMMARY\n"
        f" {'='*50}\n"
        f" Model A: {name_a}\n"
        f" Model B: {name_b}\n"
        f" {'='*50}\n"
        f" FACULTIES COMPARED: {len(FACULTY_ORDER)}\n"
        f" TASK FAMILIES: {len(all_tfs)}\n"
        f" DIFFICULTY LEVELS: 5\n"
        f" {'-'*50}\n"
        f" WIN/LOSS RECORD (Faculty-Level):\n"
        f"   Model A Wins: {wins_a} ({wins_a/len(FACULTY_ORDER)*100:.0f}%)\n"
        f"   Model B Wins: {wins_b} ({wins_b/len(FACULTY_ORDER)*100:.0f}%)\n"
        f"   Ties:         {ties} ({ties/len(FACULTY_ORDER)*100:.0f}%)\n"
        f" {'-'*50}\n"
        f" MEAN SCORES:\n"
        f"   Model A: {mean_a:.1f}% (StdDev: {gap_a:.1f}%)\n"
        f"   Model B: {mean_b:.1f}% (StdDev: {gap_b:.1f}%)\n"
        f"   Avg Delta: {mean_a - mean_b:+.2f}%\n"
        f" {'-'*50}\n"
        f" STATISTICAL ANALYSIS:\n"
        f"   Paired t-test: t={t_stat:.3f}, p={p_value:.4f}\n"
        f"   Cohen's d: {cohens_d:.3f}\n"
        f"   Significant: {'Yes (p<0.05)' if p_value < 0.05 else 'No (p>=0.05)'}\n"
        f" {'-'*50}\n"
        f" WINNER: {winner}\n"
        f" {'='*50}"
    )

    ax8.text(0.02, 0.98, summary, transform=ax8.transAxes, fontsize=10,
             family="monospace", verticalalignment="top",
             bbox=dict(boxstyle="round,pad=0.5", facecolor="#f8f9fa",
                       edgecolor="#dee2e6", alpha=0.9))
    ax8.set_title("Panel 8: Summary Statistics", fontsize=12, fontweight="bold", pad=10)

    try:
        plt.tight_layout(rect=[0, 0.01, 1, 0.97])
    except Exception:
        pass  # polar axes can conflict with tight_layout

    # Save
    safe_a = model_a.replace("/", "_").replace(" ", "_")[:20]
    safe_b = model_b.replace("/", "_").replace(" ", "_")[:20]
    filename = f"cognex5_h2h_{safe_a}_vs_{safe_b}"

    save_dir = output_dir / "png"
    save_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_dir / f"{filename}.png",
                dpi=200, bbox_inches="tight", facecolor="white")

    plt.close(fig)
    print(f"  -> Saved: {output_dir}/png/{filename}.png")
    return fig


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main(seed: int = 42, output_dir: str = "analysis_output",
         use_named: bool = True) -> None:
    out_dir = Path(output_dir)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    models = NAMED_MODELS if use_named else MODELS
    model_label = f"{len(models)} named LLMs" if use_named else "5 abstract tiers"

    print("=" * 72)
    print("COGNEX-5 MODEL COMPARISON DASHBOARD")
    print(f"  Mode: {model_label}")
    print("=" * 72)

    # Load items
    print("\n[1/4] Loading dataset...")
    items = load_all_items()
    print(f"       Loaded {len(items)} items")

    if not items:
        print("ERROR: No items found. Run run_cognex5.py first.")
        return

    # Simulate
    print(f"\n[2/4] Simulating {len(models)} models...")
    data = simulate_and_aggregate(items, models, seed=seed)
    print(f"       Simulated {len(data['model_names'])} models x {len(items)} items "
          f"= {len(data['raw_results'])} responses")

    # Dashboard 1: Overview
    print("\n[3/4] Generating Multi-Model Overview Dashboard...")
    create_overview_dashboard(data, output_dir=fig_dir)

    # Dashboard 2: Head-to-head for select pairs
    print("\n[4/4] Generating Head-to-Head Dashboards...")
    model_names = data["model_names"]

    if use_named and len(model_names) > 10:
        # For many models, generate H2H only for top-5 pairwise + key matchups
        # Rank by overall score
        faculty_scores = data["faculty_scores"]
        model_overall = {
            m: np.mean(list(faculty_scores[m].values())) for m in model_names
        }
        ranked = sorted(model_overall, key=model_overall.get, reverse=True)

        # Top-5 pairwise
        top5 = ranked[:5]
        pairs = list(combinations(top5, 2))

        # Also add #1 vs every family's best model
        family_best = {}
        for m in ranked:
            fam = MODEL_FAMILY_MAP.get(m, m)
            if fam not in family_best:
                family_best[fam] = m
        cross_family = [(ranked[0], fbest) for fbest in family_best.values()
                        if fbest != ranked[0]]
        for pair in cross_family:
            if pair not in pairs and (pair[1], pair[0]) not in pairs:
                pairs.append(pair)
    else:
        pairs = list(combinations(model_names, 2))

    print(f"       Generating {len(pairs)} comparisons...")

    h2h_count = 0
    for i, (ma, mb) in enumerate(pairs, 1):
        print(f"\n  [{i}/{len(pairs)}] {ma} vs {mb}")
        fig = create_head_to_head_dashboard(ma, mb, data, output_dir=fig_dir)
        if fig is not None:
            h2h_count += 1

    print(f"\n{'='*72}")
    print(f"COMPLETED")
    print(f"  Overview dashboard: 1")
    print(f"  Head-to-head dashboards: {h2h_count}")
    print(f"  Output directory: {fig_dir}")
    print(f"{'='*72}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="COGNEX-5 Comparison Dashboard")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--output-dir", type=str, default="analysis_output",
                        help="Output directory")
    parser.add_argument("--tiers", action="store_true",
                        help="Use 5 abstract tiers instead of 23 named LLMs")
    args = parser.parse_args()
    main(seed=args.seed, output_dir=args.output_dir, use_named=not args.tiers)
