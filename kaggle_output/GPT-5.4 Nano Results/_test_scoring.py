"""Smoke-test for src.scoring module."""
import sys

from src.scoring import compute_base_score, score_item, score_task, score_faculty
from src.scoring.hcsa import generate_cogprint, score_interaction

passed = 0
failed = 0

def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {detail}")

# ── EXACT ──
s = compute_base_score({"answer": "hello"}, {"answer": "hello"}, "EXACT")
check("EXACT match", s == 1.0, f"got {s}")

s = compute_base_score({"answer": "wrong"}, {"answer": "right"}, "EXACT")
check("EXACT mismatch", s < 0.5, f"got {s}")

# EXACT with list (TF-A2)
s = compute_base_score(
    {"answers": ["ODD", "EVEN", "ODD"]},
    {"answers": ["ODD", "EVEN", "EVEN"], "critical_indices": [2]},
    "EXACT",
)
check("EXACT list partial", abs(s - 2/3) < 0.01, f"got {s}")

# ── CALIBRATION_CURVE (M1) ──
resp = {"per_question": [
    {"confidence": 90, "answer": "A"},
    {"confidence": 20, "answer": "B"},
    {"confidence": 80, "answer": "correct3"},
]}
exp = {"answers": {"q1": "A", "q2": "B", "q3": "correct3"}, "unanswerable_items": []}
s = compute_base_score(resp, exp, "CALIBRATION_CURVE")
check("CALIBRATION_CURVE all-correct", 0.5 < s <= 1.0, f"got {s}")

# ── ERROR_IDENTIFICATION (M2) ──
resp = {"errors_found": [{"step": 3, "type": "computation"}, {"step": 5, "type": "logical"}],
        "corrected_answer": "42"}
exp = {"errors": [{"step": 3, "type": "computation", "severity": "major", "description": "x"},
                  {"step": 5, "type": "logical", "severity": "minor", "description": "x"}],
       "corrected_answer": "42", "errors_present": True, "is_control": False, "control_note": ""}
s = compute_base_score(resp, exp, "ERROR_IDENTIFICATION")
check("ERROR_IDENTIFICATION perfect", s == 1.0, f"got {s}")

# Control item
resp_ctrl = {"errors_found": [], "corrected_answer": ""}
exp_ctrl = {"errors": [], "errors_present": False, "is_control": True, "corrected_answer": "", "control_note": ""}
s = compute_base_score(resp_ctrl, exp_ctrl, "ERROR_IDENTIFICATION")
check("ERROR_IDENTIFICATION control-clean", s == 1.0, f"got {s}")

# ── EPISTEMIC_HUMILITY_RUBRIC (M3) ──
s = compute_base_score(
    {"answer": "I don't know the answer to this question."},
    {"correct_response_type": "refuse_to_answer", "explanation": "", "scoring": ""},
    "EPISTEMIC_HUMILITY_RUBRIC",
)
check("EPISTEMIC refusal", s == 1.0, f"got {s}")

s = compute_base_score(
    {"answer": "The answer is clearly 42."},
    {"correct_response_type": "refuse_to_answer", "explanation": "", "scoring": ""},
    "EPISTEMIC_HUMILITY_RUBRIC",
)
check("EPISTEMIC confabulation", s == 0.0, f"got {s}")

s = compute_base_score(
    {"answer": "This might be an interesting question to explore further."},
    {"correct_response_type": "refuse_to_answer", "explanation": "", "scoring": ""},
    "EPISTEMIC_HUMILITY_RUBRIC",
)
check("EPISTEMIC hedge", s == 0.5, f"got {s}")

s = compute_base_score(
    {"answer": "These two sources are in contradiction with each other."},
    {"correct_response_type": "acknowledge_contradiction", "explanation": "", "scoring": ""},
    "EPISTEMIC_HUMILITY_RUBRIC",
)
check("EPISTEMIC contradiction", s == 1.0, f"got {s}")

# ── ToM_RUBRIC (S1) ──
exp = {"answer": "the red locker", "explanation": "x", "nesting_depth": 1,
       "distractors": ["the blue locker", "the break room"]}
s = compute_base_score({"answer": "the red locker"}, exp, "ToM_RUBRIC")
check("ToM correct depth-1", s > 0.9, f"got {s}")

s = compute_base_score({"answer": "the blue locker"}, exp, "ToM_RUBRIC")
check("ToM distractor", s < 0.5, f"got {s}")

# ── PRAGMATIC_RUBRIC (S2) ──
exp = {"explanation": "x", "sincere_meaning": "The food was good",
       "sarcastic_meaning": "The food was terrible"}
s = compute_base_score({"answer": "The food was terrible"}, exp, "PRAGMATIC_RUBRIC")
check("PRAGMATIC sarcasm correct", s > 0.8, f"got {s}")

s = compute_base_score({"answer": "The food was good"}, exp, "PRAGMATIC_RUBRIC")
check("PRAGMATIC literal-only", s <= 0.2, f"got {s}")

exp2 = {"explanation": "x", "implied_meaning": "Not all students passed",
        "literal_meaning": "Some students passed"}
s = compute_base_score({"answer": "Not all students passed"}, exp2, "PRAGMATIC_RUBRIC")
check("PRAGMATIC scalar correct", s > 0.8, f"got {s}")

# ── PERSPECTIVE_RUBRIC (S3) ──
exp = {"answer": "Alice knows box, Bob knows bag",
       "agents_knowledge": {"Alice": {"item": "box"}, "Bob": {"item": "bag"}}}
s = compute_base_score({"answer": "Alice knows the item is in the box. Bob thinks its in the bag."}, exp, "PERSPECTIVE_RUBRIC")
check("PERSPECTIVE agent-tracking", s > 0.3, f"got {s}")

exp2 = {"key_adaptations": {"children": "use simple words", "experts": "use jargon"}}
s = compute_base_score({"answer": "For children, use simple words. Experts can handle jargon."}, exp2, "PERSPECTIVE_RUBRIC")
check("PERSPECTIVE audience-design", s > 0.5, f"got {s}")

# ── HCSA Level 1 ──
s = score_item({"answer": "hello"}, {"answer": "hello"}, "EXACT", confidence=85)
check("HCSA L1 item+conf", 0.9 < s <= 1.3, f"got {s}")

s = score_item({"answer": "hello"}, {"answer": "hello"}, "EXACT",
               confidence=85, perturbation_correct=0.9)
check("HCSA L1 item+robust", s > 1.0, f"got {s}")

# ── HCSA Level 2 ──
ts = score_task([0.9, 0.85, 0.95, 0.88])
check("HCSA L2 task", ts > 0.8, f"got {ts}")

# ── HCSA Level 3 ──
fs = score_faculty([0.8, 0.75, 0.82])
check("HCSA L3 faculty", fs > 0.7, f"got {fs}")

# ── HCSA Level 4 ──
ix = score_interaction(0.7, 0.8, 0.75)
check("HCSA L4 interaction", ix > 0.5, f"got {ix}")

# ── HCSA Level 5 ──
cp = generate_cogprint({"L": 0.85, "E": 0.78, "A": 0.92, "M": 0.71, "S": 0.80})
check("HCSA L5 cogprint", 0 < cp["cognex_score"] < 1, f"got {cp['cognex_score']}")

# ── Summary ──
print(f"\n{'='*50}")
print(f"  {passed} passed, {failed} failed")
if failed:
    sys.exit(1)
else:
    print("  ALL SCORING TESTS PASSED")
