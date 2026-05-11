"""Check M1 duplicate questions."""
import json, collections

items = [json.loads(l) for l in open('data/generated/fam_m_items.jsonl', encoding='utf-8')]
for item in items:
    if item['task_family'] != 'TF-M1':
        continue
    qs = [q['question'] for q in item['input']['questions']]
    dupes = [q for q, c in collections.Counter(qs).items() if c > 1]
    if dupes:
        iid = item['item_id']
        print(f"{iid}: {len(dupes)} dupe(s)")
        for d in dupes:
            print(f"  {d[:100]}")
print("Done")
