#!/usr/bin/env python3
"""
run_discrimination_analysis.py
================================
Main runner for COGNEX-5 Discriminatory Power Analysis.

Usage:
    python run_discrimination_analysis.py [--seed 42] [--output-dir analysis_output]

Produces:
  1. Full simulation of 5 model tiers vs 1500 items
  2. IRT 3PL parameter estimation
  3. Psychometric health metrics (alpha, rpb, effective range)
  4. 7 publication-quality figures
  5. JSON report with pass/fail verdicts
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

# Ensure src is importable
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.model_simulator import (
    MODELS,
    generate_expanded_panel,
    load_all_items,
    responses_to_matrix,
    run_full_simulation,
)
from src.analysis.psychometrics import (
    compute_faculty_metrics,
    compute_task_family_metrics,
    difficulty_curves,
    estimate_irt_3pl,
    generate_summary,
)
from src.analysis.visualizations import (
    plot_cogprint_radar,
    plot_difficulty_curves,
    plot_difficulty_distribution,
    plot_discrimination_scatter,
    plot_icc,
    plot_model_separation,
    plot_reliability_heatmap,
)

# Known model ability parameters (theta) for IRT estimation
MODEL_THETAS = [-1.5, -0.5, 0.3, 1.0, 1.8]


def main(seed: int = 42, output_dir: str = "analysis_output") -> None:
    out_dir = Path(output_dir)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # ── Step 1: Load dataset ─────────────────────────────────────────
    print("=" * 60)
    print("COGNEX-5  DISCRIMINATORY POWER ANALYSIS")
    print("=" * 60)

    print("\n[1/6] Loading dataset...")
    items = load_all_items()
    print(f"       Loaded {len(items)} items")

    # ── Step 2: Simulate model responses ─────────────────────────────
    print("\n[2/6] Simulating model panel...")
    # Expanded panel (50 sub-models across 5 tiers) for robust IRT estimation
    panel = generate_expanded_panel(MODELS, n_per_tier=10, rng_seed=seed)
    results_panel = run_full_simulation(panel, items, seed=seed)
    print(f"       Expanded panel: {len(panel)} sub-models x {len(items)} items "
          f"= {len(results_panel)} responses")

    mat_panel = responses_to_matrix(results_panel, items, panel)
    binary = mat_panel["binary_matrix"]
    scores = mat_panel["score_matrix"]
    item_ids = mat_panel["item_ids"]
    faculties = mat_panel["faculties"]
    task_families = mat_panel["task_families"]
    difficulties = mat_panel["difficulties"]

    # Also run canonical 5 tiers for reporting curves
    results_canon = run_full_simulation(MODELS, items, seed=seed + 1)
    mat_canon = responses_to_matrix(results_canon, items, MODELS)
    binary_canon = mat_canon["binary_matrix"]
    model_names = mat_canon["model_names"]

    # Build theta vector for expanded panel (sorted by ability)
    panel_thetas = [m.ability * 3.3 - 1.65 for m in panel]  # map [0,1] -> [-1.65, 1.65]

    # ── Step 3: Compute IRT & psychometric metrics ───────────────────
    print("\n[3/6] Computing IRT parameters & psychometrics...")

    # Global IRT
    irt_all = estimate_irt_3pl(binary, item_ids, panel_thetas)

    # Faculty-level metrics
    faculty_met = compute_faculty_metrics(
        binary, scores, faculties, item_ids, panel_thetas)

    # Task-family-level metrics
    tf_met = compute_task_family_metrics(
        binary, scores, task_families, item_ids, panel_thetas)

    # Difficulty curves (canonical 5 tiers for interpretability)
    diff_curves = difficulty_curves(binary_canon, difficulties, model_names)

    # Summary with pass/fail
    summary = generate_summary(faculty_met, tf_met, diff_curves)

    print(f"       IRT params estimated for {len(irt_all)} items")
    for fac, m in sorted(faculty_met.items()):
        status = "PASS" if m["cronbach_alpha"] > 0.75 else "WARN"
        print(f"       {fac:22s}  alpha={m['cronbach_alpha']:.3f}  "
              f"r_pb={m['mean_rpb']:.3f}  ER={m['effective_range_pct']:.0f}%  "
              f"flagged={m['n_flagged']}  [{status}]")

    # ── Step 4: Compute CogPrint data ────────────────────────────────
    print("\n[4/6] Computing CogPrint profiles...")
    # Faculty success rates per model (for radar chart)
    model_faculty_scores: dict[str, dict[str, float]] = {}
    fac_indices: dict[str, list[int]] = defaultdict(list)
    for idx, fac in enumerate(faculties):
        fac_indices[fac].append(idx)

    for mi, mname in enumerate(model_names):
        fscores = {}
        for fac, idxs in fac_indices.items():
            correct = sum(binary_canon[mi][j] for j in idxs)
            fscores[fac] = correct / len(idxs) if idxs else 0
        model_faculty_scores[mname] = fscores

    for mname, fs in model_faculty_scores.items():
        avg = sum(fs.values()) / len(fs) if fs else 0
        print(f"       {mname:15s}  avg={avg:.3f}  "
              + "  ".join(f"{f[:4]}={v:.2f}" for f, v in sorted(fs.items())))

    # ── Step 5: Generate visualizations ──────────────────────────────
    print("\n[5/6] Generating visualizations...")

    figs = []
    figs.append(plot_difficulty_curves(diff_curves, fig_dir))
    figs.append(plot_discrimination_scatter(irt_all, faculties, fig_dir))
    figs.append(plot_icc(irt_all, faculties, fig_dir))
    figs.append(plot_cogprint_radar(model_faculty_scores, fig_dir))
    figs.append(plot_reliability_heatmap(tf_met, fig_dir))
    figs.append(plot_difficulty_distribution(irt_all, faculties, fig_dir))
    figs.append(plot_model_separation(diff_curves, fig_dir))

    for f in figs:
        print(f"       Saved: {f.name}")

    # ── Step 6: Write JSON report ────────────────────────────────────
    print("\n[6/6] Writing analysis report...")

    # Build full report
    report = {
        "meta": {
            "n_items": len(items),
            "n_models": len(MODELS),
            "seed": seed,
            "model_tiers": [m.name for m in MODELS],
        },
        "summary": summary,
        "difficulty_curves": {
            m: {str(d): v for d, v in diffs.items()}
            for m, diffs in diff_curves.items()
        },
        "faculty_metrics": {
            fac: {
                "n_items": m["n_items"],
                "cronbach_alpha": m["cronbach_alpha"],
                "mean_rpb": m["mean_rpb"],
                "effective_range_pct": m["effective_range_pct"],
                "floor_items": m["floor_items"],
                "ceiling_items": m["ceiling_items"],
                "n_flagged": m["n_flagged"],
                "flagged_items": m["flagged_items"],
            }
            for fac, m in faculty_met.items()
        },
        "task_family_metrics": {
            tf: m for tf, m in tf_met.items()
        },
        "cogprint_profiles": model_faculty_scores,
    }

    report_path = out_dir / "discrimination_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"       Report: {report_path}")

    # ── Final verdict ────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("HEALTH VERDICTS")
    print("=" * 60)
    ov = summary["overall"]
    _verdict = lambda ok: "PASS" if ok else "FAIL"
    print(f"  Cronbach alpha (mean):  {ov['mean_cronbach_alpha']:.4f}  "
          f"[{_verdict(ov['alpha_pass'])}] (target >0.75)")
    print(f"  Point-biserial (mean):  {ov['mean_point_biserial']:.4f}  "
          f"[{_verdict(ov['rpb_pass'])}] (target >0.30)")
    print(f"  Effective range (mean): {ov['mean_effective_range_pct']:.1f}%   "
          f"[{_verdict(ov['er_pass'])}] (target >70%)")
    print(f"  Flagged items:          {ov['total_flagged_items']}")

    print("\n  Difficulty curve (frontier model):")
    for d, dv in summary["difficulty_curve_verdicts"].items():
        print(f"    D{d}: {dv['observed']:.1%}  target {dv['target']}  "
              f"[{dv['verdict']}]")

    print("\n" + "=" * 60)
    all_pass = ov["alpha_pass"] and ov["rpb_pass"] and ov["er_pass"]
    print(f"OVERALL: {'ALL METRICS PASS' if all_pass else 'SOME METRICS NEED ATTENTION'}")
    print("=" * 60)
    print(f"\nOutput directory: {out_dir.resolve()}")
    print(f"Figures: {len(figs)} saved to {fig_dir.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="COGNEX-5 Discriminatory Power Analysis")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=str, default="analysis_output")
    args = parser.parse_args()
    main(seed=args.seed, output_dir=args.output_dir)
