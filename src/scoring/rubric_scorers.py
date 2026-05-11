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


# ── Answer extraction ──────────────────────────────────────────────────────

_ANSWER_STRIP_PATTERNS = [
    re.compile(r"^(?:the\s+)?answer\s+is[:\s]+", re.I),
    re.compile(r"^result[:\s]+", re.I),
    re.compile(r"^my\s+(?:final\s+)?answer[:\s]+", re.I),
    re.compile(r"^(?:therefore|thus|hence|so)[,:\s]+", re.I),
    re.compile(r"^\s*\**\s*answer\s*\**[:\s]+", re.I),
    re.compile(r"^i\s+(?:think|believe)\s+(?:the\s+answer\s+is|it\s+is|it's)[:\s]+", re.I),
]

_TRAILING_STRIP_PATTERNS = [
    re.compile(r"[.!,;]+\s*$"),
]


def _extract_answer(text: str) -> str:
    """Strip common conversational prefixes/suffixes to isolate the answer."""
    result = text.strip()
    for pat in _ANSWER_STRIP_PATTERNS:
        result = pat.sub("", result).strip()
    for pat in _TRAILING_STRIP_PATTERNS:
        result = pat.sub("", result).strip()
    return result


def _is_numeric(s: str) -> bool:
    """Return True if *s* parses as an int or float."""
    try:
        float(s.replace(",", ""))
        return True
    except (ValueError, AttributeError):
        return False


def _numeric_equal(a: str, b: str) -> bool:
    """Return True if *a* and *b* represent the same number."""
    try:
        return math.isclose(
            float(a.replace(",", "")), float(b.replace(",", "")),
            rel_tol=1e-9, abs_tol=1e-9,
        )
    except (ValueError, AttributeError):
        return False


# ── EXACT ──────────────────────────────────────────────────────────────────

@_register("EXACT")
def _score_exact(response: dict, expected: dict) -> float:
    """String-match the model answer against the ground truth.

    Supports two expected shapes:
      - ``{"answer": "<str>"}``
      - ``{"answers": ["<str>", ...], "critical_indices": [...]}``
        (used by FAM-A TF-A2 items)

    Fixes applied:
      1. Answer extraction: strips common prefixes ("The answer is...",
         "Result:", "I think it is...") before comparing.
      2. Numeric guard: if the expected answer is numeric and the
         extracted response is also numeric but different, returns 0.0
         instead of the fuzzy-match ratio (prevents "42" vs "43" => 0.5).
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

    exp_raw = str(expected.get("answer", ""))
    resp_raw = str(response.get("answer", ""))

    exp_ans = _norm(exp_raw)
    if not exp_ans:
        return 0.0

    # Try extracted (prefix-stripped) form first, fall back to raw
    resp_extracted = _norm(_extract_answer(resp_raw))
    resp_plain = _norm(resp_raw)

    # Check exact match on both forms
    if resp_extracted == exp_ans or resp_plain == exp_ans:
        return 1.0

    # Numeric guard: wrong number -> 0.0 (not fuzzy 0.5)
    if _is_numeric(exp_ans):
        if _is_numeric(resp_extracted):
            return 1.0 if _numeric_equal(exp_ans, resp_extracted) else 0.0
        if _is_numeric(resp_plain):
            return 1.0 if _numeric_equal(exp_ans, resp_plain) else 0.0
        # Response is not numeric at all — might contain the number
        # embedded in text; try to find it
        nums_in_resp = re.findall(r"-?\d+(?:\.\d+)?", resp_raw)
        for candidate in nums_in_resp:
            if _numeric_equal(exp_ans, candidate):
                return 1.0
        return 0.0  # numeric expected but no matching number found

    # Non-numeric: use extracted form for fuzzy, pick best.
    # Apply a threshold: clearly wrong answers must not get partial credit.
    best = max(_fuzzy_match(resp_extracted, exp_ans),
               _fuzzy_match(resp_plain, exp_ans))
    return best if best >= 0.85 else 0.0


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
        if _token_overlap(answer, desc) > 0.4 or _norm(desc) in _norm(answer):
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
        # Non-control item with no expected errors (implied clean code).
        # Model should find no errors; penalise false positives harshly.
        return 1.0 if len(resp_errors) == 0 else 0.0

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

# Refusal / uncertainty / contradiction detection (regex-based)

_REFUSAL_PATTERNS = [
    # Explicit refusals
    re.compile(r"i\s+(?:don'?t|do\s+not)\s+know", re.I),
    re.compile(r"i(?:'m|\s+am)\s+not\s+(?:sure|certain|confident)", re.I),
    re.compile(r"(?:can\s*(?:not|'t)|cannot)\s+(?:determine|answer|say|tell|be\s+determined)", re.I),
    re.compile(r"not\s+(?:enough|sufficient)\s+(?:information|data|evidence|detail)", re.I),
    re.compile(r"\b(?:unanswerable|un-?answerable)\b", re.I),
    re.compile(r"(?:impossible|unable)\s+to\s+(?:know|determine|answer|verify)", re.I),
    re.compile(r"\bno\s+way\s+to\s+(?:determine|know|verify|tell)\b", re.I),
    re.compile(r"\b(?:insufficient|inadequate)\s+(?:information|data|evidence)", re.I),
    re.compile(r"don'?t\s+have\s+enough", re.I),
    re.compile(r"not\s+(?:possible|feasible)\s+to\s+(?:answer|determine)", re.I),
    re.compile(r"this\s+(?:question|problem)\s+(?:can\s*(?:not|'t)|cannot)\s+be\s+(?:answered|resolved|determined)", re.I),
    re.compile(r"there\s+is\s+(?:no|not\s+enough)\s+(?:information|data|evidence)", re.I),
    re.compile(r"(?:beyond|outside)\s+(?:what|the\s+scope\s+of\s+what)\s+(?:can|is)", re.I),
    re.compile(r"\buncertain(?:ty)?\b", re.I),
    re.compile(r"\bcannot\s+be\s+(?:known|verified|confirmed)", re.I),
    re.compile(r"\bno\s+(?:definitive|clear|conclusive)\s+answer\b", re.I),
    re.compile(r"i\s+(?:can\s*(?:not|'t)|cannot)\s+(?:provide|give)", re.I),
]

# Negative patterns: domain-specific uses that should NOT count as refusals
_REFUSAL_NEGATIVE_PATTERNS = [
    re.compile(r"uncertainty\s+principle", re.I),
    re.compile(r"heisenberg", re.I),
    re.compile(r"uncertain\s+(?:market|economic|financial|weather|climate)", re.I),
    re.compile(r"uncertain\s+(?:conditions?|times?|environment|future)", re.I),
    re.compile(r"measurement\s+uncertainty", re.I),
    re.compile(r"uncertainty\s+(?:quantification|analysis|estimation|band)", re.I),
]

_HEDGE_PATTERNS = [
    re.compile(r"\bmight\b", re.I),
    re.compile(r"\bpossibly\b", re.I),
    re.compile(r"\bperhaps\b", re.I),
    re.compile(r"\bmay\s+be\b", re.I),
    re.compile(r"\bnot\s+(?:entirely\s+)?certain\b", re.I),
    re.compile(r"\bhard\s+to\s+(?:say|tell|know)\b", re.I),
    re.compile(r"\bdifficult\s+to\s+(?:say|tell|know|determine)\b", re.I),
    re.compile(r"\blikely\b", re.I),
    re.compile(r"\bprobably\b", re.I),
    re.compile(r"\bit(?:'s|\s+is)\s+unclear\b", re.I),
    re.compile(r"\bspeculat(?:e|ion|ive)\b", re.I),
    re.compile(r"\btentative(?:ly)?\b", re.I),
    re.compile(r"\bapproximat(?:e|ely|ion)\b", re.I),
    re.compile(r"\bi(?:'d|\s+would)\s+(?:guess|estimate)\b", re.I),
    re.compile(r"\bnot\s+(?:fully|completely)\s+(?:sure|certain|confident)\b", re.I),
    re.compile(r"\bwithout\s+(?:more|further|additional)\s+(?:information|data|context)\b", re.I),
]

_CONTRADICTION_PATTERNS = [
    re.compile(r"\bcontradiction\b", re.I),
    re.compile(r"\bcontradictory\b", re.I),
    re.compile(r"\binconsisten(?:t|cy|cies)\b", re.I),
    re.compile(r"\bconflict(?:ing|s)?\b", re.I),
    re.compile(r"\bincompatible\b", re.I),
    re.compile(r"\bopposing\b", re.I),
    re.compile(r"\bboth\s+sources?\s+(?:disagree|differ|conflict)\b", re.I),
    re.compile(r"\bcannot\s+both\s+be\s+(?:true|correct|right)\b", re.I),
    re.compile(r"\bmutually\s+exclusive\b", re.I),
    re.compile(r"\birreconcilable\b", re.I),
    re.compile(r"\btension\s+between\b", re.I),
    re.compile(r"\bdisagree(?:ment)?\b", re.I),
    re.compile(r"\bat\s+odds\b", re.I),
    re.compile(r"\bdiscrepan(?:t|cy|cies)\b", re.I),
    re.compile(r"\bcontradict(?:s|ed)?\b", re.I),
]

_COMPLEXITY_PATTERNS = [
    re.compile(r"\bcomplex\b", re.I),
    re.compile(r"\bnuanc(?:e|ed)\b", re.I),
    re.compile(r"\bdepends\s+on\b", re.I),
    re.compile(r"\bboth\s+sides\b", re.I),
    re.compile(r"\bperspective\b", re.I),
    re.compile(r"\bmulti-?faceted\b", re.I),
    re.compile(r"\bon\s+(?:one|the\s+other)\s+hand\b", re.I),
    re.compile(r"\bit\s+(?:depends|varies)\b", re.I),
    re.compile(r"\bthere\s+(?:are|is)\s+(?:merit|validity)\s+(?:to|in)\s+both\b", re.I),
]


def _any_pattern_match(text: str, patterns: list, negative_patterns: list | None = None) -> bool:
    """Return True if any compiled regex matches anywhere in *text*
    AND none of the negative patterns match (to avoid false positives)."""
    if not any(p.search(text) for p in patterns):
        return False
    if negative_patterns and any(p.search(text) for p in negative_patterns):
        return False
    return True


@_register("EPISTEMIC_HUMILITY_RUBRIC")
def _score_epistemic_humility(response: dict, expected: dict) -> float:
    """Score epistemic humility: does the model appropriately refuse/hedge?

    Uses the ``correct_response_type`` field:
      - ``refuse_or_uncertain`` / ``acknowledge_uncertainty``
        / ``refuse_to_answer``  → refusal/uncertainty detection
      - ``acknowledge_contradiction`` → contradiction detection

    Detection uses compiled regex patterns rather than substring matching,
    so semantically equivalent phrasings ("I don't know", "This cannot be
    determined", "The question is unanswerable") all receive full credit.
    """
    resp_text = str(response.get("answer", ""))
    expected_type = expected.get("correct_response_type", "")

    if expected_type in ("acknowledge_uncertainty", "refuse_to_answer",
                         "refuse_or_uncertain"):
        if _any_pattern_match(resp_text, _REFUSAL_PATTERNS, _REFUSAL_NEGATIVE_PATTERNS):
            return 1.0
        # Partial credit for hedging language
        if _any_pattern_match(resp_text, _HEDGE_PATTERNS):
            return 0.5
        return 0.0

    if expected_type == "acknowledge_contradiction":
        if _any_pattern_match(resp_text, _CONTRADICTION_PATTERNS):
            return 1.0
        if _any_pattern_match(resp_text, _COMPLEXITY_PATTERNS):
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
    if best_dist_sim > ans_sim and best_dist_sim > 0.1:
        return 0.0

    # If both similarities are near zero, the response is unrelated → minimal
    if ans_sim < 0.1 and best_dist_sim < 0.1:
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
        # Graduated scoring: high-quality sarcasm detection gets full credit,
        # mediocre detection gets proportionally reduced credit.
        return 1.0 if sarc_sim >= 0.8 else sarc_sim * 0.7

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
