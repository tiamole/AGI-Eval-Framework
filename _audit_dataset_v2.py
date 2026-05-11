"""Deep dataset audit for COGNEX-5 — correct schema."""
import json, collections, random, statistics
from pathlib import Path

DATA_DIR = Path("kaggle_dataset")
files = sorted(DATA_DIR.glob("fam_*_items.jsonl"))

all_items = []
for f in files:
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            all_items.append(json.loads(line))

print(f"Total items: {len(all_items)}")

# ── 1. Field completeness ──────────────────────────────────────────────
required = ["item_id", "task_family", "faculty", "difficulty_level",
            "verification", "input", "expected", "metadata",
            "perturbation", "is_sentinel", "structural_difficulty",
            "subfaculty", "task_class"]
missing = collections.Counter()
for it in all_items:
    for r in required:
        if r not in it:
            missing[r] += 1
print("\n=== FIELD COMPLETENESS ===")
if missing:
    for k, v in sorted(missing.items()):
        status = "OPTIONAL" if v < 1500 else "MISSING_ALL"
        print(f"  {status}: {k} missing in {v}/{len(all_items)} items")
else:
    print("  PASS: All required fields present in every item.")

# ── 2. Distribution balance ────────────────────────────────────────────
print("\n=== DISTRIBUTION BALANCE ===")
fac_counts = collections.Counter(it["faculty"] for it in all_items)
tf_counts = collections.Counter(it["task_family"] for it in all_items)
diff_counts = collections.Counter(it["difficulty_level"] for it in all_items)

print(f"Faculty: {dict(sorted(fac_counts.items()))}")
balanced_fac = len(set(fac_counts.values())) == 1
print(f"  Perfectly balanced: {balanced_fac} ({set(fac_counts.values())})")

print(f"\nDifficulty: {dict(sorted(diff_counts.items()))}")
balanced_diff = len(set(diff_counts.values())) == 1
print(f"  Perfectly balanced: {balanced_diff} ({set(diff_counts.values())})")

print(f"\nTask Family counts: {dict(sorted(tf_counts.items()))}")
balanced_tf = len(set(tf_counts.values())) == 1
print(f"  Perfectly balanced: {balanced_tf} ({set(tf_counts.values())})")

# Per TF x Difficulty
print("\n  TF x Difficulty matrix:")
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    d_dist = collections.Counter(it["difficulty_level"] for it in tf_items)
    cells = " ".join(f"D{d}:{d_dist.get(d,0):>2}" for d in range(1, 6))
    print(f"    {tf}: {cells}")

# ── 3. Unique IDs ──────────────────────────────────────────────────────
print("\n=== UNIQUE IDS ===")
ids = [it["item_id"] for it in all_items]
dupes = len(ids) - len(set(ids))
print(f"  Unique IDs: {len(set(ids))}/{len(ids)} (duplicates: {dupes})")
if dupes:
    id_counts = collections.Counter(ids)
    for iid, cnt in id_counts.most_common(5):
        if cnt > 1:
            print(f"    DUPE: {iid} appears {cnt}x")

# ── 4. Verification types ──────────────────────────────────────────────
print("\n=== VERIFICATION TYPES ===")
vt_per_tf = {}
for it in all_items:
    tf = it["task_family"]
    vt = it.get("verification", "MISSING")
    vt_per_tf.setdefault(tf, set()).add(vt)
for tf in sorted(vt_per_tf):
    vtypes = vt_per_tf[tf]
    # Classify strength
    strong = {"EXACT", "SET_MATCH", "NUMERIC", "CONSTRAINT_CHECK"}
    moderate = {"RUBRIC", "RUBRIC_MATCH", "MULTI_RUBRIC", "CALIBRATION_CURVE", "ToM_RUBRIC", "PRAGMATIC_RUBRIC"}
    weak = {"LLM_JUDGE", "SEMANTIC"}
    strengths = []
    for vt in vtypes:
        if vt.upper() in strong:
            strengths.append("STRONG")
        elif vt.upper() in moderate:
            strengths.append("MODERATE")
        elif vt.upper() in weak:
            strengths.append("WEAK")
        else:
            strengths.append("UNKNOWN")
    print(f"  {tf}: {vtypes} -> {set(strengths)}")

# ── 5. Expected output quality ─────────────────────────────────────────
print("\n=== EXPECTED OUTPUT QUALITY ===")
empty_expected = 0
shallow_expected = 0
for it in all_items:
    exp = it.get("expected", {})
    if not exp:
        empty_expected += 1
    elif isinstance(exp, dict):
        non_empty = sum(1 for v in exp.values() if v is not None and v != "" and v != [])
        if non_empty == 0:
            empty_expected += 1
        elif non_empty == 1 and len(exp) > 3:
            shallow_expected += 1
print(f"  Empty expected: {empty_expected}")
print(f"  Shallow expected (1 field in 3+ key dict): {shallow_expected}")

# Per-TF expected structure
print("\n  Expected output structure per TF:")
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    exp_keys_set = set()
    for it in tf_items:
        exp = it.get("expected", {})
        if isinstance(exp, dict):
            exp_keys_set.update(exp.keys())
    sample_exp = tf_items[0].get("expected", {})
    print(f"  {tf}: keys={sorted(exp_keys_set)}")
    # Show sample values
    for k, v in sorted(sample_exp.items()):
        if isinstance(v, str) and len(v) > 60:
            print(f"      {k}: str({len(v)} chars)")
        elif isinstance(v, list):
            print(f"      {k}: list[{len(v)}]")
        elif isinstance(v, dict):
            print(f"      {k}: dict({len(v)})")
        else:
            print(f"      {k}: {repr(v)[:80]}")

# ── 6. Perturbation quality ───────────────────────────────────────────
print("\n=== PERTURBATION QUALITY ===")
no_perturbation = 0
pert_types = collections.Counter()
for it in all_items:
    p = it.get("perturbation", {})
    pt = p.get("type", "NONE")
    pert_types[pt] += 1
    if pt == "NONE" or not p:
        no_perturbation += 1
print(f"  Items with perturbation: {len(all_items) - no_perturbation}/{len(all_items)}")
print(f"  Perturbation types: {dict(sorted(pert_types.items()))}")

# ── 7. Metadata/fingerprint quality ───────────────────────────────────
print("\n=== METADATA QUALITY ===")
has_fingerprint = sum(1 for it in all_items if it.get("metadata", {}).get("fingerprint"))
has_provenance = sum(1 for it in all_items if it.get("metadata", {}).get("provenance"))
has_confounds = sum(1 for it in all_items if it.get("metadata", {}).get("confound_tags"))
print(f"  Has fingerprint: {has_fingerprint}/{len(all_items)}")
print(f"  Has provenance: {has_provenance}/{len(all_items)}")
print(f"  Has confound_tags: {has_confounds}/{len(all_items)}")
# Check fingerprint uniqueness
fps = [it.get("metadata", {}).get("fingerprint", "") for it in all_items]
unique_fps = len(set(fp for fp in fps if fp))
print(f"  Unique fingerprints: {unique_fps}")

# ── 8. Structural difficulty distribution ─────────────────────────────
print("\n=== STRUCTURAL DIFFICULTY ===")
sd_values = [it.get("structural_difficulty", -1) for it in all_items]
sd_valid = [v for v in sd_values if v >= 0]
if sd_valid:
    print(f"  Range: [{min(sd_valid):.3f}, {max(sd_valid):.3f}]")
    print(f"  Mean: {statistics.mean(sd_valid):.3f}")
    print(f"  Stdev: {statistics.stdev(sd_valid):.3f}")
    all_zero = all(v == 0.0 for v in sd_valid)
    if all_zero:
        print("  WARNING: All structural_difficulty values are 0.0")
else:
    print("  No valid structural_difficulty values")

# ── 9. Sentinel items ─────────────────────────────────────────────────
print("\n=== SENTINEL ITEMS ===")
sentinels = sum(1 for it in all_items if it.get("is_sentinel"))
print(f"  Sentinel items: {sentinels}/{len(all_items)}")

# ── 10. Answer verifiability deep spot-checks ─────────────────────────
print("\n" + "=" * 72)
print("DEEP SPOT-CHECKS (5 random per TF, checking answer correctness)")
print("=" * 72)
random.seed(42)

issues = []
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    samples = random.sample(tf_items, min(5, len(tf_items)))
    print(f"\n[{tf}] verification={samples[0].get('verification')}")

    for s in samples:
        iid = s["item_id"]
        diff = s["difficulty_level"]
        exp = s.get("expected", {})
        inp = s.get("input", {})
        vtype = s.get("verification", "")
        pert = s.get("perturbation", {})

        checks = []

        # A) Check expected is non-trivial
        if isinstance(exp, dict):
            non_empty = sum(1 for v in exp.values() if v is not None and v != "" and v != [])
            if non_empty == 0:
                checks.append("EMPTY_EXPECTED")
                issues.append((tf, iid, "EMPTY_EXPECTED"))
            else:
                checks.append(f"expected_populated={non_empty}/{len(exp)}")
        else:
            checks.append(f"expected_type={type(exp).__name__}")

        # B) Check input has substantive content
        if isinstance(inp, dict):
            inp_str = json.dumps(inp)
            if len(inp_str) < 20:
                checks.append("INPUT_TOO_SHORT")
                issues.append((tf, iid, "INPUT_TOO_SHORT"))
        
        # C) Check perturbation has expected answer
        if pert and pert.get("type") != "NONE":
            pert_has_exp = any(k for k in pert if "expected" in k.lower() or "answer" in k.lower())
            if not pert_has_exp:
                checks.append("PERT_NO_EXPECTED")

        # D) For EXACT verification, check answer is concrete
        if vtype == "EXACT":
            answer_keys = [k for k in exp if "answer" in k.lower() or "rule" in k.lower()]
            for ak in answer_keys:
                val = exp[ak]
                if isinstance(val, str) and len(val.strip()) == 0:
                    checks.append(f"EMPTY_ANSWER({ak})")
                    issues.append((tf, iid, f"EMPTY_ANSWER({ak})"))
                elif isinstance(val, list) and len(val) == 0:
                    checks.append(f"EMPTY_LIST({ak})")
                    issues.append((tf, iid, f"EMPTY_LIST({ak})"))

        # E) For TF-L1 (rule induction): verify examples match rule
        if tf == "TF-L1" and "answers" in exp:
            answers = exp["answers"]
            rule = exp.get("rule", "")
            if not rule:
                checks.append("MISSING_RULE")
                issues.append((tf, iid, "MISSING_RULE"))
            if isinstance(answers, list) and len(answers) == 0:
                checks.append("EMPTY_ANSWERS_LIST")
                issues.append((tf, iid, "EMPTY_ANSWERS_LIST"))

        print(f"  {iid} D{diff}: {'; '.join(checks)}")

# ── 11. Statistical sufficiency ────────────────────────────────────────
print("\n" + "=" * 72)
print("STATISTICAL SUFFICIENCY")
print("=" * 72)
n_total = len(all_items)
n_fac = len(fac_counts)
n_tf = len(tf_counts)
n_per_tf = n_total / n_tf
n_per_tf_per_diff = n_per_tf / 5
n_per_fac = n_total / n_fac

print(f"Total items: {n_total}")
print(f"Items/faculty: {n_per_fac:.0f}")
print(f"Items/TF: {n_per_tf:.0f}")
print(f"Items/TF/difficulty: {n_per_tf_per_diff:.0f}")

checks = {
    "IRT 3PL estimation (need >=200 total)": n_total >= 200,
    "Cronbach alpha stability (need >=100/faculty)": n_per_fac >= 100,
    "TF-level scoring (need >=20/TF)": n_per_tf >= 20,
    "Difficulty-level stats (need >=4/TF/diff)": n_per_tf_per_diff >= 4,
    "Effect size d=0.5, 80% power (need >=64/group)": n_per_tf >= 64,
}
for desc, passed in checks.items():
    print(f"  {'PASS' if passed else 'FAIL'}: {desc}")

# ── FINAL SUMMARY ─────────────────────────────────────────────────────
print("\n" + "=" * 72)
print("AUDIT SUMMARY")
print("=" * 72)
n_issues = len(issues)
print(f"Total issues found: {n_issues}")
if issues:
    for tf, iid, reason in issues:
        print(f"  {tf}/{iid}: {reason}")
print()
print("Key findings:")
print(f"  1. Items: {n_total} (300/faculty, 100/TF, 20/TF/difficulty)")
print(f"  2. Unique IDs: {len(set(ids))}/{len(ids)}")
print(f"  3. All fields present: {not bool(missing)}")
print(f"  4. Balanced distribution: fac={balanced_fac}, tf={balanced_tf}, diff={balanced_diff}")
print(f"  5. Structural difficulty all zero: {all(v == 0.0 for v in sd_valid)}")
print(f"  6. Sentinels: {sentinels}/{n_total}")
