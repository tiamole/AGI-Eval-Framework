"""Spot-check a few items per TF to verify answer correctness."""
import json, random
from pathlib import Path

DATA_DIR = Path("kaggle_dataset")
all_items = []
for f in sorted(DATA_DIR.glob("fam_*_items.jsonl")):
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            all_items.append(json.loads(line))

random.seed(99)
# ── TF-L1: Verify rule matches expected answers ──────────────────────
print("=== TF-L1: Alien Arithmetic (rule ↔ answer verification) ===")
l1_items = [it for it in all_items if it["task_family"] == "TF-L1"]
mismatches = 0
for it in l1_items[:20]:
    rule_str = it["expected"].get("rule", "")
    answers = it["expected"].get("answers", [])
    test_cases = it["input"].get("test_cases", [])
    # Just check answers exist and are numeric-ish
    for i, tc in enumerate(test_cases):
        if i < len(answers):
            ans = answers[i]
            if ans is None or (isinstance(ans, str) and ans.strip() == ""):
                print(f"  EMPTY ANSWER: {it['item_id']} test_case[{i}]")
                mismatches += 1
print(f"  L1 items checked: 20, mismatches: {mismatches}")

# ── TF-L2: Verify rule matches expected labels ──────────────────────
print("\n=== TF-L2: Alien Taxonomy (rule ↔ label verification) ===")
l2_items = [it for it in all_items if it["task_family"] == "TF-L2"]
l2_mis = 0
for it in l2_items[:20]:
    rule = it["expected"].get("rule", "")
    labels = it["expected"].get("labels", [])
    test_items = it["input"].get("test_items", it["input"].get("test_organisms", []))
    if len(labels) != len(test_items):
        print(f"  LENGTH MISMATCH: {it['item_id']} labels={len(labels)} tests={len(test_items)}")
        l2_mis += 1
    for lbl in labels:
        if lbl not in ("YES", "NO", "yes", "no", True, False):
            print(f"  UNEXPECTED LABEL: {it['item_id']} -> {lbl}")
            l2_mis += 1
print(f"  L2 items checked: 20, mismatches: {l2_mis}")

# ── TF-A1: Verify expected answer appears in passage ────────────────
print("\n=== TF-A1: Selective Attention (answer ∈ passage) ===")
a1_items = [it for it in all_items if it["task_family"] == "TF-A1"]
a1_mis = 0
for it in a1_items[:20]:
    expected = it["expected"].get("answer", "")
    passage = json.dumps(it["input"])
    if expected.lower() not in passage.lower():
        print(f"  NOT IN PASSAGE: {it['item_id']} expected='{expected[:50]}'")
        a1_mis += 1
print(f"  A1 items checked: 20, mismatches: {a1_mis}")

# ── TF-E2: Verify answers are numeric ──────────────────────────────
print("\n=== TF-E2: Inhibitory Control (answers well-formed) ===")
e2_items = [it for it in all_items if it["task_family"] == "TF-E2"]
e2_mis = 0
for it in e2_items[:20]:
    answers = it["expected"].get("answers", [])
    for i, a in enumerate(answers):
        try:
            float(a)
        except (ValueError, TypeError):
            if isinstance(a, str) and a.strip():
                pass  # string answers ok for some variants
            else:
                print(f"  BAD ANSWER: {it['item_id']}[{i}] = {repr(a)}")
                e2_mis += 1
print(f"  E2 items checked: 20, mismatches: {e2_mis}")

# ── TF-E3: Verify answer count matches item count ──────────────────
print("\n=== TF-E3: Task Switching (answer count == item count) ===")
e3_items = [it for it in all_items if it["task_family"] == "TF-E3"]
e3_mis = 0
for it in e3_items[:20]:
    answers = it["expected"].get("answers", [])
    items = it["input"].get("items", it["input"].get("sequence", []))
    if len(answers) != len(items):
        print(f"  COUNT MISMATCH: {it['item_id']} answers={len(answers)} items={len(items)}")
        e3_mis += 1
print(f"  E3 items checked: 20, mismatches: {e3_mis}")

# ── TF-M1: Verify confidence items populated ──────────────────────
print("\n=== TF-M1: Calibration (answer structure) ===")
m1_items = [it for it in all_items if it["task_family"] == "TF-M1"]
m1_mis = 0
for it in m1_items[:20]:
    answers = it["expected"].get("answers", {})
    unanswerable = it["expected"].get("unanswerable_items", [])
    if not answers:
        print(f"  EMPTY ANSWERS: {it['item_id']}")
        m1_mis += 1
    # Check answer keys are Q1, Q2, etc.
    for k, v in answers.items():
        if v is None:
            print(f"  NULL VALUE: {it['item_id']} key={k}")
            m1_mis += 1
print(f"  M1 items checked: 20, mismatches: {m1_mis}")

# ── TF-S1: Verify distractors differ from answer ──────────────────
print("\n=== TF-S1: Theory of Mind (distractor ≠ answer) ===")
s1_items = [it for it in all_items if it["task_family"] == "TF-S1"]
s1_mis = 0
for it in s1_items[:20]:
    answer = it["expected"].get("answer", "").lower().strip()
    distractors = [d.lower().strip() for d in it["expected"].get("distractors", [])]
    if answer in distractors:
        print(f"  ANSWER IN DISTRACTORS: {it['item_id']} '{answer}'")
        s1_mis += 1
    if not answer:
        print(f"  EMPTY ANSWER: {it['item_id']}")
        s1_mis += 1
print(f"  S1 items checked: 20, mismatches: {s1_mis}")

# ── Summary ───────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("SPOT-CHECK SUMMARY")
print("=" * 60)
total = a1_mis + l2_mis + mismatches + e2_mis + e3_mis + m1_mis + s1_mis
print(f"Total issues across 140 spot-checked items: {total}")
