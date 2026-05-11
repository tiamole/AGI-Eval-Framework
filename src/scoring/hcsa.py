"""
COGNEX-5 Hierarchical Cognitive Scoring Architecture (HCSA)
============================================================
Five-level scoring: item → task → faculty → interaction → global CogPrint.

Implements the formulae from §7.1 of the COGNEX-5 Framework Specification.
"""

from __future__ import annotations

import math
import statistics
from typing import Any

from .rubric_scorers import compute_base_score


# ── Level 1: Item Score ──────────────────────────────────────────────────

def score_item(
    response: dict[str, Any],
    expected: dict[str, Any],
    verification: str,
    *,
    confidence: float | None = None,
    perturbation_correct: float | None = None,
) -> float:
    """Compute a single item score with HCSA modifiers.

    Parameters
    ----------
    response : dict
        The model's structured response for this item.
    expected : dict
        Ground-truth ``expected`` field from the item.
    verification : str
        The item's ``verification`` string.
    confidence : float | None
        Model-stated confidence in [0, 100].  ``None`` if not elicited.
    perturbation_correct : float | None
        Base score on the perturbation variant (0-1), if available.

    Returns
    -------
    float  clamped to [0, 1.3]
    """
    s_base = compute_base_score(response, expected, verification)

    # β_conf: confidence calibration modifier  [-0.2, +0.1]
    beta_conf = 0.0
    if confidence is not None:
        beta_conf = _confidence_modifier(confidence / 100.0, s_base)

    # β_robust: robustness modifier  [-0.15, +0.1]
    beta_robust = 0.0
    if perturbation_correct is not None:
        beta_robust = _robustness_modifier(s_base, perturbation_correct)

    # β_proc is reserved for process-quality (requires reasoning trace analysis).
    # Set to 0.0 for now — can be extended with chain-of-thought heuristics.
    beta_proc = 0.0

    s_item = s_base * (1 + beta_conf + beta_robust + beta_proc)
    return max(0.0, min(1.3, s_item))


def _confidence_modifier(confidence: float, accuracy: float) -> float:
    """β_conf: reward calibration, penalise overconfidence on wrong answers.

    confidence and accuracy are both in [0, 1].

    Thresholds (from §7.1.1 of COGNEX-5 Framework Specification):
      cal_error > 0.3   → -0.20  (overconfident on wrong answer)
      |cal_error| < 0.1 → +0.10  (well-calibrated)
      cal_error < -0.3  → -0.05  (very underconfident on right answer)
    """
    cal_error = confidence - accuracy
    if cal_error > 0.3:       # Overconfident on wrong answer
        return -0.2
    if abs(cal_error) < 0.1:  # Well-calibrated
        return 0.1
    if cal_error < -0.3:      # Very underconfident on right answer
        return -0.05
    return 0.0


def _robustness_modifier(original: float, perturbation: float) -> float:
    """β_robust: reward consistency, penalise fragile correctness.

    Thresholds (from §7.1.2 of COGNEX-5 Framework Specification):
      both > 0.5  → +0.10  (robust — consistent across perturbation)
      orig > 0.5, pert < 0.5 → -0.15  (fragile — correctness breaks)
    """
    if original > 0.5 and perturbation > 0.5:
        return 0.1    # Robust
    if original > 0.5 and perturbation < 0.5:
        return -0.15  # Fragile
    return 0.0


# ── Level 2: Task Score ──────────────────────────────────────────────────

def score_task(
    item_scores: list[float],
    transfer_scores: list[float] | None = None,
) -> float:
    """Aggregate item scores into a task-level score.

    Applies consistency modifier (γ_consistency) and transfer modifier
    (γ_transfer).
    """
    if not item_scores:
        return 0.0

    mean_s = statistics.mean(item_scores)

    # γ_consistency  [-0.15, +0.1]
    var = statistics.variance(item_scores) if len(item_scores) > 1 else 0.0
    if var > 0.25:
        gamma_consistency = -0.15
    elif var < 0.05:
        gamma_consistency = 0.1
    else:
        gamma_consistency = 0.0

    # γ_transfer  [0, +0.15]
    gamma_transfer = 0.0
    if transfer_scores:
        gamma_transfer = min(0.15, statistics.mean(transfer_scores) * 0.2)

    return mean_s * (1 + gamma_consistency + gamma_transfer)


# ── Level 3: Faculty Score ───────────────────────────────────────────────

def score_faculty(
    task_scores: list[float],
    task_weights: list[float] | None = None,
) -> float:
    """Weighted aggregation of task scores within a faculty.

    Includes breadth modifier δ_breadth penalising narrow performance.
    """
    if not task_scores:
        return 0.0

    if task_weights is None:
        task_weights = [1.0] * len(task_scores)

    w_sum = sum(task_weights)
    if w_sum == 0:
        return 0.0
    weighted_mean = sum(s * w for s, w in zip(task_scores, task_weights)) / w_sum

    # δ_breadth  [-0.1, +0.1]
    delta_breadth = _breadth_modifier(task_scores)

    return weighted_mean * (1 + delta_breadth)


def _breadth_modifier(scores: list[float]) -> float:
    """Reward breadth; soft penalty for narrow performance.

    Uses a graduated scale instead of a cliff at 0.4 spread:
      spread < 0.15  → +0.10  (broad competence bonus)
      spread ∈ [0.15, 0.30) → +0.05  (slight breadth bonus)
      spread ∈ [0.30, 0.50) →  0.00  (neutral)
      spread ∈ [0.50, 0.70) → -0.05  (mild concentration penalty)
      spread ≥ 0.70  → -0.10  (severe concentration penalty)
    """
    if len(scores) < 2:
        return 0.0
    mn = min(scores)
    mx = max(scores)
    spread = mx - mn
    if spread < 0.15:
        return 0.10
    if spread < 0.30:
        return 0.05
    if spread < 0.50:
        return 0.0
    if spread < 0.70:
        return -0.05
    return -0.10


# ── Level 4: Interaction Score ───────────────────────────────────────────

def compute_integration_gap(
    fis_i: float,
    fis_j: float,
    observed_ixl: float,
    alpha: float = 0.6,
) -> float:
    """Integration Gap Metric for a faculty pair (i, j)."""
    predicted = min(fis_i, fis_j) * alpha + ((fis_i + fis_j) / 2) * (1 - alpha)
    return observed_ixl - predicted


def score_interaction(
    ixl_task_score: float,
    fis_i: float,
    fis_j: float,
) -> float:
    """Level 4: interaction score with integration modifier.

    The IGM is normalised by 0.3 (the expected maximum integration gap
    for well-integrated systems, per §7.4 of the Framework Specification)
    to produce epsilon ∈ [-0.2, +0.2].
    """
    igm = compute_integration_gap(fis_i, fis_j, ixl_task_score)
    epsilon = max(-0.2, min(0.2, igm / 0.3))
    return ixl_task_score * (1 + epsilon)


# ── Level 5: Global CogPrint ────────────────────────────────────────────

def generate_cogprint(
    faculty_scores: dict[str, float],
    interaction_scores: dict[str, float] | None = None,
    igm_values: dict[str, float] | None = None,
    contamination_score: float = 1.0,
    reliability: float = 1.0,
) -> dict[str, Any]:
    """Produce the full CogPrint profile.

    Parameters
    ----------
    contamination_score : float
        Anti-contamination metric in [0, 1].  Defaults to 1.0 (no
        contamination detected).  Should be set from sentinel analysis.
    reliability : float
        Test-retest consistency across perturbation variants in [0, 1].
        Defaults to 1.0.  Should be set from perturbation evaluation.

    CogPrint weights (from §7.5 of Framework Specification):
      0.35  faculty mean + 0.35  interaction mean + 0.15  GCI
      + 0.10  contamination + 0.05  reliability
    """
    interaction_scores = interaction_scores or {}
    igm_values = igm_values or {}

    f_mean = statistics.mean(faculty_scores.values()) if faculty_scores else 0.0
    x_mean = statistics.mean(interaction_scores.values()) if interaction_scores else 0.0
    gci = statistics.mean(igm_values.values()) if igm_values else 0.0

    cognex_score = (
        0.35 * f_mean
        + 0.35 * x_mean
        + 0.15 * gci
        + 0.10 * contamination_score
        + 0.05 * reliability
    )

    return {
        "faculty_vector": faculty_scores,
        "interaction_vector": interaction_scores,
        "igm_vector": igm_values,
        "general_cognitive_integration": round(gci, 4),
        "contamination_resistance": round(contamination_score, 4),
        "reliability": round(reliability, 4),
        "cognex_score": round(cognex_score, 4),
        "version": "cognex5_v1.0",
    }
