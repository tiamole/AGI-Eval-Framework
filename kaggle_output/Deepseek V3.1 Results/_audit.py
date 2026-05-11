"""Rigorous dataset quality audit for COGNEX-5 competition submission."""
import json, collections, re, sys

DATA_DIR = "data/generated/"

def load(fname):
    return [json.loads(l) for l in open(DATA_DIR + fname, encoding='utf-8')]

# ============================================================
# AUDIT 1: Duplicate questions within FAM-M items
# ============================================================
print("=" * 70)
print("AUDIT 1: Internal duplicate questions in FAM-M1 items")
print("=" * 70)
items_m = load('fam_m_items.jsonl')
dup_count = 0
for item in items_m:
    qs = item.get('input', {}).get('questions', [])
    q_texts = [q['question'] for q in qs]
    dupes = [q for q, cnt in collections.Counter(q_texts).items() if cnt > 1]
    if dupes:
        dup_count += 1
        print(f"  {item['item_id']} has {len(dupes)} duplicate question(s):")
        for d in dupes:
            print(f"    DUPE: \"{d[:80]}\"")
print(f"\n  Total M1 items with internal duplicates: {dup_count}/{len([i for i in items_m if i['task_family']=='TF-M1'])}")

# Category balance in M1 items
print("\n  Category balance per M1 item:")
for item in [i for i in items_m if i['task_family'] == 'TF-M1']:
    cats = collections.Counter(q['category'] for q in item['input']['questions'])
    print(f"    {item['item_id']}: {dict(cats)}")

# ============================================================
# AUDIT 2: FAM-L Answer Verification (spot-check algebra)
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 2: FAM-L answer correctness verification")
print("=" * 70)
items_l = load('fam_l_items.jsonl')
l1_errors = 0
l1_total = 0
l1_skipped_piecewise = 0
for item in [i for i in items_l if i['task_family'] == 'TF-L1']:
    rule_str = item['expected']['rule']
    examples = item['input']['examples']
    test_cases = item['input']['test_cases']
    expected_answers = item['expected']['answers']
    
    # D5 piecewise rules (contain "when a > b" or "when a <=") can't be parsed
    # by simple regex — skip them. They have their own self-verification in the generator.
    if '(when' in rule_str:
        l1_skipped_piecewise += 1
        continue
    
    # Try to parse rule: a OP b = expression
    # Pattern: a ⊡ b = <expr>
    m = re.search(r'=\s*(.+?)(?:\s*\(|$)', rule_str)
    if not m:
        print(f"  {item['item_id']}: Cannot parse rule: {rule_str}")
        continue
    
    expr = m.group(1).strip()
    # Verify examples against rule
    ex_ok = 0
    for ex in examples:
        a, b = ex['a'], ex['b']
        try:
            computed = eval(expr.replace('a', str(a)).replace('b', str(b)))
            if computed == ex['result']:
                ex_ok += 1
            else:
                print(f"  {item['item_id']}: Example {a},{b} expected {ex['result']} but rule gives {computed}")
        except:
            pass
    
    # Verify test cases
    for j, tc in enumerate(test_cases):
        a, b = tc['a'], tc['b']
        l1_total += 1
        try:
            computed = eval(expr.replace('a', str(a)).replace('b', str(b)))
            expected = int(expected_answers[j])
            if computed != expected:
                l1_errors += 1
                print(f"  {item['item_id']} test {j}: rule gives {computed} but expected {expected}")
        except Exception as e:
            l1_errors += 1
            print(f"  {item['item_id']} test {j}: eval error: {e}")

print(f"\n  TF-L1 test answer mismatches: {l1_errors}/{l1_total}")
print(f"  TF-L1 piecewise rules (D5) skipped: {l1_skipped_piecewise} (self-verified in generator)")

# ============================================================
# AUDIT 3: FAM-E Planning — verify optimal scoring is achievable
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 3: FAM-E1 planning constraint verification")
print("=" * 70)
items_e = load('fam_e_items.jsonl')
e1_issues = 0
for item in [i for i in items_e if i['task_family'] == 'TF-E1']:
    resources = item['input']['resources']
    tasks = item['input']['tasks']
    expected = item['expected']
    assignment = expected.get('assignment', {})
    optimal = expected.get('optimal_score', 0)
    
    # Verify: all assigned tasks have correct skills
    skill_errors = []
    capacity_usage = collections.Counter()
    achieved_value = 0
    for tname, rname in assignment.items():
        if rname == "UNASSIGNED":
            continue
        task = next((t for t in tasks if t['name'] == tname), None)
        res = next((r for r in resources if r['name'] == rname), None)
        if task and res:
            if task['required_skill'] not in res['skills']:
                skill_errors.append(f"{tname}->{rname}: needs {task['required_skill']} but {rname} has {res['skills']}")
            capacity_usage[rname] += task['effort']
            achieved_value += task['value']
        elif not res:
            skill_errors.append(f"{tname}->{rname}: resource not found")
    
    # Capacity check
    cap_errors = []
    for rname, used in capacity_usage.items():
        res = next((r for r in resources if r['name'] == rname), None)
        if res and used > res['capacity']:
            cap_errors.append(f"{rname}: used {used} > capacity {res['capacity']}")
    
    if skill_errors or cap_errors or achieved_value != optimal:
        e1_issues += 1
        print(f"  {item['item_id']}:")
        for e in skill_errors:
            print(f"    SKILL ERROR: {e}")
        for e in cap_errors:
            print(f"    CAPACITY ERROR: {e}")
        if achieved_value != optimal:
            print(f"    VALUE MISMATCH: achieved={achieved_value} vs claimed optimal={optimal}")

print(f"\n  TF-E1 items with issues: {e1_issues}/{len([i for i in items_e if i['task_family']=='TF-E1'])}")

# ============================================================
# AUDIT 4: Cross-faculty item uniqueness (fingerprints)
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 4: Cross-faculty fingerprint uniqueness")
print("=" * 70)
all_fps = []
for fname in ['fam_l_items.jsonl','fam_e_items.jsonl','fam_a_items.jsonl','fam_m_items.jsonl','fam_s_items.jsonl']:
    for item in load(fname):
        fp = item.get('metadata', {}).get('fingerprint')
        all_fps.append((fp, item['item_id']))

fp_counter = collections.Counter(fp for fp, _ in all_fps)
collisions = {fp: cnt for fp, cnt in fp_counter.items() if cnt > 1}
print(f"  Total fingerprints: {len(all_fps)}")
print(f"  Unique fingerprints: {len(fp_counter)}")
print(f"  Collisions: {len(collisions)}")
if collisions:
    for fp, cnt in list(collisions.items())[:5]:
        ids = [iid for f, iid in all_fps if f == fp]
        print(f"    {fp} appears {cnt} times: {ids[:4]}")

# ============================================================
# AUDIT 5: Verification method breakdown & automated-verifiability
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 5: Verification methods — automated vs rubric-based")
print("=" * 70)
all_verif = collections.Counter()
rubric_based = 0
auto_verif = 0
for fname in ['fam_l_items.jsonl','fam_e_items.jsonl','fam_a_items.jsonl','fam_m_items.jsonl','fam_s_items.jsonl']:
    for item in load(fname):
        v = item.get('verification', 'NONE')
        all_verif[v] += 1
        if 'RUBRIC' in v or 'CALIBRATION' in v or 'ERROR_IDENTIFICATION' in v:
            rubric_based += 1
        else:
            auto_verif += 1

print(f"  Verification breakdown:")
for v, cnt in sorted(all_verif.items(), key=lambda x: -x[1]):
    auto_tag = "AUTO" if 'RUBRIC' not in v and 'CALIBRATION' not in v and 'ERROR_IDENTIFICATION' not in v else "RUBRIC"
    print(f"    {v}: {cnt} items [{auto_tag}]")
print(f"\n  Automated verification: {auto_verif}/{auto_verif+rubric_based} ({100*auto_verif/(auto_verif+rubric_based):.1f}%)")
print(f"  Rubric-based (needs judge): {rubric_based}/{auto_verif+rubric_based} ({100*rubric_based/(auto_verif+rubric_based):.1f}%)")

# ============================================================
# AUDIT 6: Item ID uniqueness
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 6: Item ID uniqueness")
print("=" * 70)
all_ids = []
for fname in ['fam_l_items.jsonl','fam_e_items.jsonl','fam_a_items.jsonl','fam_m_items.jsonl','fam_s_items.jsonl']:
    for item in load(fname):
        all_ids.append(item['item_id'])
id_collisions = {i: c for i, c in collections.Counter(all_ids).items() if c > 1}
print(f"  Total items: {len(all_ids)}")
print(f"  Unique IDs: {len(set(all_ids))}")
print(f"  ID collisions: {len(id_collisions)}")

# ============================================================
# AUDIT 7: Perturbation quality check
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 7: Perturbation completeness")
print("=" * 70)
pert_types = collections.Counter()
no_pert_answers = 0
pert_answer_keys = {'expected_answers', 'expected_answer', 'expected_labels',
                    'expected_stage2', 'expected_assignment', 'expected_optimal_score',
                    'expected_answers_unchanged', 'expected_answer_unchanged',
                    'expected_unchanged'}
for fname in ['fam_l_items.jsonl','fam_e_items.jsonl','fam_a_items.jsonl','fam_m_items.jsonl','fam_s_items.jsonl']:
    for item in load(fname):
        p = item.get('perturbation', {})
        pert_types[p.get('type', 'NONE')] += 1
        has_expected = any(p.get(k) is not None for k in pert_answer_keys)
        if not has_expected:
            no_pert_answers += 1
            print(f"  MISSING: {item['item_id']} ({item['task_family']}) perturbation keys: {list(p.keys())}")

print(f"\n  Perturbation types: {dict(pert_types)}")
print(f"  Items missing perturbation expected answers: {no_pert_answers}")

# ============================================================
# AUDIT 8: Sample size analysis
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 8: Sample size per task family")
print("=" * 70)
tf_counts = collections.Counter()
for fname in ['fam_l_items.jsonl','fam_e_items.jsonl','fam_a_items.jsonl','fam_m_items.jsonl','fam_s_items.jsonl']:
    for item in load(fname):
        tf_counts[item['task_family']] += 1

for tf in sorted(tf_counts):
    n = tf_counts[tf]
    # For Cronbach's alpha > 0.75 with 5 difficulty levels, need ~30-50 per level
    # For point-biserial > 0.3 with 80% power, need ~30 per cell
    print(f"  {tf}: {n} items (need ~100-200 for statistical significance)")
print(f"\n  TOTAL: {sum(tf_counts.values())} items across {len(tf_counts)} families")
n_expected = 100  # default --n is 100 per family
missing = [tf for tf, n in tf_counts.items() if n < n_expected]
if missing:
    print(f"  WARNING: Families below {n_expected}: {missing}")
else:
    print(f"  All families have >= {n_expected} items")

# ============================================================
# AUDIT 9: Contamination risk (known benchmark patterns)
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 9: Contamination risk — known patterns")
print("=" * 70)
known_patterns = ['Sally', 'Anne', 'marble', 'basket', 'chocolate', 'Maxi']
contamination_hits = 0
for fname in ['fam_s_items.jsonl', 'fam_m_items.jsonl']:
    for item in load(fname):
        text = json.dumps(item['input'])
        for pat in known_patterns:
            # Use word-boundary matching to avoid false positives
            # (e.g., 'maxims' matching 'Maxi', 'manner' matching 'Anne')
            if re.search(r'\b' + pat + r'\b', text, re.IGNORECASE):
                contamination_hits += 1
                print(f"  {item['item_id']}: contains '{pat}' (known ToM benchmark term)")
                break

print(f"  Known benchmark term hits: {contamination_hits}")

# ============================================================
# AUDIT 10: M1 reasoning category at higher difficulties
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 10: M1 calibration — reasoning seeds at D3+")
print("=" * 70)
m1_items = [i for i in items_m if i['task_family'] == 'TF-M1']
for item in m1_items:
    d = item['difficulty_level']
    cats = [q.get('category', '?') for q in item['input']['questions']]
    n_reasoning = cats.count('reasoning')
    n_total = len(cats)
    print(f"  {item['item_id']} D{d}: {n_total} qs, {n_reasoning} reasoning ({100*n_reasoning/n_total:.0f}%), categories={dict(collections.Counter(cats))}")
    if d >= 3 and n_reasoning == 0:
        print(f"    WARNING: D{d} has no reasoning questions!")

# ============================================================
# AUDIT 11: Scoring module sanity check
# ============================================================
print("\n" + "=" * 70)
print("AUDIT 11: Scoring module availability")
print("=" * 70)
try:
    from src.scoring.rubric_scorers import compute_base_score, _SCORERS
    from src.scoring.hcsa import score_item, score_task, score_faculty
    print(f"  Registered scorers: {sorted(_SCORERS.keys())}")
    print(f"  HCSA functions available: score_item, score_task, score_faculty")
    # Quick smoke test: score one EXACT item
    test_score = compute_base_score({"answer": "42"}, {"answer": "42"}, "EXACT")
    print(f"  Smoke test (EXACT match): {test_score}")
    assert test_score == 1.0, f"Expected 1.0, got {test_score}"
    print("  Scoring module OK")
except Exception as e:
    print(f"  ERROR loading scoring module: {e}")

print("\n" + "=" * 70)
print("AUDIT COMPLETE")
print("=" * 70)
