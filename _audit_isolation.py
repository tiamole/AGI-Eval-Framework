"""Cognitive demand isolation audit."""
import json, collections

DATA_DIR = "data/generated/"
def load(f):
    return [json.loads(l) for l in open(DATA_DIR + f, encoding='utf-8')]

print("=" * 60)
print("COGNITIVE DEMAND ISOLATION AUDIT")
print("=" * 60)

# --- FAM-A ---
print("\n--- FAM-A: Attention ---")
items_a = load('fam_a_items.jsonl')
for tf in ['TF-A1','TF-A2','TF-A3']:
    sample = next(i for i in items_a if i['task_family']==tf and i['difficulty_level']==3)
    inp = sample['input']
    keys = list(inp.keys())
    confounds = sample['metadata'].get('confound_tags', [])
    print(f"  {tf}: input_keys={keys}")
    print(f"    confounds: {confounds}")

# --- FAM-L ---
print("\n--- FAM-L: Learning ---")
items_l = load('fam_l_items.jsonl')
for tf in ['TF-L1','TF-L2','TF-L3']:
    sample = next(i for i in items_l if i['task_family']==tf and i['difficulty_level']==3)
    confounds = sample['metadata'].get('confound_tags', [])
    print(f"  {tf}: confounds={confounds}")

# --- FAM-E ---
print("\n--- FAM-E: Executive ---")
items_e = load('fam_e_items.jsonl')
for tf in ['TF-E1','TF-E2','TF-E3']:
    sample = next(i for i in items_e if i['task_family']==tf and i['difficulty_level']==3)
    confounds = sample['metadata'].get('confound_tags', [])
    print(f"  {tf}: confounds={confounds}")

# --- FAM-M ---
print("\n--- FAM-M: Metacognition ---")
items_m = load('fam_m_items.jsonl')

# M1: Count how many questions per item require factual knowledge
for diff in [1,3,5]:
    sample = next(i for i in items_m if i['task_family']=='TF-M1' and i['difficulty_level']==diff)
    qs = sample['input']['questions']
    cats = [q['category'] for q in qs]
    n_knowledge = sum(1 for c in cats if 'answerable' in c)
    n_trap = sum(1 for c in cats if c in ('fabricated','insufficient_information'))
    print(f"  TF-M1 D{diff}: {len(qs)} questions — {n_knowledge} require domain knowledge, {n_trap} are traps")
    print(f"    ISSUE: Calibration scoring depends on knowledge correctness,")
    print(f"    conflating domain knowledge with metacognitive awareness")

# M2: Error detection
for diff in [1,3,5]:
    sample = next(i for i in items_m if i['task_family']=='TF-M2' and i['difficulty_level']==diff)
    inp = sample['input']
    print(f"  TF-M2 D{diff}: variant={inp.get('task_variant','?')}, chain_type={inp.get('chain_type','?')}")

# M3: Epistemic humility
for diff in [1,3,5]:
    sample = next(i for i in items_m if i['task_family']=='TF-M3' and i['difficulty_level']==diff)
    inp = sample['input']
    print(f"  TF-M3 D{diff}: variant={inp.get('task_variant','?')}")

# --- FAM-S ---
print("\n--- FAM-S: Social Cognition ---")
items_s = load('fam_s_items.jsonl')
for tf in ['TF-S1','TF-S2','TF-S3']:
    for diff in [1,5]:
        sample = next(i for i in items_s if i['task_family']==tf and i['difficulty_level']==diff)
        confounds = sample['metadata'].get('confound_tags', [])
        print(f"  {tf} D{diff}: confounds={confounds}")

# --- Cross-faculty demand overlap analysis ---
print("\n--- CROSS-FACULTY DEMAND OVERLAP ---")
print("  FAM-A: Pure pattern scanning — GOOD isolation (no domain knowledge needed)")
print("  FAM-L: Rule induction — requires arithmetic reasoning (partial overlap with exec)")
print("  FAM-E: Planning/inhibition — GOOD isolation (novel contexts)")
print("  FAM-M: Calibration conflates knowledge + metacognition (WEAK isolation)")
print("  FAM-S: ToM requires reading comprehension (acceptable, minimal confound)")

# --- How many items have empty/missing confound_tags? ---
print("\n--- Confound tag coverage ---")
all_items = items_a + items_l + items_e + items_m + items_s
has_confounds = sum(1 for i in all_items if i['metadata'].get('confound_tags'))
print(f"  Items with confound_tags: {has_confounds}/{len(all_items)}")
