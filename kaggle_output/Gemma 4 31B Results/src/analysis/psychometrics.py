"""
COGNEX-5 Psychometric Engine
==============================
Computes IRT parameters, reliability coefficients, and discrimination metrics
from the simulated response matrix.

Implements spec §7.2 requirements:
  - IRT 3PL item parameters (a, b, c)
  - Point-biserial correlations
  - Cronbach's alpha per faculty / task family
  - Effective range analysis
  - Ceiling / floor detection
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Any


# ── IRT 3PL estimation (method-of-moments / simplified MLE) ─────────────

@dataclass
class IRTParams:
    """3PL IRT item parameters."""
    item_id: str
    a: float   # discrimination (target >0.5)
    b: float   # difficulty (location)
    c: float   # pseudo-guessing (target <0.3)
    p: float   # observed proportion correct


def estimate_irt_3pl(
    binary_matrix: list[list[int]],
    item_ids: list[str],
    model_abilities: list[float] | None = None,
) -> list[IRTParams]:
    """Estimate 3PL parameters for each item via joint MLE approximation.

    Parameters
    ----------
    binary_matrix : shape (n_models, n_items) — 0/1 correct
    item_ids : item identifiers
    model_abilities : known theta values for each model tier

    Returns list of IRTParams, one per item.
    """
    n_models = len(binary_matrix)
    n_items = len(binary_matrix[0]) if binary_matrix else 0

    if model_abilities is None:
        # Default: evenly space model abilities based on count
        model_abilities = [
            -1.5, -0.5, 0.3, 1.0, 1.8
        ][:n_models]

    results = []
    for j in range(n_items):
        responses = [binary_matrix[i][j] for i in range(n_models)]
        p_obs = sum(responses) / n_models if n_models else 0.0

        # Estimate c (guessing): lower bound from weakest model responses
        # Use the lowest-ability model's observed rate as c estimate
        c_hat = max(0.0, responses[0] * 0.25)  # simple heuristic

        # Estimate b (difficulty): from inverse logit of proportion correct
        # adjusted for guessing
        p_adj = max(0.01, min(0.99, (p_obs - c_hat) / (1.0 - c_hat)))
        b_hat = -math.log(p_adj / (1.0 - p_adj))

        # Estimate a (discrimination): via point-biserial / slope approximation
        # Compute correlation between abilities and responses
        mean_theta = sum(model_abilities) / n_models
        mean_resp = p_obs
        cov = sum(
            (model_abilities[i] - mean_theta) * (responses[i] - mean_resp)
            for i in range(n_models)
        ) / n_models
        var_theta = sum(
            (model_abilities[i] - mean_theta) ** 2
            for i in range(n_models)
        ) / n_models
        var_resp = mean_resp * (1.0 - mean_resp) if 0 < mean_resp < 1 else 0.01

        rpb = cov / max(math.sqrt(var_theta * var_resp), 0.001)
        # Convert point-biserial to discrimination estimate
        a_hat = max(0.01, rpb * 1.7)  # D-factor scaling

        results.append(IRTParams(
            item_id=item_ids[j],
            a=round(a_hat, 3),
            b=round(b_hat, 3),
            c=round(c_hat, 3),
            p=round(p_obs, 3),
        ))

    return results


# ── Point-biserial correlation ───────────────────────────────────────────

def point_biserial(
    binary_matrix: list[list[int]],
    model_abilities: list[float] | None = None,
) -> list[float]:
    """Compute point-biserial correlation for each item.

    r_pb = correlation between model ability and binary response.
    Target: mean r_pb > 0.3 across all items.
    """
    n_models = len(binary_matrix)
    n_items = len(binary_matrix[0]) if binary_matrix else 0

    if model_abilities is None:
        model_abilities = [-1.5, -0.5, 0.3, 1.0, 1.8][:n_models]

    mean_theta = sum(model_abilities) / n_models
    var_theta = sum((t - mean_theta) ** 2 for t in model_abilities) / n_models

    rpbs = []
    for j in range(n_items):
        responses = [binary_matrix[i][j] for i in range(n_models)]
        mean_r = sum(responses) / n_models
        var_r = mean_r * (1 - mean_r) if 0 < mean_r < 1 else 0.01
        cov = sum(
            (model_abilities[i] - mean_theta) * (responses[i] - mean_r)
            for i in range(n_models)
        ) / n_models
        rpb = cov / max(math.sqrt(var_theta * var_r), 0.001)
        rpbs.append(round(rpb, 4))

    return rpbs


# ── Score-ability correlation (continuous) ───────────────────────────────

def score_ability_correlation(
    score_matrix: list[list[float]],
    model_abilities: list[float] | None = None,
) -> list[float]:
    """Pearson correlation between model ability and continuous item score.

    More sensitive than binary point-biserial for extreme-difficulty items
    because continuous scores retain variance even when p is near 0 or 1.
    """
    n_models = len(score_matrix)
    n_items = len(score_matrix[0]) if score_matrix else 0

    if model_abilities is None:
        model_abilities = [-1.5, -0.5, 0.3, 1.0, 1.8][:n_models]

    mean_theta = sum(model_abilities) / n_models
    var_theta = sum((t - mean_theta) ** 2 for t in model_abilities) / n_models

    correlations = []
    for j in range(n_items):
        scores = [score_matrix[i][j] for i in range(n_models)]
        mean_s = sum(scores) / n_models
        var_s = sum((s - mean_s) ** 2 for s in scores) / n_models
        if var_s < 1e-12:
            correlations.append(0.0)
            continue
        cov = sum(
            (model_abilities[i] - mean_theta) * (scores[i] - mean_s)
            for i in range(n_models)
        ) / n_models
        r = cov / max(math.sqrt(var_theta * var_s), 0.001)
        correlations.append(round(r, 4))

    return correlations


# ── Cronbach's alpha ─────────────────────────────────────────────────────

def cronbach_alpha(score_matrix: list[list[float]]) -> float:
    """Compute Cronbach's alpha for internal consistency.

    Parameters
    ----------
    score_matrix : shape (n_respondents, n_items)

    Target: α > 0.75 per faculty.
    """
    if not score_matrix or not score_matrix[0]:
        return 0.0

    n_respondents = len(score_matrix)
    n_items = len(score_matrix[0])

    if n_items < 2:
        return 0.0

    # Item variances
    item_vars = []
    for j in range(n_items):
        col = [score_matrix[i][j] for i in range(n_respondents)]
        mean_j = sum(col) / n_respondents
        var_j = sum((x - mean_j) ** 2 for x in col) / n_respondents
        item_vars.append(var_j)

    sum_item_vars = sum(item_vars)

    # Total score variance
    totals = [sum(score_matrix[i]) for i in range(n_respondents)]
    mean_total = sum(totals) / n_respondents
    var_total = sum((t - mean_total) ** 2 for t in totals) / n_respondents

    if var_total < 1e-12:
        return 0.0

    alpha = (n_items / (n_items - 1)) * (1 - sum_item_vars / var_total)
    return round(alpha, 4)


# ── Effective range ──────────────────────────────────────────────────────

def effective_range(
    binary_matrix: list[list[int]],
    lo: float = 0.10,
    hi: float = 0.90,
) -> dict[str, Any]:
    """Compute proportion of items with success rate in [lo, hi].

    Target: >70% of items in effective range.
    """
    n_models = len(binary_matrix)
    n_items = len(binary_matrix[0]) if binary_matrix else 0

    in_range = 0
    floor_items = 0   # p < lo  (too hard — all fail)
    ceiling_items = 0  # p > hi  (too easy — all pass)

    proportions = []
    for j in range(n_items):
        p = sum(binary_matrix[i][j] for i in range(n_models)) / n_models
        proportions.append(p)
        if lo <= p <= hi:
            in_range += 1
        elif p < lo:
            floor_items += 1
        else:
            ceiling_items += 1

    return {
        "total_items": n_items,
        "in_range": in_range,
        "pct_in_range": round(100 * in_range / n_items, 1) if n_items else 0,
        "floor_items": floor_items,
        "ceiling_items": ceiling_items,
        "proportions": proportions,
    }


# ── Faculty-level aggregation ────────────────────────────────────────────

def compute_faculty_metrics(
    binary_matrix: list[list[int]],
    score_matrix: list[list[float]],
    faculties: list[str],
    item_ids: list[str],
    model_abilities: list[float] | None = None,
) -> dict[str, dict[str, Any]]:
    """Compute all metrics grouped by faculty.

    Returns dict keyed by faculty name, each containing:
      'n_items', 'mean_difficulty', 'cronbach_alpha', 'mean_rpb',
      'effective_range_pct', 'irt_params', 'flagged_items'
    """
    faculty_indices: dict[str, list[int]] = defaultdict(list)
    for idx, fac in enumerate(faculties):
        faculty_indices[fac].append(idx)

    n_models = len(binary_matrix)
    results: dict[str, dict[str, Any]] = {}

    for fac, indices in sorted(faculty_indices.items()):
        # Subset matrices
        sub_binary = [[binary_matrix[m][j] for j in indices] for m in range(n_models)]
        sub_scores = [[score_matrix[m][j] for j in indices] for m in range(n_models)]
        sub_ids = [item_ids[j] for j in indices]

        # IRT
        irt = estimate_irt_3pl(sub_binary, sub_ids, model_abilities)

        # Point-biserial (on continuous scores for better sensitivity)
        rpbs = score_ability_correlation(sub_scores, model_abilities)

        # Cronbach alpha
        alpha = cronbach_alpha(sub_scores)

        # Effective range
        er = effective_range(sub_binary)

        # Item-level statistics
        mean_diff = sum(it.p for it in irt) / len(irt) if irt else 0
        mean_rpb = sum(rpbs) / len(rpbs) if rpbs else 0

        # Flag items outside spec thresholds
        flagged = []
        for it_param, rpb_val in zip(irt, rpbs):
            flags = []
            if it_param.a < 0.5:
                flags.append(f"low_discrimination(a={it_param.a})")
            if it_param.c > 0.3:
                flags.append(f"high_guessing(c={it_param.c})")
            if rpb_val < 0.2:
                flags.append(f"low_rpb({rpb_val})")
            if flags:
                flagged.append({"item_id": it_param.item_id, "flags": flags})

        results[fac] = {
            "n_items": len(indices),
            "mean_difficulty": round(mean_diff, 3),
            "cronbach_alpha": alpha,
            "mean_rpb": round(mean_rpb, 4),
            "effective_range_pct": er["pct_in_range"],
            "floor_items": er["floor_items"],
            "ceiling_items": er["ceiling_items"],
            "n_flagged": len(flagged),
            "flagged_items": flagged[:10],  # cap for readability
            "irt_params": irt,
            "rpbs": rpbs,
        }

    return results


# ── Difficulty curve analysis ────────────────────────────────────────────

def difficulty_curves(
    binary_matrix: list[list[int]],
    difficulties: list[int],
    model_names: list[str],
) -> dict[str, dict[int, float]]:
    """Compute success rate per model per difficulty level.

    Returns {model_name: {difficulty: success_rate}}.
    Target ranges (spec §7.2):
      D1: 90-95%, D2: 70-80%, D3: 45-60%, D4: 20-35%, D5: 5-15%
    """
    n_models = len(binary_matrix)
    n_items = len(difficulties)

    # Group items by difficulty
    diff_indices: dict[int, list[int]] = defaultdict(list)
    for j, d in enumerate(difficulties):
        diff_indices[d].append(j)

    curves: dict[str, dict[int, float]] = {}
    for mi in range(n_models):
        per_diff: dict[int, float] = {}
        for d, idxs in sorted(diff_indices.items()):
            correct = sum(binary_matrix[mi][j] for j in idxs)
            per_diff[d] = round(correct / len(idxs), 4) if idxs else 0
        curves[model_names[mi]] = per_diff

    return curves


# ── Task-family level metrics ────────────────────────────────────────────

def compute_task_family_metrics(
    binary_matrix: list[list[int]],
    score_matrix: list[list[float]],
    task_families: list[str],
    item_ids: list[str],
    model_abilities: list[float] | None = None,
) -> dict[str, dict[str, Any]]:
    """Metrics grouped by task family (15 families)."""
    tf_indices: dict[str, list[int]] = defaultdict(list)
    for idx, tf in enumerate(task_families):
        tf_indices[tf].append(idx)

    n_models = len(binary_matrix)
    results: dict[str, dict[str, Any]] = {}

    for tf, indices in sorted(tf_indices.items()):
        sub_binary = [[binary_matrix[m][j] for j in indices] for m in range(n_models)]
        sub_scores = [[score_matrix[m][j] for j in indices] for m in range(n_models)]
        sub_ids = [item_ids[j] for j in indices]

        irt = estimate_irt_3pl(sub_binary, sub_ids, model_abilities)
        rpbs = score_ability_correlation(sub_scores, model_abilities)
        alpha = cronbach_alpha(sub_scores)
        er = effective_range(sub_binary)

        mean_rpb = sum(rpbs) / len(rpbs) if rpbs else 0
        mean_a = sum(it.a for it in irt) / len(irt) if irt else 0

        results[tf] = {
            "n_items": len(indices),
            "cronbach_alpha": alpha,
            "mean_rpb": round(mean_rpb, 4),
            "mean_discrimination": round(mean_a, 3),
            "effective_range_pct": er["pct_in_range"],
        }

    return results


# ── Summary report ───────────────────────────────────────────────────────

def generate_summary(
    faculty_metrics: dict[str, dict[str, Any]],
    task_family_metrics: dict[str, dict[str, Any]],
    difficulty_curve_data: dict[str, dict[int, float]],
) -> dict[str, Any]:
    """Produce overall health summary with pass/fail verdicts."""
    # Aggregate across faculties
    all_alphas = [m["cronbach_alpha"] for m in faculty_metrics.values()]
    all_rpbs = [m["mean_rpb"] for m in faculty_metrics.values()]
    all_er = [m["effective_range_pct"] for m in faculty_metrics.values()]
    total_flagged = sum(m["n_flagged"] for m in faculty_metrics.values())

    mean_alpha = sum(all_alphas) / len(all_alphas) if all_alphas else 0
    mean_rpb = sum(all_rpbs) / len(all_rpbs) if all_rpbs else 0
    mean_er = sum(all_er) / len(all_er) if all_er else 0

    # Target success rates per difficulty (spec §7.2)
    targets = {1: (0.90, 0.95), 2: (0.70, 0.80), 3: (0.45, 0.60),
               4: (0.20, 0.35), 5: (0.05, 0.15)}

    # Check frontier model (last/strongest) difficulty curve
    frontier = list(difficulty_curve_data.values())[-1] if difficulty_curve_data else {}
    difficulty_verdicts = {}
    for d, (lo, hi) in targets.items():
        obs = frontier.get(d, 0)
        if lo <= obs <= hi:
            verdict = "PASS"
        elif abs(obs - lo) < 0.05 or abs(obs - hi) < 0.05:
            verdict = "MARGINAL"
        else:
            verdict = "FAIL"
        difficulty_verdicts[d] = {"observed": obs, "target": f"{lo*100:.0f}-{hi*100:.0f}%", "verdict": verdict}

    return {
        "overall": {
            "mean_cronbach_alpha": round(mean_alpha, 4),
            "alpha_pass": mean_alpha > 0.75,
            "mean_point_biserial": round(mean_rpb, 4),
            "rpb_pass": mean_rpb > 0.3,
            "mean_effective_range_pct": round(mean_er, 1),
            "er_pass": mean_er > 70,
            "total_flagged_items": total_flagged,
        },
        "faculty_summary": {
            fac: {
                "alpha": m["cronbach_alpha"],
                "rpb": m["mean_rpb"],
                "eff_range": m["effective_range_pct"],
                "flagged": m["n_flagged"],
            }
            for fac, m in faculty_metrics.items()
        },
        "difficulty_curve_verdicts": difficulty_verdicts,
        "task_family_summary": {
            tf: {
                "alpha": m["cronbach_alpha"],
                "rpb": m["mean_rpb"],
                "disc": m["mean_discrimination"],
            }
            for tf, m in task_family_metrics.items()
        },
    }
