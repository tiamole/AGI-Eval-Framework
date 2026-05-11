"""Comprehensive dataset audit for COGNEX-5 benchmark."""
import json, collections, random, statistics, sys
from pathlib import Path

DATA_DIR = Path("kaggle_dataset")
files = sorted(DATA_DIR.glob("fam_*_items.jsonl"))

all_items = []
for f in files:
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            all_items.append(json.loads(line))

print(f"Total items: {len(all_items)}")
print(f"Files: {[f.name for f in files]}")
print()

# ── 1. Required fields ──────────────────────────────────────────────────
required = ["item_id", "task_family", "faculty", "difficulty",
            "verification_type", "input", "expected_output"]
missing = collections.Counter()
for it in all_items:
    for r in required:
        if r not in it:
            missing[r] += 1
if missing:
    print(f"FAIL: MISSING FIELDS: {dict(missing)}")
else:
    print("PASS: All required fields present in every item.")

# ── 2. Distribution by faculty ──────────────────────────────────────────
fac_counts = collections.Counter(it["faculty"] for it in all_items)
print(f"\nBy faculty: {dict(sorted(fac_counts.items()))}")

# ── 3. Distribution by task family ──────────────────────────────────────
tf_counts = collections.Counter(it["task_family"] for it in all_items)
print("\nBy task_family:")
for tf, c in sorted(tf_counts.items()):
    print(f"  {tf}: {c}")

# ── 4. Distribution by difficulty ───────────────────────────────────────
diff_counts = collections.Counter(it["difficulty"] for it in all_items)
print(f"\nBy difficulty: {dict(sorted(diff_counts.items()))}")

# Per TF x difficulty
print("\nDifficulty distribution per TF:")
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    d_dist = collections.Counter(it["difficulty"] for it in tf_items)
    print(f"  {tf}: {dict(sorted(d_dist.items()))}")

# ── 5. Verification types ──────────────────────────────────────────────
vt_counts = collections.Counter(it.get("verification_type", "MISSING") for it in all_items)
print(f"\nVerification types: {dict(sorted(vt_counts.items()))}")

# ── 6. Duplicate item_ids ──────────────────────────────────────────────
ids = [it["item_id"] for it in all_items]
dupes = len(ids) - len(set(ids))
if dupes:
    print(f"\nFAIL: {dupes} duplicate item_ids found!")
    id_counts = collections.Counter(ids)
    for iid, cnt in id_counts.most_common(10):
        if cnt > 1:
            print(f"  {iid}: {cnt} occurrences")
else:
    print(f"\nPASS: All {len(ids)} item_ids are unique.")

# ── 7. Empty expected_output ───────────────────────────────────────────
empty_expected = sum(1 for it in all_items if not it.get("expected_output"))
if empty_expected:
    print(f"\nWARN: {empty_expected} items have empty expected_output")
else:
    print("PASS: All items have non-empty expected_output.")

# ── 8. Sample item structure per TF ────────────────────────────────────
print("\n--- Item structure per TF ---")
for tf in sorted(tf_counts.keys()):
    sample = next(it for it in all_items if it["task_family"] == tf)
    inp = sample["input"]
    exp = sample["expected_output"]
    inp_keys = sorted(inp.keys()) if isinstance(inp, dict) else type(inp).__name__
    exp_keys = sorted(exp.keys()) if isinstance(exp, dict) else type(exp).__name__
    vtype = sample.get("verification_type", "MISSING")
    print(f"  {tf}: verification={vtype}")
    print(f"    input_keys={inp_keys}")
    print(f"    expected_keys={exp_keys}")

# ── 9. Answer verifiability spot-checks ────────────────────────────────
print("\n" + "=" * 72)
print("ANSWER VERIFIABILITY SPOT-CHECKS (3 random per TF)")
print("=" * 72)
random.seed(42)
issues = []
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    samples = random.sample(tf_items, min(3, len(tf_items)))
    print(f"\n  [{tf}] verification_type={samples[0].get('verification_type')}")
    for s in samples:
        iid = s["item_id"]
        diff = s["difficulty"]
        exp = s["expected_output"]
        # Check expected_output has substantive content
        if isinstance(exp, dict):
            exp_size = sum(1 for v in exp.values() if v is not None and v != "" and v != [])
            total_keys = len(exp)
            has_answer_key = any(k for k in exp if "answer" in k.lower() or "correct" in k.lower() or "expected" in k.lower() or "target" in k.lower() or "solution" in k.lower())
        else:
            exp_size = 1 if exp else 0
            total_keys = 1
            has_answer_key = True

        # Check for ambiguity markers
        inp = s.get("input", {})
        inp_str = json.dumps(inp)
        ambiguity_markers = ["ambiguous", "unclear", "might be", "could be either", "open-ended"]
        has_ambiguity = any(m in inp_str.lower() for m in ambiguity_markers)

        status = "OK"
        if exp_size == 0:
            status = "EMPTY_EXPECTED"
            issues.append((tf, iid, status))
        elif not has_answer_key and isinstance(exp, dict):
            status = f"NO_ANSWER_KEY (keys: {list(exp.keys())[:5]})"
        if has_ambiguity:
            status += " +AMBIGUITY_FLAG"
            issues.append((tf, iid, "AMBIGUITY"))

        print(f"    {iid} D{diff}: {status} ({exp_size}/{total_keys} fields populated)")

# ── 10. Cross-check: input refers to expected ─────────────────────────
print("\n" + "=" * 72)
print("EXPECTED OUTPUT QUALITY CHECKS")
print("=" * 72)

# Check that expected outputs contain deterministic/verifiable answers
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    sample = tf_items[0]
    exp = sample["expected_output"]
    vtype = sample.get("verification_type", "")

    # Classify verification strength
    if vtype in ("exact_match", "exact", "set_match", "numeric"):
        strength = "STRONG (deterministic)"
    elif vtype in ("rubric", "rubric_match", "multi_rubric"):
        strength = "MODERATE (rubric-based)"
    elif vtype in ("llm_judge", "semantic"):
        strength = "WEAK (subjective)"
    else:
        strength = f"UNKNOWN ({vtype})"

    print(f"  {tf}: {strength}")

# ── 11. Statistical sufficiency ────────────────────────────────────────
print("\n" + "=" * 72)
print("STATISTICAL SUFFICIENCY ANALYSIS")
print("=" * 72)
n_total = len(all_items)
n_faculties = len(fac_counts)
n_tf = len(tf_counts)
n_per_tf = n_total / n_tf
n_per_tf_per_diff = n_per_tf / 5

print(f"Total items: {n_total}")
print(f"Faculties: {n_faculties}")
print(f"Task families: {n_tf}")
print(f"Items per TF: {n_per_tf:.0f}")
print(f"Items per TF per difficulty: {n_per_tf_per_diff:.0f}")
print()

# For alpha=0.05, to detect effect size d=0.5 with 80% power, need ~64 per group
# For Cronbach alpha with 20 items, need n≥100 for stable estimate
# For IRT 3PL, rule of thumb is 200+ items total, 20+ per parameter
print("Statistical power thresholds:")
print(f"  Items/TF ({n_per_tf:.0f}): {'PASS' if n_per_tf >= 20 else 'FAIL'} (need ≥20 for IRT stability)")
print(f"  Items/TF/Diff ({n_per_tf_per_diff:.0f}): {'PASS' if n_per_tf_per_diff >= 4 else 'MARGINAL'} (need ≥4 for difficulty-level stats)")
print(f"  Total for IRT ({n_total}): {'PASS' if n_total >= 200 else 'FAIL'} (need ≥200 for 3PL estimation)")
print(f"  Items/faculty ({n_total//n_faculties}): {'PASS' if n_total//n_faculties >= 100 else 'FAIL'} (need ≥100 for Cronbach alpha stability)")

# ── Summary ────────────────────────────────────────────────────────────
print("\n" + "=" * 72)
print("AUDIT SUMMARY")
print("=" * 72)
if issues:
    print(f"  ISSUES FOUND: {len(issues)}")
    for tf, iid, reason in issues:
        print(f"    {tf}/{iid}: {reason}")
else:
    print("  No critical issues found in spot-checks.")
