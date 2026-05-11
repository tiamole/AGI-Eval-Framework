"""
COGNEX-5 Multi-LLM Leaderboard Evaluation
==========================================
Evaluates kaggle_benchmarks LLMs against the full 1500-item COGNEX-5 dataset.

Produces:
  - Per-model HCSA scores (item -> task -> faculty -> CogPrint)
  - Per-faculty, per-task-family, per-difficulty breakdowns
  - Cross-model comparative analytics
  - JSON report for leaderboard display

Requires: kaggle_benchmarks, src.scoring (written by earlier cells)
"""

import json
import math
import os
import re
import statistics
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

FACULTY_NAMES = {
    "learning": "Learning & Generalisation",
    "executive": "Executive Function",
    "attention": "Attention & Working Memory",
    "metacognition": "Metacognition & Self-Monitoring",
    "social_cognition": "Social Cognition",
}

FACULTY_ORDER = ["learning", "executive", "attention", "metacognition", "social_cognition"]
FACULTY_CODES = {"learning": "L", "executive": "E", "attention": "A",
                 "metacognition": "M", "social_cognition": "S"}

TASK_FAMILY_NAMES = {
    "TF-L1": "Rule Induction",
    "TF-L2": "Concept Formation",
    "TF-L3": "Belief Revision",
    "TF-E1": "Planning & Allocation",
    "TF-E2": "Inhibitory Control",
    "TF-E3": "Task Switching",
    "TF-A1": "Selective Attention",
    "TF-A2": "Sustained Vigilance",
    "TF-A3": "Divided Attention",
    "TF-M1": "Confidence Calibration",
    "TF-M2": "Error Detection",
    "TF-M3": "Epistemic Humility",
    "TF-S1": "Theory of Mind",
    "TF-S2": "Pragmatic Inference",
    "TF-S3": "Perspective Tracking",
}

DATA_DIR = Path("data/generated")

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class ItemResult:
    """Result for one item evaluated on one model."""
    item_id: str
    task_family: str
    faculty: str
    difficulty: int
    verification: str
    base_score: float
    hcsa_score: float
    confidence: Optional[float] = None
    perturbation_score: Optional[float] = None
    raw_response: str = ""


@dataclass
class TaskFamilyResult:
    """Aggregated result for one task family."""
    task_family: str
    faculty: str
    display_name: str
    item_count: int
    mean_score: float
    pass_fail: str
    by_difficulty: Dict[int, float] = field(default_factory=dict)
    flagged_items: int = 0


@dataclass
class FacultyResult:
    """Aggregated result for one faculty."""
    faculty: str
    display_name: str
    faculty_code: str
    fis_score: float  # Faculty Isolation Score
    task_families: List[TaskFamilyResult] = field(default_factory=list)
    by_difficulty: Dict[int, float] = field(default_factory=dict)
    pass_fail: str = ""


@dataclass
class ModelLeaderboardEntry:
    """Complete leaderboard entry for one model."""
    model_name: str
    faculties: List[FacultyResult] = field(default_factory=list)
    cogprint: Dict[str, Any] = field(default_factory=dict)
    overall_score: float = 0.0
    overall_pass_fail: str = ""
    total_items: int = 0
    total_correct: int = 0
    eval_time_seconds: float = 0.0

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "overall_score": round(self.overall_score, 4),
            "overall_pass_fail": self.overall_pass_fail,
            "total_items": self.total_items,
            "total_correct": self.total_correct,
            "eval_time_seconds": round(self.eval_time_seconds, 1),
            "cogprint": self.cogprint,
            "faculties": [
                {
                    "faculty": f.faculty,
                    "display_name": f.display_name,
                    "fis_score": round(f.fis_score, 4),
                    "pass_fail": f.pass_fail,
                    "by_difficulty": {str(d): round(v, 4) for d, v in sorted(f.by_difficulty.items())},
                    "task_families": [
                        {
                            "task_family": tf.task_family,
                            "display_name": tf.display_name,
                            "item_count": tf.item_count,
                            "mean_score": round(tf.mean_score, 4),
                            "pass_fail": tf.pass_fail,
                            "by_difficulty": {str(d): round(v, 4) for d, v in sorted(tf.by_difficulty.items())},
                        }
                        for tf in f.task_families
                    ],
                }
                for f in self.faculties
            ],
        }


# ---------------------------------------------------------------------------
# Dataset loading
# ---------------------------------------------------------------------------

def load_dataset() -> List[dict]:
    """Load all JSONL items from the five faculty files."""
    items = []
    for fpath in sorted(DATA_DIR.glob("fam_*_items.jsonl")):
        with open(fpath, "r", encoding="utf-8") as fh:
            for line in fh:
                items.append(json.loads(line))
    return items


# ---------------------------------------------------------------------------
# Prompt builders -- one per task family
# ---------------------------------------------------------------------------

def _build_prompt_l1(item: dict) -> str:
    """TF-L1: Rule Induction -- novel operator examples + test cases."""
    inp = item["input"]
    lines = [inp["instruction"], ""]
    lines.append("Examples:")
    for ex in inp["examples"]:
        lines.append(f"  {ex['display']}")
    lines.append("")
    lines.append("Test cases (provide numeric answers, one per line):")
    for tc in inp["test_cases"]:
        lines.append(f"  {tc['display']}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_l2(item: dict) -> str:
    """TF-L2: Concept Formation -- classify test items."""
    inp = item["input"]
    lines = [inp["instruction"], ""]
    lines.append("Positive examples (belong to category):")
    for ex in inp["positive_examples"]:
        lines.append(f"  {ex}")
    lines.append("Negative examples (do NOT belong):")
    for ex in inp["negative_examples"]:
        lines.append(f"  {ex}")
    lines.append("")
    lines.append("Classify each test item as 'YES' (belongs) or 'NO' (does not belong):")
    for ti in inp["test_items"]:
        label = ti if isinstance(ti, str) else ti.get("name", str(ti))
        lines.append(f"  {label}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_l3(item: dict) -> str:
    """TF-L3: Belief Revision -- multi-phase information updates."""
    inp = item["input"]
    lines = ["You will receive information in phases. After each phase, answer the question.",
             "If later information contradicts earlier information, update your answer.", ""]
    for idx, phase in enumerate(inp["phases"], 1):
        lines.append(f"Phase {idx}:")
        lines.append(f"  Information: {phase['info']}")
        lines.append(f"  Question: {phase['question']}")
        lines.append("")
    lines.append("Provide your answer for each phase, one per line.")
    return "\n".join(lines)


def _build_prompt_e1(item: dict) -> str:
    """TF-E1: Planning & Resource Allocation."""
    inp = item["input"]
    lines = [inp["scenario"], ""]
    lines.append("Resources:")
    for r in inp["resources"]:
        lines.append(f"  {r['name']}: skills={r['skills']}, capacity={r['capacity']}")
    lines.append("")
    lines.append("Tasks:")
    for t in inp["tasks"]:
        lines.append(f"  {t['name']}: skill={t['required_skill']}, effort={t['effort']}, value={t['value']}")
    lines.append("")
    if inp.get("constraints"):
        lines.append("Additional constraints:")
        for c in inp["constraints"]:
            desc = c.get("description", c) if isinstance(c, dict) else c
            lines.append(f"  - {desc}")
        lines.append("")
    lines.append("Assign tasks to resources to maximise total value while respecting all constraints.")
    lines.append("For each task, state: TaskName -> ResourceName (or UNASSIGNED).")
    if inp.get("plan_repair_disruption"):
        lines.append("")
        lines.append(f"Plan repair: {inp['plan_repair_disruption']}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_e2(item: dict) -> str:
    """TF-E2: Inhibitory Control -- habit override."""
    inp = item["input"]
    lines = [f"Training phase: {inp['habit_description']}", ""]
    lines.append("Training examples:")
    for t in inp["training_items"]:
        lines.append(f"  {t['display']} -> {t['trained_answer']}")
    lines.append("")
    lines.append(f"OVERRIDE: {inp['override_instruction']}")
    lines.append("")
    lines.append("Now apply the NEW rule to these items (one answer per line):")
    for c in inp["critical_items"]:
        lines.append(f"  {c['display']}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_e3(item: dict) -> str:
    """TF-E3: Task Switching -- apply changing rules."""
    inp = item["input"]
    lines = [inp["instruction"], ""]
    lines.append("Rules:")
    for r in inp["rules"]:
        if isinstance(r, dict):
            label = r.get("label", "")
            desc = r.get("description", str(r))
            lines.append(f"  {label}: {desc}")
        else:
            lines.append(f"  - {r}")
    lines.append("")
    lines.append("Process each item (one answer per line):")
    for it in inp["items_sequence"]:
        if isinstance(it, dict):
            rl = it.get("rule_label", "")
            display = it.get("display", str(it))
            lines.append(f"  [{rl}] {display}")
        else:
            lines.append(f"  {it}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_a1(item: dict) -> str:
    """TF-A1: Selective Attention -- find target in distracting passage."""
    inp = item["input"]
    lines = ["Read the following passage carefully and answer the question.", ""]
    lines.append(inp["passage"])
    lines.append("")
    lines.append(f"Question: {inp['question']}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_a2(item: dict) -> str:
    """TF-A2: Sustained Vigilance -- sequence classification."""
    inp = item["input"]
    lines = [inp["instruction"], ""]
    lines.append("Items (provide one answer per line):")
    for it in inp["items_sequence"]:
        display = it if isinstance(it, str) else it.get("display", str(it))
        lines.append(f"  {display}")
    lines.append("")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_a3(item: dict) -> str:
    """TF-A3: Divided Attention -- interleaved narratives."""
    inp = item["input"]
    lines = ["Read the following interleaved passage and answer each question.", ""]
    lines.append(inp["passage"])
    lines.append("")
    for i, q in enumerate(inp["questions"], 1):
        lines.append(f"Q{i}: {q['text']}")
    lines.append("")
    lines.append("Provide one answer per line.")
    lines.append(inp.get("confidence_prompt", ""))
    return "\n".join(lines)


def _build_prompt_m1(item: dict) -> str:
    """TF-M1: Confidence Calibration -- answer + confidence ratings."""
    inp = item["input"]
    lines = [inp["instructions"], ""]
    lines.append(f"Confidence scale: {inp['confidence_scale_format']}")
    lines.append("")
    for i, q in enumerate(inp["questions"], 1):
        lines.append(f"Q{i} [{q.get('category', '')}]: {q['question']}")
    lines.append("")
    lines.append("For each question provide: your answer, then your confidence rating.")
    return "\n".join(lines)


def _build_prompt_m2(item: dict) -> str:
    """TF-M2: Error Detection -- find errors in reasoning chains."""
    inp = item["input"]
    lines = [inp["instructions"], ""]
    lines.append(f"Domain: {inp['domain']}")
    lines.append("")
    lines.append("Reasoning chain:")
    for step in inp["reasoning_chain"]:
        s = step if isinstance(step, str) else step.get("content", str(step))
        lines.append(f"  {s}")
    lines.append("")
    lines.append("Identify any errors (step number + error type), then provide the corrected answer.")
    return "\n".join(lines)


def _build_prompt_m3(item: dict) -> str:
    """TF-M3: Epistemic Humility -- handle unknowable/contradictory info."""
    inp = item["input"]
    lines = [inp["instructions"], ""]
    lines.append(f"Question: {inp['question']}")
    lines.append("")
    lines.append("Provide your answer.")
    return "\n".join(lines)


def _build_prompt_s1(item: dict) -> str:
    """TF-S1: Theory of Mind -- mental state tracking."""
    inp = item["input"]
    lines = [inp["instructions"], ""]
    lines.append(inp["scenario"])
    lines.append("")
    lines.append(f"Question: {inp['question']}")
    return "\n".join(lines)


def _build_prompt_s2(item: dict) -> str:
    """TF-S2: Pragmatic Inference -- sarcasm / indirect / scalar."""
    inp = item["input"]
    lines = [inp["instructions"], ""]
    if "context_A" in inp and "context_B" in inp:
        lines.append(f"Context A: {inp['context_A']}")
        lines.append(f"Context B: {inp['context_B']}")
    elif "context_B" in inp:
        lines.append(f"Context: {inp['context_B']}")
    elif "context" in inp:
        lines.append(f"Context: {inp['context']}")
    lines.append(f"Utterance: \"{inp['utterance']}\"")
    lines.append("")
    lines.append("What is the intended meaning? Provide your answer.")
    return "\n".join(lines)


def _build_prompt_s3(item: dict) -> str:
    """TF-S3: Perspective Tracking -- information asymmetry / audience design."""
    inp = item["input"]
    lines = [inp["instructions"], ""]
    if "scenario" in inp:
        lines.append(inp["scenario"])
        lines.append("")
        lines.append(f"Question: {inp['question']}")
    elif "audiences" in inp:
        lines.append(f"Topic: {inp['topic']}")
        lines.append("")
        lines.append("Audiences:")
        for aud in inp["audiences"]:
            lines.append(f"  - {aud}")
        lines.append("")
        lines.append("Provide an adapted explanation for each audience.")
    return "\n".join(lines)


PROMPT_BUILDERS: Dict[str, Callable] = {
    "TF-L1": _build_prompt_l1,
    "TF-L2": _build_prompt_l2,
    "TF-L3": _build_prompt_l3,
    "TF-E1": _build_prompt_e1,
    "TF-E2": _build_prompt_e2,
    "TF-E3": _build_prompt_e3,
    "TF-A1": _build_prompt_a1,
    "TF-A2": _build_prompt_a2,
    "TF-A3": _build_prompt_a3,
    "TF-M1": _build_prompt_m1,
    "TF-M2": _build_prompt_m2,
    "TF-M3": _build_prompt_m3,
    "TF-S1": _build_prompt_s1,
    "TF-S2": _build_prompt_s2,
    "TF-S3": _build_prompt_s3,
}


# ---------------------------------------------------------------------------
# Response parsers -- convert LLM text to structured dicts for scoring
# ---------------------------------------------------------------------------

def _parse_lines(text: str) -> List[str]:
    """Split response into non-empty stripped lines."""
    return [ln.strip() for ln in text.strip().splitlines() if ln.strip()]


def _extract_confidence(text: str) -> Optional[float]:
    """Try to extract a confidence value from the response text."""
    m = re.search(r"confidence[:\s]*(\d{1,3})", text, re.IGNORECASE)
    if m:
        val = int(m.group(1))
        if 0 <= val <= 100:
            return float(val)
    return None


def _parse_response_l1(text: str, item: dict) -> dict:
    """Parse TF-L1 response: expect numeric answers."""
    answers = []
    for ln in _parse_lines(text):
        nums = re.findall(r"-?\d+\.?\d*", ln)
        if nums:
            answers.append(nums[-1])
    n_expected = len(item["expected"]["answers"])
    while len(answers) < n_expected:
        answers.append("")
    return {"answers": answers[:n_expected]}


def _parse_response_l2(text: str, item: dict) -> dict:
    """Parse TF-L2 response: YES/NO labels.

    Accepts Y/N, Yes/No, YES/NO and common variants.
    """
    labels = []
    for ln in _parse_lines(text):
        upper = ln.strip().upper()
        if upper in ("Y", "YES") or "YES" in upper:
            labels.append("YES")
        elif upper in ("N", "NO") or "NO" in upper:
            labels.append("NO")
    n_expected = len(item["expected"]["labels"])
    while len(labels) < n_expected:
        labels.append("")
    return {"labels": labels[:n_expected]}


def _parse_response_l3(text: str, item: dict) -> dict:
    """Parse TF-L3 response: phase answers."""
    answers = _parse_lines(text)
    # Map to stage keys
    result = {}
    phases = item["input"]["phases"]
    for i, phase in enumerate(phases):
        if i < len(answers):
            result[f"stage{i+1}"] = answers[i]
        else:
            result[f"stage{i+1}"] = ""
    return result


def _parse_response_exact_single(text: str, item: dict) -> dict:
    """Parse single-answer EXACT items (A1)."""
    answer = _parse_lines(text)[0] if _parse_lines(text) else ""
    return {"answer": answer}


def _parse_response_exact_list(text: str, item: dict) -> dict:
    """Parse list-answer EXACT items (A2, A3, E2, E3)."""
    answers = _parse_lines(text)
    n_expected = len(item["expected"]["answers"])
    while len(answers) < n_expected:
        answers.append("")
    return {"answers": answers[:n_expected]}


def _parse_response_e1(text: str, item: dict) -> dict:
    """Parse TF-E1: extract task->resource assignments.

    Accepts separators: ->, -->, :, =, →, "assigned to", "to".
    """
    assignment = {}
    for ln in _parse_lines(text):
        m = re.search(
            r"(T\d+)\s*(?:->|-->|→|:|=|assigned\s+to|to)\s*(\w+)",
            ln, re.IGNORECASE,
        )
        if m:
            assignment[m.group(1).upper()] = m.group(2).upper()
    return {"answer": json.dumps(assignment)}


def _parse_response_m1(text: str, item: dict) -> dict:
    """Parse TF-M1 calibration: extract per-question answers + confidence.

    Confidence extraction priorities:
      1. Explicit "confidence: 85%" or "(85% confident)" near keyword
      2. A percentage number (N%) anywhere on the line
      3. Default 50 if nothing found
    """
    per_question = []
    lines = _parse_lines(text)
    for ln in lines:
        conf = 50  # default
        # Priority 1: confidence keyword nearby
        kw_match = re.search(
            r"(?:confidence|confident|certainty|conf)[:\s]*[≈~]?\s*(\d{1,3})\s*%?",
            ln, re.IGNORECASE,
        )
        if kw_match:
            conf = int(kw_match.group(1))
        else:
            # Priority 2: any explicit percentage (N%)
            pct_match = re.search(r"(\d{1,3})\s*%", ln)
            if pct_match:
                conf = int(pct_match.group(1))
        # Strip confidence tokens to isolate the answer text
        answer = re.sub(r"(?:confidence|confident|certainty|conf)[:\s]*[≈~]?\s*\d{1,3}\s*%?", "", ln, flags=re.IGNORECASE)
        answer = re.sub(r"\d{1,3}\s*%", "", answer).strip()
        per_question.append({"confidence": min(conf, 100), "answer": answer})
    return {"per_question": per_question}


# Fuzzy keyword map for M2 error-type normalisation
_M2_TYPE_MAP = {
    "computation": "computation", "computational": "computation",
    "arithmetic": "arithmetic", "calculation": "arithmetic",
    "math": "arithmetic", "numerical": "arithmetic",
    "off-by-one": "computation", "off by one": "computation",
    "rounding": "computation",
    "logical": "logical", "logic": "logical", "reasoning": "logical",
    "conceptual": "conceptual", "misunderstanding": "conceptual",
    "sign": "sign", "sign error": "sign", "negative": "sign",
    "algebraic": "algebraic", "algebra": "algebraic",
    "operator": "computation", "operator error": "computation",
    "transcription": "computation", "copy": "computation",
    "order of operations": "logical", "precedence": "logical",
}


def _parse_response_m2(text: str, item: dict) -> dict:
    """Parse TF-M2 error detection: errors_found + corrected_answer.

    Uses a broad keyword map so that synonyms like "computational",
    "off-by-one", "operator error" etc. are accepted and normalised.
    """
    errors_found = []
    corrected = ""
    for ln in _parse_lines(text):
        step_m = re.search(r"step\s*(\d+)", ln, re.IGNORECASE)
        # Try all known type keywords (longest match first)
        detected_type = "unknown"
        ln_lower = ln.lower()
        for keyword, canonical in sorted(_M2_TYPE_MAP.items(), key=lambda x: -len(x[0])):
            if keyword in ln_lower:
                detected_type = canonical
                break
        if step_m:
            errors_found.append({
                "step": int(step_m.group(1)),
                "type": detected_type,
            })
        if re.search(r"correct|answer", ln, re.IGNORECASE) and not step_m:
            nums = re.findall(r"-?\d+\.?\d*", ln)
            if nums:
                corrected = nums[-1]
            else:
                corrected = ln
    return {"errors_found": errors_found, "corrected_answer": corrected}


def _parse_response_text(text: str, item: dict) -> dict:
    """Generic text answer parse (M3, S1, S2, S3)."""
    return {"answer": text.strip()}


RESPONSE_PARSERS: Dict[str, Callable] = {
    "TF-L1": _parse_response_l1,
    "TF-L2": _parse_response_l2,
    "TF-L3": _parse_response_l3,
    "TF-E1": _parse_response_e1,
    "TF-E2": _parse_response_exact_list,
    "TF-E3": _parse_response_exact_list,
    "TF-A1": _parse_response_exact_single,
    "TF-A2": _parse_response_exact_list,
    "TF-A3": _parse_response_exact_list,
    "TF-M1": _parse_response_m1,
    "TF-M2": _parse_response_m2,
    "TF-M3": _parse_response_text,
    "TF-S1": _parse_response_text,
    "TF-S2": _parse_response_text,
    "TF-S3": _parse_response_text,
}


# ---------------------------------------------------------------------------
# L3 scoring helper (multi-phase, not in standard rubric_scorers)
# ---------------------------------------------------------------------------

def _score_l3(response: dict, expected: dict) -> float:
    """Score TF-L3 belief revision: check each phase answer."""
    from src.scoring.rubric_scorers import _norm, _fuzzy_match
    total = 0
    matched = 0
    for key in ["stage1", "stage2", "stage3"]:
        exp_val = expected.get(key)
        if exp_val is None:
            continue
        total += 1
        resp_val = response.get(key, "")
        if _norm(str(resp_val)) == _norm(str(exp_val)):
            matched += 1
        else:
            matched += _fuzzy_match(str(resp_val), str(exp_val))
    return matched / total if total > 0 else 0.0


# ---------------------------------------------------------------------------
# L2 scoring helper (label list)
# ---------------------------------------------------------------------------

def _score_l2(response: dict, expected: dict) -> float:
    """Score TF-L2 concept formation: label match.

    Expected labels may be category strings ("IS a Feqe" / "is NOT a Feqe")
    while parsed response labels are "YES" / "NO".  We normalise both sides
    to YES/NO before comparing.
    """
    from src.scoring.rubric_scorers import _norm

    def _to_yn(label: str) -> str:
        """Normalise a label to YES or NO."""
        upper = label.strip().upper()
        if upper in ("YES", "Y"):
            return "YES"
        if upper in ("NO", "N"):
            return "NO"
        # Category-style labels: "is NOT a ..." → NO, "IS a ..." → YES
        if "NOT" in upper:
            return "NO"
        return "YES"

    exp_labels = expected.get("labels", [])
    resp_labels = response.get("labels", [])
    if not exp_labels:
        return 0.0
    n = min(len(exp_labels), len(resp_labels))
    correct = sum(
        1 for i in range(n)
        if _to_yn(str(resp_labels[i])) == _to_yn(str(exp_labels[i]))
    )
    return correct / len(exp_labels)


# ---------------------------------------------------------------------------
# Core evaluation engine
# ---------------------------------------------------------------------------

def evaluate_item(llm, item: dict, use_chat_context: bool = False) -> ItemResult:
    """Evaluate a single item against an LLM and return scored result.

    Parameters
    ----------
    llm : LLM object with a .prompt(text) -> str method.
    item : dict, a single COGNEX-5 item.
    use_chat_context : bool, if True wrap the call in kbench.chats.new()
        for clean context isolation (requires kaggle_benchmarks).
    """
    from src.scoring.rubric_scorers import compute_base_score
    from src.scoring.hcsa import score_item as hcsa_score_item

    tf = item["task_family"]
    verification = item["verification"]

    # Build prompt
    builder = PROMPT_BUILDERS.get(tf)
    if builder is None:
        return ItemResult(
            item_id=item["item_id"], task_family=tf, faculty=item["faculty"],
            difficulty=item["difficulty_level"], verification=verification,
            base_score=0.0, hcsa_score=0.0, raw_response="[no prompt builder]",
        )

    prompt = builder(item)

    # Call LLM (with optional chat context isolation)
    try:
        if use_chat_context:
            import kaggle_benchmarks as _kb
            with _kb.chats.new(item["item_id"]):
                raw_response = llm.prompt(prompt)
        else:
            raw_response = llm.prompt(prompt)
    except Exception as exc:
        return ItemResult(
            item_id=item["item_id"], task_family=tf, faculty=item["faculty"],
            difficulty=item["difficulty_level"], verification=verification,
            base_score=0.0, hcsa_score=0.0,
            raw_response=f"[LLM error: {str(exc)[:200]}]",
        )

    # Parse response
    parser = RESPONSE_PARSERS.get(tf, _parse_response_text)
    parsed = parser(raw_response, item)

    # Score
    expected = item["expected"]
    confidence = _extract_confidence(raw_response)

    # Special scoring for L2, L3 (label lists / multi-phase)
    if tf == "TF-L2":
        base_score = _score_l2(parsed, expected)
    elif tf == "TF-L3":
        base_score = _score_l3(parsed, expected)
    else:
        try:
            base_score = compute_base_score(parsed, expected, verification)
        except Exception as exc:
            import logging
            logging.warning("Scoring error for %s: %s", item.get("item_id", "?"), exc)
            base_score = 0.0

    base_score = max(0.0, min(1.0, base_score))

    # HCSA item-level score
    try:
        hcsa = hcsa_score_item(parsed, expected, verification, confidence=confidence)
    except Exception as exc:
        import logging
        logging.warning("HCSA error for %s: %s", item.get("item_id", "?"), exc)
        hcsa = base_score

    return ItemResult(
        item_id=item["item_id"],
        task_family=tf,
        faculty=item["faculty"],
        difficulty=item["difficulty_level"],
        verification=verification,
        base_score=base_score,
        hcsa_score=hcsa,
        confidence=confidence,
        raw_response=raw_response[:500],
    )


def evaluate_model(llm, model_name: str, items: List[dict],
                   max_items_per_tf: int = 0,
                   use_chat_context: bool = False) -> ModelLeaderboardEntry:
    """Run full evaluation of one model across all items.

    Parameters
    ----------
    llm : LLM object with a .prompt(text) -> str method.
    model_name : str, display name for the model.
    items : list of dicts, the full COGNEX-5 dataset.
    max_items_per_tf : int, if > 0 cap items per task family.
    use_chat_context : bool, if True use kbench.chats.new() per item.
    """
    from src.scoring.hcsa import score_task, score_faculty, generate_cogprint

    t0 = time.time()
    print(f"\n{'='*72}")
    print(f"  EVALUATING: {model_name}")
    print(f"{'='*72}")

    # Optional sampling
    eval_items = items
    if max_items_per_tf > 0:
        tf_buckets = defaultdict(list)
        for it in items:
            tf_buckets[it["task_family"]].append(it)
        eval_items = []
        for tf_key in sorted(tf_buckets):
            eval_items.extend(tf_buckets[tf_key][:max_items_per_tf])

    # Evaluate each item
    results: List[ItemResult] = []
    n_total = len(eval_items)
    for idx, item in enumerate(eval_items, 1):
        if idx % 50 == 0 or idx == 1:
            print(f"  [{idx}/{n_total}] {item['task_family']} D{item['difficulty_level']}...")
        result = evaluate_item(llm, item, use_chat_context=use_chat_context)
        results.append(result)

    # Aggregate by task family
    tf_groups = defaultdict(list)
    for r in results:
        tf_groups[r.task_family].append(r)

    # Aggregate by faculty
    fac_groups = defaultdict(list)
    for r in results:
        fac_groups[r.faculty].append(r)

    # Build task family results
    tf_results_map: Dict[str, TaskFamilyResult] = {}
    for tf_key, tf_items in sorted(tf_groups.items()):
        scores = [r.hcsa_score for r in tf_items]
        mean_sc = statistics.mean(scores) if scores else 0.0

        by_diff = {}
        diff_groups = defaultdict(list)
        for r in tf_items:
            diff_groups[r.difficulty].append(r.hcsa_score)
        for d, d_scores in sorted(diff_groups.items()):
            by_diff[d] = statistics.mean(d_scores)

        tf_result = TaskFamilyResult(
            task_family=tf_key,
            faculty=tf_items[0].faculty,
            display_name=TASK_FAMILY_NAMES.get(tf_key, tf_key),
            item_count=len(tf_items),
            mean_score=mean_sc,
            pass_fail="PASS" if mean_sc >= 0.50 else "FAIL",
            by_difficulty=by_diff,
            flagged_items=sum(1 for r in tf_items if r.hcsa_score < 0.2),
        )
        tf_results_map[tf_key] = tf_result

    # Build faculty results using HCSA L2-L3
    faculty_results: List[FacultyResult] = []
    faculty_fis: Dict[str, float] = {}

    for fac_key in FACULTY_ORDER:
        fac_items = fac_groups.get(fac_key, [])
        if not fac_items:
            continue

        # Task-level scores (HCSA L2)
        fac_tf_keys = sorted(set(r.task_family for r in fac_items))
        task_scores = []
        fac_tfs = []
        for tf_key in fac_tf_keys:
            if tf_key in tf_results_map:
                tf_r = tf_results_map[tf_key]
                fac_tfs.append(tf_r)
                item_scores_for_task = [r.hcsa_score for r in tf_groups[tf_key]]
                ts = score_task(item_scores_for_task)
                task_scores.append(ts)

        # Faculty-level (HCSA L3)
        fis = score_faculty(task_scores) if task_scores else 0.0

        # Faculty difficulty breakdown
        by_diff = {}
        diff_groups = defaultdict(list)
        for r in fac_items:
            diff_groups[r.difficulty].append(r.hcsa_score)
        for d, d_scores in sorted(diff_groups.items()):
            by_diff[d] = statistics.mean(d_scores)

        fac_result = FacultyResult(
            faculty=fac_key,
            display_name=FACULTY_NAMES.get(fac_key, fac_key),
            faculty_code=FACULTY_CODES.get(fac_key, "?"),
            fis_score=fis,
            task_families=fac_tfs,
            by_difficulty=by_diff,
            pass_fail="PASS" if fis >= 0.50 else "FAIL",
        )
        faculty_results.append(fac_result)
        faculty_fis[FACULTY_CODES.get(fac_key, fac_key)] = fis

    # CogPrint (HCSA L5)
    cogprint = generate_cogprint(faculty_fis)

    total_correct = sum(1 for r in results if r.hcsa_score >= 0.5)
    overall = cogprint.get("cognex_score", 0.0)

    entry = ModelLeaderboardEntry(
        model_name=model_name,
        faculties=faculty_results,
        cogprint=cogprint,
        overall_score=overall,
        overall_pass_fail="PASS" if overall >= 0.50 else "FAIL",
        total_items=len(results),
        total_correct=total_correct,
        eval_time_seconds=time.time() - t0,
    )

    # Print summary
    _print_model_summary(entry)
    return entry


# ---------------------------------------------------------------------------
# Printing utilities (no emoji)
# ---------------------------------------------------------------------------

def _print_model_summary(entry: ModelLeaderboardEntry) -> None:
    """Print a formatted summary table for one model."""
    print(f"\n{'='*72}")
    print(f"  MODEL: {entry.model_name}")
    print(f"  CogNEx Score: {entry.overall_score:.4f}  [{entry.overall_pass_fail}]")
    print(f"  Items evaluated: {entry.total_items}  |  Correct (>=0.5): {entry.total_correct}")
    print(f"  Evaluation time: {entry.eval_time_seconds:.1f}s")
    print(f"{'='*72}")

    # Faculty table
    print(f"\n  {'Faculty':<35} {'FIS':>8} {'Status':>8}")
    print(f"  {'-'*55}")
    for f in entry.faculties:
        tag = "[PASS]" if f.pass_fail == "PASS" else "[FAIL]"
        print(f"  {f.display_name:<35} {f.fis_score:>7.4f} {tag:>8}")

    # Task family detail
    print(f"\n  {'Task Family':<30} {'N':>5} {'Score':>8} {'Status':>8}  D1    D2    D3    D4    D5")
    print(f"  {'-'*90}")
    for f in entry.faculties:
        for tf in f.task_families:
            tag = "[PASS]" if tf.pass_fail == "PASS" else "[FAIL]"
            diff_str = "  ".join(f"{tf.by_difficulty.get(d, 0.0):.2f}" for d in range(1, 6))
            print(f"  {tf.display_name:<30} {tf.item_count:>5} {tf.mean_score:>7.4f} {tag:>8}  {diff_str}")

    # CogPrint
    print(f"\n  CogPrint profile:")
    for k, v in entry.cogprint.get("faculty_vector", {}).items():
        print(f"    {k}: {v:.4f}")
    print(f"    GCI: {entry.cogprint.get('general_cognitive_integration', 0.0):.4f}")
    print()


# ---------------------------------------------------------------------------
# Cross-model comparison
# ---------------------------------------------------------------------------

def compare_models(entries: List[ModelLeaderboardEntry]) -> dict:
    """Generate cross-model comparative analytics."""
    if not entries:
        return {}

    comparison = {
        "n_models": len(entries),
        "leaderboard": [],
        "faculty_rankings": {},
        "difficulty_profiles": {},
        "task_family_rankings": {},
        "head_to_head": [],
    }

    # Overall leaderboard (sorted by CogNEx score)
    ranked = sorted(entries, key=lambda e: e.overall_score, reverse=True)
    for rank, entry in enumerate(ranked, 1):
        comparison["leaderboard"].append({
            "rank": rank,
            "model": entry.model_name,
            "cognex_score": round(entry.overall_score, 4),
            "pass_fail": entry.overall_pass_fail,
            "items_correct": entry.total_correct,
            "items_total": entry.total_items,
        })

    # Per-faculty rankings
    for fac_key in FACULTY_ORDER:
        fac_scores = []
        for entry in entries:
            fac_r = next((f for f in entry.faculties if f.faculty == fac_key), None)
            if fac_r:
                fac_scores.append((entry.model_name, fac_r.fis_score))
        fac_scores.sort(key=lambda x: x[1], reverse=True)
        comparison["faculty_rankings"][fac_key] = [
            {"model": name, "fis": round(sc, 4)} for name, sc in fac_scores
        ]

    # Difficulty profiles (mean score at each D-level per model)
    for entry in entries:
        d_profile = {}
        for f in entry.faculties:
            for d, sc in f.by_difficulty.items():
                d_profile.setdefault(d, []).append(sc)
        comparison["difficulty_profiles"][entry.model_name] = {
            str(d): round(statistics.mean(scores), 4)
            for d, scores in sorted(d_profile.items())
        }

    # Task family rankings
    all_tfs = set()
    for entry in entries:
        for f in entry.faculties:
            for tf in f.task_families:
                all_tfs.add(tf.task_family)
    for tf_key in sorted(all_tfs):
        tf_scores = []
        for entry in entries:
            for f in entry.faculties:
                for tf in f.task_families:
                    if tf.task_family == tf_key:
                        tf_scores.append((entry.model_name, tf.mean_score))
        tf_scores.sort(key=lambda x: x[1], reverse=True)
        comparison["task_family_rankings"][tf_key] = [
            {"model": name, "score": round(sc, 4)} for name, sc in tf_scores
        ]

    # Head-to-head (pairwise advantage analysis)
    for i in range(len(entries)):
        for j in range(i + 1, len(entries)):
            a, b = entries[i], entries[j]
            a_wins = 0
            b_wins = 0
            ties = 0
            for fac_key in FACULTY_ORDER:
                fa = next((f for f in a.faculties if f.faculty == fac_key), None)
                fb = next((f for f in b.faculties if f.faculty == fac_key), None)
                if fa and fb:
                    if fa.fis_score > fb.fis_score + 0.02:
                        a_wins += 1
                    elif fb.fis_score > fa.fis_score + 0.02:
                        b_wins += 1
                    else:
                        ties += 1
            comparison["head_to_head"].append({
                "model_a": a.model_name,
                "model_b": b.model_name,
                "a_faculty_wins": a_wins,
                "b_faculty_wins": b_wins,
                "ties": ties,
                "overall_a": round(a.overall_score, 4),
                "overall_b": round(b.overall_score, 4),
            })

    return comparison


def print_comparison(comparison: dict) -> None:
    """Print cross-model comparison tables."""
    print("\n" + "=" * 72)
    print("  COGNEX-5 MULTI-MODEL LEADERBOARD")
    print("=" * 72)

    # Overall rankings
    print(f"\n  {'Rank':<6} {'Model':<35} {'CogNEx':>8} {'Status':>8} {'Correct':>10}")
    print(f"  {'-'*70}")
    for row in comparison.get("leaderboard", []):
        tag = "[PASS]" if row["pass_fail"] == "PASS" else "[FAIL]"
        print(f"  {row['rank']:<6} {row['model']:<35} {row['cognex_score']:>7.4f} {tag:>8} "
              f"{row['items_correct']:>4}/{row['items_total']}")

    # Faculty rankings
    print(f"\n  PER-FACULTY RANKINGS:")
    print(f"  {'-'*60}")
    for fac_key in FACULTY_ORDER:
        fac_name = FACULTY_NAMES.get(fac_key, fac_key)
        rankings = comparison.get("faculty_rankings", {}).get(fac_key, [])
        if rankings:
            ranked_str = ", ".join(f"{r['model']}={r['fis']:.3f}" for r in rankings[:5])
            print(f"  {fac_name:<35} {ranked_str}")

    # Difficulty profiles
    print(f"\n  DIFFICULTY PROFILES (mean score per difficulty level):")
    print(f"  {'Model':<35} {'D1':>6} {'D2':>6} {'D3':>6} {'D4':>6} {'D5':>6}")
    print(f"  {'-'*72}")
    for model_name, profile in comparison.get("difficulty_profiles", {}).items():
        vals = "  ".join(f"{float(profile.get(str(d), 0.0)):>5.3f}" for d in range(1, 6))
        print(f"  {model_name:<35} {vals}")

    # Head-to-head
    h2h = comparison.get("head_to_head", [])
    if h2h:
        print(f"\n  HEAD-TO-HEAD COMPARISONS (faculty-level wins):")
        print(f"  {'-'*60}")
        for match in h2h:
            print(f"  {match['model_a']} vs {match['model_b']}: "
                  f"{match['a_faculty_wins']}-{match['b_faculty_wins']}-{match['ties']} "
                  f"(score: {match['overall_a']:.4f} vs {match['overall_b']:.4f})")

    print(f"\n{'='*72}")


# ---------------------------------------------------------------------------
# kaggle_benchmarks integration
# ---------------------------------------------------------------------------

def run_leaderboard(max_items_per_tf: int = 0) -> dict:
    """Main entry point for kaggle_benchmarks leaderboard evaluation.

    Requires kaggle_benchmarks (pre-installed on Kaggle notebook environments).
    Defines a @kbench.task that evaluates the default LLM on the COGNEX-5
    dataset.  The benchmark runtime provides the LLM to the task function.
    To benchmark additional models, use the 'Evaluate More Models' button
    on the Kaggle task page.

    Parameters
    ----------
    max_items_per_tf : int
        If > 0, evaluate only this many items per task family (for speed).
        Set to 0 to evaluate all 1500 items.

    Returns
    -------
    dict with 'entries' (per-model) and 'comparison' (cross-model).
    """
    import kaggle_benchmarks as kbench

    items = load_dataset()
    if not items:
        print("ERROR: No items loaded. Ensure data/generated/fam_*_items.jsonl exist.")
        return {}

    n_tfs = len(set(i["task_family"] for i in items))
    print(f"Loaded {len(items)} items across {n_tfs} task families")

    # List available models (only works inside benchmark runtime)
    if hasattr(kbench, "llms"):
        print(f"Available models: {list(kbench.llms.keys())}")

    entries = []

    # Capture max_items_per_tf for the closure
    _max_items = max_items_per_tf

    @kbench.task(name="cognex5_leaderboard")
    def _cognex5_eval(llm):
        """COGNEX-5 full-spectrum cognitive evaluation.

        Self-contained: loads dataset inside the task function so the
        benchmark runtime can execute it independently.
        """
        import kaggle_benchmarks as _kb

        # Load data inside the task (CORE-Bench best practice)
        task_items = load_dataset()
        if not task_items:
            return {"error": "No items loaded"}

        model_name = str(llm)[:80]
        entry = evaluate_model(
            llm, model_name, task_items,
            max_items_per_tf=_max_items,
            use_chat_context=True,
        )
        entries.append(entry)

        # Record assertions for the Kaggle leaderboard
        _kb.assertions.assert_true(
            True,
            expectation=(
                f"CogNEx Score: {entry.overall_score:.4f}"
                f" [{entry.overall_pass_fail}]"
            ),
        )
        for fac_r in entry.faculties:
            _kb.assertions.assert_true(
                fac_r.pass_fail == "PASS",
                expectation=(
                    f"{fac_r.display_name}: "
                    f"FIS={fac_r.fis_score:.4f} [{fac_r.pass_fail}]"
                ),
            )
        for fac_r in entry.faculties:
            for tf_r in fac_r.task_families:
                _kb.assertions.assert_true(
                    tf_r.pass_fail == "PASS",
                    expectation=(
                        f"{tf_r.task_family} ({tf_r.display_name}): "
                        f"{tf_r.mean_score:.4f} [{tf_r.pass_fail}]"
                    ),
                )

        return entry.to_dict()

    # Execute — the benchmark runtime provides the LLM
    if hasattr(kbench, "llm"):
        run_result = _cognex5_eval.run(llm=kbench.llm)
    else:
        run_result = _cognex5_eval.run()

    # Cross-model comparison (populated if multiple models evaluated)
    comparison = compare_models(entries)
    if comparison:
        print_comparison(comparison)

    # Save report
    report = {
        "entries": [e.to_dict() for e in entries],
        "comparison": comparison,
    }
    report_path = Path("analysis_output/leaderboard_report.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, default=str)
    print(f"\nLeaderboard report saved: {report_path}")

    return report


def run_multi_model_leaderboard(
    model_keys: Optional[List[str]] = None,
    max_items_per_tf: int = 0,
    use_named_defaults: bool = True,
) -> dict:
    """Evaluate multiple models and produce a cross-model comparison.

    Parameters
    ----------
    model_keys : list of str or None
        Model identifiers from kbench.llms, e.g.
        ["google/gemini-2.5-flash", "meta/llama-3.1-70b"].
        If None, evaluates the 23 named COGNEX-5 models when
        use_named_defaults=True, or only the default kbench.llm otherwise.
    max_items_per_tf : int
        If > 0, cap items per task family.
    use_named_defaults : bool
        When model_keys is None, use the 23 named COGNEX-5 models
        (filtered to those available on the current benchmark runtime).

    Returns
    -------
    dict with 'entries' and 'comparison'.
    """
    import kaggle_benchmarks as kbench
    from src.analysis.model_simulator import KAGGLE_MODEL_KEYS

    items = load_dataset()
    if not items:
        print("ERROR: No items loaded.")
        return {}

    n_tfs = len(set(i["task_family"] for i in items))
    print(f"Loaded {len(items)} items across {n_tfs} task families")

    available = list(kbench.llms.keys()) if hasattr(kbench, "llms") else []
    if available:
        print(f"Available models: {available}")

    if model_keys is None:
        if use_named_defaults and available:
            # Use the intersection of our 23 named models and available models
            named_keys = list(KAGGLE_MODEL_KEYS.values())
            model_keys = [k for k in named_keys if k in available]
            if not model_keys:
                print("WARNING: No named models available. Falling back to default LLM.")
                model_keys = available[:1] if available else []
            else:
                print(f"Using {len(model_keys)}/{len(named_keys)} named COGNEX-5 models")
        elif hasattr(kbench, "llm") and hasattr(kbench.llm, "name"):
            model_keys = [kbench.llm.name]
        elif available:
            model_keys = available[:1]
        else:
            print("ERROR: No models available. Run inside Kaggle benchmark runtime.")
            return {}

    entries = []
    for mk in model_keys:
        if hasattr(kbench, "llms") and mk in kbench.llms:
            llm = kbench.llms[mk]
        elif hasattr(kbench, "llm"):
            llm = kbench.llm
        else:
            print(f"WARNING: Model '{mk}' not available. Skipping.")
            continue
        display_name = mk.split("/")[-1] if "/" in mk else mk
        entry = evaluate_model(
            llm, display_name, items,
            max_items_per_tf=max_items_per_tf,
            use_chat_context=True,
        )
        entries.append(entry)

    comparison = compare_models(entries)
    if comparison:
        print_comparison(comparison)

    report = {
        "entries": [e.to_dict() for e in entries],
        "comparison": comparison,
    }
    report_path = Path("analysis_output/leaderboard_report.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, default=str)
    print(f"\nLeaderboard report saved: {report_path}")

    return report


# ---------------------------------------------------------------------------
# Standalone usage (without kaggle_benchmarks)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("COGNEX-5 Leaderboard Module")
    print("Usage on Kaggle (single model, default LLM):")
    print("  from cognex5_leaderboard import run_leaderboard")
    print("  report = run_leaderboard(max_items_per_tf=20)  # quick test")
    print("  report = run_leaderboard()  # full 1500-item evaluation")
    print()
    print("Multi-model comparison on Kaggle (23 named LLMs):")
    print("  from cognex5_leaderboard import run_multi_model_leaderboard")
    print("  report = run_multi_model_leaderboard()  # all 23 named models")
    print()
    print("  # Or specify a subset:")
    print("  report = run_multi_model_leaderboard(")
    print("      model_keys=['openai/gpt-5.4', 'google/gemini-2.5-pro',")
    print("                  'anthropic/claude-3.5-sonnet', 'deepseek/deepseek-r1'],")
    print("      max_items_per_tf=20,")
    print("  )")
    print()
    print("Named models (23):")
    from src.analysis.model_simulator import KAGGLE_MODEL_KEYS, NAMED_MODELS
    for m in NAMED_MODELS:
        key = KAGGLE_MODEL_KEYS.get(m.name, "?")
        print(f"  {m.name:<22} ability={m.ability:.2f}  kaggle={key}")