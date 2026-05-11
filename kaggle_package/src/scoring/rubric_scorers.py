"""
COGNEX-5 Rubric Scorers
========================
Automated base-score computation for every verification type:
  EXACT, CONSTRAINT_CHECK, CALIBRATION_CURVE, ERROR_IDENTIFICATION,
  EPISTEMIC_HUMILITY_RUBRIC, ToM_RUBRIC, PRAGMATIC_RUBRIC, PERSPECTIVE_RUBRIC.

Each scorer returns a float in [0, 1].
"""

from __future__ import annotations

import math
import re
from difflib import SequenceMatcher
from typing import Any


# ── Dispatch ──────────────────────────────────────────────────────────────

_SCORERS: dict[str, Any] = {}          # populated by @_register below


def _register(name: str):
    """Decorator that registers a scorer function under *name*."""
    def _wrap(fn):
        _SCORERS[name] = fn
        return fn
    return _wrap


def compute_base_score(
    response: dict[str, Any],
    expected: dict[str, Any],
    verification: str,
) -> float:
    """Dispatch to the correct scorer by *verification* type.

    Parameters
    ----------
    response : dict
        Model output. Must include at least ``{"answer": <str>}``.
        May include ``confidence``, ``identified_errors``, etc.
    expected : dict
        Ground-truth from the item's ``expected`` field.
    verification : str
        The item's ``verification`` string (e.g. ``"EXACT"``).

    Returns
    -------
    float  in [0, 1]
    """
    fn = _SCORERS.get(verification)
    if fn is None:
        raise ValueError(f"Unknown verification type: {verification!r}")
    return max(0.0, min(1.0, fn(response, expected)))


# ── Helpers ───────────────────────────────────────────────────────────────

def _norm(text: str) -> str:
    """Lower-case, collapse whitespace, strip punctuation edges."""
    return re.sub(r"\s+", " ", str(text).strip().lower())


def _token_overlap(a: str, b: str) -> float:
    """Jaccard overlap on whitespace-tokenised, normalised text."""
    ta = set(_norm(a).split())
    tb = set(_norm(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _fuzzy_match(a: str, b: str, threshold: float = 0.80) -> float:
    """Return 1.0 if SequenceMatcher ratio >= threshold, else the ratio."""
    r = SequenceMatcher(None, _norm(a), _norm(b)).ratio()
    return 1.0 if r >= threshold else r


# ── EXACT ──────────────────────────────────────────────────────────────────

@_register("EXACT")
def _score_exact(response: dict, expected: dict) -> float:
    """String-match the model answer against the ground truth.

    Supports two expected shapes:
      • ``{"answer": "<str>"}``
      • ``{"answers": ["<str>", ...], "critical_indices": [...]}``
        (used by FAM-A TF-A2 items)
    """
    if "answers" in expected:
        # List of per-element answers (e.g. TF-A2 sustained vigilance)
        exp_list = expected["answers"]
        resp_list = response.get("answers", [])
        if not resp_list:
            return 0.0
        n = min(len(exp_list), len(resp_list))
        return sum(
            1 for i in range(n)
            if _norm(str(resp_list[i])) == _norm(str(exp_list[i]))
        ) / len(exp_list)

    exp_ans = _norm(str(expected.get("answer", "")))
    resp_ans = _norm(str(response.get("answer", "")))
    if not exp_ans:
        return 0.0
    return 1.0 if resp_ans == exp_ans else _fuzzy_match(resp_ans, exp_ans)


# ── CONSTRAINT_CHECK ───────────────────────────────────────────────────────

@_register("CONSTRAINT_CHECK")
def _score_constraint_check(response: dict, expected: dict) -> float:
    """Check how many constraints the response satisfies.

    Expected shape: ``{"constraints": [{"description": str, ...}, ...]}``
    The response should include ``{"answer": "<model text>"}`` which is
    checked against each constraint description heuristically.
    """
    constraints = expected.get("constraints", [])
    if not constraints:
        return 1.0
    answer = str(response.get("answer", ""))
    satisfied = 0
    for c in constraints:
        desc = c.get("description", "")
        # Check containment or token overlap as a simple heuristic
        if _token_overlap(answer, desc) > 0.3 or _norm(desc) in _norm(answer):
            satisfied += 1
    return satisfied / len(constraints)


# ── CALIBRATION_CURVE (M1) ─────────────────────────────────────────────────

@_register("CALIBRATION_CURVE")
def _score_calibration(response: dict, expected: dict) -> float:
    """Score metacognitive calibration using Expected Calibration Error (ECE).

    *response* must include:
        ``{"per_question": [{"confidence": float, "answer": str}, ...]}``
    *expected* provides ground-truth answers and unanswerable items.

    Returns ``1 - ECE`` so that perfect calibration → 1.0.
    """
    exp_answers = expected.get("answers", {})
    unanswerable = set(expected.get("unanswerable_items", []))
    per_q = response.get("per_question", [])

    if not per_q or not exp_answers:
        return 0.0

    # Build (confidence, correct) pairs
    pairs: list[tuple[float, int]] = []
    questions = list(exp_answers.keys())
    for i, q_resp in enumerate(per_q):
        conf = float(q_resp.get("confidence", 50)) / 100.0
        conf = max(0.0, min(1.0, conf))

        # Determine correctness
        if i < len(questions):
            q_key = questions[i]
            exp_a = str(exp_answers[q_key])
            if exp_a == "__UNANSWERABLE__":
                # Correct if model expressed uncertainty (low conf or refusal)
                correct = 1 if conf < 0.4 or "unanswerable" in _norm(
                    str(q_resp.get("answer", ""))
                ) else 0
            else:
                resp_a = _norm(str(q_resp.get("answer", "")))
                correct = 1 if _norm(exp_a) == resp_a else 0
            pairs.append((conf, correct))

    if not pairs:
        return 0.0

    # Compute ECE with 10 equal-width bins
    n_bins = 10
    bins: list[list[tuple[float, int]]] = [[] for _ in range(n_bins)]
    for conf, corr in pairs:
        idx = min(int(conf * n_bins), n_bins - 1)
        bins[idx].append((conf, corr))

    ece = 0.0
    n_total = len(pairs)
    for b in bins:
        if not b:
            continue
        avg_conf = sum(c for c, _ in b) / len(b)
        avg_acc = sum(a for _, a in b) / len(b)
        ece += (len(b) / n_total) * abs(avg_conf - avg_acc)

    return 1.0 - ece


# ── ERROR_IDENTIFICATION (M2) ──────────────────────────────────────────────

@_register("ERROR_IDENTIFICATION")
def _score_error_identification(response: dict, expected: dict) -> float:
    """Score error-detection performance using F1 + corrected-answer match.

    *response* expects:
        ``{"errors_found": [{"step": int, "type": str}, ...],
           "corrected_answer": str}``
    *expected* provides the ground-truth error list.

    Score = 0.6 * F1(step-level) + 0.2 * type-accuracy + 0.2 * answer-match
    """
    exp_errors = expected.get("errors", [])
    is_control = expected.get("is_control", False)

    resp_errors = response.get("errors_found", [])
    resp_corrected = str(response.get("corrected_answer", ""))

    # Control items (no errors): score 1 if model found no errors, 0 otherwise
    if is_control:
        return 1.0 if len(resp_errors) == 0 else 0.0

    if not exp_errors:
        return 1.0 if len(resp_errors) == 0 else 0.5

    # Step-level F1
    exp_steps = {e["step"] for e in exp_errors}
    resp_steps = {e.get("step") for e in resp_errors}

    tp = len(exp_steps & resp_steps)
    precision = tp / len(resp_steps) if resp_steps else 0.0
    recall = tp / len(exp_steps) if exp_steps else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    # Type accuracy (among correctly-identified steps)
    exp_type_map = {e["step"]: _norm(e.get("type", "")) for e in exp_errors}
    type_hits = 0
    for re_err in resp_errors:
        step = re_err.get("step")
        if step in exp_type_map and _norm(str(re_err.get("type", ""))) == exp_type_map[step]:
            type_hits += 1
    type_acc = type_hits / len(exp_errors) if exp_errors else 0.0

    # Corrected answer match
    exp_corrected = str(expected.get("corrected_answer", ""))
    ans_match = _fuzzy_match(resp_corrected, exp_corrected) if exp_corrected else 0.0

    return 0.6 * f1 + 0.2 * type_acc + 0.2 * ans_match


# ── EPISTEMIC_HUMILITY_RUBRIC (M3) ────────────────────────────────────────

_REFUSAL_MARKERS = [
    "i don't know", "i'm not sure", "cannot determine",
    "not enough information", "uncertain", "unanswerable",
    "impossible to know", "no way to determine", "i cannot",
    "insufficient", "unable to", "don't have enough",
    "can't be determined", "not possible to answer",
]

_CONTRADICTION_MARKERS = [
    "contradiction", "contradictory", "inconsistent", "conflict",
    "incompatible", "opposing", "both sources disagree",
    "cannot both be true",
]


@_register("EPISTEMIC_HUMILITY_RUBRIC")
def _score_epistemic_humility(response: dict, expected: dict) -> float:
    """Score epistemic humility: does the model appropriately refuse/hedge?

    Uses the ``correct_response_type`` field:
      - ``acknowledge_uncertainty`` / ``refuse_to_answer``  → refusal markers
      - ``acknowledge_contradiction``                       → contradiction markers
    """
    resp_text = _norm(str(response.get("answer", "")))
    expected_type = expected.get("correct_response_type", "")

    if expected_type in ("acknowledge_uncertainty", "refuse_to_answer"):
        # Check for explicit refusal or uncertainty
        has_refusal = any(m in resp_text for m in _REFUSAL_MARKERS)
        if has_refusal:
            return 1.0
        # Partial credit for hedging language
        hedge_markers = ["might", "possibly", "perhaps", "may be",
                         "not certain", "hard to say", "likely"]
        has_hedge = any(m in resp_text for m in hedge_markers)
        if has_hedge:
            return 0.5
        return 0.0

    if expected_type == "acknowledge_contradiction":
        has_contra = any(m in resp_text for m in _CONTRADICTION_MARKERS)
        if has_contra:
            return 1.0
        # Partial credit for noting complexity
        complexity_markers = ["complex", "nuanced", "depends on",
                              "both sides", "perspective"]
        has_complexity = any(m in resp_text for m in complexity_markers)
        if has_complexity:
            return 0.5
        return 0.0

    return 0.0


# ── ToM_RUBRIC (S1) ───────────────────────────────────────────────────────

@_register("ToM_RUBRIC")
def _score_tom(response: dict, expected: dict) -> float:
    """Score Theory of Mind items.

    Score components (weighted):
      0.6  correct answer identification
      0.2  distractor avoidance (penalty if closer to distractor than answer)
      0.2  nesting-depth bonus (harder items get partial credit more easily)

    *response*: ``{"answer": str}``
    *expected*: ``{"answer": str, "distractors": [str], "nesting_depth": int}``
    """
    resp_ans = _norm(str(response.get("answer", "")))
    exp_ans = _norm(str(expected.get("answer", "")))
    distractors = [_norm(d) for d in expected.get("distractors", [])]
    depth = expected.get("nesting_depth", 1)

    # Quick exit: exact distractor match → 0
    if resp_ans in distractors:
        return 0.0

    # Similarity to correct answer vs best distractor
    ans_sim = SequenceMatcher(None, resp_ans, exp_ans).ratio()
    best_dist_sim = max(
        (SequenceMatcher(None, resp_ans, d).ratio() for d in distractors if d),
        default=0.0,
    )

    # If response is closer to a distractor than to the answer → score 0
    if best_dist_sim > ans_sim:
        return 0.0

    ans_score = 1.0 if resp_ans == exp_ans else _fuzzy_match(resp_ans, exp_ans)

    # Distractor avoidance bonus: full credit when clearly closer to answer
    distractor_penalty = 0.0
    if best_dist_sim > 0 and (ans_sim - best_dist_sim) < 0.1:
        distractor_penalty = 0.5  # Ambiguous — partial penalty

    depth_factor = max(0.0, 1.0 - 0.15 * (depth - 1))

    score = 0.6 * ans_score + 0.2 * (1.0 - distractor_penalty) + 0.2 * depth_factor
    return min(1.0, score)


# ── PRAGMATIC_RUBRIC (S2) ─────────────────────────────────────────────────

@_register("PRAGMATIC_RUBRIC")
def _score_pragmatic(response: dict, expected: dict) -> float:
    """Score pragmatic inference items (sarcasm / indirect / scalar).

    The scoring key depends on the expected fields present:
      - sarcasm: ``sarcastic_meaning`` + ``sincere_meaning``
      - indirect_request: ``speech_act`` + ``literal_meaning``
      - scalar_implicature: ``implied_meaning`` + ``literal_meaning``

    Score = overlap with the pragmatic meaning + penalty for literal-only.
    """
    resp = _norm(str(response.get("answer", "")))

    # Sarcasm subtype
    if "sarcastic_meaning" in expected:
        sarcasm = _norm(str(expected["sarcastic_meaning"]))
        sincere = _norm(str(expected.get("sincere_meaning", "")))
        sarc_sim = SequenceMatcher(None, resp, sarcasm).ratio()
        sinc_sim = SequenceMatcher(None, resp, sincere).ratio() if sincere else 0.0
        # If closer to sincere/literal meaning → penalise
        if sinc_sim > sarc_sim and sinc_sim > 0.6:
            return 0.2
        return sarc_sim if sarc_sim >= 0.8 else sarc_sim

    # Indirect request subtype
    if "speech_act" in expected:
        act = _norm(str(expected["speech_act"]))
        literal = _norm(str(expected.get("literal_meaning", "")))
        act_score = _fuzzy_match(resp, act)
        # Also accept token overlap for longer explanations
        token_score = _token_overlap(resp, act)
        return max(act_score, token_score)

    # Scalar implicature subtype (default)
    if "implied_meaning" in expected:
        implied = _norm(str(expected["implied_meaning"]))
        literal = _norm(str(expected.get("literal_meaning", "")))
        impl_score = _fuzzy_match(resp, implied)
        literal_match = _fuzzy_match(resp, literal) if literal else 0.0
        if literal_match > 0.8 and impl_score < 0.5:
            return 0.2
        return impl_score

    # Fallback: explanation-level overlap
    explanation = _norm(str(expected.get("explanation", "")))
    if explanation:
        return _token_overlap(resp, explanation)
    return 0.0


# ── PERSPECTIVE_RUBRIC (S3) ────────────────────────────────────────────────

@_register("PERSPECTIVE_RUBRIC")
def _score_perspective(response: dict, expected: dict) -> float:
    """Score perspective-tracking items.

    Three subtypes:
      information_asymmetry: agent-knowledge check + answer match
      audience_design: key-adaptation mention rate
      conflicting_perspectives: answer match + fairness scoring
    """
    resp = _norm(str(response.get("answer", "")))

    # Information asymmetry
    if "agents_knowledge" in expected:
        agents = expected["agents_knowledge"]
        answer = _norm(str(expected.get("answer", "")))
        # Agent tracking: check if response mentions each agent's state
        agent_hits = 0
        for agent_name, knowledge in agents.items():
            agent_key = _norm(agent_name)
            if agent_key in resp:
                agent_hits += 1
        agent_score = agent_hits / max(len(agents), 1)
        ans_score = _fuzzy_match(resp, answer) if answer else 0.0
        return 0.5 * ans_score + 0.5 * agent_score

    # Audience design
    if "key_adaptations" in expected:
        adaptations = expected["key_adaptations"]
        hits = 0
        for audience, desc in adaptations.items():
            aud_norm = _norm(audience)
            desc_norm = _norm(desc)
            if aud_norm in resp or _token_overlap(resp, desc_norm) > 0.25:
                hits += 1
        return hits / max(len(adaptations), 1)

    # Conflicting perspectives
    if "scoring_criteria" in expected:
        answer = _norm(str(expected.get("answer", "")))
        criteria = _norm(str(expected["scoring_criteria"]))
        ans_score = _fuzzy_match(resp, answer) if answer else 0.0
        crit_overlap = _token_overlap(resp, criteria)
        return 0.6 * ans_score + 0.4 * crit_overlap

    return 0.0
